"""CORRECTION RULE, rule step (plan row G5; docs/handoff/rule-correction-1228/DESIGN-1228-r2.md): a
teacher gives every text with some words a new answer, and how the owner's line reaches the brain.
Fixtures only."""

import ast
import json
from pathlib import Path
from types import SimpleNamespace

import pytest
from test_g5_correction import FLIP, OTHER, PID, _answers, _solved
from test_g9_posed_actor import _bind
from test_multi_problem_port_2b import _port_brain
from test_r2_replay_hydration import _close_for_restart, _private_brain, _restart, _semantic

from snn_data_lake.growth.grown_code import GrownUnit
from snn_data_lake.readout import corrections
from snn_data_lake.readout import posed_problem as pp
from snn_data_lake.readout.posed_problem import PosedRefused

WHO = {"teacher": "test:fixture", "time": "2026-12-28T06:00:00Z"}
RULE = ["awl", "bun"]  # both words of this problem's own rule, one of each kind


@pytest.fixture(scope="module")
def solved():
    """This small brain changes 2 or 3 of its 15 other never-taught texts, so the true
    limit of 10% holds every rule on it (the first test); the other tests give it 20%."""
    with _private_brain() as (brain, path), pytest.MonkeyPatch.context() as m:
        m.setattr(pp, "RULE_REST", 0.2)
        _solved(brain, PID, pp.READER_CODE_EVENT)
        yield brain, path


@pytest.fixture
def awake(solved, monkeypatch):
    """The solved brain, awake, with no line waiting, and its answers put back afterwards."""
    brain, _ = solved
    monkeypatch.setattr(brain, "_asleep", False)
    before = _answers(brain, PID)
    yield brain
    for path in corrections.folder().glob("*"):
        path.unlink()
    if _answers(brain, PID) != before:
        brain.undo_rule(PID, **WHO)
    assert _answers(brain, PID) == before


def _case(brain):
    actor = brain._g9_actors[PID]
    return [k for k, ep in enumerate(actor.saved_episodes()) if actor.in_case(RULE, ep)]


def _new(brain):
    (old,) = {_answers(brain, PID)[k] for k in _case(brain)}
    return FLIP[old]


def test_the_true_limit_on_other_new_texts_holds_this_small_brain(awake, monkeypatch):
    monkeypatch.setattr(pp, "RULE_REST", 0.1)
    before = _answers(awake, PID)
    row = awake.correct_rule(PID, RULE, _new(awake), **WHO)
    assert row["op"] == "correct_rule_held" and row["missed"] == row["moved"] == []
    assert row["case"][0] == row["case"][1] and len(row["rest"]["changed"]) > 1.5
    assert _answers(awake, PID) == before


def test_a_corrected_rule_holds_for_new_texts_and_for_nothing_else(awake):
    brain, actor = awake, awake._g9_actors[PID]
    before, new, texts = _answers(brain, PID), _new(brain), _case(brain)
    unseen = actor.never_taught(("validation", "future"))
    case = [ep for ep in unseen if actor.in_case(RULE, ep)]
    row = brain.correct_rule(PID, RULE, new, **WHO)
    assert row["op"] == "correct_rule" and row["texts"] == texts and len(texts) == 8
    want = [new if k in texts else a for k, a in enumerate(before)]
    assert _answers(brain, PID) == want
    assert case and {actor.read_held(ep) for ep in case} == {new}
    assert row["case"] == [len(case)] * 2 and row["rest"]["read"] == len(unseen) - len(case)
    assert len(row["rest"]["changed"]) <= pp.RULE_REST * row["rest"]["read"]
    # every saved text of the case is itself a corrected text (decision 2)
    saved = actor.saved_episodes()
    assert [r["turns"] for r in actor.factory["corrections"][-8:]] == [saved[k] for k in texts]
    assert actor.reader.solved is not None and brain._r2_fault is None


