"""A night builds a combined skill (instruments/combined_skill.py). Two solved problems explain a
new one, so a group that hears their answers is tried beside the brain, born, taught and marked.

Eight taught and eight exam texts per problem, exposed seed 9900, the parts' own exams set by the
test: bookkeeping, not a measure of learning. Throwaway homes only."""

import pytest
import test_g3_shared_home as small
from test_night_practice import OLD, _made, _night
from test_r2_replay_hydration import _close_for_restart

from snn_data_lake.growth import growth_loop
from snn_data_lake.growth.pairs_group import PAIRS_UNITS
from snn_data_lake.instruments import combined_skill as cs
from snn_data_lake.instruments import curiosity_pick as cp
from snn_data_lake.instruments import shared_home as sh
from snn_data_lake.readout import posed_problem as pp
from snn_data_lake.readout import taught_problems as tp
from snn_data_lake.substrate import home

ONE, TWO, SEED = small.ONE, small.TWO, small.SEED
NEW, AFTER = "gs.q.both", "gs.t4.p5.4"


def says(brain, pid, item):
    return tp.LABELS.index(
        brain._g9_actors[pid].read_held([[tp.combo_text(tp.GS, item), "probe", None]])
    )


def explained_by_both(monkeypatch, brain, one, two):
    """NEW: yes where the solved problems `one` and `two` both say yes, eight texts a split."""
    # the small recipes are rough, so the texts are chosen by what they say: every pair twice
    cells = {(a, b): [] for a in (0, 1) for b in (0, 1)}
    for item in tp.combo_items(tp.GS_COMBOS):
        cell = cells[says(brain, one, item), says(brain, two, item)]
        if len(cell) < 6:
            cell.append(item)
        if all(len(c) == 6 for c in cells.values()):
            break
    deal = {
        s: tuple(i for c in cells.values() for i in c[2 * n : 2 * n + 2])
        for n, s in enumerate(("teach", "validation", "future"))
    }
    assert all(len(items) == 8 for items in deal.values())
    both = set(cells[1, 1])
    problem = tp.Problem(NEW, "combo", family=tp.GS, labelling=lambda *i: int(i in both))
    real = tp.Problem._items  # not on the problem itself: a night puts its own list back
    monkeypatch.setattr(
        tp.Problem,
        "_items",
        lambda self, seed, split, *a: (
            deal[split] if self.id == NEW else real(self, seed, split, *a)
        ),
    )
    monkeypatch.setitem(tp.GS_PROBLEMS, NEW, problem)
    monkeypatch.setitem(tp.EXAM_PROBLEMS, NEW, problem)


@pytest.fixture
def ready(monkeypatch):
    """A brain that solved ONE and TWO by night, and a new problem: yes where both say yes."""
    small._small(monkeypatch)
    small._exams(monkeypatch, {ONE: 9, TWO: 9, NEW: 9, AFTER: 9})
    with home.throwaway_home():
        brain = _made(sh.night_practice([ONE, TWO], SEED, **OLD))
        _night(brain)
        _night(brain)
        explained_by_both(monkeypatch, brain, ONE, TWO)
        monkeypatch.setattr(tp, "GS_FIT_EPOCHS", 25)
        held = [brain]
        yield held
        held[0].close()


def _stop(*a, **k):
    raise small.Stop


def again(held, practice):
    """The brain, stopped and opened again with another practice."""
    _close_for_restart(held[0])
    held[0] = _made(practice)
    return held[0]


def right(brain):
    problem = tp.GS_PROBLEMS[NEW]
    out = []
    for item in problem.items(SEED, "future"):
        turns = [[tp.combo_text(tp.GS, item), "probe", None]]
        out.append(brain.compose_held_read(NEW, [turns] * 2, turns) == problem.label(SEED, item))
    return out


def _fresh_process():
    """What the picker keeps in memory is gone."""
    for pid in (ONE, TWO, NEW):
        vars(tp.GS_PROBLEMS[pid]).pop("_items", None)


