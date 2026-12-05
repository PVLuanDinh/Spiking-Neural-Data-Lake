"""D13 phase-2 tests (PREREG sha f37ea24706da: A3 local curvature, A4 two-arm bounds + refusal
units, A5 seq_design).

Written BEFORE rate_knee.py (red first). Run: python -m pytest test_rate_knee.py --no-cov -p
no:cacheprovider -q
"""

import os
import sys

import numpy as np
import pytest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import rate_knee as rk  # noqa: E402


def _levels(f, grid, shift=0.0):
    return [(g, f(g) + shift) for g in grid]


GRID = [0.10 + i * 0.0137 for i in range(11)]


def test_reviewer4_constructed_case_is_refused():
    out = rk.matched([(0.091, 21.7), (0.290, 42.6)], 0.165, 33.6, se=1.16)
    assert out["refused"] == "fewer than 3 levels per side"


def test_wide_gap_in_window_is_refused():
    grid = [0.10, 0.11, 0.12, 0.16, 0.17, 0.18]  # bracket gap 0.04 > 0.0274
    out = rk.matched(_levels(lambda r: 100 * r, grid), 0.14, 14.0, se=1.16)
    assert out["refused"] == "gap > 0.0274"


def test_lack_of_fit_is_refused():
    lv = _levels(lambda r: 100 * r, GRID)
    lv = [
        (r, a + (8.0 if i % 2 else -8.0)) for i, (r, a) in enumerate(lv)
    ]  # zig-zag: not locally quadratic
    out = rk.matched(lv, GRID[5] + 0.005, 20.0, se=1.16)
    assert out["refused"] == "lack of fit"


def test_bounds_bracket_the_naive_value_and_carry_curvature_sign():
    concave = _levels(lambda r: 300 * np.sqrt(r), GRID)
    convex = _levels(lambda r: 2000 * r * r, GRID)
    rb = GRID[5] + 0.006
    for lv, f in ((concave, lambda r: 300 * np.sqrt(r)), (convex, lambda r: 2000 * r * r)):
        m = rk.matched(lv, rb, f(rb), se=0.05)
        assert "refused" not in m, m
        assert m["lb"] <= m["v"] <= m["ub"]
    mc = rk.matched(concave, rb, 300 * np.sqrt(rb), se=0.05)
    mx = rk.matched(convex, rb, 2000 * rb * rb, se=0.05)
    assert mc["v"] - mc["lb"] > 0 and mc["ub"] == pytest.approx(
        mc["v"], abs=1e-9
    )  # concavity only lowers LB
    assert mx["ub"] - mx["v"] > 0 and mx["lb"] == pytest.approx(
        mx["v"], abs=1e-9
    )  # convexity only raises UB


def test_neutered_correction_returns_the_naive_value():
    lv = _levels(lambda r: 300 * np.sqrt(r), GRID)
    m = rk.matched(lv, GRID[5] + 0.006, 30.0, se=0.05, neuter=True)
    assert m["lb"] == m["v"] == m["ub"]


def test_two_arm_is_lb_m_minus_ub_t_and_refuses_on_either_arm():
    lv = _levels(lambda r: 300 * np.sqrt(r), GRID)
    m = rk.matched(lv, GRID[4] + 0.004, 300 * np.sqrt(GRID[4] + 0.004), se=0.05)
    t = rk.matched(lv, GRID[6] - 0.005, 300 * np.sqrt(GRID[6] - 0.005), se=0.05)
    two = rk.two_arm(
        lv,
        (GRID[4] + 0.004, 300 * np.sqrt(GRID[4] + 0.004)),
        (GRID[6] - 0.005, 300 * np.sqrt(GRID[6] - 0.005)),
        se=0.05,
    )
    assert two["value"] == pytest.approx(m["lb"] - t["ub"])
    assert two["se"] == pytest.approx(np.hypot(m["se"], t["se"]))
    bad = rk.two_arm(lv, (0.01, 5.0), (GRID[6] - 0.005, 30.0), se=0.05)
    assert bad["refused"].startswith("M:")


def test_cell_refusal_unit_is_fewer_than_four_survivors():
    assert rk.cell([0.1, 0.2, 0.3])["refused"]
    out = rk.cell([0.1, 0.2, 0.3, 0.4, None, None])
    assert not out["refused"] and out["n"] == 4 and out["refused_frac"] == pytest.approx(2 / 6)


def test_global_shift_control_is_void_below_80_percent_computed():
    assert rk.control_reading(computed=79, readings=100, accepted_any=False)["state"] == "VOID"
    assert rk.control_reading(computed=80, readings=100, accepted_any=False)["state"] == "PASS"
    assert rk.control_reading(computed=95, readings=100, accepted_any=True)["state"] == "RED"


def test_branch_refusals():
    with pytest.raises(rk.Refused, match="rate"):
        rk.branch([1, 2, 3, 4, 5, 6], [0.2] * 6, [10, 20, 30, 40, 50, 60], chance=5)
    with pytest.raises(rk.Refused, match="chance"):
        rk.branch(
            [1, 2, 3, 4, 5, 6], [0.3, 0.25, 0.2, 0.15, 0.1, 0.05], [6, 7, 8, 9, 10, 11], chance=5
        )


def test_knee_is_descriptive_only():
    r = np.linspace(0.04, 0.29, 9)
    out = rk.knee(
        r, 14 + 100 * np.sqrt(r - 0.04), se=np.full(9, 1.16), rng=np.random.default_rng(0)
    )
    assert out["label"] == "DESCRIPTIVE: not separable from smooth concavity"
    assert "decision" not in out


def test_seq_design_sha_is_asserted(tmp_path):
    fake = tmp_path / "seq_design.py"
    fake.write_text("x = 1\n", encoding="utf-8")
    with pytest.raises(rk.Refused, match="sha"):
        rk.load_seq_design(str(fake))


def test_self_check_reds_fire_quick():
    rep = rk.self_check(quick=True)
    assert rep["constructed_case"] == "REFUSED"
    assert rep["m_eq_t_accept_rate"] <= 0.05
    assert rep["m_plus_3_accept_rate"] >= 0.8
    assert rep["control_neutered_accept_rate"] > rep["control_accept_rate"]