@pytest.mark.parametrize("fault", ["missed", "moved", "case", "rest"])
def test_a_rule_that_fails_one_bar_is_held_and_changes_nothing(awake, monkeypatch, fault):
    brain, actor = awake, awake._g9_actors[PID]
    before, digest, new = _answers(brain, PID), actor.held_digest(), _new(brain)
    count = len(actor.factory.get("corrections", ()))
    saved, unseen = actor.saved_episodes(), actor.never_taught(("validation", "future"))
    inside = [ep for ep in unseen if actor.in_case(RULE, ep)]
    outside = [ep for ep in unseen if ep not in inside]
    other = next(k for k in range(len(saved)) if k not in _case(brain))
    wrong = {
        "missed": [saved[_case(brain)[0]]],
        "moved": [saved[other]],
        "case": inside[:1],
        "rest": outside,
    }[fault]
    real = pp.PosedActor.read_held

    # the plant: the copy, and only the copy, answers these texts the other way
    def read(self, turns, **how):
        answer = real(self, turns, **how)
        return FLIP[answer] if self is not actor and turns in wrong else answer

    monkeypatch.setattr(pp.PosedActor, "read_held", read)
    row = brain.correct_rule(PID, RULE, new, **WHO)
    assert row["op"] == "correct_rule_held"
    assert bool(row["missed"]) == (fault == "missed") and bool(row["moved"]) == (fault == "moved")
    assert (row["case"][0] < row["case"][1]) == (fault == "case")
    assert _answers(brain, PID) == before and actor.held_digest() == digest
    assert len(actor.factory.get("corrections", ())) == count and brain._r2_fault is None


def test_what_is_refused_by_name_before_anything_is_written(awake, monkeypatch):
    brain, actor = awake, awake._g9_actors[PID]
    new, last = _new(brain), actor.last_event_id
    two = actor.saved_episodes()[0][-1][0].split()
    third = next(a for a in actor.reader.labels if a not in FLIP)
    for words, answer, name in (
        (RULE, FLIP[new], "RULE_FEW"),  # already so
        (two, FLIP[_answers(brain, PID)[0]], "RULE_FEW"),  # one saved text
        (["awl"], third, "RULE_MIXED"),
        (RULE, "no such label", "CORRECT_LABEL"),
    ):
        with pytest.raises(PosedRefused, match=name):
            brain.correct_rule(PID, words, answer, **WHO)
    for source in ("web:a page", "luan"):
        with pytest.raises(PosedRefused, match="CORRECT_TEACHER"):
            brain.correct_rule(PID, RULE, new, **{**WHO, "teacher": source})
    with monkeypatch.context() as m:
        m.setattr(pp.PosedActor, "never_taught", lambda self, splits=(): [])
        with pytest.raises(PosedRefused, match="RULE_UNSEEN: 0 .* 0 outside"):
            brain.correct_rule(PID, RULE, new, **WHO)
    for few in ((6, 10), (3, 16)):  # c1d has 5 and 15
        with monkeypatch.context() as m:
            m.setattr(pp, "RULE_SEEN", few)
            with pytest.raises(PosedRefused, match="RULE_UNSEEN: 5 .* 15 outside"):
                brain.correct_rule(PID, RULE, new, **WHO)
    with monkeypatch.context() as m:
        m.setattr(actor.reader, "code", pp.READER_CODE_VRLS)
        with pytest.raises(PosedRefused, match="RULE_READER"):
            brain.correct_rule(PID, RULE, new, **WHO)
    row = {"op": "correct_rule", "problem_id": PID, "words": RULE, "texts": _case(brain)}
    row["lessons"] = 1
    row |= {"old": FLIP[new], "new": new, **WHO, "case": [1, 1], "rest": {"read": 0, "changed": []}}
    with pytest.raises(PosedRefused, match="CORRECT_ONE_TRANSACTION"):
        brain._g9_apply_source(row)
    monkeypatch.setattr(type(brain), "_g9_on_live_home", lambda self: True)
    with pytest.raises(PosedRefused, match="CORRECT_LIVE"):
        brain.correct_rule(PID, RULE, new, **WHO)
    assert actor.last_event_id == last and brain._r2_fault is None