@pytest.mark.parametrize("stopped", [False, True])
def test_a_picked_problem_s_group_keeps_the_lessons_it_was_picked_with(ready, stopped, monkeypatch):
    """Reviewer C: the picker holds them in memory only, so a new process read all of them."""
    picked = {"picker": cp.Picker(grown=24, combined=6), "combine": True, **OLD}
    brain = again(ready, sh.night_practice([NEW], SEED, **picked))
    six = tp.GS_PROBLEMS[NEW].items(SEED, "teach")[1:7]  # every pair of answers is among them
    assert cp.arrive(brain, NEW, SEED, six) == 6
    if stopped:  # finished in a new process, by a night without a picker
        with monkeypatch.context() as m, pytest.raises(small.Stop):
            m.setattr(brain, "learn_part_d_episode", _stop)
            _night(brain)
        _fresh_process()
        brain = again(ready, sh.night_practice([NEW], SEED, combine=True, **OLD))
    _night(brain)
    assert brain.state()["night_practice"] == {"fault": None}
    actor = brain._g9_actors[NEW]
    assert actor.reader.solved is not None and actor.teaches == 25 * 6
    texts = {tp.combo_text(tp.GS, i) for i in six}
    record = brain.held_output_record(NEW)
    asked = brain._g9_part_episodes(NEW, brain._g9_actors, 6)

    def as_it_was(brain):
        actor = brain._g9_actors[NEW]
        assert {ep[0][0] for ep in actor.saved_episodes()} == texts and actor.teaches == 25 * 6
        assert brain._g9_composite_probe(NEW, {}) == tuple(
            actor.factory["composite_solved"]["probe"]
        )
        assert brain._g9_composite_retire_check(NEW, {}) == (6, None)
        assert growth_loop.held_items(brain, tp.GS_PROBLEMS[NEW], SEED) == (True,) * 6
        assert brain.held_output_record(NEW) == record
        assert brain._g9_part_episodes(NEW, brain._g9_actors, 6) == asked

    as_it_was(brain)
    _fresh_process()
    as_it_was(brain)
    brain = again(ready, None)
    as_it_was(brain)
    # a part, too, is asked its own lessons, whatever this process holds of the problem's
    part = tp.GS_PROBLEMS[ONE]
    cp.Picker._narrow(part, part.items(SEED, "teach")[:5], SEED)
    as_it_was(brain)
    _fresh_process()
    for name, limit in {"RULE_SEEN": (0, 0), "RULE_TEXTS": 1, "RULE_REST": 1.0}.items():
        monkeypatch.setattr(pp, name, limit)  # a small deal has few texts, taught or not
    actor = brain._g9_actors[NEW]
    who = {"teacher": "test:one", "time": "2026-12-28T20:00:00Z"}
    for turns, words in zip(actor.saved_episodes(), brain.rule_said(NEW), strict=True):
        old = actor.read_held(turns, parts=words)
        new = next(label for label in tp.LABELS if label != old)
        row = brain.correct_rule(NEW, words, new, **who)
        if row["op"] == "correct_rule":  # one of the four cases is easily learned
            break
    assert row["op"] == "correct_rule"
    after = brain.held_output_record(NEW)
    brain = again(ready, None)  # the row is replayed before anything narrows the problem
    assert brain._r2_fault is None and not brain._g9_refused
    assert brain.held_output_record(NEW) == after


def test_a_group_with_all_its_lessons_is_bound_as_before(ready):
    start = cs._start(ready[0], NEW, SEED, (ONE, TWO))
    assert set(start["composite"]) == {"parts", "offsets"}


