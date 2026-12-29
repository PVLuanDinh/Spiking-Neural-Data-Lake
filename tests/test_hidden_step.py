"""A night finds two hidden steps, learns them and combines them (instruments/hidden_step.py).

The finder's tests need no brain. The brain tests use eight taught and eight exam texts per problem,
exposed seed 9900, scripted exam verdicts and a scripted finder: bookkeeping, not a measure of
learning. Throwaway homes only."""

import pytest
import test_g3_shared_home as small
from test_combined_skill import NEW, explained_by_both, right
from test_g10_set_steps import _smaller, _units
from test_night_practice import OLD, _made, _night
from test_r2_replay_hydration import _close_for_restart

from snn_data_lake.instruments import combined_skill as cs
from snn_data_lake.instruments import curiosity_pick as cp
from snn_data_lake.instruments import hidden_step as hs
from snn_data_lake.instruments import shared_home as sh
from snn_data_lake.readout import posed_problem as pp
from snn_data_lake.readout import taught_problems as tp
from snn_data_lake.substrate import home

SEED = small.SEED
P, Q = ("p", 0, 3), ("q", 2, 7)
ONE, TWO = "gs.t29.p3.3", "gs.t28.q5.7"  # where the two steps are taught: the last free slots
FULL = "gs.t0.p3.0"  # any problem with all its 128 lessons


def lessons(rule, n=128):
    return [(i, int(rule(i))) for i in tp.GS_PROBLEMS[FULL].items(SEED, "teach")[:n]]


def test_two_steps_are_found_from_the_lessons_alone():
    p, q = (lambda i: hs.says(P, i)), (lambda i: hs.says(Q, i))
    assert hs.find(lessons(lambda i: p(i) and q(i))) == [(P, Q)]
    assert hs.find(lessons(lambda i: p(i) or q(i))) == [(P, Q)]
    assert hs.find(lessons(lambda i: p(i) and not q(i))) == [(P, Q)]
    # "exactly one of the two" is the same rule with the two splits exchanged
    assert hs.find(lessons(lambda i: p(i) ^ q(i))) == [(("p", 0, 3), Q), (("p", 2, 7), ("q", 0, 3))]


def test_nothing_is_found_where_no_single_rule_fits():
    both = lessons(lambda i: hs.says(P, i) and hs.says(Q, i))
    (item, label), *rest = both
    assert hs.find([(item, 1 - label), *rest]) == []  # one lesson against it
    assert hs.find([(i, y) for i, y in both if not y or not hs.says(P, i)]) == []  # a case unseen
    assert hs.find(both[:8]) == []  # many rules left
    third = ("q", 1, 5)
    assert hs.find(lessons(lambda i: hs.says(P, i) + hs.says(Q, i) + hs.says(third, i) > 1)) == []


class Ledger:
    def __init__(self, states):
        self.states, self.rows = states, []

    def events(self):
        return self.rows

    def problem_ids(self):
        return list(self.states)

    def record_event(self, row):
        self.rows.append(row)


def look(monkeypatch, rule, held=(), listed=(), solved=()):
    """The steps named for FULL, taught by `rule`, in a brain that holds `held` {problem: rule}."""
    brain = type("Brain", (), {})()
    brain.grower = type("Grower", (), {})()
    brain.grower.ledger = Ledger(dict.fromkeys(["percept", *held, *solved], "SOLVED"))
    items = {tp.combo_text(tp.GS, i): i for i in tp.GS_PROBLEMS[FULL].items(SEED, "teach")}
    monkeypatch.setattr(hs, "recipes", lambda brain: list(held))
    monkeypatch.setattr(
        hs,
        "_heard",
        lambda brain, p, texts: {t: tp.LABELS[int(held[p](items[t]))] for t in texts},
    )
    problem = tp.Problem(FULL, "combo", family=tp.GS, labelling=lambda *i: int(rule(i)))
    monkeypatch.setitem(tp.GS_PROBLEMS, FULL, problem)
    row = hs._look(brain, FULL, SEED, listed)
    assert brain.grower.ledger.rows == [row] and row["lessons"] == 128
    return row["steps"]


