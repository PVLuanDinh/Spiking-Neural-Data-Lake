"""CI0 commit 4b (PREREG-CI0 v3 0a items 14, 17): the buffered pair's origin, live/hydrated/replay.

R-O1 (i) replay driven through `Brain._wake_tick` with CI1's token set reads "replay" in the
accessor, live frames read "live"; planted: a `Grower.observe` that drops `origin` buffers replay
as "live".
(ii) the journal holds no replay event (CI1's skip) while replay pairs ARE buffered.
(iii) with no token the buffer reads only "live" and lake bytes carry no origin field (R-0).
(iv) after a reopen no hydrated pair spans a replay segment (the skip consumed pseq: a gap).
(v) after a replay segment the next live frame journals normally.
"""

from contextlib import contextmanager

import pytest

from snn_data_lake.growth.grower import Grower
from snn_data_lake.growth.neurogenesis_engine import NeurogenesisSelfImprove


@contextmanager
def _home():
    from snn_data_lake.substrate import home

    with home.throwaway_home():
        home.require_isolated_home()
        yield


def _brain(**kw):
    from snn_data_lake.engine.brain import make_brain

    return make_brain(seed=750_060, persist=True, device="cpu", **kw)


def _percepts():
    from snn_data_lake.substrate import home

    return [e for e in home.load_episodes(all_kinds=True) if e.get("kind") == "percept"]


def _wake(b, n, cap=3000):
    """Tick until the grower has observed n more wake percepts (the brain sleeps between days)."""
    start = b.neuro.observed
    for _ in range(cap):
        if b.neuro.observed >= start + n:
            return
        b.tick()
    raise AssertionError(f"only {b.neuro.observed - start} wake percepts in {cap} ticks")


def _origins(b):
    return [o for _s, _c, o in b.neuro.buffered_pairs()]


def test_engine_origin_argument_and_accessor():
    eng = NeurogenesisSelfImprove(refit_every=5, seed=750_061, device="cpu", task_scope=1)
    for i in range(4):
        eng.observe([float(i)] * 3, i % 2)
    eng.observe([9.0] * 3, 0, origin="replay")
    assert [o for _s, _c, o in eng.buffered_pairs()] == ["live", "live", "live", "replay"]
    assert {s for s, _c, _o in eng.buffered_pairs()} == {1}
    with pytest.raises(ValueError):
        eng.observe([1.0] * 3, 0, origin="hydrated")  # only hydration may mark a pair hydrated


def test_r_o1_i_replay_through_the_wake_tick_and_ii_not_journaled():
    with _home():
        b = _brain(grower_kwargs={"task_scope": 1})
        try:
            _wake(b, 6)
            n_ev = len(_percepts())
            b.set_percept_origin("replay")
            _wake(b, 6)
            b.set_percept_origin("live")
            assert "replay" in _origins(b) and "live" in _origins(b)
            assert len(_percepts()) == n_ev  # (ii) nothing replayed was journaled
            _wake(b, 4)
            assert len(_percepts()) > n_ev and b._r2_fault is None
        finally:
            b.close()


def test_r_o1_i_planted_grower_that_drops_origin(monkeypatch):
    monkeypatch.setattr(
        Grower, "observe", lambda self, f, c, origin="live": self.percept.engine.observe(f, c)
    )
    with _home():
        b = _brain(grower_kwargs={"task_scope": 1})
        try:
            b.set_percept_origin("replay")
            _wake(b, 6)
            assert "replay" not in _origins(b)  # the planted hop loses the origin: this is the red
        finally:
            b.close()


def test_r_o1_iii_no_token_is_live_only():
    with _home():
        b = _brain()
        try:
            _wake(b, 6)
            assert set(_origins(b)) <= {"live"}
            assert all("origin" not in e for e in _percepts())
        finally:
            b.close()


def test_r_o1_iv_no_hydrated_pair_spans_a_replay_segment():
    with _home():
        b = _brain(grower_kwargs={"task_scope": 1})
        try:
            _wake(b, 5)
            b.set_percept_origin("replay")
            _wake(b, 5)
            b.set_percept_origin("live")
            _wake(b, 5)
            ev = _percepts()
            pseqs = [int(e["pseq"]) for e in ev]
        finally:
            b.close()
        b2 = _brain(grower_kwargs={"task_scope": 1})
        try:
            hydrated = len(b2.neuro._buf_x)
            gaps = sum(1 for a, c in zip(pseqs, pseqs[1:], strict=False) if c != a + 1)
            assert gaps >= 1  # the replay segment left a pseq gap
            # every hydrated pair joins adjacent pseqs: pairs <= events - 1 - gaps
            assert hydrated <= len(ev) - 1 - gaps
            assert set(_origins(b2)) <= {"hydrated"}
        finally:
            b2.close()
