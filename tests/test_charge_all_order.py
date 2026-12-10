"""charge_all runs the parallel-eligible faculties first and the rest after them; the serial path
runs registration order (owed item 18, reviewer A at PR 59 bee886f3). The orders agree only if no
ineligible and eligible faculty touch the same state. Reds:
(1) production registers no faculty (no wire() call in src outside region_wiring.py), so there is
    nothing to compare today; the first registration reds here until this file compares serial and
    parallel charge_all state over TICKS ticks on a fixture brain with every registered faculty.
(2) a planted pair (ineligible writes, eligible reads, same state) is caught by that comparison."""

import ast
import pathlib
import types

import pytest

from snn_data_lake.infra import region_wiring as rw

TICKS = 5


def _serial_vs_parallel(entries, make_state):
    out = []
    for parallel in (False, True):
        state = make_state()
        saved = list(rw._WIRED)
        rw._WIRED[:] = entries
        try:
            for n in range(TICKS):
                rw.charge_all(state, {"cycle": n}, parallel=parallel)
        finally:
            rw._WIRED[:] = saved
        out.append(dict(vars(state)))
    return out


def _wire_calls(text):
    return [
        n.lineno
        for n in ast.walk(ast.parse(text))
        if isinstance(n, ast.Call)
        and (getattr(n.func, "id", None) == "wire" or getattr(n.func, "attr", None) == "wire")
    ]


def test_production_registers_no_faculty_yet():
    src = pathlib.Path(rw.__file__).resolve().parents[1]
    hits = {
        str(p.relative_to(src)): _wire_calls(p.read_text(encoding="utf-8"))
        for p in src.rglob("*.py")
        if p.name != "region_wiring.py"
    }
    assert {k: v for k, v in hits.items() if v} == {}, (
        "a faculty is registered in production: compare _serial_vs_parallel(<every registered "
        "faculty>, <fixture brain>) here before it lands"
    )


def test_the_static_red_fires_on_a_planted_wire_call():
    assert _wire_calls("from x import region_wiring as rw\nrw.wire('f', 'cortex', g)") == [2]
    assert _wire_calls("wire('f', 'cortex', g)") == [1]


@pytest.mark.skipif(rw.max_threads() < 2, reason="parallel path needs 2 workers")
def test_planted_order_dependency_is_caught():
    def ineligible(brain, ctx):  # registered first, so serial runs it first
        brain.v += 10

    def eligible(brain, ctx):  # parallel runs it before `ineligible`
        brain.v = brain.v * 2 + 1

    regions = rw.parallel_regions(["cortex", "amygdala"])
    assert len(regions) == 2
    entries = [
        ("ineligible", "brainstem", ineligible, "med", False),
        ("eligible", regions[0], eligible, "med", True),
        ("idle", regions[1], lambda b, c: None, "med", True),
    ]
    serial, parallel = _serial_vs_parallel(entries, lambda: types.SimpleNamespace(v=0))
    assert serial != parallel
