"""exam.v1 beside solved problems, in one brain (g3-five-word-shared-home-DESIGN-1223.md r3, tests
4 and 6 to 9). Eight taught and eight exam texts per problem in place of 128: these check the
bookkeeping, not learning. Throwaway homes and an exposed seed only; no measurement."""

import errno
import os
import subprocess
import sys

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
    _small(monkeypatch)


def _small(monkeypatch):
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
        asked = exam(self)
        wrong = [] if left.pop(0) == "pass" else [["a text", "GREET", "GOAL"]]
        return {**asked, "wrong": wrong}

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


def _exams(monkeypatch, passes):
    """Exams for real, their verdict set by the ledger alone, so a restart changes no verdict: the
    problem passes with `passes` units spent. What each exam truly read is kept in the list."""
    from snn_data_lake.growth.growth_loop import CanonicalGrowthAdapter as Adapter

    real, read = Adapter.exam, []

    def exam(self):
        owner, pid = self._engine_binding["owner"], self.problem.id
        true = real(self)
        reader = self._require_engine()[1].reader
        read.append((pid, true["wrong"], pp.reader_weights_digest(reader.learner.neurons)))
        spent = owner.grower.ledger.ledger(pid).spend_units
        return {**true, "wrong": [] if spent >= passes[pid] else [["a text", "GREET", "GOAL"]]}

    monkeypatch.setattr(Adapter, "exam", exam)
    return read


class Stop(BaseException):
    """The process ends here, whatever the code around it would catch."""


class Fault(Exception):
    """An error of the program itself."""


def _stop(monkeypatch, where, pid, after=0, how=Stop):
    """Arrange one stop in `pid`'s run, `after` calls later than the first that could stop."""
    Adapter, Ledger, left = gl.CanonicalGrowthAdapter, gl.Ledger, [after]

    def once(owner, name, late=False, when=lambda *a, **k: True):
        real = getattr(owner, name)

        def stopping(*a, **k):
            hit = left[0] >= 0 and when(*a, **k)
            if hit:
                left[0] -= 1
            if hit and left[0] < 0 and not late:
                raise how(where)
            out = real(*a, **k)
            if hit and left[0] < 0:
                raise how(where)
            return out

        monkeypatch.setattr(owner, name, stopping)

    from snn_data_lake.engine.brain import Brain

    named = lambda self, problem, *a, **k: problem == pid  # noqa: E731
    if where == "mid lessons":
        once(Brain, "learn_part_d_episode", when=named)
    elif where == "in a trial":
        once(Brain, "_g9_trial_apply", when=lambda self, v, **k: v["op"] == "teach")
    elif where == "before the exam":
        once(Adapter, "exam", when=lambda self: self.problem.id == pid)
    elif where == "before the row":
        once(Ledger, "record_attempt", when=named)
    elif where == "before the save":
        once(Ledger, "record_sleep_save", when=lambda self, row: row["problem_id"] == pid)
    elif where == "after a batch":
        once(gl.GrowthLoop, "_grow", late=True, when=lambda self: self.problem_id == pid)
    elif where == "between draws":
        once(Ledger, "new_teaching", when=named)


