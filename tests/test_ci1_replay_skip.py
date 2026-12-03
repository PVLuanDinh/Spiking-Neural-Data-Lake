"""CI1 PREREG v6 (frozen sha256 1ee6d48e...d408) 0b 8c(ii): the replay "skipped" outcome of the
write-ahead sink, under Brain.set_percept_origin("replay") (the token CI0 reuses).

A replayed percept is never journaled (CI0 item 14), but it CONSUMES its pseq, so hydration's
adjacency rule (same session, pseq_t == pseq_{t-1} + 1) admits no pair across a replay segment.
"skipped" is its own outcome: never _r2_fault, never the all-kind latch, never a raise in observe.
Reds: (a) no replay event is journaled; (b) after a replay segment live journal events == live
observations, with a planted variant where the skip takes the refusal path (it must fail);
(c) no hydrated pair spans a replay segment, with a planted no-gap variant (the skip consumes no
pseq) that must produce one; (d) the token is unset by default and refuses an unknown origin.
Dev seed 15000 (R2 P3 block). RED FIRST: written before set_percept_origin existed."""

import random

import pytest

DEV_SEED = 15000


def _vec(seed, width=64):
    rng = random.Random(seed)
    return [rng.random() for _ in range(width)]


def _percept_events():
    from snn_data_lake.substrate import home

    return [e for e in home.load_episodes(all_kinds=True) if e.get("kind") == "percept"]


def _segment(brain, live_a=3, replay=4, live_b=3):
    eng = brain.neuro
    for i in range(live_a):
        eng.observe(_vec(i), i % 3)
    brain.set_percept_origin("replay")
    for i in range(replay):
        eng.observe(_vec(100 + i), i % 3)
    brain.set_percept_origin("live")
    for i in range(live_b):
        eng.observe(_vec(200 + i), i % 3)
    return live_a + live_b


@pytest.fixture
def brain():
    from snn_data_lake.engine.brain import make_brain
    from snn_data_lake.substrate import home

    with home.throwaway_home():
        home.require_isolated_home()
        b = make_brain(seed=DEV_SEED, persist=True, device="cpu")
        try:
            yield b
        finally:
            b.close()


def test_d_the_origin_is_live_by_default_and_an_unknown_origin_is_refused(brain):
    assert brain.percept_origin == "live"
    with pytest.raises(ValueError, match="REFUSED"):
        brain.set_percept_origin("dream")


def test_a_b_replay_is_skipped_not_journaled_and_live_journaling_resumes(brain):
    live = _segment(brain)
    events = _percept_events()
    assert len(events) == live, "live journal events == live observations"
    assert brain._r2_fault is None and brain.state()["percept_replay_skipped"] == 4
    pseqs = [int(e["pseq"]) for e in events]
    assert pseqs == [1, 2, 3, 8, 9, 10], "the 4 skipped replay events consumed pseq 4..7"


def test_b_planted_a_skip_that_takes_the_refusal_path_latches_live_journaling(brain, monkeypatch):
    """Planted red: if the skip used the failed-write path, later live frames would not journal."""
    real = brain.neuro.transition_sink

    def refusing(features, category):
        if brain.percept_origin == "replay":
            brain._r2_close("percept_append", RuntimeError("planted: skip as failure"))
            return False
        return real(features, category)

    monkeypatch.setattr(brain.neuro, "transition_sink", refusing)
    with pytest.raises(RuntimeError):
        _segment(brain)
    assert len(_percept_events()) < 6  # the red fires: live journal events != live observations


def test_c_no_hydrated_pair_spans_a_replay_segment(brain):
    from snn_data_lake.growth.neurogenesis_engine import hydrate_transitions

    _segment(brain)
    # prototype-durability proofs are orthogonal to adjacency: mark every category proven (9 > 2)
    events = [dict(e, proto_boot="9", proto_flushed="9") for e in _percept_events()]
    out = hydrate_transitions(events, width=64, n_units=99, buffer_cap=1000, current_session=99)
    assert len(out["x"]) == 4, "2 pairs before the segment + 2 after; none across it"
    planted = [dict(e) for e in events]
    for e in planted[3:]:  # the planted no-gap variant: a skip that consumed no pseq
        e["pseq"] = str(int(e["pseq"]) - 4)
    assert (
        len(
            hydrate_transitions(planted, width=64, n_units=99, buffer_cap=1000, current_session=99)[
                "x"
            ]
        )
        == 5
    )
