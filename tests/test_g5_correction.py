"""CORRECTION RULE, item step (plan row G5; docs/handoff/g5-correction-1228/DESIGN-1228.md): a
teacher gives one saved text of a solved problem a new answer. Fixtures only (seed 0); refused on
the live home (CORRECT_LIVE)."""

import copy

import pytest
from test_g9_posed_actor import _bind
from test_posed_reader_pa1 import _masks
from test_r2_replay_hydration import _close_for_restart, _private_brain, _restart, _semantic

from snn_data_lake.readout import posed_problem as pp
from snn_data_lake.readout.posed_problem import PosedRefused
from snn_data_lake.readout.taught_problems import PROBLEMS

PID, OTHER = "c1d", "i.S0C0"
WHO = {"teacher": "luan", "time": "2026-12-28T03:00:00Z"}
FLIP = {"GREET": "GOAL", "GOAL": "GREET"}


def _solved(brain, pid, code, *, first=0, mark=True):
    """One problem taught through the posed door until every text is right, then marked solved."""
    real, rule = brain.bind_part_d_reader, {}
    if code != pp.READER_CODE_VRLS:
        labels = list(brain.brain._ixn.responses)
        band = {"form": pp.READER_BAND_FORM, "w_max": pp.canonical_out_w_max(len(labels), 0)}
        rule = {
            "reader_teach": pp.READER_TEACH_RULE,
            "m_r": pp.reader_d1(pp._reader_learner(labels, 0, code)),
            "teach_cap": pp.teach_cap_for(pid, 0),
            "reader_band": band,
        }
    brain.bind_part_d_reader = lambda f: real({**f, "reader_code": code, **rule})
    try:
        _bind(brain, problem_id=pid, origin="constructed", arm="RSTDP_D", first=first)
    finally:
        del brain.bind_part_d_reader
    actor = brain._g9_actors[pid]
    (first_epoch,) = PROBLEMS[pid].teach_epochs(0, 1)
    for epoch in PROBLEMS[pid].teach_epochs(0, 100):
        for ep in epoch:
            brain.learn_part_d_episode(pid, ep, **_masks(actor))
        if _answers(brain, pid) == [ep[-1].label for ep in first_epoch]:
            break
    else:
        raise AssertionError("the fixture did not learn")
    if mark:
        brain._g9_apply_source({"op": "solved", "problem_id": pid})
    return actor


def _answers(brain, pid):
    return [a for a, _ in brain.held_output_record(pid)["items"]]


@pytest.fixture(scope="module", params=[pp.READER_CODE_EVENT, pp.READER_CODE_VRLS])
def solved(request):
    with _private_brain() as (brain, path):
        _solved(brain, PID, request.param)
        _solved(brain, OTHER, request.param, first=10)
        yield brain, path


def test_one_answer_changes_no_other_does_and_it_can_be_undone(solved):
    brain, _ = solved
    actor = brain._g9_actors[PID]
    before, other = _answers(brain, PID), brain.held_output_record(OTHER)
    turns = actor.saved_episodes()[3]
    row = brain.correct_posed(PID, turns, FLIP[before[3]], **WHO)
    assert row["op"] == "correct" and row["old"] == before[3] and brain._r2_fault is None
    want = [*before[:3], FLIP[before[3]], *before[4:]]
    assert _answers(brain, PID) == want and brain.held_output_record(OTHER) == other
    assert actor.reader.solved is not None and len(actor.factory["corrections"]) == 1
    # the newest answer is what a later check counts as right
    (epoch,) = PROBLEMS[PID].teach_epochs(0, 1)
    assert all(brain._g9_held(actor, epoch))
    # and back again: a wrong correction is undone by another one, nothing is deleted
    brain.correct_posed(PID, turns, before[3], **WHO)
    assert _answers(brain, PID) == before and len(actor.factory["corrections"]) == 2
    assert all(brain._g9_held(actor, epoch))


