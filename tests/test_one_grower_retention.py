"""The binding retention read (one-grower-t6-fold-1205.md section 18, decided lines 2, 4, 5, 6): a
problem the frozen code solves (i.S0C0), then c1d grown on the SAME learner, the held problem read
item by item at each grow step. Throwaway lakes; dev seed 9000 is a fixture only."""

import pytest

from snn_data_lake.growth import grower
from snn_data_lake.growth import growth_loop as gl
from snn_data_lake.growth.grower import Grower
from snn_data_lake.growth.grown_code import GrownUnit, admit_rows
from snn_data_lake.growth.placement import DENSITY_FIXTURE_PER_MM2
from snn_data_lake.instruments import growth_campaign as gc
from snn_data_lake.readout import taught_problems as tp

SEED, HELD, GROWN = 9000, tp.PROBLEMS["i.S0C0"], tp.PROBLEMS["c1d"]


def _admission():
    return gl.make_admission(
        site=(0.5 / 14, 1.5 / 4),
        centre_um=(0.0, 0.0),
        density_per_mm2=DENSITY_FIXTURE_PER_MM2,
        seed=SEED,
    )


def _grower(tmp_path):
    return Grower.over_ledger(
        gl.Ledger(tmp_path / "l.bin", gl.BudgetValues(first=tp.FIRST_BUDGET, beta=None))
    )


def _solved_then_grown(tmp_path, arm_class=gc.ArmLearner, epochs=20):
    """The fixture: the frozen code solves i.S0C0, then a c1d arm is posed on the same learner with
    the solved problem named as held."""
    learner = tp.canonical_incumbent(SEED)
    first = gc.ArmLearner(learner, HELD, SEED)
    assert first.attempt(400) and all(first.held_read())  # solved, every taught item right
    arm = arm_class(learner, GROWN, SEED)
    g = _grower(tmp_path)
    g.pose_arm(
        arm,
        GROWN.id,
        gc.targeted_source(arm, train={**gc.TRAIN, "epochs": 2}, k=1),
        unit_arm="BATCH9",
        k=8,
        admission=_admission(),
        held={HELD.id: first.held_read},
        report=arm.commit_report,
        epochs=epochs,
        n_codes=GROWN.n_teach_codes(SEED),
        resolve_problem=lambda pid: pid == GROWN.id,
    )
    return g, first, arm


def _rows(ledger, kind):
    return [r for r in ledger.events() if r.get("kind") == kind]


def test_teaching_a_grown_problem_on_the_learner_that_solved_another_is_refused_at_every_commit(
    tmp_path,
):
    """The break is not planted by hand: teaching c1d moves the frozen code's shared output weights
    and the solved problem's items are lost. Section 22: each batch and its teaching is a TRIAL; the
    commit read refuses it, the WHOLE learned state goes back to the last commit, the trial's units
    are retired, and the problem stays open. Amendment (i): two refused trials in a row end the run
    "blocked by retention" (five trials and 45 units under the old stop rule), not closed."""
    g, first, arm = _solved_then_grown(tmp_path)
    assert (
        g.run(GROWN.id).state == "UNSOLVED"
    )  # no raise: a refused commit is an ordinary failed trial
    ledger = g.ledger
    assert all(first.held_read())  # the solved problem reads as at the pose
    assert arm.segment == ()  # every trial's batch is out
    trials = _rows(ledger, grower.TRIAL_KIND)
    born = [r["unit_id"] for r in ledger.units()]
    assert len(trials) == 2 and len(born) == 18  # two batches of nine, then the early stop
    assert [u for row in trials for u in row["unit_ids"]] == born
    assert all(row["teaching_undone"] and row["epochs"] == 20 for row in trials)
    assert all(row["reason"].startswith("retention") and row["lost"][HELD.id] for row in trials)
    assert sorted(r["unit_id"] for r in _rows(ledger, "unit_retire")) == born
    assert (
        not _rows(ledger, grower.REFUSAL_KIND) and g.taught_closed(GROWN.id) is None
    )  # still open
    assert g._taught_mismatch(GROWN.id, arm.segment) is None  # ledger and learner agree
    # no attempt row for a discarded trial: a reader counting epochs must read the trial rows
    rec = ledger.ledger(GROWN.id)
    assert rec.attempts == 0 and rec.spend_units == 18 and arm.epochs_taught == 40
    assert g.blocked_by_retention(GROWN.id)
    (row,) = _rows(ledger, grower.BLOCKED_KIND)
    assert row["disposition"] == "blocked by retention" and row["refused_trials"] == 2
    assert row["budget_unspent"] == tp.FIRST_BUDGET - 18


