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
    are retired, and the problem stays open for its next batch until its budget is spent. The run
    ends "blocked by retention", not closed."""
    g, first, arm = _solved_then_grown(tmp_path)
    assert (
        g.run(GROWN.id).state == "UNSOLVED"
    )  # no raise: a refused commit is an ordinary failed trial
    ledger = g.ledger
    assert all(first.held_read())  # the solved problem reads as at the pose
    assert arm.segment == ()  # every trial's batch is out
    trials = _rows(ledger, grower.TRIAL_KIND)
    born = [r["unit_id"] for r in ledger.units()]
    assert len(trials) == 5 and len(born) == 45  # five batches of nine inside the first budget (52)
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
    assert rec.attempts == 0 and rec.spend_units == 45 and arm.epochs_taught == 100
    assert g.blocked_by_retention(GROWN.id)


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
    assert len(trials) == 5 and all(row["lost"] == {"old": [0]} for row in trials)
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
