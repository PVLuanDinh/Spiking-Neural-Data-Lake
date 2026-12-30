"""Band-keyed growth stop (DESIGN specs/022-unified-brain-arc/evidence/
band-keyed-stop-DESIGN-1206.md r0, A+B CONFIRMED 2026-12-06 19:26Z; G10 rung C step 1). Planted
adapters in a throwaway lake: the band read is planted on the adapter's last diagnosis, exactly
where `capacity_certificate.diagnose(band_margin=True)` puts it (log["band_margin"])."""

import ast
import datetime
import importlib.util
import inspect
import subprocess
import sys
import types
from pathlib import Path

import pytest

from snn_data_lake.growth import growth_loop as gl
from snn_data_lake.growth.capacity_certificate import BAND_OVER_LEARNER
from snn_data_lake.growth.grown_code import GrownUnit, admit_rows
from snn_data_lake.growth.placement import DENSITY_ASSUMED_PER_MM2

ROOT = Path(__file__).resolve().parents[1]
VALUES = gl.BudgetValues(first=52, beta=1.5)
ADMISSION = gl.make_admission(
    site=(0.5 / 14, 1.5 / 4),
    centre_um=(0.0, 0.0),
    density_per_mm2=DENSITY_ASSUMED_PER_MM2,
    seed=9000,
)
USABLE_NEG = {
    "usable": True,
    "separable": False,
    "margin": -0.3,
    "normalised": -0.01,
    "over_band_current": 0,
}
USABLE_POS = {
    "usable": True,
    "separable": True,
    "margin": 0.4,
    "normalised": 0.02,
    "over_band_current": 0,
}


def _inner(stacked=True, out_band=True):
    cons = types.SimpleNamespace(_w_max=4.0)
    return types.SimpleNamespace(
        stack=types.SimpleNamespace(_cons=cons) if stacked else None,
        _g9_context={"out_band": True} if out_band else {},
    )


class Planted:
    """GrowthLoop's adapter surface with a planted kind and band read."""

    def __init__(self, kind, band=None, solve_after=None, **inner):
        self.kind, self.band, self.solve_after = kind, band, solve_after
        self.n, self.segment, self.learner, self.calls = 0, (), _inner(**inner), []

    def diagnose(self, band_margin=False):
        self.calls.append(band_margin)
        log = {} if self.band is None or not band_margin else {"band_margin": dict(self.band)}
        self.last_diagnosis = types.SimpleNamespace(kind=self.kind, log=log)
        return self.kind

    def admit(self, units, labels, ticket):
        self.n += len(units)
        self.segment = admit_rows(self.segment, units, labels, ticket)

    def attempt(self, epochs):
        return self.solve_after is not None and self.n >= self.solve_after


class NoKeyword(Planted):
    def diagnose(self):  # an adapter without the band keyword
        return self.kind


def _source():
    ids = iter(range(10**6))

    def source(n):
        return [
            GrownUnit(next(ids), (0.0,), 1.0, 12, -1 if i == n - 1 and n > 1 else 1, (0.0,))
            for i in range(n)
        ]

    return source


def _run(mod, adapter, lake, pid="p", **kw):
    ledger = mod.Ledger(lake, VALUES)
    loop = mod.GrowthLoop(
        adapter,
        pid,
        ledger,
        _source(),
        9,
        admission=ADMISSION,
        resolve_problem=lambda p: True,
        **kw,
    )
    rec = loop.run()
    return rec, ledger._problem_rows(pid), loop


