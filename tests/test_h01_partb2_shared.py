"""G4 Part B2 (shared partners): synthetic positions only, no H01 file."""

import numpy as np
import pytest

from snn_data_lake.instruments import h01_partb2_shared as b2
from snn_data_lake.instruments import h01_partb_tangential as pb


@pytest.fixture(scope="module")
def dom():
    src = pb._synthetic_pop(n=700, seed=3)
    return b2.make_domain(pb.make_pop_f4(src.xyz, src.layer, src.sign, d_max=b2.D_MAX_UM))


@pytest.fixture(scope="module")
def degrees(dom):
    rng = np.random.default_rng(5)
    return rng.gamma(2.0, 3.0, dom.n), rng.gamma(2.0, 3.0, dom.n)


@pytest.fixture(scope="module")
def world(dom, degrees):
    return b2.draw_world(dom, *degrees, seed=10050)


def _dense(dom, rows):
    s = np.zeros((dom.n, dom.n), bool)
    s[dom.i[rows], dom.j[rows]] = True
    return s | s.T


def test_domain_is_sorted_and_inside_the_shell(dom):
    assert len(dom.key) > 10_000 and (np.diff(dom.key) > 0).all()
    lat, rad = pb.f4_lat_rad(pb.f4_frame(dom.xyz), dom.i, dom.j)
    assert lat.max() < b2.D_MAX_UM and rad.max() <= pb.F4_SHELL_UM
    lo, hi = b2.LAT_EDGES[dom.lb], b2.LAT_EDGES[dom.lb + 1]
    assert ((lat >= lo) & (lat < hi)).all()


def test_domain_refuses_nanometres_and_another_reach():
    src = pb._synthetic_pop(n=50, seed=3)
    with pytest.raises(pb.t3.ArtifactRefused):
        pb.make_pop_f4(src.xyz * 1000.0, src.layer, src.sign, d_max=b2.D_MAX_UM)
    with pytest.raises(ValueError, match="d_max"):
        b2.make_domain(pb.make_pop_f4(src.xyz, src.layer, src.sign))


def test_edge_rows_drop_what_is_outside(dom):
    rows = np.array([5, 9, 40])
    pre, post = np.r_[dom.i[rows], 0], np.r_[dom.j[rows], 0]  # 0 -> 0 is never a pair
    assert b2.edge_rows(dom, pre, post).tolist() == rows.tolist()


def test_shared_counts_common_neighbours(dom, world):
    s = _dense(dom, world)
    want = (s.astype(int) @ s.astype(int))[dom.i, dom.j]
    assert np.array_equal(b2.shared(dom, b2.neighbours(dom, world)), want)