def test_nine_fresh_units_in_the_port_move_no_held_item(tmp_path):
    """New outputs are zero, so the read straight after an admit passes; and the port's problem id
    selects nothing at read time: c1d's units drive while the held problem's items are read."""
    g, first, arm = _solved_then_grown(tmp_path)
    before = first.held_read()
    arm._install(gc.targeted_source(arm, train={**gc.TRAIN, "epochs": 2}, k=1)(9)[0])
    assert first.held_read() == before and g._retention_loss(GROWN.id) is None


class _Scripted:
    """CAPACITY, never solves; `flip` is called at each attempt (the planted break)."""

    def __init__(self, flip=lambda: None):
        self.segment, self.flip = (), flip

    def diagnose(self):
        return "CAPACITY"

    def admit(self, units, labels, ticket):
        self.segment = admit_rows(self.segment, units, labels, ticket)

    def attempt(self, epochs):
        self.flip()
        return False


class _Restorable(_Scripted):
    def __init__(self, items, flip, undo=True):
        super().__init__(flip)
        self.items, self.undo = items, undo

    def snapshot(self):
        return (self.segment, list(self.items))

    def restore(self, state):
        self.segment = state[0]
        if self.undo:
            self.items[:] = state[1]


def _source():
    ids = iter(range(10**6))
    return lambda n: [
        GrownUnit(next(ids), (0.25, 0.5), 1.0, 12, -1 if i == n - 1 else 1, (0.0,))
        for i in range(n)
    ]


def _pose(g, learner, held, report=lambda: {"right": 0}):
    return g.pose_arm(
        learner,
        "p",
        _source(),
        unit_arm="BATCH9",
        k=8,
        admission=_admission(),
        held=held,
        report=report if held else None,
        a_max=1,
        resolve_problem=lambda pid: pid == "p",
    )


def test_a_harmless_run_passes_and_writes_the_same_rows_as_a_run_with_no_held_problem(tmp_path):
    def run(name, held):
        g = Grower.over_ledger(
            gl.Ledger(tmp_path / name, gl.BudgetValues(first=tp.FIRST_BUDGET, beta=None))
        )
        _pose(g, _Scripted(), held)
        g.run("p")
        return [
            {k: v for k, v in r.items() if k not in ("t", "held")}
            for r in g.ledger.events()
            if r.get("kind") != grower.COMMIT_KIND  # the commit rows are the only added rows
        ]

    assert run("a.bin", {"old": lambda: (True, False, True)}) == run("b.bin", None)


def test_the_baseline_lives_in_the_pose_row_and_a_lower_re_pose_is_refused(tmp_path):
    """A (2026-12-05): a baseline retaken after a restart would accept a loss silently."""
    items = [True, False, True]
    g = _grower(tmp_path)
    _pose(g, _Scripted(), {"old": lambda: tuple(items)})
    (row,) = _rows(g.ledger, grower.POSE_KIND)
    assert row["held"] == {"old": [True, False, True]}
    fresh = Grower.over_ledger(g.ledger)  # a restart: the grower's memory is gone
    with pytest.raises(grower.AdmissionRefused, match="names the same held problems"):
        _pose(fresh, _Scripted(), None)
    items[0] = False
    with pytest.raises(grower.TaughtRefused, match="reads lower than the baseline recorded"):
        _pose(fresh, _Scripted(), {"old": lambda: tuple(items)})
    items[:] = [True, True, True]  # a gain is not a loss; the RECORDED baseline stays in force
    _pose(fresh, _Scripted(), {"old": lambda: tuple(items)})
    assert fresh._held["p"]["baseline"] == {"old": (True, False, True)}
    assert len(_rows(g.ledger, grower.POSE_KIND)) == 1


def test_one_item_lost_and_one_gained_is_a_loss_and_the_trial_is_discarded(tmp_path):
    items = [True, False]

    def swap():
        items[:] = [False, True]

    g = _grower(tmp_path)
    _pose(g, _Restorable(items, swap), {"old": lambda: tuple(items)})
    assert g.run("p").state == "UNSOLVED"
    assert items == [True, False]  # restored after every trial
    trials = _rows(g.ledger, grower.TRIAL_KIND)
    assert len(trials) == 2 and all(row["lost"] == {"old": [0]} for row in trials)
    kinds = [
        r["kind"] for r in g.ledger.events() if r["kind"] in (grower.TRIAL_KIND, "unit_retire")
    ]
    assert kinds[0] == grower.TRIAL_KIND  # the trial row first, then its retire rows
    assert g.taught_closed("p") is None and g.blocked_by_retention("p")


