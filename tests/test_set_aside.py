"""SET ASIDE (docs/handoff/set-aside-1229/DESIGN-1229-r3.md): on its owner's words a solved
problem that was lost at a restart, and can't be learned again, no longer holds up new problems.
Constructed homes, planted check results: bookkeeping, not a measure of learning."""

import json

import pytest
from test_combined_skill import AFTER, NEW, OLD, ONE, SEED, TWO, ready  # noqa: F401
from test_g9_posed_actor import _tamper_behaviour, _teach
from test_multi_problem_port_2b import _port_brain
from test_multi_problem_port_2di import _bind_b, _two
from test_night_practice import _made, _night
from test_r2_replay_hydration import _close_for_restart
from test_relearn_posed import A, B, _again, _ops, _plant, _refused, _rows, two  # noqa: F401

from snn_data_lake.growth import growth_loop as gl
from snn_data_lake.growth import pairs_group
from snn_data_lake.growth.growth_loop import LedgerError
from snn_data_lake.instruments import shared_home as sh
from snn_data_lake.readout import corrections
from snn_data_lake.readout import posed_problem as pp
from snn_data_lake.readout.posed_problem import PosedRefused
from snn_data_lake.substrate import home

THIRD, SAVE = "aii", "interaction_learner.json"
SAID = f"Set {A} aside, I know it is lost."


def _tried(brain, pid, monkeypatch):
    """Its lessons ran again and its check failed."""
    with monkeypatch.context() as patch:
        _plant(patch, wrong=9)
        with pytest.raises(PosedRefused, match="RELEARN_FAILED"):
            brain.relearn_posed(pid)


def _third(brain):
    """A new problem is bound, taught and solved."""
    _, _, actor = _bind_b(brain, problem_id=THIRD, first=20)
    _teach(brain, actor)
    brain._g9_apply_source({"op": "solved", "problem_id": THIRD})
    return actor._learner_mark()


def _from(brain, save, **kw):
    """The process dies and `save` is what is left of its saves (None: there is none)."""
    if not getattr(brain, "_r2_draft_closed", False):
        brain._r2_close("killed", RuntimeError("killed"))
        _close_for_restart(brain)
    home.save_state(SAVE, save)  # False: this very save is there already
    assert home.load_state(SAVE) == save
    return _again(brain, multi_problem_port=True, **kw)


def test_what_is_refused_by_name_writes_nothing(two, monkeypatch):  # noqa: F811
    brain, _ = two
    rows, entry = len(_rows(A)), brain._g9_refused[A]

    def refused(name, pid=A, said=SAID):
        with pytest.raises(PosedRefused, match=name):
            brain.set_aside(pid, said)

    refused("ASIDE_NOT_TRIED")
    for said in ("", None, "Set the lost one aside.", f"Set {B} aside.", f"Set {A}2 aside."):
        refused("ASIDE_WORDS", said=said)
    refused("ASIDE_NOT_REFUSED", B, f"Set {B} aside.")
    refused("ASIDE_NOT_REFUSED", THIRD, f"Set {THIRD} aside.")
    with monkeypatch.context() as patch:
        patch.setattr(brain, "_g9_on_live_home", lambda: True)
        refused("ASIDE_LIVE")
    with monkeypatch.context() as patch:
        patch.setattr(brain, "_g9_population", None)
        refused("ASIDE_POPULATION")
    _tried(brain, A, monkeypatch)
    rows += 1
    for held in ({"unsynced": 1}, {"context": {"problem_id": A}}):  # RELEARN_CHAT_HELD never counts
        with monkeypatch.context() as patch:
            patch.setattr(brain, "_g9_refused", {A: {**entry, **held}})
            refused("ASIDE_NOT_TRIED")
    with monkeypatch.context() as patch:  # it failed on other code: today's may do better
        patch.setattr(pp, "_source_receipt", lambda: {"another": "build"})
        refused("ASIDE_NOT_TRIED")
    assert len(_rows(A)) == rows and brain._g9_refused == {A: entry}
    assert "set_aside" not in brain.posed_port_report() and "set_aside" not in brain.state()
    brain.set_aside(A, SAID)
    refused("ASIDE_TWICE")
    assert _ops(A).count("aside") == 1 and brain._r2_fault is None


