"""A night finds two hidden steps, learns them and combines them (instruments/hidden_step.py).

The finder's tests need no brain. The brain tests use eight taught and eight exam texts per problem,
exposed seed 9900, scripted exam verdicts and a scripted finder: bookkeeping, not a measure of
learning. Throwaway homes only."""

from types import SimpleNamespace

import pytest
import test_g3_shared_home as small
from test_combined_skill import NEW, _stop, again, explained_by_both, ready, right
from test_damaged_old_problem import _damage
from test_g10_set_steps import _smaller, _units
from test_night_practice import OLD, _made, _night
from test_r2_replay_hydration import _close_for_restart

from snn_data_lake.growth.growth_loop import LedgerError
from snn_data_lake.instruments import combined_skill as cs
from snn_data_lake.instruments import curiosity_pick as cp
from snn_data_lake.instruments import hidden_step as hs
from snn_data_lake.instruments import shared_home as sh
from snn_data_lake.readout import posed_problem as pp
from snn_data_lake.readout import taught_problems as tp
from snn_data_lake.substrate import home

ready = ready  # test_combined_skill's: a brain that solved two problems, and NEW needs both
SEED = small.SEED
P, Q = ("p", 0, 3), ("q", 2, 7)
ONE, TWO = "gs.t29.p3.3", "gs.t28.q5.7"  # where the two steps are taught: the last free slots
AGAIN = "gs.t27.q5.7"  # where TWO is taught once more after it was missed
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

    def ledger(self, problem_id):
        return SimpleNamespace(state=self.states[problem_id])

    def _problem_rows(self, problem_id):
        return [{"op": "state", "state": self.states[problem_id]}]

    def record_event(self, row):
        self.rows.append(row)


def look(monkeypatch, rule, held=(), listed=(), solved=(), missed=(), rows=(), row=False):
    """The steps named for FULL, taught by `rule`, in a brain that holds `held` {problem: rule}."""
    brain = type("Brain", (), {})()
    brain.grower = type("Grower", (), {})()
    # in the order they were opened
    states = {"percept": "SOLVED"} | dict.fromkeys(missed, "UNSOLVED")
    brain.grower.ledger = Ledger(states | dict.fromkeys([*held, *solved], "SOLVED"))
    items = {tp.combo_text(tp.GS, i): i for i in tp.GS_PROBLEMS[FULL].items(SEED, "teach")}
    monkeypatch.setattr(hs, "recipes", lambda brain: list(held))
    monkeypatch.setattr(
        hs,
        "_heard",
        lambda brain, p, texts: {t: tp.LABELS[int(held[p](items[t]))] for t in texts},
    )
    problem = tp.Problem(FULL, "combo", family=tp.GS, labelling=lambda *i: int(rule(i)))
    monkeypatch.setitem(tp.GS_PROBLEMS, FULL, problem)
    brain.grower.ledger.rows += rows
    found = hs._look(brain, FULL, SEED, listed)
    assert brain.grower.ledger.rows == [*rows, found] and found["lessons"] == 128
    return found if row else found["steps"]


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
    small._exams(monkeypatch, {ONE: 9, TWO: 9, AGAIN: 9, NEW: 9})
    problem = tp.Problem(NEW, "combo", family=tp.GS, labelling=lambda *i: 0)
    monkeypatch.setitem(tp.GS_PROBLEMS, NEW, problem)
    monkeypatch.setitem(tp.EXAM_PROBLEMS, NEW, problem)
    monkeypatch.setattr(hs, "find", lambda lessons: [(P, Q)])
    monkeypatch.setattr(hs, "COST", 0)  # these problems have nine lessons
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


def stopped_in(brain, monkeypatch, step):
    with monkeypatch.context() as m, pytest.raises(small.Stop):
        small._stop(m, "before the exam", step)
        _night(brain)


def unlearned(brain, monkeypatch, step):
    """The night stops in `step`, and the problem ends there. Not in the first problem of a home: no
    other problem joins a brain that has no unit yet (F8)."""
    stopped_in(brain, monkeypatch, step)
    brain.grower.ledger.set_state(step, "UNSOLVED", reason=sh.CRASHED_TWICE)


