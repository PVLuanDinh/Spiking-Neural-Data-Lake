"""Rung 5a pool arms (JOIN-POOL-CONTRAST-PLAN-DRAFT r2): fixture brain seed 0, short streams."""

import numpy as np
import pytest

from snn_data_lake.growth import feed_readout as fr
from snn_data_lake.reservoir import recurrent_pool as rp

TICKS = 60


def _raster(arm, m=fr.POOL_M, **kw):
    pool = fr.pool_arm(0, arm, m, **kw)
    inputs, _ = fr.pool_stream(0, "multi", pool, n=TICKS)
    return pool, fr.pool_raster(pool, inputs, "drive")


def test_join_with_no_units_is_the_base_pool_bit_for_bit():
    assert np.array_equal(_raster("JOIN", m=0)[1], _raster("BASE")[1])


def test_isolated_units_touch_no_born_unit():
    pool, iso = _raster("ISOLATED")
    assert pool.n == rp.N + fr.POOL_M
    assert np.array_equal(iso[:, : rp.N], _raster("BASE")[1])


def test_join_reaches_born_units_and_born_large_shares_only_the_encoder_prefix():
    pool, join = _raster("JOIN")
    assert pool.n == rp.N + fr.POOL_M and len(pool._joined) == fr.POOL_M
    assert not np.array_equal(join[:, : rp.N], _raster("BASE")[1])
    big = fr.pool_arm(0, "BORN_LARGE")
    base = fr.pool_arm(0, "BASE")
    assert np.array_equal(big.w_in[: rp.N], base.w_in) and np.array_equal(big.w_in, pool.w_in)
    assert not np.array_equal(big.pre[: rp.N], base.pre)  # a fresh realization at n = 288


def test_the_plants_and_the_zeroed_control_change_what_they_name_and_unknowns_refuse():
    base = fr.pool_arm(0, "BASE")
    zero = fr.pool_arm(0, "ZERO_REC")
    assert not zero.w.any() and np.array_equal(zero.w_in, base.w_in)
    assert not np.array_equal(_raster("ZERO_REC")[1], _raster("BASE")[1])
    join = fr.pool_arm(0, "JOIN")
    full = fr.pool_arm(0, "JOIN", plant=("mech", 1.0))
    assert not full.w[: rp.N].any() and np.array_equal(full.w[rp.N :], join.w[rp.N :])
    lo, hi = (fr.pool_arm(0, "JOIN", plant=("mech", f)).w[: rp.N] == 0 for f in (0.25, 0.5))
    assert (lo <= hi).all() and lo.sum() < hi.sum()  # nested doses by one keyed coin
    x4 = fr.pool_arm(0, "JOIN", plant=("scale", 4.0))
    changed = x4.w != join.w
    assert changed.any() and np.allclose(x4.w[changed], 4.0 * join.w[changed])
    assert not np.array_equal(_raster("JOIN", plant=("mech", 1.0))[1], _raster("JOIN")[1])
    for arm, kw in (
        ("FEED", {}),
        ("BASE", {"plant": ("mech", 1.0)}),
        ("JOIN", {"plant": ("x", 1)}),
    ):
        with pytest.raises(ValueError, match="REFUSED"):
            fr.pool_arm(0, arm, **kw)


def test_the_time_permutation_plant_is_nested_and_keeps_each_column_rate():
    raster = _raster("JOIN")[1][:, : rp.N]
    moved = [~np.all(fr.permuted_born_columns(raster, 0, f) == raster, axis=0) for f in (0.25, 1.0)]
    assert (moved[0] <= moved[1]).all() and moved[0].sum() <= 64
    full = fr.permuted_born_columns(raster, 0, 1.0)
    assert np.array_equal(full.sum(axis=0), raster.sum(axis=0))


