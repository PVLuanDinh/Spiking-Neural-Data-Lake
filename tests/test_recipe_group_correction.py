"""How the owner corrects one row of the rule of a group whose parts are solved problems
(docs/handoff/rule-correction-1228/RECIPE-GROUPS-1228.md). Fixtures only."""

import itertools
import json
from types import SimpleNamespace

import pytest
import test_g3_shared_home as small
import test_pairs_group as pairs
from test_g5_correction import FLIP
from test_two_answers import RULES

from snn_data_lake.growth.growth_loop import held_items
from snn_data_lake.readout import posed_problem as pp
from snn_data_lake.readout import taught_problems as tp
from snn_data_lake.readout.posed_problem import PosedRefused
from snn_data_lake.readout.taught_problems import LABELS, Turn, growth_problem

shared = pairs.shared
GROUP, PARTS = pairs.GROUP, [small.ONE, small.TWO]
SLOT, DEAL = GROUP.split(".")[1], tp.gs_deal
WHO = {"teacher": "test:fixture", "time": "2026-12-28T18:00:00Z"}
RULE = RULES["first yes, second no"]


def _pair(brain, turns):
    return [brain._g9_actors[p].read_held(turns) for p in PARTS]


@pytest.fixture
def group(shared, monkeypatch):
    """Two grown problems and a group that learned a rule over what they say about its own texts."""
    brain = shared
    few = tp.gs_deal

    def deal(seed):  # the group's own texts: more than the two word groups of its parts
        slots, redraws = few(seed)
        own = {k: v[:10] for k, v in DEAL(seed)[0][SLOT].items()}
        return {**slots, SLOT: own}, redraws

    monkeypatch.setattr(tp, "gs_deal", deal)
    pairs.grow_shared(brain, GROUP)
    actor = brain._g9_actors[GROUP]
    said = [(ep, _pair(brain, ep)) for ep in actor.saved_episodes()]
    with monkeypatch.context() as m:  # each lesson's row would read all of a part's texts again
        m.setattr(brain, "held_output_record", lambda part: {"digest": "0" * 16})
        for _, (ep, pair) in itertools.product(range(12), said):
            label = LABELS[RULE(*(LABELS.index(a) for a in pair))]
            brain.learn_part_d_episode(
                GROUP,
                [Turn(ep[0][0], "probe", label)],
                part_turns=[[Turn(ep[0][0], "probe", None)]] * 2,
                neuron_mask=[True] * len(actor.reader.learner.neurons),
                return_mask=[True] * len(actor.port.rows),
                return_neutered=False,
            )
    brain._g9_apply_source({"op": "solved", "problem_id": GROUP})
    brain.grower.ledger.set_state(GROUP, "SOLVED")
    return brain


def _table(brain):
    """{text: (what its parts say, what the group answers)} for each text, taught or not."""
    actor = brain._g9_actors[GROUP]
    texts = actor.saved_episodes() + actor.never_taught(("validation", "future"))
    out = {}
    for ep in texts:
        pair = _pair(brain, ep)
        out[ep[0][0]] = tuple(pair), actor.read_held(ep, parts=pair)
    return out