def test_a_missed_step_is_taught_once_more_and_the_group_hears_it(fresh, monkeypatch):
    brain = fresh(combine=True, hidden=True)
    _night(brain)
    unlearned(brain, monkeypatch, TWO)
    brain = fresh(combine=True, hidden=True)
    _night(brain)
    assert fine(brain) and states(brain) == {ONE: "SOLVED", TWO: "UNSOLVED", AGAIN: "SOLVED"}
    first, second = rows(brain, cs.FOUND_KIND)
    assert first["steps"] == [ONE, TWO] and "again" not in first
    more = {"steps": [ONE, AGAIN], "again": {TWO: AGAIN}, "second_try": [AGAIN]}
    assert second == first | more
    with monkeypatch.context() as m:
        explained_by_both(m, brain, ONE, AGAIN)
        m.setattr(tp, "GS_FIT_EPOCHS", 25)
        brain = fresh(combine=True, hidden=True)
        _night(brain)
        assert fine(brain) and states(brain)[NEW] == "SOLVED" and all(right(brain))
    (built,) = rows(brain, cs.BUILD_KIND)
    assert sorted(built["parts"]) == [AGAIN, ONE] and built["second_try"] == [AGAIN]  # said (B)
    end = {"problem": NEW, "missed": TWO, "second": AGAIN, "learned": True, "group": True}
    assert hs.missed(brain.grower.ledger) == [end | {"state": "SOLVED"}]


@pytest.mark.parametrize("free", [True, False])
def test_a_step_that_was_missed_twice_leaves_the_problem_to_growth(fresh, monkeypatch, free):
    """Or once, when no slot is free for a second try."""
    brain = fresh(combine=True, hidden=True)
    _night(brain)
    unlearned(brain, monkeypatch, TWO)
    if free:
        brain = fresh(combine=True, hidden=True)
        unlearned(brain, monkeypatch, AGAIN)
    else:
        monkeypatch.setattr(hs, "free_slots", lambda *a: [])
    brain = fresh(combine=True, hidden=True)
    _night(brain)
    lost = {TWO: "UNSOLVED"} | ({AGAIN: "UNSOLVED"} if free else {})
    assert fine(brain) and states(brain) == {ONE: "SOLVED", **lost, NEW: "SOLVED"}
    assert "composite" not in brain._g9_actors[NEW].factory
    assert len(rows(brain, cs.FOUND_KIND)) == 1 + free
    end = {"problem": NEW, "missed": TWO, "second": AGAIN, "learned": False, "group": False}
    assert hs.missed(brain.grower.ledger) == ([end | {"state": "SOLVED"}] if free else [])


def test_a_step_that_was_missed_before_is_named_so_wherever_it_is_used(monkeypatch):
    """It was asked the same exam texts again (reviewer B, 2026-12-30)."""
    p, q = (lambda i: hs.says(P, i)), (lambda i: hs.says(Q, i))
    either = lambda i: p(i) or q(i)  # noqa: E731
    named = {"kind": cs.FOUND_KIND, "problem_id": "gs.t1.q5.7", "steps": [TWO]}
    more = {"rows": [named], "row": True}
    row = look(monkeypatch, either, {AGAIN: q}, missed=[TWO], **more)
    assert row["steps"] == [ONE, AGAIN] and row["second_try"] == [AGAIN]  # held since
    row = look(monkeypatch, either, missed=[TWO], **more)
    assert row["steps"] == [ONE, AGAIN] and row["second_try"] == [AGAIN]  # another problem's try
    row = look(monkeypatch, either, {TWO: q}, **more)
    assert row["steps"] == [ONE, TWO] and "second_try" not in row
    # a miss of the list's own problem of that rule, never named as a step, is one too (reviewer C)
    assert cs.late(Ledger({TWO: "UNSOLVED"}), [AGAIN]) == {"second_try": [AGAIN]}
    assert cs.late(Ledger({TWO: "OPEN"}), [AGAIN]) == {}  # not missed yet
    owns = Ledger({"gs.t7.own": "UNSOLVED", "gs.t8.own": "SOLVED"})
    assert cs.late(owns, ["gs.t8.own"]) == {}  # two rules of the owner have the same name
    # its first try, learned at once: a later miss for another problem changes nothing (reviewer F)
    ledger = Ledger({TWO: "SOLVED", AGAIN: "UNSOLVED"})
    ledger.rows = [named, named | {"problem_id": "gs.t2.q5.7", "steps": [AGAIN]}]
    assert cs.late(ledger, [TWO]) == {}