@pytest.mark.parametrize("undo", [False, True])
@pytest.mark.parametrize("saved_first", [False, True])
def test_a_corrected_rule_survives_a_crash_and_a_restart(saved_first, undo, monkeypatch):
    monkeypatch.setattr(pp, "RULE_REST", 0.2)
    with _private_brain() as (brain, private):
        _solved(brain, PID, pp.READER_CODE_EVENT)
        assert brain._flush_interaction_learner()
        assert brain.correct_rule(PID, RULE, _new(brain), **WHO)["op"] == "correct_rule"
        if undo:
            brain.undo_rule(PID, **WHO)
        if saved_first:
            assert brain._flush_interaction_learner()
        expected = _semantic(brain)
        brain._r2_close("constructed_crash", RuntimeError("after a rule correction"))
        _close_for_restart(brain)
        restarted = _restart(private)
        assert restarted["fault"] is None and restarted["semantic"] == expected
        assert restarted["redo"] == (0 if saved_first else 1 + undo)


# ---- how the owner's line reaches the brain


def _told():
    path = corrections.folder() / "told.jsonl"
    return [json.loads(x) for x in path.read_text(encoding="utf-8").splitlines()]


def test_a_chat_line_corrects_one_answer_at_once_and_a_rule_in_the_night(awake, monkeypatch):
    brain, actor = awake, awake._g9_actors[PID]
    text, old = actor.saved_episodes()[0][-1][0], _answers(brain, PID)[0]
    out = brain.respond(f"Correct {PID}: {text} = {FLIP[old]}", human=True)
    assert out["reply"].startswith(f"done: {PID} answers {FLIP[old]} to it now.")
    assert out["route"] == "correction" and _answers(brain, PID)[0] == FLIP[old]
    assert actor.factory["corrections"][-1]["teacher"] == "person:owner by chat"
    brain.respond(f"correct {PID}: {text} = {old}", human=True)
    new, before = _new(brain), _answers(brain, PID)
    out = brain.respond(f"correct {PID}: every {' '.join(RULE)} = {new}", human=True)
    assert "change 8 saved answers" in out["reply"] and corrections.step(brain) == {}
    out = brain.respond(f"correct {PID}: undo", human=True)  # not tried yet: only the line goes
    assert "I will not try" in out["reply"] and not list(corrections.folder().glob("*.json"))
    assert _answers(brain, PID) == before
    corrections.say(f"correct {PID}: every {' '.join(RULE)} = {new}")
    assert _answers(brain, PID) == before and corrections.show()[0].startswith("waits: ")
    monkeypatch.setattr(brain, "_asleep", True)
    (came,) = corrections.step(brain).values()
    assert came.startswith("done: 8 saved answers") and _answers(brain, PID) != before
    assert actor.factory["corrections"][-1]["teacher"] == "person:owner by command"
    assert not list(corrections.folder().glob("*.json")) and _told()[-1]["came"] == came


def test_only_a_person_can_correct(awake):
    """A transcript, a page or a model's answer reaches `respond` without human=True."""
    before = _answers(awake, PID)
    text = awake._g9_actors[PID].saved_episodes()[0][-1][0]
    out = awake.respond(f"correct {PID}: {text} = {FLIP[before[0]]}")
    assert out["route"] != "correction" and _answers(awake, PID) == before
    assert not list(corrections.folder().glob("*"))
    assert awake.respond("you are correct: it is = so", human=True)["route"] != "correction"
    assert "no such posed actor" in awake.respond("correct c9x: a = GOAL", human=True)["reply"]


