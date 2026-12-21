"""G3 composite budget (design g3-composite-budget-DESIGN-1215.md r1): one composite's problems
opened together at `first`, without beta. Constructed ledger rows only; no seed is read."""

import ast
import pathlib
import statistics

import pytest

from snn_data_lake.growth import growth_loop as gl
from snn_data_lake.growth.growth_loop import BudgetValues, Ledger, LedgerError
from snn_data_lake.readout import taught_problems as tp

REFUSAL = "BETA is unset until the dated pre-data amendment enters G3's value"
MEMBERS = (("ii.xor", 4), ("ii.twin", 4), ("c1d", 32))
SRC = pathlib.Path(__file__).resolve().parents[1] / "src" / "snn_data_lake"


@pytest.fixture
def ledger(tmp_path, monkeypatch):
    monkeypatch.setattr(tp, "BETA", None)
    return Ledger(tmp_path / "lake.bin", BudgetValues(first=52, beta=None))


def _solve(ledger, pid, units):
    ledger.record_spend(pid, units, units)
    ledger.record_attempt(pid, True)


def _lake(ledger):
    return ledger._path.read_bytes() if ledger._path.exists() else b""


def test_c1_composite_row_first_then_member_opens_at_first(ledger):
    ledger.open_composite("c1d", MEMBERS)
    rows = ledger.rows()
    assert rows[0]["kind"] == "composite" and rows[0]["composite_id"] == "c1d"
    assert rows[0]["members"] == ["ii.xor", "ii.twin", "c1d"]
    opens = [r for r in rows if r.get("kind") == "problem" and r["op"] == "open"]
    assert [r["problem_id"] for r in opens] == ["ii.xor", "ii.twin", "c1d"]
    assert all(r["budget"] == 52 and r["composite"] == "c1d" for r in opens)
    assert ledger.composite("c1d")["members"] == ["ii.xor", "ii.twin", "c1d"]
    assert ledger.composite("ii.xor") is None


@pytest.mark.parametrize("units", [9, 0])
def test_c2_refused_after_a_positive_spend_solve(ledger, units):
    ledger.open_problem("i.S0C0", 4)
    _solve(ledger, "i.S0C0", units)
    if units == 0:  # a zero-spend solve keeps the first-budget state (2.7)
        ledger.open_composite("c1d", MEMBERS)
        return
    before = _lake(ledger)
    with pytest.raises(LedgerError, match="positive-spend"):
        ledger.open_composite("c1d", MEMBERS)
    assert _lake(ledger) == before


@pytest.mark.parametrize(
    "members, match",
    [
        ((("ii.xor", 4), ("c1d", 32)), "at least two parts"),
        ((("ii.xor", 4), ("ii.xor", 4), ("c1d", 32)), "distinct"),
        ((("percept", 4), ("ii.twin", 4), ("c1d", 32)), "standing"),
        ((("ii.xor", 4), ("ii.twin", 4), ("c1d", 60)), "n_codes"),
    ],
)
def test_c3_refusals_write_nothing(ledger, members, match):
    before = _lake(ledger)
    with pytest.raises(LedgerError, match=match):
        ledger.open_composite(members[-1][0], members)
    assert _lake(ledger) == before


def test_c3_member_already_open_and_second_composite_refused(ledger):
    ledger.open_problem("ii.twin", 4)
    with pytest.raises(LedgerError, match="already open"):
        ledger.open_composite("c1d", MEMBERS)
    other = Ledger(ledger._path.parent / "b.bin", ledger.values)
    other.open_composite("c1d", MEMBERS)
    with pytest.raises(LedgerError, match="one composite"):
        other.open_composite("ac1d", (("i.S0C0", 4), ("i.S1C0", 4), ("ac1d", 32)))


def test_c4_baseline_counts_a_composite_once_as_its_summed_spend(ledger):
    ledger.open_composite("c1d", MEMBERS)
    _solve(ledger, "ii.xor", 45)
    assert ledger.baseline() is None
    _solve(ledger, "ii.twin", 18)
    assert ledger.baseline() is None
    _solve(ledger, "c1d", 1)
    assert ledger.baseline() == 64


