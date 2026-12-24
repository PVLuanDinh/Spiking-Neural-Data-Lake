"""exam.v1 beside solved problems, in one brain (g3-five-word-shared-home-DESIGN-1223.md r3, tests
4 and 6 to 9). Eight taught and eight exam texts per problem in place of 128: these check the
bookkeeping, not learning. Throwaway homes and an exposed seed only; no measurement."""

import pytest

from snn_data_lake.growth import growth_loop as gl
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


def _reason(brain, pid):
    """Why the problem's last run stopped, as its state row says it (amendment (p) 4)."""
    rows = brain.grower.ledger._problem_rows(pid)
    return [r.get("reason") for r in rows if r["op"] == "state"][-1]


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
    assert _reason(brain, TWO) == "trials discarded, too few failed exams on record"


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
    assert _reason(brain, ONE) == "lesson limit reached"


def test_a_brain_whose_first_problem_grew_nothing_is_named_and_not_used(brain, monkeypatch):
    loop = sh.pose(brain, ONE, SEED)
    _script(monkeypatch, loop, ["pass"])
    assert brain.grower.run(ONE).state == "SOLVED"
    with pytest.raises(LedgerError, match="NO_UNIT_SET"):
        sh.pose(brain, TWO, SEED)


def _restarted(brain):
    from test_r2_replay_hydration import _close_for_restart

    _close_for_restart(brain)
    return gc.make(SEED)


def _always(monkeypatch, verdict="fail"):
    """Every exam of every problem ends as `verdict`; the attempts teach and read for real."""
    from snn_data_lake.growth.growth_loop import CanonicalGrowthAdapter as Adapter

    real, taken = Adapter.exam, []

    def exam(self):
        taken.append(self.problem.id)
        wrong = [] if verdict == "pass" else [["a text", "GREET", "GOAL"]]
        return {"exam": real(self)["exam"], "wrong": wrong}

    monkeypatch.setattr(Adapter, "exam", exam)
    return taken


def test_teach_opens_no_draw_after_a_run_that_ended_early(brain, monkeypatch):
    """Amendment (p) 2: all 45 units spent, but the last nine were tried only twice."""
    monkeypatch.setattr(tp, "GS_ATTEMPTS", 22)
    _always(monkeypatch)
    rec = sh.teach(brain, ONE, SEED)
    assert (rec.state, rec.spend_units, rec.attempts) == ("UNSOLVED", 45, 22)
    assert rec.budgets_drawn == 1


def test_a_restart_changes_no_draw_and_no_count(brain, monkeypatch):
    """The budget rule's test 7: a crash inside a draw ends the problem there with its true counts,
    and a restart between two draws goes on with the next one."""
    ledger, taken = brain.grower.ledger, _always(monkeypatch)
    opened = tp.GS_PROBLEMS[ONE].n_teach_codes(SEED)

    def crash(problem_id):
        raise RuntimeError("constructed crash between two draws")

    monkeypatch.setattr(ledger, "new_teaching", crash)
    with pytest.raises(RuntimeError, match="between two draws"):
        sh.teach(brain, ONE, SEED)
    assert len(taken) == 24
    brain = _restarted(brain)
    try:
        ledger, real = brain.grower.ledger, gl.GrowthLoop._grow
        rec = ledger.ledger(ONE)
        assert (rec.budgets_drawn, rec.spend_units, rec.attempts) == (1, 45, 24)

        def grow(self):
            if self.ledger.ledger(ONE).spend_units == 54:
                raise RuntimeError("constructed crash inside a draw")
            return real(self)

        with monkeypatch.context() as m:
            m.setattr(gl.GrowthLoop, "_grow", grow)
            with pytest.raises(RuntimeError, match="inside a draw"):
                sh.teach(brain, ONE, SEED)
        assert len(taken) == 28  # the second draw opened at once: no attempt before its batch
        brain = _restarted(brain)
        ledger = brain.grower.ledger
        assert ledger.flat_rule() == gl.FLAT_SHARED_RULE
        rec = sh.teach(brain, ONE, SEED)  # the engine's retry rule: attempts only, no growth
        assert (rec.state, rec.budgets_drawn, rec.spend_units) == ("UNSOLVED", 2, 54)
        assert _reason(brain, ONE) == "run again inside a draw: one attempt, no growth"
        rows = ledger._problem_rows(ONE)
        assert [r["n_codes"] for r in rows if r["op"] == "open"] == [opened]
        assert len(ledger.units()) == 54
    finally:
        brain.close()


def test_a_fresh_process_goes_on_with_every_problem(brain, monkeypatch):
    """The held list comes from the ledger, not from loops an earlier process posed, and never names
    the problem itself. TWO is posed again holding ONE: after a crash inside its first trial, and
    after a crash between its solve and the word to its reader. ONE, solved and told, is left be."""
    _solve_first(brain, monkeypatch)
    loop = sh.pose(brain, TWO, SEED)
    _script(monkeypatch, loop, FOUR)  # the fifth exam finds no verdict: a crash after the batch
    with pytest.raises(IndexError):
        brain.grower.run(TWO)
    spent = brain.grower.ledger.ledger(TWO).spend_units
    assert (len(brain._g9_actors[TWO].segment_units()), spent) == (0, 9)  # the trial was dropped
    brain = _restarted(brain)
    try:
        with monkeypatch.context() as m:
            _always(m, "pass")
            m.setattr(gl.GrowthLoop, "_tell_solved", lambda self: 1 / 0)
            with pytest.raises(ZeroDivisionError):
                sh.teach(brain, TWO, SEED)
        assert list(brain.grower._held[TWO]["held"]) == [ONE]
        assert brain.grower.ledger.ledger(TWO).state == "SOLVED"
        assert brain._g9_actors[TWO].reader.solved is None
        brain = _restarted(brain)
        rows = [brain.grower.ledger._problem_rows(p) for p in (ONE, TWO)]
        for pid in (ONE, TWO):
            assert sh.teach(brain, pid, SEED).state == "SOLVED"
            assert brain._g9_actors[pid].reader.solved is not None
        assert list(brain.grower._held) == [TWO] and ONE not in brain.grower.problems
        assert [brain.grower.ledger._problem_rows(p) for p in (ONE, TWO)] == rows
    finally:
        brain.close()


def test_equal_positions_refuse_nothing_and_change_no_answer(small, monkeypatch):
    """Design section 8: batch k of every problem stands at the same positions, because each problem
    counts its own batches. Counted over the whole brain the positions differ; nothing else does."""
    real, seen = gl.make_admission, []

    def counted_over_the_brain(**kw):
        return real(**{**kw, "per_problem_ledger": None})

    for admission in (real, counted_over_the_brain):
        monkeypatch.setattr(gl, "make_admission", admission)
        with home.throwaway_home():
            brain = gc.make(SEED)
            try:
                sh.mark(brain.grower.ledger)
                _solve_first(brain, monkeypatch)
                loop = sh.pose(brain, TWO, SEED)
                _script(monkeypatch, loop, [*FOUR, "pass"])
                assert brain.grower.run(TWO).state == "SOLVED"
                places = [r["position"] for r in brain.grower.ledger.units()]
                assert (places[:9] == places[9:]) is (admission is real)
                units = list(brain._g9_actors[TWO].units)
                assert len(units) == 18
                seen.append((units, [_answers(brain, p) for p in (ONE, TWO)]))
            finally:
                brain.close()
    assert seen[0] == seen[1]
