"""Bounded boot piece 2 (docs/JOURNAL_OUT_OF_MEMORY_DESIGN.md r2): the lake leaves memory.

D1 fingerprint dedup, D2 chunked walk with no handle across a yield, D3 one last payload for
stale(), C2 per-tag counts, C4 catch-up instead of a rebuild, M1 streamed compaction with tail
carry-over, M2 bounded `load_episodes(limit)`. Each check names the failure it would catch."""

import os
import random
import struct
import threading

import pytest

import snn_data_lake.substrate.binlog as bl
from snn_data_lake.substrate import home
from snn_data_lake.substrate.binlog import _LEN, _MAGIC, BinLog, LakeChanged


def _raw_append(p, payload):
    with open(p, "ab") as g:
        g.write(_LEN.pack(len(payload)) + payload)


def _reference_walk(p):
    """The pre-piece-2 disk walk, verbatim in behaviour: one open handle, read to EOF."""
    out = []
    with open(p, "rb") as f:
        if f.read(len(_MAGIC)) != _MAGIC:
            return out
        while True:
            head = f.read(_LEN.size)
            if len(head) < _LEN.size:
                break
            (n,) = _LEN.unpack(head)
            if n == 0:
                break
            payload = f.read(n)
            if len(payload) < n:
                break
            out.append(payload)
    return out


def _bare(p):
    log = BinLog.__new__(BinLog)  # no constructor: no repair, so torn files stay torn
    log.path = p
    return log


# ---- D2: the chunked walk ---------------------------------------------------------------------


@pytest.mark.parametrize("chunk", [1, 3, 7, 64, 1 << 22])
def test_chunked_walk_equals_the_reference_walk(tmp_path, monkeypatch, chunk):
    """Frames that span chunk boundaries, at every chunk size, read exactly as before."""
    monkeypatch.setattr(bl, "_CHUNK", chunk)
    rng = random.Random(4100 + chunk)
    p = str(tmp_path / "lake.bin")
    with open(p, "wb") as f:
        f.write(_MAGIC)
        for _ in range(200):
            payload = bytes(rng.randrange(256) for _ in range(rng.randrange(1, 40)))
            f.write(_LEN.pack(len(payload)) + payload)
    assert list(_bare(p).replay()) == _reference_walk(p)
    located = list(_bare(p).replay_located())
    assert [pl for _o, pl in located] == _reference_walk(p)
    assert all(_bare(p).read_at(o) == pl for o, pl in located)
    mid = located[57][0]
    assert list(_bare(p).replay_located(start=mid)) == located[57:]


@pytest.mark.parametrize(
    "tail",
    [
        b"",  # magic only
        _LEN.pack(3) + b"one",  # one record
        _LEN.pack(3) + b"one" + _LEN.pack(9) + b"tor",  # torn payload
        _LEN.pack(3) + b"one" + b"\x05\x00",  # torn header
        _LEN.pack(3) + b"one" + _LEN.pack(0),  # zero-length frame
        _LEN.pack(0) + _LEN.pack(3) + b"two",  # zero-length, then data
        _LEN.pack(3) + b"one" + _LEN.pack(3) + b"two",  # clean
    ],
)
@pytest.mark.parametrize("chunk", [2, 1 << 22])
def test_framing_edge_cases_match_the_reference(tmp_path, monkeypatch, tail, chunk):
    monkeypatch.setattr(bl, "_CHUNK", chunk)
    p = str(tmp_path / "lake.bin")
    with open(p, "wb") as f:
        f.write(_MAGIC + tail)
    assert list(_bare(p).replay()) == _reference_walk(p)


def test_empty_and_wrong_magic_files_yield_nothing(tmp_path):
    open(p := str(tmp_path / "empty.bin"), "wb").close()
    assert list(_bare(p).replay()) == []
    with open(q := str(tmp_path / "other.bin"), "wb") as f:
        f.write(b"NOTALAKE" + _LEN.pack(1) + b"x")
    assert list(_bare(q).replay()) == []
    assert list(_bare(str(tmp_path / "missing.bin")).replay()) == []