def test_a_night_builds_the_skill_from_two_old_ones_and_the_next_night_goes_on(ready, monkeypatch):
    brain = again(ready, sh.night_practice([ONE, TWO, NEW, AFTER], SEED, combine=True, **OLD))
    before = [brain.held_output_record(p) for p in (ONE, TWO)]
    _night(brain)
    assert brain.state()["night_practice"] == {"fault": None}
    record = brain.grower.ledger.ledger(NEW)
    assert (record.state, record.spend_units) == ("SOLVED", PAIRS_UNITS)
    actor = brain._g9_actors[NEW]
    assert sorted(actor.factory["composite"]["parts"]) == [ONE, TWO]
    assert actor.factory["composite_solved"] and all(right(brain))
    # what it had right at its solve is on record, as for a grown problem (`lift_void` reads it)
    assert brain.grower._solve_snapshots()[NEW] == (True,) * 8
    read, real = [], pp.relearn_check
    for wrong in (pp.COMBINED_WRONG, pp.COMBINED_WRONG + 1):  # its exam: two answers may be wrong

        def check(*a, wrong=wrong):
            read.append(real(*a)[0])
            return read[-1], wrong

        with monkeypatch.context() as m:
            m.setattr(pp, "relearn_check", check)
            why = growth_loop._check_failed(brain, NEW)
        assert why == ("" if wrong == 2 else f"3 of the {read[-1]} texts of its exam are wrong")
    assert read[0] > 0
    with monkeypatch.context() as m:
        m.setattr(brain, "_g9_marked_groups_moved", lambda *a: "moved")
        assert growth_loop._check_failed(brain, NEW) == "moved"
    assert [brain.held_output_record(p) for p in (ONE, TWO)] == before
    assert AFTER not in brain.grower.ledger.problem_ids()  # one problem a night
    sh.offer_sets(brain)  # a group has no set to give (reviewer D), and need not be left out
    (offer,) = cp._rows(brain.grower.ledger, pp.SET_OFFER_KIND)
    assert sorted(offer["offered"]) == [ONE, TWO] and offer["left_out"] == {}
    _night(brain)
    assert brain.state()["night_practice"] == {"fault": None}
    assert brain.grower.ledger.ledger(AFTER).state == "SOLVED"
    assert all(right(brain))


@pytest.mark.parametrize("where", ["bind", "lesson", "mark", "row"])
def test_a_build_that_was_stopped_is_finished_by_the_next_night(ready, monkeypatch, where):
    plan = sh.night_practice([NEW], SEED, combine=True, **OLD)
    brain = again(ready, plan)
    left = [30 if where == "lesson" else 0]

    def stopping(real, hit=lambda *a, **k: True):
        def call(*a, **k):
            if hit(*a, **k):
                left[0] -= 1
                if left[0] < 0:
                    raise small.Stop(where)
            return real(*a, **k)

        return call

    with monkeypatch.context() as m:
        if where == "row":
            ledger = type(brain.grower.ledger)
            solved = lambda self, pid, state, **k: (pid, state) == (NEW, "SOLVED")  # noqa: E731
            m.setattr(ledger, "set_state", stopping(ledger.set_state, solved))
        else:
            name, hit = {
                "bind": ("bind_part_d_reader", lambda *a: True),
                "lesson": ("learn_part_d_episode", lambda *a, **k: True),
                "mark": ("_g9_apply_source", lambda value: value["op"] == "solved"),
            }[where]
            m.setattr(brain, name, stopping(getattr(brain, name), hit))
        with pytest.raises(small.Stop):
            _night(brain)
    brain = again(ready, plan)
    _night(brain)
    assert brain.state()["night_practice"] == {"fault": None}
    assert brain.grower.ledger.ledger(NEW).state == "SOLVED" and all(right(brain))
    assert brain._g9_actors[NEW].teaches == 25 * 8
    births = [r for r in brain.grower.ledger.units() if r["problem_id"] == NEW]
    assert len(births) == PAIRS_UNITS


def test_without_the_switch_and_with_a_failed_try_the_problem_is_grown_as_before(
    ready, monkeypatch
):
    brain = again(ready, sh.night_practice([NEW], SEED, combine=True, **OLD))
    monkeypatch.setattr(cs, "WRONG", -1)  # no try is good enough
    monkeypatch.setattr(tp, "GS_FIT_EPOCHS", 1)
    _night(brain)
    assert brain.state()["night_practice"] == {"fault": None}
    assert "composite" not in brain._g9_actors[NEW].factory
    assert brain.grower.ledger.ledger(NEW).spend_units == 9
    assert [r["wrong"] is not None for r in cp._rows(brain.grower.ledger, cs.TRY_KIND)] == [True]


