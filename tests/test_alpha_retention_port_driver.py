"""Reds for the (a) re-cut driver fixes (A+B 2026-12-07 06:59Z; why-look on "part moved"): the
part check reads the part's OWN state and answers, never the population-wide held_digest; a forced
admit is offered only while P's held read is not all right; a moved answer is NOT RETAINED."""

import alpha_retention_port as drv
from test_g10_composite_port import _bind_q, _quiet_parts
from test_multi_problem_port_2b import _port_brain


def test_part_mark_ignores_another_actors_join_while_held_digest_moves():
    """The detector defect the why-look named: a join moves held_digest with no answer moved."""
    with _port_brain() as (brain, _):
        a, _b = _quiet_parts(brain)
        mark, digest = drv._part_mark(a), a.held_digest()
        answers = drv._part_answers(brain, "ii.xor")
        _bind_q(brain)
        a = brain._g9_actors["ii.xor"]
        assert a.held_digest() != digest  # population-wide: moved by Q's join
        assert drv._part_mark(a) == mark
        assert drv._part_answers(brain, "ii.xor") == answers


def test_part_mark_moves_when_the_parts_own_learner_moves():
    with _port_brain() as (brain, _):
        a, _b = _quiet_parts(brain)
        mark = drv._part_mark(a)
        n = a.reader.learner.neurons[0]
        n.w[0] += 0.25
        assert drv._part_mark(a) != mark


def test_offer_only_while_the_held_read_is_not_all_right():
    assert drv._should_offer([True] * 4 + [False] * 4)
    assert not drv._should_offer([True] * 8)


def test_a_moved_part_answer_reads_not_retained_with_item_detail():
    p2 = {"right_x4": True, "polytope_inside": True, "spikes_right": True, "min_lead": 1.0}
    moves = drv._part_moves(
        {"ii.twin": ["GOAL", "GREET"]}, {"ii.twin": ["GOAL", "GOAL"]}, {"x": 1}, {"x": 2}
    )
    assert moves["moves"] == [{"part": "ii.twin", "item": 1, "old": "GREET", "new": "GOAL"}]
    assert drv._verdict([], p2, moves["moves"], 0.2) == "NOT RETAINED (part moved)"
    assert drv._verdict([], p2, [], 0.2) == "RETAINED"
    assert drv._verdict([], p2, [], 2.0) == "BELOW FLOOR"
    assert drv._verdict(["B red"], p2, [], 0.2) == "INSTRUMENT FAULT"


def test_a_digest_keyed_refusal_is_flagged_as_a_src_digest_alarm():
    r = {
        "p_bind_refused": None,
        "P_growth": {"checkpoints": [{"reason": "admit waits for its own step"}]},
        "part_teach": {"ii.twin_reason": "G9_SOLVED_FROZEN: no teach"},
    }
    assert drv._digest_alarms(r) == []
    r["part_teach"]["ii.xor_reason"] = "refused: composite held items changed"
    assert drv._digest_alarms(r) == ["refused: composite held items changed"]