def test_a_commit_has_no_progress_gate_and_its_row_carries_the_report_only_reads(tmp_path):
    """A+B 17:11Z: commit = zero held items lost (+ guard 2). The new problem's reads ride on the
    commit row and gate nothing: a trial that learned nothing is still committed."""
    items = [True]
    g = _grower(tmp_path)
    learner = _Restorable(items, lambda: None)
    report = {"right": 3, "stable_run": 0, "margin": -0.5}
    _pose(g, learner, {"old": lambda: tuple(items)}, report=lambda: report)
    assert g.run("p").state == "UNSOLVED"
    commits = _rows(g.ledger, grower.COMMIT_KIND)
    assert not _rows(g.ledger, grower.TRIAL_KIND) and not g.blocked_by_retention("p")
    assert len(learner.segment) == 45 and g.ledger.ledger("p").attempts == len(commits) >= 5
    assert all(row["report"] == report and row["solved"] is False for row in commits)
    assert [u for row in commits for u in row["unit_ids"]] == [u.unit_id for u in learner.segment]


def test_the_arms_commit_report_reads_count_stable_run_and_margin():
    arm = gc.ArmLearner(tp.canonical_incumbent(SEED), HELD, SEED)
    assert arm.commit_report()["stable_run"] == 0
    assert arm.attempt(400)
    out = arm.commit_report()
    assert out["right"] == 8 and out["stable_run"] == tp.STABLE and out["margin"] > 0


def test_held_needs_a_report_read(tmp_path):
    with pytest.raises(grower.AdmissionRefused, match="needs report="):
        _grower(tmp_path).pose_arm(
            _Scripted(),
            "p",
            _source(),
            unit_arm="BATCH9",
            k=8,
            admission=_admission(),
            held={"old": lambda: (True,)},
            resolve_problem=lambda pid: pid == "p",
        )


@pytest.mark.parametrize("learner", ["no restore", "restore does not bring the items back"])
def test_a_loss_that_cannot_be_fully_undone_holds_and_voids_the_home(tmp_path, learner):
    """'Rolled back' is said only for a full-state restore SEEN to bring the held read back."""
    items = [True]
    flip = lambda: items.__setitem__(0, False)  # noqa: E731
    built = _Scripted(flip) if learner == "no restore" else _Restorable(items, flip, undo=False)
    g = _grower(tmp_path)
    _pose(g, built, {"old": lambda: tuple(items)})
    with pytest.raises(grower.TaughtRefused, match="taught retention"):
        g.run("p")
    (row,) = _rows(g.ledger, grower.REFUSAL_KIND)
    assert not row["rolled_back"] and not row["teaching_undone"]
    assert not _rows(g.ledger, "unit_retire")  # no false retire row
    assert "VOID home" in g.taught_closed("another problem")
    with pytest.raises(grower.TaughtRefused, match="VOID home"):  # also after a restart
        _pose(Grower.over_ledger(g.ledger), _Scripted(), None)


def test_a_new_arm_refuses_a_port_that_holds_another_problems_units():
    """Decided line 2: the port holds one problem's segment; a second arm would drop the first's."""
    learner = tp.canonical_incumbent(SEED)
    arm = gc.ArmLearner(learner, GROWN, SEED)
    units, _ = gc.targeted_source(arm, train={**gc.TRAIN, "epochs": 2}, k=1)(9)
    arm._install(units)
    with pytest.raises(ValueError, match="holds problem 'c1d'.*9 unit"):
        gc.ArmLearner(learner, tp.PROBLEMS["ii.xor"], SEED)
    assert len(arm.segment) == 9  # nothing was dropped by the refused arm
    arm._install(())
    gc.ArmLearner(learner, tp.PROBLEMS["ii.xor"], SEED)  # an EMPTY port of another problem is free


class _Solving(_Restorable):
    """Reports a SOLVE at every attempt while its teaching flips a held item."""

    def attempt(self, epochs):
        self.flip()
        return True


def test_a_trial_that_solved_but_lost_a_held_item_is_never_saved_or_recorded_as_solved(tmp_path):
    """A+B 17:17Z 1(a) and 1(c): nothing of the learner is saved between an admit and its commit;
    the save-on-solve and the attempt row are written only after a commit, so a refused trial that
    'solved' leaves no attempt row, no sleep_save row, no sink call and an open problem."""
    items, told = [True], []
    g = _grower(tmp_path)
    learner = _Solving(items, lambda: items.__setitem__(0, False))
    g.pose_arm(
        learner,
        "p",
        _source(),
        unit_arm="BATCH9",
        k=8,
        admission=_admission(),
        held={"old": lambda: tuple(items)},
        report=lambda: {"right": 1},
        solved_sink=told.append,
        resolve_problem=lambda pid: pid == "p",
    )
    rec = g.run("p")
    assert rec.state == "UNSOLVED" and rec.attempts == 0 and not told
    assert not _rows(g.ledger, "sleep_save") and not _rows(g.ledger, grower.COMMIT_KIND)
    assert not [r for r in g.ledger.rows() if r.get("op") == "attempt"]
    assert len(_rows(g.ledger, grower.TRIAL_KIND)) == 2 and items == [True]
    assert g.blocked_by_retention("p")


