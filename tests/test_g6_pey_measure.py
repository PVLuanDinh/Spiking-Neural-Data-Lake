"""G6-PEY-MEASURE-PREREG-DRAFT-0102.md: the copies at a cut, the wake score, the twin's shortfalls.
Seed 12001 (spent dev seed): its first three refits that cut are at grower ticks 20, 40 and 60."""

import json
import os
from dataclasses import asdict

import pytest

from snn_data_lake.instruments import sleep_pruner_census as spc
from snn_data_lake.substrate.home import home, throwaway_home

TICKS = 170


def _run(arm="live", **kw):
    """-> (run, bytes of every file the brain's home holds at the end)."""
    with throwaway_home():
        run = spc.run_arm(12001, arm, ticks=TICKS, **kw)
        size = sum(os.path.getsize(os.path.join(d, f)) for d, _, fs in os.walk(home()) for f in fs)
    return run, size


@pytest.fixture(scope="module")
def pair():
    return _run(), _run(copies=True)


def test_same_equals_live_and_the_twin_matches_at_every_cut(pair):
    (_, _), (run, _) = pair
    cuts = [[t, n] for _, t, n in run.ey_cuts if n]
    assert len(cuts) >= 3 and [r[:2] for r in run.ey_copies] == cuts
    for _tick, _cut, rows, live, same, off, twin, equal in run.ey_copies:
        assert equal and same == live and rows > 0 and max(live, off, twin) <= rows


def test_the_copies_leave_no_trace_on_the_brain(pair):
    (bare, size), (run, size_copies) = pair
    a, b = asdict(bare), asdict(run)
    for rec in (a, b):
        rec.pop("ey_copies"), rec.pop("digest")
    assert a == b and size == size_copies  # end state, work counts, wake score, files


def test_the_wake_score_is_the_growers_own_and_every_cut_row_is_in_it(pair):
    (bare, _), (run, _) = pair
    rows, right, same_again, commonest = bare.wake
    assert 0 < right <= rows and 0 < same_again <= rows and 0 < commonest <= rows
    assert sum(r[2] for r in run.ey_copies) <= rows


def test_a_copy_that_differs_from_live_is_seen(monkeypatch):
    real = spc._ey_copy

    def nudged(engine):
        new = real(engine)
        new._readout_charge += 1e-9  # the smallest thing `_ey_state` reads
        return new

    monkeypatch.setattr(spc, "_ey_copy", nudged)
    run, _ = _run(copies=True)
    assert run.ey_copies and not any(r[-1] for r in run.ey_copies)


def test_a_twin_that_cuts_another_number_voids_the_run(monkeypatch):
    real = spc._ey_sabotage
    monkeypatch.setattr(
        spc, "_ey_sabotage", lambda sched, rec: real([[t, n - 1] for t, n in sched], rec)
    )
    with pytest.raises(RuntimeError, match="swallowed sleep faults.*grow"):
        _run(copies=True)


def test_a_copy_that_asks_the_gate_twice_voids_the_run(monkeypatch):
    real = spc.EyCopies.after

    def after(self, engine, refit, verdicts, cut):
        def twice(c):
            c._growth_gate(c.trajectory)
            return refit(c)

        return real(self, engine, twice, verdicts, cut)

    monkeypatch.setattr(spc.EyCopies, "after", after)
    with pytest.raises(RuntimeError, match="swallowed sleep faults.*grow"):
        _run(copies=True)


def test_a_copy_that_fails_on_a_wake_row_voids_the_run(monkeypatch):
    monkeypatch.setattr(spc, "_ey_copy", lambda e, real=spc._ey_copy: _deaf(real(e)))
    with pytest.raises(RuntimeError, match="failed on a wake row"):
        _run(copies=True)


def _deaf(engine):
    engine.buffer_cap = None  # read only when a percept is buffered
    return engine


@pytest.mark.parametrize("attr, value", [("full_history", True), ("admission", lambda *_: True)])
def test_an_engine_whose_twin_may_not_match_is_refused(attr, value):
    from snn_data_lake.growth.neurogenesis_engine import NeurogenesisSelfImprove

    eng = NeurogenesisSelfImprove(seed=1, device="cpu")
    setattr(eng, attr, value)
    with pytest.raises(RuntimeError, match="refused"):
        spc._ey_copy(eng)


