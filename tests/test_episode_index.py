"""specs/022 T102 (R1) P3 -- the successor's reader and episode index (2.11 P3, S1-S9).

Each test is one registered check with its constructed red. Brain-free; files live in tmp_path.
"""

import hashlib
import inspect
import struct

import pytest

from snn_data_lake.substrate.binlog import BinLog

MAGIC = b"SNDLBIN1"
PAYLOADS = [b"alpha", b"bb", b"c" * 300, b"dd", b"\x00\x01\x02"]


def _log(tmp_path, payloads=PAYLOADS):
    path = str(tmp_path / "lake.bin")
    log = BinLog(path, dedup=False)
    for p in payloads:
        log.append(p)
    return log, path


def _frame_offsets(payloads):
    """INDEPENDENT of the reader under test: summed frame lengths (8 magic + 4 + len each)."""
    out, pos = [], len(MAGIC)
    for p in payloads:
        out.append(pos)
        pos += 4 + len(p)
    return out


def _offsets_agree(located, payloads):
    return [off for off, _p in located] == _frame_offsets(payloads) and [
        p for _o, p in located
    ] == list(payloads)


def test_s1_replay_located_offsets_are_frame_starts_and_read_at_returns_the_payload(tmp_path):
    log, path = _log(tmp_path)
    located = list(log.replay_located())
    assert _offsets_agree(located, PAYLOADS)
    for off, payload in located:
        assert log.read_at(off) == payload
    # the red: an offset taken at the PAYLOAD (frame + 4) instead of the frame fails the same check
    wrong = [(off + 4, p) for off, p in located]
    assert not _offsets_agree(wrong, PAYLOADS)
    # `start` resumes at a frame boundary: the records after the watermark, offsets unchanged
    tail = list(log.replay_located(start=_frame_offsets(PAYLOADS)[3]))
    assert _offsets_agree(tail, PAYLOADS[3:]) is False  # offsets continue from the middle...
    assert [p for _o, p in tail] == PAYLOADS[3:]
    assert [o for o, _p in tail] == _frame_offsets(PAYLOADS)[3:]  # ...and are the SAME offsets


def test_s1_read_at_refuses_a_non_frame_offset_and_a_torn_frame(tmp_path):
    log, path = _log(tmp_path)
    with pytest.raises(ValueError):
        log.read_at(0)  # inside the magic
    with open(path, "r+b") as f:  # tear the last frame: keep its head, cut its payload
        f.truncate(_frame_offsets(PAYLOADS)[-1] + 4 + 1)
    assert log.read_at(_frame_offsets(PAYLOADS)[-1]) is None
    assert [p for _o, p in log.replay_located()] == PAYLOADS[:-1]


def _parse(path):
    """INDEPENDENT reference parse of the file bytes (no BinLog): what replay() must yield."""
    data = open(path, "rb").read()
    out, pos = [], len(MAGIC)
    while pos + 4 <= len(data):
        (n,) = struct.unpack_from("<I", data, pos)
        if n == 0 or pos + 4 + n > len(data):
            break
        out.append(data[pos + 4 : pos + 4 + n])
        pos += 4 + n
    return out


def _sha(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def _contract_ok(replay, path):
    """S2's contract: the reference records, in order, with NO write (bytes identical after)."""
    before = _sha(path)
    got = list(replay())
    return got == _parse(path) and _sha(path) == before


def _fixtures(tmp_path):
    """clean; torn tail (partial payload); zero length prefix mid-file; torn head (2 bytes)."""
    paths = {}
    for name in ("clean", "torn", "zero", "head"):
        d = tmp_path / name
        d.mkdir()
        log, path = _log(d)
        paths[name] = path
        with open(path, "r+b") as f:
            if name == "torn":
                f.truncate(_frame_offsets(PAYLOADS)[-1] + 4 + 1)
            elif name == "zero":
                f.seek(_frame_offsets(PAYLOADS)[2])
                f.write(b"\x00\x00\x00\x00")
            elif name == "head":
                f.truncate(_frame_offsets(PAYLOADS)[-1] + 2)
    return paths


def test_s2_replay_keeps_its_contract_after_delegating_to_the_located_reader(tmp_path):
    paths = _fixtures(tmp_path)
    for name, path in paths.items():
        log = BinLog.__new__(BinLog)  # replay() reads only the file: no constructor, so no repair
        log.path = path
        assert inspect.isgeneratorfunction(BinLog.replay)
        assert _contract_ok(log.replay, path), name
    assert len(_parse(paths["torn"])) == 4 and len(_parse(paths["zero"])) == 2


def test_s2_the_contract_check_rejects_a_dropping_a_continuing_and_a_truncating_reader(tmp_path):
    paths = _fixtures(tmp_path)
    clean, torn = paths["clean"], paths["torn"]

    def dropping():  # drops one record: the digest-moving red
        yield from _parse(clean)[:-1]

    def continuing():  # reads past the torn frame: returns a record the reference refuses
        yield from _parse(torn) + [b"ghost"]

    def truncating():  # repairs the torn tail by truncating the file (a write)
        with open(torn, "r+b") as f:
            f.truncate(_frame_offsets(PAYLOADS)[-1])
        yield from _parse(torn)

    assert not _contract_ok(dropping, clean)
    assert not _contract_ok(continuing, torn)
    assert not _contract_ok(truncating, torn)


def test_lake_index_range_reads_meta_and_tag_delete(tmp_path):
    # P3 (b): the additive range read the posting rows need (key = token hash + frame offset)
    from snn_data_lake.substrate.lake_index import LakeIndex

    idx = LakeIndex(tmp_path / "i.db")
    rows = [(256, f"aa:{o:016x}", "lake", o) for o in (40, 8, 120)] + [
        (256, "ab:" + "0" * 16, "lake", 7)
    ]
    rows += [(1, "aa:" + "0" * 16, "seg", 99)]  # another tag with a colliding key prefix
    idx.put_batch(rows, watermark=200, meta={"anchor": "x"})
    assert idx.range_seqs(256, "aa:", "aa;") == [8, 40, 120]  # key order = offset order
    assert idx.range_seqs(256, "aa:", "aa;", reverse=True) == [120, 40, 8]
    assert idx.count_range(256, "aa:", "aa;") == 3 and idx.count_range(256, "zz:", "zz;") == 0
    assert idx.meta("anchor") == "x" and idx.meta("nope") is None and idx.applied_watermark() == 200
    d = idx.logical_dump_digest()
    idx.put_batch([], meta={"anchor": "y"})  # the anchor is part of the logical state
    assert idx.logical_dump_digest() != d
    idx.delete_tag(256)
    assert idx.count_range(256, "", "￿") == 0 and idx.get(1, "aa:" + "0" * 16) == ("seg", 99)
