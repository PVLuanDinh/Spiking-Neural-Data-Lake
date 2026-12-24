"""exam.v1 beside solved problems, in one brain (g3-five-word-shared-home-DESIGN-1223.md r3, tests
4 and 6 to 9). Eight taught and eight exam texts per problem in place of 128: these check the
bookkeeping, not learning. Throwaway homes and an exposed seed only; no measurement."""

import pytest

from snn_data_lake.growth.grower import TRIAL_KIND, AdmissionRefused
from snn_data_lake.growth.growth_loop import LedgerError
from snn_data_lake.instruments import g5_readout_cells as cells
from snn_data_lake.instruments import grow_on_failure as gf
from snn_data_lake.instruments import growth_confirm as gc
from snn_data_lake.instruments import shared_home as sh
from snn_data_lake.readout import posed_problem as pp
from snn_data_lake.readout import taught_problems as tp
from snn_data_lake.substrate import home

SEED = 9900
ONE, TWO = "gs.t0.p3.0", "gs.t1.q3.1"
FOUR = ["fail"] * 4


@pytest.fixture
def small(monkeypatch):
    """Two word groups per split, dealt as the real family deals them, and one epoch per attempt."""
    real = tp.gs_deal

    def deal(seed):
        slots, redraws = real(seed)
        return {s: {k: v[:2] for k, v in splits.items()} for s, splits in slots.items()}, redraws

    monkeypatch.setattr(tp, "gs_deal", deal)
    monkeypatch.setattr(tp, "GS_FIT_EPOCHS", 1)


@pytest.fixture
def brain(small):
    with home.throwaway_home():
        made = gc.make(SEED)
        sh.mark(made.grower.ledger)
        try:
            yield made
        finally:
            if not getattr(made, "_r2_draft_closed", False):
                made.close()


def _script(monkeypatch, loop, plan):
    """Every attempt teaches and reads for real; `plan` replaces only the exam's verdict."""
    left, exam = list(plan), type(loop.learner).exam

    def scripted(self):
        size = exam(self)["exam"]
        wrong = [] if left.pop(0) == "pass" else [["a text", "GREET", "GOAL"]]
        return {"exam": size, "wrong": wrong}

    monkeypatch.setattr(loop.learner, "exam", scripted.__get__(loop.learner))
    return left


def _solve_first(brain, monkeypatch):
    """ONE solved with its nine units: no problem joins a brain that holds none (N39 B3, F8)."""
    loop = sh.pose(brain, ONE, SEED)
    _script(monkeypatch, loop, [*FOUR, "pass"])
    assert brain.grower.run(ONE).state == "SOLVED"


def _ops(brain, pid):
    rows = brain.grower.ledger._problem_rows(pid)
    return [r["op"] for r in rows if r["op"] == "attempt" or r["op"] == "spend" and r["units"]]


def _answers(brain, pid):
    """The problem's answers to every taught, exam and held-out text, learning off."""
    problem, actor = tp.GS_PROBLEMS[pid], brain._g9_actors[pid]
    return [
        actor.read_held([[tp.combo_text(problem.family, item), "probe", None]])
        for split in ("teach", "validation", "future")
        for item in problem.items(SEED, split)
    ]


def _concurrent(monkeypatch, loop, times):
    """The door's outcome when a chat turn lands inside a trial, for the first `times` trials."""
    left, real = [times], loop.learner.trial_fault

    def fault():
        if left[0]:
            left[0] -= 1
            return "concurrent", "a chat turn landed"
        return real()

    monkeypatch.setattr(loop.learner, "trial_fault", fault)
    return left


def test_a_second_problem_grows_beside_a_solved_one_only_after_four_failed_exams(
    brain, monkeypatch
):
    _solve_first(brain, monkeypatch)
    before, units = _answers(brain, ONE), list(brain._g9_actors[ONE].segment_units())
    loop = sh.pose(brain, TWO, SEED)
    left = _script(monkeypatch, loop, [*FOUR, "pass"])
    assert brain.grower.run(TWO).state == "SOLVED" and not left
    assert _ops(brain, TWO) == ["attempt"] * 4 + ["spend", "attempt"]
    assert gf.audit(brain.grower.ledger._problem_rows(TWO))
    rows = brain.grower.ledger.units()
    assert [r["scope"] for r in rows] == [[ONE]] * 9 + [[TWO]] * 9
    assert _answers(brain, ONE) == before  # tests 7 and 8: nothing of the solved problem moved
    assert list(brain._g9_actors[ONE].segment_units()) == units


def test_a_discarded_trial_is_no_failed_exam(brain, monkeypatch):
    _solve_first(brain, monkeypatch)
    loop = sh.pose(brain, TWO, SEED)
    _concurrent(monkeypatch, loop, 2)
    left = _script(monkeypatch, loop, ["fail"] * 6 + ["pass"])
    assert brain.grower.run(TWO).state == "SOLVED" and not left
    assert _ops(brain, TWO) == ["attempt"] * 4 + ["spend", "attempt"]


def test_a_brain_whose_trials_are_all_discarded_stops_without_a_unit(brain, monkeypatch):
    _solve_first(brain, monkeypatch)
    loop = sh.pose(brain, TWO, SEED)
    _concurrent(monkeypatch, loop, 99)
    left = _script(monkeypatch, loop, ["fail"] * 99)
    assert brain.grower.run(TWO).state == "UNSOLVED"
    assert _ops(brain, TWO) == [] and 99 - len(left) == 8


