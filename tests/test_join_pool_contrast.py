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


def test_the_planted_harm_changes_the_born_units_and_an_unknown_arm_refuses():
    assert not np.array_equal(_raster("JOIN", planted_harm=True)[1], _raster("JOIN")[1])
    with pytest.raises(ValueError, match="REFUSED"):
        fr.pool_arm(0, "FEED")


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


def test_the_harm_labels_follow_the_signed_bounds_and_the_rate_guard():
    assert fr.pool_harm_label(_cells("multi", 0.0), "multi", sized=True) == "NO-HARM"
    assert fr.pool_harm_label(_cells("multi", -0.3), "multi", sized=True) == "HARM"
    # D3 form: a significant loss inside the margin is still HARM
    assert fr.pool_harm_label(_cells("multi", -0.05), "multi", sized=True) == "HARM"
    wide = _cells("multi", -0.05, noise=0.2)
    assert fr.pool_harm_label(wide, "multi", sized=True) == "NO-HARM NOT SHOWN (powered)"
    assert fr.pool_harm_label(wide, "multi", sized=False) == "INCONCLUSIVE"
    assert fr.pool_harm_label(_cells("multi", 0.0, rate=0.1), "multi", sized=True) == "HARM"
    assert fr.pool_harm_label(_cells("multi", 0.0, silent=0.6), "multi", sized=True) == "HARM"
    with pytest.raises(ValueError, match="REFUSED"):
        fr.pool_harm_label(_cells("multi", 0.0, n=1), "multi", sized=True)


def test_sizing_drops_an_unsizable_stream_to_report_only_and_reads_inconclusive_when_none_fit():
    need, verdict = fr.pool_sizing({"rank1": 0.05, "multi": 0.08, "wake": 2.0})
    assert need["wake"] == "REPORT_ONLY" and verdict is None
    assert 2 <= need["rank1"] <= need["multi"] <= fr.POOL_CAP
    need, verdict = fr.pool_sizing({"wake": 2.0})
    assert need == {"wake": "REPORT_ONLY"} and verdict == "INCONCLUSIVE"


def test_c1_prints_its_detectable_effect_and_reads_a_null_only_when_powered():
    rng = np.random.default_rng(2)
    assert fr.pool_c1_reading(0.2 + 0.01 * rng.standard_normal(8))["label"] == "DIFFERENT"
    tight = fr.pool_c1_reading(0.01 * rng.standard_normal(40))
    assert tight["label"] == "NULL (powered)" and tight["mde"] <= fr.POOL_MARGIN
    loose = fr.pool_c1_reading(0.3 * rng.standard_normal(6))
    assert loose["mde"] > fr.POOL_MARGIN and loose["label"] in ("INCONCLUSIVE", "DIFFERENT")


def test_every_arm_feeds_born_units_bases_drive_bit_for_bit():
    from snn_data_lake.reservoir import recurrent_pool as rp

    base = fr.pool_arm(48300, "BASE", 0)
    for name in ("rank1", "multi"):
        ref, ys0 = fr.pool_stream(48300, name, base, n=20)
        for arm in ("JOIN", "ISOLATED", "BORN_LARGE"):
            got, ys = fr.pool_stream(48300, name, fr.pool_arm(48300, arm, 4), n=20)
            assert np.array_equal(ys, ys0)
            assert all(np.array_equal(g[: rp.N], r) for g, r in zip(got, ref, strict=True))