def test_the_owners_line_tells_the_cost_first_and_then_sets_it_aside(two, monkeypatch):  # noqa: F811
    brain, _ = two
    line = f"set aside {A}: I know it may stay lost"

    def told(message):
        return brain.respond(message, human=True)["reply"]

    for short in (f"Set aside {A}", f"set aside {A}: do it"):
        assert told(short).startswith("The more I learn") and line in told(short)
        with pytest.raises(ValueError, match="The more I learn"):
            corrections.say(short)
    assert corrections.chat(brain, "set aside money") is None  # talk
    assert "ASIDE_NOT_TRIED" in told(line)
    _tried(brain, A, monkeypatch)
    with monkeypatch.context() as patch:
        patch.setattr(brain, "corrections_off", lambda: True)
        assert "CORRECT_LIVE" in told(line)
    assert not brain._aside_now() and not list(corrections.folder().glob("*.json"))
    path = corrections.say(line)
    kept = path.read_text()
    came = corrections.step(brain)[path.name]
    assert came == f"done: {A} is set aside. I can learn new problems again."
    said = brain.state()["set_aside"][A]["said"]
    assert line in said and corrections.TEACHERS[1] in said and not path.exists()
    path.write_text(kept)  # a stop before the file was removed
    assert "in effect already" in corrections.step(brain)[path.name]
    assert "ASIDE_TWICE" in told(line) and _ops(A).count("aside") == 1


def test_a_problem_that_was_never_solved_is_refused(monkeypatch):
    with _port_brain() as (brain, _):
        _two(brain, solve=False)
        brain = _refused(brain, A, multi_problem_port=True)
        with pytest.raises(PosedRefused, match="ASIDE_OPEN"):
            brain.set_aside(A, SAID)
        brain.close()


def test_until_then_a_new_problem_waits(two):  # noqa: F811
    with pytest.raises(PosedRefused, match="a bind waits while a posed actor is refused"):
        _bind_b(two[0], problem_id=THIRD, first=20)


def test_a_new_problem_is_solved_beside_it_and_every_start_leads_there(two, monkeypatch):  # noqa: F811
    brain, _ = two
    before = home.load_state(SAVE)  # its refusal is in no save yet, so take one that has it
    assert brain._flush_interaction_learner()
    recorded = home.load_state(SAVE)
    _tried(brain, A, monkeypatch)
    carrier = json.dumps(brain._g9_refused[A]["carrier"], default=repr)
    units = brain._g9_population.state()
    row = brain.set_aside(A, SAID)
    assert row["last"].startswith("RELEARN_FAILED: ") and row["counts_for_a_claim"] is False
    assert brain._g9_population.state() == units
    after = home.load_state(SAVE)
    mark = _third(brain)
    told = {A: {"said": SAID, "on": True}}

    def as_it_was(brain):
        assert brain._r2_fault is None, brain._r2_fault
        assert set(brain._g9_actors) == {B, THIRD} and list(brain._g9_refused) == [A]
        assert brain._g9_actors[THIRD]._learner_mark() == mark
        now = brain._g9_population.state()
        assert now["units"][: len(units["units"])] == units["units"]
        n = len(units["learned"]["rows"])
        assert now["learned"]["rows"][:n] == units["learned"]["rows"]
        assert now["learned"]["weights"][:n] == units["learned"]["weights"]
        assert now["frozen_by"][A] == units["frozen_by"][A]
        assert brain.posed_port_report()["set_aside"] == brain.state()["set_aside"] == told
        assert {0, 1, 2} <= brain._g9_refused_unit_ids()

    as_it_was(brain)
    assert json.dumps(brain._g9_refused[A]["carrier"], default=repr) == carrier
    with pytest.raises(LedgerError, match="ASIDE_HOME"):
        sh.require_judged(brain)
    for save in (after, recorded, before, None):
        brain = _from(brain, save)
        as_it_was(brain)
        if save is not None:
            assert json.dumps(brain._g9_refused[A]["carrier"], default=repr) == carrier
    assert brain._g9_refused[A]["reason"].startswith("ASIDE:")  # from no save its lessons load well
    # what stays shut: a retire
    ledger = brain.grower.ledger
    kept = brain.retire_posed_unit(B, 10, ledger=ledger)
    assert kept["kind"] == "retire_refused" and kept["reason"] == "a posed actor is refused"
    brain.close()


