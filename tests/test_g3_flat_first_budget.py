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


def _served_ids(n, family="cap4d", world=0):
    from snn_data_lake.readout import problem_generator_pure as pg

    table = pg.cap_table()[family][world]
    picks = [i for i, q in enumerate(table) if q is not None and 10 * i <= pg.MAX_INDEX]
    return [f"gen.{family}.v1.w{world}.i{10 * i}" for i in picks[:n]]


GEN, GEN2 = _served_ids(2)


@pytest.fixture(autouse=True)
def admitted(monkeypatch):
    """Lens B4 fold (2026-12-15): a marked ledger opens only (l)-ADMITTED ids, so every red here
    runs with CAP_IN_SET and a C16g PASS monkeypatched (never set); test_scope_needs_admission
    takes the pass away again."""
    from snn_data_lake.readout import problem_generator_pure as pg

    monkeypatch.setattr(pg, "CAP_IN_SET", True)
    monkeypatch.setitem(
        tp.C16G_PASSED, "cap4d", {"table": tp.capacity_table_digest(), "record": "fixture"}
    )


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


# ---- as-built lens folds (A1/B1, A3, B3, B4; 2026-12-15): reds' intents first ----


# N-R1b: no second door: record_event refuses the marker's kind (A1/B1)
def test_record_event_refuses_the_marker_kind(tmp_path):
    ledger = _ledger(tmp_path)
    with pytest.raises(ValueError, match="budget_rule"):
        ledger.record_event({"kind": gl.BUDGET_RULE_KIND, "rule": gl.FLAT_FIRST_RULE})
    assert not ledger.flat_first()


# N-R2b: a marker that does not precede every non-standing problem and pose row is a corrupt
# ledger, refused on READ too (A2/B1: the write-time order check alone is not the scope)
def test_a_late_marker_is_refused_on_read(tmp_path):
    ledger = _ledger(tmp_path)
    ledger.open_problem(GEN, 4)
    ledger._append_raw({"kind": gl.BUDGET_RULE_KIND, "rule": gl.FLAT_FIRST_RULE})
    with pytest.raises(LedgerError, match="FLAT_FIRST_LATE"):
        ledger.flat_first()


def test_two_markers_are_refused_on_read(tmp_path):
    ledger = _ledger(tmp_path)
    eg.mark_flat_first(ledger)
    ledger._append_raw({"kind": gl.BUDGET_RULE_KIND, "rule": gl.FLAT_FIRST_RULE})
    with pytest.raises(LedgerError, match="FLAT_FIRST_LATE"):
        ledger.flat_first()


# N-R9b: in src, `mark_flat_first` is called once, from CarriedLakeEngine._boot (A1)
def test_mark_flat_first_is_called_only_from_the_engine_boot():
    import pathlib

    root = pathlib.Path(gl.__file__).resolve().parents[1]
    callers = []
    for path in root.rglob("*.py"):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for fn in ast.walk(tree):
            if not isinstance(fn, ast.FunctionDef | ast.AsyncFunctionDef):
                continue
            for node in ast.walk(fn):
                if isinstance(node, ast.Call):
                    f = node.func
                    name = f.id if isinstance(f, ast.Name) else getattr(f, "attr", None)
                    if name == "mark_flat_first":
                        callers.append((path.relative_to(root).as_posix(), fn.name))
    assert callers == [("instruments/engine_generation.py", "_boot")], callers


# N-R5b: accept_values refuses on a marked ledger, by behaviour (A3)
def test_accept_values_refuses_a_marked_ledger_by_behaviour(tmp_path):
    from types import SimpleNamespace

    from snn_data_lake.growth.grower import AdmissionRefused, Grower

    ledger = _ledger(tmp_path)
    eg.mark_flat_first(ledger)
    with pytest.raises(AdmissionRefused, match="flat_first_gen_v1"):
        Grower.accept_values(SimpleNamespace(ledger=ledger), "2026-12-15 (x)", "record.md")


# N-R8b: readiness agrees with budget_for on a marked ledger after a solve, by behaviour (A3);
# the unmarked twin still names the beta debt
def test_readiness_agrees_with_budget_for_on_a_marked_ledger(tmp_path):
    marked = _ledger(tmp_path, "m.bin")
    eg.mark_flat_first(marked)
    _solve(marked, GEN)
    stub = object()
    for sequence in (False, True):
        missing = gl.CanonicalGrowthAdapter.readiness(stub, ledger=marked, sequence=sequence)
        assert "source-owned BETA baseline" not in missing
    assert marked.budget_for(GEN2, 4) == tp.FIRST_BUDGET
    plain = _ledger(tmp_path, "p.bin")
    _solve(plain, GEN)
    assert "source-owned BETA baseline" in gl.CanonicalGrowthAdapter.readiness(stub, ledger=plain)


# N-R11: AMNESIC boots a fresh home per generation, so (n) is refused up front (B3)
def test_amnesic_with_a_budget_rule_is_refused_at_construction(tmp_path):
    bind = eg.TaughtPose.__new__(eg.TaughtPose)
    with pytest.raises(eg.EngineRefused, match="AMNESIC"):
        eg.CarriedLakeEngine(
            tmp_path / "root",
            9000,
            "AMNESIC",
            bind=bind,
            B=10,
            teach_ticks=1,
            G=40,
            budget_rule=gl.FLAT_FIRST_RULE,
        )


# N-R12: the ledger's own scope takes only (l)-admitted ids, not the family alone (B4)
def test_scope_needs_admission(tmp_path, monkeypatch):
    ledger = _ledger(tmp_path)
    eg.mark_flat_first(ledger)
    monkeypatch.delitem(tp.C16G_PASSED, "cap4d")
    with pytest.raises(LedgerError, match="FLAT_FIRST_SCOPE"):
        ledger.open_problem(GEN, 4)


# ---- lens round 2 (A4, B4; 2026-12-15) ----------------------------------------------------------


# N-R9c: `mark_flat_first_gen` is called in src only from engine_generation.mark_flat_first (A4)
def test_the_ledger_writer_is_called_only_from_mark_flat_first():
    import pathlib

    root = pathlib.Path(gl.__file__).resolve().parents[1]
    callers = []
    for path in root.rglob("*.py"):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        owner = {}
        for fn in ast.walk(tree):
            if isinstance(fn, ast.FunctionDef | ast.AsyncFunctionDef):
                for node in ast.walk(fn):
                    owner.setdefault(id(node), fn.name)
        for node in ast.walk(tree):
            if isinstance(node, ast.Attribute) and node.attr == "mark_flat_first_gen":
                if isinstance(getattr(node, "ctx", None), ast.Load):
                    callers.append((path.relative_to(root).as_posix(), owner.get(id(node))))
    assert callers == [("instruments/engine_generation.py", "mark_flat_first")], callers


# N-R13: a corrupt marked ledger at boot is an EngineRefused, and the booted brain is closed (B4)
def test_boot_on_a_corrupt_marked_ledger_closes_the_brain():
    src = inspect.getsource(eg.CarriedLakeEngine._boot)
    assert "except LedgerError" in src and "self.brain.close()" in src