def _open_handles_on(p):
    """Handles this process holds on `p`. Linux counts them in /proc; elsewhere (Windows, where the
    collision lives) the lake is renamed away and back: CPython opens without FILE_SHARE_DELETE, so
    a rename fails while any handle is open, and a failure counts as one."""
    if os.path.isdir("/proc/self/fd"):
        target, n = os.path.realpath(p), 0
        for fd in os.listdir("/proc/self/fd"):
            try:
                n += os.path.realpath(os.readlink(f"/proc/self/fd/{fd}")) == target
            except OSError:
                pass
        return n
    if os.name != "nt":
        pytest.skip("needs /proc (Linux) or Windows rename semantics to see an open handle")
    try:
        os.replace(p, p + ".probe")
    except PermissionError:
        return 1
    os.replace(p + ".probe", p)
    return 0


def test_no_handle_is_open_while_a_record_is_handed_out(tmp_path, monkeypatch):
    """The Windows compaction collision (reviewers A+B, High): a walk's handle stayed open while
    its caller worked on a record. Now no handle on the lake is open at any yield, nested walks
    included, and a caller that abandons a walk leaves none behind. Checked on Linux through /proc
    and on Windows by renaming the lake at every yield (the machine run of 2026-12-05 skipped the
    /proc-only version, so the property was unchecked exactly where it matters)."""
    monkeypatch.setattr(bl, "_CHUNK", 8)
    a = BinLog(p := str(tmp_path / "lake.bin"))
    a.extend([b"rec%03d" % i for i in range(30)])
    seen = []
    for _rec in a.replay():
        seen.append(_open_handles_on(p))
        for _inner in a.replay():
            seen.append(_open_handles_on(p))
            break
    assert seen and max(seen) == 0, seen
    walk = a.replay()
    next(walk)
    del walk
    assert _open_handles_on(p) == 0


def test_walk_ends_at_the_size_it_began_with(tmp_path):
    """Snapshot semantics (what the retired resident list gave readers): an append during a walk is
    left for the next walk, never half-read."""
    a = BinLog(p := str(tmp_path / "lake.bin"))
    a.extend([b"A", b"B"])
    walk = a.replay()
    assert next(walk) == b"A"
    a.append(b"C")
    assert list(walk) == [b"B"]
    assert list(a.replay()) == [b"A", b"B", b"C"] == _reference_walk(p)


def test_walk_refuses_a_file_truncated_in_place(tmp_path, monkeypatch):
    """Reviewer B Low 3: an in-place truncation keeps the inode; the walk must not mix bytes."""
    monkeypatch.setattr(bl, "_CHUNK", 8)
    a = BinLog(p := str(tmp_path / "lake.bin"))
    a.extend([b"AAAAAAAA", b"BBBBBBBB", b"CCCCCCCC"])
    walk = a.replay()
    assert next(walk) == b"AAAAAAAA"
    with open(p, "r+b") as f:
        f.truncate(len(_MAGIC) + _LEN.size + 8 + 2)
    with pytest.raises(LakeChanged):
        list(walk)


def test_walk_refuses_a_snapshot_of_another_file(tmp_path):
    a = BinLog(str(tmp_path / "lake.bin"))
    a.append(b"A")
    snap = a.snapshot()
    a.rewrite([b"B"])  # new inode
    with pytest.raises(LakeChanged):
        list(a.replay(upto=snap))


def test_inode_zero_is_refused(tmp_path, monkeypatch):
    p = str(tmp_path / "lake.bin")
    real = os.stat

    def no_inode(path, *a, **k):
        st = real(path, *a, **k)
        if str(path) == p:
            return os.stat_result((st.st_mode, 0, *tuple(st)[2:10]))
        return st

    monkeypatch.setattr(os, "stat", no_inode)
    with pytest.raises(ValueError, match="inode"):
        BinLog(p)


# ---- D1: fingerprint dedup --------------------------------------------------------------------


def test_nothing_of_the_payloads_is_kept(tmp_path):
    a = BinLog(p := str(tmp_path / "lake.bin"))
    a.extend([b"x" * 500 + b"%d" % i for i in range(100)])
    b = BinLog(p)
    assert not hasattr(b, "_payloads")
    assert len(b._seen) == 100 and b._seen._base.dtype.itemsize == 16
    assert b._last == b"x" * 500 + b"99"