def test_gain_one_reproduces_the_gain_free_raster_and_other_gains_differ():
    pool = fr.pool_arm(0, "BASE")
    inputs, _ = fr.pool_stream(0, "multi", pool, n=TICKS)
    one = fr.pool_raster(fr.pool_arm(0, "BASE"), inputs, "drive", 1.0)
    assert np.array_equal(one, _raster("BASE")[1])
    assert not np.array_equal(fr.pool_raster(fr.pool_arm(0, "BASE"), inputs, "drive", 10.0), one)


def _cells(stream, d, rate=0.4, silent=0.4, n=8, noise=0.01):
    rng = np.random.default_rng(1)
    out = []
    for s, x in enumerate(d + noise * rng.standard_normal(n)):
        out.append(
            {
                "seed": s,
                "arm": "BASE",
                "stream": stream,
                "mc": 1.0,
                "mc_born": 1.0,
                "rate": 0.4,
                "silent": 0.4,
            }
        )
        out.append(
            {
                "seed": s,
                "arm": "JOIN",
                "stream": stream,
                "mc": 1.0,
                "mc_born": 1.0 + x,
                "rate": rate,
                "silent": silent,
            }
        )
    return out


def test_the_labels_follow_the_amended_order():
    m = fr.POOL_MARGIN

    def lab(cells, **kw):
        return fr.pool_h_reading(cells, "multi", m, **kw)["label"]

    assert lab(_cells("multi", 0.0)) == "NO-HARM"
    assert lab(_cells("multi", -0.3)) == "HARM"
    assert lab(_cells("multi", -0.05)) == "LOSS WITHIN MARGIN"
    assert lab(_cells("multi", -0.05, noise=0.2)) == "NOT SHOWN"
    assert lab(_cells("multi", 0.0, rate=0.1)) == "HARM"
    breach = fr.pool_h_reading(_cells("multi", 0.0, rate=0.1), "multi", m)
    assert (
        breach["guard"] and breach["capacity_label"] == "NO-HARM" and breach["harm_from"] == "guard"
    )
    loss = fr.pool_h_reading(_cells("multi", -0.3), "multi", m)
    assert not loss["guard"] and loss["capacity_label"] == "HARM" and loss["harm_from"] == "MC"
    assert lab(_cells("multi", 0.0, silent=0.6)) == "HARM"
    with pytest.raises(ValueError, match="REFUSED"):
        lab(_cells("multi", 0.0, n=1))


def test_margin_is_relative_to_base_and_capped_on_the_drive_streams():
    assert fr.pool_margin([0.3, 0.3], "multi") == pytest.approx((0.03, 0.1))
    assert fr.pool_margin([5.0], "rank1")[0] == pytest.approx(0.10)
    assert fr.pool_margin([15.0], "wake")[0] == pytest.approx(1.5)


def test_sd_upper_bound_factor_matches_the_ruled_value():
    assert fr.sd_upper(1.0, 4) == pytest.approx(1.73, abs=0.01)
    assert fr.sd_upper(1.0, 8) == pytest.approx(1.35, abs=0.01)


def test_sizing_floors_at_eight_drops_unsizable_streams_and_raises_n_for_c1():
    margins = {"rank1": 0.03, "multi": 0.03, "wake": 1.5}
    out = fr.pool_sizing(
        {"rank1": 0.01, "multi": 0.02, "wake": 9.0},
        {"rank1": 0.01, "multi": 0.01, "wake": 1.0},
        margins,
        8,
    )
    assert out["per_stream"]["wake"] == "REPORT_ONLY" and out["rung"] is None
    assert fr.POOL_FLOOR <= out["per_stream"]["rank1"] <= out["per_stream"]["multi"] <= out["n"]
    raised = fr.pool_sizing({"multi": 0.01}, {"multi": 0.03}, margins, 8)
    assert raised["n"] > raised["per_stream"]["multi"] and raised["c1"] is None
    c1_out = fr.pool_sizing({"multi": 0.01}, {"multi": 0.2}, margins, 8)
    assert c1_out["c1"] == "INCONCLUSIVE" and c1_out["n"] == c1_out["per_stream"]["multi"]
    none = fr.pool_sizing({"wake": 9.0}, {"wake": 1.0}, margins, 8)
    assert none["rung"] == "INCONCLUSIVE" and none["n"] is None


