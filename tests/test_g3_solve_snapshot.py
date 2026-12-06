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
    monkeypatch.setattr(Grower, "_snapshot_fault", lambda self, pid: None)  # the mechanism gone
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


def test_a_later_solve_with_an_item_lost_never_lowers_the_baseline(tmp_path):
    """B (2026-12-06): the baseline is the per-item OR of every snapshot since the last retire, so
    a second solve that reads an item wrong is refused at the next pose, not accepted."""
    from types import SimpleNamespace

    learner, first, path = _solved_on_the_loop(tmp_path)
    _flip_one_held_item(first)
    g = Grower.over_ledger(_ledger(path))
    g._solve_snapshot(SimpleNamespace(learner=first, problem_id=HELD.id))  # the second solve
    snaps = _rows(_ledger(path), grower.SOLVE_SNAPSHOT_KIND, HELD.id)
    assert len(snaps) == 2 and snaps[0]["items"][0] and not snaps[1]["items"][0]
    with pytest.raises(TaughtRefused, match=r"lost items \[0"):
        _pose_second(learner, first, path)


def test_the_snapshot_digest_is_the_digest_of_the_trial_state_solved_was_read_on(tmp_path):
    """B's pin: on_solve runs after the commit, which only keeps or drops the trial and moves no
    weight, so the snapshot's digest equals the digest of the trial on which `solved` was read."""
    seen = {}

    class Solving(gc.ArmLearner):
        def attempt(self, epochs, *, stop_early=True):
            seen["trial_digest"] = self.held_digest()  # self.learner is the open trial here
            seen["trial_open"] = self.fork.trial is not None
            self.attempts.append({"size": len(self.segment), "epochs": 0, "reads": [], "solved": 1})
            return True

    learner, first, path = _solved_on_the_loop(tmp_path)
    arm = Solving(learner, GROWN, SEED)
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
    assert g.run(GROWN.id).state == "SOLVED" and seen["trial_open"]
    (snap,) = _rows(g.ledger, grower.SOLVE_SNAPSHOT_KIND, GROWN.id)
    assert snap["digest"] == seen["trial_digest"] == arm.held_digest()


def _scripted_solved_on_the_loop(tmp_path):
    """Problem 1 solved on the loop by an arm that offers no held_digest: no snapshot is written."""

    class NoDigest(gc.ArmLearner):
        @property
        def held_digest(self):  # offers none: hasattr is False
            raise AttributeError("held_digest")

    learner = tp.canonical_incumbent(SEED)
    first = NoDigest(learner, HELD, SEED)
    path = tmp_path / "l.bin"
    assert gc.run_arm("TARGETED", first, _ledger(path), admission=_admission(), epochs=400)[
        "solved"
    ]
    assert not _rows(_ledger(path), grower.SOLVE_SNAPSHOT_KIND)
    (pose,) = _rows(_ledger(path), grower.POSE_KIND, HELD.id)
    assert pose["solve_snapshot"] is False
    return learner, first, path


def test_a_loop_solve_after_this_build_with_no_snapshot_is_refused_by_name(tmp_path):
    learner, first, path = _scripted_solved_on_the_loop(tmp_path)
    with pytest.raises(TaughtRefused, match="learner that writes no solve snapshot"):
        _pose_second(learner, first, path)


def test_a_missing_snapshot_row_for_a_loop_solve_is_refused_by_name(tmp_path, monkeypatch):
    learner, first, path = _solved_on_the_loop(tmp_path)
    monkeypatch.setattr(Grower, "_solve_snapshots", lambda self: {})  # the row is gone
    with pytest.raises(TaughtRefused, match="its solve snapshot is missing"):
        _pose_second(learner, first, path)


def test_an_off_loop_solve_is_the_marked_fallback_and_a_claimed_run_refuses_it(tmp_path):
    learner = tp.canonical_incumbent(SEED)
    first = gc.ArmLearner(learner, HELD, SEED)
    assert first.attempt(400)  # off the loop: no pose row, no snapshot
    path = tmp_path / "l.bin"
    g = _pose_second(learner, first, path)
    (pose,) = _rows(g.ledger, grower.POSE_KIND, GROWN.id)
    assert pose["held_no_snapshot"] == [HELD.id]
    assert pose["held_baseline_source"] == {HELD.id: "pose read (no solve snapshot)"}
    arm = gc.ArmLearner(learner, GROWN, SEED)
    with pytest.raises(TaughtRefused, match="a claimed run holds only problems with one"):
        gc.run_held_arm(
            "C1", arm, _ledger(tmp_path / "c.bin"), [first], admission=_admission(), claimed=True
        )


def test_a_refused_trials_retire_rows_do_not_reset_the_baseline(tmp_path):
    """B (01:07Z): solve, then a refused trial (its unit_retire rows), then a weaker re-solve: the
    next pose still refuses the lost item (trial retires never touched a committed unit)."""
    from types import SimpleNamespace

    learner, first, path = _solved_on_the_loop(tmp_path)
    g = Grower.over_ledger(_ledger(path))
    g.ledger.record_event(
        {
            "kind": "unit_retire",
            "problem_id": HELD.id,
            "unit_id": 999,
            "reason": "taught trial refused",
        }
    )
    _flip_one_held_item(first)
    g._solve_snapshot(SimpleNamespace(learner=first, problem_id=HELD.id))  # the weaker re-solve
    with pytest.raises(TaughtRefused, match=r"lost items \[0"):
        _pose_second(learner, first, path)


def test_an_off_loop_solve_snapshotted_at_its_solve_is_a_claimed_runs_baseline(tmp_path):
    """The fresh-block driver's route: the plan's attempt(400), then the snapshot at once."""
    learner = tp.canonical_incumbent(SEED)
    first = gc.ArmLearner(learner, HELD, SEED)
    path = tmp_path / "l.bin"
    g = Grower.over_ledger(_ledger(path))
    with pytest.raises(grower.AdmissionRefused, match="follows a solving attempt only"):
        g.snapshot_off_loop_solve(first, HELD.id)  # no attempt yet
    assert first.attempt(400)
    g.snapshot_off_loop_solve(first, HELD.id)
    (snap,) = _rows(_ledger(path), grower.SOLVE_SNAPSHOT_KIND, HELD.id)
    assert snap["route"] == "off-loop attempt" and snap["digest"] == first.held_digest()
    arm = gc.ArmLearner(learner, GROWN, SEED)
    out = gc.run_held_arm(
        "C1", arm, _ledger(path), [first], admission=_admission(), epochs=2, claimed=True
    )
    assert out["held_no_snapshot"] == []
    (pose,) = _rows(_ledger(path), grower.POSE_KIND, GROWN.id)
    assert pose["held_baseline_source"] == {HELD.id: "solve snapshot"}


def test_a_teach_between_the_off_loop_solve_and_its_snapshot_is_refused(tmp_path):
    """A+B (01:11Z): the snapshot binds the state at the end of the solving attempt (its digest)."""
    learner = tp.canonical_incumbent(SEED)
    first = gc.ArmLearner(learner, HELD, SEED)
    assert first.attempt(400) and first.attempts[-1]["digest"] == first.held_digest()
    first.learner.learn_turn(first.texts[0], None, feedback=first.labels[0])  # one more teach
    g = Grower.over_ledger(_ledger(tmp_path / "l.bin"))
    with pytest.raises(grower.AdmissionRefused, match="changed since its solving attempt"):
        g.snapshot_off_loop_solve(first, HELD.id)
    assert not _rows(g.ledger, grower.SOLVE_SNAPSHOT_KIND)
