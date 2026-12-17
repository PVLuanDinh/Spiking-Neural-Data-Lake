r"""
binlog.py -- a RAW-BINARY, append-only, durable knowledge log on the SSD.

home.KnowledgeLog stores learned knowledge as JSONL (text). This stores it as RAW BINARY: an 8-byte
file magic, then a sequence of length-prefixed records -- [u32 little-endian length][payload bytes].
Every append is flushed + fsync'd, so a learned fact survives a crash / power loss; replay() streams
every record back at the next boot, so a fresh PROCESS reconstructs everything learned in every prior
run (cross-process never-forget). A torn trailing record (crash mid-append) is detected and ignored, so
the log always reloads cleanly. Nothing but a 16-byte fingerprint per record is kept in memory: replay()
always reads the disk, in 4 MiB chunks with no file handle held while a record is handed out (bounded boot
piece 2, docs/JOURNAL_OUT_OF_MEMORY_DESIGN.md, 2026-12-05; it retired the Phase 1a resident copy of
2026-10-17). stale() still compares the file's stat and last frame (hardened 2026-10-18; what that check
cannot see is stated there).

Payloads are arbitrary bytes -- the caller serializes. For the Spike Chat / developmental-loop fact
schema {cue:[str], answer:str, triple?:[s,r,o], src?:str}, pack_fact / unpack_fact give a compact binary
serialization (a u8 count + length-prefixed UTF-8 fields, struct-packed -- NOT JSON). So all learned
knowledge is written to the SSD as raw binary.

dedup=True skips a record whose 128-bit fingerprint (sha256, first 16 bytes) is already in the log, so the SSD
stays lean; see `_Fingerprints` for what that costs and what it can get wrong. Stdlib plus numpy (a core
dependency) for the sorted fingerprint array.

  python -m snn_data_lake.substrate.binlog   # self-check incl. a REAL cross-process binary never-forget proof
"""

import contextlib
import contextvars
import hashlib
import os
import struct
import sys
import tempfile
import threading
import time

import numpy as np

_MAGIC = b"SNDLBIN1"  # 8-byte file magic: a raw-binary knowledge log, format v1
_LEN = struct.Struct("<I")  # u32 little-endian per-record length prefix
# Bytes per disk read of a walk (D2): no handle is held while a record is out, so every chunk reopens the
# file. Kept at 4 MiB: raised to 64 MiB on 2026-12-05 on the guess that reopens were the owner machine's
# cost, and that guess was refuted the same day (walk_bench.py on the 8M-record lake: open+fstat+close
# 0.03-0.05 ms; a full framing walk 3.6-3.8 s at 4 MiB, 3.1-3.8 s at 64 MiB, 2.3-5.0 s on one handle).
_CHUNK = 1 << 22
_BOOT_BUF = 1 << 22  # read buffer of the boot pass, which holds its one handle for the whole pass
_FP = 16  # bytes of sha256 kept per record for dedup (D1)


def _fp(payload):
    return hashlib.sha256(payload).digest()[:_FP]


class LakeChanged(RuntimeError):
    """A walk found the file replaced (new inode) or shorter than when the walk began: it refuses rather
    than hand out bytes from two different files."""


