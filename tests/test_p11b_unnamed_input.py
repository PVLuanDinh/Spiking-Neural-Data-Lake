"""P11b reds: an input that names no problem is answered by G0's learned route alone.

Design: specs/022-unified-brain-arc/evidence/p11b-unnamed-input/P11B-DESIGN-DRAFT.md (section 4). Constructed
parameters in a private scratch brain; no deciding campaign. Each red failed on the pre-R1 code (the planted
check is recorded in the design's review file).
"""

import copy

import pytest
from test_g9_posed_actor import _bind, _teach
from test_r2_replay_hydration import _close_for_restart, _private_brain, _restart, _semantic

QUERY = "hello unnamed chat line"


def _loud_population(brain):
    """One excitatory grown unit that fires on any line and drives a non-baseline label hard."""
    from snn_data_lake.growth.grown_code import GrownUnit

    labels = brain.brain._ixn.responses
    baseline = brain.brain._ixn.route_text(QUERY)
    target = next(label for label in labels if label != baseline)
    out = tuple(1e4 if label == target else 0.0 for label in labels)
    units = (
        GrownUnit(0, (0.1,) * 52, 0.5, 12, 1, out),
        GrownUnit(1, (0.1,) * 52, 0.5, 12, -1, (0.0,) * len(labels)),
    )
    return baseline, target, units


def _carriers(semantic):
    return semantic["learner"]["state"]["tree"]["attrs"]["_g9_carriers"]


@pytest.mark.pool
def test_p11b_r1_unnamed_chat_answer_ignores_posed_grown_units():
    with _private_brain() as (brain, _):
        baseline, target, units = _loud_population(brain)
        _, _, actor = _bind(brain, population=units)
        _teach(brain, actor)
        assert brain.brain._ixn.route_text(QUERY) == baseline
        assert brain.brain._ixn._g9_context is None
        # The same population, when a read NAMES it, does change the chat-side answer: the red is not vacuous.
        from snn_data_lake.readout.posed_problem import actor_context

        brain.brain._ixn._g9_context = actor_context(actor)
        try:
            assert brain.brain._ixn.route_text(QUERY) == target
        finally:
            brain.brain._ixn._g9_context = None


@pytest.mark.pool
def test_p11b_r2_chat_teaching_never_writes_a_posed_actor():
    with _private_brain() as (brain, private):
        _, target, units = _loud_population(brain)
        _, _, actor = _bind(brain, population=units)
        _teach(brain, actor)
        assert brain._flush_interaction_learner()
        units_before = copy.deepcopy(actor.units)
        factory_before = copy.deepcopy(actor.factory["units"])
        carriers_before = _carriers(_semantic(brain))
        brain.brain.teach(QUERY, target)  # unnamed chat teaching turn (the R2 chat path)
        assert actor.units == units_before
        assert actor.factory["units"] == factory_before
        assert _carriers(_semantic(brain)) == carriers_before
        # Replay of the same chat event in a fresh process leaves the actor untouched too (fold A5).
        brain._r2_close("constructed_crash", RuntimeError("before checkpoint"))
        _close_for_restart(brain)
        restarted = _restart(private)
        assert restarted["fault"] is None
        assert _carriers(restarted["semantic"]) == carriers_before


@pytest.mark.pool
def test_p11b_r3_restart_holds_no_posed_context():
    with _private_brain() as (brain, private):
        _, _, units = _loud_population(brain)
        _, _, actor = _bind(brain, population=units)
        _teach(brain, actor)
        assert brain._flush_interaction_learner()
        expected = _semantic(brain)
        _close_for_restart(brain)
        restarted = _restart(private)
        assert restarted["fault"] is None
        assert restarted["semantic"] == expected
        assert restarted["semantic"]["learner"]["state"]["tree"]["attrs"]["_g9_context"] is None