def test_a_reader_that_loads_again_stays_aside(two, monkeypatch):  # noqa: F811
    """B2: repaired code at a later start, with and without a save after the row."""
    brain, _ = two
    before = home.load_state(SAVE)
    _tried(brain, A, monkeypatch)
    brain.set_aside(A, SAID)
    after = home.load_state(SAVE)
    monkeypatch.setattr(pp.PosedActor, "restore", _forgiving(pp.PosedActor.restore))
    for save in (after, before):
        brain = _from(brain, save)
        assert brain._r2_fault is None and list(brain._g9_refused) == [A]
        assert not brain._g9_waiting() and set(brain._g9_actors) == {B}
    brain.close()


def _forgiving(real):
    """`restore` on code with which the refused reader behaves as it did when it was saved."""

    def restore(state, *args, **kw):
        if state["reader"].get("behaviour"):
            state = {**state, "reader": {**state["reader"], "behaviour": None}}
        return real(state, *args, **kw)

    return staticmethod(restore)


@pytest.fixture
def skipped():
    """A is refused in a save from before its last lesson and its solve: [brain, its mark]."""
    with _port_brain() as (brain, _):
        _, a, b = _two(brain, solve=False)
        assert brain._flush_interaction_learner()
        save = home.load_state(SAVE)
        weights = list(a.port.weights)
        _teach(brain, a)
        assert list(a.port.weights) != weights, "the fixture's lesson moves return weights"
        for pid in (A, B):
            brain._g9_apply_source({"op": "solved", "problem_id": pid})
        was = brain._g9_actors[A]._learner_mark()
        brain._r2_close("killed", RuntimeError("killed"))
        _close_for_restart(brain)
        home.save_state(SAVE, save)
        assert home.load_state(SAVE) == save
        _tamper_behaviour(A)
        brain = _again(brain, multi_problem_port=True)
        assert brain._g9_refused[A]["skipped"] == 2 and brain._r2_fault is None
        held = [brain, was]
        yield held
        if not getattr(held[0], "_r2_draft_closed", False):
            held[0].close()


def test_a_start_that_leads_to_other_units_stops_by_name(skipped, monkeypatch):
    """B3: the row was written without A's last lesson, and from no save that lesson is given."""
    brain, _ = skipped
    _tried(brain, A, monkeypatch)
    brain.set_aside(A, SAID)
    _third(brain)
    skipped[0] = brain = _from(brain, None)
    assert "ASIDE_POPULATION_MOVED" in str(brain._r2_fault)


@pytest.mark.parametrize("harmed", [False, True])
def test_it_comes_back_by_name_and_stays_listed(skipped, monkeypatch, harmed):
    """Q2: every solved problem is asked, also the one that was solved after the row."""
    brain, was = skipped
    _tried(brain, A, monkeypatch)
    brain.set_aside(A, SAID)
    _third(brain)
    asked = []

    def record(self, pid, actors=None, items=None):
        out = real(self, pid, actors, items)
        if actors is not None and pid == THIRD:
            asked.append(pid)
            if harmed and len(asked) == 2:  # (1: as it stands, 2: with the other return weights)
                return {**out, "digest": "another"}
        return out

    real = type(brain).held_output_record
    monkeypatch.setattr(type(brain), "held_output_record", record)
    _plant(monkeypatch)
    if harmed:
        with pytest.raises(PosedRefused, match="RELEARN_FAILED"):
            brain.relearn_posed(A)
        assert _rows(A)[-1]["groups"] == [THIRD] and not brain._g9_waiting()
        assert brain.state()["set_aside"][A]["on"] and list(brain._g9_refused) == [A]
        return
    brain.relearn_posed(A)
    assert asked and brain._g9_actors[A]._learner_mark() == was and not brain._g9_refused
    told = {A: {"said": SAID, "on": False}}
    assert brain.posed_port_report()["set_aside"] == told
    after = home.load_state(SAVE)
    skipped[0] = brain = _from(brain, after)
    assert brain._r2_fault is None and A in brain._g9_actors
    assert brain.state()["set_aside"] == told
    with pytest.raises(LedgerError, match="ASIDE_HOME"):
        sh.require_judged(brain)


def _lost(ready, pid):  # noqa: F811
    """The next start of the night home, which refuses `pid`'s reader."""
    assert ready[0]._flush_interaction_learner()
    _close_for_restart(ready[0])
    _tamper_behaviour(pid)
    brain = ready[0] = _made(None)
    assert list(brain._g9_refused) == [pid] and brain._r2_fault is None
    return brain


