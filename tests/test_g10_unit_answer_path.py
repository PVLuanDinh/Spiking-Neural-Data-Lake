"""G10 alpha UNIT-TO-ANSWER PATH, piece 1 (DESIGN specs/022-unified-brain-arc/evidence/
g10-alpha-unit-answer-path-DESIGN-1206.md r1 + section 9; A+B confirmed 22:57Z; red intents
committed at e388c884 before these reds ran): the unit's out on Q's posed read, the role rule
(largest out by m_out; tie or no positive out = no credit), the role-aware polytope. The out
DEPOSIT is not built (OUT_RULE_OWED). Fixtures only; no live path, no claim."""

import inspect
import json
import math
from dataclasses import replace

import pytest
from test_g9_posed_actor import _episode
from test_g10_alpha_route import Q, _masks, _older_posed, _part_events, _q_factory, _three
from test_r2_replay_hydration import _private_brain
from test_return_port_trace import _port

from snn_data_lake.readout import interaction_learning, posed_problem
from snn_data_lake.readout.posed_problem import (
    COMPOSITE_ANSWER,
    COMPOSITE_MARGIN,
    PosedRefused,
    composite_polytope_margin,
    composite_polytope_misses,
    grown_drives,
    out_role,
    posed_source,
)

M_OUT = 0.05  # a fixture value for these reds only; the row's intents pin the real one


def _marked(brain, **kw):
    f = _q_factory(brain, **kw)
    return {**f, "answer": COMPOSITE_ANSWER, "m_out": M_OUT}


def _plant_out(actor, out):
    actor.units = tuple(replace(u, out=tuple(out)) for u in actor.units)


def _labels(brain):
    return list(brain.brain._ixn.responses)


def _vec(labels, **values):
    return [float(values.get(k, 0.0)) for k in labels]


def _three_marked(brain, **kw):
    from test_g9_posed_actor import _bind

    _, _, a = _bind(brain, problem_id="ii.xor", first=0, origin="constructed")
    _, _, b = _bind(brain, problem_id="ii.twin", first=10, origin="constructed")
    brain.bind_part_d_reader(_marked(brain, **kw))
    assert brain._r2_fault is None
    q = brain._g9_actors[Q]
    assert q.factory["credit"] == posed_problem.COMPOSITE_CREDIT  # the door's marker
    return a, b, q


def _goal_credit(q, *, fires=True):
    """Q's own credit dict on a GOAL-taught turn, the GOAL pair delivered (fires at 0.8)."""
    from snn_data_lake.readout import inseparable_problem as ip

    ep = _episode()
    value = {"op": "teach", "turns": [[t.text, t.role, "GOAL"] for t in ep]}
    w = 0.8 if fires else 0.0
    afferents = {40: [(2.0, w), (2.0, w)]}
    return q._unit_credit(value, ip.ranks(ep[-1].text), q.reader.learner.tau, afferents)


# ---- R-SEAM-ONE-IMPL ----
def test_r_seam_one_impl_one_expression_for_the_chat_read_and_the_posed_out_term():
    chat = inspect.getsource(posed_problem.chat_grown_drives)
    posed = inspect.getsource(interaction_learning.SpikingInteractionLearner._argmax_label)
    assert "grown_drives(units, code" in chat and "segment_psp" not in chat
    assert "grown_drives(units, ranks" in posed
    assert "segment_psp" not in inspect.getsource(interaction_learning)


def test_r_seam_one_impl_the_posed_term_is_grown_drives_on_the_events_ranks_and_afferents():
    from snn_data_lake.readout import inseparable_problem as ip

    with _private_brain() as (brain, _):
        _, _, q = _three_marked(brain, w_target=0.8)
        labels = _labels(brain)
        _plant_out(q, _vec(labels, GOAL=3.0, GREET=1.0))
        learner = q.reader.learner
        code = [0.0] * learner.n_in
        ranks = ip.ranks(_episode()[-1].text)
        aff = {40: [(2.0, 0.8), (2.0, 0.8)]}
        base = [learner._drive(n, code) for n in learner.neurons]
        seen = {}
        real_max = max

        def spy(it, key):
            seen["drives"] = [key(k) for k in it]
            return real_max(range(len(seen["drives"])), key=lambda k: seen["drives"][k])

        learner.__dict__["_g9_posed_out"] = (q.units, ranks, q.factory["t_post_g"], aff)
        try:
            interaction_learning.max = spy
            learner._argmax_label(code)
        finally:
            del interaction_learning.max
            learner.__dict__.pop("_g9_posed_out")
        grown = grown_drives(q.units, ranks, learner.tau, q.factory["t_post_g"], aff, len(labels))
        assert grown[labels.index("GOAL")] > 0.0
        assert seen["drives"] == [a + g for a, g in zip(base, grown, strict=True)]


# ---- the role rule ----
def test_r_should_largest_greet_ahead_of_goal_means_should_not_fire_on_a_goal_teach():
    with _private_brain() as (brain, _):
        _, _, q = _three_marked(brain)
        labels = _labels(brain)
        _plant_out(q, _vec(labels, GREET=0.30, GOAL=0.20))
        assert out_role(q.units[0].out, M_OUT) == labels.index("GREET")
        assert _goal_credit(q)["units"][40][0] is False
        _plant_out(q, _vec(labels, GOAL=0.30, GREET=0.20))
        assert _goal_credit(q)["units"][40][0] is True


