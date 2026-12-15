"""G3 amendment (n) (g3-growth-loop.md, 2026-12-15; g3-generated-growth-AMENDMENTS-DRAFT-1215.md
(n), (n) r1 N1-N5, r2 N6-N9): a flat budget for generated growth on a marked ledger. Reds, intents
committed before the build. Throwaway lakes only; nothing here is a measurement."""

import ast
import inspect

import pytest

from snn_data_lake.growth import growth_loop as gl
from snn_data_lake.growth.growth_loop import BudgetValues, Ledger, LedgerError
from snn_data_lake.instruments import engine_generation as eg
from snn_data_lake.readout import taught_problems as tp

GEN = "gen.cap4d.v1.w0.i0"
GEN2 = "gen.cap4d.v1.w0.i10"


def _ledger(tmp_path, name="lake.bin"):
    return Ledger(str(tmp_path / name), BudgetValues(first=tp.FIRST_BUDGET, beta=None))


def _solve(ledger, pid, n=4, units=9):
    ledger.open_problem(pid, n)
    ledger.record_spend(pid, units, 1)
    ledger.record_attempt(pid, True)


# N-R1: only engine_generation writes the marker (N3 (i))
def test_marker_from_another_module_refuses(tmp_path):
    ledger = _ledger(tmp_path)
    with pytest.raises(LedgerError, match="FLAT_FIRST_WRITER"):
        ledger.mark_flat_first_gen()
    assert not ledger.flat_first()


def test_marker_through_engine_generation_is_written_once(tmp_path):
    ledger = _ledger(tmp_path)
    eg.mark_flat_first(ledger)
    assert ledger.flat_first()
    with pytest.raises(LedgerError, match="FLAT_FIRST_ORDER"):
        eg.mark_flat_first(ledger)


# N-R2: the marker precedes every non-standing problem row and every pose row (N2, N8)
def test_marker_after_a_problem_row_refuses(tmp_path):
    ledger = _ledger(tmp_path)
    ledger.open_problem(GEN, 4)
    with pytest.raises(LedgerError, match="FLAT_FIRST_ORDER"):
        eg.mark_flat_first(ledger)
    assert not ledger.flat_first()


def test_marker_after_a_pose_row_refuses(tmp_path):
    from snn_data_lake.growth.grower import POSE_KIND

    ledger = _ledger(tmp_path)
    ledger._append_raw({"kind": POSE_KIND, "problem_id": GEN})
    with pytest.raises(LedgerError, match="FLAT_FIRST_ORDER"):
        eg.mark_flat_first(ledger)


def test_the_standing_percept_row_may_precede_the_marker(tmp_path):
    ledger = _ledger(tmp_path)
    ledger._write("percept", "open", budget=52.0, baseline=None, n_codes=1)
    eg.mark_flat_first(ledger)
    assert ledger.flat_first()


# N-R3: on a marked ledger every admitted generated id opens at first, whatever was solved
def test_marked_second_generated_problem_opens_at_first_after_a_solve(tmp_path):
    ledger = _ledger(tmp_path)
    eg.mark_flat_first(ledger)
    _solve(ledger, GEN)
    rec = ledger.open_problem(GEN2, 4)
    assert rec.budget == tp.FIRST_BUDGET
    assert ledger.budget_for(GEN2, 4) == tp.FIRST_BUDGET


def test_marked_ledger_refuses_a_registered_problem(tmp_path):
    ledger = _ledger(tmp_path)
    eg.mark_flat_first(ledger)
    with pytest.raises(LedgerError, match="FLAT_FIRST_SCOPE"):
        ledger.open_problem("c1d", 8)


def test_marked_ledger_keeps_the_starved_budget_refusal(tmp_path):
    ledger = _ledger(tmp_path)
    eg.mark_flat_first(ledger)
    with pytest.raises(LedgerError, match="starved"):
        ledger.budget_for(GEN, tp.FIRST_BUDGET + 1)


# N-R4: an UNMARKED ledger still raises BETA_UNSET after a positive solve (N3 (ii))
def test_unmarked_ledger_still_refuses_beta_unset(tmp_path):
    ledger = _ledger(tmp_path)
    _solve(ledger, GEN)
    with pytest.raises(ValueError, match="BETA is unset"):
        ledger.open_problem(GEN2, 4)


# N-R5: composite and accept_values refuse on a marked ledger (N3 (iii))
def test_marked_ledger_refuses_a_composite(tmp_path):
    ledger = _ledger(tmp_path)
    eg.mark_flat_first(ledger)
    with pytest.raises(LedgerError, match="FLAT_FIRST"):
        ledger.open_composite("aii", (("ii.xor", 4), ("ii.twin", 4), ("aii", 4)))


def test_accept_values_refuses_a_marked_ledger():
    from snn_data_lake.growth.grower import Grower

    src = inspect.getsource(Grower.accept_values)
    assert "flat_first()" in src, "accept_values must refuse a marked ledger"


# N-R6: a marked ledger is never a G3 read (N3, N7)
def test_marked_ledger_baseline_and_positive_solve_are_refused(tmp_path):
    ledger = _ledger(tmp_path)
    eg.mark_flat_first(ledger)
    _solve(ledger, GEN)
    with pytest.raises(LedgerError, match="FLAT_FIRST_NOT_A_G3_READ"):
        ledger.baseline()
    with pytest.raises(LedgerError, match="FLAT_FIRST_NOT_A_G3_READ"):
        ledger._positive_solve_exists()


# N-R7: the open row says what it is (N3)
def test_marked_open_row_is_labelled(tmp_path):
    ledger = _ledger(tmp_path)
    eg.mark_flat_first(ledger)
    ledger.open_problem(GEN, 4)
    row = [r for r in ledger.rows() if r.get("kind") == "problem" and r.get("op") == "open"][-1]
    assert row["baseline"] is None
    assert row["budget_rule"] == "flat budget (n), not beta"


# N-R8: readiness agrees with budget_for on a marked ledger (N3 (iv), N7)
def test_readiness_takes_the_marker_branch():
    src = inspect.getsource(gl.CanonicalGrowthAdapter.readiness)
    assert "flat_first()" in src


# N-R9: the only writer is engine_generation, through one function (static)
def test_only_engine_generation_calls_the_marker_writer():
    import pathlib

    root = pathlib.Path(gl.__file__).resolve().parents[1]
    callers = []
    for path in root.rglob("*.py"):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.Attribute) and node.attr == "mark_flat_first_gen":
                callers.append(path.relative_to(root).as_posix())
    assert sorted(set(callers)) == ["instruments/engine_generation.py"], callers


# N-R10: the engine's budget_rule marks the grower's ledger, only with the taught binding
def test_engine_budget_rule_needs_the_taught_binding(tmp_path):
    with pytest.raises(eg.EngineRefused, match="budget_rule"):
        eg.CarriedLakeEngine(
            tmp_path / "root",
            9000,
            "CARRIED",
            bind=lambda *a: None,
            B=10,
            teach_ticks=1,
            G=40,
            budget_rule=gl.FLAT_FIRST_RULE,
        )
