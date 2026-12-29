"""LEARNED AGAIN, part 2 (docs/handoff/relearn-1228/DESIGN-1229-r7.md section 6): corrected and
combined problems, and practice in pieces. Small constructed homes; bookkeeping, not a measure of
learning."""

import json

import pytest
import test_group_rule_correction as web
import test_recipe_group_correction as recipes
from test_combined_skill import NEW, OLD, ONE, SEED, TWO, ready  # noqa: F401
from test_g5_correction import FLIP, PID, _answers, _solved
from test_g9_posed_actor import _tamper_behaviour
from test_multi_problem_port_2b import _port_brain
from test_multi_problem_port_2di import _two
from test_night_practice import _made, _night
from test_r2_replay_hydration import _close_for_restart, _private_brain
from test_recipe_group_correction import group, shared  # noqa: F401
from test_relearn_posed import A, B, _again, _ops, _plant, _refused, _rows
from test_rule_correction import RULE, WHO, _new

from snn_data_lake.engine.brain import Brain
from snn_data_lake.instruments import shared_home as sh
from snn_data_lake.readout import posed_problem as pp
from snn_data_lake.readout.posed_problem import PosedRefused


@pytest.mark.parametrize("undo", [False, True])
def test_a_corrected_problem_comes_back_with_its_corrections(undo, monkeypatch):
    monkeypatch.setattr(pp, "RULE_REST", 0.2)  # this small brain's own limit
    with _private_brain() as (brain, _):
        actor = _solved(brain, PID, pp.READER_CODE_EVENT)
        assert brain.correct_rule(PID, RULE, _new(brain), **WHO)["op"] == "correct_rule"
        if undo:
            brain.undo_rule(PID, **WHO)
        old = _answers(brain, PID)[0]
        turns = actor.saved_episodes()[0]
        got = brain.correct_posed(PID, turns, FLIP[old], **WHO)["op"]
        was, answers = actor._learner_mark(), _answers(brain, PID)
        told = actor.factory.get("corrections")
        brain = _refused(brain, PID)
        _plant(monkeypatch)  # this fixture's reader was marked solved with some new texts wrong
        # the four conditions are asked again: with a stricter limit the rule isn't taken
        with monkeypatch.context() as patch:
            patch.setattr(pp, "RULE_REST", 0.0)
            with pytest.raises(PosedRefused, match="RELEARN_FAILED: RELEARN_RULE"):
                brain.relearn_posed(PID)
        row = _rows(PID)[-1]
        assert row["op"] == "relearn_failed" and "RELEARN_RULE" in row["why"]
        assert row["check"] is None and list(brain._g9_refused) == [PID]
        with pytest.raises(PosedRefused, match="RELEARN_SAME_AGAIN"):  # not every night again
            brain.relearn_posed(PID)
        # the solve's exam texts must be answered alike on the stand-in and among today's units
        asked = iter([[("GOAL", "GOAL")], [("GREET", "GOAL")]])
        with monkeypatch.context() as patch:
            patch.setattr(pp, "_source_receipt", lambda: {"a third": "build"})
            patch.setattr(pp, "relearn_reads", lambda *_: next(asked))
            with pytest.raises(PosedRefused, match="RELEARN_FAILED: RELEARN_JOINED"):
                brain.relearn_posed(PID)
        monkeypatch.setattr(pp, "_source_receipt", lambda: {"another": "build"})
        row = brain.relearn_posed(PID)
        actor = brain._g9_actors[PID]
        assert got in ("correct", "correct_held") and row["failed_before"] == 2
        assert actor._learner_mark() == was and _answers(brain, PID) == answers
        assert actor.factory.get("corrections") == told
        after = _again(brain)
        try:
            assert after._r2_fault is None and _answers(after, PID) == answers
        finally:
            after.close()


@pytest.mark.parametrize("corrected", [False, True])
def test_a_web_group_comes_back_by_its_mark(corrected):
    with _private_brain() as (brain, _):
        actor = web._learn(brain)
        if corrected:
            row = brain.correct_rule(web.GROUP, *web._case(brain), **WHO)
            assert row["op"] == "correct_rule"
        was, table = actor._learner_mark(), web._table(brain)
        brain = _refused(brain, web.GROUP)
        row = brain.relearn_posed(web.GROUP)
        assert row["check"] == [0, 16] and row["same_as_solved"] is None
        assert brain._g9_actors[web.GROUP]._learner_mark() == was and web._table(brain) == table
        assert brain._g9_composite_retire_check(web.GROUP, {}) == (16, None)
        brain.close()


def test_a_corrected_group_of_recipes_comes_back(group, monkeypatch):  # noqa: F811
    """PR 283's lists `fixed` and `harmed` belong to the mark that decides here (B 18:44Z)."""
    brain, pid = group, recipes.GROUP
    monkeypatch.setattr(pp, "RULE_REST", 0.2)
    case = ["GOAL", "GREET"]
    (old,) = {a for pair, a in recipes._table(brain).values() if list(pair) == case}
    assert brain.correct_rule(pid, case, FLIP[old], **WHO)["op"] == "correct_rule"
    actor = brain._g9_actors[pid]
    was, table, probe = actor._learner_mark(), recipes._table(brain), actor.factory["rule_probe"]
    assert brain._flush_interaction_learner()
    _close_for_restart(brain)
    _tamper_behaviour(pid)
    brain = recipes.small.gc.make(SEED)
    try:
        assert list(brain._g9_refused) == [pid]
        row = brain.relearn_posed(pid)
        actor = brain._g9_actors[pid]
        assert row["check"][0] == 0 < row["check"][1]
        assert actor._learner_mark() == was and recipes._table(brain) == table
        assert actor.factory["rule_probe"] == probe
    finally:
        brain.close()