def test_a_missed_step_and_too_few_free_slots_name_nothing(monkeypatch):
    """The problem is grown whole, as without the miss (reviewer F)."""
    either = lambda i: hs.says(P, i) or hs.says(Q, i)  # noqa: E731
    named = {"kind": cs.FOUND_KIND, "problem_id": "gs.t1.q5.7", "steps": [TWO]}
    listed = [f"gs.t{n}.p4.1" for n in range(28)]  # one slot is free, and two are needed
    row = look(monkeypatch, either, listed=listed, missed=[TWO], rows=[named], row=True)
    assert row["steps"] == [] and "second_try" not in row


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


def test_a_problem_is_taken_apart_early_only_when_both_steps_are_new():
    p, q = (lambda i: hs.says(P, i)), (lambda i: hs.says(Q, i))
    either = lessons(lambda i: p(i) or q(i), 48)
    said = lambda *rules: [[int(r(i)) for i, _ in either] for r in rules]  # noqa: E731
    other = lambda i: hs.says(("q", 1, 5), i)  # noqa: E731
    assert hs.early(either, []) == hs.early(either, said(other)) == (P, Q)
    # 48 yes-or-no answers are far beyond the luck of the best of all pairs
    assert cp.choose({0: (48 - hs.COST, False)}) == (0, "ready") and 14 < hs.COST < 15
    assert hs.early(either, said(q)) is None  # the picker's own idea: an old recipe and one step
    # in the program's order four lessons in a row share their letters, so 48 may leave six rules
    assert hs.early(lessons(lambda i: p(i) ^ q(i), 48), []) is None
    one_of = lessons(lambda i: p(i) ^ q(i), 64)
    assert hs.early(one_of, []) == (("p", 0, 3), Q)
    twin = [[int(hs.says(("q", 0, 3), i)) for i, _ in one_of]]  # a step of the other pair
    assert hs.early(one_of, twin) is None
    # one step whose twelve cells weren't all seen: beside it any other step would do
    few = lessons(p, 10)
    assert cp.beyond_luck(few, [], grown=0) is None and hs.early(few, []) is None


def test_with_one_new_an_old_answer_may_be_one_of_the_two_steps():
    p, q = (lambda i: hs.says(P, i)), (lambda i: hs.says(Q, i))
    either = lessons(lambda i: p(i) or q(i), 48)
    said = lambda *rules: [[int(r(i)) for i, _ in either] for r in rules]  # noqa: E731
    assert hs.early(either, said(q), one_new=True) == (P, Q)
    assert hs.early(either, [], one_new=True) == (P, Q)  # two new ones, as before
    assert hs.early(either, said(p, q), one_new=True) is None  # the picker's own idea: two old ones
    assert hs.early(lessons(p, 48), said(q), one_new=True) is None  # one step alone
    every = lessons(lambda i: p(i) or q(i))
    rest = [[int(q(i) and not p(i)) for i, _ in every]]  # no step itself, but with P it says it all
    assert hs.early(every, rest) is None and hs.early(every, rest, one_new=True) == (P, Q)
    one_of = lessons(lambda i: p(i) ^ q(i), 64)
    twin = [[int(hs.says(("q", 0, 3), i)) for i, _ in one_of]]
    pair = hs.early(one_of, twin, one_new=True)  # the pair that holds the old answer, not the first
    assert ("q", 0, 3) in pair and pair != (P, Q)


def early(**more):
    return {"combine": True, "hidden": True, "picker": cp.Picker(grown=24, apart=6), **more}


def one_solved(fresh, monkeypatch, **more):
    """A brain that learned ONE, whose answers are now the step P's."""
    brain = fresh()
    sh.mark(brain.grower.ledger)
    sh.teach(brain, ONE, SEED, **OLD)
    monkeypatch.setattr(
        cp.Picker, "_read", staticmethod(lambda brain, recipe, item: int(hs.says(P, item)))
    )
    return fresh(**early(picker=cp.Picker(grown=24, apart=6, **more)))


@pytest.mark.parametrize("restart", [False, True])
def test_a_missing_step_that_was_missed_twice_with_all_lessons_there_stays_missed(
    fresh, monkeypatch, restart
):
    """What was found is kept until a lesson or a recipe is new, and here none is (reviewer E)."""
    brain = one_solved(fresh, monkeypatch, one_new=True)
    cp.arrive(brain, NEW, SEED, items())
    for step in (TWO, AGAIN):
        unlearned(brain, monkeypatch, step)
        if restart:
            brain = fresh(**early(picker=cp.Picker(grown=24, apart=6, one_new=True)))
    _night(brain)
    assert [r["steps"] for r in rows(brain, cs.FOUND_KIND)] == [[ONE, TWO], [ONE, AGAIN]]
    lost = {TWO: "UNSOLVED", AGAIN: "UNSOLVED"}
    assert fine(brain) and states(brain) == {ONE: "SOLVED", **lost, NEW: "SOLVED"}
    assert "composite" not in brain._g9_actors[NEW].factory


