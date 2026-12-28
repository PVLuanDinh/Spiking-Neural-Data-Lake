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


def test_planted_bonus_is_seen_and_its_absence_is_not(dom, degrees, world):
    flat = b2.score_unit(dom, world, 10050)
    bonus = b2.score_unit(dom, b2.draw_world(dom, *degrees, seed=10051, beta=0.5), 10051)
    assert bonus["beta1"] > flat["beta1"] + 0.1 and bonus["beta2"] > flat["beta2"] + 0.1
    assert bonus["gain1"] > flat["gain1"] + 10
    assert bonus["gain1"] == pytest.approx(sum(bonus["gain1_blocks"]))


def test_planted_worlds_keep_the_degrees(dom, degrees):
    for kw in ({}, {"beta": 0.5}, {"strength": 2.0}):
        rows = b2.draw_world(dom, *degrees, seed=10052, **kw)
        got = np.bincount(dom.i[rows], minlength=dom.n)
        assert np.corrcoef(got, degrees[0])[0, 1] > 0.7
        assert len(rows) == pytest.approx(degrees[0].sum(), rel=0.15)


def test_the_same_seed_gives_the_same_world(dom, degrees, world):
    assert np.array_equal(world, b2.draw_world(dom, *degrees, seed=10050))