def _run_all(monkeypatch, passes, where=None, pid=None, after=0):
    """ONE and TWO in one brain, stopped once at `where` and finished in a fresh process. What must
    be equal: every exam as read, every row but the starts, every unit, every reader's weights."""
    with home.throwaway_home():
        brain = gc.make(SEED)
        sh.mark(brain.grower.ledger)
        with monkeypatch.context() as m:
            read = _exams(m, passes)
            if where is not None:
                with m.context() as stop, pytest.raises(Stop):
                    _stop(stop, where, pid, after)
                    for p in passes:
                        sh.teach(brain, p, SEED)
                brain = _restarted(brain)
            recs = [sh.teach(brain, p, SEED) for p in passes]
        try:
            ledger, out = brain.grower.ledger, []
            for p, rec in zip(passes, recs, strict=True):
                actor = brain._g9_actors[p]
                rows = [
                    {k: v for k, v in r.items() if k not in ("seq", "ts")}
                    for r in ledger._problem_rows(p)
                    if r["op"] != "run"
                ]
                rows += [
                    r["unit_ids"]
                    for r in ledger.events()
                    if r.get("kind") == "sleep_save" and r["problem_id"] == p
                ]
                out.append(
                    (rec.state, rec.spend_units, rows, list(actor.units), actor.teaches)
                    + (pp.reader_weights_digest(actor.reader.learner.neurons), _answers(brain, p))
                )
            return out, read, {p: sh.outcome(brain, p) for p in passes}
        finally:
            brain.close()


@pytest.fixture(scope="module")
def unstopped():
    """The runs without a stop, once for each plan of passes."""
    return {}


@pytest.mark.parametrize(
    "where, pid, after, passes",
    [
        ("mid lessons", ONE, 11, {ONE: 9}),  # inside the second epoch of the first attempt
        ("mid lessons", ONE, 70, {ONE: 9}),  # inside an attempt after the first batch
        ("before the exam", ONE, 2, {ONE: 9}),
        ("before the row", ONE, 1, {ONE: 9}),
        ("before the save", ONE, 0, {ONE: 9}),
        ("after a batch", ONE, 0, {ONE: 9}),
        ("between draws", ONE, 0, {ONE: 54}),
        ("in a trial", TWO, 21, {ONE: 9, TWO: 9}),
        ("before the row", TWO, 1, {ONE: 9, TWO: 9}),  # its trial is committed already
    ],
)
def test_a_stopped_run_ends_as_the_same_run_without_a_stop(
    small, monkeypatch, unstopped, where, pid, after, passes
):
    """Amendment (p) 9, two epochs per attempt."""
    monkeypatch.setattr(tp, "GS_FIT_EPOCHS", 2)
    key = tuple(passes.items())
    if key not in unstopped:
        unstopped[key] = _run_all(monkeypatch, passes)
    want, read, outcome = unstopped[key]
    assert [o["restarts"] for o in outcome.values()] == [[]] * len(passes)
    assert len({weights for *_, weights in read}) == len(read)  # each fit its own
    got, reread, outcome = _run_all(monkeypatch, passes, where, pid, after)
    assert got == want
    assert outcome[pid]["restarts"] == ["stopped"] and outcome[pid]["batches_lost"] == 0
    # an exam whose row was not written is taken once more, and reads the same
    assert [x for k, x in enumerate(reread) if x not in reread[:k]] == [
        x for k, x in enumerate(read) if x not in read[:k]
    ]


def test_a_batch_lost_with_its_trial_stays_spent_and_the_next_needs_four_new_failures(
    small, monkeypatch
):
    passes = {ONE: 9, TWO: 18}
    got, _, outcome = _run_all(monkeypatch, passes, "after a batch", TWO)
    state, spent, rows, units, *_ = got[1]
    assert (state, spent, len(units)) == ("SOLVED", 18, 18)  # nine of ONE's, nine of its own
    rows = rows[:-1]  # the last one is the save row
    ops = [r["op"] for r in rows if r["op"] == "attempt" or r["op"] == "spend" and r["units"]]
    assert ops == (["attempt"] * 4 + ["spend"]) * 2 + ["attempt"]
    assert outcome[TWO] == {
        "result": "passed",
        "restarts": ["stopped"], "units_spent": 18, "units_in_use": 9, "batches_lost": 1,
        "source": "column.v1", "exam": "exam.v1", "quiet": None, "floor": None,
    }  # fmt: skip


def _stopped(brain, monkeypatch, where="before the exam", after=0, how=Stop):
    with monkeypatch.context() as m, pytest.raises(how):
        _exams(m, {ONE: 99})
        _stop(m, where, ONE, after, how)
        sh.teach(brain, ONE, SEED)
    return _restarted(brain)


