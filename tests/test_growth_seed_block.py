"""The growth tests' own seed block 832000-879999, every 64th number.

Rule: g3-growth-seed-block-PROPOSAL-1228.md. Only grid seeds that are not on the clean list are used,
so none is ever claimed for a run: 832000, and the neighbours 834944 and 835008.
"""

import numpy as np
import pytest

from snn_data_lake.growth import growth_loop as gl
from snn_data_lake.growth.grown_code import GrownUnit
from snn_data_lake.growth.grown_feed import random_feed
from snn_data_lake.growth.placement import DENSITY_FIXTURE_PER_MM2

SEED, PAIR = 832000, (834944, 835008)
KW = {
    "site": (0.5 / 14, 1.5 / 4),
    "centre_um": (0.0, 0.0),
    "density_per_mm2": DENSITY_FIXTURE_PER_MM2,
}
UNITS = (GrownUnit(0, (0.0,), 1.0, 12, 1, (0.0,)),)


def _guards(seed, **block):
    """Every guard that takes a block by name, on one seed."""
    return (
        lambda: gl.make_admission(**KW, seed=seed, **block),
        lambda: gl.CanonicalGrowthAdapter(object(), object(), seed=seed, **block),
        lambda: random_feed(np.ones((3, 1)), UNITS, seed, **block),
    )


def _place(admission, batch_id):
    labels, _ = admission(
        UNITS, "c1d", batch_id, resolve_problem=lambda p: True, known_unit=lambda u: False
    )
    return [x["position"] for x in labels]


def test_the_block_is_registered_by_name_and_the_default_stays():
    assert gl.GROWTH_BLOCK == (832000, 880000)
    assert (gl.GROWTH_BOARD_CLAIM["line"], gl.GROWTH_BOARD_CLAIM["date"]) == (281, "2026-12-28")
    assert gl.seed_block(gl.GROWTH_BLOCK) == gl.GROWTH_BLOCK
    assert gl.seed_block() == gl.SEED_BLOCK == (9000, 10000)
    for other in ((832000, 833000), (9000, 880000), (832000, 881000)):
        with pytest.raises(ValueError, match="not a registered seed block"):
            gl.seed_block(other)


def test_no_two_blocks_overlap():
    blocks = sorted((gl.SEED_BLOCK, gl.G9_BLOCK, gl.GROWTH_BLOCK, gl.G10_RUN_BLOCK))
    assert all(a[1] <= b[0] for a, b in zip(blocks, blocks[1:], strict=False))


def test_every_guard_refuses_a_growth_seed_by_default_and_under_g9s_name():
    for block, says in (({}, "9000-9999"), ({"allowed_block": gl.G9_BLOCK}, "672000-735999")):
        for guard in _guards(SEED, **block):
            with pytest.raises(ValueError, match=f"block {says}"):
                guard()


@pytest.mark.parametrize("seed", (SEED + 1, SEED + 63, 879999))
def test_every_guard_refuses_a_seed_off_the_spacing(seed):
    for guard in _guards(seed, allowed_block=gl.GROWTH_BLOCK):
        with pytest.raises(ValueError, match="every 64th"):
            guard()


@pytest.mark.parametrize("seed", (9900, 831936, 880000))
def test_every_guard_refuses_a_seed_outside_the_named_block(seed):
    for guard in _guards(seed, allowed_block=gl.GROWTH_BLOCK):
        with pytest.raises(ValueError, match="block 832000-879999"):
            guard()


def test_a_seed_on_the_spacing_passes_by_name():
    adapter, feed = _guards(SEED, allowed_block=gl.GROWTH_BLOCK)[1:]
    with pytest.raises(ValueError, match="canonical learner class"):  # past the seed check
        adapter()
    assert feed().shape == (3, 1)


def test_neighbouring_seeds_share_no_position_over_64_batches():
    a, b = (gl.make_admission(**KW, seed=s, allowed_block=gl.GROWTH_BLOCK) for s in PAIR)
    pa, pb = ({p for i in range(64) for p in _place(x, i)} for x in (a, b))
    assert len(pa) == len(pb) == 64 and not pa & pb


def test_batch_64_is_refused_whichever_count_it_comes_from():
    class Ledger:
        def problem_batches(self, problem_id):
            return 64

    by_id = gl.make_admission(**KW, seed=SEED, allowed_block=gl.GROWTH_BLOCK)
    _place(by_id, 63)
    with pytest.raises(gl.SeedBlockSpent, match="^GROWTH_BLOCK_BATCH: 64"):
        _place(by_id, 64)
    own = gl.make_admission(
        **KW, seed=SEED, allowed_block=gl.GROWTH_BLOCK, per_problem_ledger=Ledger()
    )
    with pytest.raises(gl.SeedBlockSpent):
        _place(own, 0)