def test_a_correction_that_moves_another_answer_is_held_and_changes_nothing(solved, monkeypatch):
    brain, _ = solved
    actor = brain._g9_actors[PID]
    before = _answers(brain, PID)
    learned = copy.deepcopy(actor.reader.learner._snapshot())
    real = pp.PosedActor._correct_lessons

    def careless(self, turns, new, event_id):  # the plant: a second text is taught the wrong answer
        used = real(self, turns, new, event_id)
        return used + real(self, self.saved_episodes()[1], FLIP[before[1]], event_id)

    monkeypatch.setattr(pp.PosedActor, "_correct_lessons", careless)
    n = len(actor.factory.get("corrections", ()))
    row = brain.correct_posed(PID, actor.saved_episodes()[0], FLIP[before[0]], **WHO)
    assert row["op"] == "correct_held" and row["fixed"] and row["moved"] == [1]
    assert _answers(brain, PID) == before and actor.reader.learner._snapshot() == learned
    assert len(actor.factory.get("corrections", ())) == n and brain._r2_fault is None


def test_what_is_refused_by_name_before_anything_is_written(solved, monkeypatch):
    brain, _ = solved
    actor = brain._g9_actors[PID]
    turns = actor.saved_episodes()[0]
    old = _answers(brain, PID)[0]
    last = actor.last_event_id
    for bad, new, name in (
        (turns, old, "CORRECT_LABEL"),
        (turns, "no such label", "CORRECT_LABEL"),
        ([["not taught", "probe", None]], FLIP[old], "CORRECT_NOT_SAVED"),
    ):
        with pytest.raises(PosedRefused, match=name):
            brain.correct_posed(PID, bad, new, **WHO)
    row = {"op": "correct", "problem_id": PID, "turns": turns, "old": old, "new": FLIP[old], **WHO}
    with pytest.raises(PosedRefused, match="CORRECT_ONE_TRANSACTION"):
        brain._g9_apply_source({**row, "lessons": 1})
    with pytest.raises(PosedRefused, match="G9_SOLVED_FROZEN"):
        brain.learn_part_d_episode(PID, PROBLEMS[PID].episodes(0, "future")[0], **_masks(actor))
    monkeypatch.setattr(type(brain), "_g9_on_live_home", lambda self: True)
    with pytest.raises(PosedRefused, match="CORRECT_LIVE"):
        brain.correct_posed(PID, turns, FLIP[old], **WHO)
    assert actor.last_event_id == last and brain._r2_fault is None


def test_an_open_problem_is_taught_and_not_corrected():
    with _private_brain() as (brain, _):
        actor = _solved(brain, OTHER, pp.READER_CODE_EVENT, mark=False)
        old = _answers(brain, OTHER)[0]
        with pytest.raises(PosedRefused, match="CORRECT_UNSOLVED"):
            brain.correct_posed(OTHER, actor.saved_episodes()[0], FLIP[old], **WHO)


@pytest.mark.parametrize("saved_first", [False, True])
def test_a_correction_survives_a_crash_and_a_restart(saved_first):
    """From the journal alone (`saved_first` False: no checkpoint has it) and from a checkpoint."""
    with _private_brain() as (brain, private):
        actor = _solved(brain, OTHER, pp.READER_CODE_EVENT)
        old = _answers(brain, OTHER)[0]
        assert brain._flush_interaction_learner()
        row = brain.correct_posed(OTHER, actor.saved_episodes()[0], FLIP[old], **WHO)
        assert row["op"] == "correct"
        if saved_first:
            assert brain._flush_interaction_learner()
        expected = _semantic(brain)
        brain._r2_close("constructed_crash", RuntimeError("after a correction"))
        _close_for_restart(brain)
        restarted = _restart(private)
        assert restarted["fault"] is None and restarted["semantic"] == expected
        assert restarted["redo"] == (0 if saved_first else 1)
