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
    # the spend row stands (births are immortal, the budget was paid); nothing is left unsettled
    assert ledger.ledger(PID).spend_units == 9 and ledger.unsettled(PID) == 0
    assert g._taught_mismatch(PID, learner.segment) is None  # ledger and learner agree
    with pytest.raises(AdmissionRefused, match="taught guard 2 closed"):
        g.run(PID)  # no further batch on this grower
    assert len(ledger.units()) == 9
    assert g.counts()["taught"] == {"units": 9, "evaluations": 0}  # refused batches are counted


def test_a_learner_that_cannot_restore_is_recorded_as_not_rolled_back(tmp_path):
    g, learner = _grower(tmp_path), _NoRestore(TAMPERS["a missing unit"])
    _pose(g, learner)
    with pytest.raises(AdmissionRefused, match="taught guard 2"):
        g.run(PID)
    refusal = [r for r in g.ledger.events() if r["kind"] == grower.REFUSAL_KIND]
    assert len(refusal) == 1 and refusal[0]["rolled_back"] is False and PID in g.refused


def test_a_healthy_run_passes_and_later_changes_to_mutable_fields_are_honoured(tmp_path):
    g, learner = _grower(tmp_path), _Learner()
    _pose(g, learner)
    rec = g.run(PID)
    assert rec.spend_units == len(learner.segment) > 0 and not g.refused
    assert not [r for r in g.ledger.events() if r["kind"] in ("unit_retire", grower.REFUSAL_KIND)]
    # a restart: thresholds adapted, outputs learned, one unit silenced, one retired and silenced
    seg = list(learner.segment)
    seg[0] = dataclasses.replace(seg[0], threshold=2.5, out=(0.7,))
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
    assert g.counts()["sum"] == {"units": 0, "evaluations": 0}
    units = _source()(9)
    _pose(g, _Learner(), source=lambda n: (units, 288) if n else ([], 0))
    with pytest.raises(ValueError):  # the second draw re-offers born ids: refused, search paid
        g.run(PID)
    percept = dict(g.ledger.units()[0], unit_id=500, problem_id=grower.PERCEPT_PROBLEM)
    g.ledger._append_raw(percept)
    counts = g.counts()
    assert counts["taught"] == {"units": 9, "evaluations": 576}
    assert counts["percept"] == {"units": 1, "evaluations": 0}
    assert counts["sum"] == {"units": 10, "evaluations": 576}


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
    "instruments/g5_readout_cells.py",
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
    assert grower.TAUGHT_BIRTH_FIELDS == ("unit_id", "w_in", "window", "sign")
    tree = ast.parse(Path(grower.__file__).read_text(encoding="utf-8"))
    fn = next(n for n in ast.walk(tree) if getattr(n, "name", "") == "_unit_fields")
    keys = [k.value for d in ast.walk(fn) if isinstance(d, ast.Dict) for k in d.keys]
    assert tuple(keys) == grower.TAUGHT_BIRTH_FIELDS