def test_a_group_that_a_night_built_comes_back_and_waits_for_its_parts(ready, monkeypatch):  # noqa: F811
    brain = ready[0]
    _close_for_restart(brain)
    built = sh.night_practice([ONE, TWO, NEW], SEED, combine=True, **OLD)
    brain = ready[0] = _made(built)
    _night(brain)
    was = brain._g9_actors[NEW]._learner_mark()
    assert brain._flush_interaction_learner()
    _close_for_restart(brain)
    _tamper_behaviour(NEW)
    brain = ready[0] = _made(None)
    assert list(brain._g9_refused) == [NEW]
    gone = brain._g9_actors.pop(ONE)
    with pytest.raises(PosedRefused, match="RELEARN_PARTS"):  # its part comes first
        brain.relearn_posed(NEW)
    brain._g9_actors[ONE] = gone

    # the mark comes from the journal, so a reader that learned otherwise can't agree with itself
    real = Brain._relearn_lessons

    def spoiled(self, pid, *args):
        out = real(self, pid, *args)
        actor = self._g9_actors[pid]
        neurons = actor.reader.learner.neurons  # each label gets another one's weights
        for neuron, w in zip(neurons, [n.w for n in neurons[1:]] + [neurons[0].w], strict=True):
            neuron.w = list(w)
        return out

    with monkeypatch.context() as patch:
        patch.setattr(Brain, "_relearn_lessons", spoiled)
        patch.setattr(pp, "relearn_check", lambda *_: (8, 0))
        with pytest.raises(PosedRefused, match="RELEARN_FAILED"):
            brain.relearn_posed(NEW)
    assert _rows(NEW)[-1]["groups"] == [NEW] and list(brain._g9_refused) == [NEW]
    monkeypatch.setattr(pp, "_source_receipt", lambda: {"another": "build"})
    parts = [brain._g9_actors[p].held_digest() for p in (ONE, TWO)]
    row = brain.relearn_posed(NEW)
    assert row["check"][0] <= 2 and row["check"][1] == 8
    assert brain._g9_actors[NEW]._learner_mark() == was
    assert [brain._g9_actors[p].held_digest() for p in (ONE, TWO)] == parts


def test_a_group_that_a_night_built_and_a_teacher_corrected_comes_back(ready, monkeypatch):  # noqa: F811
    """Reviewer E: its night's exam is asked at its solve row, before the correction."""
    brain = ready[0]
    _close_for_restart(brain)
    brain = ready[0] = _made(sh.night_practice([ONE, TWO, NEW], SEED, combine=True, **OLD))
    _night(brain)
    for name, small in (("RULE_TEXTS", 2), ("RULE_SEEN", (1, 3)), ("RULE_REST", 1.0)):
        monkeypatch.setattr(pp, name, small)  # two saved texts a case here
    for case in (["GOAL", "GREET"], ["GREET", "GOAL"], ["GREET", "GREET"], ["GOAL", "GOAL"]):
        new = "GREET" if case == ["GOAL", "GOAL"] else "GOAL"
        row = brain.correct_rule(NEW, case, new, **WHO)
        if row["op"] == "correct_rule":
            break
    assert row["op"] == "correct_rule"
    was = brain._g9_actors[NEW]._learner_mark()
    assert brain._flush_interaction_learner()
    _close_for_restart(brain)
    _tamper_behaviour(NEW)
    brain = ready[0] = _made(None)
    row = brain.relearn_posed(NEW)
    assert row["check"][1] == 8 and brain._g9_actors[NEW]._learner_mark() == was


@pytest.mark.parametrize("how", ["ticks", "moved", "closed"])
def test_in_pieces_the_brain_lives_between_the_lessons(how, monkeypatch):
    with _port_brain() as (brain, _):
        _, a, _ = _two(brain)
        brain._g9_apply_source({"op": "solved", "problem_id": B})
        was = a._learner_mark()
        practice = sh.night_practice([], 0, piece=1, relearn=True)
        brain = _refused(brain, A, multi_problem_port=True, night_practice=practice)
        monkeypatch.setattr(brain, "_append_budget", 1, raising=False)
        _plant(monkeypatch)
        practice(brain)
        assert practice.running and list(brain._g9_refused) == [A]  # a stop after one row
        if how == "closed":
            _close_for_restart(brain)
            assert not practice.running and "relearn" not in json.dumps(_ops(A))
            brain = _again(brain, multi_problem_port=True)
            assert list(brain._g9_refused) == [A]
            assert brain.relearn_posed(A)["failed_before"] == 0
        else:
            pieces = 1
            while practice.running:
                if how == "moved" and pieces == 2:
                    brain._g9_population.learned.weights[0] += 0.5
                assert brain._r2_lock.acquire(blocking=False)  # nothing holds the common lock
                brain._r2_lock.release()
                practice(brain)
                pieces += 1
            assert pieces > 5
        if how == "moved":  # no fault and no row, but not silent
            assert list(brain._g9_refused) == [A] and "relearn" not in json.dumps(_ops(A))
            (told,) = brain.state()["night_practice"]["not_learned_again"][A]
            assert "population" in told and brain._practice_fault is None
            _close_for_restart(brain)
            practice = sh.night_practice([], 0, piece=1, relearn=True)
            brain = _again(brain, multi_problem_port=True, night_practice=practice)
            assert brain.state()["night_practice"]["not_learned_again"] == {A: [told]}  # still
        else:
            assert brain._g9_actors[A]._learner_mark() == was and not brain._g9_refused
        brain.close()