def test_dedup_holds_across_construction_append_extend_and_a_batch(tmp_path):
    a = BinLog(p := str(tmp_path / "lake.bin"))
    assert a.append(b"one") and not a.append(b"one")
    assert a.extend([b"two", b"two", b"one", b"three"]) == 2
    b = BinLog(p)  # fingerprints rebuilt from disk
    assert not b.append(b"two") and b.extend([b"three", b"four"]) == 1
    assert _reference_walk(p) == [b"one", b"two", b"three", b"four"]
    assert b.count() == 4


def test_dedup_holds_across_a_merge(tmp_path, monkeypatch):
    """Merge without the delta would let a duplicate of a pre-merge write land."""
    monkeypatch.setattr(bl._Fingerprints, "MERGE_MIN", 4)
    a = BinLog(p := str(tmp_path / "lake.bin"))
    for i in range(20):
        assert a.append(b"r%02d" % i)
    assert len(a._seen._delta) < 4 and len(a._seen._base) >= 16  # merged at least once
    assert not any(a.append(b"r%02d" % i) for i in range(20))
    assert len(_reference_walk(p)) == 20


def test_the_dedup_test_can_see_a_collision(tmp_path, monkeypatch):
    """The stated cost of D1, made visible: with a 1-byte fingerprint two distinct records collide
    and the second is refused. Proves the dedup checks above would see a collision."""
    monkeypatch.setattr(bl, "_fp", lambda payload: bytes(16 * [payload[0]]))
    a = BinLog(str(tmp_path / "lake.bin"))
    assert a.append(b"Aone")
    assert not a.append(b"Atwo")  # distinct payload, same fingerprint: not written


# ---- C2: per-tag counts -----------------------------------------------------------------------


def test_tag_counts_follow_every_writer(tmp_path):
    a = BinLog(p := str(tmp_path / "lake.bin"))
    a.append(b"\x01f1")
    a.extend([b"\x01f2", b"\x04e1", b"\x01f2"])
    assert (a.tag_count(1), a.tag_count(4)) == (2, 1)
    _raw_append(p, b"\x01f3")
    assert a.stale() and a.catch_up() and a.tag_count(1) == 3
    a.rewrite([b"\x04e1", b"\x07s"])
    assert (a.tag_count(1), a.tag_count(4), a.tag_count(7)) == (0, 1, 1)
    b = BinLog(p)
    assert [b.tag_count(t) for t in (1, 4, 7)] == [0, 1, 1]


def test_knowledge_log_count_needs_no_walk(tmp_path, monkeypatch):
    with home.throwaway_home():
        k = home.KnowledgeLog()
        k.append({"cue": ["a"], "answer": "A."})
        home.save_episode({"what": "x"})
        walks = []
        real = BinLog.replay
        monkeypatch.setattr(
            BinLog, "replay", lambda self, upto=None: walks.append(1) or real(self, upto)
        )
        assert home.KnowledgeLog().count() == 1 and walks == []


# ---- C4: catch-up instead of a rebuild --------------------------------------------------------


def test_catch_up_adopts_whole_appended_frames(tmp_path):
    a = BinLog(p := str(tmp_path / "lake.bin"))
    a.append(b"A")
    BinLog(p, dedup=False).append(b"G")  # GoalStore's instance
    _raw_append(p, b"P")  # another process
    assert a.stale() and a.catch_up() and not a.stale()
    assert a.count() == 3 and not a.append(b"P")  # the adopted record dedups
    assert list(a.replay()) == [b"A", b"G", b"P"]


def test_catch_up_refuses_a_torn_tail_and_the_rebuild_repairs_it(tmp_path):
    """Reviewer B Medium 1: adopting a half-written frame would put the next append behind it."""
    a = BinLog(p := str(tmp_path / "lake.bin"))
    a.append(b"A")
    with open(p, "ab") as g:
        g.write(_LEN.pack(9) + b"half")
    assert a.stale() and not a.catch_up()
    b = BinLog(p)  # the rebuild _log() falls back to
    b.append(b"B")
    assert _reference_walk(p) == [b"A", b"B"]


