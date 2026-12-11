"""Reds of the retention dose read (docs/handoff/join-dose/DOSE-READ-PREDATA-DRAFT-1211.md r1,
section 3 and 7): exact-zero NOCOIN and a planted one-entry re-point that breaks it, the frozen
readout equals E1's capacity on the born raster, the PLANT-FLIP plant (tests only), law_met voids,
and the section 4 labels. Dev seed 0 only; no board seed is read here."""

import numpy as np
import pytest

from snn_data_lake.growth import feed_readout as fr
from snn_data_lake.reservoir import recurrent_pool as rp

SEED = 0
MARKS = (256, 320)


def _flip_wrap(pool):
    """PLANT-FLIP (section 2): COIN, then each re-pointed entry's weight negated after its join."""

    class PlantFlip(type(pool)):
        def apply_join(self, record, *, dry=False):
            out = super().apply_join(record, dry=dry)
            if not dry and record["retargeted"]:
                for i, c in record["retargeted"]:
                    self.w[i, c] = -self.w[i, c]
                self._syn = self._compile(self.pre, self.w)
                self._start()
            return out

    pool.__class__ = PlantFlip
    return pool


@pytest.fixture(scope="module")
def born():
    return fr.dose_born(SEED)


def _arm(born, coin, wrap=None, name=None):
    _, fits, rasters = born
    snaps, meta = fr.dose_snapshots(SEED, coin=coin, wrap=wrap, marks=MARKS)
    return fr.dose_arm(
        SEED, name or ("COIN" if coin else "NOCOIN"), snaps, meta, fits, rasters
    ), snaps


def test_frozen_readout_is_e1_capacity_on_the_born_raster(born):
    cells, fits, rasters = born
    raster = rasters["multi", 1.0]
    _, ys = fr.pool_stream(SEED, "multi", fr.pool_arm(SEED, "BASE"))
    assert fr.e1_score(raster, ys, fits["multi", 1.0]) == fr.e1_capacity(raster, ys)


def test_nocoin_is_the_born_read_exactly_and_coin_moves_it(born):
    nocoin, _ = _arm(born, False)
    coin, _ = _arm(born, True)
    assert fr.dose_voids(born[0], nocoin) == {}
    assert all(not any(c["spike_diff_by_gain"]) for c in nocoin)
    grown = [c for c in coin if c["n"] == 320]
    assert all(any(c["spike_diff_by_gain"]) for c in grown)
    assert all(c["retargeted"] > 0 for c in grown)
    born_mark = [c for c in coin if c["n"] == 256]
    assert all(r is None for c in born_mark for r in c["joiner_rate_quantiles_by_gain"])
    assert all(len(r) == 5 for c in grown for r in c["joiner_rate_quantiles_by_gain"])


def test_a_planted_one_entry_re_point_breaks_the_exact_zero(born):
    _, fits, rasters = born
    snaps, meta = fr.dose_snapshots(SEED, coin=False, marks=MARKS)
    pool = snaps[320]
    i, c = np.unravel_index(
        np.argmax(pool.w[: rp.N]), pool.w[: rp.N].shape
    )  # the strongest E entry
    pool.pre[i, c] = 301  # one born entry re-pointed at an E joiner (unit 301 is E), weight kept
    assert fr.dose_sign(301) == 1
    pool._syn = pool._compile(pool.pre, pool.w)
    pool._start()
    cells = fr.dose_arm(SEED, "NOCOIN", snaps, meta, fits, rasters)
    voids = fr.dose_voids(born[0], cells)
    assert any("NOCOIN_NOT_EXACT" in why for why in voids[SEED])


def test_plant_flip_negates_every_re_pointed_entry_and_moves_the_read(born):
    coin, coin_snaps = _arm(born, True)
    flip, flip_snaps = _arm(born, True, _flip_wrap, "PLANT-FLIP")
    a, b = coin_snaps[320], flip_snaps[320]

    def dale_breaks(pool):  # entries whose weight sign is not their pre unit's sign
        return (pool.signs[pool.pre] != 0) & (np.sign(pool.w) * pool.signs[pool.pre] < 0)

    assert not dale_breaks(a).any()  # the coin keeps Dale's law
    broken = dale_breaks(b)
    assert broken.any() and np.all(b.pre[broken] >= rp.N)  # only entries re-pointed at joiners
    assert [c["mc_by_gain"] for c in flip if c["n"] == 320] != [
        c["mc_by_gain"] for c in coin if c["n"] == 320
    ]


def test_a_join_without_the_law_voids_its_seed(born):
    def zero(pool):
        pool.w[:] = 0.0
        pool._syn = pool._compile(pool.pre, pool.w)
        pool._start()
        return pool

    _, meta = fr.dose_snapshots(SEED, coin=True, wrap=zero, marks=(256, 257))
    assert meta["law_not_met"][0] == 256
    cell = {
        "seed": 7,
        "arm": "COIN",
        "stream": "rank1",
        "n": 320,
        "spike_diff_by_gain": [1],
        "mc_by_gain": [0.0],
        "law_not_met": [256],
    }
    assert fr.dose_voids([], [cell]) == {7: ["LAW_NOT_MET COIN"]}


def test_labels_follow_section_4():
    m = 0.05
    assert fr.dose_label([-0.5, -0.51, -0.49, -0.5], m) == "HARM"
    assert fr.dose_label([0.001, -0.001, 0.0, 0.002], m) == "NO-HARM"
    assert fr.dose_label([-0.02, -0.06, 0.03, -0.09], m) == "LOSS WITHIN MARGIN"
    # the pilot's multi at 1,024: mean 3x the margin, corrected bound not crossing
    wide = [-0.10, -0.20, -0.12, -0.18]
    assert fr._t_bound(wide, fr.DOSE_HARM_ALPHA, upper=True) > -m and np.mean(wide) < -m
    assert fr.dose_label(wide, m) == "LOSS BEYOND MARGIN, NOT SHOWN"
    assert fr.dose_label([0.2, -0.3, 0.25, -0.1], m) == "NOT SHOWN"
    # a loss whose 97.5% bound is not below -margin*... but whose 0.025/4 bound is: not HARM
    d = [-0.08, -0.07, -0.09, -0.06, -0.08, -0.07]
    assert fr._t_bound(d, fr.POOL_ALPHA, upper=True) < -m
    assert fr.dose_label(d, m) in ("HARM", "LOSS BEYOND MARGIN, NOT SHOWN")
    with pytest.raises(ValueError, match="REFUSED"):
        fr.dose_label([0.0], m)


def test_margin_reads_born_cells_only():
    born = [
        {"stream": "rank1", "mc": 0.5},
        {"stream": "rank1", "mc": 0.7},
        {"stream": "multi", "mc": 3.0},
    ]
    assert fr.dose_margin(born) == pytest.approx({"rank1": 0.06, "multi": 0.10})
