"""Boot checkpoint FILE FORMAT (bounded boot piece 3, commit 1): docs/CHECKPOINT_BOOT_DESIGN.md.

A checkpoint is a DERIVED cache of what boot computes from the lake prefix [0, E), never a source of
truth: deleting it costs one full-walk boot. This module is only the container: write it atomically,
read it back whole or refuse it, and say whether its bindings still describe the lake and the code.
Nothing here reads lake records or feeds a consumer (that is commits 2-4); DORMANT until then.

Layout (format 1): MAGIC | u32 header length | header (JSON) | sha256(header) | the section bytes in
header order. The header carries the bindings (lake identity, E, n, prefix digest, last frame, code
fingerprint) and each section's offset, length and sha256. The outer digest
covers the header only; each section is verified against its header digest when it is read
(`section()`), so every byte is hashed once and a reader holds one section at a time (A+B fold of
commit 1). Section names in SECTIONS are the design's sections 1-6; names starting "fold:" are
RESERVED for per-consumer state (a later fold-state checkpoint) and are carried without a format
change: a reader keeps every section it is given and the consumer that knows a name decides."""

from __future__ import annotations

import hashlib
import json
import os
import struct
import sys

MAGIC = b"SNDLCKP1"
FMT = 1
_U64 = struct.Struct("<Q")
_U32 = struct.Struct("<I")
SECTIONS = ("binlog", "state_index", "strict_receipt", "episode_index", "growth", "facts")
FOLD_PREFIX = "fold:"  # reserved: per-consumer state sections, carried as is
KEEP_REFUSED = 2  # capped .refused copies kept beside the lake (r2 item 7)
BINDING_KEYS = (
    "lake_ino",
    "lake_dev",
    "E",
    "n",
    "prefix_sha256",
    "last_off",
    "last_sha256",
    "code_fp",
)


class CheckpointRefused(ValueError):
    """The checkpoint file itself is damaged or not a checkpoint: boot ignores it and does a full walk."""


def _name_ok(name):
    return name in SECTIONS or (name.startswith(FOLD_PREFIX) and len(name) > len(FOLD_PREFIX))


def write(path, bindings, sections):
    """Write the checkpoint atomically (tmp, fsync, replace), streaming each section once. `bindings`
    must hold every BINDING_KEYS entry; `sections` maps a known or reserved name to bytes-like data.
    Returns the bytes written."""
    missing = [k for k in BINDING_KEYS if k not in bindings]
    if missing:
        raise ValueError(f"checkpoint bindings missing {missing}")
    bad = [n for n in sections if not _name_ok(n)]
    if bad:
        raise ValueError(f"checkpoint section names not in the format: {bad}")
    table, off = [], 0
    for name, blob in sections.items():
        n = memoryview(blob).nbytes
        table.append([name, off, n, hashlib.sha256(blob).hexdigest()])
        off += n
    meta = {"fmt": FMT, "bindings": dict(bindings), "sections": table}
    header = json.dumps(meta, sort_keys=True).encode("utf-8")
    total = len(MAGIC) + _U32.size + len(header) + 32 + off
    tmp = f"{path}.tmp"
    with open(tmp, "wb") as f:
        f.write(MAGIC + _U32.pack(len(header)) + header + hashlib.sha256(header).digest())
        for blob in sections.values():
            f.write(blob)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, path)
    return total


def _refuse(path, why):
    return CheckpointRefused(f"{path}: {why}")


def read(path):
    """`(bindings, table)` for a checkpoint whose header is whole and well formed, else
    CheckpointRefused; `table` maps each section name to (file offset, length, sha256) for `section()`.
    A missing file is None (nothing to reuse), not a refusal. Section bytes are not read here."""
    try:
        f = open(path, "rb")
    except FileNotFoundError:
        return None
    with f:
        size = os.fstat(f.fileno()).st_size
        lead = f.read(len(MAGIC) + _U32.size)
        if len(lead) != len(MAGIC) + _U32.size or lead[: len(MAGIC)] != MAGIC:
            raise _refuse(path, "not a checkpoint")
        (hlen,) = _U32.unpack_from(lead, len(MAGIC))
        header, digest = f.read(hlen), f.read(32)
    if len(header) != hlen or hashlib.sha256(header).digest() != digest:
        raise _refuse(path, "header digest mismatch")
    try:
        meta = json.loads(header.decode("utf-8"))
        if meta["fmt"] != FMT:
            raise _refuse(path, f"format {meta['fmt']!r}, this code reads {FMT}")
        bindings, base = meta["bindings"], len(MAGIC) + _U32.size + hlen + 32
        if not isinstance(bindings, dict) or any(k not in bindings for k in BINDING_KEYS):
            raise _refuse(path, "bindings incomplete")
        table, end = {}, base
        for name, off, n, sha in meta["sections"]:
            if not _name_ok(name) or name in table or off != end - base or n < 0:
                raise _refuse(path, f"section table malformed at {name!r}")
            table[name] = (base + int(off), int(n), str(sha))
            end += n
        if end != size:
            raise _refuse(path, f"length {size} does not match its header ({end})")
    except CheckpointRefused:
        raise
    except (ValueError, KeyError, TypeError) as exc:  # digest-clean but wrong shape: still refused
        raise _refuse(path, f"header malformed: {exc!r}") from exc
    return bindings, table


