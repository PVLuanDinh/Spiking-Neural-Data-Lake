"""The feed columns' coins drawn on arrays (`feed_law._first_draws`): numpy's own numbers and the
same columns as one generator for each entry, bit for bit."""

import numpy as np
import pytest

from snn_data_lake.growth import feed_law as fl
from snn_data_lake.instruments import g5_readout_cells as cells
from snn_data_lake.reservoir import recurrent_pool as rp


def _entry_by_entry(pool, seed, unit_id, sign):
    """`join_law_feed_column` as it stood before: a generator for every entry of the sign."""
    col = np.zeros(pool.n)
    for i, j in zip(*np.nonzero(np.sign(pool.w) == sign), strict=True):
        rng = np.random.default_rng([int(seed), int(unit_id), int(i), int(j)])
        if rng.random() < 2 / (pool.n + 1):
            col[i] += sign * float(rng.uniform(0.0, float(pool.config["w"]))) / float(pool.g)
    return col


def test_the_first_draws_are_numpys():
    rng = np.random.default_rng(0)
    words = rng.integers(0, 2**32, (4, 3000), dtype=np.uint32)
    words[:, :4] = [[0, 2**32 - 1, 0, 1]] * 4
    words[2:, 4:1000] %= 256  # a pool's rows and slots
    want = [np.random.default_rng([int(x) for x in w]).random() for w in words.T]
    assert fl._first_draws(list(words)).tolist() == want


@pytest.mark.parametrize("n", [256, 300])
def test_a_column_is_the_one_drawn_entry_by_entry(n):
    cfg = cells.PD_POOL_CONFIG
    _, pre, w = rp._lsm_draw(5, n, cfg["k"], cfg["w"])
    w = np.array(w)
    w[3, 0] = 0.0  # a weight of zero has no sign
    pool = rp.KernelLsmPool(pre, w, cfg, window=0)
    hits = 0
    for ordinal in range(18):  # both signs; a grown unit's plain id as well as an ordinal's key
        key, sign = fl.ordinal_unit_key("p", ordinal), fl.ordinal_sign(ordinal, 9)
        for unit_id in (key, 60000 + ordinal):
            got, want = (
                f(pool, 9900, unit_id, sign) for f in (fl.join_law_feed_column, _entry_by_entry)
            )
            assert got.tobytes() == want.tobytes()
            hits += np.count_nonzero(got)
    assert hits > 36


def test_a_seed_of_two_words_is_drawn_as_before():
    cfg = cells.PD_POOL_CONFIG
    pool = rp.make_pool("lsm", cfg, 9900, "carried", window=0)
    seed = 2**32 + 5
    got = fl.join_law_feed_column(pool, seed, 7, 1)
    assert got.any() and got.tobytes() == _entry_by_entry(pool, seed, 7, 1).tobytes()