@pytest.mark.parametrize("picked", [False, True])
def test_nights_go_on_past_it_and_without_the_row_they_do_not(ready, monkeypatch, picked):  # noqa: F811
    brain = _lost(ready, ONE)
    _tried(brain, ONE, monkeypatch)
    names = [ONE, TWO, AFTER]
    plan = {"relearn": True, "combine": True, **OLD}
    if picked:  # a picker that names it, though none should

        class Names:
            hold = staticmethod(lambda brain, problems, seed: [ONE])
            pick = staticmethod(lambda brain, problems, seed, hidden: AFTER)

        plan["picker"] = Names()
    night = sh.night_practice(names, SEED, **plan)
    monkeypatch.setattr(brain, "_append_budget", 1 << 30, raising=False)
    night(brain)  # it asks for ONE again, and practises nothing else
    assert "RELEARN_SAME_AGAIN" in brain._relearn_refused[ONE]
    assert AFTER not in brain.grower.ledger.problem_ids()
    with pytest.raises(LedgerError, match="SOLVED_REFUSED"):
        sh.pose(brain, AFTER, SEED)
    assert brain.set_aside(ONE, f"{ONE}: leave it.")["last"].startswith("RELEARN_FAILED")
    monkeypatch.setattr(brain, "relearn_posed", None)  # no night asks for it again
    night(brain)
    assert brain.grower.ledger.ledger(AFTER).state == "SOLVED"
    (row,) = [
        r
        for r in brain.grower.ledger.events()
        if r.get("kind") == "taught_pose" and r["problem_id"] == AFTER
    ]
    assert sorted(row["held"]) == [TWO]
    assert ONE not in brain._g9_solved_sets()  # its units are no set
    ready[0] = again = _from_nights(brain)
    assert again._r2_fault is None and list(again._g9_refused) == [ONE]
    assert again._g9_actors[AFTER].reader.solved is not None


def _from_nights(brain):
    assert brain._flush_interaction_learner()
    _close_for_restart(brain)
    return _made(None)


def test_a_problem_that_was_begun_beside_it_goes_on_without_it(ready, monkeypatch):  # noqa: F811
    """A re-pose names the problems it was posed with; one that was set aside is let go by name."""
    import test_g3_shared_home as small

    brain = ready[0]
    with monkeypatch.context() as m, pytest.raises(small.Stop):
        small._stop(m, "in a trial", AFTER, 3)
        sh.teach(brain, AFTER, SEED, **OLD)
    brain = _lost(ready, ONE)
    _tried(brain, ONE, monkeypatch)
    brain.set_aside(ONE, f"{ONE} is lost.")
    assert sh.teach(brain, AFTER, SEED, **OLD).state == "SOLVED"


def test_a_group_goes_before_its_part(ready, monkeypatch):  # noqa: F811
    brain = ready[0]
    _close_for_restart(brain)
    brain = ready[0] = _made(sh.night_practice([ONE, TWO, NEW], SEED, combine=True, **OLD))
    _night(brain)
    assert brain.grower.ledger.ledger(NEW).state == "SOLVED"
    brain = _lost(ready, ONE)
    part, group = f"{ONE} is lost", f"{NEW} is lost with it"
    with pytest.raises(PosedRefused, match="ASIDE_NOT_TRIED"):  # its part may still come back
        brain.set_aside(NEW, group)
    _tried(brain, ONE, monkeypatch)
    with pytest.raises(PosedRefused, match=f"ASIDE_GROUP.*{NEW}"):
        brain.set_aside(ONE, part)
    row = brain.set_aside(NEW, group)
    assert row["last"].startswith("PART_LOST") and NEW not in brain._g9_actors
    assert brain._g9_refused[NEW]["reason"] == row["last"] and list(brain._g9_waiting()) == [ONE]
    brain.set_aside(ONE, part)
    assert not brain._g9_waiting()
    night = sh.night_practice([ONE, TWO, NEW, AFTER], SEED, combine=True, relearn=True, **OLD)
    monkeypatch.setattr(brain, "_append_budget", 1 << 30, raising=False)
    night(brain)  # the later problem may join: none of the group's answers is left to check
    assert brain.grower.ledger.ledger(AFTER).state == "SOLVED"
    ready[0] = again = _from_nights(brain)
    assert again._r2_fault is None and sorted(again._g9_refused) == sorted([ONE, NEW])
    assert sorted(again.state()["set_aside"]) == sorted([ONE, NEW]) and not again._g9_waiting()


