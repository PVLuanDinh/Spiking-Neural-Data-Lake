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


# the 20 keys of NeurogenesisSelfImprove.state(), hand-counted, none of them C. DATED 2026-12-12
# (A+B): 19 until T4 (a) e50b20b9f added the 20th, "decide_tied" (the abstention field: of the
# refit's decide abstentions, the fired rows whose scores all tied exactly).
STATE_KEYS = {
    "goal",
    "ticks",
    "observed",
    "grown_units",
    "predict_accuracy",
    "baseline_majority",
    "baseline_persistence",
    "n_modes",
    "decide_prior_class",
    "decide_abstentions",
    "decide_unanswerable",
    "decide_tied",  # T4 (a) e50b20b9f, 2026-12-12 (A+B): the tied share of the abstentions
    "decide_heldout_n",
    "online_readout",
    "readout_charge",
    "live_accuracy",
    "live_persistence",
    "live_n",
    # one-grower T3 (2026-12-05): the admission report and a refused restart's reason; neither is C
    "admission",
    "growth_refused",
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


def test_tick_and_refit_never_reset_c():
    # C1. Wrong implementation killed: C recomputed as len(buffer) inside tick() or _refit (the
    # natural slip when step 5 adds its lapse "C := len(buffer)" at the first refit).
    # Hand-computed: cap 5, 8 percepts make 7 appends (C = 7) and a buffer of 5; a reset gives 5.
    # With cap 5 the refit returns early (holdout(5) = 1, below 3), so this catches a reset
    # placed BEFORE the early returns.
    engine = _engine()
    _observe(engine, 8)
    assert engine.transitions_buffered == 7
    for _ in range(engine.refit_every):  # the last tick runs _refit, as ticks % refit_every == 0
        engine.tick()
    assert engine.ticks % engine.refit_every == 0
    assert engine.transitions_buffered == 7
    assert len(engine._buf_x) == CAP


def test_a_refit_that_passes_every_early_return_leaves_c_alone():
    # C1, second half: catches a reset placed AFTER the early returns of _refit.
    # Hand-computed: cap 9, 30 percepts make 29 appends (C = 29) and a buffer of 9. With 9 rows
    # the holdout is 3, the buffer holds 4 categories (i % 4) and 9 - 3 = 6 >= 4, so the first
    # guard passes. That the later marginal_holdout guard passes too is HYPOTHESIS; the assert on
    # baselines below fails loudly if the refit still returned early, and the test is then
    # re-sized, not dropped.
    engine = _engine(buffer_cap=9)
    _observe(engine, 30)
    assert engine.transitions_buffered == 29
    assert len(engine._buf_x) == 9
    for _ in range(engine.refit_every):
        engine.tick()
    assert engine.baselines, "the refit returned early: this test did not reach the fit"
    assert engine.transitions_buffered == 29


def test_the_first_percept_alone_appends_nothing():
    engine = _engine()
    _observe(engine, 1)
    assert engine.transitions_buffered == 0


def test_c_stays_out_of_state():
    engine = _engine()
    _observe(engine, 8)
    # The whole key set is pinned, so a key under ANY name (state()["C"], "n_transitions") fails.
    assert len(STATE_KEYS) == 20  # hand-counted; was 19 before T4 (a) e50b20b9f (2026-12-12)
    assert set(engine.state()) == STATE_KEYS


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


def test_hydration_sets_c_to_the_whole_pair_count_not_the_capped_buffer_length():
    # CLAIM CHANGED BY GAP4 STEP 11 (D-1 record section 18, reviewers A and B 2026-12-05): step 3b
    # pinned C after hydration to the capped buffer length (5 here); a restart-surviving C is the
    # count an uninterrupted process would hold, i.e. every admitted pair (8), above the cap too.
    engine, kept = _hydrated(n_events=9)  # 9 chained events make 8 pairs; the cap keeps 5
    assert kept == CAP == len(engine._buf_x)
    assert engine.transitions_buffered == 8 == engine.transition_origin["c_read"]


@pytest.mark.parametrize("n_events,pairs", [(3, 2), (4, 3), (9, 8)])
def test_hydration_sets_c_to_the_pair_count_not_the_cap(n_events, pairs):
    # C3. Wrong implementations killed: "C = self.buffer_cap" (5 in all three cases) and, since
    # step 11, "C = len(buffer)" (5 in the third). Hand-computed: n chained events make n - 1 pairs.
    engine, kept = _hydrated(n_events=n_events)
    assert kept == min(pairs, CAP) == len(engine._buf_x)
    assert engine.transitions_buffered == pairs


def test_after_hydration_below_the_cap_c_keeps_counting_from_the_pair_count():
    # C3, second half. Hand-computed: 3 events make 2 pairs (C = 2, buffer 2); 3 more percepts
    # in the fresh process make 2 appends, so C = 4 and the buffer holds min(4, 5) = 4.
    # The cap-valued wrong line would read 5 + 2 = 7.
    engine, kept = _hydrated(n_events=3)
    assert kept == 2
    _observe(engine, 3)
    assert engine.transitions_buffered == 4
    assert len(engine._buf_x) == 4 == min(engine.transitions_buffered, CAP)


def test_after_hydration_c_keeps_counting_and_the_grid_identity_holds():
    engine, kept = _hydrated()
    _observe(engine, 3)  # a fresh process: the first percept has no predecessor, then 2 appends
    assert engine.transitions_buffered == 8 + 2  # 9 events make 8 pairs (step 11), then 2 appends
    assert len(engine._buf_x) == CAP


def test_a_refused_second_hydration_leaves_c_alone():
    engine, kept = _hydrated()
    events = [_event(i + 1, _vec(i), i % 4) for i in range(3)]
    with pytest.raises(RuntimeError, match="construction-only"):
        engine.restore_transitions(events, n_units=9, current_session=2)
    assert kept == CAP and engine.transitions_buffered == 8


def _closed_events(n_events, mutate):
    # n_events chained valid events, then `mutate(events)` damages one of them in place.
    events = [_event(i + 1, _vec(i), i % 4) for i in range(n_events)]
    mutate(events)
    return events


def _invalidate_third(events):
    events[2]["valid"] = "0"  # refused as "invalid": breaks the chain at the third event


def _gap_at_third(events):
    events[2]["pseq"] = "5"  # pseq 5 after 2 and before 4: no adjacent pair at either side


@pytest.mark.parametrize("damage", [_invalidate_third, _gap_at_third])
def test_hydration_c_is_the_pairs_kept_not_the_event_count(damage):
    # R2. Wrong implementation killed: C = min(len(events) - 1, buffer_cap) (a count of events,
    # not of the pairs hydration kept). Hand-computed: 4 events would make 3 pairs, but the damage
    # to the third leaves only the pair (event 1, event 2): e3 breaks the chain or is not adjacent
    # in pseq, and e4 then has no predecessor. So kept = 1, C = 1, and the wrong line gives 3.
    engine = _engine()
    events = _closed_events(4, damage)
    kept = engine.restore_transitions(events, n_units=9, current_session=2)
    assert kept == 1 == len(engine._buf_x)
    assert engine.transitions_buffered == 1
    if damage is _invalidate_third:  # the refusal tally shows the input bites
        assert engine.transition_refusals == {"invalid": 1}


def test_a_refit_that_keeps_a_model_but_is_refused_leaves_c_alone():
    # R1. Wrong implementation killed: a reset of C only in the measurement-only branch
    # (_row_for_kept_model, reached when a model is kept and the admission slot refuses).
    # Hand-computed: cap 9, 30 percepts make 29 appends (C = 29); the first refit fits and keeps a
    # model; 10 more percepts make C = 39; the buffer stays at 9; the second refit is refused at
    # "pre" and measures the kept model. A reset to the buffer length would read 9, not 39.
    # HYPOTHESIS: the first fit leaves a model and the second refit passes the early returns again;
    # the asserts below fail loudly if not, and the test is then re-sized, not dropped.
    engine = _engine(buffer_cap=9)
    _observe(engine, 30)
    for _ in range(engine.refit_every):
        engine.tick()
    assert engine._model is not None, "the first refit did not keep a model"
    assert len(engine.baselines) == 1
    assert len(engine.trajectory) == 1
    assert engine.transitions_buffered == 29
    engine.admission = lambda stage, n_added: False
    _observe(engine, 10, start=30)
    assert engine.transitions_buffered == 39
    for _ in range(engine.refit_every):
        engine.tick()
    assert len(engine.baselines) == 2, "the second refit returned early: it did not reach the slot"
    assert len(engine.trajectory) == 2, "the kept-model branch did not run"
    assert engine.transitions_buffered == 39
    assert len(engine._buf_x) == 9


# HAND-OFF (review NOTE N1). The step 3b red clause "at the second refit after hydration the
# origin reads readable and no second lapse occurs" is NOT tested here: the lapse and the
# unreadable event do not exist until step 5. It belongs to r11 section 12 step 5, red 5b-step5
# (PREREG-GAP4-STANDING-PROBLEM.r11.md line 402). Do not record step 3b as complete with that
# clause dropped: step 5 must carry it, and must also apply its own reset of C at the first
# refit that reaches the slot (review NOTE N3).