def test_a_held_problem_is_not_readable_while_a_trial_is_open_and_blocked_is_end_of_run(tmp_path):
    """A+B 17:17Z 1(b) and 4: between an admit and its commit only the guard's own reads may read a
    held problem; `blocked_by_retention` is the end-of-run disposition, False mid-run."""
    items, seen = [True, False], []
    g = _grower(tmp_path)

    def teach():
        with pytest.raises(grower.TaughtRefused, match="read while a trial is open"):
            g.read_held("p", "old")
        seen.append(g.blocked_by_retention("p"))
        items[:] = [False, True]

    _pose(g, _Restorable(items, teach), {"old": lambda: tuple(items)})
    assert g.read_held("p", "old") == (True, False)  # at the pose: the first commit
    assert g.run("p").state == "UNSOLVED"
    assert len(seen) == 2 and not any(seen)  # refused trials behind it, the run not ended
    assert g.blocked_by_retention("p")
    assert g.read_held("p", "old") == (True, False)  # closed again after the last refusal


class _Crash(Exception):
    pass


def _crashed_mid_trial(tmp_path):
    """Nine births in the ledger, then a crash inside the trial's teaching: no commit, no trial."""
    items = [True]

    def crash():
        raise _Crash

    g = _grower(tmp_path)
    learner = _Restorable(items, crash)
    _pose(g, learner, {"old": lambda: tuple(items)})
    with pytest.raises(_Crash):
        g.run("p")
    assert len(g.ledger.units()) == 9 and not _rows(g.ledger, grower.TRIAL_KIND)
    return g, learner, items


def test_an_unfinished_trial_is_retired_at_the_next_pose(tmp_path):
    """A+B 17:17Z 2(a). A learner still holding the trial's units is refused with no row written."""
    g, learner, items = _crashed_mid_trial(tmp_path)
    born = [r["unit_id"] for r in g.ledger.units()]
    fresh = Grower.over_ledger(g.ledger)
    with pytest.raises(grower.TaughtRefused, match="restore the last committed state first"):
        _pose(fresh, learner, {"old": lambda: tuple(items)})
    assert not _rows(g.ledger, grower.TRIAL_KIND) and not _rows(g.ledger, "unit_retire")
    _pose(fresh, _Restorable(items, lambda: None), {"old": lambda: tuple(items)})
    (trial,) = _rows(g.ledger, grower.TRIAL_KIND)
    assert trial["unit_ids"] == born and trial["reason"].startswith("unfinished trial")
    assert [r["unit_id"] for r in _rows(g.ledger, "unit_retire")] == born
    again = Grower.over_ledger(g.ledger)  # a second restart writes nothing more
    _pose(again, _Restorable(items, lambda: None), {"old": lambda: tuple(items)})
    assert len(_rows(g.ledger, grower.TRIAL_KIND)) == 1
    assert len(_rows(g.ledger, "unit_retire")) == 9
    # B 17:26Z: a crash-rule trial row and a pause are not "blocked by retention"
    assert again.run("p").state == "UNSOLVED" and not again.blocked_by_retention("p")
    assert not _rows(g.ledger, grower.BLOCKED_KIND)


def test_a_refused_trial_cut_short_before_its_retire_rows_is_finished_at_the_next_pose(
    tmp_path, monkeypatch
):
    """A+B 17:17Z 2(b): a crash between the taught_trial_refused row and its retire rows."""
    items = [True]
    g = _grower(tmp_path)
    _pose(
        g,
        _Restorable(items, lambda: items.__setitem__(0, False)),
        {"old": lambda: tuple(items)},
    )
    write, n = g.ledger.record_event, []

    def cut(row):
        if row.get("kind") == "unit_retire":
            n.append(row)
            if len(n) == 4:  # three of the nine retire rows made it
                raise _Crash
        write(row)

    monkeypatch.setattr(g.ledger, "record_event", cut)
    with pytest.raises(_Crash):
        g.run("p")
    monkeypatch.undo()
    born = [r["unit_id"] for r in g.ledger.units()]
    assert len(_rows(g.ledger, "unit_retire")) == 3 and len(born) == 9
    fresh = Grower.over_ledger(g.ledger)
    _pose(fresh, _Restorable(items, lambda: None), {"old": lambda: tuple(items)})
    assert sorted(r["unit_id"] for r in _rows(g.ledger, "unit_retire")) == born
    assert len(_rows(g.ledger, grower.TRIAL_KIND)) == 1  # the trial's own row, no second one


