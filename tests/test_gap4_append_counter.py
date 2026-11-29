"""GAP4 step 3b: C, the cumulative count of transitions appended to the engine's buffer.

C is `engine.transitions_buffered`. It counts the appends in `observe`, not the buffer length (the
buffer is capped), stays out of `state()`, and after `restore_transitions` equals the hydrated
buffer length, since hydration fills the buffer without passing the append. CPU, no home or lake.
The control is the existing no-slot byte-identity tests and tests/test_grower.py's T0 match.
"""

import random

import pytest

torch = pytest.importorskip("torch")

from snn_data_lake.growth.neurogenesis_engine import (  # noqa: E402
    NeurogenesisSelfImprove,
    pack_percept,
)

SEED = 9000
WIDTH = 64
CAP = 5


def _vec(i):
    rng = random.Random(SEED + i)
    return [rng.random() for _ in range(WIDTH)]


def _engine(buffer_cap=CAP):
    torch.set_num_threads(1)
    return NeurogenesisSelfImprove(buffer_cap=buffer_cap, seed=SEED, device="cpu")


def _observe(engine, n, start=0):
    for i in range(start, start + n):
        engine.observe(_vec(i), i % 4)


def _event(seq, x, cat):
    return {
        "kind": "percept",
        "event_id": f"1-{seq}",
        "stream": "wake",
        "session": "1",
        "seq": str(seq),
        "schema": "r2.v1",
        "valid": "1",
        "split": "train",
        "x": pack_percept(x),
        "category": str(cat),
        "n_protos": "9",
        "proto_boot": "9",
        "proto_flushed": "9",
        "pseq": str(seq),
        "provenance": "self",
        "encoder": f"arm.percept gained width={len(x)}",
    }


def _hydrated(n_events=9):
    engine = _engine()
    events = [_event(i + 1, _vec(i), i % 4) for i in range(n_events)]
    kept = engine.restore_transitions(events, n_units=9, current_session=2)
    return engine, kept


def test_a_fresh_engine_has_counted_nothing():
    assert _engine().transitions_buffered == 0


def test_c_counts_every_append_past_the_buffer_cap():
    engine = _engine()
    _observe(engine, 8)  # the first percept has no predecessor: 7 appends
    assert len(engine._buf_x) == CAP  # the buffer is capped at 5 ...
    assert engine.transitions_buffered == 7  # ... and C is not the buffer length


def test_the_first_percept_alone_appends_nothing():
    engine = _engine()
    _observe(engine, 1)
    assert engine.transitions_buffered == 0


def test_c_stays_out_of_state():
    engine = _engine()
    _observe(engine, 8)
    assert not [k for k in engine.state() if "buffered" in k or "append" in k]


def test_a_refused_sink_write_is_not_an_append_and_breaks_the_chain():
    engine = _engine()
    answers = iter([True, True, False, True, True])
    engine.transition_sink = lambda feats, cat: next(answers)
    _observe(engine, 2)  # one append
    assert engine.transitions_buffered == 1
    with pytest.raises(RuntimeError):
        engine.observe(_vec(2), 2)  # refused whole, no append, the chain breaks
    assert engine.transitions_buffered == 1
    _observe(engine, 1, start=3)  # no predecessor after the break: no append
    assert engine.transitions_buffered == 1
    _observe(engine, 1, start=4)
    assert engine.transitions_buffered == 2


def test_hydration_sets_c_to_the_capped_buffer_length_not_zero_and_not_the_pair_count():
    engine, kept = _hydrated(n_events=9)  # 9 chained events make 8 pairs; the cap keeps 5
    assert kept == CAP == len(engine._buf_x)
    assert engine.transitions_buffered == kept


def test_after_hydration_c_keeps_counting_and_the_grid_identity_holds():
    engine, kept = _hydrated()
    _observe(engine, 3)  # a fresh process: the first percept has no predecessor, then 2 appends
    assert engine.transitions_buffered == kept + 2
    assert len(engine._buf_x) == min(engine.transitions_buffered, CAP)


def test_a_refused_second_hydration_leaves_c_alone():
    engine, kept = _hydrated()
    events = [_event(i + 1, _vec(i), i % 4) for i in range(3)]
    with pytest.raises(RuntimeError, match="construction-only"):
        engine.restore_transitions(events, n_units=9, current_session=2)
    assert engine.transitions_buffered == kept
