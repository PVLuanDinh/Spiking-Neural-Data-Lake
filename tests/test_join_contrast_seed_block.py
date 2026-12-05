"""The one named second seed block (g3-growth-loop.md amendment (e), 2026-12-05).

The join contrast's deciding block 772000-772063 is accepted only when passed by name; every default
stays G3's block.
"""

import numpy as np
import pytest

from snn_data_lake.growth import growth_loop as gl
from snn_data_lake.growth.grown_code import GrownUnit
from snn_data_lake.growth.grown_feed import random_feed
from snn_data_lake.growth.placement import DENSITY_FIXTURE_PER_MM2

JOIN = gl.JOIN_CONTRAST_BLOCK
KW = {
    "site": (0.5 / 14, 1.5 / 4),
    "centre_um": (0.0, 0.0),
    "density_per_mm2": DENSITY_FIXTURE_PER_MM2,
}
UNITS = (GrownUnit(0, (0.0,), 1.0, 12, 1, (0.0,)),)
FEED = np.ones((3, 1))


def test_the_block_is_exactly_the_claimed_range_and_no_other_block_is_registered():
    assert JOIN == (772000, 772064) and gl.SEED_BLOCK == (9000, 10000)
    assert gl.JOIN_BOARD_CLAIM["line"] == 56 and len(gl.JOIN_BOARD_CLAIM["sha256"]) == 64
    assert gl.seed_block() == gl.SEED_BLOCK and gl.seed_block(JOIN) == JOIN
    for other in ((772000, 772100), (0, 10**6), (9000, 772064), None):
        with pytest.raises(ValueError):
            gl.seed_block(other)


def test_every_default_still_refuses_the_join_block():
    with pytest.raises(ValueError):
        gl.make_admission(**KW, seed=772000)
    with pytest.raises(ValueError):
        random_feed(FEED, UNITS, 772000)
    with pytest.raises(ValueError):
        gl.CanonicalGrowthAdapter(object(), object(), seed=772000)


def test_the_named_block_admits_its_own_seeds_and_refuses_g3s_and_its_neighbours():
    gl.make_admission(**KW, seed=772063, allowed_block=JOIN)
    assert random_feed(FEED, UNITS, 772000, allowed_block=JOIN).shape == (3, 1)
    for seed in (9000, 771999, 772064):
        with pytest.raises(ValueError):
            gl.make_admission(**KW, seed=seed, allowed_block=JOIN)
        with pytest.raises(ValueError):
            random_feed(FEED, UNITS, seed, allowed_block=JOIN)
        with pytest.raises(ValueError):
            gl.CanonicalGrowthAdapter(object(), object(), seed=seed, allowed_block=JOIN)
    with pytest.raises(ValueError):
        gl.make_admission(**KW, seed=772000, allowed_block=(772000, 773000))


def test_neighbouring_run_seeds_in_the_join_block_share_no_candidate_stream():
    lo, hi = JOIN
    keys = [gl.candidate_stream_key(s, "p", c) for s in range(lo, hi) for c in range(200)]
    assert len(set(keys)) == len(keys) and not any(isinstance(k, int) for k in keys)
    items = [((1, 2, 3), [1.0, 0.0], [0.5, 0.5]), ((3, 1, 2), [0.0, 1.0], [0.5, 0.5])]

    def row(seed, ordinal):
        key = gl.candidate_stream_key(seed, "p", ordinal)
        return gl.trace_train([0.1] * 3, 1.0, 12, 8.0, items, 0.05, 2, seed=key)

    # the old `run seed + c` keying made (s, c + 1) and (s + 1, c) the same stream
    assert row(lo, 1) != row(lo + 1, 0) and row(lo, 0) != row(lo + 1, 0)
    assert row(hi - 1, 5) == row(hi - 1, 5)  # the last seed of the block draws past one candidate