def _silent_arm():
    learner = tp.canonical_incumbent(SEED)
    first = gc.ArmLearner(learner, HELD, SEED)
    return first, gc.ArmLearner(learner, GROWN, SEED)


def _unit(uid, n_in, line=None, sign=1):
    """Crosses early on any text whose `line` spikes first; silent everywhere when line is None."""
    w = tuple(5.0 if k == line else 0.0 for k in range(n_in))
    return GrownUnit(uid, w, 1.0, 12, sign, (0.0,) * 9)


def test_the_admission_assertion_admits_nine_units_silent_on_every_held_text(tmp_path):
    """A+B pins: before any birth row; exactly nine passing units, the inhibitory one last; every
    candidate drawn is paid; the spend row carries draws, candidates and refused."""
    from snn_data_lake.growth.grown_code import latency
    from snn_data_lake.readout.interaction_learning import text_features

    first, arm = _silent_arm()
    n_in = arm.learner.n_in
    codes = [tuple(arm.learner.encode(text_features(t, n_in))) for t in first.texts]
    loud = min(range(n_in), key=lambda k: codes[0][k])  # a line early in a held text
    assert latency(_unit(0, n_in, loud), codes[0], arm.learner.tau) is not None
    ids = iter(range(10**6))

    def inner(count):  # every second candidate fires on a held text
        return [
            _unit(u, n_in, loud if u % 2 else None, -1 if i == count - 1 else 1)
            for i, u in ((i, next(ids)) for i in range(count))
        ], 7

    g = _grower(tmp_path)
    g.pose_arm(
        arm,
        GROWN.id,
        gc.silent_source(inner, arm, [first]),
        unit_arm="BATCH9",
        k=8,
        admission=_admission(),
        held=gc.held_reads([first]),
        report=arm.commit_report,
        epochs=1,
        n_codes=GROWN.n_teach_codes(SEED),
        resolve_problem=lambda pid: pid == GROWN.id,
    )
    loop = g.problems[GROWN.id]
    g.ledger.open_problem(GROWN.id, GROWN.n_teach_codes(SEED))
    assert loop._grow()
    born = [r["unit_id"] for r in g.ledger.units()]
    assert len(born) == 9 and all(u % 2 == 0 for u in born)  # no birth row for a refused candidate
    units = arm.segment
    assert [u.sign for u in sorted(units, key=lambda u: born.index(u.unit_id))][-1] == -1
    assert sum(u.sign < 0 for u in units) == 1
    assert all(latency(u, c, arm.learner.tau) is None for u in units for c in codes)
    (spend,) = [r for r in g.ledger.rows() if r.get("op") == "spend"]
    drawn = spend["candidates"]
    assert spend["units"] == 9 and spend["draws"] == drawn // 9 <= gc.SILENT_DRAWS
    assert spend["refused"] >= 9 and spend["evals"] == spend["draws"] * 7 + drawn * len(codes)
    by_sign = spend["excitatory"], spend["inhibitory"]
    assert sum(x["drawn"] for x in by_sign) == drawn
    assert sum(x["refused"] for x in by_sign) == spend["refused"]
    assert spend["inhibitory"]["drawn"] == spend["draws"]  # one inhibitory candidate per draw


def test_a_batch_the_assertion_cannot_fill_admits_nothing_pays_and_ends_source_exhausted(tmp_path):
    first, arm = _silent_arm()
    n_in = arm.learner.n_in
    from snn_data_lake.readout.interaction_learning import text_features

    code = tuple(arm.learner.encode(text_features(first.texts[0], n_in)))
    loud = min(range(n_in), key=lambda k: code[k])
    ids = iter(range(10**6))

    def inner(count):  # every candidate fires on a held text
        return [_unit(next(ids), n_in, loud, -1 if i == count - 1 else 1) for i in range(count)], 7

    g = _grower(tmp_path)
    g.pose_arm(
        arm,
        GROWN.id,
        gc.silent_source(inner, arm, [first]),
        unit_arm="BATCH9",
        k=8,
        admission=_admission(),
        held=gc.held_reads([first]),
        report=arm.commit_report,
        epochs=1,
        n_codes=GROWN.n_teach_codes(SEED),
        resolve_problem=lambda pid: pid == GROWN.id,
    )
    assert g.run(GROWN.id).state == "UNSOLVED"
    assert not g.ledger.units() and arm.segment == ()
    (spend,) = [r for r in g.ledger.rows() if r.get("op") == "spend"]
    assert spend["units"] == 0 and spend["draws"] == 4 and spend["candidates"] == 36
    assert spend["refused"] == 36 and spend["exhausted"] and spend["evals"] > 0
    (row,) = _rows(g.ledger, grower.DRY_KIND)
    assert row["disposition"] == "source exhausted" and row["candidates"] == 36
    assert row["short"] == ["excitatory", "inhibitory"]  # which slot ran short, by name
    assert row["excitatory"] == {"drawn": 32, "refused": 32}
    assert row["inhibitory"] == {"drawn": 4, "refused": 4}
    assert not g.blocked_by_retention(GROWN.id)  # its own name, not "blocked by retention"


