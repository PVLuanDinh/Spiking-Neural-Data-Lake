"""One-grower T6, first step: taught problems posed on THE grower (one-grower-t6-fold-1205.md).

Scripted learners from `growth_loop.main`; throwaway lakes only.
"""

import pytest

from snn_data_lake.growth import growth_loop as gl
from snn_data_lake.growth.grower import AdmissionRefused, Grower, PerceptProblem
from snn_data_lake.growth.grown_code import GrownUnit, admit_rows
from snn_data_lake.growth.placement import DENSITY_FIXTURE_PER_MM2

VALUES = gl.BudgetValues(first=52, beta=1.5)
SCRIPTS = (("u", "CAPACITY", None), ("s", "SEPARABLE", None), ("x", "CAPACITY", 18))


class _Scripted:
    def __init__(self, kind, solve_after):
        self.kind, self.solve_after, self.n, self.segment = kind, solve_after, 0, ()

    def diagnose(self):
        return self.kind

    def admit(self, units, labels, ticket):
        self.n += len(units)
        self.segment = admit_rows(self.segment, units, labels, ticket)

    def attempt(self, epochs):
        return self.solve_after is not None and self.n >= self.solve_after


class _Engine:
    def __init__(self, ledger):
        self.unit_ledger = ledger


def _loops(ledger):
    ids = iter(range(10**6))

    def source(n):
        return [
            GrownUnit(next(ids), (0.0,), 1.0, 12, -1 if i == n - 1 and n > 1 else 1, (0.0,))
            for i in range(n)
        ]

    admission = gl.make_admission(
        site=(0.5 / 14, 1.5 / 4),
        centre_um=(0.0, 0.0),
        density_per_mm2=DENSITY_FIXTURE_PER_MM2,
        seed=9000,
    )
    return [
        gl.GrowthLoop(
            _Scripted(kind, after),
            pid,
            ledger,
            source,
            9,
            admission=admission,
            resolve_problem=lambda p: True,
        )
        for pid, kind, after in SCRIPTS
    ]


def test_scripted_runs_through_the_grower_write_the_rows_the_bare_loops_write(tmp_path):
    bare = gl.Ledger(tmp_path / "bare.bin", VALUES)
    states = [loop.run().state for loop in _loops(bare)]
    held = gl.Ledger(tmp_path / "held.bin", VALUES)
    grower = Grower(PerceptProblem(_Engine(held)))
    for loop in _loops(held):
        grower.pose(loop)
    assert [grower.run(pid).state for pid, _, _ in SCRIPTS] == states
    assert states == ["UNSOLVED", "LEARNING_RULE_DEFICIT", "SOLVED"]
    assert held.rows() == bare.rows() and len(bare.rows()) > 0
    assert set(grower.problems) == {"percept", "u", "s", "x"}


def test_a_loop_on_another_ledger_or_a_held_id_is_refused(tmp_path):
    held = gl.Ledger(tmp_path / "held.bin", VALUES)
    grower = Grower(PerceptProblem(_Engine(held)))
    with pytest.raises(AdmissionRefused):
        grower.pose(_loops(gl.Ledger(tmp_path / "other.bin", VALUES))[0])
    with pytest.raises(AdmissionRefused):  # a second ledger OBJECT over the grower's own store
        grower.pose(_loops(gl.Ledger(tmp_path / "held.bin", VALUES))[0])
    with pytest.raises(AdmissionRefused):
        Grower(PerceptProblem(_Engine(None))).pose(_loops(held)[0])
    first = _loops(held)[0]
    grower.pose(first)
    with pytest.raises(AdmissionRefused):
        grower.pose(_loops(held)[0])
    first.problem_id = "percept"
    with pytest.raises(AdmissionRefused):
        Grower(PerceptProblem(_Engine(held))).pose(first)


def test_run_refuses_the_standing_percept_problem_and_an_unposed_id(tmp_path):
    grower = Grower(PerceptProblem(_Engine(gl.Ledger(tmp_path / "held.bin", VALUES))))
    for pid in ("percept", "nope"):
        with pytest.raises(AdmissionRefused):
            grower.run(pid)


def test_run_refuses_while_growth_is_refused_or_the_growth_gate_is_closed(tmp_path):
    held = gl.Ledger(tmp_path / "held.bin", VALUES)
    engine = _Engine(held)
    grower = Grower(PerceptProblem(engine))
    for loop in _loops(held):
        grower.pose(loop)
    engine.trajectory, engine._growth_gate = [], lambda trajectory: False
    with pytest.raises(AdmissionRefused):
        grower.run("x")
    engine._growth_gate, engine.growth_refused = (lambda trajectory: True), "restore refused"
    with pytest.raises(AdmissionRefused):
        grower.run("x")
    assert held.rows() == []  # a refused run writes nothing
    engine.growth_refused = None
    assert grower.run("x").state == "SOLVED"