def test_the_steps_go_to_the_last_free_slots(monkeypatch):
    rule = lambda i: hs.says(P, i) and hs.says(Q, i)  # noqa: E731
    assert look(monkeypatch, rule) == [ONE, TWO]
    listed, solved = ["gs.t29.p4.1"], ["gs.t27.q4.1"]
    names = ["gs.t28.p3.3", "gs.t26.q5.7"]
    assert look(monkeypatch, rule, listed=listed, solved=solved) == names
    full = [f"gs.t{n}.p4.1" for n in range(1, 29)]
    assert look(monkeypatch, rule, listed=full) == []  # one slot is left, two are needed


def test_a_step_that_the_brain_has_is_not_learned_twice(monkeypatch):
    p, q = (lambda i: hs.says(P, i)), (lambda i: hs.says(Q, i))
    either = lambda i: p(i) or q(i)  # noqa: E731
    assert look(monkeypatch, either, {"gs.t4.q5.7": q}) == [ONE, "gs.t4.q5.7"]
    first = tp.GS_PROBLEMS[FULL].items(SEED, "teach")[0]
    nearly = lambda i: q(i) ^ (i == first)  # noqa: E731
    assert look(monkeypatch, either, {"gs.t4.q5.7": nearly}) == [ONE, TWO]  # it misses a lesson


def test_what_the_picker_explains_is_left_to_it(monkeypatch):
    p, q = (lambda i: hs.says(P, i)), (lambda i: hs.says(Q, i))
    assert look(monkeypatch, p) == []
    for rule in (lambda i: p(i) and q(i), lambda i: p(i) ^ q(i)):
        assert look(monkeypatch, rule, {"gs.t4.q5.7": q}) == []  # an old recipe and one new step
    other = {"gs.t4.q3.3": lambda i: hs.says(("q", 0, 3), i)}  # in the other way to say the same
    assert look(monkeypatch, lambda i: p(i) ^ q(i), other) == []


@pytest.fixture
def fresh(monkeypatch):
    """How a brain with nothing learned is opened, and a finder that names P and Q for NEW."""
    small._small(monkeypatch)
    small._exams(monkeypatch, {ONE: 9, TWO: 9, NEW: 9})
    problem = tp.Problem(NEW, "combo", family=tp.GS, labelling=lambda *i: 0)
    monkeypatch.setitem(tp.GS_PROBLEMS, NEW, problem)
    monkeypatch.setitem(tp.EXAM_PROBLEMS, NEW, problem)
    monkeypatch.setattr(hs, "find", lambda lessons: [(P, Q)])
    held = []

    def open_with(**switches):
        if held:
            _close_for_restart(held.pop())
        held.append(_made(sh.night_practice([NEW], SEED, **{**OLD, **switches})))
        return held[0]

    with home.throwaway_home():
        yield open_with
        held[0].close()


def states(brain):
    ledger = brain.grower.ledger
    return {p: ledger.ledger(p).state for p in ledger.problem_ids() if p != "percept"}


def fine(brain):
    return brain.state()["night_practice"] == {"fault": None}


@pytest.mark.parametrize("picked", [False, True])
def test_the_steps_are_learned_first_and_then_combined(fresh, monkeypatch, picked):
    def opened():  # in a new process each time
        picker = {"picker": cp.Picker()} if picked else {}
        return fresh(combine=True, hidden=True, **picker)

    brain = opened()
    if picked:
        cp.arrive(brain, NEW, SEED, tp.GS_PROBLEMS[NEW].items(SEED, "teach"))
    _night(brain)
    assert fine(brain) and states(brain) == {ONE: "SOLVED"}  # one a night
    brain = opened()
    _night(brain)
    assert fine(brain) and states(brain) == {ONE: "SOLVED", TWO: "SOLVED"}
    with monkeypatch.context() as m:
        explained_by_both(m, brain, ONE, TWO)
        m.setattr(tp, "GS_FIT_EPOCHS", 25)
        brain = opened()
        _night(brain)
        assert fine(brain) and states(brain)[NEW] == "SOLVED" and all(right(brain))
        assert sorted(brain._g9_actors[NEW].factory["composite"]["parts"]) == [TWO, ONE]
        rows = [r for r in brain.grower.ledger.events() if r.get("problem_id") == NEW]
        kinds = [
            r["kind"] for r in rows if r["kind"] in (cs.TRY_KIND, cs.FOUND_KIND, cs.BUILD_KIND)
        ]
        assert kinds == [cs.TRY_KIND, cs.FOUND_KIND, cs.BUILD_KIND]
        _night(brain)  # nothing is left to do
        assert fine(brain) and len(states(brain)) == 3


