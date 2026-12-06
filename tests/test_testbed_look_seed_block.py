"""The G10 testbed arm-path look's named seed block (A+B ruling, 2026-12-06 02:42Z): the join
block's form, accepted only when passed by name, refused by every default, never inside G3's block.
While the board has not claimed the seeds the block is None and nothing is accepted for it."""

import pytest

from snn_data_lake.growth import growth_loop as gl
from snn_data_lake.growth.placement import DENSITY_FIXTURE_PER_MM2

KW = {
    "site": (0.5 / 14, 1.5 / 4),
    "centre_um": (0.0, 0.0),
    "density_per_mm2": DENSITY_FIXTURE_PER_MM2,
}


def _claimed():
    """The registered block once the board line is filled in, else a planted stand-in."""
    return gl.TESTBED_LOOK_BLOCK or (880000, 880002)


def test_the_block_is_unregistered_until_the_board_claims_it_and_never_overlaps_g3():
    if gl.TESTBED_LOOK_BLOCK is None:
        assert gl.TESTBED_LOOK_BOARD_CLAIM is None
        for block in ((880000, 880002), None):
            with pytest.raises(ValueError):
                gl.seed_block(block)
        return
    lo, hi = gl.TESTBED_LOOK_BLOCK
    assert hi - lo == 2  # two fixture seeds, one per world
    assert hi <= gl.SEED_BLOCK[0] or lo >= gl.SEED_BLOCK[1]
    assert not (lo < gl.JOIN_CONTRAST_BLOCK[1] and gl.JOIN_CONTRAST_BLOCK[0] < hi)
    assert set(gl.TESTBED_LOOK_BOARD_CLAIM) == {"file", "line", "time", "sha256"}


def test_by_name_the_block_admits_its_seeds_and_every_default_refuses_them(monkeypatch):
    block = _claimed()
    monkeypatch.setattr(gl, "TESTBED_LOOK_BLOCK", block)
    lo, hi = block
    assert gl.seed_block(block) == block and gl.seed_block() == gl.SEED_BLOCK
    for seed in range(lo, hi):
        gl.make_admission(**KW, seed=seed, allowed_block=block)
        with pytest.raises(ValueError):  # the default (G3's block) refuses it
            gl.make_admission(**KW, seed=seed)
        with pytest.raises(ValueError):
            gl.make_admission(**KW, seed=seed, allowed_block=gl.JOIN_CONTRAST_BLOCK)
    for seed in (lo - 1, hi, 9000):
        with pytest.raises(ValueError):
            gl.make_admission(**KW, seed=seed, allowed_block=block)
    with pytest.raises(ValueError):  # a widened copy is not the named block
        gl.seed_block((lo, hi + 1))