def test_copies_are_for_the_live_arm_only():
    with pytest.raises(ValueError, match="live arm only"):
        spc.run_arm(12001, "ey_neuter", copies=True)


def test_a_short_twin_is_listed_with_its_reason():
    run, _ = _run("ey_sabotage", schedule=[[20, 999]])
    ((tick, missing, why),) = run.ey_short
    assert tick == 20 and 0 < missing < 999 and why == "too few units"
    assert run.sabotage_shortfall == missing


def test_a_shut_gate_is_named_as_the_reason(monkeypatch):
    from snn_data_lake.engine.brain import Brain

    monkeypatch.setattr(Brain, "_growth_gate_verdict", lambda self, trajectory: False)
    run, _ = _run("ey_sabotage", schedule=[[40, 1]])
    assert run.ey_short == [[40, 1, "gate shut"]]


def _driver():
    import importlib.machinery
    import importlib.util
    from pathlib import Path

    path = Path(__file__).parents[1] / "docs/handoff/g6-pey-0102/run_practice.py.txt"
    loader = importlib.machinery.SourceFileLoader("run_practice", str(path))
    mod = importlib.util.module_from_spec(importlib.util.spec_from_loader("run_practice", loader))
    loader.exec_module(mod)
    return mod


def _rows(twin_right=5, same_again=200, short=(), equal=True):
    """16 seeds, one cut of 20 rows each; OFF and live differ by -1, 0 or 1 answers in turn."""
    rows = {}
    for s in range(16):
        d = s % 3 - 1
        live = asdict(spc.ArmRun(seed=s, arm="live", ticks=900))
        live.update(wake=[450, 300 + d, same_again, 150], ey_cuts=[[44, 20, 1]])
        cop = {**live, "ey_copies": [[20, 1, 20, 12 + d, 12 + d, 12, twin_right - d, equal]]}
        off = {**live, "wake": [450, 300, 200, 150]}
        arms = {"live": live, "copies": cop, "off": off, "twin": {**live, "ey_short": list(short)}}
        rows[s] = {k: {"run": v, "seconds": 60} for k, v in arms.items()}
    return rows


def test_the_practice_opens_the_counted_read_only_when_every_gate_holds():
    read = _driver().read
    assert _driver().seeds_needed(2.9, 15) == 153  # the signed table
    good = read(_rows())
    assert good["R0_and_twin_rule_hold"] and good["off_beats_twin_at_the_cut"]
    assert not any("mean" in k or "minus" in k for k in good)
    json.dumps(good)  # it is saved as it is
    assert read(_rows(short=[[40, 1, "gate shut"]]))["R0_and_twin_rule_hold"]
    for bad in (
        _rows(twin_right=12),  # the worst cut costs nothing
        _rows(same_again=295),  # the grown model is worth little
        _rows(short=[[40, 1, "other"]]),
        _rows(equal=False),
    ):
        assert not read(bad)["counted_read_may_open"]
    assert good["counted_read_may_open"] == (max(good["seeds_needed"]) <= 300)


def test_the_driver_hands_the_twin_the_schedule_it_saved_from_live(monkeypatch, tmp_path):
    drv, calls = _driver(), []
    monkeypatch.setattr(spc, "landing_pin", lambda **_: {k: 1 for k in spc.FREEZE_KEYS})

    def run_arm(seed, arm, **kw):
        calls.append((arm, kw["schedule"], kw["copies"]))
        return spc.ArmRun(seed=seed, arm=arm, ticks=900, ey_cuts=[[44, 20, 2]])

    monkeypatch.setattr(spc, "run_arm", run_arm)
    freeze = tmp_path / "freeze.json"
    freeze.write_text(json.dumps({k: 1 for k in spc.FREEZE_KEYS}))
    for name in drv.ARMS:
        drv.one(freeze, tmp_path, 1, name)
    assert calls == [
        ("live", None, False),
        ("live", None, True),
        ("ey_neuter", None, False),
        ("ey_sabotage", [[20, 2]], False),
    ]
    rows = {n: json.loads((tmp_path / f"{n}_1.json").read_text()) for n in drv.ARMS}
    assert rows["twin"]["run"]["seed"] == 1 and "seconds" in rows["twin"]