class _Fingerprints:
    """D1: the dedup set as 16-byte sha256 prefixes, never the payloads. A sorted numpy `V16` base (16 B per
    record) plus a Python set of the fingerprints added since the last merge (about 80 B each), merged
    into the base once the set reaches max(1M, len(base) / 16): a merge briefly holds about 32 B per
    record. Two different payloads with the same fingerprint make the second look like a duplicate and it
    is not written: about n^2 / 2^129, 1.5e-21 at 1e9 records -- the stated cost of not keeping payloads
    (design section 0 item 1)."""

    MERGE_MIN = 1_000_000

    def __init__(self, base=None):
        self._base = np.empty(0, dtype="V16") if base is None else base
        self._delta = set()

    @classmethod
    def from_buffer(cls, buf):
        """`buf` is a bytearray of concatenated fingerprints; it is sorted in place, no copy."""
        base = np.frombuffer(buf, dtype="V16") if buf else np.empty(0, dtype="V16")
        base.sort()
        return cls(base)

    def __contains__(self, fp):
        if fp in self._delta:
            return True
        base = self._base
        i = int(base.searchsorted(np.void(fp)))
        return i < len(base) and base[i].tobytes() == fp

    def add(self, fp):
        self._delta.add(fp)
        if len(self._delta) >= max(self.MERGE_MIN, len(self._base) // 16):
            self.merge()

    def merge(self):
        if not self._delta:
            return
        new = np.concatenate([self._base, np.frombuffer(b"".join(self._delta), dtype="V16")])
        new.sort()
        self._base, self._delta = new, set()

    def __len__(self):
        return len(self._base) + len(self._delta)


#: THE PERSIST-OFF FUNNEL (2026-12-11 live-lake leak row, design r1 + A/B add 1). True inside a
#: persist=False Brain's own calls (engine/brain.py scopes it per call, so a persist=True brain in
#: the same process is unaffected). While set, append/extend/rewrite write NOTHING and count what they
#: skipped in `skipped_writes`, so the drop is visible. A ContextVar, not an env flag: one process can
#: hold both kinds of brain, and an env var cannot tell them apart.
WRITES_OFF = contextvars.ContextVar("sndl_binlog_writes_off", default=False)


class BinLog:
    """An append-only RAW-BINARY durable log: [magic][ [u32 len][payload] ... ]. fsync per append, so a
    record survives a crash; replay() reloads every record in a fresh process (never-forget). Deduped."""

    def __init__(self, path, dedup=True):
        self.path = path
        self.dedup = bool(dedup)
        # see append(): instances are shared across threads. RE-ENTRANT since 2026-10-18: replay()
        # snapshots under it and home.load_episodes freezes writers with `with log._lock:` around a
        # replay() -- a plain Lock deadlocks that caller on its own thread.
        self._lock = threading.RLock()
        self._deferred = False
        self._repair_error = None
        self.deferral = None  # what a deferred torn tail is (status), or None; see _load_state
        self.skipped_writes = 0  # records the persist-off funnel refused (see WRITES_OFF)
        if not os.path.exists(path) or os.path.getsize(path) == 0:
            with open(path, "wb") as f:  # create: write the magic header once
                f.write(_MAGIC)
                f.flush()
                os.fsync(f.fileno())
        else:
            with open(path, "rb") as f:  # trust boundary: reject a non-binlog file
                if f.read(len(_MAGIC)) != _MAGIC:
                    raise ValueError(f"{path}: not a {_MAGIC!r} raw-binary log")
        st = os.stat(path)
        if st.st_ino == 0:  # stale(), catch_up() and the walk's file check all key on the inode
            raise ValueError(f"{path}: the filesystem reports no inode number; BinLog needs one")
        self._load_state()

    def _load_state(self):
        """THE ONE BOOT PASS (piece 2, 2026-12-05) plus, ONLY when it leaves bytes past the last complete
        frame, the E2 owner-lock decision (d1db34cf). Shared by __init__ and a deferred instance that
        heals at its next write. Compose ruling 2026-12-10 (A+B, shape A): one handle, one sequential
        read, ending at the size stamped first, so a write landing during the pass leaves this
        instance stale (see stale()). It keeps no payload: a fingerprint per record (dedup only), the
        count, per-tag counts and the last payload. Fused because the first build walked the file twice
        (the repair scan, then a chunked replay that reopened the file every 4 MiB), and on the owner's
        machine that cost 145.7 s against the resident build's 37.9 s on the 8M-record lake.
        The view NEVER adopts a deferred torn tail: it is the complete frames the pass read, and the
        bytes past them are neither decoded, counted nor indexed (A+B condition 1)."""
        self._stamp = self._fingerprint()
        valid, n, fps, tags, last, ok = self._repair_torn_tail(self._stamp[0])
        if ok and valid < self._stamp[0] and os.path.getsize(self.path) == valid:
            self._stamp = self._fingerprint()  # the decision cut exactly the torn bytes: restamp
        self._seen = _Fingerprints.from_buffer(fps) if self.dedup else None
        self._count = n  # maintained -> count() is O(1), not a re-replay
        self._tags = tags  # C2: per first byte, so a tag count is O(1) too
        self._last = last  # D3: the one payload stale() compares the tail frame against
        self._deferred = not ok
        self.deferral = None
        if not ok:
            self.deferral = {
                "path": self.path,
                "valid": valid,
                "tail_bytes": os.path.getsize(self.path) - valid,
                "holder": "OS lock on " + owner_lock_path(self.path) + " held by another handle or "
                "process, or not lockable"
                + (f" ({self._repair_error})" if self._repair_error else ""),
            }
            print(self._deferral_text(), file=sys.stderr)

    def _deferral_text(self):
        d = self.deferral or {}
        return (
            f"binlog: torn tail DEFERRED on {d.get('path')}: {d.get('tail_bytes')} B past the last "
            f"complete frame at offset {d.get('valid')}; holder: {d.get('holder')}; writes refused, "
            "reads serve the complete frames"
        )

    def stale(self):
        """True if the file changed underneath this instance, so its state can no longer be trusted.

        substrate/home.py caches BinLog instances, and a cached instance NEVER re-runs
        `_repair_torn_tail()`. That is a durability hole, not an optimisation detail: the self-check
        truncates the lake to simulate a crash mid-append and then expects the next construction to
        repair it. Served from cache, the repair is skipped, the append lands BEHIND the torn frame,
        and the record is silently lost -- which is precisely what `_repair_torn_tail` exists to
        prevent. Caught by tests/test_selfchecks.py::...[substrate.home].

        Size was the whole check until 2026-10-18 (see below) because every legitimate change goes
        through `append()`, `extend()` or `rewrite()`, each of which updated `_size` under the same
        lock as the write. (This sentence named `append()` ALONE until 2026-08-05, and it was
        accurate when written and wrong by the time the other two took the lock -- extend/rewrite
        maintained no `_size` at all, so every call left this instance permanently stale. A
        docstring that names one of three writers is how the omission stayed invisible.) Any other
        size -- truncation, an external writer, a restored backup -- means this instance's
        `_seen`/`_count` describe a file that no longer exists, and the caller must rebuild rather
        than trust them.

        SIZE ALONE WAS NOT SUFFICIENT once replay() served the resident copy (Codex B1 p1a MAJOR 1+2,
        folded 2026-10-18, then a seven-lens review fold the same day). Reproduced holes: an
        equal-size `rewrite()` by another instance kept the size and so kept this one's resident
        records current-looking; a local `append()` after an external append re-read the size and
        blessed a resident copy that had never seen the external record; an equal-size rewrite
        landing between a writer's pre-write check and its post-write stat was blessed by size
        alone; and a tail check that lived only in replay() let the next local write bless a copy
        the tail check had just refused. The check is now TWO reads, both here so every reader
        (`replay()`, `home._log`, the writers' pre-write `was_current`) shares one rule, kept
        honest by ONE stamping rule:
          1. the file's identity `_fingerprint()` = (size, mtime_ns, inode) equals `_stamp`
             (`os.replace`, i.e. every `rewrite()`, changes the inode; an in-place edit the mtime);
          2. the last frame on disk (4 B + the last payload, read below; never a pass) is the
             resident copy's last payload -- needed because this box updates mtime per timer tick,
             not per write: three writes in one tick measured identical `st_mtime_ns`;
          3. THE STAMPING RULE (`_restamp`, not a read): a writer blesses a new stamp only when it was current
             BEFORE writing and the path afterwards carries the SAME inode grown by EXACTLY its own
             bytes; `rewrite()` only if the path carries the inode AND size of the temp file it
             published; construction stamps BEFORE its one pass. Anything else keeps the old stamp:
             this instance stays stale, replay() reads the disk, `home._log` rebuilds it.
        RESIDUAL, STATED: an equal-size edit of an EARLIER record that keeps the last frame, the
        inode and the mtime tick is invisible to stat + tail, and so is an in-place edit of the LAST
        record that lands inside a writer's own window (between its pre-write check and its stamp)
        -- both need an external in-place writer (reviewed 2026-10-18: no stdlib `os` field carries
        NTFS ChangeTime, `st_ctime_ns` is creation time on Windows 3.14, the lake volume's USN
        journal is inactive). No production writer edits the lake in place; the one raw in-place
        writer in the tree, `instruments/replay_hydration._plant_bout` (r+b truncate on a throwaway
        home), shrinks the file or changes its tail and is caught. Closing the residual for good
        means a writer-side generation counter in the format, not more stat fields.
        """
        with self._lock:  # ONE generation: the last payload and the stamp a writer set together
            last, stamp = self._last, self._stamp
        return self._stale(last, stamp)

    def _stale(self, last, stamp):
        """stale() for ONE (last payload, stamp) pair (D3: the last payload replaced the resident list,
        whose last element this used to read)."""
        try:
            if self._fingerprint() != stamp:
                return True
            if last is None:  # a magic-only file
                return False
            with open(self.path, "rb") as f:
                f.seek(stamp[0] - _LEN.size - len(last))
                return f.read(_LEN.size) != _LEN.pack(len(last)) or f.read(len(last)) != last
        except OSError:
            return True  # deleted, unreadable or torn under us: certainly not the file we replayed

    def _fingerprint(self):
        """One-stat identity; see stale() for what it cannot see."""
        st = os.stat(self.path)
        return (st.st_size, st.st_mtime_ns, st.st_ino)

    def _restamp(self, ino, size):
        """Adopt the current fingerprint only if the path carries exactly the inode and size this writer
        expects; otherwise keep the old stamp so stale() stays True."""
        try:
            now = self._fingerprint()
        except OSError:
            return
        if now[2] == ino and now[0] == size:
            self._stamp = now

    def _replace(self, tmp):
        """`os.replace(tmp, path)`, retried while a reader holds the log open: on Windows CPython opens
        without FILE_SHARE_DELETE, so a handle open on the destination makes MoveFileEx fail with
        PermissionError ([WinError 5]) -- stale()'s tail read holds one for one frame's read, a disk
        replay for a whole pass. Bounded (5 s); then the error is the caller's."""
        for _ in range(500):
            try:
                os.replace(tmp, self.path)
                return
            except PermissionError:
                time.sleep(0.01)
        os.replace(tmp, self.path)

    def _repair_torn_tail(self, end):
        """THE BOOT PASS: returns `(valid, count, fingerprints, tag_counts, last_payload, ok)` for the
        complete frames inside the first `end` bytes; bytes on disk past `valid` go to the E2
        owner-lock decision (`_torn_tail_decision`, compose shape A), whose verdict is `ok`. A crash mid-append can leave a partial length/payload frame at the end. replay() stops at it
        (short read), but a later append() writes at physical EOF -- BEHIND the torn frame -- so every
        future record would be orphaned on replay. Truncate to the last COMPLETE frame so appends land
        in a readable position. Never-forget must survive a crash, not just a clean exit.

        `valid` IS AN ARITHMETIC RUNNING OFFSET, NOT `f.tell()`, and that is a measurement rather
        than a style preference. This loop read `valid = f.tell()` per frame until 2026-08-05.
        `BufferedReader.tell()` is `raw.tell() + buffer_offset` and `raw.tell()` is an lseek, so the
        shipped form paid ONE SYSCALL PER RECORD to re-derive a number this loop already knows: both
        `read` calls above are guarded (`len(head) < _LEN.size` and `len(f.read(n)) < n` both break),
        so when control reaches here EXACTLY `_LEN.size + n` bytes were consumed, and the sum from
        `len(_MAGIC)` is the same position `tell()` would return. MEASURED on isolated scratch lakes,
        `.venv-lake` free-threaded (3.14.6, `sys._is_gil_enabled()` False), min of 3 warmed runs:
        this scan costs **76.0 -> 25.9 ms at 100k x 64 B (2.94x), 708.1 -> 240.2 ms at 1M x 64 B
        (2.95x), and 886.4 -> 366.0 ms at 1M x 500 B / 504 MB (2.42x)**, taking a full `BinLog(path)`
        construction from 1562.1 to 1041.7 ms (1.50x) at that scale -- which is 86 percent of the
        live operator lake, 586,919,858 B measured 2026-08-05, so read it as a floor that the lake
        grows past rather than as today's exact figure. RE-VERIFIED INDEPENDENTLY the same day on
        the same env (2.98x / 2.97x / 2.34x on the scan; 2.06x / 2.03x / 1.69x on construction with
        `dedup=False`), and the mechanism was confirmed by isolating what was removed: 1,000,000
        `f.tell()` calls cost 321.8 ms against 16.5 ms for the additions that replaced them, which
        accounts for the whole 356.9 ms saved at 1M records. That per-record 305 ns is a syscall on
        an already-open fd, so it is CACHE-INDEPENDENT: a cold page cache does not shrink the
        absolute saving, it only grows the denominator. The ratios above are therefore the WARM
        (optimistic) end and the milliseconds saved are the honest invariant. The
        returned `valid` was byte-identical at all three scales and at nine constructed edge cases
        (empty file, magic only, one record, clean, torn payload, torn header, zero-length frame,
        zero-length-then-data, wrong magic). Two variants were measured and REJECTED: skipping the
        payload with `f.seek()` instead of reading it is SLOWER (2.13-2.57x, because each seek
        discards the read-ahead buffer), and merging this scan with `replay()` into one pass is
        faster still (2.3x on construction) but restructures the crash-recovery path, which is not
        a change to make in passing -- it is recorded as available, not taken. TAKEN 2026-12-05 (piece
        2 fold, the owner-machine boot regression): the replay pass now happens here, and the
        truncation in the E2 decision (compose shape A, 2026-12-10). The read buffer is `_BOOT_BUF` (4 MiB), not the default 8 KiB."""
        valid, n, tags, last = len(_MAGIC), 0, [0] * 256, None
        fps = bytearray() if self.dedup else None
        with open(self.path, "rb", buffering=_BOOT_BUF) as f:
            f.seek(len(_MAGIC))
            while valid + _LEN.size <= end:
                head = f.read(_LEN.size)
                if len(head) < _LEN.size:
                    break
                (k,) = _LEN.unpack(head)
                if k == 0 or valid + _LEN.size + k > end:
                    break  # zero-length or torn payload -> stop (both undecodable)
                payload = f.read(k)
                if len(payload) < k:
                    break
                valid += _LEN.size + k  # == f.tell(); see the docstring for why it is not f.tell()
                if fps is not None:
                    fps += _fp(payload)
                tags[payload[0]] += 1
                n, last = n + 1, payload
        # E2 (d1db34cf), compose shape A: the pass read to `end`; anything on disk past `valid` (a
        # torn frame, or frames that landed after the stamp) goes to the owner-lock decision, which
        # cuts only on a scan taken under the lock and DEFERS while a goal-slot holder is alive. This
        # getsize stays DIRECT in this method (tests hook it by caller name). A clean lake pays no
        # second scan: the decision runs only on this branch.
        ok = valid >= os.path.getsize(self.path) or self._torn_tail_decision()
        return valid, n, fps, tags, last, ok

    def _torn_tail_decision(self, tries=None):
        """E2 (d1db34cf): True when the tail is clean or repaired; False when DEFERRED (still torn while another
        process holds the goal-slot sidecar; nothing truncated).

        The truncation decision is made only on a scan taken WHILE HOLDING the sidecar lock: a scan
        taken earlier cannot see a frame a cooperating holder appends before we acquire. Steps:
        (1) scan; clean -> True, no lock touched. (2) no sidecar file -> no goal holder ever
        existed: repair as before (the check never creates the file). (3) rounds, capped by `tries` AND by a wall-clock budget
        (_REPAIR_BUDGET_S): this process holds the slot (_HELD) -> repair as before; else lock_one(sidecar): acquired
        -> RE-SCAN under the lock, cut only to that fresh offset, release; held elsewhere, or
        lock_one raising OSError (fail closed: it says nothing about a holder) -> wait, then PEEK
        (never truncates; resumes from the last frame-aligned offset, so a round reads only new
        bytes): a transient mid-write frame that completed is clean. (4) bound reached and still
        torn -> False. COST, stated: waiting <= the budget, plus at most the step-1 scan, one verify
        scan and one under-lock scan, each proportional to the lake size, so on a multi-GB lake the
        real bound is a few full scans, not 1 s; paid only on the torn-and-held path. Never blocks on the OS lock. Step 1 keeps the DIRECT
        os.path.getsize call in this method (tests hook it by caller name)."""
        self._repair_error = None  # a refusal must never quote an older round's OSError
        valid = self._scan_valid()
        if valid >= os.path.getsize(self.path):
            return True
        sidecar = owner_lock_path(self.path)
        if not os.path.exists(sidecar):  # no goal holder has ever existed on this lake
            self._truncate_if_torn()
            return True
        rounds = _REPAIR_TRIES if tries is None else tries
        deadline = time.monotonic() + _REPAIR_BUDGET_S  # wall clock: the bound that is TRUE
        ino = os.stat(self.path).st_ino
        key = _owner_key(sidecar)
        for i in range(rounds):
            with _HELD_MUTEX:
                mine = key in _HELD
            if mine:  # THIS process holds the slot: repair as before
                self._truncate_if_torn()
                return True
            try:
                fh = lock_one(sidecar)
            except OSError as exc:  # fail closed: treat like "held elsewhere"
                fh = None
                self._repair_error = repr(exc)
            if fh is not None:
                try:
                    self._truncate_if_torn()  # the decision scan is taken UNDER the lock
                finally:
                    _unlock_close(fh)
                return True
            last = i + 1 >= rounds or time.monotonic() >= deadline
            if not last:
                time.sleep(_REPAIR_WAIT_S)
            valid, ino, clean = self._peek_from(valid, ino)  # reads only the NEW bytes
            # clean: the transient mid-write frame completed. One full verify scan, since the
            # resumed offset is frame-aligned only while the inode is unchanged.
            if clean and self._tail_is_clean():
                return True
            if last:
                break
        return False

    def _peek_from(self, valid, ino):
        # incremental peek: scan from the last frame-aligned offset, not from the magic. A replaced
        # (inode) or shrunk file restarts from the magic. Returns (valid, ino, clean).
        st = os.stat(self.path)
        if st.st_ino != ino or st.st_size < valid:
            valid = len(_MAGIC)
        valid = self._scan_valid(valid)
        return valid, st.st_ino, valid >= os.path.getsize(self.path)

    def _scan_valid(self, start=None):
        # the scan loop, moved verbatim; start = a frame-aligned offset to resume from
        valid = len(_MAGIC) if start is None else start
        with open(self.path, "rb") as f:
            f.seek(valid)
            while True:
                head = f.read(_LEN.size)
                if len(head) < _LEN.size:
                    break
                (n,) = _LEN.unpack(head)
                if (
                    n == 0 or len(f.read(n)) < n
                ):  # zero-length or torn payload -> stop (both undecodable)
                    break
                valid += _LEN.size + n  # == f.tell(); see _repair_torn_tail for why not f.tell()
        return valid

    def _tail_is_clean(self):
        return self._scan_valid() >= os.path.getsize(self.path)

    def _truncate_if_torn(self):
        # fresh scan, then cut to it
        valid = self._scan_valid()
        if valid < os.path.getsize(self.path):
            with open(self.path, "r+b") as f:
                f.truncate(valid)

    def _ensure_repaired(self):
        # one attempt, no wait, never latched; healed -> the boot pass re-runs (the one second scan)
        if not self._torn_tail_decision(tries=1):
            why = f" ({self._repair_error})" if self._repair_error else ""
            raise BinLogRepairDeferred(
                f"{self.path}: torn tail while the goal-slot holder is alive or unprovable{why}; "
                "write refused, reads serve the valid prefix"
            )
        self._repair_error = None
        self._load_state()

    def append(self, payload):
        """Durably append one raw-binary record (skipped if dedup and byte-identical to a stored one).
        Flush + fsync so it survives a crash. Returns True if written, False if a duplicate."""
        if not isinstance(payload, (bytes, bytearray)):
            raise TypeError("BinLog.append: payload must be bytes")
        if not payload:
            # A u32 length of 0 is how this FORMAT spells "torn frame", not "empty record":
            # replay() stops at one and _repair_torn_tail() TRUNCATES there. Writing one is
            # therefore not storing nothing, it is capping the lake -- measured 2026-08-05, five
            # records appended after an accepted append(b"") were destroyed by the next
            # construction (362 -> 188 bytes, 0/5 survived) while count() reported all eleven.
            # See PROPERTY 9 in main() for the constructed red. Refused here rather than at the
            # callers because the one durable lake is the thing being protected.
            raise ValueError(
                "BinLog.append: payload must be non-empty (a 0 length is a torn frame)"
            )
        payload = bytes(payload)
        if WRITES_OFF.get():  # persist-off funnel: nothing reaches the file
            self.skipped_writes += 1
            return False
        # A BinLog is now SHARED (substrate/home.py caches one per path, because constructing one
        # costs a full tail-repair scan plus a full replay -- 708 ms on a 425 MB lake). Shared means
        # the daemon's tick thread and its request threads can append concurrently, so the
        # check-then-write and the bookkeeping have to be one critical section: without it two
        # threads can both miss the same payload in `_seen` and write it twice, which is exactly
        # the duplicate `dedup` exists to prevent.
        with self._lock:
            if self._deferred:  # E2: never write past a deferred torn tail (heal or refuse)
                self._ensure_repaired()
            fp = _fp(payload) if self.dedup else None
            if fp is not None and fp in self._seen:
                return False
            was_current = not self.stale()  # see _restamp(): a write never blesses a stale copy
            with open(self.path, "ab") as f:
                f.write(
                    _LEN.pack(len(payload)) + payload
                )  # ONE write: a second process cannot interleave
                f.flush()  # between the length and the payload and tear a frame
                os.fsync(f.fileno())  # durable past process death
            if fp is not None:
                self._seen.add(fp)
            self._count += 1
            self._tags[payload[0]] += 1
            self._last = payload
            if was_current:  # keep stale() honest about our own writes
                self._restamp(self._stamp[2], self._stamp[0] + _LEN.size + len(payload))
        return True

    def extend(self, payloads):
        """Durably append MANY records with ONE fsync at the end -- the bulk-ingest path. The fsync, not
        the write, dominates: the self-check below measures this against per-record append() and asserts
        the speedup (~32x for 300 records there; an isolated write-only benchmark showed far more -- the
        ratio depends on the disk and the batch size, so the check asserts a floor, not a headline number).
        Same durability contract for the batch as a whole: once this returns, every record in it survives
        a crash. Skips byte-identical duplicates when dedup. Returns the number written.

        THE CROSSOVER IS N=2, MEASURED, AND THERE IS NO WIDTH AT WHICH THIS LOSES. Swept on isolated
        scratch lakes, `.venv-lake` free-threaded (3.14.6), N x `append()` against ONE `extend(N)`,
        every pair verified byte-identical on disk: N=1 **1.0x** (a tie -- one record, one fsync,
        the same call), N=2 1.9x, N=4 3.5x, N=8 7.3x, N=16 9.9x, N=32 21.3x, N=64 34.8x, N=128
        69.7x, N=256 81.6x, N=1024 346.7x, N=4096 1084x, N=10,000 1341x. Per-record cost falls
        738.8 -> 0.334 us and FLATTENS at 0.264 us/rec from N=100,000 (identical at N=1,000,000),
        which is the floor left once the fsync is fully amortised. For contrast a per-record
        `append()` measured 459.0 us/rec with the same payloads, of which **fsync is 77.9 percent**,
        open/close 13.4 percent, `os.path.getsize` 3.2 percent and the lock 0.015 percent (since
        2026-10-18 `append()` stats twice, before and after the write, and reads one tail frame;
        the breakdown was not re-measured). So the gate on batching is NOT a width -- it is the
        durability paragraph below.

        READ THE MULTIPLES AS AN ORDER, NOT AS CONSTANTS. Re-swept independently 2026-08-05 on the
        same machine and env: the SHAPE reproduced exactly -- N=1 a tie (1.00x on min, 0.99x on
        median over 60 alternating trials, so the "never loses" claim survives the single-shot
        noise that first showed 0.8x there), first win at N=2, monotone after, byte-identical on
        disk at every N -- and `append()` re-measured at 452 us/rec against the 459 above. But the
        RATIOS came in roughly half: 1.4x at N=2, 2.1x at N=4, 11.0x at N=32, 196.7x at N=1024.
        The whole difference is on the `extend()` side, which is fsync-bound and therefore a
        property of the disk's state on the day, not of this code. What is stable and load-bearing
        is the crossover (N=2), the monotonicity, and the byte-equality; a specific multiple is
        not, so do not build a threshold on one.

        WHAT BATCHING COSTS, STATED AND BOUNDED, because it is a real durability trade and not a
        free win. `append()` fsyncs per record, so a record is durable the instant its own call
        RETURNS. `extend()` fsyncs once, so NO record in the batch is durable until the whole call
        returns, and a crash before that can lose **any subset of the batch, up to all N of them**
        (the OS may have flushed some pages and not others; nothing here orders them). The bound is
        therefore the BATCH, and for a caller that accumulates records over time the window is its
        buffering interval, not its batch size. Two consequences worth naming:
          * batching is safe where the records already exist before the call -- a bulk import, a
            night's derived schema triples, a replayed corpus -- because the window is microseconds
            and the caller had nothing durable to lose during it;
          * batching is NOT safe by buffering ACROSS ticks anything whose loss breaks P4b's "a
            restart is not amnesia". Autobiographical episodes (`home.save_episode`, one record per
            wake tick) are exactly that: buffering 32 of them to earn the 21.3x above would mean a
            crash costs the brain 32 ticks of memory it believes it formed. Do not.

        LIVE CALLERS TODAY: NONE. Measured 2026-08-05 -- the only `.extend(` on a lake object
        anywhere in `src/`, `tests/` or `tools/` is `home.KnowledgeLog.extend` (which forwards
        here) and this module's own self-check, and `KnowledgeLog.extend` has no caller either. So
        the batched mechanism is built, is up to 1341x faster, and is P3 shape 1 (method never
        called) while the unbatched path is the one in use. The nearest live N-per-tick append loop
        is `engine/brain.py`'s schema induction, which calls `log.append(...)` once per derived
        triple under `budget=32` on every fourth night -- N up to 32, measured 21.3x, and it is the
        record set this paragraph's first bullet describes. Changing it is a one-line edit in a file
        this pass does not own; it is reported, not made."""
        written = grown = 0
        # SAME CRITICAL SECTION AS append(), added 2026-08-04. This method held no lock while
        # append() held one, and the justification append() gives applies here verbatim: the
        # instance is SHARED (substrate/home.py caches one per path), so an unlocked
        # check-then-write on `_seen` lets two threads both miss the same payload and store it
        # twice -- the duplicate `dedup` exists to prevent. It also did not maintain `_size`,
        # so every extend() left the cached instance permanently `stale()` and forced home._log()
        # to rebuild it (a full tail-repair scan plus a full replay) on the very next call,
        # defeating the cache the comment above it exists to justify. RE-MEASURED 2026-08-05 with
        # the conditions stated, because "708 ms on the live lake" was inherited from a comment
        # written against a 425 MB / 80,853-record lake and quoted here as a present-tense fact:
        # on the live lake as it stands TODAY (513.1 MB, 121,177 records, .venv-lake, three
        # consecutive constructions) `BinLog(path)` costs 1316 / 1420 / 1307 ms. The cost is a
        # function of lake SIZE, so quote the derivation, not the number -- it grows as the brain
        # learns, which is the direction that makes losing the cache worse over time, not better.
        if WRITES_OFF.get():  # persist-off funnel: nothing reaches the file
            self.skipped_writes += sum(1 for _ in payloads)
            return 0
        with self._lock:
            if self._deferred:
                self._ensure_repaired()
            was_current = not self.stale()  # see _restamp(): a write never blesses a stale copy
            with open(self.path, "ab") as f:
                for payload in payloads:
                    if not isinstance(payload, (bytes, bytearray)):
                        raise TypeError("BinLog.extend: every payload must be bytes")
                    if not payload:  # same torn-frame refusal as append(); see PROPERTY 9
                        raise ValueError(
                            "BinLog.extend: every payload must be non-empty (a 0 length is a torn frame)"
                        )
                    payload = bytes(payload)
                    fp = _fp(payload) if self.dedup else None
                    if fp is not None and fp in self._seen:
                        continue
                    f.write(
                        _LEN.pack(len(payload)) + payload
                    )  # ONE write per record (atomic-append friendly)
                    if fp is not None:
                        self._seen.add(fp)
                    self._tags[payload[0]] += 1
                    self._last = payload
                    written += 1
                    grown += _LEN.size + len(payload)
                if written:
                    f.flush()
                    os.fsync(f.fileno())  # ONE fsync for the whole batch
            self._count += written
            if was_current and grown:  # keep stale() honest about our own writes
                self._restamp(self._stamp[2], self._stamp[0] + grown)
        return written

    def replay(self, upto=None):
        """Yield every stored record's payload bytes, in append order. A torn trailing record (a crash
        mid-append) is detected by a short read and stops the replay cleanly -- the log never corrupts.

        THIS DOES NOT PARALLELISE, AND THAT IS A STRUCTURAL RESULT, NOT A WIDTH TO OUTGROW. Swept
        2026-08-05 on `.venv-lake` free-threaded (3.14.6, `sys._is_gil_enabled()` False, 28 cores)
        and re-run independently the same day: a sequential frame-offset scan followed by DISJOINT
        frame ranges sliced per thread, against the best serial parse, at thread counts
        {2,4,8,14,28}. Best parallel time at each width, as a fraction of serial:
        10k x 64 B **0.54x**, 100k x 64 B 0.57x, 1M x 64 B 0.53x, 100k x 500 B 0.71x,
        1M x 500 B / 504 MB **0.59x**. More threads never helped at any width. Parallel output was
        compared element-by-element against serial at every width and thread count and was
        identical, so this is a speed null and not a correctness one.
        CAUSE: each record's u32 length determines the NEXT offset, so frame parsing is inherently
        sequential; only the slice-and-copy half can be split and that half is memory-bandwidth
        bound. Adding cores does not add bandwidth. Unlike the neuron/synapse updates this build
        parallelises, there is no independence here to exploit -- so do not gate it on a width.
        THE NULL IS NOT AN ARTEFACT OF A DEAD POOL: the same threading pattern running a CPU-bound
        spin scaled 2.00x / 3.80x / 6.49x / 8.23x / 9.68x at 2 / 4 / 8 / 14 / 28 threads in the
        same process, and a per-thread start/stop witness recorded up to 27 genuinely concurrent
        workers during the replay runs. The pool runs; the work does not divide.

        ALWAYS FROM DISK (piece 2, 2026-12-05). The resident copy that served this from memory while
        `stale()` held (Phase 1a, 2026-10-17) is retired: it cost 594 B/record for the process's life.
        The walk is `replay_located`'s chunked read, so no file handle is open while a record is handed
        out, and a file replaced or shortened mid-walk raises `LakeChanged`."""
        # ONE framing walk (R1 P3 S2): the located reader, location dropped.
        for _offset, payload in self.replay_located(upto=upto):
            yield payload

    # distinct-from: substrate/lake_bridge.py::located_records -- it constructs a SECOND BinLog and yields
    #   seq=None for a BinLog record (no offsets), so it can neither supply offsets nor run live;
    #   substrate/streaming_hub.py -- reads a byte RANGE of per-channel telemetry. Sites read.
    def replay_located(self, start=None, upto=None):
        """Yield `(offset, payload)` for every stored record, in append order, where `offset` is the
        byte position of the record's FRAME (its u32 length prefix), the address `read_at` takes.
        `start` resumes at a frame boundary previously yielded (None = the first record); an offset
        that is not a boundary is the caller's error and reads garbage frames, which stop the walk
        at the first short or zero length. Same torn-frame rule as replay(): a short head, a zero
        length (a torn frame, not an empty record: pack_fact never emits 0 bytes) or a short payload
        stops cleanly, and nothing is repaired or written. `upto` = a `snapshot()` (size, inode): the
        walk ends at that size and raises LakeChanged unless the file still carries that inode and at
        least that many bytes (a compaction's passes all read the one snapshot it carries over from)."""
        if start is not None and start < len(_MAGIC):  # read_at refuses the same offset
            raise ValueError(f"start {start} is inside the {_MAGIC!r} header")
        if not os.path.exists(self.path):
            return
        # D2 (piece 2): CHUNKED, and no handle is open while a record is handed out. Each chunk is read
        # under `_lock` (re-entrant; `rewrite` holds it around `os.replace`), with the file opened, its
        # identity checked, read and closed before any record of the chunk is yielded -- so on Windows a
        # compaction can never meet an open walk on this instance, a caller that raises mid-walk leaves
        # no handle behind, and nested walks hold nothing. The walk ends at the size seen when it began
        # (the snapshot the retired resident list gave readers); records appended meanwhile are left for
        # the next walk. A replaced file (new inode) or one now shorter than that (an in-place
        # truncation, e.g. another process's torn-tail repair) raises LakeChanged rather than mixing
        # bytes from two files. Torn-frame rule unchanged: a short head, a zero length or a short payload
        # inside the snapshot stops cleanly. Residual: an in-place edit that keeps the inode and the
        # size (stale()'s own residual).
        lock = getattr(self, "_lock", None) or contextlib.nullcontext()  # bare __new__: no lock
        end = inode = None
        pos = buf_at = None
        buf = b""
        while True:
            with lock:
                try:
                    with open(self.path, "rb") as f:
                        st = os.fstat(f.fileno())
                        if inode is None:
                            if f.read(len(_MAGIC)) != _MAGIC:
                                return
                            inode, end = st.st_ino, st.st_size
                            if upto is not None:
                                if st.st_ino != upto[1] or st.st_size < upto[0]:
                                    raise LakeChanged(f"{self.path}: not the snapshot's file")
                                end = upto[0]
                            pos = buf_at = len(_MAGIC) if start is None else start
                        elif st.st_ino != inode or st.st_size < end:
                            raise LakeChanged(f"{self.path}: replaced or truncated during a walk")
                        f.seek(buf_at + len(buf))
                        more = f.read(max(0, min(_CHUNK, end - buf_at - len(buf))))
                except FileNotFoundError:
                    if inode is None:
                        return
                    raise LakeChanged(f"{self.path}: removed during a walk") from None
            buf = buf + more if buf else more
            i, n_buf = pos - buf_at, len(buf)
            while i + _LEN.size <= n_buf:
                (n,) = _LEN.unpack_from(buf, i)
                if n == 0:
                    return  # a torn frame, not an empty record
                if i + _LEN.size + n > n_buf:
                    break  # the frame continues in the next chunk
                yield pos, buf[i + _LEN.size : i + _LEN.size + n]
                pos += _LEN.size + n
                i += _LEN.size + n
            if not more:
                return  # end of the snapshot: whatever is left is a torn frame
            buf, buf_at = buf[i:], pos

    def read_at(self, offset):
        """The payload of the frame starting at byte `offset` (a `replay_located` offset), or None
        when the frame is torn or empty. An offset inside the magic header is refused."""
        if offset < len(_MAGIC):
            raise ValueError(f"offset {offset} is inside the {_MAGIC!r} header")
        with open(self.path, "rb") as f:
            f.seek(offset)
            head = f.read(_LEN.size)
            if len(head) < _LEN.size:
                return None
            (n,) = _LEN.unpack(head)
            if n == 0:
                return None
            payload = f.read(n)
            return payload if len(payload) == n else None

    def count(self):
        """Number of records stored (O(1) maintained counter -- polled per round/request by daemons)."""
        return self._count

    def tag_count(self, tag):
        """C2: records whose first byte is `tag` (an int), O(1): maintained by construction, writes,
        catch_up() and rewrite(), so a view need not walk the lake to count its own records."""
        return self._tags[tag]

    def snapshot(self):
        """(size, inode) of the file now: the bound a compaction walks to and carries over from."""
        st = os.stat(self.path)
        return st.st_size, st.st_ino

    def catch_up(self):
        """C4: adopt records another writer APPENDED instead of rebuilding the whole instance. True only
        if the file kept its inode, grew, still holds this instance's last frame exactly at the old end,
        and the new bytes are whole frames ending exactly at the new end; then their fingerprints, counts
        and the last payload are taken and the stamp moves. Anything else (a rewrite, an in-place edit, a
        shrink, a torn or half-written tail, a change while reading) returns False and the caller
        rebuilds, so `_repair_torn_tail` runs exactly as before. Residual: stale()'s own (an in-place edit
        of an earlier record that keeps inode and size)."""
        with self._lock:
            try:
                first = self._fingerprint()
                size0, _mt0, ino0 = self._stamp
                if first[2] != ino0 or first[0] <= size0:
                    return False
                last = self._last
                with open(self.path, "rb") as f:
                    if last is not None:
                        f.seek(size0 - _LEN.size - len(last))
                        if f.read(_LEN.size) != _LEN.pack(len(last)) or f.read(len(last)) != last:
                            return False
                    f.seek(size0)
                    tail = f.read(first[0] - size0)
                if self._fingerprint() != first:
                    return False
            except OSError:
                return False
            new, i = [], 0
            while i < len(tail):
                if i + _LEN.size > len(tail):
                    return False
                (n,) = _LEN.unpack_from(tail, i)
                if n == 0 or i + _LEN.size + n > len(tail):
                    return False  # torn or half-written: the rebuild repairs it
                new.append(tail[i + _LEN.size : i + _LEN.size + n])
                i += _LEN.size + n
            for payload in new:
                if self.dedup:
                    self._seen.add(_fp(payload))
                self._tags[payload[0]] += 1
            self._count += len(new)
            self._last = new[-1]
            self._stamp = first
            return True

    def rewrite(self, survivors, *, since=None):
        """LOG COMPACTION -- atomically rewrite the whole log to exactly `survivors` (an iterable of payload
        bytes, in the order given). This is the mechanism the brain's SLEEP consolidation uses to PRUNE +
        CONSOLIDATE the durable lake: replay -> a policy selects/merges survivors -> rewrite. Atomic (temp
        file + fsync + os.replace), so a crash mid-compaction leaves the OLD log intact -- never a half lake.
        Returns the new record count.

        NOTE FOR CALLERS THAT CACHE ANYTHING DERIVED FROM THIS LOG: `_stamp` (`_size` until
        2026-10-18) is re-taken here, so `stale()` deliberately reports False after a rewrite --
        this instance IS current, it is the one that wrote the file (unless another writer touched
        the file between the swap and the stat; then the stamp is kept and `stale()` stays True). A
        caller that hung a derived index off this instance therefore gets no signal that the records
        it was built from are gone, and has to drop it itself; `home.KnowledgeLog.consolidate` does
        exactly that for its `_snn_state_index`. Clearing it here instead would be the wrong side of
        the boundary -- a payload is opaque bytes to BinLog, and it stays that way."""
        # E2 (compose shape A, A+B condition 2): a deferred instance heals or refuses BEFORE any temp
        # file exists. NARROWS ONLY: healing here does not make the caller's survivors current; a lost
        # update by any rewrite stays out of scope (the design's item 3), as for a healthy instance.
        with self._lock:
            if self._deferred:
                self._ensure_repaired()
        # M1 (piece 2, 2026-12-05): STREAMED. `survivors` may be any iterable, a walk of this log
        # included; nothing is listed. Fingerprints, counts and the last payload are built as the temp
        # file is written; the old ones serve dedup until the swap succeeds (peak about 32 B/record).
        #
        # since=None: written under `_lock` start to finish, as before (an append waits and lands on
        # the new file). since=snapshot(): the caller's survivors were read from the file as it stood at
        # that (size, inode); they are written WITHOUT the lock (a compaction must not stall every write
        # for a whole walk), and then, under `_lock`, every whole frame appended past that size -- by this
        # instance, another instance (GoalStore's dedup=False one) or another process -- is copied onto
        # the end of the new file before the swap (TAIL CARRY-OVER). That closes the hole where a record
        # appended between the read and the replace was durably written and then dropped. A file that
        # changed inode or shrank since the snapshot aborts the compaction (LakeChanged, lake untouched).
        if (
            WRITES_OFF.get()
        ):  # persist-off funnel: a compaction is a write; the lake is left as it is
            self.skipped_writes += 1
            return self._count
        fd, tmp = tempfile.mkstemp(
            dir=os.path.dirname(self.path) or ".",
            prefix=os.path.basename(self.path) + ".",
            suffix=".compact.tmp",
        )
        fps = bytearray() if self.dedup else None
        acc = {"n": 0, "tags": [0] * 256, "last": None}

        def write_all(f, items):
            for p in items:
                p = bytes(p)
                if not p:  # same torn-frame refusal as append()/extend(); see PROPERTY 9
                    raise ValueError(
                        "BinLog.rewrite: every payload must be non-empty (a 0 length is a torn frame)"
                    )
                f.write(_LEN.pack(len(p)) + p)
                if fps is not None:
                    fps.extend(_fp(p))
                acc["tags"][p[0]] += 1
                acc["n"] += 1
                acc["last"] = p

        def carried_tail():
            st = os.stat(self.path)
            if st.st_ino != since[1] or st.st_size < since[0]:
                raise LakeChanged(f"{self.path}: replaced or truncated during a compaction")
            with open(self.path, "rb") as g:
                g.seek(since[0])
                tail = g.read(st.st_size - since[0])
            i = 0
            while i + _LEN.size <= len(tail):
                (n,) = _LEN.unpack_from(tail, i)
                if n == 0 or i + _LEN.size + n > len(tail):
                    return  # a torn final frame is what _repair_torn_tail would cut: not copied
                yield tail[i + _LEN.size : i + _LEN.size + n]
                i += _LEN.size + n

        f = os.fdopen(fd, "wb")
        try:
            f.write(_MAGIC)
            if since is not None:
                write_all(f, survivors)  # outside the lock
            # UNDER THE SAME LOCK as append()/extend(), added 2026-08-04: an append landing between
            # building `tmp` and the os.replace was written to the file this call REPLACES, so it was
            # durably written and then durably destroyed. since=None closes that by holding the lock
            # for the whole write; since=snapshot() by the carry-over below.
            with self._lock:
                if since is None:
                    write_all(f, survivors)
                else:
                    write_all(f, carried_tail())
                f.flush()
                os.fsync(f.fileno())
                published = os.fstat(f.fileno())  # the identity and extent the path will carry
                f.close()
                self._replace(tmp)
                self._seen = _Fingerprints.from_buffer(fps) if self.dedup else None
                self._count = acc["n"]
                self._tags = acc["tags"]
                self._last = acc["last"]
                self._restamp(published.st_ino, published.st_size)
        # BaseException: ENOSPC, a refused swap or an interrupt must not leave a lake-sized temp
        # file behind (unique names pile up)
        except BaseException:
            f.close()
            try:
                os.remove(tmp)
            except OSError:
                pass
            raise
        return self._count


# consolidates: learn_daemon.py (merge) -- _lock_one moved here verbatim; the daemon imports it
def lock_one(path):
    """Take an OS-level exclusive lock on `path`, or return None. The OS releases it on exit OR crash,
    so there are no stale PID files to reap."""
    fh = open(path, "a+")
    try:
        if os.name == "nt":
            import msvcrt

            msvcrt.locking(fh.fileno(), msvcrt.LK_NBLCK, 1)
        else:
            import fcntl

            fcntl.flock(fh.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        fh.close()
        return None
    return fh


# distinct-from: growth/learning_progress.py -- that folds goal frames; this names the slot sidecar and its registry key
# ---- the torn-tail repair guard: constants, exception, the two shared name rules ---------------
_REPAIR_TRIES = 100  # round cap; the wall-clock budget below is the bound that holds
_REPAIR_BUDGET_S = 1.0  # waiting budget, under home._LOG_LOCK, only when torn AND held
_REPAIR_WAIT_S = 0.01


class BinLogRepairDeferred(OSError):
    pass  # a write was refused: torn tail while a goal-slot holder may be mid-write


def owner_lock_path(lake_path):
    # the one name rule for the sidecar (Brain and the repair both use it)
    return lake_path + ".owner.lock"


def _owner_key(path):
    # the one registry-key rule (acquire_owner and the repair's in-process check)
    return os.path.normcase(os.path.realpath(path))


# ---- the cross-process goal-stream writer slot: one OS byte lock per lake, shared in-process --
# distinct-from: learn_daemon.py -- the daemon takes its two locks directly; this registry sits ON
# lock_one (refcount, tokens, size-0 check) and is the only caller that needs in-process sharing.
_HELD_MUTEX = threading.Lock()  # held across the registry lookup AND the lock_one call
OWNER_HELD = "held by another handle or process"
_HELD = {}  # normalised path -> [file handle, refcount]; touched ONLY under _HELD_MUTEX


class _OwnerToken:
    __slots__ = ("key", "released")

    def __init__(self, key):
        self.key = key
        self.released = False


def _unlock_close(fh):
    # Unlock then close; an unlock OSError is returned (recorded), the close always runs.
    try:
        # NO seek: the lock sits at the position lock_one left (byte 0 of an empty file, EOF of a
        # non-empty one), and nothing here moves it, so the unlock hits the byte that was locked.
        if os.name == "nt":
            import msvcrt

            msvcrt.locking(fh.fileno(), msvcrt.LK_UNLCK, 1)
        else:
            import fcntl

            fcntl.flock(fh.fileno(), fcntl.LOCK_UN)
    except OSError as exc:
        return str(exc)
    finally:
        fh.close()
    return None


def acquire_owner(path):
    """(token, None) when this process holds the lock on `path`, else (None, reason).

    Two acquirers in one process share ONE OS handle (refcounted; an OS byte lock conflicts
    between two handles of one process), each with its own token. Never raises for a lock reason."""
    key = _owner_key(path)
    with _HELD_MUTEX:
        entry = _HELD.get(key)
        if entry is None:
            try:
                fh = lock_one(path)
            except OSError as exc:
                return None, f"cannot open the lock file ({exc})"
            if fh is None:
                return None, OWNER_HELD
            try:
                size = os.fstat(fh.fileno()).st_size
            except OSError as exc:
                _unlock_close(fh)
                return None, f"cannot stat the lock file ({exc})"
            if size != 0:  # every opener must lock the same byte
                _unlock_close(fh)
                return None, "lock file is not empty"
            entry = _HELD[key] = [fh, 0]
        entry[1] += 1
        return _OwnerToken(key), None


def release_owner(token):
    """Drop one token's hold (idempotent; None is a no-op). NEVER raises: returns the unlock
    error text when the OS unlock failed (the handle is still closed and the key deleted)."""
    if token is None:
        return None
    with _HELD_MUTEX:
        if token.released:
            return None
        token.released = True
        entry = _HELD.get(token.key)
        if entry is None:
            return None
        entry[1] -= 1
        if entry[1] > 0:
            return None
        del _HELD[token.key]
        return _unlock_close(entry[0])


# ---- compact RAW-BINARY serialization of a knowledge fact (NOT JSON) --------------------------------
def _s(x):
    b = str(x).encode("utf-8")
    return _LEN.pack(len(b)) + b


def _read_s(buf, i):
    (n,) = _LEN.unpack_from(buf, i)
    i += _LEN.size
    return buf[i : i + n].decode("utf-8"), i + n


def pack_fact(rec):
    """Serialize a fact {cue:[str], answer:str, triple?:[s,r,o], src?:str} to RAW BINARY bytes."""
    cue = [str(c) for c in rec.get("cue", [])]
    trip = [str(t) for t in (rec.get("triple") or [])]
    out = struct.pack("<B", len(cue)) + b"".join(_s(c) for c in cue)
    out += _s(rec.get("answer", ""))
    out += struct.pack("<B", len(trip)) + b"".join(_s(t) for t in trip)
    out += _s(rec.get("src", ""))
    return out


def pack_episode(episode):
    """Serialize an episode dict {role: filler, ...} to RAW BINARY bytes.

    Episodes are role=filler slot maps (who/what/where/when/affect), not facts, so they get their
    own encoding rather than being bent into pack_fact's cue/answer/triple shape. Slots are written
    in SORTED order so the same episode always produces the same bytes -- BinLog dedups on the
    payload, and an unstable field order would store the same memory repeatedly.
    """
    slots = sorted((str(k), str(v)) for k, v in dict(episode).items())
    out = struct.pack("<B", min(len(slots), 255))
    for k, v in slots[:255]:
        out += _s(k) + _s(v)
    return out


def unpack_episode(payload):
    """Inverse of pack_episode: raw binary bytes -> {role: filler, ...}."""
    i = 0
    (n,) = struct.unpack_from("<B", payload, i)
    i += 1
    out = {}
    for _ in range(n):
        k, i = _read_s(payload, i)
        v, i = _read_s(payload, i)
        out[k] = v
    return out


def episode_slot(payload, key):
    """The value of slot `key` in a pack_episode payload, or None if absent, WITHOUT decoding the other
    slots: pack_episode writes slots sorted by key, and UTF-8 byte order is code-point order, so the
    scan stops at the first key past `key`. Raises like unpack_episode on malformed bytes."""
    want = key.encode("utf-8")
    i = 0
    (n,) = struct.unpack_from("<B", payload, i)
    i += 1
    for _ in range(n):
        (kn,) = _LEN.unpack_from(payload, i)
        k = payload[i + _LEN.size : i + _LEN.size + kn]
        if len(k) != kn:
            raise ValueError("truncated episode slot")
        i += _LEN.size + kn
        (vn,) = _LEN.unpack_from(payload, i)
        if k == want:
            v = payload[i + _LEN.size : i + _LEN.size + vn]
            if len(v) != vn:
                raise ValueError("truncated episode slot")
            return v.decode("utf-8")
        if k > want:
            return None
        i += _LEN.size + vn
    return None


def unpack_fact(payload):
    """Inverse of pack_fact: raw binary bytes -> {cue, answer, triple?, src?}."""
    i = 0
    (ncue,) = struct.unpack_from("<B", payload, i)
    i += 1
    cue = []
    for _ in range(ncue):
        s, i = _read_s(payload, i)
        cue.append(s)
    answer, i = _read_s(payload, i)
    (ntrip,) = struct.unpack_from("<B", payload, i)
    i += 1
    trip = []
    for _ in range(ntrip):
        s, i = _read_s(payload, i)
        trip.append(s)
    src, i = _read_s(payload, i)
    rec = {"cue": cue, "answer": answer}
    if trip:
        rec["triple"] = trip
    if src:
        rec["src"] = src
    return rec


# ---- dense float arrays (SNN weights / thresholds / decay rates / prototypes) as float16 RAW BINARY ----
def pack_array(floats):
    """Serialize a dense float array to RAW BINARY as float16 (IEEE-754 half precision, stdlib struct
    'e') -- HALVES the SSD size vs float32 for maximum sequential read, at a small precision cost. LOSSY:
    fine for STORING learned weights / prototypes / thresholds; keep float32 during active training. Layout:
    [u32 count][count x 2-byte half]. Out-of-range values are CLAMPED to the float16 limits (already a
    lossy store) so one big/inf/nan weight cannot raise OverflowError mid-write and diverge facts from
    prototypes -- storing a saturated prototype beats crashing the develop loop."""
    lim = 65504.0
    a = [
        0.0 if x != x else lim if x > lim else -lim if x < -lim else float(x)
        for x in map(float, floats)
    ]
    return _LEN.pack(len(a)) + struct.pack(f"<{len(a)}e", *a)


def unpack_array(payload):
    """Inverse of pack_array: raw float16 binary bytes -> list[float] (widened back to python float)."""
    (n,) = _LEN.unpack_from(payload, 0)
    return list(struct.unpack_from(f"<{n}e", payload, _LEN.size))


def main():
    import shutil
    import subprocess
    import sys
    import tempfile

    work = tempfile.mkdtemp(prefix="snn_binlog_")
    path = os.path.join(work, "knowledge.bin")
    src_root = os.path.dirname(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    )  # .../src
    try:
        print("=" * 74)
        print("BINLOG -- raw-binary, append-only, durable knowledge log on the SSD")
        print("=" * 74)

        # ---- PROPERTY 1: fact packs to RAW BINARY and round-trips byte-exact ----
        fact = {
            "cue": ["capital", "france"],
            "answer": "paris.",
            "triple": ["france", "capital", "paris"],
            "src": "world-kb",
        }
        blob = pack_fact(fact)
        assert isinstance(blob, bytes) and unpack_fact(blob) == fact, (
            "fact must round-trip through raw binary"
        )

        # ---- PROPERTY 2: durable append + replay (a fresh reader reloads from disk) ----
        log = BinLog(path)
        log.append(pack_fact(fact))
        log.append(pack_fact({"cue": ["capital", "japan"], "answer": "tokyo."}))
        first = [
            unpack_fact(p)["answer"] for p in BinLog(path).replay()
        ]  # a FRESH reader, no shared RAM

        # ---- PROPERTY 3: REAL cross-process binary never-forget ----
        # A SEPARATE python process appends a packed fact; then THIS process replays it from the binary file.
        child = (
            f"import sys; sys.path.insert(0, {src_root!r})\n"
            "from snn_data_lake.substrate.binlog import BinLog, pack_fact\n"
            f"BinLog({path!r}).append(pack_fact({{'cue': ['largest','planet'], 'answer': 'jupiter.'}}))\n"
        )
        rc = subprocess.run([sys.executable, "-c", child]).returncode
        after = [unpack_fact(p) for p in BinLog(path).replay()]  # reload EVERYTHING from binary

        # ---- PROPERTY 4: raw bytes on disk (magic header; NOT text/JSON) ----
        with open(path, "rb") as f:
            raw = f.read()
        starts_binary = raw[:8] == _MAGIC
        is_not_json = not raw.lstrip().startswith(b"{")

        # ---- PROPERTY 5: dedup keeps it lean ----
        dup_written = BinLog(path).append(pack_fact(fact))

        answers = [r["answer"] for r in after]
        print(f"raw file magic     : {raw[:8]!r}  ({len(raw)} bytes, binary)")
        print(f"in-process append  : {first}")
        print(f"child process      : appended 'jupiter.' in a SEPARATE python (rc={rc})")
        print(f"after restart      : {answers}  <- reloaded purely from the raw-binary file")
        print(f"dedup re-append    : wrote={dup_written} (False = duplicate skipped)")
        print("=" * 74)

        assert first == ["paris.", "tokyo."], "in-process binary append+replay lost a fact"
        assert rc == 0, f"child process failed to append (rc={rc})"
        assert answers == ["paris.", "tokyo.", "jupiter."], (
            f"cross-process BINARY never-forget FAILED: expected 3 facts across 2 processes, got {answers}"
        )
        assert after[0] == fact, "the first fact must reload byte-exact (triple + src preserved)"
        assert starts_binary and is_not_json, (
            "the on-disk knowledge must be RAW BINARY (magic header, not JSON)"
        )
        assert dup_written is False and BinLog(path).count() == 3, (
            "dedup failed: a duplicate grew the lean log"
        )
        # torn-write tolerance: append a truncated record tail, replay must still return the 3 good records.
        with open(path, "ab") as f:
            f.write(_LEN.pack(999))  # claim 999 bytes then write only a few -> torn
            f.write(b"xy")
        assert BinLog(path).count() == 3, (
            "a torn trailing record must be ignored, not corrupt the replay"
        )
        # CRASH-RECOVERY: after the torn tail, a NEW append (next boot) must survive replay -- the torn
        # frame must be REPAIRED (truncated) at construction, not left to orphan every future record.
        recovered = BinLog(path)  # __init__ repairs the torn tail
        recovered.append(pack_fact({"cue": ["berlin"], "answer": "berlin."}))
        after = [unpack_fact(p)["answer"] for p in BinLog(path).replay()]
        assert "berlin." in after and len(after) == 4, (
            "a fact appended AFTER a crash-torn tail was orphaned -- never-forget must survive a crash"
        )
        # a ZEROED length prefix (torn write that flushed the header only) is a torn frame, not an empty
        # record -- replay must STOP at it, not yield an undecodable b"" that crashes unpack_fact.
        with open(path, "ab") as f:
            f.write(_LEN.pack(0))
        assert BinLog(path).count() == 4 and all(len(p) > 0 for p in BinLog(path).replay()), (
            "a zero-length frame must be treated as torn (stop), never yielded as an empty record"
        )
        # float16 pack clamps out-of-range instead of raising, so one huge weight can't crash a develop run
        assert unpack_array(pack_array([1e9, -1e9, float("nan")])) == [65504.0, -65504.0, 0.0], (
            "pack_array must clamp out-of-range / non-finite values, not raise OverflowError"
        )

        # ---- PROPERTY 6: extend() bulk-writes with ONE fsync and is MUCH faster than per-record append ----
        import time as _t

        bulk = [
            pack_fact({"cue": ["bulk", str(i)], "answer": f"bulk fact {i}."}) for i in range(300)
        ]
        p_a = os.path.join(work, "bulk_append.bin")
        p_e = os.path.join(work, "bulk_extend.bin")
        t0 = _t.time()
        la = BinLog(p_a)
        for b in bulk:
            la.append(b)  # fsync EVERY record
        t_append = _t.time() - t0
        t0 = _t.time()
        n_ext = BinLog(p_e).extend(bulk)  # ONE fsync for the batch
        t_extend = _t.time() - t0
        assert n_ext == len(bulk) and BinLog(p_e).count() == len(bulk), (
            "extend must write every record"
        )
        assert [unpack_fact(p) for p in BinLog(p_e).replay()] == [
            unpack_fact(p) for p in BinLog(p_a).replay()
        ], "extend must produce a byte-identical log to append"
        assert BinLog(p_e).extend(bulk) == 0, "extend must skip duplicates when dedup is on"
        speedup = t_append / max(t_extend, 1e-9)
        print(
            f"bulk ingest        : append {t_append * 1000:.0f} ms vs extend {t_extend * 1000:.1f} ms "
            f"for {len(bulk)} records ({speedup:.0f}x) -- one fsync, not {len(bulk)}"
        )
        assert speedup > 5, (
            f"extend must be much faster than per-record append (only {speedup:.1f}x)"
        )

        # ---- PROPERTY 7: dense weights/thresholds packed as float16 -> HALF the float32 bytes, round-trips ----
        import array as _arr

        w = [0.1, -0.5, 1.25, 3.14159, -2.71828, 0.0, 100.5, -0.001]
        pk = pack_array(w)
        back = unpack_array(pk)
        f32_bytes = len(_arr.array("f", w).tobytes())  # what float32 would cost
        assert len(back) == len(w) and all(abs(a - b) < 0.06 for a, b in zip(back, w)), (
            "float16 array must round-trip within half-precision tolerance"
        )
        assert len(pk) - _LEN.size == 2 * len(w) and (len(pk) - _LEN.size) * 2 == f32_bytes, (
            f"float16 packing must be HALF of float32 ({len(pk) - _LEN.size} vs {f32_bytes} bytes)"
        )
        print(
            f"float16 weights    : {len(w)} floats -> {len(pk) - _LEN.size} B (float32 would be {f32_bytes} B; halved)"
        )

        # ---- PROPERTY 8: ONE BinLog, MANY THREADS -- append() is one critical section -----------
        # `self._lock` has guarded append()/extend()/rewrite() since 2026-08-04 and NOTHING in this
        # tree could fail if it were deleted. `substrate/home.py` carries a race probe, but it
        # covers `_LOG_LOCK` -- the CACHE that decides how many BinLog objects exist -- and passes
        # with a single shared instance whose own writer is unguarded. This is the criterion for
        # the WRITER, and P8's rule is why it is here: an unmeasured guard on the one durable store
        # is a claim, not a mechanism.
        #
        # REACHABLE RED, CONSTRUCTED AND RUN 2026-08-05 on the free-threaded `.venv-lake` (3.14.6,
        # `sys._is_gil_enabled()` False, 28 cores), 40 trials x 16 threads on isolated scratch
        # lakes, with `self._lock` swapped for a no-op context manager:
        #     append: 40/40 trials stored the SAME payload more than once (worst 5 copies on disk),
        #             and 40/40 had `_count` disagree with the lake (`+=` is not atomic);
        #     extend: 0/40 duplicated -- ONE record per call leaves almost no window -- but 3/40
        #             still lost a `_count` update, so its lock is load-bearing on a narrower
        #             observable rather than on none.
        # With the lock held: 0/40 and 0/40, both modes. That asymmetry is why the assert below
        # tests append() and checks BOTH the lake and the counter.
        #
        # The flakiness can only produce a FALSE NEGATIVE (miss a broken lock), never a false
        # positive: with the lock held, one record is the invariant and not the likely outcome. A
        # green here is weak evidence; a red is conclusive. The measured per-trial red rate is
        # 40/40, so the trial count is small on purpose -- it buys margin, not sensitivity.
        _LOCK_TRIALS, _LOCK_THREADS = 6, 12
        for _trial in range(_LOCK_TRIALS):
            race_path = os.path.join(work, f"lock_race{_trial}.bin")
            shared = BinLog(race_path, dedup=True)
            victim = pack_fact({"cue": ["race", str(_trial)], "answer": "written exactly once."})
            gate = threading.Barrier(_LOCK_THREADS)

            def _racer(log=shared, v=victim, g=gate):
                g.wait()  # release every thread together, so the window is actually contended
                log.append(v)

            threads = [threading.Thread(target=_racer) for _ in range(_LOCK_THREADS)]
            for t in threads:
                t.start()
            for t in threads:
                t.join()
            on_disk = sum(1 for p in BinLog(race_path).replay() if p == victim)
            assert on_disk == 1, (
                f"trial {_trial}: {_LOCK_THREADS} threads appending one payload to ONE BinLog "
                f"stored it {on_disk} times -- the check-then-write on _seen is not a critical "
                "section, so dedup does not hold and the one durable lake carries duplicates"
            )
            assert shared.count() == 1, (
                f"trial {_trial}: the lake holds 1 record but count() reports {shared.count()} -- "
                "`_count += 1` lost an update, so an O(1) counter the daemon polls per round "
                "disagrees with the store it describes"
            )
        print(
            f"concurrent append  : {_LOCK_TRIALS} trials x {_LOCK_THREADS} threads on ONE BinLog "
            f"-> 1 record, count()==1 (dedup + counter held under free threading)"
        )

        # ---- PROPERTY 9: the WRITER must refuse a zero-length payload ---------------------------
        # A u32 length of 0 is how this format spells "torn frame": replay() stops at one and
        # _repair_torn_tail() TRUNCATES there. The torn-tail checks above test that from the
        # CORRUPTION side -- an externally written zero prefix must stop a replay. Nothing tested
        # the other side, that BinLog's own writer cannot MAKE one, and until 2026-08-05 it could.
        #
        # REACHABLE RED, CONSTRUCTED AND RUN 2026-08-05 with the two guards removed, isolated
        # scratch lake: 5 real records, then append(b"") -> returned True (a durable-write claim),
        # then 5 more real records. count() reported 11; a fresh reader replayed 5; the next
        # construction truncated the file 362 -> 188 bytes and 0/5 of the records written after
        # the empty one survived. extend([...b"" in the middle...]) lost 4 of 7 the same way.
        # With the guards in place both calls raise and nothing reaches the file. That is P4b's
        # "a restart is not amnesia" failing on a write the API ACCEPTED, which is why the refusal
        # belongs at the writer and not in a caller's docstring.
        #
        # LATENT, NOT LIVE, AND SAID PLAINLY: no caller can hit it today -- every home.py record
        # carries a 1-byte type tag and the smallest packer output (pack_episode({})) is 1 byte --
        # so this closes a hole in the store rather than fixing an observed loss.
        p_zero = os.path.join(work, "zero_len.bin")
        zl = BinLog(p_zero)
        for i in range(3):
            zl.append(pack_fact({"cue": ["keep", str(i)], "answer": f"keep {i}."}))
        for label, call in (
            ("append", lambda: zl.append(b"")),
            ("extend", lambda: zl.extend([b""])),
        ):
            try:
                call()
                refused = False
            except ValueError:
                refused = True
            assert refused, (
                f"BinLog.{label} accepted a ZERO-LENGTH payload. That frame is indistinguishable "
                "from a torn write, so replay() stops at it and the next construction TRUNCATES "
                "the lake there -- every record appended afterwards is destroyed while count() "
                "still reports them. The one durable lake must refuse the write, not absorb it"
            )
        zl.append(pack_fact({"cue": ["after"], "answer": "after the refusal."}))
        kept = [unpack_fact(p)["answer"] for p in BinLog(p_zero).replay()]
        assert len(kept) == 4 and kept[-1] == "after the refusal." and zl.count() == 4, (
            f"a refused zero-length payload must leave the lake untouched: expected 4 records with "
            f"the post-refusal one last, got {kept} and count()={zl.count()}"
        )
        print(
            f"zero-length payload: append/extend both refuse it; lake intact at {len(kept)} records "
            f"(a 0 length prefix is a torn frame, so writing one caps the log)"
        )

        print(
            "self-check OK: knowledge is serialized to RAW BINARY (struct+utf8, not JSON), appended durably "
            "(fsync), and a fact written in one process is REPLAYED in a separate process from the binary file "
            "(never forgotten across a restart); byte-exact round-trip incl. triple/src; dedup keeps it lean; "
            "a torn trailing write is ignored. This is the SSD raw-binary knowledge store."
        )
    finally:
        shutil.rmtree(work, ignore_errors=True)
    return 0


if __name__ == "__main__":
    main()
