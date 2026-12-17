"""One-grower T6c piece A: the taught guard 2 (after the learner's admit, and its restart form at
a pose), the one growth count, the pre-install guard's red (one-grower-t6-fold-1205.md section 13).
Scripted learners on throwaway lakes; dev seed 9000 is a fixture, nothing is read from it."""

import ast
import dataclasses
import hashlib
import pickle
from pathlib import Path

import pytest

from snn_data_lake.growth import capacity_certificate as cc
from snn_data_lake.growth import grower
from snn_data_lake.growth import growth_loop as gl
from snn_data_lake.growth.grower import AdmissionRefused, Grower
from snn_data_lake.growth.grown_code import GrownUnit, admit_rows
from snn_data_lake.growth.placement import DENSITY_FIXTURE_PER_MM2
from snn_data_lake.instruments import growth_campaign as gc
from snn_data_lake.readout import taught_problems as tp

SRC = Path(gl.__file__).resolve().parents[1]
PID, SEED = "p", 9000


class _Learner:
    """Scripted: CAPACITY, never solves; `tamper(segment)` runs after each admit."""

    def __init__(self, tamper=None, segment=()):
        self.tamper, self.segment = tamper, tuple(segment)

    def diagnose(self):
        return "CAPACITY"

    def admit(self, units, labels, ticket):
        self.segment = admit_rows(self.segment, units, labels, ticket)
        if self.tamper is not None:
            self.segment = tuple(self.tamper(self.segment))

    def attempt(self, epochs):
        return False

    def _install(self, units):
        self.segment = tuple(units)


class _NoRestore(_Learner):
    _install = None


def _source():
    ids = iter(range(10**6))

    def source(n):
        return [
            GrownUnit(next(ids), (0.25, 0.5), 1.0, 12, -1 if i == n - 1 else 1, (0.0,))
            for i in range(n)
        ]

    return source


def _pose(g, learner, source=None):
    return g.pose_arm(
        learner,
        PID,
        source or _source(),
        unit_arm="BATCH9",
        k=8,
        admission=gl.make_admission(
            site=(0.5 / 14, 1.5 / 4),
            centre_um=(0.0, 0.0),
            density_per_mm2=DENSITY_FIXTURE_PER_MM2,
            seed=SEED,
        ),
        resolve_problem=lambda pid: pid == PID,
    )


def _grower(tmp_path, name="l.bin"):
    return Grower.over_ledger(
        gl.Ledger(tmp_path / name, gl.BudgetValues(first=tp.FIRST_BUDGET, beta=None))
    )


TAMPERS = {
    "a changed input row": lambda s: (dataclasses.replace(s[0], w_in=(0.25, 0.75)), *s[1:]),
    "a changed sign": lambda s: (dataclasses.replace(s[0], sign=-s[0].sign), *s[1:]),
    "a missing unit": lambda s: s[1:],
    "an extra unit": lambda s: (*s, GrownUnit(999, (0.25, 0.5), 1.0, 12, 1, (0.0,))),
}