def test_a_second_crash_ends_the_problem_by_name_and_an_ended_problem_stays_ended(
    brain, monkeypatch
):
    """A crash is an error of the program itself, written before it ends."""
    for _ in range(2):
        brain = _stopped(brain, monkeypatch, after=1, how=Fault)
    try:
        ledger, taught = brain.grower.ledger, brain._g9_actors[ONE].teaches
        faults = [r["error"] for r in ledger.events() if r.get("kind") == sh.FAULT_KIND]
        assert faults == ["Fault: before the exam"] * 2
        rec = sh.teach(brain, ONE, SEED)
        assert rec.state == "UNSOLVED" and _reason(brain, ONE) == "crashed twice"
        assert sh.outcome(brain, ONE)["restarts"] == ["crash", "crash"]
        rows = len(list(ledger.events()))
        assert sh.teach(brain, ONE, SEED) == rec
        assert len(list(ledger.events())) == rows and brain._g9_actors[ONE].teaches == taught
    finally:
        brain.close()


def test_a_program_killed_from_outside_did_not_crash_however_often(brain, monkeypatch):
    """Every cloud machine has one name, so a new one is known by its start id."""
    for boot in ("a", "a", "b", "c"):
        monkeypatch.setattr(sh, "_boot_id", lambda boot=boot: boot)
        brain = _stopped(brain, monkeypatch, after=1)
    try:
        monkeypatch.setattr(sh, "_boot_id", lambda: "c")
        with monkeypatch.context() as m:
            _exams(m, {ONE: 9})
            assert sh.teach(brain, ONE, SEED).state == "SOLVED"
        causes = sh.outcome(brain, ONE)["restarts"]
        replaced = "stopped, machine replaced"
        assert causes == ["stopped", replaced, replaced, "stopped"]
    finally:
        brain.close()


def test_starts_that_get_no_further_than_the_one_before_are_the_last(brain, monkeypatch):
    with monkeypatch.context() as m:
        _exams(m, {ONE: 9})
        sh.teach(brain, ONE, SEED)
    for _ in range(3):
        with monkeypatch.context() as m, pytest.raises(Stop):
            _stop(m, "in a trial", TWO, 3)
            sh.teach(brain, TWO, SEED)
        brain = _restarted(brain)
    try:
        assert sh.teach(brain, TWO, SEED).state == "UNSOLVED"
        starts = sh._rows(brain.grower.ledger, TWO, sh.START_KIND)
        assert [r["last_reached"][:2] for r in starts[1:]] == [[0, 3]] * 3
        assert sh.outcome(brain, TWO)["result"] == "no progress after two starts"
        assert sh.outcome(brain, TWO)["restarts"] == ["stopped"] * 3
    finally:
        brain.close()


def test_kills_at_advancing_points_inside_one_trial_end_nothing_and_the_fifth_holds(
    brain, monkeypatch
):
    monkeypatch.setattr(tp, "GS_FIT_EPOCHS", 2)
    with monkeypatch.context() as m:
        _exams(m, {ONE: 9})
        sh.teach(brain, ONE, SEED)
    rows = len(brain.grower.ledger._problem_rows(ONE))
    for k in range(5):
        with monkeypatch.context() as m, pytest.raises(Stop):
            _stop(m, "in a trial", TWO, 2 * k)
            sh.teach(brain, TWO, SEED)
        brain = _restarted(brain)
        assert brain._g9_actors[TWO].teaches == 0  # nothing of the trial is durable
    try:
        before = len(list(brain.grower.ledger.events()))
        with pytest.raises(LedgerError, match="SHARED_HOLD: .* stopped 5 times"):
            sh.teach(brain, TWO, SEED)
        assert len(list(brain.grower.ledger.events())) == before
        assert sh.outcome(brain, TWO)["result"] == "not ended"
        with monkeypatch.context() as m:
            _exams(m, {ONE: 9, TWO: 0})
            assert sh.teach(brain, TWO, SEED, seen=5).state == "SOLVED"
        assert sh.outcome(brain, TWO)["restarts"] == ["stopped"] * 5
        assert len(brain.grower.ledger._problem_rows(ONE)) == rows
    finally:
        brain.close()


