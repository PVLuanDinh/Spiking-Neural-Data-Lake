"""Growth-stop copy read driver (plan growth-stop-copy-read-PLAN-DRAFT-1205.md r1, section 7 reds).
Planted streams only; nothing here reads a home or is a measurement."""

import json
import random

import pytest

from snn_data_lake.instruments import growth_stop_copy_read  # promoted 2026-12-10 (P4c)

CFG = {"seed": 3, "refit_every": 20, "buffer_cap": 200, "eps_tol": 0.28, "T": 15}


def _driver():
    return growth_stop_copy_read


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


@pytest.mark.usefixtures("absolute_growth_stop")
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


# DATED 2026-12-11 (PR 23, landing compose report; A+B to confirm). Until the G3 tie-order fix
# bf9ca4581 (admission ranked by passes, float64 score, pool index) this stream listed NO block.
# Since then refit 0 lists ONE: absolute stops at 4 units (held-out 0.833), a3' adds one (5 units,
# held-out 1.0). Refit 0 fits n_tr = 14 pairs, which cannot be an exactly balanced 5-class fit, and
# the design (growth-stop-eps-design-1205.md 9.5) guarantees the a1 == a3 identity only on exactly
# balanced fits; the plan's "lists none" over-claimed that window. Re-pinned EXACTLY (one block, at
# refit 0, one unit), never as "any number of blocks"; refits 1-9 still list none.
@pytest.mark.usefixtures("landing_growth_live")  # R3: the landing's tie order, switched on
def test_a_balanced_5_class_stream_lists_one_block_on_the_landing_row():
    cr = _driver()
    _, rows = cr.twin_replay(_pairs(_percepts("bal5")), **CFG)
    s = cr.summary(rows)
    assert s["read"] == "READ" and s["refits_by_m"] == {5: len(rows)}
    assert s["blocked_stops"] == 1 and s["blocks"] == [[0, 1]]
    (blocked,) = [r for r in rows if r["block"]]
    assert blocked["refit"] == 0 and blocked["n_tr"] % 5 != 0
    assert blocked["units_a3"] == blocked["units_absolute"] + 1
    assert all(r["eps_stop_absolute"] for r in rows)  # the eps stop does fire here: not vacuous


def test_a_planted_a3_with_fewer_units_fails_the_read():
    cr = _driver()
    _, rows = cr.twin_replay(_pairs(_percepts("bal5")), **CFG)
    planted = [dict(rows[0], units_a3=rows[0]["units_absolute"] - 1, a3_fewer=True), *rows[1:]]
    s = cr.summary(planted)
    assert s["read"].startswith("FAILED") and s["a3_fewer"] == [0]


def test_a3_prime_does_not_stop_the_balanced_two_class_case_the_old_a3_stopped():
    """The finding (A+B 23:02Z): with m < 5 the un-amended a3 stopped where "absolute" did not (RMSE
    0.32 on a balanced 2-class target, centred ratio 0.64 < 0.7). Under a3' neither rule stops."""
    import torch

    from snn_data_lake.growth.ng_snn import NGSNN

    n = 100
    y = torch.tensor([i % 2 for i in range(n)])
    Y = torch.nn.functional.one_hot(y, 2).float()
    E = torch.full((n, 2), 0.32)
    yc = (Y - Y.mean(dim=0)).norm().item()
    assert E.norm().item() / yc < 0.7  # the centred condition alone would pass
    for rule in ("absolute", "a3"):
        m = NGSNN(eps_tol=0.28, device="cpu", stop_rule=rule)
        m.m = 2
        assert m._stop_reached(E, yc) is False, rule