@pytest.mark.parametrize("change", ["equal_size_rewrite", "shrink", "in_place_edit"])
def test_catch_up_refuses_anything_but_growth(tmp_path, change):
    a = BinLog(p := str(tmp_path / "lake.bin"))
    a.extend([b"AAAA", b"ZZZZ"])
    if change == "equal_size_rewrite":
        BinLog(p).rewrite([b"BBBB", b"ZZZZ"])
    elif change == "shrink":
        with open(p, "r+b") as f:
            f.truncate(os.path.getsize(p) - 2)
    else:
        with open(p, "r+b") as f:
            f.seek(os.path.getsize(p) - 4)
            f.write(b"YYYY")
        _raw_append(p, b"N")  # grew too, but the old last frame is no longer ours
    assert a.stale() and not a.catch_up() and a.stale()


def test_shared_log_catches_up_and_drops_the_state_index(tmp_path):
    with home.throwaway_home():
        home.save_named_state("k", b"v1")
        log = home._log()
        assert home.load_named_state("k") == b"v1"
        _raw_append(
            home.knowledge_path(), home._T_STATE + bytes([1]) + b"k" + struct.pack("<I", 9) + b"v2"
        )
        assert home._log() is log  # caught up, not rebuilt
        assert home.load_named_state("k") == b"v2"  # and the derived index was rebuilt


def test_a_goal_row_keeps_the_state_index_and_a_saved_state_does_not(tmp_path, monkeypatch):
    """With growth on, one goal row a night came in through another instance, and the next save
    read the whole lake again (brain-copy trial, step C, 2026-12-30)."""
    walks = []
    real = BinLog.replay
    monkeypatch.setattr(BinLog, "replay", lambda s, upto=None: walks.append(1) or real(s, upto))
    with home.throwaway_home():
        home.save_named_state("k", b"v1")
        log, p = home._log(), home.knowledge_path()
        BinLog(p, dedup=False).append(home._T_GROWTH + b"goal row")  # GoalStore's instance
        walks.clear()
        assert home.save_named_state("k", b"v2") and home.load_named_state("k") == b"v2"
        assert home._log() is log and not walks
        state = home._T_STATE + bytes([1]) + b"k" + struct.pack("<I", 2) + b"v3"
        BinLog(p, dedup=False).extend([home._T_GROWTH + b"row 2", state, home._T_GROWTH + b"row 3"])
        assert home.load_named_state("k") == b"v3" and len(walks) == 1
        assert not home.save_named_state("k", b"v3") and home.save_named_state("k", b"v4")
        assert BinLog(p).count() == 7  # no save was lost or written twice


def test_a_state_that_lands_during_the_index_walk_is_not_missed(monkeypatch):
    real = BinLog.replay
    late = home._T_STATE + bytes([1]) + b"k" + struct.pack("<I", 1) + b"v2"

    def replay(self, upto=None):
        yield from real(self, upto)
        monkeypatch.setattr(BinLog, "replay", real)
        BinLog(self.path, dedup=False).append(late)  # another writer, after this walk
        assert home._log() is self

    with home.throwaway_home():
        home.save_named_state("k", b"v1")
        home._log().__dict__.pop("_snn_state_index")
        monkeypatch.setattr(BinLog, "replay", replay)
        home.load_named_state("k")
        assert home.load_named_state("k") == b"v2"


def _held_save(monkeypatch, between):
    """Thread A saves k = v2 and is held, the index in its hand, while `between` runs."""
    real, there, go = home._state_index, threading.Event(), threading.Event()

    def index(log):
        got = real(log)
        if threading.current_thread().name == "A":
            there.set()
            assert go.wait(20)
        return got

    monkeypatch.setattr(home, "_state_index", index)
    a = threading.Thread(target=lambda: home.save_named_state("k", b"v2"), name="A")
    a.start()
    assert there.wait(20)
    between()
    go.set()
    a.join(20)
    BinLog(home.knowledge_path(), dedup=False).append(home._T_GROWTH + b"goal row")
    assert home.load_named_state("k") == b"v2"
    assert home.save_named_state("k", b"v1")  # not skipped as unchanged