def test_a_commit_between_refusals_puts_the_count_back_to_zero_and_the_blocked_row_has_one_reader(
    tmp_path,
):
    """Amendment (i) lines 1 and 3: refused, committed, refused, ... never two in a row, so the run
    spends its budget; it ends on a refused trial, so it still writes the one disposition row."""
    items, n = [True], [0]

    def teach():
        n[0] += 1
        if n[0] % 2:  # every odd attempt loses the held item
            items[0] = False

    g = _grower(tmp_path)
    _pose(g, _Restorable(items, teach), {"old": lambda: tuple(items)})
    assert g.run("p").state == "UNSOLVED"
    trials, commits = _rows(g.ledger, grower.TRIAL_KIND), _rows(g.ledger, grower.COMMIT_KIND)
    assert len(trials) == 3 and len(commits) == 2 and len(g.ledger.units()) == 45
    (row,) = _rows(g.ledger, grower.BLOCKED_KIND)
    assert row["refused_trials"] == 3 and row["budget_unspent"] == tp.FIRST_BUDGET - 45
    assert g.blocked_by_retention("p")


class _Separable(_Restorable):
    def diagnose(self):
        return "SEPARABLE"  # no growth: attempts only


def test_an_attempt_only_refused_trial_counts_toward_the_two(tmp_path):
    items = [True]
    g = _grower(tmp_path)
    g.pose_arm(
        _Separable(items, lambda: items.__setitem__(0, False)),
        "p",
        _source(),
        unit_arm="BATCH9",
        k=8,
        admission=_admission(),
        held={"old": lambda: tuple(items)},
        report=lambda: {"right": 0},
        a_max=3,
        resolve_problem=lambda pid: pid == "p",
    )
    assert g.run("p").state == "UNSOLVED"
    trials = _rows(g.ledger, grower.TRIAL_KIND)
    assert len(trials) == 2 and all(row["unit_ids"] == [] for row in trials)
    assert not g.ledger.units() and g.blocked_by_retention("p") and items == [True]


def test_a_re_pose_may_name_more_held_problems_and_never_fewer(tmp_path):
    """A's G1 (17:26Z): a paused problem posed again after another problem was solved in between
    names that problem too; its baseline is appended as a dated row, the first stays in force."""
    old, new = [True, False], [True, True, False]
    g = _grower(tmp_path)
    _pose(g, _Scripted(), {"old": lambda: tuple(old)})
    fresh = Grower.over_ledger(g.ledger)
    both = {"old": lambda: tuple(old), "new": lambda: tuple(new)}
    _pose(fresh, _Scripted(), both)
    (row,) = _rows(g.ledger, grower.HELD_ADDED_KIND)
    assert row["problem_id"] == "p" and row["held"] == {"new": [True, True, False]}
    assert fresh._held["p"]["baseline"] == {"old": (True, False), "new": (True, True, False)}
    again = Grower.over_ledger(g.ledger)
    with pytest.raises(
        grower.AdmissionRefused, match="never fewer"
    ):  # the first set is too few now
        _pose(again, _Scripted(), {"old": lambda: tuple(old)})
    new[0] = False
    with pytest.raises(grower.TaughtRefused, match="'new' reads lower than the baseline"):
        _pose(again, _Scripted(), both)
    new[0] = True
    _pose(again, _Scripted(), both)
    assert len(_rows(g.ledger, grower.HELD_ADDED_KIND)) == 1  # nothing appended twice
    assert len(_rows(g.ledger, grower.POSE_KIND)) == 1