def test_a3_prime_never_stops_where_absolute_does_not_for_m_2_to_20():
    """Property red over planted fits: for every m in 2..20 and residuals spanning both bars,
    a3' stopping implies "absolute" stopping."""
    import torch

    from snn_data_lake.growth.ng_snn import NGSNN

    g = torch.Generator().manual_seed(0)
    stops = only_absolute = 0
    for m in range(2, 21):
        y = torch.randint(0, m, (60,), generator=g)
        y[:m] = torch.arange(m)
        Y = torch.nn.functional.one_hot(y, m).float()
        yc = (Y - Y.mean(dim=0)).norm().item()
        rules = {}
        for rule in ("absolute", "a3"):
            rules[rule] = NGSNN(eps_tol=0.28, device="cpu", stop_rule=rule)
            rules[rule].m = m
        for k in range(200):
            scale = 0.02 + 0.6 * k / 200
            E = (Y - Y.mean(dim=0)) * scale + 0.01 * torch.randn(60, m, generator=g)
            if rules["a3"]._stop_reached(E, yc):
                stops += 1
                assert rules["absolute"]._stop_reached(E, yc), (m, scale)
            elif rules["absolute"]._stop_reached(E, yc):
                only_absolute += 1
        constant = Y - Y.mean(dim=0)  # the class-frequency predictor's residual (ratio 1)
        assert not rules["a3"]._stop_reached(constant, yc)
        only_absolute += rules["absolute"]._stop_reached(constant, yc)  # true from m = 13
    assert stops and only_absolute  # both directions exercised: the red is not vacuous


def test_the_driver_refuses_an_output_inside_the_live_home(tmp_path, monkeypatch):
    from snn_data_lake.substrate import home

    cr = _driver()
    lake = tmp_path / "home" / "brain_lake.bin"
    lake.parent.mkdir()
    lake.write_bytes(b"")
    monkeypatch.setattr(home, "knowledge_path", lambda: str(lake))
    with pytest.raises(SystemExit, match="outside the live home"):
        cr.main([str(lake), str(tmp_path / "out"), "--seed", "0", "--seed-source", "assumed: test"])
    assert not (tmp_path / "out").exists()
    with pytest.raises(SystemExit):  # no seed (or no seed source): refused before anything opens
        cr.main([str(tmp_path / "copy.bin"), str(tmp_path / "out2"), "--seed-source", "assumed"])
    assert not (tmp_path / "out2").exists()


def test_every_driver_row_carries_the_code_sha(tmp_path, monkeypatch):
    # A (23:07Z): a row is tied to its stop rule by the commit it ran from
    import json

    from snn_data_lake.substrate import home

    cr = _driver()
    monkeypatch.setattr(home, "knowledge_path", lambda: str(tmp_path / "home" / "x.bin"))
    copy_ = tmp_path / "copy.bin"
    copy_.write_bytes(b"")
    out = tmp_path / "out"
    with pytest.raises(SystemExit, match="not a lake file"):  # the walk refuses the empty copy
        cr.main([str(copy_), str(out), "--seed", "0", "--seed-source", "assumed: test"])
    rows = [json.loads(x) for x in (out / "copy-read.jsonl").read_text().splitlines()]
    assert rows  # the header row is written before the walk
    # and on a stream: every refit row and both summaries
    monkeypatch.setattr(cr, "_step11_walk", lambda: (None, 0))
    pairs = _pairs(_percepts("9505"))
    monkeypatch.setattr(cr, "pairs_from_copy", lambda path, cap: (pairs, 0, {}))
    out = tmp_path / "out2"
    cr.main([str(copy_), str(out), "--seed", "0", "--seed-source", "assumed: test"])
    more = [json.loads(x) for x in (out / "copy-read.jsonl").read_text().splitlines()]
    assert sum("refit" in r for r in more) > 2 and sum("role" in r for r in more) == 2
    for r in rows + more:
        assert len(r["code_sha"]) == 40 and isinstance(r["code_dirty"], bool)


def test_a_balanced_5_class_stream_lists_no_block():
    """R3 DISPOSITION (2026-12-16, ORACLE-ROUTE-R3-1216.md sec 4): under production flags (main's
    admission order) the balanced stream lists NO block again, as before bf9ca4581."""
    cr = _driver()
    _, rows = cr.twin_replay(_pairs(_percepts("bal5")), **CFG)
    s = cr.summary(rows)
    assert s["read"] == "READ" and s["refits_by_m"] == {5: len(rows)}
    assert s["blocked_stops"] == 0 and s["blocks"] == []
    # not vacuous: the eps stop fires on 9 of the 10 refits under production flags (cloud, R3)
    assert sum(bool(r["eps_stop_absolute"]) for r in rows) == 9 and len(rows) == 10
