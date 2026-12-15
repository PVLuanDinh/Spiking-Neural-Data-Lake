"""CI-IN commit 7 (D-450 / D-453, ROW-PROPOSAL v5.5 s9-s11): the versioned lossless percept codec.

`pack_percept` writes ONLY v1: the ASCII tag "v1:" + base64(zlib(little-endian float64)). The tag
holds ':' (outside the base64 alphabet), so the PARENT's v0-only reader can never decode a v1 string
as floats; it returns None and the event is refused. `unpack_percept` reads v0 and v1. Measured
before adoption on 1,000 real SHD frames (tickets/CI-IN-RAW-FRAME-INPUT/CODEC-MEASURE-1201.md):
candidate A 56.8x smaller than v0, candidate B (byte-shuffle + zlib) 48.4x, so A is adopted
(the >= 10x rule holds; higher ratio wins).
"""

import base64
import random
import struct
import zlib

from snn_data_lake.growth.neurogenesis_engine import (
    _percept_refusal,
    pack_percept,
    unpack_percept,
)


def _v0_reader(text):
    """The PARENT's unpack_percept, verbatim (cefb75a6): the reader an old process still runs."""
    try:
        raw = base64.b64decode(text.encode("ascii"), validate=True)
    except (ValueError, AttributeError):
        return None
    if not raw or len(raw) % 8:
        return None
    return list(struct.unpack(f"<{len(raw) // 8}d", raw))


def _v0_pack(values):
    return base64.b64encode(struct.pack(f"<{len(values)}d", *values)).decode("ascii")


def _frame(seed, width=700, density=0.1):
    rng = random.Random(seed)
    return [float(rng.randint(1, 6)) if rng.random() < density else 0.0 for _ in range(width)]


EDGE = [0.0, -0.0, 1e-300, -1e300, 0.1, 1 / 3, 2.0**-1074, 123456.789]


def test_round_trip_is_bit_exact():
    for x in (EDGE, _frame(0), _frame(1, width=64, density=0.9)):
        y = unpack_percept(pack_percept(x))
        assert struct.pack(f"<{len(x)}d", *x) == struct.pack(f"<{len(y)}d", *y)


def test_a_lossy_codec_would_be_caught():
    # the planted lossy encoder: float32 truncation must fail the same bit-exact comparison
    x = [0.1, 1 / 3, 123456.789]
    lossy = list(struct.unpack(f"<{len(x)}f", struct.pack(f"<{len(x)}f", *x)))
    assert struct.pack(f"<{len(x)}d", *x) != struct.pack(f"<{len(x)}d", *lossy)


def test_writer_is_v1_and_v0_events_still_read():
    assert pack_percept(EDGE).startswith("v1:")
    assert unpack_percept(_v0_pack(EDGE)) == EDGE


def test_the_parent_reader_never_decodes_a_v1_string():
    assert _v0_reader(pack_percept(EDGE)) is None
    # the hazard case: a zlib payload whose length is a multiple of 8 (old code would read floats)
    for seed in range(400):
        x = _frame(seed, width=8, density=0.5)
        payload = zlib.compress(struct.pack("<8d", *x), 9)
        if len(payload) % 8 == 0:
            assert _v0_reader(pack_percept(x)) is None
            break
    else:
        raise AssertionError("no planted multiple-of-8 payload found; widen the search")


def test_an_unreadable_codec_tag_is_a_named_refusal():
    good = pack_percept(_frame(3, width=4))
    for bad in ("v2:" + good[3:], "v1:" + good[3:-4] + "AAAA"):
        assert unpack_percept(bad) is None
        event = {
            "event_id": "e1",
            "session": "1",
            "seq": "1",
            "x": bad,
            "category": "0",
            "pseq": "0",
            "provenance": "wake",
            "encoder": "ci_in n_in=4",
            "proto_boot": "0",
            "proto_flushed": "0",
            "valid": "1",
            "split": "train",
        }
        assert _percept_refusal(event, 4, None, set(), None)[0] == "codec"


def test_size_rule_on_sparse_frames():
    xs = [_frame(s) for s in range(200)]
    v0 = sum(len(_v0_pack(x)) for x in xs)
    v1 = sum(len(pack_percept(x)) for x in xs)
    assert v0 / v1 >= 10, f"v1 only {v0 / v1:.1f}x smaller on sparse 700-wide frames"
