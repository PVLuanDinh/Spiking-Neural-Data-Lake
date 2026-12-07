"""Reds for the branch K exact rational LP DEV TOOL (tests/branch_k_exact_lp.py; A+B 2026-12-07
05:47Z): planted small systems with known answers, each decided exactly, and the lossless reduction
(S_B lines with an all-zero E column dropped) checked against the full system."""

from fractions import Fraction

import numpy as np
from branch_k_exact_lp import check_primal, exact_cone_read, exact_lp_max

from snn_data_lake.growth import capacity_certificate as cc

STRUCT2 = [["pos", "neg"], ["neg", "pos"]]


def _read(g, ys, signs, *, base_w0=None, e=None, n_in=None, reduce=True):
    g = np.asarray(g, float)
    n_in = g.shape[0] if n_in is None else n_in
    psp = g.T if n_in == g.shape[0] else np.hstack([g.T, np.zeros((len(ys), n_in - g.shape[0]))])
    e_rows = [np.eye(len(ys), n_in) if e is None else np.asarray(e, float)] * len(signs)
    w0 = np.zeros((len(signs), n_in)) if base_w0 is None else np.asarray(base_w0, float)
    return exact_cone_read(
        w0=w0, e_rows=e_rows, psp=psp, ys=ys, signs=signs, lr=0.1, w_max=4.0, reduce=reduce
    )


def test_exact_lp_known_optimum_and_duality():
    a = [[1, 0], [0, 1], [1, 1]]
    b = [1, 2, Fraction(5, 2)]
    r = exact_lp_max(a, b, [1, 1], ["pos", "pos"])
    assert r["status"] == "optimal" and r["value"] == Fraction(5, 2)
    assert check_primal(a, b, ["pos", "pos"], r["z"])
    assert sum(z for z in r["z"]) == Fraction(5, 2)
    assert all(v >= 0 for v in r["y"])


def test_planted_feasible_reads_an_exact_witness_in_band():
    r = _read([[1.0, 0.0], [0.0, 1.0]], [0, 1], STRUCT2)
    assert r["kind"] == "WITNESS_IN_BAND", r
    assert r["m_cone"] > 0 and r["margin"] >= Fraction(r["T"])
    assert r["max_abs_w"] <= 4


def test_planted_cone_infeasible_reads_capacity_in_cone_exactly():
    """psp(x1) = 2 psp(x0) under different labels, w0 = 0: v(x1) = 2 v(x0) for every w, so
    d.p > 0 and 2 d.p < 0 cannot both hold under any sign set: CAPACITY_IN_CONE, exactly."""
    for signs in (STRUCT2, [["free", "free"], ["free", "free"]]):
        r = _read([[1.0, 2.0], [1.0, 2.0]], [0, 1], signs)
        assert r["kind"] == "CAPACITY_IN_CONE", r
        assert r["m_cone"] <= 0 and r["support"] >= 1


def test_planted_band_only_infeasible_reads_capacity_in_band_exactly():
    """r2_1's plant: separable in the unboxed cone only at |w| ~ 200 x T: CAPACITY_IN_BAND."""
    r = _read([[1.0, 1.0], [1.0, 1.001]], [0, 1], STRUCT2)
    assert r["kind"] == "CAPACITY_IN_BAND", r
    assert r["m_cone"] > 0 and r["m_band"] < Fraction(r["T"])


def test_reduction_is_lossless_on_a_planted_case_with_zero_e_lines():
    """Two extra lines with all-zero E columns (and w0 inside the band there): the reduced system
    and the full system give the same verdict and the same exact band margin."""
    for g, kind in (
        ([[1.0, 1.0], [1.0, 1.001]], "CAPACITY_IN_BAND"),
        ([[1.0, 0.0], [0.0, 1.0]], "WITNESS_IN_BAND"),
    ):
        w0 = np.array([[0.0, 0.0, 3.5, -2.0], [0.0, 0.0, -1.0, 3.9]])
        red = _read(g, [0, 1], STRUCT2, base_w0=w0, n_in=4)
        full = _read(g, [0, 1], STRUCT2, base_w0=w0, n_in=4, reduce=False)
        assert red["kind"] == full["kind"] == kind, (red, full)
        assert red["m_band"] == full["m_band"]


def test_reduction_refuses_an_over_band_constant_line():
    w0 = np.array([[0.0, 0.0, 4.5, 0.0], [0.0, 0.0, 0.0, 0.0]])
    r = _read([[1.0, 0.0], [0.0, 1.0]], [0, 1], STRUCT2, base_w0=w0, n_in=4)
    assert r["kind"] == "UNRESOLVED" and r["why"] == cc.OVER_BAND_START