@pytest.mark.parametrize("name", sorted(TAMPERS))
def test_a_mismatch_after_admit_takes_the_batch_out_and_the_ledger_agrees(tmp_path, name):
    g, learner = _grower(tmp_path), _Learner(TAMPERS[name])
    _pose(g, learner)
    with pytest.raises(AdmissionRefused, match="taught guard 2"):
        g.run(PID)
    ledger = g.ledger
    assert learner.segment == ()  # put back to the pre-batch state
    born = [r["unit_id"] for r in ledger.units()]
    retired = [r["unit_id"] for r in ledger.events() if r["kind"] == "unit_retire"]
    refusal = [r for r in ledger.events() if r["kind"] == grower.REFUSAL_KIND]
    assert sorted(retired) == born == list(range(9))  # every born unit of the batch is retired
    assert len(refusal) == 1 and refusal[0]["rolled_back"] and refusal[0]["unit_ids"] == born
    kinds = [
        r["kind"] for r in ledger.events() if r["kind"] in ("unit_retire", grower.REFUSAL_KIND)
    ]
    assert kinds[0] == grower.REFUSAL_KIND  # written first: a crash mid-retire leaves it closed
    # the spend row stands (births are immortal, the budget was paid); nothing is left unsettled
    assert ledger.ledger(PID).spend_units == 9 and ledger.unsettled(PID) == 0
    assert g._taught_mismatch(PID, learner.segment) is None  # ledger and learner agree
    with pytest.raises(grower.TaughtRefused, match="refused by guard 2"):
        g.run(PID)  # no further batch on this grower
    # durable: after a restart (a new grower over the same ledger) the problem does not grow again
    with pytest.raises(gl.LedgerError, match="refused by guard 2"):  # also a LedgerError (B)
        _pose(Grower.over_ledger(ledger), _Learner())
    assert len(ledger.units()) == 9
    assert g.counts()["taught"] == {"units": 9, "evaluations": 0}  # refused batches are counted


def test_a_learner_that_cannot_restore_gets_no_false_retire_row_and_the_home_is_void(tmp_path):
    """B (high): where the units cannot be taken out, no row may say they were. The refusal row says
    `rolled_back: false`, taught growth closes on the WHOLE grower, also after a restart."""
    g, learner = _grower(tmp_path), _NoRestore(TAMPERS["a missing unit"])
    _pose(g, learner)
    with pytest.raises(AdmissionRefused, match="taught guard 2"):
        g.run(PID)
    kinds = [r["kind"] for r in g.ledger.events()]
    refusal = [r for r in g.ledger.events() if r["kind"] == grower.REFUSAL_KIND]
    assert "unit_retire" not in kinds and len(learner.segment) == 8  # the units are still in
    assert len(refusal) == 1 and refusal[0]["rolled_back"] is False
    for other in (g, Grower.over_ledger(g.ledger)):  # this grower, and one after a restart
        assert other.taught_closed().startswith("VOID home")
        with pytest.raises(AdmissionRefused, match="VOID home"):
            other.pose_arm(_Learner(), "another", _source(), unit_arm="BATCH9", k=8, admission=None)
    with pytest.raises(AdmissionRefused, match="VOID home"):
        g.run(PID)


def test_a_healthy_run_passes_and_later_changes_to_mutable_fields_are_honoured(tmp_path):
    g, learner = _grower(tmp_path), _Learner()
    _pose(g, learner)
    rec = g.run(PID)
    assert rec.spend_units == len(learner.segment) > 0 and g.taught_closed(PID) is None
    assert not [r for r in g.ledger.events() if r["kind"] in ("unit_retire", grower.REFUSAL_KIND)]
    # a restart: outputs learned, one unit silenced, one retired and silenced
    seg = list(learner.segment)
    seg[0] = dataclasses.replace(seg[0], out=(0.7,))
    seg[1] = seg[1].silenced()
    seg[2] = seg[2].silenced()
    g.ledger.record_event({"kind": "unit_retire", "problem_id": PID, "unit_id": seg[2].unit_id})
    again = Grower.over_ledger(g.ledger)
    _pose(again, _Learner(segment=seg))  # the restart form passes on a healthy home
    absent = Grower.over_ledger(g.ledger)
    _pose(absent, _Learner(segment=[u for u in seg if u.unit_id != seg[2].unit_id]))