def test_the_step_that_is_taught_gets_the_set_offer(fresh, monkeypatch):
    """Not the problem it stands before (reviewer D, 2026-12-29)."""
    _smaller(monkeypatch)
    spare = tp.gs_spare
    monkeypatch.setattr(tp, "gs_spare", lambda seed, slot: spare(seed, slot)[:2])
    brain = fresh(combine=True, hidden=True, exam="exam.v2", pick_sets=pp.PICK_SETS)
    _night(brain)
    assert fine(brain) and states(brain) == {ONE: "SOLVED"}
    _night(brain)
    assert fine(brain) and states(brain) == {ONE: "SOLVED", TWO: "UNSOLVED"}
    assert "TRY_SET_SILENT" in repr(brain.grower.ledger._problem_rows(TWO))  # on these few texts
    rows = [r for r in brain.grower.ledger.events() if r.get("kind") == pp.SET_OFFER_KIND]
    offers = [(r["problem_id"], r["offered"]) for r in rows]
    assert offers == [(ONE, {}), (TWO, {ONE: _units(brain, ONE)})]


def test_a_stop_inside_a_step_goes_on_with_it(fresh, monkeypatch):
    brain = fresh(combine=True, hidden=True)
    with monkeypatch.context() as m, pytest.raises(small.Stop):
        small._stop(m, "mid lessons", ONE)
        _night(brain)
    brain = fresh(combine=True, hidden=True)
    _night(brain)
    assert fine(brain) and states(brain) == {ONE: "SOLVED"}


def unlearned(brain, monkeypatch, step):
    """The night stops in `step`, and the problem ends there. Not in the first problem of a home: no
    other problem joins a brain that has no unit yet (F8)."""
    with monkeypatch.context() as m, pytest.raises(small.Stop):
        small._stop(m, "before the exam", step)
        _night(brain)
    brain.grower.ledger.set_state(step, "UNSOLVED", reason=sh.CRASHED_TWICE)


def test_a_step_that_was_not_learned_leaves_the_problem_to_growth(fresh, monkeypatch):
    brain = fresh(combine=True, hidden=True)
    _night(brain)
    unlearned(brain, monkeypatch, TWO)
    brain = fresh(combine=True, hidden=True)
    _night(brain)
    assert fine(brain) and states(brain) == {ONE: "SOLVED", TWO: "UNSOLVED", NEW: "SOLVED"}
    assert "composite" not in brain._g9_actors[NEW].factory


def test_a_step_whose_slot_is_taken_meanwhile_leaves_the_problem_to_growth(fresh):
    other = "gs.t29.p4.1"  # what a later list put where ONE was to go
    brain = fresh(combine=True, hidden=True)
    row = {"kind": cs.TRY_KIND, "problem_id": NEW, "parts": None, "lessons": 8, "wrong": None}
    brain.grower.ledger.record_event(row)
    brain.grower.ledger.record_event(row | {"kind": cs.FOUND_KIND, "steps": [ONE, TWO]})
    brain.grower.ledger.values = sh.taught_values()
    sh.mark(brain.grower.ledger)
    brain.grower.ledger.open_problem(other, 1, exam=True)
    assert hs.next_step(brain, NEW, SEED, [NEW]) is None
    assert ONE not in brain.grower.ledger.problem_ids()


def test_off_no_step_is_looked_for(fresh, monkeypatch):
    monkeypatch.setattr(hs, "next_step", small.Stop)
    brain = fresh(combine=True)
    _night(brain)
    assert fine(brain) and states(brain) == {NEW: "SOLVED"}
    with pytest.raises(ValueError, match="HIDDEN_ALONE"):
        sh.night_practice([NEW], SEED, hidden=True)