def test_a_start_killed_before_its_first_lesson_is_not_judged(brain, monkeypatch):
    brain = _stopped(brain, monkeypatch, "mid lessons", 3)
    for _ in range(2):
        with monkeypatch.context() as m, pytest.raises(Stop):
            m.setattr(sh, "pose", lambda *a, **k: (_ for _ in ()).throw(Stop()))
            sh.teach(brain, ONE, SEED)
        brain = _restarted(brain)
    try:
        _exams(monkeypatch, {ONE: 0})
        assert sh.teach(brain, ONE, SEED).state == "SOLVED"
        starts = sh._rows(brain.grower.ledger, ONE, sh.START_KIND)
        assert [r["last_reached"] and r["last_reached"][:2] for r in starts[1:]] == [
            [0, 3],
            None,
            None,
        ]
    finally:
        brain.close()


def test_a_full_disk_inside_a_note_leaves_the_last_one_readable(brain, monkeypatch):
    real, left = os.replace, [3]

    def full(src, dst):
        if "shared_reach" in str(dst):
            left[0] -= 1
            if left[0] == 0:
                raise OSError(errno.ENOSPC, "disk full")
        real(src, dst)

    with monkeypatch.context() as m, pytest.raises(OSError, match="disk full"):
        m.setattr(os, "replace", full)
        sh.teach(brain, ONE, SEED)
    brain = _restarted(brain)
    try:
        _exams(monkeypatch, {ONE: 0})
        assert sh.teach(brain, ONE, SEED).state == "SOLVED"
        assert sh.outcome(brain, ONE)["restarts"] == ["machine fault"]
    finally:
        brain.close()


def test_a_restart_teaches_only_the_lessons_since_the_last_save_again(brain, monkeypatch):
    """The brain is saved at every fourth attempt's start: without that a start does every lesson of
    the run again, about a quarter of an hour at 64 attempts (G10's thread, 2026-12-26)."""
    again, saves, effect = [], [], pp.PosedActor.effect
    monkeypatch.setattr(sh, "_machine_check", lambda *a: "same")  # it teaches a reader of its own
    flush = type(brain)._flush_interaction_learner
    with monkeypatch.context() as m, pytest.raises(Stop):
        m.setattr(
            type(brain),
            "_flush_interaction_learner",
            lambda self: (saves.append(self._g9_actors[ONE].teaches), flush(self))[1],
        )
        _exams(m, {ONE: 99})
        _stop(m, "mid lessons", ONE, 8 * 5 + 3)  # eight lessons an attempt: in the sixth one
        sh.teach(brain, ONE, SEED)
    assert saves == [0, 32]
    was = brain._g9_actors[ONE].state_dict()
    brain._r2_close("killed", RuntimeError("a killed program saves nothing as it ends"))
    with monkeypatch.context() as m:
        m.setattr(
            pp.PosedActor,
            "effect",
            lambda self, v, **k: (again.append(v["op"]), effect(self, v, **k))[1],
        )
        brain = _restarted(brain)
    try:
        now = brain._g9_actors[ONE]
        assert now.teaches == 43 and now.state_dict() == was
        assert again.count("teach") == 43 - 32
    finally:
        brain.close()


