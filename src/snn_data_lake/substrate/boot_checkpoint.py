"""Boot checkpoint FILE FORMAT (bounded boot piece 3, commit 1): docs/CHECKPOINT_BOOT_DESIGN.md.

A checkpoint is a DERIVED cache of what boot computes from the lake prefix [0, E), never a source of
truth: deleting it costs one full-walk boot. This module is only the container: write it atomically,
read it back whole or refuse it, and say whether its bindings still describe the lake and the code.
Nothing here reads lake records or feeds a consumer (that is commits 2-4); DORMANT until then.

Layout: MAGIC | u64 body length | body | sha256(body). Body: u32 header length | header (JSON) | the
section bytes in header order. The header carries the bindings (lake identity, E, n, prefix digest,
last frame, code fingerprint) and each section's offset, length and sha256. Section names in SECTIONS
are the design's sections 1-6; names starting "fold:" are RESERVED for per-consumer state (a later
fold-state checkpoint, A+B 2026-12-05) and are carried without a format change: a reader keeps every
section it is given and the consumer that knows a name decides."""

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
    """Write the checkpoint atomically (tmp, fsync, replace). `bindings` must hold every BINDING_KEYS
    entry; `sections` maps a known or reserved name to bytes. Returns the bytes written."""
    missing = [k for k in BINDING_KEYS if k not in bindings]
    if missing:
        raise ValueError(f"checkpoint bindings missing {missing}")
    bad = [n for n in sections if not _name_ok(n)]
    if bad:
        raise ValueError(f"checkpoint section names not in the format: {bad}")
    table, off = [], 0
    for name, blob in sections.items():
        blob = bytes(blob)
        table.append([name, off, len(blob), hashlib.sha256(blob).hexdigest()])
        off += len(blob)
    header = json.dumps(
        {"fmt": FMT, "bindings": dict(bindings), "sections": table}, sort_keys=True
    ).encode("utf-8")
    body = b"".join([_U32.pack(len(header)), header, *(bytes(b) for b in sections.values())])
    data = MAGIC + _U64.pack(len(body)) + body + hashlib.sha256(body).digest()
    tmp = f"{path}.tmp"
    with open(tmp, "wb") as f:
        f.write(data)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, path)
    return len(data)


def read(path):
    """`(bindings, {name: bytes})` for a whole, undamaged checkpoint, else CheckpointRefused. A missing
    file is None (nothing to reuse), not a refusal."""
    try:
        with open(path, "rb") as f:
            data = f.read()
    except FileNotFoundError:
        return None
    head = len(MAGIC) + _U64.size
    if len(data) < head + _U32.size + 32 or data[: len(MAGIC)] != MAGIC:
        raise CheckpointRefused(f"{path}: not a checkpoint")
    (blen,) = _U64.unpack_from(data, len(MAGIC))
    if len(data) != head + blen + 32:
        raise CheckpointRefused(f"{path}: length {len(data)} does not match its body ({blen})")
    body = data[head : head + blen]
    if hashlib.sha256(body).digest() != data[head + blen :]:
        raise CheckpointRefused(f"{path}: checkpoint digest mismatch")
    (hlen,) = _U32.unpack_from(body, 0)
    try:
        header = json.loads(body[_U32.size : _U32.size + hlen].decode("utf-8"))
    except ValueError as exc:
        raise CheckpointRefused(f"{path}: header unreadable") from exc
    if header.get("fmt") != FMT:
        raise CheckpointRefused(f"{path}: format {header.get('fmt')!r}, this code reads {FMT}")
    base, out = _U32.size + hlen, {}
    for name, off, n, sha in header["sections"]:
        blob = body[base + off : base + off + n]
        if len(blob) != n or hashlib.sha256(blob).hexdigest() != sha or not _name_ok(name):
            raise CheckpointRefused(f"{path}: section {name!r} damaged")
        out[name] = blob
    return header["bindings"], out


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


def code_fingerprint(module_files, extra=()):
    """sha256 over the deriving modules' sources (path name + bytes, sorted), the Python and numpy
    versions, and `extra` non-source inputs (registered kinds, strictness flags, env switches)."""
    import numpy

    h = hashlib.sha256()
    for p in sorted(module_files, key=os.path.basename):
        with open(p, "rb") as f:
            h.update(os.path.basename(p).encode() + b"\0" + f.read() + b"\0")
    h.update(f"{sys.version}|{numpy.__version__}|".encode())
    for item in extra:
        h.update(repr(item).encode() + b"\0")
    return h.hexdigest()


def keep_refused(path, tag):
    """Move a refused or superseded checkpoint to `<path>.refused.<tag>`, keeping at most KEEP_REFUSED
    such copies (oldest by name removed: they are caches, never data). Returns the new path or None."""
    if not os.path.exists(path):
        return None
    dest = f"{path}.refused.{tag}"
    os.replace(path, dest)
    folder, stem = os.path.split(path)
    copies = sorted(n for n in os.listdir(folder or ".") if n.startswith(stem + ".refused."))
    for old in copies[:-KEEP_REFUSED]:
        os.remove(os.path.join(folder, old))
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
        got = read(ck)
        assert got == (b, {"binlog": b"fp" * 8, "fold:interaction_learner": b"reserved"}), got
        assert stale_reason(b, lake, "c") == "" and stale_reason(b, lake, "x").startswith("code")
        raw = bytearray(open(ck, "rb").read())
        raw[-40] ^= 1
        open(ck, "wb").write(raw)
        try:
            read(ck)
            raise AssertionError("a flipped checkpoint byte must refuse")
        except CheckpointRefused:
            pass
        print(
            "self-check OK: boot checkpoint round-trips, refuses a flipped byte, reports a code change"
        )


if __name__ == "__main__":
    main()
