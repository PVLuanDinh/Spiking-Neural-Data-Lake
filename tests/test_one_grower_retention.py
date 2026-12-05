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
        epochs=epochs,
        n_codes=GROWN.n_teach_codes(SEED),
        resolve_problem=lambda pid: pid == GROWN.id,
    )
    return g, first, arm


def _rows(ledger, kind):
    return [r for r in ledger.events() if r.get("kind") == kind]


def test_teaching_a_grown_problem_on_the_learner_that_solved_another_fires_the_binding_read(
    tmp_path,
):
    """The break is not planted by hand: teaching c1d moves the frozen code's shared output weights,
    and the solved problem's items are lost. The read fires at the first grow step, the WHOLE
    learned state goes back to the batch boundary, and the batch comes out."""
    g, first, arm = _solved_then_grown(tmp_path)
    with pytest.raises(grower.TaughtRefused, match="taught retention.*held items lost"):
        g.run(GROWN.id)
    ledger = g.ledger
    assert all(first.held_read())  # the solved problem reads as at the pose again
    assert arm.segment == ()  # the batch admitted since the boundary is out
    (row,) = _rows(ledger, grower.REFUSAL_KIND)
    born = [r["unit_id"] for r in ledger.units()]
    assert len(born) == 9 and row["unit_ids"] == born
    assert row["rolled_back"] and row["teaching_undone"] and row["epochs"] == 20
    assert row["lost"][HELD.id]  # which items, by position, never a net count
    assert sorted(r["unit_id"] for r in _rows(ledger, "unit_retire")) == born
    kinds = [r["kind"] for r in ledger.events() if r["kind"] in ("unit_retire", row["kind"])]
    assert kinds[0] == grower.REFUSAL_KIND  # the refusal row first
    assert g._taught_mismatch(GROWN.id, arm.segment) is None  # ledger and learner agree
    # the undone attempt wrote no attempt row: a reader counting epochs must read the refusal row
    assert ledger.ledger(GROWN.id).attempts == 0 and arm.epochs_taught == 20
    with pytest.raises(grower.TaughtRefused, match="refused by guard 2"):
        g.run(GROWN.id)  # the problem takes no further batch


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


def _pose(g, learner, held):
    return g.pose_arm(
        learner,
        "p",
        _source(),
        unit_arm="BATCH9",
        k=8,
        admission=_admission(),
        held=held,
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
        return [{k: v for k, v in r.items() if k not in ("t", "held")} for r in g.ledger.events()]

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


def test_one_item_lost_and_one_gained_is_a_loss(tmp_path):
    items = [True, False]

    def swap():
        items[:] = [False, True]

    g = _grower(tmp_path)
    _pose(g, _Restorable(items, swap), {"old": lambda: tuple(items)})
    with pytest.raises(grower.TaughtRefused, match=r"held items lost 'old' \[0\]"):
        g.run("p")
    assert items == [True, False]
    assert _rows(g.ledger, grower.REFUSAL_KIND)[0]["rolled_back"]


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