def test_a_save_that_meets_a_rebuilt_index_is_in_it(monkeypatch):
    """Reviewer D, case 1: another writer's state drops the index that the save took."""
    with home.throwaway_home():
        home.save_named_state("k", b"v1")

        def between():
            other = home._T_STATE + bytes([1]) + b"o" + struct.pack("<I", 0) + b"x"
            BinLog(home.knowledge_path(), dedup=False).append(other)
            assert home.load_named_state("o") == b"x"

        _held_save(monkeypatch, between)


def test_a_save_beside_another_first_reader_is_in_the_kept_index(monkeypatch):
    """Reviewer D, case 2: after a consolidation both walk, and the reader's index is kept last."""
    real, walked, go = BinLog.replay, threading.Event(), threading.Event()

    def replay(self, upto=None):
        yield from real(self, upto)
        if threading.current_thread().name == "B":
            walked.set()
            assert go.wait(20)

    with home.throwaway_home():
        home.save_named_state("k", b"v1")
        home._log().__dict__.pop("_snn_state_index")
        monkeypatch.setattr(BinLog, "replay", replay)
        b = threading.Thread(target=lambda: home.load_named_state("k"), name="B")
        b.start()
        assert walked.wait(20)
        _held_save(monkeypatch, lambda: (go.set(), b.join(20)))


# ---- M1: streamed compaction with tail carry-over ---------------------------------------------


@pytest.mark.parametrize("writer", ["same_instance", "goal_instance", "other_process"])
def test_a_record_appended_during_a_compaction_survives(tmp_path, writer):
    """Today's hole (reviewers A+B, Medium 2): a record appended between the compaction's read and
    its replace was dropped. With since=snapshot it is carried onto the new file."""
    a = BinLog(p := str(tmp_path / "lake.bin"))
    a.extend([b"\x01keep", b"\x01drop", b"\x04ep"])
    snap = a.snapshot()

    def survivors():
        for rec in a.replay(upto=snap):
            if rec == b"\x01drop":
                if writer == "same_instance":
                    a.append(b"\x01late")
                elif writer == "goal_instance":
                    BinLog(p, dedup=False).append(b"\x01late")
                else:
                    _raw_append(p, b"\x01late")
                continue
            yield rec

    a.rewrite(survivors(), since=snap)
    assert _reference_walk(p) == [b"\x01keep", b"\x04ep", b"\x01late"]
    assert not a.stale() and a.count() == 3 and not a.append(b"\x01late")


def test_a_torn_tail_during_a_compaction_is_not_carried(tmp_path):
    a = BinLog(p := str(tmp_path / "lake.bin"))
    a.extend([b"A", b"B"])
    snap = a.snapshot()
    _raw_append(p, b"C")
    with open(p, "ab") as g:
        g.write(_LEN.pack(9) + b"half")
    a.rewrite([b"A"], since=snap)
    assert _reference_walk(p) == [b"A", b"C"]


def test_a_compaction_aborts_if_the_file_was_replaced(tmp_path):
    a = BinLog(p := str(tmp_path / "lake.bin"))
    a.extend([b"A", b"B"])
    snap = a.snapshot()
    BinLog(p).rewrite([b"X"])
    with pytest.raises(LakeChanged):
        a.rewrite([b"A"], since=snap)
    assert _reference_walk(p) == [b"X"]
    assert not [n for n in os.listdir(tmp_path) if n.endswith(".compact.tmp")]