@pytest.mark.parametrize(
    "change, why",
    [
        (lambda s: s[1:], "are not in the segment"),
        (lambda s: [dataclasses.replace(s[0], window=13), *s[1:]], "differs from its birth row"),
        # A+B ruling: a grown unit's threshold never moves after birth; a moved one is refused
        (
            lambda s: [dataclasses.replace(s[0], threshold=2.5), *s[1:]],
            "differs from its birth row",
        ),
        (lambda s: [*s, GrownUnit(999, (0.25, 0.5), 1.0, 12, 1, (0.0,))], "no birth row"),
        (lambda s: [*s, s[0]], "twice"),
    ],
)
def test_the_restart_form_refuses_a_segment_that_disagrees_with_the_ledger(tmp_path, change, why):
    g, learner = _grower(tmp_path), _Learner()
    _pose(g, learner)
    g.run(PID)
    rows = len(g.ledger.rows())
    with pytest.raises(AdmissionRefused, match=why):
        _pose(Grower.over_ledger(g.ledger), _Learner(segment=change(list(learner.segment))))
    assert len(g.ledger.rows()) == rows  # a refused pose writes nothing


def test_a_retired_unit_still_active_in_the_segment_is_refused(tmp_path):
    g, learner = _grower(tmp_path), _Learner()
    _pose(g, learner)
    g.run(PID)
    g.ledger.record_event({"kind": "unit_retire", "problem_id": PID, "unit_id": 0})
    with pytest.raises(AdmissionRefused, match="retired in the ledger and active"):
        _pose(Grower.over_ledger(g.ledger), _Learner(segment=learner.segment))


def test_the_one_count_keeps_percept_and_taught_apart_and_sums_them(tmp_path):
    g = _grower(tmp_path)
    assert g.counts()["sum"] == {"units": 0, "evaluations_taught_only": 0}
    units = _source()(9)
    _pose(g, _Learner(), source=lambda n: (units, 288) if n else ([], 0))
    with pytest.raises(ValueError):  # the second draw re-offers born ids: refused, search paid
        g.run(PID)
    percept = dict(g.ledger.units()[0], unit_id=500, problem_id=grower.PERCEPT_PROBLEM)
    g.ledger._append_raw(percept)
    counts = g.counts()
    assert counts["taught"] == {"units": 9, "evaluations": 576}
    assert counts["percept"] == {"units": 1, "evaluations": None}  # not journaled, never 0
    assert counts["sum"] == {"units": 10, "evaluations_taught_only": 576}


def test_candidate_training_leaves_the_live_learner_byte_identical():
    """The taught pre-install guard is the label gate plus G7's gate (no scratch fit, unlike
    percept's guard 1). B's red: drawing and trace-training candidates does not move the learner."""
    arm = gc.ArmLearner(
        tp.canonical_incumbent(SEED), tp.PROBLEMS["ii.xor"], SEED, t_post_g=gc.T_POST_G
    )

    def digest():
        return hashlib.sha256(pickle.dumps(cc._detached_copy(arm.learner))).hexdigest()

    before = digest()
    units, evals = gc.targeted_source(arm, train={**gc.TRAIN, "epochs": 2}, k=2)(9)
    assert len(units) == 9 and evals > 0 and digest() == before and len(arm.segment) == 0


#: DATED ITEM (2026-12-05, expires at CI1's disposition): `NeurogenesisSelfImprove` stays because
#: CI1's frozen grower path imports it. Nothing new imports it: the src files that name it today.
ENGINE_IMPORTERS = {
    "engine/brain.py",
    "gates/unit_label_gate.py",
    "growth/candidate_lifecycle.py",
    "growth/grower.py",
    "growth/growth_stop.py",
    "growth/neurogenesis_engine.py",
    "infra/device.py",
    "instruments/ci1_eval.py",  # DATED 2026-12-10 (compose, A+B): a label only -- the class is
    # named in the file's `# distinct-from:` line, never imported or called. Expires when T6 retires
    # NeurogenesisSelfImprove (the class leaves the tree, so the label goes with it).
    "instruments/ci1_ledger.py",  # DATED 2026-12-10, same reason and expiry as ci1_eval.py
    "instruments/g5_readout_cells.py",
    "instruments/growth_stop_copy_read.py",  # DATED 2026-12-11 (compose): the frozen growth-stop
    # twin replay promoted from specs evidence (bb36e2be0, A+B 2026-12-10 item 3) replays the old
    # engine by construction. Same expiry as ci1_eval.py: leaves when T6 retires the class.
    "instruments/memory_diagnostic.py",
    "instruments/replay_hydration.py",
    "instruments/sleep_pruner_census.py",
    "instruments/world_red_probe.py",
    "readout/online_readout.py",
}


