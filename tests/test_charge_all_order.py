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
        saved = list(rw._WIRED), list(rw._CHARGE_EMA), list(rw._CHARGE_EFF)
        rw._WIRED[:] = entries
        try:
            for n in range(TICKS):
                rw.charge_all(state, {"cycle": n}, parallel=parallel)
        finally:
            rw._WIRED[:], rw._CHARGE_EMA[:], rw._CHARGE_EFF[:] = saved
        out.append(dict(vars(state)))
    return out


def _registry_uses(text):
    """Lines that call or import `wire`, name `_WIRED`, or reach either by getattr string."""
    names = {"wire", "_WIRED"}
    hits = []
    for n in ast.walk(ast.parse(text)):
        if isinstance(n, ast.ImportFrom) and any(a.name in names for a in n.names):
            hits.append(n.lineno)
        elif isinstance(n, ast.Name) and n.id in names:
            hits.append(n.lineno)
        elif isinstance(n, ast.Attribute) and n.attr in names:
            hits.append(n.lineno)
        elif (
            isinstance(n, ast.Call)
            and getattr(n.func, "id", None) == "getattr"
            and len(n.args) > 1
            and getattr(n.args[1], "value", None) in names
        ):
            hits.append(n.lineno)
    return sorted(set(hits))


def test_production_registers_no_faculty_yet():
    root = pathlib.Path(__file__).resolve().parents[1]
    skip = {root / "tests", root / ".git", root / ".venv-lake", root / "docs"}
    hits = {}
    for p in root.rglob("*.py"):
        if p.name == "region_wiring.py" or any(d in p.parents for d in skip):
            continue
        try:
            found = _registry_uses(p.read_text(encoding="utf-8"))
        except SyntaxError:
            continue
        if found:
            hits[str(p.relative_to(root))] = found
    assert hits == {}, (
        "a faculty is registered outside tests: compare _serial_vs_parallel(<every registered "
        "faculty>, <fixture brain>) here before it lands"
    )


@pytest.mark.parametrize(
    "planted",
    [
        "from snn_data_lake.infra import region_wiring as rw\nrw.wire('f', 'cortex', g)",
        "wire('f', 'cortex', g)",
        "from snn_data_lake.infra.region_wiring import wire",
        "from snn_data_lake.infra import region_wiring as rw\nrw._WIRED.append(x)",
        "getattr(rw, 'wire')('f', 'cortex', g)",
        "getattr(rw, '_WIRED').append(x)",
    ],
)
def test_the_static_red_fires_on_a_planted_registration(planted):
    assert _registry_uses(planted)


def _two_workers(monkeypatch):
    monkeypatch.setattr(rw, "max_threads", lambda: 2)


def test_planted_order_dependency_is_caught(monkeypatch):
    _two_workers(monkeypatch)  # the parallel path runs on any host, never skipped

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