@pytest.mark.parametrize(
    "error, cause",
    [
        (OSError(errno.ENOSPC, "disk full"), "machine fault"),
        (OSError(errno.EDQUOT, "quota"), "machine fault"),
        (MemoryError("no memory"), "machine fault"),
        (OSError(errno.EIO, "bad disk"), "crash"),
        (None, "crash"),  # a number that is not finite: the brain cannot be saved
    ],
)
def test_a_failed_save_is_a_machine_fault_only_for_the_errors_on_the_list(
    brain, monkeypatch, error, cause
):
    """Amendment (p) 9 point 6. The brain closes itself, so the next lesson would be refused, and a
    refusal ends a problem for good: a full disk must not."""
    with (
        monkeypatch.context() as m,
        pytest.raises((OSError, MemoryError, RuntimeError), match="SAVE_POINT"),
    ):
        if error is None:
            flush = type(brain)._flush_interaction_learner

            def poisoned(self):
                self.brain._ixn.neurons[0].w[0] = float("nan")
                return flush(self)

            m.setattr(type(brain), "_flush_interaction_learner", poisoned)
        else:
            m.setattr(home, "save_state", lambda *a, **k: (_ for _ in ()).throw(error))
        sh.teach(brain, ONE, SEED)
    brain = _restarted(brain)
    try:
        _exams(monkeypatch, {ONE: 0})
        assert sh.teach(brain, ONE, SEED).state == "SOLVED"
        assert sh.outcome(brain, ONE)["restarts"] == [cause]
    finally:
        brain.close()


@pytest.mark.parametrize("where", ["_save_on_solve", "_tell_solved"])
def test_a_refusal_after_the_solved_row_never_unsolves_it(brain, monkeypatch, where):
    _exams(monkeypatch, {ONE: 0})
    with monkeypatch.context() as m, pytest.raises(LedgerError, match="late"):
        m.setattr(gl.GrowthLoop, where, lambda self: (_ for _ in ()).throw(LedgerError("late")))
        sh.teach(brain, ONE, SEED)
    brain = _restarted(brain)
    try:
        with monkeypatch.context() as m, pytest.raises(LedgerError, match="late"):
            m.setattr(sh, "pose", lambda *a, **k: (_ for _ in ()).throw(LedgerError("late")))
            sh.teach(brain, ONE, SEED)
        assert brain.grower.ledger.ledger(ONE).state == "SOLVED"
        assert sh.teach(brain, ONE, SEED).state == "SOLVED"
    finally:
        brain.close()


@pytest.mark.parametrize("passes, state", [(99, "OPEN"), (0, "SOLVED")])
def test_a_second_call_in_the_same_process_after_an_error_writes_nothing(
    brain, monkeypatch, passes, state
):
    where = "before the exam" if passes else "before the save"
    with monkeypatch.context() as m, pytest.raises(MemoryError):
        _exams(m, {ONE: passes})
        _stop(m, where, ONE, how=MemoryError)
        sh.teach(brain, ONE, SEED)
    rows = len(list(brain.grower.ledger.events()))
    with pytest.raises(LedgerError, match="SHARED_HELD"):
        sh.teach(brain, ONE, SEED)
    assert len(list(brain.grower.ledger.events())) == rows
    assert brain.grower.ledger.ledger(ONE).state == state


def test_beside_a_solved_filler_problem_the_next_one_is_refused_with_nothing_written(
    brain, monkeypatch
):
    """Reviewer D: the pose would refuse too, but that ends the problem "brain lost"."""
    _exams(monkeypatch, {ONE: 4, TWO: 0})
    assert sh.teach(brain, ONE, SEED).state == "SOLVED"
    ledger, pid = brain.grower.ledger, "i.S1C0.f16"
    with monkeypatch.context() as m:  # a home without the mark, once BETA has a value
        m.setattr(gl.Ledger, "flat_rule", lambda self: None)
        m.setattr(gl.Ledger, "budget_for", lambda *a, **k: 135)
        ledger.open_problem(pid, 4)
        ledger.record_attempt(pid, True)
        ledger.set_state(pid, "SOLVED")
    rows = len(list(ledger.events()))
    with pytest.raises(LedgerError, match="HELD_FILLERS"):
        sh.teach(brain, TWO, SEED)
    assert len(list(ledger.events())) == rows and TWO not in ledger.problem_ids()


