"""Boot checkpoint file format (piece 3 commit 1): round trip, damage refused, bindings, reserved
per-consumer sections, capped refused copies. R4 of the design, at the file level."""

import os

import pytest

from snn_data_lake.substrate import boot_checkpoint as bc


def _lake(tmp_path, size=100):
    p = tmp_path / "lake.bin"
    p.write_bytes(b"SNDLBIN1" + b"\0" * size)
    return str(p)


def _bindings(lake, E=50, code_fp="c"):
    st = os.stat(lake)
    b = {k: "x" for k in bc.BINDING_KEYS}
    return b | {"lake_ino": st.st_ino, "lake_dev": st.st_dev, "E": E, "n": 3, "code_fp": code_fp}


SECTIONS = {"binlog": b"\x01" * 32, "episode_index": b"\x02" * 28, "fold:transitions": b"later"}


def test_round_trip_carries_reserved_fold_sections(tmp_path):
    lake = _lake(tmp_path)
    ck = lake + ".ck"
    bc.write(ck, _bindings(lake), SECTIONS)
    assert bc.read(ck) == (_bindings(lake), SECTIONS)
    assert not os.path.exists(ck + ".tmp")


def test_missing_checkpoint_is_nothing_to_reuse_not_a_refusal(tmp_path):
    assert bc.read(str(tmp_path / "none.ck")) is None


@pytest.mark.parametrize("where", [0, 12, -40, -1])
def test_any_flipped_byte_refuses(tmp_path, where):
    lake = _lake(tmp_path)
    ck = lake + ".ck"
    bc.write(ck, _bindings(lake), SECTIONS)
    raw = bytearray(open(ck, "rb").read())
    raw[where] ^= 0x10
    open(ck, "wb").write(raw)
    with pytest.raises(bc.CheckpointRefused):
        bc.read(ck)


def test_a_truncated_checkpoint_refuses(tmp_path):
    lake = _lake(tmp_path)
    ck = lake + ".ck"
    bc.write(ck, _bindings(lake), SECTIONS)
    raw = open(ck, "rb").read()
    open(ck, "wb").write(raw[:-5])
    with pytest.raises(bc.CheckpointRefused):
        bc.read(ck)


def test_writer_refuses_missing_bindings_and_unknown_sections(tmp_path):
    lake = _lake(tmp_path)
    b = _bindings(lake)
    del b["prefix_sha256"]
    with pytest.raises(ValueError):
        bc.write(lake + ".ck", b, SECTIONS)
    with pytest.raises(ValueError):
        bc.write(lake + ".ck", _bindings(lake), {"consumer_state": b""})
    with pytest.raises(ValueError):
        bc.write(lake + ".ck", _bindings(lake), {"fold:": b""})


def test_stale_reasons(tmp_path):
    lake = _lake(tmp_path, size=100)
    b = _bindings(lake, E=50)
    assert bc.stale_reason(b, lake, "c") == ""
    assert bc.stale_reason(b, lake, "other").startswith("code")
    assert bc.stale_reason(_bindings(lake, E=500), lake, "c").startswith("shortened")
    other = tmp_path / "copy.bin"
    other.write_bytes(open(lake, "rb").read())
    os.replace(other, lake)  # same bytes, new file: identity changes
    assert bc.stale_reason(b, lake, "c").startswith("identity")


def test_code_fingerprint_moves_with_source_and_inputs(tmp_path):
    m = tmp_path / "m.py"
    m.write_text("x = 1\n")
    a = bc.code_fingerprint([str(m)], extra=("kinds", ("turn",)))
    assert a == bc.code_fingerprint([str(m)], extra=("kinds", ("turn",)))
    assert a != bc.code_fingerprint([str(m)], extra=("kinds", ("turn", "teach")))
    m.write_text("x = 2\n")
    assert a != bc.code_fingerprint([str(m)], extra=("kinds", ("turn",)))


def test_refused_copies_are_capped(tmp_path):
    lake = _lake(tmp_path)
    ck = lake + ".ck"
    for i in range(4):
        bc.write(ck, _bindings(lake), SECTIONS)
        assert bc.keep_refused(ck, f"{i:02d}") == f"{ck}.refused.{i:02d}"
    kept = sorted(n for n in os.listdir(tmp_path) if ".refused." in n)
    assert kept == ["lake.bin.ck.refused.02", "lake.bin.ck.refused.03"]
    assert bc.keep_refused(ck, "x") is None