def test_near_shared_matches_its_definition_without_the_pairs_own_link(dom, world):
    s = b2.neighbours(dom, world)
    got = b2.near_shared(dom, s)
    d = np.linalg.norm(dom.xyz[:, None] - dom.xyz[None], axis=2)
    w = (d <= b2.NEAR_UM) & (d > 0)
    full = _dense(dom, world).astype(float)
    deg = full.sum(1)
    v = deg / np.maximum(w @ deg, 1e-9)
    pick = np.r_[world[:20], np.arange(0, len(dom.key), len(dom.key) // 20)]
    for row in pick:
        i, j = dom.i[row], dom.j[row]
        a = full.copy()
        a[i, j] = a[j, i] = (
            0.0  # the own link is out of both partner lists; v keeps the plain degrees
        )
        want = 0.5 * ((a[i] * v) @ (w @ a[j]) + (a[j] * v) @ (w @ a[i]))
        assert got[row] == pytest.approx(want, rel=1e-4, abs=1e-5)


def test_held_out_links_never_enter_a_covariate(dom, world):
    """RED for the leak: changing only held-out answers must leave the training fit unchanged."""
    y = np.zeros(len(dom.key), bool)
    y[world] = True
    train = b2.pair_folds(len(y), 10050) != 0
    z = y.copy()
    z[~train] = np.random.default_rng(0).random((~train).sum()) < 0.05
    a, b = b2._fold(dom, y, train), b2._fold(dom, z, train)
    assert (a["beta1"], a["beta2"]) == (b["beta1"], b["beta2"])
    assert not np.array_equal(a["gain1"], b["gain1"])


def test_fit_matches_its_margins(dom, world):
    f = b2.fit_rate(dom.i, dom.j, dom.base, dom.lb, b2.N_LAT, world, dom.n)
    mu = b2.rate(f, dom.i, dom.j, dom.base, dom.lb, 0.0)
    got = np.bincount(dom.lb, weights=mu, minlength=b2.N_LAT)
    want = np.bincount(dom.lb[world], minlength=b2.N_LAT)
    assert np.allclose(got, want, rtol=0.02, atol=0.5)
    assert f["beta"] == 0.0


def test_fit_that_does_not_settle_is_refused(dom, world, monkeypatch):
    monkeypatch.setattr(b2, "SWEEPS", 1)
    with pytest.raises(b2.NotConverged):
        b2.fit_rate(dom.i, dom.j, dom.base, dom.lb, b2.N_LAT, world, dom.n)


def test_a_tighter_stop_gives_the_same_answer(dom, world, monkeypatch):
    """RED for a fit that stops early: the second arm would gain from extra sweeps alone."""
    y = np.zeros(len(dom.key), bool)
    y[world] = True
    train = b2.pair_folds(len(y), 10050) != 0
    a = b2._fold(dom, y, train)
    monkeypatch.setattr(b2, "TOL", 1e-5)
    monkeypatch.setattr(b2, "SWEEPS", 500)
    b = b2._fold(dom, y, train)
    assert a["beta1"] == pytest.approx(b["beta1"], abs=2e-3)
    assert a["beta2"] == pytest.approx(b["beta2"], abs=2e-3)
    assert a["gain1"].sum() == pytest.approx(b["gain1"].sum(), abs=1.0)


def test_planted_bonus_is_seen_and_its_absence_is_not(dom, degrees, world):
    flat = b2.score_unit(dom, world, 10050)
    bonus = b2.score_unit(dom, b2.draw_world(dom, *degrees, seed=10051, beta=0.5), 10051)
    assert bonus["beta1"] > flat["beta1"] + 0.1 and bonus["beta2"] > flat["beta2"] + 0.1
    assert bonus["gain1"] > flat["gain1"] + 10
    assert bonus["gain1"] == pytest.approx(sum(bonus["gain1_blocks"]))
    hubs = b2._hubs(dom, np.isin(np.arange(len(dom.key)), world))
    assert 0 < hubs.mean() < 0.03 and "gain2_hubs" in bonus  # 1 % of units touch about 2 % of pairs


def test_planted_worlds_keep_the_degrees(dom, degrees):
    for kw in ({}, {"beta": 0.5}, {"strength": 2.0}, {"strength": 2.0, "family": "both"}):
        rows = b2.draw_world(dom, *degrees, seed=10052, **kw)
        got = np.bincount(dom.i[rows], minlength=dom.n)
        assert np.corrcoef(got, degrees[0])[0, 1] > 0.7
        assert len(rows) == pytest.approx(degrees[0].sum(), rel=0.15)


def test_the_same_seed_gives_the_same_world(dom, degrees, world):
    assert np.array_equal(world, b2.draw_world(dom, *degrees, seed=10050))


# ---- bars, reading, planted record, the read's locks ---------------------------------------------


def _u(name, role, strength, seed, gain1, beta1, gain_s, gain2, beta2, beta=0.0):
    keys = ("name", "role", "strength", "seed", "gain1", "beta1", "gain_s", "gain2", "beta2")
    vals = (name, role, strength, seed, gain1, beta1, gain_s, gain2, beta2)
    return dict(zip(keys, vals, strict=True)) | {
        "beta": beta,
        "converged": True,
        "family": "both" if name.startswith("M") else "axon",
    }


def _plan_units(seeds, bonus_scale=1.0):
    """A stand-in planted stage whose numbers sit where the development worlds put them."""
    out = []
    for (row, seed), z in zip(b2.planted_jobs(), np.tile([-1, 0, 1, 0], len(seeds)), strict=False):
        v, b = row.strength, row.beta * bonus_scale
        out.append(
            _u(
                row.name,
                row.role,
                v,
                seed,
                -20 + 25 * v**2.3 + 1300 * b + 4 * z,
                0.02 + 0.09 * v + b + 0.004 * z,
                -1450 + 250 * v**2 + 20 * z,
                -5 + 15 * v**1.5 + 900 * b + 4 * z,
                0.01 + 0.035 * v + b + 0.004 * z,
                row.beta,
            )
        )
    return out


@pytest.fixture
def claimed(monkeypatch):
    n = sum(r.n for r in b2.PLAN)
    monkeypatch.setattr(b2, "PLANTED_SEEDS", tuple(range(20000, 20000 + n)))
    monkeypatch.setattr(b2, "H01_SEEDS", tuple(range(10090, 10098)))
    return b2.PLANTED_SEEDS


def test_tolerance_bound_covers():
    rng = np.random.default_rng(0)
    hit = [b2.upper_bound(rng.normal(size=8)) > 1.6449 for _ in range(4000)]
    assert np.mean(hit) == pytest.approx(0.95, abs=0.015)


def test_reading_reaches_every_outcome(claimed):
    b = b2.bars(_plan_units(claimed))
    far = 1e6

    def read(gain1=400, gain_s=-1450, gain2=70):
        return b2.reading([_u("x", "", 0, 0, gain1, 0.3, gain_s, gain2, 0.25)], b)

    assert (
        b["null1"] == 0.0
    )  # a negative gain is never a bonus, however negative the null worlds are
    assert read() == "PASS"
    assert read(gain1=-1) == "RED_NO_BONUS"
    assert read(gain2=5) == "NOT_SEPARATED"
    # the same gain passes in a tissue with no location effect and not in one with a strong one
    assert read(gain2=50) == "PASS" and read(gain2=50, gain_s=-300) == "NOT_SEPARATED"
    assert read(gain_s=far) == "NOT_SEPARATED_LOCATION_TOO_STRONG"
    bad = _u("x", "", 0, 0, 400, 0.3, -1450, 300, 0.25) | {"converged": False}
    assert b2.reading([bad], b) == "REFUSED_NO_CONVERGENCE"


def test_partitions_that_disagree_do_not_pass(claimed):
    b = b2.bars(_plan_units(claimed))
    wide = [
        _u("x", "", 0, s, 400 + s, 0.3, -1450, x, 0.2) for s, x in enumerate([2000.0] + [0.0] * 7)
    ]
    assert b2.reading(wide, b) == "NOT_SEPARATED"


def test_planted_stage_holds_and_each_failure_is_named(claimed):
    units = _plan_units(claimed)
    holds, seen, why = b2.planted_verdict(units)
    assert holds and not why and set(seen["N0_check"]) == {"RED_NO_BONUS"}
    holds, _, why = b2.planted_verdict(_plan_units(claimed, bonus_scale=0.0))
    assert not holds and any("missed" in w for w in why)
    _, _, why = b2.planted_verdict(_plan_units(claimed, bonus_scale=2.0))
    assert any("read as" in w for w in why)
    sneaky = [u | ({"gain2": 900.0} if u["name"] == "L2_check" else {}) for u in units]
    assert any("no bonus passed" in w for w in b2.planted_verdict(sneaky)[2])
    assert any("worlds, not" in w for w in b2.planted_verdict(units[:-1])[2])


def test_planted_record_is_tied_to_source_plan_and_seeds(claimed, monkeypatch):
    rec = {"identity": b2.identity(), "units": _plan_units(claimed)}
    assert b2.validate_planted(rec) == b2.bars(rec["units"])
    with pytest.raises(pb.ExposureRefused, match="source and plan"):
        b2.validate_planted(rec | {"identity": {}})
    with pytest.raises(pb.ExposureRefused, match="not the plan's"):
        b2.validate_planted(rec | {"units": rec["units"][1:]})
    with pytest.raises(pb.ExposureRefused, match="does not hold"):
        b2.validate_planted(rec | {"units": _plan_units(claimed, bonus_scale=0.0)})
    monkeypatch.setattr(b2, "PLANTED_SEEDS", (10090, *claimed[1:]))  # one of H01's own
    with pytest.raises(pb.ExposureRefused, match="kept for H01"):
        b2.planted_jobs()
    monkeypatch.setattr(b2, "PLANTED_SEEDS", tuple(range(10350, 10350 + len(claimed))))
    with pytest.raises(pb.ExposureRefused, match="spent"):
        b2.planted_jobs()


def test_the_claimed_seeds_fit_the_plan():
    """Board line 286: 176 seeds, 8 for H01 and one for each planted world, in plan order."""
    assert b2.H01_SEEDS == tuple(range(10358, 10366))
    jobs = b2.planted_jobs()
    assert [s for _, s in jobs] == [*range(10366, 10400), *range(261612, 261746)]
    assert len(jobs) == 168 and jobs[0][0].name == "N0_bar" and jobs[-1][0].name == "S0.2_L1"


def test_h01_read_stays_locked(claimed, monkeypatch, tmp_path):
    monkeypatch.setattr(b2, "H01_RECORD", tmp_path / "r.json")
    monkeypatch.setattr(b2, "H01_OPENED", tmp_path / "o.json")
    monkeypatch.setattr(pb.t3, "_verified", lambda *a: pytest.fail("the file was opened"))
    design = tmp_path / "design.md"
    design.write_text("x")
    monkeypatch.setattr(b2, "DESIGN", design)
    monkeypatch.setattr(pb.t3, "REPO", tmp_path)
    monkeypatch.setattr(b2, "identity", lambda: {"fixed": 1})
    rec = {"identity": b2.identity(), "units": _plan_units(claimed)}
    ok = {"A": "a", "B": "b", "planted_sha256": b2.record_sha(rec)}
    ok["design_sha256"] = pb._file_sha("design.md")
    with pytest.raises(pb.ExposureRefused, match="planted record"):
        b2.read_h01("f", None, ok)
    for broken in ({"B": ""}, {"design_sha256": "0"}, {"planted_sha256": "0"}):
        with pytest.raises(pb.ExposureRefused, match="signed"):
            b2.read_h01("f", rec, ok | broken)
    with pytest.raises(
        pytest.fail.Exception, match="opened"
    ):  # fully signed: the next step is the file
        b2.read_h01("f", rec, ok)
    monkeypatch.setattr(b2, "H01_SEEDS", None)
    with pytest.raises(pb.ExposureRefused, match="partition seeds"):
        b2.read_h01("f", rec, ok)
    for f in (b2.H01_RECORD, b2.H01_OPENED):
        f.write_text("{}")
        with pytest.raises(pb.ExposureRefused, match="single use"):
            b2.read_h01("f", rec, ok)
        f.unlink()


def test_a_read_that_dies_midway_is_spent(claimed, monkeypatch, tmp_path, dom, world):
    monkeypatch.setattr(b2, "H01_RECORD", tmp_path / "r.json")
    monkeypatch.setattr(b2, "H01_OPENED", tmp_path / "o.json")
    monkeypatch.setattr(b2, "DESIGN", pb.t3.REPO / "README.md")
    monkeypatch.setattr(b2, "validate_planted", lambda r: b2.bars(_plan_units(claimed)))
    graph = {"pre_idx": dom.i[world], "post_idx": dom.j[world]}  # planted links, not H01's
    monkeypatch.setattr(pb.t3, "_verified", lambda *a: (graph, "sha"))
    monkeypatch.setattr(b2, "load_domain", lambda p: (dom, None, None, "sha"))

    def die(*a):
        raise KeyboardInterrupt

    monkeypatch.setattr(b2, "score_unit", die)
    ok = {"A": "a", "B": "b", "planted_sha256": b2.record_sha({})}
    ok["design_sha256"] = pb._file_sha("README.md")
    with pytest.raises(KeyboardInterrupt):
        b2.read_h01("f", {}, ok)
    assert b2.H01_OPENED.exists() and not b2.H01_RECORD.exists()
    with pytest.raises(pb.ExposureRefused, match="single use"):
        b2.read_h01("f", {}, ok)


def test_a_rate_is_never_negative(dom, world):
    f = b2.fit_rate(dom.i, dom.j, dom.base, dom.lb, b2.N_LAT, world, dom.n) | {"beta": -0.5}
    assert b2.rate(f, dom.i, dom.j, dom.base, dom.lb, np.full(len(dom.i), 9.0)).min() == 0.0


@pytest.mark.parametrize("axis", [0, 1])
def test_the_second_family_also_moves_the_input_field(dom, axis):
    class OneAxis:  # the axon draws are 0; only the input field moves, along one axis
        calls = 0

        def normal(self, mean, sd, size):
            self.calls += 1
            out = np.zeros(size)
            if self.calls == 3:
                out[:, axis] = 50.0
            return out

    axon, both = (b2._offset_kernel(dom, 1.0, f, OneAxis()) for f in b2.FAMILIES)
    assert not np.allclose(axon, both)


@pytest.mark.parametrize("family", b2.FAMILIES)
def test_run_world_draws_the_family_its_row_names(dom, degrees, world, monkeypatch, family):
    drawn = {}

    def draw(dom, out_deg, in_deg, seed, beta=0.0, strength=0.0, family="axon"):
        drawn.update(seed=seed, beta=beta, strength=strength, family=family)
        return world

    monkeypatch.setattr(b2, "draw_world", draw)
    monkeypatch.setattr(b2, "score_unit", lambda dom, rows, seed: {})
    row = b2.PlanRow("x", 0.0, 2.0, 1, "offset_bar", family)
    assert b2.run_world(dom, *degrees, row, 10060)["family"] == family
    assert drawn == {"seed": 10060, "beta": 0.0, "strength": 2.0, "family": family}


@pytest.mark.parametrize("family", b2.FAMILIES)
def test_each_family_sets_its_own_bar(claimed, family):
    """RED for one family alone: a gain that clears only the other look-alike must not pass."""
    plain = _plan_units(claimed)
    raised = [
        u | ({"gain2": u["gain2"] + 200} if u["name"][0] in "LM" and u["family"] == family else {})
        for u in plain
    ]
    one = [_u("x", "", 0, 0, 400, 0.3, -1450, 100, 0.25)]
    assert b2.reading(one, b2.bars(plain)) == "PASS"
    assert b2.reading(one, b2.bars(raised)) == "NOT_SEPARATED"


@pytest.mark.parametrize("family", b2.FAMILIES)
def test_a_lower_rung_with_a_higher_bar_still_counts(family):
    low = [{"gain_s": -1500.0, "gain2": 10.0}, {"gain_s": -1000.0, "gain2": 10.0}]
    high = [{"gain_s": -1500.0, "gain2": 50.0}, {"gain_s": -1000.0, "gain2": 10.0}]
    b = {
        "null1": 0.0,
        "null2": 0.0,
        "offset": {f: high if f == family else low for f in b2.FAMILIES},
    }
    for gain2, want in ((30, "NOT_SEPARATED"), (60, "PASS")):
        assert b2.reading([_u("x", "", 0, 0, 400, 0.3, -1450, gain2, 0.25)], b) == want


def test_the_hub_part_is_the_hub_pairs_alone(dom, world):
    y = np.zeros(len(dom.key), bool)
    y[world] = True
    train, hubs = b2.pair_folds(len(y), 10060) != 0, b2._hubs(dom, y)
    part, rest = (b2._fold(dom, y, train, h) for h in (hubs, ~hubs))
    for g in ("gain1", "gain2", "gain_s"):
        assert part[g + "_hubs"] + rest[g + "_hubs"] == pytest.approx(part[g].sum())
        assert part[g + "_hubs"] != 0 and rest[g + "_hubs"] != 0
    units = [{"gain1": 10.0, "gain1_hubs": 6.0}, {"gain1": 30.0, "gain1_hubs": 4.0}]
    assert b2._hub_share(units, "gain1") == pytest.approx(0.25)


def test_records_are_written_once(tmp_path):
    b2._write_once(tmp_path / "a" / "r.json", {"x": 1})
    with pytest.raises(FileExistsError):
        b2._write_once(tmp_path / "a" / "r.json", {"x": 2})
    assert [p.name for p in (tmp_path / "a").iterdir()] == ["r.json"]


def test_selfcheck_runs(capsys):
    b2.main([])
    assert "self-check OK" in capsys.readouterr().out
