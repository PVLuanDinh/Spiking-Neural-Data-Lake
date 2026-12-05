"""Amendment A2 (JOIN-CONTRAST-PREREG-DRAFT-1205.md, proposed): a grown unit's posed-path feed
column by the pool's join law -- sparse, gain-corrected, derived per (seed, unit id, target index),
never stored. Build fixtures only."""

import numpy as np
import pytest

import snn_data_lake.reservoir.recurrent_pool as rp
from snn_data_lake.growth.feed_readout import (
    expected_out_degree,
    feed_column_digest,
    join_law_feed_column,
)
from snn_data_lake.growth.grown_code import GrownUnit
from snn_data_lake.growth.grown_feed import check_feed
from snn_data_lake.reservoir.recurrent_pool import KernelLsmPool

TUNED = {"k": 8, "w": 0.25, "lambda": 0.9, "g": 4, "T_in": 1}


def _born():
    _, pre, w = rp._lsm_draw(rp.realization_seed("lsm", rp.DEV_SEED), rp.N, TUNED["k"], TUNED["w"])
    return KernelLsmPool(pre, w, TUNED, w_in=rp.w_in(rp.DEV_SEED), window=0)


@pytest.mark.parametrize("sign", [1, -1])
def test_the_column_is_sparse_signed_bounded_by_w_over_g_and_deterministic(sign):
    pool = _born()
    col = join_law_feed_column(pool, 9901, 7, sign)
    assert col.shape == (rp.N,) and np.all(col * sign >= 0)
    hits = np.count_nonzero(col)
    assert 0 < hits < rp.N // 4  # sparse: about k targets, not every pool unit
    per_entry = TUNED["w"] / TUNED["g"]
    matched = (np.sign(pool.w) == sign).sum(axis=1)
    assert np.all(np.abs(col) <= matched * per_entry + 1e-12)
    assert np.array_equal(col, join_law_feed_column(pool, 9901, 7, sign))
    assert not np.array_equal(col, join_law_feed_column(pool, 9901, 8, sign))
    unit = GrownUnit(7, (0.0,) * 52, 1.0, 12, sign, (0.0,))
    check_feed(col[:, None], (unit,))  # Dale-side by construction


def test_each_entry_comes_from_its_own_target_stream():
    """Entry i depends only on (seed, unit id, i) and row i of the pool, so a pool unit added later
    has a defined entry and a row's entry does not move when another row changes."""
    pool = _born()
    col = join_law_feed_column(pool, 9901, 7, 1)
    pool.join(1, 9901, rp.w_in(rp.DEV_SEED, rp.N + 1)[rp.N])
    grown = join_law_feed_column(pool, 9901, 7, 1)
    assert grown.shape == (rp.N + 1,) and np.isfinite(grown[rp.N]) and grown[rp.N] >= 0
    other = _born()
    r = int(np.flatnonzero(col)[0])
    other.w[r] = -np.abs(other.w[r])  # one row only, and it loses every sign-matched entry
    moved = join_law_feed_column(other, 9901, 7, 1)
    assert moved[r] == 0.0
    keep = np.arange(rp.N) != r
    assert np.array_equal(moved[keep], col[keep])
    assert type(feed_column_digest(col)) is int and feed_column_digest(col) != feed_column_digest(
        moved
    )


def test_the_floor_guard_reads_the_expected_out_degree_from_the_pool():
    pool = _born()
    for sign in (1, -1):
        expected = expected_out_degree(pool, sign)
        matched = int(np.count_nonzero(np.sign(pool.w) == sign))
        assert np.isclose(expected, matched * 2 / (rp.N + 1))
        assert expected >= max(TUNED["k"] / 2, 4)  # the guard holds on the fixture pool
