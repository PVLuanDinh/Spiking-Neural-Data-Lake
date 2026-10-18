"""Phase 1b parity of the native BinLog frame scanner (`snn_data_lake._native.scan` / `valid_end`,
the Rust `sndl_core::lake::binlog` walker) against the 8 constructed stop fixtures of
`native/sndl-core/tests/fixtures_1b.json` (= Phase 0's `fixtures_1b.json`, Python `replay()`
recorded on each file) and against `py_scan`, the pure-Python reference that survives here as the
test-side parity oracle (P2: the `BinLog.replay` / `_repair_torn_tail` loops it replaces were
deleted in the same commit). The lake-scale criteria (stream hashes, tag counts, timing) run in
the lane's `criteria_1b.py` on the snapshot copy; this file is the fixture half and runs in
seconds.
"""

import json
import pathlib
import struct

import pytest

from snn_data_lake import _native
from snn_data_lake.substrate.binlog import BinLog

ROOT = pathlib.Path(__file__).resolve().parents[1]
FIX = json.loads((ROOT / "native" / "sndl-core" / "tests" / "fixtures_1b.json").read_text())
MAGIC = bytes.fromhex(FIX["format"]["magic"])
CASES = sorted(FIX["cases"])


def py_scan(data, tags=None):
    """The reference walker: [magic][u32 LE len][payload]...; stops at a short header, a zero length
    or a short payload. Returns (payloads kept by first-byte `tags`, replay stop offset)."""
    if data[:8] != MAGIC:
        return [], 0
    out, i = [], 8
    while i + 4 <= len(data):
        (n,) = struct.unpack_from("<I", data, i)
        if n == 0 or i + 4 + n > len(data):
            break
        payload = data[i + 4 : i + 4 + n]
        if tags is None or payload[0] in tags:
            out.append(payload)
        i += 4 + n
    return out, i


def _write(tmp_path, name):
    p = tmp_path / f"{name}.bin"
    p.write_bytes(bytes.fromhex(FIX["cases"][name]["hex"]))
    return str(p)


@pytest.mark.parametrize("name", CASES)
def test_reference_agrees_with_the_recorded_oracle(name):
    c = FIX["cases"][name]
    got, end = py_scan(bytes.fromhex(c["hex"]))
    assert [p.hex() for p in got] == c["replay_payloads_hex"] and end == c["replay_stop_offset"]


@pytest.mark.parametrize("name", CASES)
def test_native_scan_matches_every_fixture(name, tmp_path):
    c, path = FIX["cases"][name], _write(tmp_path, name)
    assert [p.hex() for p in _native.scan(path, None)] == c["replay_payloads_hex"]
    assert _native.valid_end(path) == c["replay_stop_offset"]


@pytest.mark.parametrize("name", CASES)
def test_binlog_construction_and_replay_on_every_fixture(name, tmp_path):
    c, path = FIX["cases"][name], _write(tmp_path, name)
    if not c["construct"]["ok"]:
        with pytest.raises(ValueError):
            BinLog(path)
        assert pathlib.Path(path).stat().st_size == c["construct"]["size_after"]
        return
    log = BinLog(path)
    assert pathlib.Path(path).stat().st_size == c["construct"]["size_after"]
    assert log.count() == c["construct"]["count"]
    assert [p.hex() for p in log.replay()] == c["replay_payloads_hex"]


def test_tag_filter_keeps_order_and_first_byte_only(tmp_path):
    recs = [b"\x01a", b"\x07s", b"\x01b", b"\x0ac", b"\x07t\x01", b"\x01"]
    p = tmp_path / "tags.bin"
    p.write_bytes(MAGIC + b"".join(struct.pack("<I", len(r)) + r for r in recs))
    want = [r for r in recs if r[0] in b"\x07\x0a"]
    assert _native.scan(str(p), b"\x07\x0a") == want == py_scan(p.read_bytes(), b"\x07\x0a")[0]
    assert _native.scan(str(p), b"\x02") == [] and _native.scan(str(p), None) == recs
    assert list(BinLog(str(p)).replay(tags=b"\x07\x0a")) == want
    clean = _write(tmp_path, "clean_5")  # all five payloads carry tag 0x01
    assert len(_native.scan(clean, b"\x01")) == 5 and _native.scan(clean, b"\x02") == []


def test_replay_of_a_missing_file_is_empty(tmp_path):
    log = BinLog.__new__(BinLog)
    log.path = str(tmp_path / "absent.bin")
    assert list(log.replay()) == []