def test_a_line_waits_for_what_passes_and_is_told_what_does_not(awake, monkeypatch):
    brain, before = awake, _answers(awake, PID)
    text = brain._g9_actors[PID].saved_episodes()[0][-1][0]
    path = corrections.say(f"correct {PID}: {text} = {FLIP[before[0]]}")
    with monkeypatch.context() as m:
        m.setattr(brain, "_practising", True)
        assert corrections.step(brain) == {} and path.exists()
    with monkeypatch.context() as m:  # practice in pieces, between two of them
        m.setattr(brain, "_night_practice", SimpleNamespace(running=True))
        assert corrections.step(brain) == {} and path.exists()
    with monkeypatch.context() as m:
        m.setattr(brain, "_g9_trial", object())
        assert corrections.step(brain) == {} and path.exists()
    with monkeypatch.context() as m:
        m.setattr(type(brain), "_g9_on_live_home", lambda self: True)
        assert corrections.step(brain) == {} and path.exists()
        out = brain.respond("correct c1d: a = GOAL", human=True)
        assert "CORRECT_LIVE" in out["reply"]
    path.unlink()
    (corrections.folder() / "1-bad.json").write_text("{half", encoding="utf-8")
    corrections.say(f"correct {PID}: {text} = {before[0]}")
    corrections.say(f"correct {PID}: never said = {before[0]}")
    bad, same, unknown = corrections.step(brain).values()
    assert bad.startswith("thrown away") and "CORRECT_LABEL" in same
    assert "CORRECT_NOT_SAVED" in unknown
    assert not list(corrections.folder().glob("*.json")) and _answers(brain, PID) == before


def test_a_line_that_breaks_does_not_stop_the_next_one(awake, monkeypatch):
    brain, before = awake, _answers(awake, PID)
    text = brain._g9_actors[PID].saved_episodes()[0][-1][0]
    real = type(brain).correct_posed

    def breaks(self, problem_id, turns, new, **who):
        if new == "GREET":
            raise RuntimeError("planted")
        return real(self, problem_id, turns, new, **who)

    monkeypatch.setattr(type(brain), "correct_posed", breaks)
    corrections.say(f"correct {PID}: {text} = GREET")
    corrections.say(f"correct {PID}: never said = GOAL")
    first, second = corrections.step(brain).values()
    assert "RuntimeError: planted" in first and "CORRECT_NOT_SAVED" in second
    assert not list(corrections.folder().glob("*.json")) and _answers(brain, PID) == before


def test_a_stop_while_a_waiting_rule_is_taken_back_leaves_no_rule_behind(awake, monkeypatch):
    brain, before = awake, _answers(awake, PID)
    monkeypatch.setattr(brain, "_asleep", True)
    line = f"correct {PID}: every {' '.join(RULE)} = {_new(brain)}"
    real = Path.unlink
    for stops in (1, 2):  # the stop comes before the first or the second file is removed
        corrections.say(line)
        corrections.say(f"correct {PID}: undo")
        left = [stops]

        def unlink(self, *a, left=left):
            left[0] -= 1
            if not left[0]:
                raise KeyboardInterrupt
            real(self, *a)

        with monkeypatch.context() as m:
            m.setattr(Path, "unlink", unlink)
            with pytest.raises(KeyboardInterrupt):
                corrections.step(brain)
        assert set(corrections.step(brain).values()) <= {
            f"done: I will not try: {line}",
            "taken back before it was tried",
        }
        assert not list(corrections.folder().glob("*.json")) and _answers(brain, PID) == before


def test_a_line_that_ran_before_a_stop_is_known_and_the_undo_takes_it_back(awake, monkeypatch):
    """The stop comes after the record is written and before the file goes: a rule, then an undo."""
    brain, before = awake, _answers(awake, PID)

    def stop_before_the_file_goes(asleep):
        def unlink(self, *a):
            raise KeyboardInterrupt

        with monkeypatch.context() as m:
            m.setattr(brain, "_asleep", asleep)
            m.setattr(Path, "unlink", unlink)
            with pytest.raises(KeyboardInterrupt):
                corrections.step(brain)

    rule = corrections.say(f"correct {PID}: every {' '.join(RULE)} = {_new(brain)}")
    stop_before_the_file_goes(asleep=True)
    assert rule.exists() and _answers(brain, PID) != before
    undo = corrections.say(f"correct {PID}: undo")
    told = corrections.step(brain)  # by day
    assert told[rule.name].startswith("done: it was in effect already")
    assert "exactly as it was" in told[undo.name] and _answers(brain, PID) == before
    brain.correct_rule(PID, RULE, _new(brain), **WHO)
    undo = corrections.say(f"correct {PID}: undo")
    stop_before_the_file_goes(asleep=False)
    assert undo.exists() and _answers(brain, PID) == before
    assert corrections.step(brain)[undo.name].startswith("done: it was in effect already")
    assert not list(corrections.folder().glob("*.json")) and _answers(brain, PID) == before