def test_the_assertion_reads_every_item_of_every_held_problem_from_the_one_held_list():
    """A+B 17:38Z: `held=` and the assertion's texts come from one list of held arms. A candidate
    that fires only on a text of the SECOND held problem is refused; an inhibitory one too."""
    from snn_data_lake.growth.grown_code import latency
    from snn_data_lake.readout.interaction_learning import text_features

    learner = tp.canonical_incumbent(SEED)
    first = gc.ArmLearner(learner, HELD, SEED)
    second = gc.ArmLearner(learner, tp.PROBLEMS["ac1d"], SEED)
    arm = gc.ArmLearner(learner, GROWN, SEED)
    assert set(gc.held_reads([first, second])) == {HELD.id, "ac1d"}
    n_in = learner.n_in

    def codes(held):
        return [tuple(learner.encode(text_features(t, n_in))) for t in held.texts]

    line = next(  # a line early in one of the second problem's texts and late in every first text
        k
        for k in range(n_in)
        if any(c[k] == 0 for c in codes(second)) and all(c[k] > 12 for c in codes(first))
    )
    loud = _unit(0, n_in, line)
    assert all(latency(loud, c, learner.tau) is None for c in codes(first))
    assert any(latency(loud, c, learner.tau) is not None for c in codes(second))

    def inner(count):
        return [_unit(i, n_in, line, -1 if i == count - 1 else 1) for i in range(count)]

    units, _, report = gc.silent_source(inner, arm, [first, second], draws=1)(9)
    assert units == [] and report["refused"] == 9 and report["inhibitory"]["refused"] == 1
    units, _, report = gc.silent_source(inner, arm, [first], draws=1)(9)
    assert len(units) == 9 and report["refused"] == 0  # the first problem alone does not see it


def test_a_held_problems_loop_runs_only_through_the_grower(tmp_path):
    """B 17:38Z: the per-run count and the disposition row live in Grower.run; a held loop run
    directly (as the arm runner runs its loops today) is refused before it writes anything."""
    items = [True]
    g = _grower(tmp_path)
    loop = _pose(g, _Restorable(items, lambda: None), {"old": lambda: tuple(items)})
    with pytest.raises(grower.TaughtRefused, match="runs through Grower.run, never directly"):
        loop.run()
    assert not g.ledger.units() and not _rows(g.ledger, grower.COMMIT_KIND)
    assert _pose(Grower.over_ledger(tmp_path_ledger(tmp_path)), _Scripted(), None).run()  # no held


def tmp_path_ledger(tmp_path):
    return gl.Ledger(tmp_path / "plain.bin", gl.BudgetValues(first=tp.FIRST_BUDGET, beta=None))


def test_a_blocked_row_cut_short_is_written_at_the_next_pose_and_a_later_run_is_not_blocked(
    tmp_path, monkeypatch
):
    """A 17:38Z: a crash between the pause row and the disposition row must not let the problem
    slip back into beta's baseline. B 17:38Z: during a later run the old row no longer reads
    blocked."""
    items, seen = [True], []

    def teach():
        if g2 is not None:
            seen.append(g2.blocked_by_retention("p"))
        items[0] = False

    g2 = None
    g = _grower(tmp_path)
    _pose(g, _Restorable(items, teach), {"old": lambda: tuple(items)})
    write = g.ledger.record_event

    def cut(row):
        if row.get("kind") == grower.BLOCKED_KIND:
            raise _Crash
        write(row)

    monkeypatch.setattr(g.ledger, "record_event", cut)
    with pytest.raises(_Crash):
        g.run("p")
    monkeypatch.undo()
    assert not _rows(g.ledger, grower.BLOCKED_KIND) and g.ledger.ledger("p").state == "UNSOLVED"
    g2 = Grower.over_ledger(g.ledger)
    _pose(g2, _Restorable(items, teach), {"old": lambda: tuple(items)})
    (row,) = _rows(g.ledger, grower.BLOCKED_KIND)
    assert row["refused_trials"] == 2 and row["budget_unspent"] == tp.FIRST_BUDGET - 18
    assert row["written_at"].startswith("next pose") and g2.blocked_by_retention("p")
    again = Grower.over_ledger(g.ledger)  # a second restart writes no second row
    _pose(again, _Restorable(items, lambda: None), {"old": lambda: tuple(items)})
    assert len(_rows(g.ledger, grower.BLOCKED_KIND)) == 1
    g2.run("p")  # a later run (a retry under the same budget: one attempt)
    assert seen and not any(seen)  # mid-run the old disposition does not read blocked


def _held_run(tmp_path, cell, name):
    first, arm = _silent_arm()
    assert first.attempt(400)
    ledger = gl.Ledger(tmp_path / name, gl.BudgetValues(first=tp.FIRST_BUDGET, beta=None))
    out = gc.run_held_arm(cell, arm, ledger, [first], admission=_admission(), epochs=20)
    return out, ledger, first, arm


