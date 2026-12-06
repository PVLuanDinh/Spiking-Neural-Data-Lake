"""A+B 2026-12-06 00:39Z: the held baseline is the per-item read written at the solve (the solve
snapshot), not a read taken later at the next pose. Fixtures only (dev seed 9000)."""

import pytest

from snn_data_lake.growth import grower
from snn_data_lake.growth import growth_loop as gl
from snn_data_lake.growth.grower import Grower, TaughtRefused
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


def _ledger(path):
    return gl.Ledger(path, gl.BudgetValues(first=tp.FIRST_BUDGET, beta=None))


def _rows(ledger, kind, pid=None):
    return [
        r
        for r in ledger.events()
        if r.get("kind") == kind and (pid is None or r.get("problem_id") == pid)
    ]


def _solved_on_the_loop(tmp_path):
    """Problem 1 solved THROUGH the loop (run_arm), so its solve writes the snapshot."""
    learner = tp.canonical_incumbent(SEED)
    first = gc.ArmLearner(learner, HELD, SEED)
    path = tmp_path / "l.bin"
    out = gc.run_arm("TARGETED", first, _ledger(path), admission=_admission(), epochs=400)
    assert out["solved"]
    return learner, first, path


def _pose_second(learner, first, path):
    arm = gc.ArmLearner(learner, GROWN, SEED)
    g = Grower.over_ledger(_ledger(path))
    g.pose_arm(
        arm,
        GROWN.id,
        gc.targeted_source(arm, train={**gc.TRAIN, "epochs": 2}, k=1),
        unit_arm="BATCH9",
        k=8,
        admission=_admission(),
        held=gc.held_reads([first], silent=False),
        report=arm.commit_report,
        epochs=20,
        n_codes=GROWN.n_teach_codes(SEED),
        resolve_problem=lambda pid: pid == GROWN.id,
    )
    return g


def _flip_one_held_item(first):
    """The planted weight-moving step after the solve: teach one held text a wrong answer until it
    reads wrong (a teach between run_arm(problem 1) and pose_arm(problem 2))."""
    text, label = first.texts[0], first.labels[0]
    wrong = next(r for r in first.learner.responses if r != label)
    for _ in range(400):
        first.learner.learn_turn(text, None, feedback=wrong)
        if not first.held_read()[0]:
            return
    raise AssertionError("the planted teach did not flip the held item")


def test_the_solve_writes_one_snapshot_with_the_reader_and_the_learners_digest(tmp_path):
    learner, first, path = _solved_on_the_loop(tmp_path)
    ledger = _ledger(path)
    (snap,) = _rows(ledger, grower.SOLVE_SNAPSHOT_KIND)
    assert snap["problem_id"] == HELD.id and snap["reader"] == grower.SOLVE_SNAPSHOT_READER
    # nothing moved the learner since the solve: its digest is the snapshot's
    assert snap["digest"] == first.held_digest()
    assert snap["items"] == list(first.held_read())
    # the snapshot is written before the attempt row that makes the problem SOLVED
    kinds = [r.get("kind") for r in ledger.events()]
    assert kinds.index(grower.SOLVE_SNAPSHOT_KIND) < len(kinds) - 1


def test_the_snapshot_is_the_baseline_and_the_pose_row_says_so(tmp_path):
    learner, first, path = _solved_on_the_loop(tmp_path)
    g = _pose_second(learner, first, path)
    (pose,) = _rows(g.ledger, grower.POSE_KIND, GROWN.id)
    (snap,) = _rows(g.ledger, grower.SOLVE_SNAPSHOT_KIND)
    assert pose["held"][HELD.id] == snap["items"]
    assert pose["held_baseline_source"] == {HELD.id: "solve snapshot"}


def test_a_teach_between_the_solve_and_the_next_pose_that_flips_a_held_item_is_refused(tmp_path):
    learner, first, path = _solved_on_the_loop(tmp_path)
    _flip_one_held_item(first)
    with pytest.raises(TaughtRefused, match=rf"{HELD.id!r} lost items \[0"):
        _pose_second(learner, first, path)
    assert not _rows(_ledger(path), grower.POSE_KIND, GROWN.id)  # refused before the pose row


def test_mutation_without_the_snapshot_the_same_flip_passes_the_guard(tmp_path, monkeypatch):
    """The red above is the snapshot's doing: with the snapshot removed, today's pose read absorbs
    the flipped item into the baseline and the pose is accepted."""
    learner, first, path = _solved_on_the_loop(tmp_path)
    _flip_one_held_item(first)
    monkeypatch.setattr(Grower, "_solve_snapshots", lambda self: {})
    g = _pose_second(learner, first, path)
    (pose,) = _rows(g.ledger, grower.POSE_KIND, GROWN.id)
    assert pose["held"][HELD.id][0] is False
    assert pose["held_baseline_source"] == {HELD.id: "pose read (no solve snapshot)"}


def test_the_snapshot_read_may_not_move_the_learner(tmp_path):
    class Moving(gc.ArmLearner):
        def held_read(self, state=None):
            out = super().held_read(state)
            if state is None:
                self.learner.neurons[0].w[0] += 1.0
            return out

    learner = tp.canonical_incumbent(SEED)
    first = Moving(learner, HELD, SEED)
    with pytest.raises(RuntimeError, match="snapshot's read changed the learner"):
        gc.run_arm("TARGETED", first, _ledger(tmp_path / "m.bin"), admission=_admission())