def test_c4_median_with_a_plain_entry(tmp_path, monkeypatch):
    monkeypatch.setattr(tp, "BETA", None)
    led = Ledger(tmp_path / "lake.bin", BudgetValues(first=52, beta=2.0))
    led.open_composite("c1d", MEMBERS)
    for pid, u in (("ii.xor", 45), ("ii.twin", 18), ("c1d", 1)):
        _solve(led, pid, u)
    led.open_problem("i.S0C0", 4)
    _solve(led, "i.S0C0", 10)
    assert led.baseline() == statistics.median([64, 10])


def test_c5_g5_order_members_run_under_first_and_open_problem_is_a_no_op(ledger):
    ledger.open_composite("c1d", MEMBERS)
    _solve(ledger, "ii.xor", 45)
    before = _lake(ledger)
    for pid, n in MEMBERS[1:]:
        assert ledger.open_problem(pid, n).budget == 52
        assert ledger.budget_for(pid, n) == 52
    assert _lake(ledger) == before


def test_c6_a_plain_open_after_a_member_solved_still_needs_beta(ledger):
    ledger.open_composite("c1d", MEMBERS)
    _solve(ledger, "ii.xor", 45)
    before = _lake(ledger)
    with pytest.raises(ValueError) as error:
        ledger.open_problem("i.S0C0", 4)
    assert str(error.value) == REFUSAL
    assert _lake(ledger) == before


def test_c7_restart_folds_the_same(ledger):
    ledger.open_composite("c1d", MEMBERS)
    _solve(ledger, "ii.xor", 45)
    again = Ledger(ledger._path, ledger.values)
    assert again.composite("c1d") == ledger.composite("c1d")
    assert [again.ledger(p).budget for p, _ in MEMBERS] == [52, 52, 52]
    assert again.baseline() is None
    with pytest.raises(ValueError, match="BETA is unset"):
        again.open_problem("i.S0C0", 4)


def test_c7b_torn_composite_refuses_every_further_open(ledger):
    # a crash after the composite row and the first member's open row
    ledger._append_raw(
        {"kind": "composite", "composite_id": "c1d", "members": ["ii.xor", "ii.twin", "c1d"]}
    )
    ledger._write("ii.xor", "open", budget=52, baseline=None, n_codes=4, composite="c1d")
    with pytest.raises(LedgerError, match="COMPOSITE_TORN"):
        ledger.open_problem("i.S0C0", 4)
    with pytest.raises(LedgerError, match="COMPOSITE_TORN"):
        ledger.baseline()


def test_c7b_open_row_naming_a_missing_composite_is_torn(ledger):
    ledger._write("ii.xor", "open", budget=52, baseline=None, n_codes=4, composite="c1d")
    with pytest.raises(LedgerError, match="COMPOSITE_TORN"):
        ledger.open_problem("i.S0C0", 4)


def test_c8_bind_tie(ledger):
    parts = {"parts": ["ii.xor", "ii.twin"], "offsets": [2, 2]}
    factory = {"problem_id": "c1d", "composite": parts}
    gl.composite_bind_check(ledger, "c1d", factory)  # no row yet: untouched
    ledger.open_composite("c1d", MEMBERS)
    gl.composite_bind_check(ledger, "c1d", factory)
    bad = {**factory, "composite": {"parts": ["ii.twin", "ii.xor"], "offsets": [2, 2]}}
    with pytest.raises(LedgerError, match="COMPOSITE_BUDGET_MISMATCH"):
        gl.composite_bind_check(ledger, "c1d", bad)
    gl.composite_bind_check(None, "c1d", bad)  # no ledger: untouched


def test_c8_the_live_door_calls_the_bind_tie():
    text = (SRC / "engine" / "brain.py").read_text(encoding="utf-8")
    assert "composite_bind_check(" in text