def section(path, table, name):
    """One section's bytes, verified against its header digest, else CheckpointRefused."""
    off, n, sha = table[name]
    with open(path, "rb") as f:
        f.seek(off)
        blob = f.read(n)
    if len(blob) != n or hashlib.sha256(blob).hexdigest() != sha:
        raise _refuse(path, f"section {name!r} damaged")
    return blob


def stale_reason(bindings, lake_path, code_fp):
    """'' if the cheap bindings still hold (same lake file, at least E bytes, same code), else why not.
    The prefix digest is NOT checked here: that is the boot's raw verify pass (commit 2). A shorter
    file on the same identity is reported as "shortened", which the boot refuses (r2 item 3)."""
    st = os.stat(lake_path)
    if (st.st_ino, st.st_dev) != (bindings["lake_ino"], bindings["lake_dev"]):
        return "identity: the lake file was replaced (consolidation or copy)"
    if bindings["code_fp"] != code_fp:
        return "code: the deriving code changed"
    if st.st_size < bindings["E"]:
        return f"shortened: lake is {st.st_size} B, the checkpoint describes {bindings['E']} B"
    return ""


def code_fingerprint(module_files, extra=(), root=None):
    """sha256 over the deriving modules' sources (path relative to `root`, the package directory by
    default, + bytes, sorted), the Python and numpy versions, and `extra` non-source inputs
    (registered kinds, strictness flags, env switches)."""
    import numpy

    root = root or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    h = hashlib.sha256()
    for rel, p in sorted((os.path.relpath(p, root).replace(os.sep, "/"), p) for p in module_files):
        with open(p, "rb") as f:
            h.update(rel.encode() + b"\0" + f.read() + b"\0")
    h.update(f"{sys.version}|{numpy.__version__}|".encode())
    for item in extra:
        h.update(repr(item).encode() + b"\0")
    return h.hexdigest()


def keep_refused(path, tag):
    """Move a refused or superseded checkpoint to `<path>.refused.<tag>`, keeping at most KEEP_REFUSED
    such copies (oldest by modification time removed: they are caches, never data). Returns the new
    path or None."""
    if not os.path.exists(path):
        return None
    dest = f"{path}.refused.{tag}"
    os.replace(path, dest)
    folder, stem = os.path.split(path)
    folder = folder or "."
    copies = [
        os.path.join(folder, n) for n in os.listdir(folder) if n.startswith(stem + ".refused.")
    ]
    copies.sort(key=lambda c: (os.stat(c).st_mtime_ns, c))
    for old in copies[:-KEEP_REFUSED]:
        os.remove(old)
    return dest


def main():
    import tempfile

    with tempfile.TemporaryDirectory() as d:
        lake = os.path.join(d, "lake.bin")
        with open(lake, "wb") as f:
            f.write(b"SNDLBIN1" + b"\0" * 64)
        st = os.stat(lake)
        b = {k: 0 for k in BINDING_KEYS} | {"lake_ino": st.st_ino, "lake_dev": st.st_dev}
        b |= {"E": 72, "prefix_sha256": "p", "last_sha256": "l", "code_fp": "c"}
        ck = lake + ".ck"
        write(ck, b, {"binlog": b"fp" * 8, "fold:interaction_learner": b"reserved"})
        got, table = read(ck)
        assert got == b and section(ck, table, "fold:interaction_learner") == b"reserved"
        assert stale_reason(b, lake, "c") == "" and stale_reason(b, lake, "x").startswith("code")
        raw = bytearray(open(ck, "rb").read())
        raw[-1] ^= 1
        open(ck, "wb").write(raw)
        try:
            section(ck, read(ck)[1], "fold:interaction_learner")
            raise AssertionError("a flipped checkpoint byte must refuse")
        except CheckpointRefused:
            pass
        print(
            "self-check OK: boot checkpoint round-trips, refuses a flipped byte, reports a code change"
        )


if __name__ == "__main__":
    main()
