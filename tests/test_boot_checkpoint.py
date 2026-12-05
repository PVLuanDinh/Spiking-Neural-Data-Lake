"""Boot checkpoint file format (piece 3 commit 1): round trip, damage refused, bindings, reserved
per-consumer sections, capped refused copies. R4 of the design, at the file level."""

import json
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


def _all(ck):
    b, table = bc.read(ck)
    return b, {name: bc.section(ck, table, name) for name in table}


def test_round_trip_carries_reserved_fold_sections(tmp_path):
    lake = _lake(tmp_path)
    ck = lake + ".ck"
    bc.write(ck, _bindings(lake), SECTIONS)
    assert _all(ck) == (_bindings(lake), SECTIONS)
    assert not os.path.exists(ck + ".tmp")


def test_an_unknown_fold_section_survives_read_and_rewrite_byte_for_byte(tmp_path):
    lake = _lake(tmp_path)
    ck = lake + ".ck"
    unknown = {"fold:not_yet_written_consumer": bytes(range(256)) * 3}
    bc.write(ck, _bindings(lake), SECTIONS | unknown)
    b, got = _all(ck)
    bc.write(ck, b, got)  # a writer that does not know the name carries it as is
    assert _all(ck)[1] == SECTIONS | unknown


def test_missing_checkpoint_is_nothing_to_reuse_not_a_refusal(tmp_path):
    assert bc.read(str(tmp_path / "none.ck")) is None


@pytest.mark.parametrize("where", [0, 9, 20, -40, -1])
def test_any_flipped_byte_refuses(tmp_path, where):
    lake = _lake(tmp_path)
    ck = lake + ".ck"
    bc.write(ck, _bindings(lake), SECTIONS)
    raw = bytearray(open(ck, "rb").read())
    raw[where] ^= 0x10
    open(ck, "wb").write(raw)
    with pytest.raises(bc.CheckpointRefused):
        _all(ck)


@pytest.mark.parametrize("cut", [5, 40, 400])
def test_a_truncated_checkpoint_refuses(tmp_path, cut):
    lake = _lake(tmp_path)
    ck = lake + ".ck"
    bc.write(ck, _bindings(lake), SECTIONS)
    raw = open(ck, "rb").read()
    open(ck, "wb").write(raw[:-cut])
    with pytest.raises(bc.CheckpointRefused):
        _all(ck)


@pytest.mark.parametrize(
    "header",
    [b"[1, 2]", b'{"fmt": 1}', b'{"fmt": 1, "bindings": {}, "sections": []}', b"\xff\xfe"],
)
def test_a_digest_clean_header_of_the_wrong_shape_refuses(tmp_path, header):
    import hashlib

    ck = str(tmp_path / "bad.ck")
    with open(ck, "wb") as f:
        f.write(bc.MAGIC + bc._U32.pack(len(header)) + header + hashlib.sha256(header).digest())
    with pytest.raises(bc.CheckpointRefused):
        bc.read(ck)


def test_a_header_with_overlapping_sections_refuses(tmp_path):
    import hashlib

    lake = _lake(tmp_path)
    meta = {"fmt": 1, "bindings": _bindings(lake), "sections": [["binlog", 0, 4, "x"]] * 2}
    header = json.dumps(meta).encode()
    ck = str(tmp_path / "dup.ck")
    with open(ck, "wb") as f:
        f.write(bc.MAGIC + bc._U32.pack(len(header)) + header + hashlib.sha256(header).digest())
        f.write(b"\0" * 8)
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


def test_code_fingerprint_keys_by_package_relative_path(tmp_path):
    (tmp_path / "a").mkdir()
    (tmp_path / "b").mkdir()
    m1, m2 = tmp_path / "a" / "m.py", tmp_path / "b" / "m.py"
    m1.write_text("x = 1\n")
    m2.write_text("x = 1\n")
    base = bc.code_fingerprint([str(m1)], extra=("kinds", ("turn",)), root=str(tmp_path))
    assert base == bc.code_fingerprint([str(m1)], extra=("kinds", ("turn",)), root=str(tmp_path))
    assert base != bc.code_fingerprint([str(m2)], extra=("kinds", ("turn",)), root=str(tmp_path))
    assert base != bc.code_fingerprint([str(m1)], extra=("kinds", ("teach",)), root=str(tmp_path))
    m1.write_text("x = 2\n")
    assert base != bc.code_fingerprint([str(m1)], extra=("kinds", ("turn",)), root=str(tmp_path))


def test_refused_copies_are_capped_and_the_newest_are_kept(tmp_path):
    lake = _lake(tmp_path)
    ck = lake + ".ck"
    for i, tag in enumerate(["zz", "aa", "mm", "bb"]):  # tags are not times
        bc.write(ck, _bindings(lake), SECTIONS)
        dest = bc.keep_refused(ck, tag)
        os.utime(dest, ns=(10**18 + i, 10**18 + i))
    kept = sorted(n for n in os.listdir(tmp_path) if ".refused." in n)
    assert kept == ["lake.bin.ck.refused.bb", "lake.bin.ck.refused.mm"]
    assert bc.keep_refused(ck, "x") is None
