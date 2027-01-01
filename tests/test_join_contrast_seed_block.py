"""The closed join contrast's deciding block (JOIN-CONTRAST-PREREG-DRAFT-1205.md, 2026-12-23).

772000-772063 stay unspent, and no guard admits them: a later join contrast needs its own sized
pre-registration first.
"""

import numpy as np
import pytest

from snn_data_lake.growth import feed_readout as fr
from snn_data_lake.growth import growth_loop as gl
from snn_data_lake.growth.grown_code import GrownUnit
from snn_data_lake.growth.grown_feed import random_feed
from snn_data_lake.growth.placement import DENSITY_FIXTURE_PER_MM2

CLOSED = (772000, 772064)
KW = {
    "site": (0.5 / 14, 1.5 / 4),
    "centre_um": (0.0, 0.0),
    "density_per_mm2": DENSITY_FIXTURE_PER_MM2,
}
UNITS = (GrownUnit(0, (0.0,), 1.0, 12, 1, (0.0,)),)
FEED = np.ones((3, 1))


def test_no_block_but_the_four_named_ones_is_registered():  # G9's and the growth tests': 2026-12-28
    assert gl.seed_block() == gl.SEED_BLOCK == (9000, 10000)
    assert gl.seed_block(gl.G10_RUN_BLOCK) == gl.G10_RUN_BLOCK == (880000, 881000)
    assert gl.seed_block(gl.G9_BLOCK) == gl.G9_BLOCK == (672000, 736000)
    assert gl.seed_block(gl.GROWTH_BLOCK) == gl.GROWTH_BLOCK == (832000, 880000)
    for other in (CLOSED, (772000, 772100), (0, 10**6), (9000, 772064), None):
        with pytest.raises(ValueError, match="not a registered seed block"):
            gl.seed_block(other)


@pytest.mark.parametrize("seed", (772000, 772063))
def test_the_closed_block_is_refused_by_default_and_by_name(seed):
    for kw in ({}, {"allowed_block": CLOSED}):
        with pytest.raises(ValueError):
            gl.make_admission(**KW, seed=seed, **kw)
        with pytest.raises(ValueError):
            random_feed(FEED, UNITS, seed, **kw)
        with pytest.raises(ValueError):
            gl.CanonicalGrowthAdapter(object(), object(), seed=seed, **kw)


def test_the_build_seed_gate_admits_the_fixture_ranges_only():
    for seed in (9000, 9099, 9900, 9999):
        fr._build_seed(seed)
    for seed in (8999, 9100, 9899, 10000, 772000, 772063, 741000):
        with pytest.raises(ValueError, match="REFUSED"):
            fr._build_seed(seed)


def test_unit_sign_follows_grown_sources_batch_shape():
    signs = [fr.pilot_unit_sign(uid) for uid in range(2 * fr.PILOT_BATCH)]
    assert signs == ([1] * (fr.PILOT_BATCH - 1) + [-1]) * 2


def test_neighbouring_run_seeds_share_no_candidate_stream():
    lo, hi = gl.G10_RUN_BLOCK
    keys = [gl.candidate_stream_key(s, "p", c) for s in range(lo, hi) for c in range(20)]
    assert len(set(keys)) == len(keys) and not any(isinstance(k, int) for k in keys)
    items = [((1, 2, 3), [1.0, 0.0], [0.5, 0.5]), ((3, 1, 2), [0.0, 1.0], [0.5, 0.5])]

    def row(seed, ordinal):
        key = gl.candidate_stream_key(seed, "p", ordinal)
        return gl.trace_train([0.1] * 3, 1.0, 12, 8.0, items, 0.05, 2, seed=key)

    # the old `run seed + c` keying made (s, c + 1) and (s + 1, c) the same stream
    assert row(lo, 1) != row(lo + 1, 0) and row(lo, 0) != row(lo + 1, 0)
    assert row(hi - 1, 5) == row(hi - 1, 5)  # the last seed of the block draws past one candidate