@pytest.mark.parametrize("n", [6, 8])  # eight are all it has
def test_with_one_new_only_the_missing_step_is_learned(fresh, monkeypatch, n):
    brain = one_solved(fresh, monkeypatch, one_new=True)
    cp.arrive(brain, NEW, SEED, items(n))
    _night(brain)
    assert fine(brain) and states(brain) == {ONE: "SOLVED", TWO: "SOLVED"}
    (found,) = rows(brain, cs.FOUND_KIND)
    assert (found["steps"], found["lessons"], found["early"]) == ([ONE, TWO], n, True)
    look = rows(brain, cp.LOOK_KIND)[-1]
    assert (look["problem_id"], look["why"], look["apart"]) == (None, "apart", NEW)
    assert look["one_new"] is True and hs.taken_apart(brain.grower.ledger) == {NEW: True}


def test_a_damaged_old_answer_names_no_steps(fresh, monkeypatch):
    """The row that names them is final: after the mend its own step would be learned again."""
    brain = one_solved(fresh, monkeypatch, one_new=True)
    cp.arrive(brain, NEW, SEED, items(6))
    _damage(brain, ONE)
    with monkeypatch.context() as m:
        m.setattr(cp.Picker, "_read", staticmethod(lambda *_: 0))
        _night(brain)
    assert "SHARED_OLD_BROKEN: " in brain._practice_fault and not rows(brain, cs.FOUND_KIND)
    _damage(brain, ONE)  # mended
    brain = fresh(**early(picker=cp.Picker(grown=24, apart=6, one_new=True)))
    _night(brain)
    assert fine(brain) and rows(brain, cs.FOUND_KIND)[0]["steps"] == [ONE, TWO]


def test_the_look_for_the_steps_asks_first_whether_the_old_answers_are_whole(fresh, monkeypatch):
    """`combine` asks it too, but after a stop between the two looks its row is there already."""
    brain = fresh()
    sh.mark(brain.grower.ledger)
    sh.teach(brain, ONE, SEED, **OLD)
    monkeypatch.setattr(hs, "beyond_luck", lambda *_, **__: None)  # so few lessons fit any idea
    _damage(brain, ONE)
    with pytest.raises(LedgerError, match="SHARED_OLD_BROKEN"):
        hs.next_step(brain, NEW, SEED, [NEW])
    assert not rows(brain, cs.FOUND_KIND)
    _damage(brain, ONE)  # mended
    assert hs.next_step(brain, NEW, SEED, [NEW])
    assert len(rows(brain, cs.FOUND_KIND)) == 1


def test_without_it_the_problem_waits_to_be_grown_whole(fresh, monkeypatch):
    brain = one_solved(fresh, monkeypatch)
    cp.arrive(brain, NEW, SEED, items(6))
    _night(brain)
    assert fine(brain) and states(brain) == {ONE: "SOLVED"} and not rows(brain, cs.FOUND_KIND)
    assert "one_new" not in rows(brain, cp.LOOK_KIND)[-1]


def test_without_it_a_problem_with_all_its_lessons_is_picked_as_before(fresh):
    brain = fresh()
    cp.arrive(brain, NEW, SEED, items())
    assert cp.Picker(grown=24, apart=6).pick(brain, [NEW], SEED) == NEW
    assert not rows(brain, cs.FOUND_KIND)


def test_with_no_free_slot_the_picker_s_own_idea_counts(fresh, monkeypatch):
    brain = one_solved(fresh, monkeypatch, one_new=True)
    monkeypatch.setattr(hs, "early", lambda *a: (P, Q))
    monkeypatch.setattr(hs, "free_slots", lambda *a: [])
    cp.arrive(brain, NEW, SEED, items(6))
    monkeypatch.setattr(cp, "beyond_luck", lambda *a: None)
    assert cp.Picker(grown=6, apart=6, one_new=True).pick(brain, [NEW], SEED) is None
    monkeypatch.setattr(cp, "beyond_luck", lambda *a: 3)  # an old recipe and one new step fit
    assert cp.Picker(grown=6, apart=6, one_new=True).pick(brain, [NEW], SEED) == NEW
    assert not rows(brain, cs.FOUND_KIND)