def test_an_old_problem_that_was_corrected_can_be_a_part(ready):
    brain = again(ready, sh.night_practice([NEW], SEED, combine=True, **OLD))
    for part in (ONE, TWO):  # a mark that a reader gets after its joining, no field of one
        brain._g9_actors[part].factory["corrections"] = []
    _night(brain)
    assert brain.state()["night_practice"] == {"fault": None}
    assert brain.grower.ledger.ledger(NEW).state == "SOLVED"


def test_a_problem_that_growth_would_refuse_gets_no_group(ready, monkeypatch):
    brain = again(ready, None)
    monkeypatch.setattr(tp, "solo_home", lambda history, pid, marked=(): f"SOLO_HOME: {pid}")
    assert cs.combine(brain, NEW, SEED) is False
    assert not cp._rows(brain.grower.ledger, cs.TRY_KIND)
    assert not cp._rows(brain.grower.ledger, cs.BUILD_KIND)


def test_a_begun_build_is_never_handed_to_growth(ready, monkeypatch):
    brain = again(ready, sh.night_practice([NEW], SEED, combine=True, **OLD))
    with monkeypatch.context() as m, pytest.raises(small.Stop):
        m.setattr(brain, "learn_part_d_episode", _stop)
        _night(brain)
    brain = again(ready, sh.night_practice([NEW], SEED, **OLD))
    rows = len(brain.grower.ledger._problem_rows(NEW))
    _night(brain)
    assert "COMBINED_BEGUN" in brain.state()["night_practice"]["fault"]
    assert len(brain.grower.ledger._problem_rows(NEW)) == rows
    brain = again(ready, sh.night_practice([NEW], SEED, combine=True, **OLD))
    _night(brain)
    assert brain.grower.ledger.ledger(NEW).state == "SOLVED"


def test_a_begun_build_that_was_ended_for_good_does_not_hold_up_practice(ready, monkeypatch):
    brain = again(ready, sh.night_practice([NEW], SEED, combine=True, **OLD))
    ledger = brain.grower.ledger
    with monkeypatch.context() as m:
        m.setattr(brain, "learn_part_d_episode", _stop)
        with pytest.raises(small.Stop):
            _night(brain)
    assert cs.begun(ledger) == [NEW]
    ledger.set_state(NEW, "UNSOLVED", reason=sh.CORE_VOID)
    assert cs.begun(ledger) == []
    assert cs.combine(brain, NEW, SEED) is False  # a list that still names it doesn't go on with it
    assert ledger.ledger(NEW).state == "UNSOLVED"


def test_off_nothing_is_looked_for(ready, monkeypatch):
    brain = again(ready, sh.night_practice([NEW], SEED, **OLD))
    monkeypatch.setattr(cs, "combine", small.Stop)
    monkeypatch.setattr(tp, "GS_FIT_EPOCHS", 1)
    _night(brain)
    assert "composite" not in brain._g9_actors[NEW].factory


def test_only_one_pair_that_explains_every_lesson_counts():
    labels = [0, 0, 0, 1]
    a, b = [0, 0, 1, 1], [0, 1, 0, 1]
    assert cs.pair_of({"a": a, "b": b}, labels) == ("a", "b")
    assert cs.pair_of({"a": a, "b": a}, labels) is None  # not even one
    assert cs.pair_of({"a": a[1:], "b": b[1:]}, labels[1:]) is None  # one case was never seen
    d, e = (
        [1, 0, 0, 1],
        [1, 1, 0, 1],
    )  # "exactly one of" a and b, turned round; with a or b it says all
    assert cs.pair_of({"a": a, "b": b, "d": d}, labels) is None  # three pairs are left
    assert (
        cs.pair_of({"a": a, "b": b, "e": e}, labels) is None
    )  # one more pair that saw only three cases


def test_a_second_recipe_that_says_the_same_does_not_hide_the_pair():
    labels = [0, 0, 0, 1]
    a, b = [0, 0, 1, 1], [0, 1, 0, 1]
    assert cs.pair_of({"x": a, "b": b, "a": a}, labels) == ("a", "b")
    assert cs.pair_of({"x": a, "a": a}, labels) is None