def test_nothing_new_names_the_old_engine_class():
    named = {
        p.relative_to(SRC).as_posix()
        for p in SRC.rglob("*.py")
        if "NeurogenesisSelfImprove" in p.read_text(encoding="utf-8")
    }
    assert named <= ENGINE_IMPORTERS, sorted(named - ENGINE_IMPORTERS)


def test_the_guard_compares_only_the_fields_that_never_change():
    assert grower.TAUGHT_BIRTH_FIELDS == ("unit_id", "w_in", "threshold", "window", "sign")
    tree = ast.parse(Path(grower.__file__).read_text(encoding="utf-8"))
    fn = next(n for n in ast.walk(tree) if getattr(n, "name", "") == "_unit_fields")
    keys = [k.value for d in ast.walk(fn) if isinstance(d, ast.Dict) for k in d.keys]
    assert tuple(keys) == grower.TAUGHT_BIRTH_FIELDS


def test_an_older_birth_row_without_a_compared_field_is_a_refusal_with_a_reason(tmp_path):
    g = _grower(tmp_path)
    old = {"kind": "unit", "unit_id": 0, "problem_id": PID, "batch_id": 0, "w_in": [0.25, 0.5]}
    g.ledger._append_raw(old)
    unit = GrownUnit(0, (0.25, 0.5), 1.0, 12, 1, (0.0,))
    with pytest.raises(grower.TaughtRefused, match="older row format"):
        _pose(g, _Learner(segment=[unit]))


def test_the_only_loop_construction_in_src_is_inside_pose_arm():
    """The hook stands in for the code move only if no loop is built around it."""
    sites = []
    for p in SRC.rglob("*.py"):
        text = p.read_text(encoding="utf-8")
        if "GrowthLoop" not in text or p.name in ("growth_loop.py", "grower.py"):
            continue  # growth_loop.py holds the definition and its own self-check helper
        for c in ast.walk(ast.parse(text)):
            if isinstance(c, ast.Call) and "GrowthLoop" in ast.dump(c.func):
                sites.append(p.relative_to(SRC).as_posix())
    tree = ast.parse(Path(grower.__file__).read_text(encoding="utf-8"))
    inside = [
        fn.name
        for fn in ast.walk(tree)
        if isinstance(fn, ast.FunctionDef)
        and any(
            isinstance(c, ast.Call) and getattr(c.func, "id", None) == "GrowthLoop"
            for c in ast.walk(fn)
        )
    ]
    assert inside == ["pose_arm"] and not sites


def test_the_arms_retention_read_is_learning_off_and_cannot_move_across_an_admit_alone():
    """Report only. New units are born with zero output weights (every source in src builds
    `(0.0,) * n_labels`), so the read is the same just before and just after an admit; it can move
    only after teaching. The read leaves the learner byte-identical."""
    arm = gc.ArmLearner(
        tp.canonical_incumbent(SEED), tp.PROBLEMS["ii.xor"], SEED, t_post_g=gc.T_POST_G
    )

    def digest():
        return hashlib.sha256(pickle.dumps(cc._detached_copy(arm.learner))).hexdigest()

    state = digest()
    before = arm.retention_read()
    assert 0 <= before <= len(arm.texts) and digest() == state
    units, _ = gc.targeted_source(arm, train={**gc.TRAIN, "epochs": 2}, k=1)(9)
    assert all(set(u.out) == {0.0} for u in units)
    arm._install(units)  # fixture install: only the segment changes
    assert arm.retention_read() == before
