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
