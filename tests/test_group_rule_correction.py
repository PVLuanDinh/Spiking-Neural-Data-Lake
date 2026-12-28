"""How the owner corrects the rule of a group that hears two answers, and who looks at the web's
answers again (docs/handoff/rule-correction-1228/GROUPS-1228.md). Fixtures only."""

import json
from pathlib import Path
from types import SimpleNamespace

import pytest
from test_g5_correction import FLIP
from test_g10_alpha_route import PARTS
from test_r2_replay_hydration import _close_for_restart, _private_brain
from test_two_answers import texts
from test_web_group import GROUP, SAYS, mark
from test_web_think import WEB, bind, teach_stated

from snn_data_lake.engine.brain import make_brain
from snn_data_lake.growth.growth_loop import held_items
from snn_data_lake.readout import corrections
from snn_data_lake.readout.posed_problem import PosedRefused, web_labels
from snn_data_lake.readout.taught_problems import growth_problem
from snn_data_lake.sensorimotor import web_think

WHO = {"teacher": "test:fixture", "time": "2026-12-28T07:00:00Z"}
CASE = ["yes", "no"]


def _learn(brain):
    bind(brain, problem=GROUP)
    teach_stated(brain, GROUP)
    mark(brain)
    return brain._g9_actors[GROUP]


@pytest.fixture(scope="module")
def group():
    with _private_brain() as (brain, _):
        _learn(brain)
        yield brain


@pytest.fixture
def brain(group):
    """The marked group, with no line waiting, and its rule put back afterwards."""
    before = _table(group)
    yield group
    for path in corrections.folder().glob("*"):
        path.unlink()
    if _table(group) != before:
        group.undo_rule(GROUP, **WHO)
    assert _table(group) == before


def _table(brain, new=2):
    """What the group answers to `new` texts that were never taught, for each pair of facts."""
    actor = brain._g9_actors[GROUP]
    out = {}
    for text, _ in texts()[1][:new]:
        for a in SAYS:
            for b in SAYS:
                said = actor.read_held(
                    [[text, "probe", None]], parts=web_labels(actor.factory, [a, b])
                )
                out.setdefault((a, b), []).append(said)
    return out


def _case(brain):
    """The case CASE as labels, and the other answer than most new texts of it get now."""
    actor, now = brain._g9_actors[GROUP], _table(brain)[tuple(CASE)]
    return web_labels(actor.factory, CASE), FLIP[max(set(now), key=now.count)]


def test_one_row_of_the_group_changes_also_for_new_texts_and_no_other_does(brain):
    before, (case, new) = _table(brain, 16), _case(brain)
    parts = {p: brain._g9_actors[p].held_digest() for p in PARTS}
    row = brain.correct_rule(GROUP, case, new, **WHO)
    assert row["op"] == "correct_rule" and len(row["texts"]) == 4 and row["case"] == [12, 12]
    assert row["rest"]["read"] == 36
    now = _table(brain, 16)
    assert set(now[tuple(CASE)]) == {new}
    others = [p for p in before if p != tuple(CASE)]
    assert sum(a != b for p in others for a, b in zip(now[p], before[p], strict=True)) <= 1
    assert {p: brain._g9_actors[p].held_digest() for p in PARTS} == parts
    # every later check holds the group to the corrected rule, not to what its mark recorded
    actor = brain._g9_actors[GROUP]
    assert all(held_items(brain, growth_problem(GROUP), actor.factory["seed"]))
    assert brain._g9_composite_retire_check(GROUP, {}) == (16, None)
    # and it refuses a retirement that changes an answer, a corrected one or any other
    real = actor.read_held
    for k in (row["texts"][0], min(set(range(16)) - set(row["texts"]))):
        text = actor.saved_episodes()[k]

        def moved(turns, parts=None, text=text):
            said = real(turns, parts=parts)
            return FLIP[said] if turns == text else said

        staged = SimpleNamespace(factory=actor.factory, read_held=moved)
        items, (why, fields) = brain._g9_composite_retire_check(GROUP, {GROUP: staged})
        assert (items, why) == (16, "composite held items changed") and fields["changed"] == [k]
        assert fields["corrected"] == 4
    digest = actor.held_digest()
    brain.undo_rule(GROUP, **WHO)
    assert _table(brain, 16) == before and actor.held_digest() != digest
    assert brain._g9_composite_retire_check(GROUP, {}) == (16, None)