def test_one_new_needs_the_number_of_lessons():
    with pytest.raises(ValueError, match="ONE_NEW_ALONE"):
        cp.Picker(one_new=True)


def items(n=None):
    return tp.Problem._items(tp.GS_PROBLEMS[NEW], SEED, "teach")[:n]


def rows(brain, kind):
    return [r for r in brain.grower.ledger.events() if r.get("kind") == kind]


def test_from_enough_lessons_on_the_steps_go_first_and_the_problem_stays_on_the_list(
    fresh, monkeypatch
):
    asked = []  # the web questions come first on a night with a step too (B 2026-12-29)
    monkeypatch.setattr(cp.web_think, "look_again", lambda brain: asked.append(states(brain)))
    brain = fresh(**early())
    cp.arrive(brain, NEW, SEED, items(5))
    _night(brain)
    assert fine(brain) and states(brain) == {} and not rows(brain, cs.FOUND_KIND)  # too few
    cp.arrive(brain, NEW, SEED, items(6))
    _night(brain)
    assert fine(brain) and states(brain) == {ONE: "SOLVED"}
    (found,) = rows(brain, cs.FOUND_KIND)
    assert (found["steps"], found["lessons"], found["early"]) == ([ONE, TWO], 6, True)
    look = rows(brain, cp.LOOK_KIND)[-1]
    assert (look["problem_id"], look["why"], look["apart"]) == (None, "apart", NEW)
    brain = fresh(**early())  # in a new process
    cp.arrive(brain, NEW, SEED, items(7))
    _night(brain)
    assert fine(brain) and states(brain) == {ONE: "SOLVED", TWO: "SOLVED"}
    assert len(rows(brain, cs.FOUND_KIND)) == 1 and not rows(brain, cs.TRY_KIND)
    assert tp.GS_PROBLEMS[NEW].items(SEED, "teach") == items()  # not narrowed: it isn't picked
    assert asked == [{}, {}, {ONE: "SOLVED"}]


def test_a_step_missed_twice_sends_the_problem_back_until_it_has_all_its_lessons(
    fresh, monkeypatch
):
    brain = fresh(**early())
    cp.arrive(brain, NEW, SEED, items(6))
    _night(brain)
    unlearned(brain, monkeypatch, TWO)
    brain = fresh(**early())
    unlearned(brain, monkeypatch, AGAIN)
    brain = fresh(**early())
    _night(brain)
    lost = {TWO: "UNSOLVED", AGAIN: "UNSOLVED"}
    assert fine(brain) and states(brain) == {ONE: "SOLVED", **lost}
    cp.arrive(brain, NEW, SEED, items())
    _night(brain)
    assert fine(brain) and states(brain) == {ONE: "SOLVED", **lost, NEW: "SOLVED"}
    assert "composite" not in brain._g9_actors[NEW].factory


def test_the_second_try_takes_no_slot_that_the_list_needs(fresh, monkeypatch):
    brain = fresh(**early())
    cp.arrive(brain, NEW, SEED, items(6))
    _night(brain)
    stopped_in(brain, monkeypatch, TWO)
    assert hs.due(brain, [NEW]) is None  # it isn't missed yet
    assert len(rows(brain, cs.FOUND_KIND)) == 1
    brain.grower.ledger.set_state(TWO, "UNSOLVED", reason=sh.CRASHED_TWICE)
    assert hs.due(brain, [NEW, "gs.t27.p4.1"]) == "gs.t26.q5.7"  # B 2026-12-30
    assert hs.due(brain, [NEW, "gs.t27.p4.1"]) == "gs.t26.q5.7"  # the same, not a further one
    assert len(rows(brain, cs.FOUND_KIND)) == 2
    # another problem names it too
    hs.take_apart(brain, "gs.t5.q5.7", [ONE, "gs.t25.q5.7"], 6, [NEW])
    assert rows(brain, cs.FOUND_KIND)[-1]["second_try"] == ["gs.t25.q5.7"]
    brain.grower.ledger.set_state(TWO, "OPEN")  # as a fresh budget does: it was missed all the same
    assert cs.late(brain.grower.ledger, ["gs.t25.q5.7"]) == {"second_try": ["gs.t25.q5.7"]}