def test_a_later_line_waits_behind_a_rule_and_counts_last(awake, monkeypatch):
    brain, before, new = awake, _answers(awake, PID), _new(awake)
    one = _case(brain)[0]
    text = brain._g9_actors[PID].saved_episodes()[one][-1][0]
    rule = corrections.say(f"correct {PID}: every {' '.join(RULE)} = {new}")
    later = corrections.say(f"correct {PID}: {text} = {before[one]}")
    assert corrections.step(brain) == {} and rule.exists() and later.exists()
    monkeypatch.setattr(brain, "_asleep", True)
    told = corrections.step(brain)
    assert list(told) == [rule.name, later.name] and all(
        c.startswith("done") for c in told.values()
    )
    now = _answers(brain, PID)
    assert now[one] == before[one] and all(now[k] == new for k in _case(brain)[1:])
    # put the fixture back
    monkeypatch.setattr(pp, "RULE_REST", 1.0)
    for k in _case(brain)[1:]:
        turns = brain._g9_actors[PID].saved_episodes()[k]
        assert brain.correct_posed(PID, turns, before[k], **WHO)["op"] == "correct"


def test_on_the_live_home_no_waiting_file_is_touched(awake, monkeypatch):
    corrections.say(f"correct {PID}: every awl bun = GOAL")
    corrections.say(f"correct {PID}: undo")
    (corrections.folder() / "1-bad.json").write_text("{half", encoding="utf-8")
    names = sorted(p.name for p in corrections.folder().iterdir())
    monkeypatch.setattr(type(awake), "_g9_on_live_home", lambda self: True)
    assert corrections.step(awake) == {}
    assert sorted(p.name for p in corrections.folder().iterdir()) == names
    (corrections.folder() / "told.jsonl").write_text('{"cut', encoding="utf-8")
    shown = corrections.show()
    assert shown[0] == "broken: 1-bad.json" and shown[-1].startswith("broken row: ")


def test_a_correction_never_reaches_the_arm(awake, monkeypatch):
    called = []
    monkeypatch.setattr(type(awake.brain), "chat", lambda self, m, **k: called.append(m) or "")
    monkeypatch.setattr(awake, "_route_pending", {"a": "question"})
    for words in ("open the gripper", "stop", "home"):
        out = awake.respond(f"correct {PID}: {words} = GOAL", human=True)
        assert out["route"] == "correction" and "CORRECT_NOT_SAVED" in out["reply"]
    assert called == [] and awake._route_pending is None


def test_a_line_taken_twice_after_a_crash_changes_nothing_more(awake):
    brain, old = awake, _answers(awake, PID)[0]
    text = brain._g9_actors[PID].saved_episodes()[0][-1][0]
    path = corrections.say(f"correct {PID}: {text} = {FLIP[old]}")
    again = path.read_text(encoding="utf-8")
    corrections.step(brain)
    after, n = _answers(brain, PID), len(brain._g9_actors[PID].factory["corrections"])
    path.write_text(again, encoding="utf-8")  # the crash came before the file was removed
    assert corrections.step(brain)[path.name].startswith("done: it was in effect already")
    assert _answers(brain, PID) == after
    assert len(brain._g9_actors[PID].factory["corrections"]) == n
    corrections.say(f"correct {PID}: {text} = {old}")
    corrections.step(brain)