def test_what_a_group_refuses(brain, monkeypatch):
    case, new = _case(brain)
    with pytest.raises(PosedRefused, match="RULE_PAIR"):
        brain.correct_rule(GROUP, ["jar"], new, **WHO)
    with pytest.raises(PosedRefused, match="RULE_FEW: 0 of 4"):
        brain.correct_rule(GROUP, case, FLIP[new], **WHO)
    actor = brain._g9_actors[GROUP]
    with pytest.raises(PosedRefused, match="RULE_SAID"):
        actor.rule_check(case, new)
    third = next(x for x in actor.reader.labels if x not in FLIP)
    with pytest.raises(PosedRefused, match="RULE_FACT"):  # it can mean nothing here
        brain.correct_rule(GROUP, case, third, **WHO)
    assert corrections._spoken(brain, GROUP, third) == third
    said = brain.rule_said(GROUP)
    with monkeypatch.context() as recipes:  # its parts are recipes: refused until that is tried
        recipes.delitem(actor.factory["composite"], "web")
        with pytest.raises(PosedRefused, match="RULE_RECIPES"):
            actor.rule_check(case, new, said)
    with pytest.raises(
        PosedRefused, match="CORRECT_COMPOSITE"
    ):  # one answer of a group: the web word
        brain.correct_posed(GROUP, actor.saved_episodes()[0], new, **WHO)


def test_the_owner_says_it_with_yes_and_no(brain, monkeypatch):
    case, new = _case(brain)
    word = {new: "yes" if new == WEB["yes"] else "no"}[new]
    monkeypatch.setattr(brain, "_asleep", False)
    line = f"correct {GROUP}: every Yes no = {word.capitalize()}"  # as a phone writes it
    out = brain.respond(line, human=True)
    old = {"yes": "no", "no": "yes"}[word]
    assert f"would change 4 saved answers of {GROUP} from {old}." in out["reply"]
    monkeypatch.setattr(brain, "_asleep", True)
    (came,) = corrections.step(brain).values()
    assert came.startswith(f"done: 4 saved answers of {GROUP} are {word} now") and set(
        _table(brain)[tuple(CASE)]
    ) == {new}


@pytest.mark.parametrize("saved_first", [False, True])
def test_a_corrected_group_survives_a_crash_and_a_restart(saved_first):
    with _private_brain() as (brain, _):
        actor = _learn(brain)
        assert brain._flush_interaction_learner()
        assert brain.correct_rule(GROUP, *_case(brain), **WHO)["op"] == "correct_rule"
        if saved_first:
            assert brain._flush_interaction_learner()
        state = json.dumps(actor.state_dict(), sort_keys=True)
        brain._r2_close("constructed_crash", RuntimeError("after a rule correction"))
        _close_for_restart(brain)
        again = make_brain(seed=0, persist=True)
        try:
            assert again._r2_fault is None
            assert json.dumps(again._g9_actors[GROUP].state_dict(), sort_keys=True) == state
            assert again._g9_composite_retire_check(GROUP, {}) == (16, None)
        finally:
            again.close()


# ---- who looks again


def test_the_brain_looks_again_only_when_something_new_waits_or_an_hour_has_passed(
    tmp_path, monkeypatch, capsys
):
    monkeypatch.setenv("NORD_HOME", str(tmp_path))
    looks, fails = [], []

    def look_again(brain):
        looks.append(1)
        if fails:
            raise RuntimeError("the lake takes no writes")

    monkeypatch.setattr(web_think, "look_again", look_again)
    calm = {"_practising": False, "_night_practice": None, "_g9_trial": None, "_r2_fault": None}
    b, look = SimpleNamespace(**calm), web_think.look_if_due
    assert look(b, None, 5.0) is None and looks == []  # the lookup is off
    (web_think.folder() / "ON").touch()
    last = look(b, None, 5.0)
    assert last == (5.0, set()) and look(b, last, 3604.0) == last and len(looks) == 1
    last = look(b, last, 3605.0)
    assert last[0] == 3605.0 and len(looks) == 2
    gone, real = web_think.folder("inbox") / "gone.json", Path.stat
    gone.write_text("{}", encoding="utf-8")

    def stat(self, **k):  # it goes while it is listed
        if self == gone:
            raise FileNotFoundError(self)
        return real(self, **k)

    with monkeypatch.context() as m:
        m.setattr(Path, "stat", stat)
        assert look(b, last, 3606.0) == last and len(looks) == 2
    gone.unlink()
    for n, box in enumerate(("owner", "inbox")):
        path = web_think.folder(box) / "a.json"
        path.write_text(json.dumps({}), encoding="utf-8")
        pieces = {"_night_practice": SimpleNamespace(running=True)}
        for busy in (
            {"_practising": True},
            pieces,
            {"_g9_trial": 1},
            {"_r2_fault": {"phase": "x"}},
        ):
            assert look(SimpleNamespace(**calm | busy), last, 3606.0) == last
        fails.append(1)
        seen = look(b, last, 3606.0)  # it failed and the file still waits: no second try at once
        assert seen[0] == 3606.0 and look(b, seen, 3607.0) == seen and len(looks) == 3 + 2 * n
        assert "the lake takes no writes" in capsys.readouterr().out
        fails.clear()
        assert look(b, seen, 7206.0)[0] == 7206.0 and len(looks) == 4 + 2 * n
        path.unlink()
