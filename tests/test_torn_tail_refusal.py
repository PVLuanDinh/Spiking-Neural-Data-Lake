"""Torn-tail repair vs a damaged length field mid-lake (checkpointed-boot debate, reviewers A+B).

Frames carry no checksum, so a flipped length field mid-lake reads like a torn append. The boot pass
may cut only a remainder smaller than one capped frame, copies what it cuts to a sidecar first, and
refuses otherwise. The cap is patched small here so the fixture stays tiny."""

import os

import pytest

from snn_data_lake.substrate import binlog
from snn_data_lake.substrate.binlog import _LEN, _MAGIC, BinLog, TornFrameRefused


def _lake(tmp_path, n=40, size=200):
    p = str(tmp_path / "lake.bin")
    log = BinLog(p)
    for i in range(n):
        log.append(bytes([7]) + i.to_bytes(4, "little") + b"x" * size)
    return p


def _frame_offset(p, ordinal):
    off = len(_MAGIC)
    with open(p, "rb") as f:
        for _ in range(ordinal):
            f.seek(off)
            (k,) = _LEN.unpack(f.read(_LEN.size))
            off += _LEN.size + k
    return off


def test_a_flipped_length_mid_lake_refuses_and_keeps_every_byte(tmp_path, monkeypatch):
    monkeypatch.setattr(binlog, "_MAX_FRAME", 1024)
    p = _lake(tmp_path)
    off = _frame_offset(p, 3)
    with open(p, "r+b") as f:  # size unchanged: the length field claims far past the end
        f.seek(off)
        f.write(_LEN.pack(0x7FFFFFFF))
    before = open(p, "rb").read()
    with pytest.raises(TornFrameRefused):
        BinLog(p)
    assert open(p, "rb").read() == before, "a refused boot must not change the lake"
    assert not [n for n in os.listdir(tmp_path) if ".torn." in n]


def test_a_torn_append_is_cut_and_the_cut_bytes_are_kept(tmp_path, monkeypatch):
    monkeypatch.setattr(binlog, "_MAX_FRAME", 1024)
    p = _lake(tmp_path)
    valid = os.path.getsize(p)
    torn = _LEN.pack(500) + b"partial"
    with open(p, "ab") as f:
        f.write(torn)
    log = BinLog(p)
    assert log.count() == 40 and os.path.getsize(p) == valid
    assert open(f"{p}.torn.{valid}", "rb").read() == torn


def test_a_length_above_the_cap_refuses_even_inside_the_last_frame(tmp_path, monkeypatch):
    monkeypatch.setattr(binlog, "_MAX_FRAME", 1024)
    p = _lake(tmp_path)
    off = _frame_offset(p, 39)  # the LAST frame: remainder is far below one capped frame
    with open(p, "r+b") as f:
        f.seek(off)
        f.write(_LEN.pack(5000))
    before = open(p, "rb").read()
    with pytest.raises(TornFrameRefused):
        BinLog(p)
    assert open(p, "rb").read() == before


def test_writers_refuse_a_payload_above_the_cap(tmp_path, monkeypatch):
    monkeypatch.setattr(binlog, "_MAX_FRAME", 1024)
    p = _lake(tmp_path, n=1)
    log = BinLog(p)
    big = b"\x07" + b"y" * 1024
    with pytest.raises(ValueError):
        log.append(big)
    with pytest.raises(ValueError):
        log.extend([b"\x07ok", bytearray(big)])
    with pytest.raises(TypeError):
        log.extend([b"\x07ok", "not bytes"])
    assert log.cap_refused == 2, "every save refused for size is counted"
    assert binlog.CAP_EVENTS["refused"] >= 2, "and counted process-wide for Brain.state()"
    assert BinLog(p).count() == 1, "extend must refuse the whole batch before writing any of it"


def test_the_pinned_cap_is_64_mib():
    assert binlog._MAX_FRAME == 1 << 26


@pytest.mark.slow
@pytest.mark.pool
def test_a_persisting_brain_does_not_come_up_on_a_mid_lake_flip(tmp_path, monkeypatch):
    """Reviewer B's condition: the refusal must reach the brain, not be swallowed by a broad
    handler into a brain that boots with nothing restored. Control: the intact lake boots."""
    import hashlib

    from snn_data_lake.engine.brain import make_brain
    from snn_data_lake.substrate import home

    monkeypatch.setenv("NORD_HOME", str(tmp_path))
    monkeypatch.setattr(binlog, "_MAX_FRAME", 1024)
    brain = make_brain(persist=True)
    for _ in range(50):
        brain.tick()
    p = home.knowledge_path()
    state = make_brain(persist=True).state()  # control: the intact lake boots
    assert state["lake_cap_refused"] > 0, "saves refused under the patched cap reach state()"
    off = _frame_offset(p, 1)
    with open(p, "r+b") as f:
        f.seek(off)
        f.write(_LEN.pack(0x7FFFFFFF))
    digest = hashlib.sha256(open(p, "rb").read()).hexdigest()
    with pytest.raises(TornFrameRefused):
        make_brain(persist=True)
    assert hashlib.sha256(open(p, "rb").read()).hexdigest() == digest