def test_the_command_only_leaves_a_file(awake, capsys, monkeypatch):
    monkeypatch.setattr("snn_data_lake.engine.brain.make_brain", None)
    corrections.main([f"correct {PID}: every awl bun = GOAL"])
    (path,) = corrections.folder().glob("*.json")
    assert json.loads(path.read_text(encoding="utf-8"))["line"].endswith("every awl bun = GOAL")
    corrections.main(["--show"])
    assert "waits: correct c1d: every awl bun = GOAL" in capsys.readouterr().out
    with pytest.raises(ValueError, match="a correction is"):
        corrections.main(["hello"])
    # nothing the command imports at the top can open a lake, a socket or the arm
    tree = ast.parse(Path(corrections.__file__).read_text(encoding="utf-8"))
    names = {a.name for n in tree.body if isinstance(n, ast.Import) for a in n.names}
    names |= {n.module for n in tree.body if isinstance(n, ast.ImportFrom)}
    assert names == {"json", "re", "sys", "time", "uuid", "pathlib", "snn_data_lake.substrate"}


def test_several_lines_of_a_text_and_an_unsolved_problem(awake):
    said = corrections.parse(f"correct {OTHER}: jar / box = GOAL")
    assert said == {"problem": OTHER, "new": "GOAL", "lines": ["jar", "box"]}


def test_a_unit_born_for_another_problem_does_not_stop_the_undo(monkeypatch):
    monkeypatch.setattr(pp, "RULE_REST", 0.2)
    with _port_brain() as (brain, _):
        actor = _solved(brain, PID, pp.READER_CODE_EVENT)
        before, learner = _answers(brain, PID), actor.reader.learner._snapshot()
        assert brain.correct_rule(PID, RULE, _new(brain), **WHO)["op"] == "correct_rule"
        mark = actor.reader.state_mark()
        out = (0.0,) * len(brain.brain._ixn.responses)  # too weak to fire on the solved texts
        born = tuple(GrownUnit(k, (1e-4,) * 52, 0.5, 12, 1, out) for k in (10, 11))
        _bind(brain, problem_id=OTHER, origin="constructed", arm="RSTDP_D", population=born)
        assert actor.reader.state_mark() != mark  # the shared return port grew
        brain.undo_rule(PID, **WHO)
        assert actor.reader.learner._snapshot() == learner and _answers(brain, PID) == before


def test_a_corrected_rule_can_be_taken_back_exactly_until_something_else_changed(awake):
    brain, actor = awake, awake._g9_actors[PID]
    actor.factory.pop("rule_undo", None)  # an earlier test may have left its corrected rule here
    with pytest.raises(PosedRefused, match="UNDO_NONE"):
        brain.undo_rule(PID, **WHO)
    before, mark = _answers(brain, PID), actor.held_digest()
    brain.correct_rule(PID, RULE, _new(brain), **WHO)
    assert actor.held_digest() != mark
    brain.undo_rule(PID, **WHO)
    assert actor.held_digest() == mark and _answers(brain, PID) == before
    saved = actor.saved_episodes()
    newest = actor.factory["corrections"][-8:]
    assert [r["turns"] for r in newest] == [saved[k] for k in _case(brain)]
    assert {r["new"] for r in newest} == {before[_case(brain)[0]]}
    assert "rule_undo" not in actor.factory
    brain.correct_rule(PID, RULE, _new(brain), **WHO)
    one = next(k for k in range(len(saved)) if k not in _case(brain))
    brain.correct_posed(PID, saved[one], FLIP[before[one]], **WHO)
    with pytest.raises(PosedRefused, match="UNDO_LATER"):
        brain.undo_rule(PID, **WHO)
    # put the fixture back: one text after the other
    for k, answer in enumerate(before):
        if actor.read_held(saved[k]) != answer:
            assert brain.correct_posed(PID, saved[k], answer, **WHO)["op"] == "correct"