def test_c9_open_composite_has_no_caller_outside_the_allow_list():
    # readout/taught_problems.py: compose_preflight's REFUSAL probes only (G2 2.19.8 item 1), on a scratch
    # ledger; each call must raise COMPOSE_PARTS / COMPOSE_AS_PART (pre-existing on the PR 95 line).
    allowed = {
        "growth/growth_loop.py",
        "instruments/g5_part_d2.py",
        "readout/taught_problems.py",
    }
    callers = set()
    for path in SRC.rglob("*.py"):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        rel = path.relative_to(SRC).as_posix()
        # readout/taught_problems.py: only the lambdas of compose_preflight's REFUSAL probes (G2
        # 2.19.8 item 1, a scratch ledger, each must raise COMPOSE_PARTS / COMPOSE_AS_PART)
        # are exempt
        exempt = set()
        if rel == "readout/taught_problems.py":
            for fn in ast.walk(tree):
                if isinstance(fn, ast.FunctionDef) and fn.name == "compose_preflight":
                    for lam in ast.walk(fn):
                        if isinstance(lam, ast.Lambda):
                            exempt |= {id(n) for n in ast.walk(lam)}
        for node in ast.walk(tree):
            if isinstance(node, ast.Attribute) and node.attr == "open_composite":
                if id(node) not in exempt:
                    callers.add(rel)
    assert callers <= allowed, callers - allowed


def test_c10_a_ledger_without_composite_rows_is_unchanged(tmp_path, monkeypatch):
    monkeypatch.setattr(tp, "BETA", None)
    led = Ledger(tmp_path / "lake.bin", BudgetValues(first=52, beta=1.5))
    spends = []
    for pid, units in (("a", 10), ("b", 0), ("c", 30), ("d", 7)):
        rec = led.open_problem(pid, 4)
        positive = [s for s in spends if s > 0]
        assert rec.budget == (52 if not positive else 1.5 * statistics.median(positive))
        _solve(led, pid, units)
        spends.append(units)
        assert led.baseline() == (
            statistics.median([s for s in spends if s > 0]) if any(spends) else None
        )


def test_c8b_the_door_call_sits_inside_the_composite_bind_branch():
    tree = ast.parse((SRC / "engine" / "brain.py").read_text(encoding="utf-8"))
    hits = []
    for node in ast.walk(tree):
        if isinstance(node, ast.If) and "composite" in ast.unparse(node.test):
            test = ast.unparse(node.test)
            if "op == 'bind'" in test or 'op == "bind"' in test:
                for sub in ast.walk(node):
                    if isinstance(sub, ast.Call) and getattr(sub.func, "id", "") == (
                        "composite_bind_check"
                    ):
                        hits.append(test)
    assert hits, "composite_bind_check is not called inside the composite bind branch"


def test_c11_readiness_needs_beta_once_a_member_solved(ledger):
    learner = tp.canonical_incumbent(9900)
    adapter = gl.CanonicalGrowthAdapter(learner, tp.PROBLEMS["ii.xor"], seed=9900)
    ledger.open_composite("c1d", MEMBERS)
    assert "source-owned BETA baseline" not in adapter.readiness(ledger=ledger)
    _solve(ledger, "ii.xor", 45)
    assert ledger.baseline() is None
    assert "source-owned BETA baseline" in adapter.readiness(ledger=ledger)


def test_c12_beta_set_member_solved_composite_not_whole_refuses_a_plain_open(tmp_path, monkeypatch):
    monkeypatch.setattr(tp, "BETA", None)
    led = Ledger(tmp_path / "lake.bin", BudgetValues(first=52, beta=2.0))
    led.open_composite("c1d", MEMBERS)
    _solve(led, "ii.xor", 45)
    before = _lake(led)
    with pytest.raises(LedgerError, match="not whole"):
        led.open_problem("i.S0C0", 4)
    assert _lake(led) == before
