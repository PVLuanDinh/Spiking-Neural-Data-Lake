"""G6's own seed block opens G3's two doors only where a caller names it (reviewer A, 2027-01-02).
The doors are built, nothing grows and no split is read."""

import pytest

from snn_data_lake.growth import growth_loop as gl
from snn_data_lake.growth.placement import DENSITY_ASSUMED_PER_MM2

SITE = {
    "site": (0.5 / 14, 1.5 / 4),
    "centre_um": (0.0, 0.0),
    "density_per_mm2": DENSITY_ASSUMED_PER_MM2,
}


@pytest.mark.parametrize("seed", (12111, 12118))
def test_part_bs_counted_seeds_pass_both_doors_by_name_only(seed):
    assert gl.seed_block() == gl.SEED_BLOCK
    with pytest.raises(ValueError, match="outside the allowed block"):
        gl.make_admission(**SITE, seed=seed)
    with pytest.raises(ValueError, match="SEED_BLOCK"):
        gl.CanonicalGrowthAdapter(None, None, seed=seed)
    assert callable(gl.make_admission(**SITE, seed=seed, allowed_block=gl.G6_BLOCK))
    with pytest.raises(ValueError, match="learner class"):  # past the seed's door: the next check
        gl.CanonicalGrowthAdapter(None, None, seed=seed, allowed_block=gl.G6_BLOCK)


@pytest.mark.parametrize("seed", (9902, 11999, 13000))
def test_g6s_block_admits_its_own_seeds_only(seed):
    with pytest.raises(ValueError):
        gl.make_admission(**SITE, seed=seed, allowed_block=gl.G6_BLOCK)