def test_c1_prints_its_detectable_effect_and_reads_a_null_only_when_powered():
    rng = np.random.default_rng(2)
    assert fr.pool_c1_reading(0.2 + 0.01 * rng.standard_normal(8))["label"] == "DIFFERENT"
    tight = fr.pool_c1_reading(0.01 * rng.standard_normal(40))
    assert tight["label"] == "NULL (powered)" and tight["mde"] <= fr.POOL_MARGIN
    loose = fr.pool_c1_reading(0.3 * rng.standard_normal(6))
    assert loose["mde"] > fr.POOL_MARGIN and loose["label"] in ("INCONCLUSIVE", "DIFFERENT")


def test_every_arm_feeds_born_units_bases_drive_bit_for_bit():
    base = fr.pool_arm(0, "BASE", 0)
    for name in ("rank1", "multi"):
        ref, ys0 = fr.pool_stream(0, name, base, n=20)
        for arm in ("JOIN", "ISOLATED", "BORN_LARGE"):
            got, ys = fr.pool_stream(0, name, fr.pool_arm(0, arm, 4), n=20)
            assert np.array_equal(ys, ys0)
            assert all(np.array_equal(g[: rp.N], r) for g, r in zip(got, ref, strict=True))


def test_m320_report_cells_stay_out_of_paired_reads_and_h_prints_per_gain():
    cells = _cells("multi", -0.3)
    for c in cells:
        c["m"] = 0 if c["arm"] == "BASE" else fr.POOL_M
        c["mc_by_gain"] = [c["mc"]] * 5
        c["mc_born_by_gain"] = [c["mc_born"]] * 5
    big = [{**c, "m": fr.POOL_REPORT_M, "mc_born": 9.0} for c in cells if c["arm"] == "JOIN"]
    assert fr.pool_h_reading(cells + big, "multi", fr.POOL_MARGIN)["label"] == "HARM"
    per = fr.pool_h_by_gain(cells, "multi", fr.POOL_MARGIN)
    assert list(per) == [str(g) for g in fr.POOL_GAINS] and per["1.0"]["label"] == "HARM"


def test_m320_reads_its_own_m_one_gain_and_a_per_gain_guard_binds():
    cells = _cells("multi", 0.0)
    for c in cells:
        c["m"] = 0 if c["arm"] == "BASE" else fr.POOL_REPORT_M
        c["gains"] = list(fr.POOL_GAINS)
        c["mc_by_gain"] = [c["mc"]] * 5
        c["mc_born_by_gain"] = [c["mc_born"]] * 5
        c["rate_by_gain"] = [c["rate"]] * 5
        c["silent_by_gain"] = [c["silent"]] * 5
        if c["arm"] == "JOIN":
            c["mc_born_by_gain"][2] -= 0.3  # a loss at gain 1.0 only, hidden in the mean
            c["rate_by_gain"][0] = 0.05  # a breach at gain 0.1 only, inside the mean guard
    m = fr.POOL_MARGIN
    with pytest.raises(ValueError, match="REFUSED"):
        fr.pool_h_reading(cells, "multi", m)  # m = 32 sees no treated cell
    big = fr.POOL_REPORT_M
    assert fr.pool_h_reading(cells, "multi", m, m=big, gain=1.0)["capacity_label"] == "HARM"
    assert fr.pool_h_reading(cells, "multi", m, m=big, gain=3.0)["capacity_label"] == "NO-HARM"
    assert not fr.pool_h_reading(cells, "multi", m, m=big, gain=3.0)["guard"]
    bound = fr.pool_h_reading(cells, "multi", m, m=big, gain=3.0, guard_per_gain=True)
    assert bound["guard"] and bound["label"] == "HARM" and bound["harm_from"] == "guard"
