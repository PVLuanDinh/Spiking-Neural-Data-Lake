"""Growth-stop copy read driver (plan growth-stop-copy-read-PLAN-DRAFT-1205.md r1, section 7 reds).
Planted streams only; nothing here reads a home or is a measurement."""

import importlib.util
import json
import random
from pathlib import Path

import pytest

DRIVER = (
    Path(__file__).resolve().parents[1]
    / "specs/022-unified-brain-arc/evidence/growth_stop_copy_read_1205.py"
)
CFG = {"seed": 3, "refit_every": 20, "buffer_cap": 200, "eps_tol": 0.28, "T": 15}


def _driver():
    spec = importlib.util.spec_from_file_location("growth_stop_copy_read", DRIVER)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _percepts(kind, n=201, d=8, seed=0):
    """(features, category) per percept; a pair is (percept t-1, category t)."""
    r = random.Random(seed)
    out = []
    for t in range(n):
        if kind == "9505":  # 95/5 after a constant unit (design 10.3)
            c, x = (2 if r.random() < 0.05 else 1), [r.random() for _ in range(d)]
        else:  # balanced 5-class, the next category readable from the percept
            c = t % 5
            x = [1.0 if i == (t + 1) % 5 else 0.0 for i in range(5)]
            x += [r.random() * 0.05 for _ in range(d - 5)]
        out.append((x, c))
    return out


def _pairs(percepts):
    return [(percepts[i - 1][0], percepts[i][1]) for i in range(1, len(percepts))]


def _bytes(engine):
    m = engine._model
    return json.dumps(
        {
            "W": m.W.tolist(),
            "b": m.b.tolist(),
            "beta": m.beta.tolist(),
            "trajectory": engine.trajectory,
            "units": engine.grown_units,
        },
        sort_keys=True,
        default=repr,
    )


def test_the_twins_absolute_path_reproduces_a_fresh_engine_byte_for_byte():
    """Red 1: the twinned run equals the same loop with no twin, AND a fresh engine fed through its
    own `observe` + `tick` (W, b, beta, trajectory, unit count after every refit)."""
    from snn_data_lake.growth.neurogenesis_engine import NeurogenesisSelfImprove

    cr = _driver()
    for kind in ("9505", "bal5"):
        percepts = _percepts(kind)
        twinned, rows = cr.twin_replay(_pairs(percepts), **CFG)
        plain, _ = cr.twin_replay(_pairs(percepts), twin=False, **CFG)
        fresh = NeurogenesisSelfImprove(
            refit_every=CFG["refit_every"],
            buffer_cap=CFG["buffer_cap"],
            eps_tol=CFG["eps_tol"],
            T=CFG["T"],
            seed=CFG["seed"],
            device="cpu",
        )
        fresh.observe(*percepts[0])
        for x, c in percepts[1:]:
            fresh.observe(x, c)
            fresh.tick()
        assert rows and _bytes(twinned) == _bytes(plain) == _bytes(fresh), kind


def test_a_planted_9505_stream_after_a_constant_unit_lists_its_blocks():
    cr = _driver()
    _, rows = cr.twin_replay(_pairs(_percepts("9505")), **CFG)
    s = cr.summary(rows)
    assert s["read"] == "READ" and s["blocked_stops"] > 0
    assert all(
        r["eps_stop_absolute"] and r["units_a3"] > r["units_absolute"] for r in rows if r["block"]
    )
    assert all(n > 0 for _, n in s["blocks"]) and s["refits_by_m"] == {3: len(rows)}


def test_a_balanced_5_class_stream_lists_no_block():
    cr = _driver()
    _, rows = cr.twin_replay(_pairs(_percepts("bal5")), **CFG)
    s = cr.summary(rows)
    assert s["read"] == "READ" and s["blocked_stops"] == 0 and s["refits_by_m"] == {5: len(rows)}
    assert all(r["eps_stop_absolute"] for r in rows)  # the eps stop does fire here: not vacuous


def test_a_planted_a3_with_fewer_units_fails_the_read():
    cr = _driver()
    _, rows = cr.twin_replay(_pairs(_percepts("bal5")), **CFG)
    planted = [dict(rows[0], units_a3=rows[0]["units_absolute"] - 1, a3_fewer=True), *rows[1:]]
    s = cr.summary(planted)
    assert s["read"].startswith("FAILED") and s["a3_fewer"] == [0]


def test_finding_below_five_classes_a3_can_stop_before_absolute():
    """FINDING for A+B (not a design claim): with m < 5, a3's first condition is LOOSER than
    "absolute" (eps x sqrt(5/m) > eps), so a residual with RMSE 0.32 on a balanced 2-class target
    stops a3 (ratio 0.64 < 0.7) and not "absolute"; plan 3.6's "fewer units = bug" holds only for
    m >= 5."""
    import torch

    from snn_data_lake.growth.ng_snn import NGSNN

    n = 100
    y = torch.tensor([i % 2 for i in range(n)])
    Y = torch.nn.functional.one_hot(y, 2).float()
    E = torch.full((n, 2), 0.32)
    yc = (Y - Y.mean(dim=0)).norm().item()
    for rule, stops in (("absolute", False), ("a3", True)):
        m = NGSNN(eps_tol=0.28, device="cpu", stop_rule=rule)
        m.m = 2
        assert m._stop_reached(E, yc) is stops


def test_the_driver_refuses_an_output_inside_the_live_home(tmp_path, monkeypatch):
    from snn_data_lake.substrate import home

    cr = _driver()
    lake = tmp_path / "home" / "brain_lake.bin"
    lake.parent.mkdir()
    lake.write_bytes(b"")
    monkeypatch.setattr(home, "knowledge_path", lambda: str(lake))
    with pytest.raises(SystemExit, match="outside the live home"):
        cr.main([str(lake), str(tmp_path / "out"), "--seed", "0"])
    assert not (tmp_path / "out").exists()