def test_a_problem_that_one_old_answer_explains_goes_to_that_one_and_another():
    labels = [0, 0, 1, 1, 1, 0]
    a, turned = labels, [1 - y for y in labels]
    b, few = [0, 1, 0, 1, 1, 0], [0, 0, 1, 0, 1, 0]
    assert cs.pair_of({"b": b, "c": a}, labels) == ("b", "c")
    assert cs.pair_of({"b": b, "c": turned, "a": few}, labels) == ("b", "c")  # a and c: three cases
    assert cs.pair_of({"c": a, "d": turned}, labels) is None  # they show only two
    assert cs.pair_of({"b": b, "c": a, "d": [0, 1, 1, 0, 1, 0]}, labels) == ("b", "c")  # the first
    unlike = [x ^ y for x, y in zip(b, labels, strict=True)]  # with b it explains the labels too
    assert cs.pair_of({"a": b, "b": unlike, "c": a}, labels) == ("a", "c")
    assert cs.pair_of({"b": b, "c": a, "a": few}, [1] * 6) is None  # no lesson says no


def test_what_one_old_skill_answers_is_not_grown_for_again(ready, monkeypatch):
    """On the list the same rule as ONE's: a group hears ONE and TWO and says what ONE says."""
    brain = ready[0]
    said = {
        i: says(brain, ONE, i)
        for s in ("teach", "validation", "future")
        for i in tp.GS_PROBLEMS[NEW].items(SEED, s)
    }
    same = tp.Problem(NEW, "combo", family=tp.GS, labelling=lambda *i: said[i])
    for table in (tp.GS_PROBLEMS, tp.EXAM_PROBLEMS):
        monkeypatch.setitem(table, NEW, same)
    brain = again(ready, sh.night_practice([NEW], SEED, combine=True, **OLD))
    _night(brain)
    assert brain.state()["night_practice"] == {"fault": None}
    assert right(brain).count(False) <= cs.WRONG  # the group's own bar, on eight lessons
    assert sorted(brain._g9_actors[NEW].factory["composite"]["parts"]) == [ONE, TWO]


def test_beside_a_group_a_solve_still_writes_the_all_read_row(ready):
    """With a real marked group in the home, the limited check of saved answers reads the plain
    problems in full before the solve and writes the row that a restart is held against."""
    brain = again(ready, sh.night_practice([NEW, AFTER], SEED, combine=True, saved=True, **OLD))
    _night(brain)
    assert brain._g9_actors[NEW].factory["composite_solved"]
    before = cp._rows(brain.grower.ledger, "saved_full_read")
    _night(brain)
    assert brain.state()["night_practice"] == {"fault": None}
    assert brain.grower.ledger.ledger(AFTER).state == "SOLVED"
    rows = cp._rows(brain.grower.ledger, "saved_full_read")[len(before) :]
    assert rows and rows[-1]["commits"] == brain._g9_saved_commits()
    assert {ONE, TWO, NEW} <= set(rows[-1]["held"])


def test_beside_a_group_the_training_core_teaches_what_the_engine_teaches(ready, monkeypatch):
    """A group's neurons hear the answers of its parts. The core took those for spikes on their way
    and left every problem after the first group to the engine. `.checked`: the engine repeats it
    all, and must be left the same."""
    brain = again(ready, sh.night_practice([NEW], SEED, combine=True, **OLD))
    _night(brain)
    assert "composite" in brain._g9_actors[NEW].factory
    real = tp.gs_spare
    monkeypatch.setattr(tp, "gs_spare", lambda seed, slot: real(seed, slot)[:2])  # a small exam.v2
    core = "many_brains.v3.checked"
    brain = again(ready, sh.night_practice([AFTER], SEED, floor=None, core=core))
    _night(brain)
    assert brain.state()["night_practice"] == {"fault": None}
    assert brain.grower.ledger.ledger(AFTER).state == "SOLVED"
    rows = [r for r in brain.grower.ledger._problem_rows(AFTER) if r["op"] == "attempt"]
    by = f"{core}, cpu, repeated by the engine"
    assert {(r["check"]["taught_by"], r["check"]["read_by"]) for r in rows} == {(by, by)}