def test_r_stop_box_identical_to_the_previous_build(tmp_path):
    """R-STOP-BOX-IDENTICAL: the default rule writes the same ledger rows as the build before the
    band stop (growth_loop.py at 280da1fa, loaded from git), with no band field."""
    src = subprocess.run(
        ["git", "show", "280da1fa:src/snn_data_lake/growth/growth_loop.py"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=True,
    ).stdout
    spec = importlib.util.spec_from_loader("growth_loop_280da1fa", loader=None)
    old = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = old
    try:
        exec(compile(src, "growth_loop_280da1fa.py", "exec"), old.__dict__)
        for kind, solve in (("CAPACITY", None), ("SEPARABLE", None), ("CAPACITY", 18)):
            new_rows = _run(
                gl,
                Planted(kind, solve_after=solve, out_band=False),
                tmp_path / f"n{kind}{solve}.bin",
            )[1]
            old_rows = _run(
                old,
                Planted(kind, solve_after=solve, out_band=False),
                tmp_path / f"o{kind}{solve}.bin",
            )[1]
            assert new_rows == old_rows
            assert not any({"stop_rule", "band_unread", "band_read"} & set(r) for r in new_rows)
    finally:
        sys.modules.pop(spec.name, None)


def test_r_stop_band_grows_on_a_box_separable_the_band_refuses(tmp_path):
    rec, rows, loop = _run(
        gl, Planted("SEPARABLE", USABLE_NEG), tmp_path / "l.bin", stop_rule="band"
    )
    assert rec.spend_units > 0
    assert loop.band_reads[0]["band_kind"] == gl.CAPACITY_IN_BAND


def test_r_stop_band_holds_on_a_separator_inside_the_band(tmp_path):
    rec, rows, loop = _run(
        gl, Planted("SEPARABLE", USABLE_POS), tmp_path / "l.bin", stop_rule="band"
    )
    assert rec.spend_units == 0 and rec.state == "LEARNING_RULE_DEFICIT"
    assert rec.attempts == gl.A_MAX
    assert {r["band_kind"] for r in loop.band_reads} == {gl.SEPARABLE_IN_BAND}


@pytest.mark.parametrize(
    "band,why",
    [
        ({"why": "NO BAND"}, "NO BAND"),
        ({"usable": False, "why": "box binding", "margin": 0.2}, "box binding"),
        (None, "no band read on this path"),
    ],
)
def test_r_stop_unread_never_admits_and_the_count_rises(tmp_path, band, why):
    rec, rows, loop = _run(gl, Planted("SEPARABLE", band), tmp_path / "l.bin", stop_rule="band")
    assert rec.spend_units == 0 and rec.state == "UNRESOLVED"
    attempts = [r for r in rows if r["op"] == "attempt"]
    assert [r["band_unread"] for r in attempts] == list(range(1, gl.A_MAX + 1))
    (state,) = [r for r in rows if r["op"] == "state"]
    assert state["band_unread"] == gl.A_MAX + 1  # the terminal pass read the band once more
    assert state["reason"] == f"band not read: {why}"


def test_r_stop_row_carries_the_rule_and_the_read(tmp_path):
    band = dict(USABLE_POS, over_band_current=2, label=BAND_OVER_LEARNER)
    rec, rows, loop = _run(gl, Planted("SEPARABLE", band), tmp_path / "l.bin", stop_rule="band")
    for r in [r for r in rows if r["op"] in ("attempt", "state")]:
        assert r["stop_rule"] == "band" and r["band_unread"] == 0
        read = r["band_read"]
        assert read["band_kind"] == gl.SEPARABLE_IN_BAND  # Q3: usable, labelled
        assert read["label"] == BAND_OVER_LEARNER and read["over_band_current"] == 2
        assert set(read) == {
            "band_kind",
            "margin",
            "normalised",
            "usable",
            "why",
            "over_band_current",
            "label",
        }


def test_band_stop_asks_for_the_band_read_and_other_kinds_pass_through(tmp_path):
    adapter = Planted("CAPACITY", USABLE_POS, solve_after=9)
    rec, rows, loop = _run(gl, adapter, tmp_path / "l.bin", stop_rule="band")
    assert rec.state == "SOLVED" and set(adapter.calls) == {True} and loop.band_reads == []


@pytest.mark.parametrize(
    "adapter,rule,match",
    [
        (NoKeyword("SEPARABLE"), "band", "diagnose takes band_margin="),
        (Planted("SEPARABLE", stacked=False), "band", "band stop needs a band"),
        (Planted("SEPARABLE", out_band=False), "band", "needs the population's out_band ON"),
        (Planted("SEPARABLE"), "box", 'needs stop_rule="band"'),
        (Planted("SEPARABLE"), "boxed", "stop_rule must be one of"),
    ],
)
def test_construction_refusals(tmp_path, adapter, rule, match):
    """R-STOP-ADAPTER, stack-OFF refused (A), and the pairing both ways (B)."""
    with pytest.raises((gl.LedgerError, ValueError), match=match):
        _run(gl, adapter, tmp_path / "l.bin", stop_rule=rule)


def test_band_stop_refuses_the_bound_posed_path(tmp_path):
    """A (19:33Z): the bound posed path computes no band read: "band" refuses it at construction."""
    adapter = Planted("SEPARABLE", USABLE_POS)
    adapter._engine_binding = object()
    with pytest.raises(gl.LedgerError, match="band read not built on this path"):
        _run(gl, adapter, tmp_path / "l.bin", stop_rule="band")


class SwitchesOn(Planted):
    """An OFF population switched ON before its first admission (after construction)."""

    def diagnose(self, band_margin=False):
        self.learner._g9_context["out_band"] = True
        return super().diagnose(band_margin)


def test_pairing_is_rechecked_at_every_pass(tmp_path):
    """B (19:33Z): a box loop whose population is switched ON before its first admission is refused
    at the next pass; nothing is admitted."""
    adapter = SwitchesOn("CAPACITY", out_band=False)
    ledger = gl.Ledger(tmp_path / "l.bin", VALUES)
    loop = gl.GrowthLoop(
        adapter, "p", ledger, _source(), 9, admission=ADMISSION, resolve_problem=lambda p: True
    )
    with pytest.raises(gl.LedgerError, match='needs stop_rule="band"'):
        loop.run()
    assert adapter.n == 0


def test_census_only_the_stop_reads_band_margin():
    """No other loop decision reads band_margin (DESIGN section 3)."""
    tree = ast.parse(inspect.getsource(gl))
    readers = {
        f.name
        for f in ast.walk(tree)
        if isinstance(f, ast.FunctionDef)
        and "band_margin" in ast.get_source_segment(inspect.getsource(gl), f)
        and not any(
            isinstance(g, ast.FunctionDef)
            and g is not f
            and "band_margin" in ast.get_source_segment(inspect.getsource(gl), g)
            for g in ast.walk(f)
        )
    }
    assert readers == {"_check_stop_rule", "_diag_kw", "_diagnose", "diagnose"}


def test_arm_learner_passes_the_band_keyword_through(monkeypatch):
    from snn_data_lake.instruments import growth_campaign as gc

    seen = []

    def fake(*a, **kw):
        seen.append(kw.get("band_margin", False))
        return types.SimpleNamespace(kind="SEPARABLE", log={})

    monkeypatch.setattr(gc.capacity_certificate, "diagnose", fake)
    arm = types.SimpleNamespace(
        segment=(),
        learner=types.SimpleNamespace(_g9_context=None),
        texts=[],
        labels=[],
        readings=[],
    )
    gc.ArmLearner.diagnose(arm, band_margin=True)
    gc.ArmLearner.diagnose(arm)
    assert seen == [True, False]


def test_the_stop_rule_p3_line_has_not_outlived_its_expiry():
    """P3 (DESIGN section 5): owner G3, dated 2026-12-06, expiry 2027-02-28 (A+B 2026-12-23)."""
    assert gl.STOP_RULE_P3_EXPIRES == "2027-02-28"
    assert datetime.date.today() <= datetime.date(2027, 2, 28), (
        "the stop_rule P3 line is past 2027-02-28: adopt it as default or delete it"
    )