def test_the_held_runner_runs_cell_c1_through_the_grower_and_reports_the_disposition(tmp_path):
    """Plan blocking item 5: `held=` by construction, the loop through Grower.run, so the early stop
    writes its row. Dev seed 9000, a fixture: the same run as the natural fixture above."""
    out, ledger, first, arm = _held_run(tmp_path, "C1", "c1.bin")
    assert out["state"] == "UNSOLVED" and out["blocked_by_retention"]
    assert out["held_lost"] == {HELD.id: 0} and not out["source_exhausted"]
    (pose,) = _rows(ledger, grower.POSE_KIND)
    assert set(pose["held"]) == {HELD.id} and len(_rows(ledger, grower.BLOCKED_KIND)) == 1
    with pytest.raises(ValueError, match="SAME learner"):
        other = gc.ArmLearner(tp.canonical_incumbent(SEED), HELD, SEED)
        gc.run_held_arm("C1", arm, ledger, [other], admission=_admission())
    with pytest.raises(ValueError, match="unknown held cell"):
        gc.run_held_arm("T", arm, ledger, [first], admission=_admission())
    assert out["own_lines_switch"] is False and out["held_word_lines_in_window"] == 4
    for cell in ("F", "a", "b", "L"):  # B 17:50Z: not that cell without the readout switch
        with pytest.raises(ValueError, match="own-lines readout switch ON"):
            gc.run_held_arm(cell, arm, ledger, [first], admission=_admission())
    setattr(arm.learner, gc.OWN_LINES_ATTR, True)
    with pytest.raises(ValueError, match="own-lines readout switch OFF"):
        gc.run_held_arm("C1", arm, ledger, [first], admission=_admission())


def test_cell_a_trains_under_a_fixed_mask_on_the_silent_tie_lines_only():
    """A+B 17:50Z: the mask is the always-on silent tie lines, never a held word line; masked lines
    are zero from the first step and take no update (not zeroed after the training)."""
    from snn_data_lake.readout.interaction_learning import text_features

    first, arm = _silent_arm()
    n_in = arm.learner.n_in
    masked, early = gc.held_filler_lines(arm, [first]), gc.held_early_lines(arm, [first])
    words = {k for t in first.texts for k, x in enumerate(text_features(t, n_in)) if x}
    assert masked and masked == early - words and words <= early
    train = {**gc.TRAIN, "epochs": 2}
    units = gc.targeted_source(arm, train=train, k=1, masked=masked)(9)[0]
    plain = gc.targeted_source(arm, train=train, k=1)(9)[0]
    assert all(u.w_in[k] == 0.0 for u in units for k in masked)
    assert any(u.w_in[k] != 0.0 for u in plain for k in masked)  # the default source is unchanged
    after = [tuple(0.0 if k in masked else w for k, w in enumerate(u.w_in)) for u in plain]
    assert [u.w_in for u in units] != after  # trained under the mask, not zeroed afterwards
    assert any(u.w_in[k] != 0.0 for u in units for k in words)  # held word lines stay open


def test_cell_b_pushes_a_candidate_down_on_held_texts_without_reading_a_label():
    """A+B 17:50Z pins: the rule's own eta, held texts in the list's order after each epoch, labels
    never read, every negative pass counted in the search cost."""
    from snn_data_lake.growth.grown_code import GrownUnit, latency

    first, arm = _silent_arm()

    class _NoLabels:  # a held arm whose labels may not be touched
        learner, texts, problem = first.learner, first.texts, first.problem

        @property
        def labels(self):
            raise AssertionError("a negative never reads a held label")

    negatives = [code for _, code in gc._held_codes(arm, [_NoLabels()])]
    assert len(negatives) == len(first.texts)
    # items whose residual is zero (y == p): the trace rule itself moves nothing, the negatives do
    t, items = gc.TRAIN, [(ranks, y, y) for ranks, y, _ in arm.trace_items()]
    n_in = arm.learner.n_in

    def fires(row):
        unit = GrownUnit(0, row, t["threshold"], t["window"], 1, ())
        return sum(latency(unit, c, t["tau"]) is not None for c in negatives)

    w0 = [0.5] * n_in  # loud everywhere to start with
    args = (t["threshold"], t["window"], t["tau"], items, t["eta"], 40)
    plain = gl.trace_train(w0, *args, seed=1)
    pushed = gl.trace_train(w0, *args, seed=1, negatives=negatives)
    assert plain == tuple(w0) and fires(plain) == len(negatives) and fires(pushed) == 0
    assert gl.trace_train(w0, *args, seed=1, negatives=()) == plain
    train = {**t, "epochs": 2}
    cost = gc.targeted_source(arm, train=train, k=1)(9)[1]
    with_neg = gc.targeted_source(arm, train=train, k=1, negatives=negatives)(9)[1]
    assert with_neg - cost == 9 * 2 * len(negatives)
