"""The lake-replay sampler (G6-REPLAY-RING-BOUND-ROW-1221.md step 2 (c)+(b)): mechanics only.
Exploratory; no retention is read here (that needs its own prereg and claimed seeds)."""

import copy

import pytest

from snn_data_lake.instruments import g6_mask_binding as g
from snn_data_lake.readout.interaction_learning import (
    _REPLAY_CAP,
    SpikingInteractionLearner,
    _utterance_key,
)

SEED = 12031  # the reds seed
STAGES = [
    ("nrem", {"presentations": 24, "structural_candidates": None}),
    ("rem", {"presentations": 8, "structural_candidates": None}),
]


def _events(rows, start=1):
    return [
        {"event_id": f"{start + i}-0", "kind": kind, "source": _utterance_key(text),
         "target": label, "split": "train"}
        for i, (kind, text, label) in enumerate(rows)
    ]  # fmt: skip


def _teach(pairs):
    return [("teach", text, label) for text, label in pairs]


#: an old lesson, then enough newer ones to push it out of the 64-entry ring
OLD = _teach([("old one", "A"), ("old two", "A")])
LONG = OLD + _teach([(f"newer {i}", "B") for i in range(_REPLAY_CAP)])


def _by_id(events):
    return {e["event_id"]: e for e in events}


def _learner(events):
    ixn = SpikingInteractionLearner(["A", "B"], 52, seed=SEED)
    for e in events:
        ixn.learn_turn(e["source"], None, feedback=e["target"])
    return ixn


def test_a_lesson_the_ring_lost_is_in_the_nights_plan():
    events = _events(LONG)
    ring = [key for *_, key in _learner(events)._replay]
    assert not {"old one", "old two"} & set(ring)
    plan = g.lake_night(events, SEED)
    drawn = {_by_id(events)[i]["source"] for i in plan["ids"]}
    assert {"old one", "old two"} <= drawn and len(plan["ids"]) == _REPLAY_CAP


def test_tasks_share_the_night_equally_whatever_their_age_or_size():
    rows = [(f"a {i}", "A") for i in range(20)] + [(f"b {i}", "B") for i in range(500)]
    events = _events(_teach(rows))
    plan = g.lake_night(events, SEED, size=10)
    labels = [_by_id(events)[i]["target"] for i in plan["ids"]]
    assert labels.count("A") == labels.count("B") == 5
    assert len(set(plan["ids"])) == 10


def test_more_tasks_than_places_rotates_with_the_seed():
    events = _events(_teach([(f"line {i}", f"T{i}") for i in range(40)]))
    drawn = [set(g.lake_night(events, s, size=8)["ids"]) for s in range(60)]
    assert all(len(d) == 8 for d in drawn) and len(set().union(*drawn)) == 40


def test_an_input_taught_twice_replays_only_the_latest_answer():
    events = _events(_teach([("same", "A"), ("other", "A"), ("Same ", "B")]))
    plan = g.lake_night(events, SEED)
    assert sorted(plan["ids"]) == ["2-0", "3-0"] and plan["superseded"] == 1


def test_the_brains_own_guess_never_replaces_a_taught_answer():
    events = _events([("teach", "same", "A"), ("turn", "same", "B"), ("turn", "free", "B")])
    plan = g.lake_night(events, SEED)
    assert sorted(plan["ids"]) == ["1-0", "3-0"]


def test_an_exam_item_is_never_drawn():
    events = _events(_teach([("lesson", "A"), ("exam", "B")]))
    events[1]["split"] = "heldout"
    assert g.lake_night(events, SEED)["ids"] == ["1-0"]


def test_an_empty_lake_plans_an_empty_night():
    assert g.lake_night([], SEED)["ids"] == []


def test_the_plan_repeats_and_ignores_what_came_after_its_cursor():
    events = _events(LONG)
    plan = g.lake_night(events, SEED)
    assert plan == g.lake_night(copy.deepcopy(events), SEED)
    assert plan["ids"] != g.lake_night(events, SEED + 1)["ids"]
    later = events + _events(_teach([("old one", "B")]), start=len(events) + 1)
    assert g.lake_night(later, SEED, cursor=plan["cursor"]) == plan


def test_a_redo_from_the_saved_plan_is_exact_even_after_a_later_correction():
    events = _events(LONG)
    plan = g.lake_night(events, SEED)
    first, redo = _learner(events), _learner(events)
    before, ring = first.weights(), list(first._replay)
    report = g.lake_bout(first, events, plan, STAGES)
    later = events + _events(_teach([("old one", "B")]), start=len(events) + 1)
    again = g.lake_bout(redo, later, plan, STAGES)
    assert first.weights() == redo.weights() != before
    assert report.to_dict() == again.to_dict() and report.stages[0].presentations == 24
    assert first._replay == ring  # the wake ring is put back


def test_a_plan_the_lake_does_not_support_is_refused_before_anything_moves():
    events = _events(_teach([("same", "A"), ("same", "B")]))
    plan = g.lake_night(events, SEED)
    ixn = _learner(events)
    before = ixn.weights()
    for bad in ("1-0", "99-0"):  # superseded; not in the lake
        with pytest.raises(g.MaskRefused, match="latest answer"):
            g.lake_bout(ixn, events, {**plan, "ids": [bad]}, STAGES)
    ixn.event_sink = lambda *a: None
    with pytest.raises(g.MaskRefused, match="persistent"):
        g.lake_bout(ixn, events, plan, STAGES)
    assert ixn.weights() == before


@pytest.mark.pool
def test_a_night_planned_from_a_real_brains_home_reads_its_latest_answers():
    from test_r2_replay_hydration import _private_brain

    from snn_data_lake.substrate import home

    with _private_brain() as (brain, _):
        brain.brain.teach("the oldest lesson", "GREET")
        brain.brain.teach("the oldest lesson", "GOAL")
        brain.brain.teach("a second line", "GREET")
        assert brain._flush_interaction_learner()
        events = g.r2_events(home.load_state("interaction_learner.json"))
        plan = g.lake_night(events, SEED)
        got = {(_by_id(events)[i]["source"], _by_id(events)[i]["target"]) for i in plan["ids"]}
        assert got == {("the oldest lesson", "GOAL"), ("a second line", "GREET")}
        assert plan["superseded"] == 1
