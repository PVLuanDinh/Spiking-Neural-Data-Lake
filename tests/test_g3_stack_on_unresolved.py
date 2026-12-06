"""Pins today's behaviour on a STACK-ON learner (A+B 2026-12-06 01:37Z; dated P3 line in
BATTERY-OWED-PR23.md, owed design row "carried certificate with the stack ON"): with grown units
that remove the lift witness, the certificate's grown branch is underived for the stack ON, so the
diagnosis is UNRESOLVED (where stack OFF reads SEPARABLE), no unit is grown, the problem stays OPEN,
and the loop ends terminal UNRESOLVED after A_MAX idle attempts with the certificate's reason on
the terminal row. Fixture seed 9900 (C16's control seed), the c1d witness installed as in R5."""

from snn_data_lake.growth import capacity_certificate as cc
from snn_data_lake.growth import growth_loop as gl
from snn_data_lake.growth.placement import DENSITY_FIXTURE_PER_MM2
from snn_data_lake.instruments import growth_campaign as gc
from snn_data_lake.readout import taught_problems as tp

SEED = 9900
STACK_ON = "stack ON: the constraint list is derived for the stack OFF only (point 7)"


def _witnessed_arm(stack_on):
    learner = tp.canonical_incumbent(SEED)
    if not stack_on:
        learner.stack = None
    arm = gc.ArmLearner(learner, tp.PROBLEMS["c1d"], SEED)
    off = tp.canonical_incumbent(SEED)
    off.stack = None
    arm._install(gc.c16_units(gc.ArmLearner(off, tp.PROBLEMS["c1d"], SEED), "WITNESS", "c1d"))
    return arm


def test_the_witness_removes_the_lift_witness_and_only_the_stack_decides_the_kind():
    for stack_on, kind in ((False, "SEPARABLE"), (True, "UNRESOLVED")):
        arm = _witnessed_arm(stack_on)
        assert (arm.learner.stack is not None) is stack_on
        assert arm.diagnose() == kind
        assert (arm.diagnosis_reason() == STACK_ON) is stack_on


def test_stack_on_with_units_grows_nothing_stays_open_and_ends_unresolved_with_its_reason(
    tmp_path,
):
    arm = _witnessed_arm(True)
    for neuron in arm.learner.neurons:
        neuron.lr = 0.0  # no teaching moves the read (as in R5's capped fixture)
    ledger = gl.Ledger(tmp_path / "l.bin", gl.BudgetValues(first=tp.FIRST_BUDGET, beta=None))
    pid, units = arm.problem.id, list(arm.segment)
    labels, _ticket = gl.make_admission(
        site=(0.5 / 14, 1.5 / 4),
        centre_um=(0.0, 0.0),
        density_per_mm2=DENSITY_FIXTURE_PER_MM2,
        seed=SEED,
    )(units, pid, 0, resolve_problem=lambda p: p == pid, known_unit=ledger.known_unit)
    ledger.open_problem(pid, arm.problem.n_teach_codes(SEED))
    ledger.record_units(units, list(labels), pid, 0)
    ledger.record_spend(pid, len(units), evals=0)
    asked = []

    def source(n):  # would give units if the loop ever asked: it must not
        asked.append(n)
        return []

    out = gc.run_arm("TARGETED", arm, ledger, source=source, epochs=1)
    rec = ledger.ledger(pid)
    assert not asked and len(arm.segment) == len(units)  # no growth
    # the opening DATA check, A_MAX idle turns, then the terminal one (as R5 counts them)
    assert [r["kind"] for r in arm.readings] == ["UNRESOLVED"] * (gl.A_MAX + 2)
    assert len(arm.attempts) == gl.A_MAX and not any(a["solved"] for a in arm.attempts)
    assert out["state"] == rec.state == "UNRESOLVED" and rec.open
    (terminal,) = [r for r in ledger._problem_rows(pid) if r.get("op") == "state"]
    assert terminal["reason"] == STACK_ON
    assert cc  # the module whose grown branch is pinned here