def test_an_unreadable_note_is_no_note(brain, monkeypatch):
    brain = _stopped(brain, monkeypatch, "mid lessons", 3)
    try:
        with open(sh._reach_path(brain.grower.ledger, ONE), "w", encoding="ascii"):
            pass
        _exams(monkeypatch, {ONE: 0})
        assert sh.teach(brain, ONE, SEED).state == "SOLVED"
    finally:
        brain.close()


def test_a_problem_refused_before_its_first_pose_still_has_a_result(brain, monkeypatch):
    monkeypatch.setattr(sh, "pose", lambda *a, **k: (_ for _ in ()).throw(LedgerError("no pose")))
    assert sh.teach(brain, ONE, SEED).state == "UNSOLVED"
    assert sh.outcome(brain, ONE)["result"] == "brain lost"


@pytest.mark.parametrize(
    "error, cause",
    [
        (ValueError("a fault"), "crash"),
        (OSError(errno.EIO, "a bad read"), "crash"),
        (OSError(errno.ENOSPC, "disk full"), "machine fault"),
        (OSError(errno.EDQUOT, "quota used"), "machine fault"),
        (OSError(errno.ENOMEM, "no memory"), "machine fault"),
        (MemoryError("no memory"), "machine fault"),
        (KeyboardInterrupt(), "stopped"),
        (SystemExit(1), "stopped"),
    ],
)
def test_which_errors_are_a_crash(brain, monkeypatch, error, cause):
    with monkeypatch.context() as m, pytest.raises(type(error)) as raised:
        m.setattr(sh, "pose", lambda *a, **k: (_ for _ in ()).throw(error))
        sh.teach(brain, ONE, SEED)
    assert raised.value is error
    error.__traceback__ = None  # the error outlives the test: its frames would keep the brain
    brain = _restarted(brain)
    try:
        with monkeypatch.context() as m:
            _exams(m, {ONE: 0})
            sh.teach(brain, ONE, SEED)
        assert sh.outcome(brain, ONE)["restarts"] == [cause]
    finally:
        brain.close()


def test_a_crash_row_that_cannot_be_written_hides_no_error(brain, monkeypatch):
    def no_row(self, row, real=gl.Ledger.record_event):
        if row["kind"] == sh.FAULT_KIND:
            raise OSError("no row")
        real(self, row)

    monkeypatch.setattr(gl.Ledger, "record_event", no_row)
    monkeypatch.setattr(sh, "pose", lambda *a, **k: 1 / 0)
    with pytest.raises(ZeroDivisionError):
        sh.teach(brain, ONE, SEED)


def test_a_refusal_ends_the_problem_by_name_at_once(brain, monkeypatch):
    brain = _stopped(brain, monkeypatch)
    try:
        with monkeypatch.context() as m:
            m.setattr(
                sh, "pose", lambda *a, **k: (_ for _ in ()).throw(LedgerError("half a batch"))
            )
            assert sh.teach(brain, ONE, SEED).state == "UNSOLVED"
        assert sh.outcome(brain, ONE)["result"] == "brain lost"
        taught = brain._g9_actors[ONE].teaches
        assert sh.teach(brain, ONE, SEED).state == "UNSOLVED"
        assert brain._g9_actors[ONE].teaches == taught
    finally:
        brain.close()


def test_beside_a_solved_problem_refused_at_the_restart_a_new_one_is_refused_not_crashed(
    brain, monkeypatch
):
    """Reviewer D: ONE has no reader then. `pose` says so by name; it was a KeyError, so a crash."""
    from test_g9_posed_actor import _tamper_behaviour
    from test_r2_replay_hydration import _close_for_restart

    _solve_first(brain, monkeypatch)
    _close_for_restart(brain)
    _tamper_behaviour(ONE)
    brain = gc.make(SEED)
    try:
        assert list(brain._g9_refused) == [ONE] and ONE not in brain._g9_actors
        assert sh.teach(brain, TWO, SEED).state == "UNSOLVED"
        got = sh.outcome(brain, TWO)
        assert (got["result"], got["restarts"]) == ("brain lost", [])
    finally:
        brain.close()