def test_one_row_changes_the_later_checks_know_it_and_an_undo_and_a_restart_keep_it(
    group, monkeypatch
):
    brain, actor = group, group._g9_actors[GROUP]
    before, mark = _table(brain), actor.factory["composite_solved"]
    n, saved = len(actor.saved_episodes()), actor.saved_episodes()
    assert mark["said"] == [_pair(brain, ep) for ep in saved]
    case = ["GOAL", "GREET"]
    (old,) = {a for pair, a in before.values() if list(pair) == case}
    problem, seed = growth_problem(GROUP), actor.factory["seed"]
    held, new = held_items(brain, problem, seed), FLIP[old]
    # the new answer clings to the words of two texts: with a strange pair they answer wrong
    row = brain.correct_rule(GROUP, case, new, **WHO)
    wrong = row["probe"]["harmed"]
    assert row["op"] == "correct_rule_held" and _table(brain) == before
    assert row["rest"]["changed"] == [] and set(map(int, wrong)) <= set(row["texts"])
    assert len(row["probe"]["changed"]) == len(wrong) == 2 > 0.1 * row["probe"]["read"]
    monkeypatch.setattr(pp, "RULE_REST", 0.2)  # this small group's own limit
    row = brain.correct_rule(GROUP, case, new, **WHO)
    assert row["op"] == "correct_rule" and row["said"] == mark["said"], row
    after = _table(brain)
    assert {a for pair, a in after.values() if list(pair) == case} == {new}
    others = [t for t, (pair, _) in before.items() if list(pair) != case]
    assert sum(after[t] != before[t] for t in others) <= 0.1 * len(others)
    # growth and every later check hold the group to the corrected rule
    held_now = held_items(brain, problem, seed)
    assert all(held_now[k] for k in row["texts"])
    assert [h for k, h in enumerate(held_now) if k not in row["texts"]] == [
        h for k, h in enumerate(held) if k not in row["texts"]
    ]
    strange = list(brain._g9_parts_say(GROUP, brain._g9_actors, n))
    assert row["probe"]["fixed"] == [k for k, pair in enumerate(strange) if pair == case]
    assert (
        row["probe"]["harmed"] == wrong and row["probe"]["case"][0] == row["probe"]["case"][1] >= 3
    )
    # a corrected text that the mark asks with a pair outside the case keeps the mark's answer (A)
    other = [k for k in row["texts"] if k not in row["probe"]["fixed"] and str(k) not in wrong]
    probe = brain._g9_composite_probe(GROUP, {})
    assert other and all(probe[k] == mark["probe"][k] for k in other)
    assert brain._g9_composite_retire_check(GROUP, {}) == (n, None)
    real = actor.read_held

    def moved(turns, parts=None):
        said = real(turns, parts=parts)
        return FLIP[said] if turns == saved[0] else said

    staged = SimpleNamespace(factory=actor.factory, read_held=moved, first_round=actor.first_round)
    _, (_, fields) = brain._g9_composite_retire_check(GROUP, {GROUP: staged})
    assert fields["changed"] == [0]

    state = json.dumps(actor.state_dict(), sort_keys=True)
    again = small._restarted(brain)
    try:
        actor = again._g9_actors[GROUP]
        assert again._r2_fault is None and json.dumps(actor.state_dict(), sort_keys=True) == state
        assert again._g9_composite_retire_check(GROUP, {}) == (n, None)
        again.undo_rule(GROUP, **WHO)
        assert _table(again) == before and "rule_probe" not in actor.factory
        assert again._g9_composite_retire_check(GROUP, {}) == (n, None)
        back = held_items(again, problem, seed)  # the undo names the old answer as the right one
        assert all(h if k in row["texts"] else h == held[k] for k, h in enumerate(back))

        # an answer that an earlier correction harmed counts too, and the sum has the same limit (B)
        rest = [
            k
            for k in range(n)
            if k not in row["probe"]["fixed"] and k not in row["probe"]["changed"]
        ]
        for more, op in ((1, "correct_rule"), (len(rest) // 4, "correct_rule_held")):
            right = [FLIP[a] if k in rest[:more] else a for k, a in enumerate(mark["probe"])]
            actor.factory = {**actor.factory, "composite_solved": {**mark, "probe": right}}
            with pytest.raises(PosedRefused, match="RULE_MOVED"):  # lost, and by no correction (E)
                again.correct_rule(GROUP, case, new, **WHO)
            harmed = {str(k): [right[k], mark["probe"][k]] for k in rest[:more]}
            earlier = {"fixed": {}, "harmed": harmed}
            actor.factory = {**actor.factory, "rule_probe": earlier}
            got = again.correct_rule(GROUP, case, new, **WHO)
            assert got["op"] == op and got["probe"]["harmed"] == wrong | harmed
            if op == "correct_rule":
                assert again._g9_composite_retire_check(GROUP, {}) == (n, None)
                again.undo_rule(GROUP, **WHO)
                assert actor.factory["rule_probe"] == earlier
    finally:
        again.close()


def test_what_is_refused(group, monkeypatch):
    brain, case = group, ["GOAL", "GREET"]
    with pytest.raises(PosedRefused, match="CORRECT_PART"):
        brain.correct_rule(PARTS[0], ["ace"], "GOAL", **WHO)
    part = brain._g9_actors[PARTS[1]]
    with monkeypatch.context() as m:
        m.setattr(part.reader, "solved", None)
        with pytest.raises(PosedRefused, match="RULE_PARTS:"):
            brain.correct_rule(GROUP, case, "GOAL", **WHO)
    actor = brain._g9_actors[GROUP]
    kept = actor.factory
    old = {k: v for k, v in kept["composite_solved"].items() if k != "said"}
    actor.factory = {**kept, "composite_solved": old}
    with pytest.raises(PosedRefused, match="RULE_MARK_OLD"):
        brain.correct_rule(GROUP, case, "GOAL", **WHO)
    actor.factory = kept
    real, first = part.read_held, brain._g9_actors[GROUP].saved_episodes()[0]
    monkeypatch.setattr(
        part, "read_held", lambda t, **k: FLIP[real(t, **k)] if t == first else real(t, **k)
    )
    with pytest.raises(PosedRefused, match="RULE_PARTS_MOVED"):
        brain.correct_rule(GROUP, case, "GOAL", **WHO)