def test_two_refused_trials_end_the_run_and_count_as_no_failed_exam(brain, monkeypatch):
    _solve_first(brain, monkeypatch)
    loop = sh.pose(brain, TWO, SEED)
    _script(monkeypatch, loop, ["fail"] * 9)
    monkeypatch.setattr(brain.grower, "_retention_loss", lambda pid: {ONE: [0]})
    assert brain.grower.run(TWO).state == "UNSOLVED"
    refused = [r for r in brain.grower.ledger.events() if r.get("kind") == TRIAL_KIND]
    assert len(refused) == 2 and _ops(brain, TWO) == []


def test_a_discarded_batch_stays_spent_and_the_next_one_needs_four_failures(brain, monkeypatch):
    _solve_first(brain, monkeypatch)
    loop = sh.pose(brain, TWO, SEED)
    _script(monkeypatch, loop, ["fail"] * 9 + ["pass"])
    real, calls = brain.grower._retention_loss, []

    def lose_the_first_batch(pid):
        calls.append(len(brain.grower._held[pid]["since"]))
        return {ONE: [0]} if calls[-1] and calls.count(9) <= 2 else real(pid)  # admit, then commit

    monkeypatch.setattr(brain.grower, "_retention_loss", lose_the_first_batch)
    rec = brain.grower.run(TWO)
    assert rec.state == "SOLVED" and rec.spend_units == 18
    assert _ops(brain, TWO) == (["attempt"] * 4 + ["spend"]) * 2 + ["attempt"]


@pytest.mark.parametrize("scope", [None, {"train": [ONE, TWO], "served": []}, "served"])
def test_a_pose_names_its_own_problem_and_no_other(brain, monkeypatch, scope):
    if scope == "served":
        scope = {"train": [TWO], "served": [ONE]}
    real = brain.grower.pose_taught
    monkeypatch.setattr(
        brain.grower, "pose_taught", lambda *a, **kw: real(*a, **{**kw, "scope": scope})
    )
    with pytest.raises(AdmissionRefused, match="SHARED_SCOPE"):
        sh.pose(brain, TWO, SEED)
    assert not brain._g9_actors


def test_a_set_that_was_not_given_reaches_no_other_reader_also_after_a_restart(brain, monkeypatch):
    from test_r2_replay_hydration import _close_for_restart

    _solve_first(brain, monkeypatch)
    sh.pose(brain, TWO, SEED)

    def answers(leak=False):
        """TWO's reader lines for its taught texts, with ONE's units as they are or let through."""
        actor, problem, lines = brain._g9_actors[TWO], tp.GS_PROBLEMS[TWO], []
        assert not actor.segment_units() and len(actor.units) == 9
        real = cells.pool_features
        with monkeypatch.context() as m:
            if leak:
                m.setattr(pp, "scoped_feed", lambda rows, scopes, pid: rows)
            m.setattr(
                cells, "pool_features", lambda *a, **k: (lines.append(k["feed"]), real(*a, **k))[1]
            )
            for item in problem.items(SEED, "teach"):
                actor.read_held([[tp.combo_text(problem.family, item), "probe", None]])
        return lines

    first = answers()
    assert first and not any(map(any, first))  # exactly zero on every line
    assert any(map(any, answers(leak=True)))  # and not because the units are silent
    _close_for_restart(brain)
    brain = gc.make(SEED)
    try:
        assert answers() == first
    finally:
        brain.close()


@pytest.mark.parametrize("pid", [ONE, "gs.q.x4.2"])
def test_the_lesson_limit_is_64_attempts_of_25_epochs_and_no_order_repeats(pid):
    """Amendment (p) 7; `c1d` stands for every other problem, whose limit stays 400 epochs."""
    assert (tp.GS_ATTEMPTS, tp.GS_FIT_EPOCHS) == (64, 25)
    assert pp.teach_cap_for(pid, SEED) == 64 * 25 * 128
    assert pp.teach_cap_for("c1d", SEED) == 400 * 32
    assert pp.teach_cap_for("gf.easy", SEED) == 400 * tp.GF_PROBLEMS["gf.easy"].n_teach_codes(SEED)
    epochs = tp.GS_PROBLEMS[pid].teach_epochs(SEED, 64 * 25)
    orders = [tuple(turn.text for e in epoch for turn in e) for epoch in epochs]
    assert len(orders) == len(set(orders)) == 1600


def test_a_pose_with_another_fit_length_is_refused(brain, monkeypatch):
    real = brain.grower.pose_taught

    def longer(*a, **kw):
        fix = {**kw["growth_fix"], "fit_epochs": 2}
        return real(*a, **{**kw, "epochs": 2, "growth_fix": fix})

    monkeypatch.setattr(brain.grower, "pose_taught", longer)
    with pytest.raises(AdmissionRefused, match="SHARED_FIT"):
        sh.pose(brain, ONE, SEED)
    assert not brain._g9_actors


def test_a_problem_out_of_lessons_ends_by_that_name(brain, monkeypatch):
    monkeypatch.setattr(tp, "GS_ATTEMPTS", 6)
    loop = sh.pose(brain, ONE, SEED)
    left = _script(monkeypatch, loop, ["fail"] * 9)
    rec = brain.grower.run(ONE)
    assert (rec.state, rec.attempts, rec.spend_units, len(left)) == ("UNSOLVED", 6, 9, 3)
    states = [r for r in brain.grower.ledger._problem_rows(ONE) if r["op"] == "state"]
    assert states[-1]["reason"] == "lesson limit reached"


def test_a_brain_whose_first_problem_grew_nothing_is_named_and_not_used(brain, monkeypatch):
    loop = sh.pose(brain, ONE, SEED)
    _script(monkeypatch, loop, ["pass"])
    assert brain.grower.run(ONE).state == "SOLVED"
    with pytest.raises(LedgerError, match="NO_UNIT_SET"):
        sh.pose(brain, TWO, SEED)