def test_a_problem_with_a_batch_lost_to_a_stop_never_reads_as_its_whole_allowance(
    small, monkeypatch
):
    monkeypatch.setattr(tp, "GS_ATTEMPTS", 6)
    *_, outcome = _run_all(monkeypatch, {ONE: 9, TWO: 99}, "after a batch", TWO)
    assert outcome[TWO]["result"] == "not solved, 9 of its units lost to stops"


def test_a_killed_program_leaves_no_row_and_is_no_crash(brain, monkeypatch):
    from test_r2_replay_hydration import _close_for_restart

    _close_for_restart(brain)
    code = """if True:
        import os, signal
        import pytest
        import test_g3_shared_home as t
        m = pytest.MonkeyPatch()
        t._small(m)
        def die(self):
            os.kill(os.getpid(), getattr(signal, "SIGKILL", signal.SIGTERM))
        m.setattr(t.gl.CanonicalGrowthAdapter, "exam", die)
        t.sh.teach(t.gc.make(t.SEED), t.ONE, t.SEED)
    """
    paths = [os.path.dirname(__file__), *sys.path]
    env = {**os.environ, "PYTHONPATH": os.pathsep.join(p for p in paths if p)}
    done = subprocess.run([sys.executable, "-c", code], env=env, capture_output=True, text=True)
    brain = gc.make(SEED)
    try:
        ledger = brain.grower.ledger
        assert done.returncode != 0 and brain._g9_actors[ONE].teaches == 8, done.stderr[-2000:]
        assert not [r for r in ledger.events() if r.get("kind") == sh.FAULT_KIND]
        _exams(monkeypatch, {ONE: 0})
        sh.teach(brain, ONE, SEED)
        assert sh.outcome(brain, ONE)["restarts"] == ["stopped"]
    finally:
        brain.close()


def _elsewhere(monkeypatch, **changed):
    real = gc.code_identity()
    monkeypatch.setattr(gc, "code_identity", lambda: {**real, **changed})


def test_other_code_or_a_machine_that_answers_differently_is_refused(brain, monkeypatch):
    brain = _stopped(brain, monkeypatch)
    try:
        rows, taught = len(list(brain.grower.ledger.events())), brain._g9_actors[ONE].teaches
        with monkeypatch.context() as m:
            _elsewhere(m, platform="another python")
            with pytest.raises(LedgerError, match="SHARED_CODE"):
                sh.teach(brain, ONE, SEED)
        with monkeypatch.context() as m:
            m.setattr(sh, "_machine_check", lambda *a: "another answer")
            with pytest.raises(LedgerError, match="SHARED_MACHINE"):
                sh.teach(brain, ONE, SEED)
        assert len(list(brain.grower.ledger.events())) == rows
        assert brain._g9_actors[ONE].teaches == taught
    finally:
        brain.close()


def test_the_machine_check_reads_the_arithmetic_and_touches_nothing(brain, monkeypatch):
    sh.pose(brain, ONE, SEED)
    before = brain._g9_actors[ONE].state_dict()
    first = sh._machine_check(brain, ONE, SEED)
    assert sh._machine_check(brain, ONE, SEED) == first
    assert brain._g9_actors[ONE].state_dict() == before
    real = cells.pool_features

    def one_spike_off(*a, **k):
        out = real(*a, **k).copy()
        out[0] = 1.0 - out[0]
        return out

    monkeypatch.setattr(cells, "pool_features", one_spike_off)
    assert sh._machine_check(brain, ONE, SEED) != first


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