@pytest.fixture
def broken(ready):  # noqa: F811
    """A solved group beside its two live parts, before and after its reader is damaged."""
    brain = ready[0]
    _close_for_restart(brain)
    brain = ready[0] = _made(sh.night_practice([ONE, TWO, NEW], SEED, combine=True, **OLD))
    _night(brain)
    with pytest.raises(PosedRefused, match="ASIDE_NOT_REFUSED"):  # it holds
        brain.set_aside(NEW, f"{NEW} gives wrong answers.")
    for neuron in brain._g9_actors[NEW].reader.learner.neurons:
        neuron.w[:] = neuron.w[::-1]
    brain._g9_publish_context(brain._g9_actors[NEW])
    brain._answers_mark([NEW])  # as after an act: damage that the save guard doesn't see
    assert brain._g9_composite_retire_check(NEW, {})[1] is not None, "the fixture breaks it"
    return ready


def test_a_group_that_broke_by_itself(broken, monkeypatch):
    """Both parts answer, the group fails its solved mark: nothing else took it away."""
    brain = broken[0]
    night = sh.night_practice([ONE, TWO, NEW, AFTER], SEED, combine=True, relearn=True, **OLD)
    monkeypatch.setattr(brain, "_append_budget", 1 << 30, raising=False)
    with pytest.raises(LedgerError, match="SHARED_GROUP_BROKEN"):
        night(brain)
    row = brain.set_aside(NEW, f"{NEW} gives wrong answers.")
    assert row["last"].startswith("GROUP_BROKEN") and list(brain._g9_refused) == [NEW]
    assert f"{ONE} keeps its saved answers; {TWO} keeps" in row["last"]
    assert "broke" not in _rows(NEW)[-1]
    night(brain)
    assert brain.grower.ledger.ledger(AFTER).state == "SOLVED"
    broken[0] = again = _from_nights(brain)
    assert again._r2_fault is None and list(again._g9_refused) == [NEW]
    assert set(again._g9_actors) == {ONE, TWO, AFTER} and not again._g9_waiting()


def test_a_group_that_broke_is_learned_again_after_its_row(broken):
    """The one try there is (reviewer B): no night asks for a problem that is set aside."""
    brain = broken[0]
    brain.set_aside(NEW, f"{NEW} gives wrong answers.")
    brain.relearn_posed(NEW)
    assert brain._g9_composite_retire_check(NEW, {})[1] is None and not brain._g9_refused
    assert brain.state()["set_aside"][NEW]["on"] is False
    broken[0] = again = _from_nights(brain)
    assert again._r2_fault is None and NEW in again._g9_actors
    assert again.state()["set_aside"][NEW]["on"] is False
    with pytest.raises(LedgerError, match="ASIDE_HOME"):
        sh.require_judged(again)


def test_the_owner_hears_what_a_broken_group_answers_and_which_part_is_damaged(broken, monkeypatch):
    brain = broken[0]
    line = f"set aside {NEW}: I know it may stay lost"
    cost = brain.respond(f"set aside {NEW}", human=True)["reply"]
    assert cost.startswith(f"{NEW} has not been learned again yet") and line in cost
    other = brain.respond(f"set aside {ONE}", human=True)["reply"]
    assert other.startswith(f"If {ONE} still answers, but not as it did")
    had = brain.grower._solve_snapshots()
    one = had[ONE]
    monkeypatch.setattr(brain.grower, "_solve_snapshots", lambda: {ONE: one})
    real = gl.held_items

    def damaged(brain, problem, *a, **kw):
        items = real(brain, problem, *a, **kw)
        return (False,) * len(items) if problem.id == ONE else items

    monkeypatch.setattr(gl, "held_items", damaged)
    reply = brain.respond(line, human=True)["reply"]
    assert "done:" in reply and ": was " in reply and "I won't try that by myself" in reply
    assert f"part {ONE} is damaged too: it lost {sum(one)} of its own saved answers" in reply
    assert f"no record of what its part {TWO}" in reply
    assert f"{ONE} lost its saved texts" in _rows(NEW)[-1]["last"]