def test_consolidate_carries_a_state_record_written_between_its_passes(monkeypatch):
    """Reviewer A: pass B must stop at pass A's end, so a state record appended between the two
    prune passes is carried over, not judged by pass A's last-per-name map (which would drop it)."""
    with home.throwaway_home():
        k = home.KnowledgeLog()
        k.append({"cue": ["a"], "answer": "A."})
        home.save_named_state("s", b"v1")
        home.save_named_state("s", b"v2")
        real, walks = BinLog.replay, []

        def replay(self, upto=None):
            walks.append(upto)
            if len(walks) == 4:  # facts, immortal check, prune pass A done; append before pass B
                home.save_named_state("s", b"v3")
            return real(self, upto)

        monkeypatch.setattr(BinLog, "replay", replay)
        kept, dropped = k.consolidate(list(k.replay()))
        monkeypatch.setattr(BinLog, "replay", real)
        assert len(walks) == 4  # facts, immortal check, pass A, pass B: appended as pass B began
        states = [p for p in _reference_walk(home.knowledge_path()) if p[:1] == home._T_STATE]
        assert [home._unpack_state(p)[2] for p in states] == [b"v2", b"v3"]
        assert home.load_named_state("s") == b"v3" and kept == 1 and dropped == 0


# ---- M2: bounded load_episodes(limit) ---------------------------------------------------------


def test_load_episodes_limit_keeps_only_the_tail():
    with home.throwaway_home():
        for i in range(30):
            home.save_episode({"what": f"e{i}"})
        everything = home.load_episodes()
        assert home.load_episodes(limit=5) == everything[-5:]
        assert home.load_episodes(limit=50) == everything


# ---- kind check before decode in the boot re-walks ---------------------------------------------


def test_episode_slot_reads_one_slot_without_decoding_the_rest():
    from snn_data_lake.substrate.binlog import episode_slot, pack_episode

    rng = random.Random(4117)
    for _ in range(300):
        ep = {
            rng.choice(["kind", "what", "a", "zz", "ké", "event_id", "k"]): str(rng.randrange(99))
            for _ in range(rng.randrange(0, 6))
        }
        raw = pack_episode(ep)
        assert episode_slot(raw, "kind") == ep.get("kind")
        assert episode_slot(raw, "ké") == ep.get("ké")
    with pytest.raises(struct.error):
        episode_slot(b"\x02", "kind")


def test_strict_replay_with_kinds_skips_other_kinds_but_still_checks_their_bytes(monkeypatch):
    from snn_data_lake.substrate.binlog import pack_episode

    with home.throwaway_home():
        home.save_episode({"what": "autobiographical"})
        home.save_episode({"kind": "turn", "x": "1"})
        home.save_episode({"kind": "teach", "x": "2"})
        proof = home.strict_episode_pass(lambda row, ep: None)
        decoded = []
        real = home.unpack_episode
        monkeypatch.setattr(home, "unpack_episode", lambda b: decoded.append(1) or real(b))
        got = list(home.strict_episode_replay(proof, frozenset({"turn"})))
        assert [e and e["kind"] for _o, e in got] == [None, "turn", None] and len(decoded) == 1
        assert [e for _o, e in home.strict_episode_replay(proof)][2]["kind"] == "teach"
        # flip a byte inside the skipped "teach" record: never decoded, still refused at the end
        p = home.knowledge_path()
        raw = home._T_EPISODE + pack_episode({"kind": "teach", "x": "2"})
        data = open(p, "rb").read()
        at = data.rindex(raw) + len(raw) - 1
        with open(p, "r+b") as f:
            f.seek(at)
            f.write(b"3")
        with pytest.raises(ValueError, match="prefix changed"):
            list(home.strict_episode_replay(proof, frozenset({"turn"})))


# ---- walk count of one reopen (design build step 1) ----------------------------------------------


def test_one_reopen_walks_the_lake_at_most_eight_times(monkeypatch):
    """Every BinLog walk of a persisted reopen, counted at runtime (in-process, so construction and
    the named-state index are already warm; a fresh process adds the construction pass and one index
    walk). Today: strict pass 1 + 3 re-walks, load_growth, _restore_episodes and the two
    of _restore_recall (the known places, then who each cue recalls) = 8. RED: a
    KnowledgeLog or coalition count that walks instead of reading the tag counter (C2) adds one."""
    from snn_data_lake.engine import brain as B

    walks = []
    real = BinLog.replay
    with home.throwaway_home():
        B.make_brain(seed=0, persist=True).close()
        monkeypatch.setattr(
            BinLog, "replay", lambda self, upto=None: walks.append(1) or real(self, upto)
        )
        B.make_brain(seed=0, persist=True).close()
    assert len(walks) <= 8, len(walks)
