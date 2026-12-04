"""CI0 commit 3 (PREREG-CI0 v3 s6 (3), BUILD-PLAN s15 v13): two-pass hydration, lazy decode.

R-H1 identity: on a LONG journal (N > buffer_cap) with a planted late stale_proto, a planted
session_flushed_conflict, a right-length invalid-base64 v1 record (refused `codec`) and a
wrong-width v1 record,
`hydrate_transitions` returns exactly what the parent returned (the digest below was computed on the
parent, a248dbbf). Pass 1 still decodes-and-discards every x (validation unchanged); only the kept
tail is held decoded. Memory: the held decoded percepts are bounded by buffer_cap (the parent, which
holds every decoded x, is the planted red: it exceeds the bound).
"""

import base64
import random
import tracemalloc
import zlib

from snn_data_lake.growth.neurogenesis_engine import hydrate_transitions, pack_percept

W = 256
CAP = 200
N = 2000


def _event(session, seq, pseq, x, category, boot="10", flushed="10", width=W, **kw):
    e = {
        "kind": "percept",
        "event_id": f"{session}-{seq}",
        "session": str(session),
        "seq": str(seq),
        "valid": "1",
        "split": "train",
        "provenance": "wake",
        "x": x,
        "category": str(category),
        "n_protos": "10",
        "proto_boot": boot,
        "proto_flushed": flushed,
        "pseq": str(pseq),
        "encoder": f"arm.percept gained width={width}",
    }
    e.update(kw)
    return e


def _journal():
    rng = random.Random(750_030)
    ev, seq = [], 0
    good = pack_percept([0.5] * W)
    for session in (1, 2):
        for pseq in range(1, N // 2 + 1):
            seq += 1
            x = pack_percept([rng.random() for _ in range(W)])
            ev.append(_event(session, seq, pseq, x, rng.randrange(6)))
        seq += 1  # a flushed count that goes DOWN late in the session (refuses EARLIER rows)
        if session == 1:
            ev.append(_event(1, seq, N // 2 + 1, good, 1, flushed="3"))
    seq += 1  # a right-length payload with one invalid base64 character
    ev.append(_event(2, seq, N // 2 + 1, good[:-2] + "!" + good[-1], 1))
    seq += 1  # a wrong-width v1 record
    ev.append(_event(2, seq, N // 2 + 2, pack_percept([0.5] * (W + 1)), 1))
    seq += 1  # a late stale prototype (category beyond every proof)
    ev.append(_event(2, seq, N // 2 + 3, good, 99))
    return ev


def _digest(out):
    blob = repr((out["x"], out["y"], sorted(out["categories"]), sorted(out["refusals"].items())))
    return zlib.crc32(blob.encode())


PARENT_DIGEST = 1036040901  # computed on the parent a248dbbf before the change


def test_identity_with_the_parent():
    out = hydrate_transitions(_journal(), width=W, n_units=None, buffer_cap=CAP, current_session=3)
    assert set(out["refusals"]) >= {"codec", "width", "stale_proto", "session_flushed_conflict"}
    assert len(out["x"]) == CAP
    assert _digest(out) == PARENT_DIGEST


def test_held_decoded_percepts_are_bounded():
    ev = _journal()
    tracemalloc.start()
    hydrate_transitions(ev, width=W, n_units=None, buffer_cap=CAP, current_session=3)
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    per_x = 56 + W * 32  # a list of W Python floats, roughly
    assert peak < 3 * CAP * per_x + 2_000_000, peak  # parent: about N * per_x


def test_invalid_base64_is_still_refused_as_codec():
    good = pack_percept([0.5] * W)
    bad = good[:-2] + "!" + good[-1]
    assert len(bad) == len(good) and base64  # right length, invalid character
    out = hydrate_transitions([_event(5, 1, 1, bad, 1)], width=W, n_units=None, buffer_cap=CAP)
    assert out["refusals"].get("codec") == 1
