"""G3 2.8 / D-G2-10: the SEQUENCE reading's runner ((ii) then (i) S0C1 on one ledger chain), on
scripted arms. Fixtures only: no seed is read and beta here is a planted value, never G3's."""

from snn_data_lake.growth.grown_code import GrownUnit, admit_rows
from snn_data_lake.growth.growth_loop import BudgetValues, Ledger, make_admission
from snn_data_lake.growth.placement import DENSITY_FIXTURE_PER_MM2
from snn_data_lake.instruments import growth_campaign as gc
from snn_data_lake.readout import taught_problems as tp

SEED = 9000


class _Arm:
    """A scripted arm: solves once `solve_at` units are admitted (None: never)."""

    hold_outputs = False

    def __init__(self, pid, solve_at):
        self.problem, self.seed, self.solve_at = tp.PROBLEMS[pid], SEED, solve_at
        self.segment, self.readings = (), []

    def diagnose(self):
        self.readings.append({"kind": "CAPACITY", "size": len(self.segment)})
        return "CAPACITY"

    def admit(self, units, labels, ticket):
        self.segment = admit_rows(self.segment, units, labels, ticket)

    def attempt(self, epochs):
        return self.solve_at is not None and len(self.segment) >= self.solve_at

    def future_solved(self):
        return True


def _run(tmp_path, beta, first_at, second_at=9):
    path, ids = tmp_path / "sequence.bin", iter(range(10**6))

    def source(n):
        return [
            GrownUnit(next(ids), (0.0,), 1.0, 12, -1 if i == n - 1 else 1, (0.0,)) for i in range(n)
        ]

    solve_at = dict(zip(gc.SEQUENCE, (first_at, second_at), strict=True))
    return gc.sequence_outcome(
        lambda pid, first: _Arm(pid, solve_at[pid]),
        lambda: Ledger(path, BudgetValues(first=tp.FIRST_BUDGET, beta=beta)),
        path,
        source=source,
        admission=make_admission(
            site=(0.5 / 14, 1.5 / 4),
            centre_um=(0.0, 0.0),
            density_per_mm2=DENSITY_FIXTURE_PER_MM2,
            seed=SEED,
        ),
        epochs=1,
    ), Ledger(path, BudgetValues(first=tp.FIRST_BUDGET, beta=beta))


def test_the_second_budget_is_beta_times_the_first_spend_as_a_fresh_process_reads_it(tmp_path):
    out, ledger = _run(tmp_path, beta=1.5, first_at=18)
    assert out["state"] == "READ" and out["s_b"] == 18 == out["fresh_baseline"]
    assert out["budget"] == 27.0 and out["budget_is_beta_x_s_b"]
    assert ledger.ledger("i.S0C1").baseline_at_open == 18
    assert out["second"]["solved"] and out["second_spend"] == 9


def test_the_second_problem_pauses_at_its_beta_budget(tmp_path):
    """The red-bearing half: a second problem that needs more than beta x s_B never gets it."""
    out, ledger = _run(tmp_path, beta=1.5, first_at=18, second_at=36)
    assert out["budget"] == 27.0 and not out["second"]["solved"]
    assert out["second_spend"] == 27 and out["second_spend"] <= out["budget"]


def test_a_planted_wrong_budget_reds_the_check(tmp_path, monkeypatch):
    monkeypatch.setattr(gc, "fresh_baseline", lambda path: 9.0)  # a stale fold
    out, _ = _run(tmp_path, beta=1.5, first_at=18)
    assert out["state"] == "READ" and not out["budget_is_beta_x_s_b"]


def test_an_unsolved_first_problem_gives_no_baseline_and_opens_nothing(tmp_path):
    out, ledger = _run(tmp_path, beta=1.5, first_at=None)
    assert out["state"] == "NO_BASELINE" and "i.S0C1" not in ledger.problem_ids()


def test_with_beta_unset_the_second_problem_is_never_opened(tmp_path):
    out, ledger = _run(tmp_path, beta=None, first_at=18)
    assert out["state"] == "BETA_UNSET" and out["s_b"] == 18
    assert "i.S0C1" not in ledger.problem_ids()


def test_beta_is_assigned_only_in_taught_problems():
    """Beta is never a setting the brain can write: one module assigns the name, nothing sets it on
    the module from outside (draft rule section 9)."""
    import ast
    from pathlib import Path

    src = Path(gc.__file__).resolve().parents[1]
    writers, tp_name = [], "taught_problems"
    for p in src.rglob("*.py"):
        text = p.read_text(encoding="utf-8")
        if "BETA" not in text:
            continue
        for n in ast.walk(ast.parse(text)):
            targets = n.targets if isinstance(n, ast.Assign) else []
            targets += [n.target] if isinstance(n, (ast.AugAssign, ast.AnnAssign)) else []
            for t in (
                targets
            ):  # `x.BETA = ...` anywhere; a bare `BETA = ...` where the module is in reach
                own = (
                    isinstance(t, ast.Name) and "taught_problems" not in text and p.stem != tp_name
                )
                if getattr(t, "id", getattr(t, "attr", None)) == "BETA" and not own:
                    writers.append(p.relative_to(src).as_posix())
            if isinstance(n, ast.Call) and getattr(n.func, "id", None) == "setattr":
                if any(isinstance(a, ast.Constant) and a.value == "BETA" for a in n.args):
                    writers.append(p.relative_to(src).as_posix())
    assert writers == ["readout/taught_problems.py"]