@pytest.mark.parametrize("out", [{"GOAL": 0.30, "GREET": 0.28}, {}], ids=["tie", "zero"])
def test_r_tie_and_bootstrap_no_role_gives_no_credit_and_keyed_rows_stay(out):
    """R-TIE-NO-CREDIT / R-BOOTSTRAP-NO-CREDIT: outs within m_out, or no positive out -> role
    None -> `_credited` leaves the keyed rows where they were, even for a firing unit."""
    with _private_brain() as (brain, _):
        _, _, q = _three_marked(brain)
        _plant_out(q, _vec(_labels(brain), **out))
        assert out_role(q.units[0].out, M_OUT) is None
        assert _goal_credit(q)["units"][40][0] is None
    port, unit = _port()
    before = list(port.weights)
    port.apply(
        event_id="e0",
        units=(unit,),
        packet=("OWN", 15.0),
        target_latencies={0: 3},
        start=0.0,
        end=30.0,
        reward=1.0,
        learn=True,
        eligible=(True, True),
        delivered=[["A", 2]],
        per_event=True,
        unit_credit={"rows": (0, 1), "units": {0: (None, 1.3, 3, 1.0)}, "m": 0.031, "band": None},
    )
    assert port.weights == before


def test_without_the_marker_row_b_keeps_its_planted_rule():
    with _private_brain() as (brain, _):
        _, _, q = _three(brain)
        labels = _labels(brain)
        _plant_out(q, _vec(labels, GREET=0.30, GOAL=0.20))
        assert _goal_credit(q)["units"][40][0] is True  # out[GOAL] > 0, as built in row (b)


# ---- the posed read ----
def test_r_out_read_the_units_vote_reaches_the_out_v1_read_and_leaves_nothing_behind():
    def read(marked, vote=None):
        with _private_brain() as (brain, _):
            a, b, q = (_three_marked if marked else _three)(brain, w_target=0.8)
            if vote is not None:
                _plant_out(q, _vec(_labels(brain), **{vote: 1e6}))
            from test_g10_alpha_route import _read_episode

            a.read_held = b.read_held = lambda turns, **kw: "GOAL"  # planted: GG delivered, fires
            answer = brain.read_part_d_episode(
                Q, _read_episode(), part_turns=[_read_episode()] * 2, **_masks(q)
            )
            assert "_g9_posed_out" not in q.reader.learner.__dict__
            assert "_g9_posed_out" not in json.dumps(q.state_dict(), default=repr)
            return answer, _labels(brain)

    plain, labels = read(False)
    vote = next(x for x in labels if x != plain)
    assert read(False, vote)[0] == plain  # without the marker out is not on the posed read
    assert read(True, vote)[0] == vote


def test_r_out_teach_owed_an_out_v1_actor_is_never_taught():
    with _private_brain() as (brain, _):
        a, b, q = _three_marked(brain)
        (ea, _), (eb, _) = _part_events(brain, a, b)
        with pytest.raises(PosedRefused, match="OUT_RULE_OWED"):
            brain.learn_part_d_episode(Q, _episode(), part_events=[ea, eb], **_masks(q))


# ---- the factory door ----
@pytest.mark.parametrize("bad", ["no_m_out", "zero", "no_credit", "not_composite"])
def test_r_out_factory_refusals(bad):
    with _private_brain() as (brain, _):
        f = {**_marked(brain), "credit": posed_problem.COMPOSITE_CREDIT}
        if bad == "no_m_out":
            del f["m_out"]
        elif bad == "zero":
            f["m_out"] = 0.0
        elif bad == "no_credit":
            del f["credit"]
        else:
            del f["composite"]
        with pytest.raises(PosedRefused):
            posed_source({"op": "bind", "problem_id": Q, "factory": f})


def test_r_out_door_the_previous_build_refuses_the_factory_keys():
    old = _older_posed("0f4803f0")
    with _private_brain() as (brain, _):
        f = {**_marked(brain), "credit": posed_problem.COMPOSITE_CREDIT, "trace": "per_event"}
        assert posed_source({"op": "bind", "problem_id": Q, "factory": f})
        with pytest.raises(old.PosedRefused, match="factory fields"):
            old.posed_source({"op": "bind", "problem_id": Q, "factory": f})


# ---- the role-aware polytope ----
def test_r_role_polytope_both_roles_feasible_both_starts_outside_defaults_unchanged():
    and_point, not_and_point = [0.80, 0.80, 0.0, 0.0], [0.40, 0.40, 0.80, 0.80]
    assert composite_polytope_misses(and_point, exact=True) == []
    assert composite_polytope_misses(not_and_point, role="NOT_AND", exact=True) == []
    assert composite_polytope_margin(not_and_point, role="NOT_AND", exact=True) == pytest.approx(
        1.2 * math.exp(-1 / 8) - 1.0
    )
    assert composite_polytope_margin(not_and_point, role="NOT_AND", exact=True) >= COMPOSITE_MARGIN
    for start in ([0.80] * 4, [0.40] * 4):
        for role in ("AND", "NOT_AND"):
            assert composite_polytope_misses(start, role=role, exact=True)
    # defaults = INTENTS r2 (nine shifts, AND, tol 0): the r1 slice edges read as before
    assert composite_polytope_misses([0.66, 0.66, 0.0, 0.0]) == []
    assert composite_polytope_misses([0.65, 0.65, 0.0, 0.0])
    with pytest.raises(ValueError):
        composite_polytope_misses(and_point, role="OR")