def test_a_line_that_misses_the_form_never_moves_the_arm(awake):
    """E and F on PR 342: "lesson home" was read as talk and closed the gripper."""
    arm = awake.brain.arm.arm
    arm.apply("HOME", deliberate=True)
    before = arm.state()["theta_deg"]
    for line in (
        "lesson home",
        "lesson home: every go home = HOME",
        "Correct c1d: open the gripper",
        "correct c1d : go home = HOME",
        "lift void open gripper",
        "set aside c9 now: go home",
        "correct c1d every go home = HOME",
        "lesson gs.t7.own every go home = HOME",
        "correct: c1d go home = HOME",
    ):
        out = awake.respond(line, human=True)
        assert out["route"] == "correction" and "did nothing" in out["reply"], line
    assert arm.state()["theta_deg"] == before and not list(corrections.folder().glob("*.json"))
    for line in ("correct, go home", "the lesson is over"):  # talk
        assert corrections.chat(awake, line) is None
    for line in (
        "correct c1d: emergency stop",
        "correct c1d: estop now",
        "lesson estop",
        "set aside c9: stop_now",
    ):
        try:
            awake.respond(line, human=True)
            assert arm.stopped, line
        finally:
            arm.apply("HOME", deliberate=True)


def test_over_the_nights_write_limit_corrections_wait_and_an_undo_does_not(awake, monkeypatch):
    brain, before, size = awake, _answers(awake, PID), awake._lake_bytes
    text = brain._g9_actors[PID].saved_episodes()[0][-1][0]
    monkeypatch.setattr(brain, "_asleep", True)
    monkeypatch.setattr(brain, "_correct_bytes", 0)
    assert "corrections" not in brain.state()
    lake = size()
    corrections.say(f"correct {PID}: every {' '.join(RULE)} = {_new(brain)}")
    assert next(iter(corrections.step(brain).values())).startswith("done: 8 saved answers")
    # its journal row, and the copy its undo needs, which the next save writes
    wrote = brain._correct_bytes
    undo = brain._g9_actors[PID].factory["rule_undo"]["learner"]
    assert size() > lake and wrote == size() - lake + len(undo)
    changed = _answers(brain, PID)
    monkeypatch.setattr(type(brain), "CORRECT_NIGHT_BYTES", wrote)
    assert brain.state()["corrections"] == {"night_bytes": wrote, "waits": True}
    with monkeypatch.context() as m:  # an undo can wait too, but never for the limit
        m.setattr(brain, "_practising", True)
        reply = brain.respond(f"correct {PID}: undo", human=True)["reply"]
        assert "it waits" in reply and "this night" not in reply
    assert next(iter(corrections.step(brain).values())).startswith("done: ")
    assert _answers(brain, PID) == before != changed and brain._correct_bytes > wrote
    line = f"correct {PID}: {text} = {FLIP[before[0]]}"
    assert "all they may for this night" in brain.respond(line, human=True)["reply"]
    lake = size()
    assert corrections.step(brain) == {} and size() == lake and _answers(brain, PID) == before
    # the next night begins: the count starts again, and the line is taken
    monkeypatch.setattr(brain, "_was_asleep", False)
    monkeypatch.setattr(brain.clock, "consolidation_gate", lambda: True)
    brain.tick()
    assert brain._correct_bytes == 0
    assert next(iter(corrections.step(brain).values())).startswith("done: ")
    brain.respond(f"correct {PID}: {text} = {before[0]}", human=True)


def test_one_rule_a_call_so_that_the_brain_ticks_between_two(awake, monkeypatch):
    brain, before = awake, _answers(awake, PID)
    new = _new(brain)
    monkeypatch.setattr(brain, "_asleep", True)
    monkeypatch.setattr(brain, "_correct_bytes", 0)
    first = corrections.say(f"correct {PID}: every {' '.join(RULE)} = {new}")
    second = corrections.say(f"correct {PID}: every {' '.join(RULE)} = {new}")
    unknown = corrections.say("correct c9x: every awl bun = GOAL")
    assert set(corrections.step(brain)) == {first.name}
    assert _answers(brain, PID) != before and second.exists() and unknown.exists()
    told = corrections.step(brain)
    assert set(told) == {second.name} and told[second.name].startswith("not changed: ")
    assert "no such posed actor" in corrections.step(brain)[unknown.name]