def test_the_saved_check_lets_it_go(ready, monkeypatch):  # noqa: F811
    """The last full read names it; in a new process no answer of it is left to compare."""
    with home.throwaway_home():
        brain = _made(None)
        sh.mark(brain.grower.ledger)
        for pid in (ONE, TWO):
            sh.teach(brain, pid, SEED, saved=True, **OLD)
        assert ONE in brain._g9_saved_rows()[-1]["held"]
        held = [brain]
        try:
            brain = _lost(held, ONE)
            _tried(brain, ONE, monkeypatch)
            brain.set_aside(ONE, f"{ONE} is lost.")
            assert sh.teach(brain, AFTER, SEED, saved=True, **OLD).state == "SOLVED"
            assert set(brain._g9_saved_rows()[-1]["held"]) == {TWO}
        finally:
            held[0].close()


def test_a_group_that_is_refused_too_waits_for_the_try_of_its_part(ready, monkeypatch):  # noqa: F811
    brain = ready[0]
    _close_for_restart(brain)
    brain = ready[0] = _made(sh.night_practice([ONE, TWO, NEW], SEED, combine=True, **OLD))
    _night(brain)
    assert brain._flush_interaction_learner()
    _close_for_restart(brain)
    for pid in (ONE, NEW):
        _tamper_behaviour(pid)
    brain = ready[0] = _made(None)
    assert sorted(brain._g9_refused) == sorted([ONE, NEW])
    with pytest.raises(PosedRefused, match="ASIDE_NOT_TRIED"):
        brain.set_aside(NEW, f"{NEW} is lost")
    _tried(brain, ONE, monkeypatch)
    assert brain.set_aside(NEW, f"{NEW} is lost")["last"].startswith("RELEARN_PARTS")


def test_an_open_group_that_hears_it_is_not_taught_on(ready, monkeypatch):  # noqa: F811
    """B5. Without an answer to read, it is no hindrance to the next problem either."""
    import test_g3_shared_home as small

    brain = ready[0]
    _close_for_restart(brain)
    brain = ready[0] = _made(None)
    real, left = brain.learn_part_d_episode, [30]

    def stopping(*a, **k):
        left[0] -= 1
        if left[0] < 0:
            raise small.Stop
        return real(*a, **k)

    monkeypatch.setattr(brain, "_append_budget", 1 << 30, raising=False)
    with monkeypatch.context() as m, pytest.raises(small.Stop):
        m.setattr(brain, "learn_part_d_episode", stopping)
        sh.night_practice([NEW], SEED, combine=True, **OLD)(brain)
    brain = _lost(ready, ONE)
    _tried(brain, ONE, monkeypatch)
    brain.set_aside(ONE, f"{ONE} is lost")
    taught = brain._g9_actors[NEW].teaches
    monkeypatch.setattr(brain, "_append_budget", 1 << 30, raising=False)
    # the new problem's slot is the last one, and this one was never marked: the home holds no other
    sh.night_practice([ONE, TWO, NEW], SEED, combine=True, **OLD)(brain)
    assert brain._g9_actors[NEW].teaches == taught
    assert brain.grower.ledger.ledger(NEW).state != "SOLVED"


def test_the_way_back_after_a_void_end_and_the_group_door(two, monkeypatch):  # noqa: F811
    """`lift_void` stays shut; a new group of two other problems is held up by none aside."""
    brain, _ = two
    monkeypatch.setattr(gl, "_void_rows", lambda ledger: [{"problem_id": B, "refusal": "x"}])
    start = {"problem_id": "another", "composite": {"parts": [B, B]}}
    with pytest.raises(PosedRefused, match="PAIRS_BUSY.*could not be restored"):
        pairs_group.grow_pairs(brain, start, 9000)
    _tried(brain, A, monkeypatch)
    brain.set_aside(A, SAID)
    with pytest.raises(LedgerError, match="VOID_NOT_READY: _g9_refused"):
        sh.lift_void(brain, "go on")
    with pytest.raises(PosedRefused) as seen:
        pairs_group.grow_pairs(brain, {**start, "teach_key": "none"}, 9000)
    assert "PAIRS_BUSY" not in str(seen.value)


def test_the_row_s_fields():
    row = {"op": "aside", "problem_id": A, "said": SAID, "last": "RELEARN_FAILED: 1"}
    row |= {"population": "0" * 64, "counts_for_a_claim": False}
    assert json.loads(pp.posed_source(row)) == row
    for change in ({"said": " "}, {"last": 3}, {"population": "0"}, {"counts_for_a_claim": True}):
        with pytest.raises(PosedRefused, match="aside fields"):
            pp.posed_source({**row, **change})
    with pytest.raises(PosedRefused, match="aside fields"):
        pp.posed_source({**row, "more": 1})
