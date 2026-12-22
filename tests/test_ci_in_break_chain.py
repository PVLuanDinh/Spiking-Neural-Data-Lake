"""CI-IN commit 1 (BUILD-PLAN v6q file 8, R-IN-K1): `NeurogenesisSelfImprove.break_chain`.

A class-incremental stream is a sequence of separate recordings. Without a chain break, the
grower pairs the LAST percept of one recording with the FIRST category of the next, so a task
boundary would buffer a past-class percept against a current label (rehearsal by construction,
D-442 item 2). The red counts that cross-recording pair; with the break the count is 0.
"""

from snn_data_lake.growth.neurogenesis_engine import NeurogenesisSelfImprove


def _engine():
    return NeurogenesisSelfImprove(refit_every=10**9, buffer_cap=100, seed=7, device="cpu")


def _stream(engine, recordings, break_between):
    for i, rec in enumerate(recordings):
        if break_between and i > 0:
            engine.break_chain()
        for feats, cat in rec:
            engine.observe(feats, cat)


REC_A = [([0.1, 0.0], 1), ([0.2, 0.0], 1), ([0.3, 0.0], 1)]
REC_B = [([0.0, 0.7], 2), ([0.0, 0.8], 2)]
LAST_OF_A = [0.3, 0.0]


def _cross_pairs(engine):
    return sum(
        1 for x, y in zip(engine._buf_x, engine._buf_y, strict=True) if x == LAST_OF_A and y == 2
    )


def test_without_break_a_cross_recording_pair_is_buffered():
    # the planted red: the hazard is real on the unbroken stream
    e = _engine()
    _stream(e, [REC_A, REC_B], break_between=False)
    assert _cross_pairs(e) == 1


def test_break_chain_removes_the_cross_recording_pair():
    e = _engine()
    _stream(e, [REC_A, REC_B], break_between=True)
    assert _cross_pairs(e) == 0
    # within-recording pairs are untouched: A has 2, B has 1
    assert len(e._buf_x) == 3


def test_break_chain_clears_prediction_and_persistence_state():
    e = _engine()
    _stream(e, [REC_A], break_between=False)
    e.break_chain()
    assert e._prev is None and e._prev_cat is None and e._pending_prediction is None
    assert e.predict_next() is None


def test_break_chain_changes_no_counters():
    e = _engine()
    _stream(e, [REC_A], break_between=False)
    before = (e.observed, e.live_n, e.live_correct, e.live_persist, len(e._buf_x))
    e.break_chain()
    assert (e.observed, e.live_n, e.live_correct, e.live_persist, len(e._buf_x)) == before