def taken_apart(held, lessons=6, **more):
    """NEW was taken apart with `lessons` of its lessons, and both steps are learned since."""
    row = {"kind": cs.FOUND_KIND, "problem_id": NEW, "steps": [small.ONE, small.TWO]}
    held[0].grower.ledger.record_event(row | {"lessons": lessons, "early": True})
    brain = again(held, sh.night_practice([NEW], SEED, **early(**more), **OLD))
    cp.arrive(brain, NEW, SEED, items(7)[1:])  # six, and every pair of answers is among them
    return brain


@pytest.mark.parametrize("one_new", [False, True])
def test_the_group_is_taught_the_lessons_that_came_by_then(ready, one_new):
    brain = taken_apart(ready, picker=cp.Picker(grown=24, apart=6, one_new=one_new))
    _night(brain)
    assert fine(brain) and states(brain)[NEW] == "SOLVED" and all(right(brain))
    actor = brain._g9_actors[NEW]
    assert len(actor.factory["composite"]["lessons"]) == 6 and actor.teaches == 25 * 6


def test_a_failed_group_sends_the_problem_back_until_it_has_all_its_lessons(ready, monkeypatch):
    monkeypatch.setattr(cs, "_tried", lambda *a: cs.WRONG + 1)
    brain = taken_apart(ready)
    for _ in range(2):
        _night(brain)
        assert fine(brain) and NEW not in states(brain)
    assert [r["lessons"] for r in rows(brain, cs.TRY_KIND) if r["problem_id"] == NEW] == [6]
    brain = again(ready, sh.night_practice([NEW], SEED, **early(), **OLD))
    _night(brain)
    assert fine(brain) and NEW not in states(brain)
    cp.arrive(brain, NEW, SEED, items())
    _night(brain)
    assert fine(brain) and states(brain)[NEW] == "SOLVED"
    actor = brain._g9_actors[NEW]
    assert "composite" not in actor.factory and len(actor.first_round()) == len(items())
    # the group was tried once more on all of them, and not a third time
    tried = [r["lessons"] for r in rows(brain, cs.TRY_KIND) if r["problem_id"] == NEW]
    assert tried == [6, len(items())]


@pytest.mark.parametrize("stopped", [False, True])
def test_a_group_that_failed_on_few_lessons_is_tried_again_on_all(ready, monkeypatch, stopped):
    """Before anything is grown for the whole problem (reviewer A, 2026-12-29)."""
    real = cs._tried
    monkeypatch.setattr(cs, "_tried", lambda *a: cs.WRONG + 1)
    brain = taken_apart(ready)
    _night(brain)
    monkeypatch.setattr(cs, "_tried", real)
    assert not cs.combine(brain, NEW, SEED)  # not on the same lessons again
    _night(brain)
    assert fine(brain) and NEW not in states(brain)
    cp.arrive(brain, NEW, SEED, items())
    if stopped:
        with monkeypatch.context() as m, pytest.raises(small.Stop):
            m.setattr(brain, "learn_part_d_episode", _stop)
            _night(brain)
        brain = again(ready, sh.night_practice([NEW], SEED, **early(), **OLD))
    _night(brain)
    assert fine(brain) and states(brain)[NEW] == "SOLVED"
    actor = brain._g9_actors[NEW]
    assert "lessons" not in actor.factory["composite"] and actor.teaches == 25 * len(items())


def test_a_list_that_wants_a_step_s_slot_is_refused_before_anything_is_opened(fresh):
    brain = fresh(**early())
    cp.arrive(brain, NEW, SEED, items(6))
    _night(brain)
    before = brain.grower.ledger.events()
    wants = "gs.t28.p4.1"  # the second step's: not learned yet, so the list has it
    assert hs.due(brain, [NEW]) == TWO and hs.due(brain, [NEW, wants]) is None
    assert hs.due(brain, ["gs.t27.p4.1"]) is None  # another list: nobody asked for NEW
    assert hs.slot_taken(brain.grower.ledger, [NEW, wants, ONE]) is None
    night = sh.night_practice([NEW, "gs.t29.p4.1"], SEED, **early(), **OLD)
    with pytest.raises(RuntimeError, match=f"NIGHT_NOT_READY: LIST_SLOT: gs.t29.p4.1: .*{ONE}"):
        night(brain)
    assert brain.grower.ledger.events() == before


def test_a_picker_that_takes_apart_needs_the_night_to_do_it():
    with pytest.raises(ValueError, match="APART_ALONE"):
        sh.night_practice([NEW], SEED, combine=True, picker=cp.Picker(apart=48))
