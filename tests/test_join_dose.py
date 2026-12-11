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


# Refit-recovery read r1 (REFIT-RECOVERY-PREDATA-DRAFT-1211.md, section 4): raster-level plants


def permute_plant(raster, seed):
    """Negative-harm plant: the born columns permuted by a keyed order (a refit recovers it)."""
    out = raster.copy()
    order = np.random.default_rng([int(seed), 7, 0]).permutation(rp.N)
    out[:, : rp.N] = raster[:, order]
    return out


def halfperm_plant(raster, seed):
    """Positive-harm plant (amendment 1 to r1, proposed 2026-12-11): a keyed half of the born
    columns each permuted in time (rung 5a's plant (i) law, permuted_born_columns at 0.5). Column
    count and rates stay; the timing a readout needs is gone. Replaces r1's half-zeroed columns,
    which RAISED the refit MC at some gains (fewer features, less overfit at 257 features on 299
    training rows)."""
    out = raster.copy()
    out[:, : rp.N] = fr.permuted_born_columns(raster[:, : rp.N], seed, 0.5)
    return out


def test_nocoin_refit_is_the_born_read_exactly(born):
    nocoin, _ = _arm(born, False)
    assert fr.refit_voids(born[0], nocoin) == {}
    assert all(c["mc_refit_by_gain"] == c["mc_by_gain"] for c in nocoin)


def test_a_re_pointed_nocoin_refit_is_voided(born):
    nocoin, _ = _arm(born, False)
    bad = [dict(c, mc_refit_by_gain=[x + 1e-12 for x in c["mc_refit_by_gain"]]) for c in nocoin]
    assert any("NOCOIN_REFIT_NOT_EXACT" in w for w in fr.refit_voids(born[0], bad)[SEED])


def test_the_permute_plant_breaks_the_frozen_read_and_the_refit_recovers_it(born):
    _, fits, rasters = born
    coin_snaps, meta = fr.dose_snapshots(SEED, coin=True, marks=MARKS)
    coin = fr.dose_arm(SEED, "COIN", coin_snaps, meta, fits, rasters)
    perm = fr.dose_arm(SEED, "PERMUTE", coin_snaps, meta, fits, rasters, raster_plant=permute_plant)
    for a, b in zip(coin, perm, strict=True):
        assert b["mc"] < a["mc"]
        assert np.allclose(a["mc_refit_by_gain"], b["mc_refit_by_gain"], atol=1e-9, rtol=0)


def test_the_halfperm_plant_costs_the_refit(born):
    _, fits, rasters = born
    snaps, meta = fr.dose_snapshots(SEED, coin=False, marks=MARKS)
    clean = fr.dose_arm(SEED, "NOCOIN", snaps, meta, fits, rasters)
    half = fr.dose_arm(SEED, "HALFPERM", snaps, meta, fits, rasters, raster_plant=halfperm_plant)
    for a, b in zip(clean, half, strict=True):
        assert all(y < x for x, y in zip(a["mc_refit_by_gain"], b["mc_refit_by_gain"], strict=True))


def test_a_plant_that_does_not_fire_voids_the_whole_refit_read():
    def cell(seed, arm, n, mc, refit):
        return {
            "seed": seed,
            "arm": arm,
            "stream": s,
            "n": n,
            "gains": [1.0],
            "mc": mc,
            "mc_by_gain": [mc],
            "mc_refit": refit,
            "mc_refit_by_gain": [refit],
            "mc_refit_all": refit,
            "mc_refit_all_by_gain": [refit],
            "spike_diff_by_gain": [0 if arm == "NOCOIN" else 1],
            "law_not_met": [],
        }

    cells, born = [], []
    for s in fr.DOSE_STREAMS:
        for seed in range(4):
            born.append({"seed": seed, "stream": s, "mc_by_gain": [1.0]})
            for n in fr.DOSE_MARKS:
                cells += [
                    cell(seed, "NOCOIN", n, 1.0, 1.0),
                    cell(seed, "COIN", n, 0.5, 1.0 - 0.001 * seed),
                    cell(seed, "PERMUTE", n, 0.5 + 0.001 * seed, 1.0 - 0.001 * seed),  # no fall
                    cell(seed, "HALFPERM", n, 1.0, 0.2 + 0.001 * seed),
                ]
    r = fr.refit_reading(
        born, cells, {"rank1": 0.02, "multi": 0.04}, permute="PERMUTE", halfperm="HALFPERM"
    )
    assert r["plants_fire"] is False and r["read_void"] == "PLANTS_DID_NOT_FIRE"
    assert r["cells"] == {} and r["recovers_to_1024"] is None
    assert r["recovered"]["rank1@512"]["below_half"] == 0


# Replay-coverage read r1 (REPLAY-COVERAGE-PREDATA-DRAFT-1211.md, section 4)


def test_full_coverage_is_e1_fit_and_held_out_rows_are_refused(born):
    _, fits, rasters = born
    raster = rasters["multi", 1.0]
    _, ys = fr.pool_stream(SEED, "multi", fr.pool_arm(SEED, "BASE"))
    full = fr.e1_fit_recent(raster, ys, 1.0)
    assert all(np.array_equal(full[k], fits["multi", 1.0][k]) for k in full)
    assert fr.e1_score(raster, ys, fr.e1_fit_recent(raster, ys, 0.25)) != fr.e1_capacity(raster, ys)
    for f in (0.0, 1.01, -0.5):
        with pytest.raises(ValueError, match="REFUSED"):
            fr.e1_fit_recent(raster, ys, f)


def test_coverage_cells_reproduce_the_refit_read_and_nocoin_is_exact(born):
    _, fits, rasters = born
    snaps, _ = fr.dose_snapshots(SEED, coin=False, marks=MARKS)
    cells = fr.cov_arm(SEED, "NOCOIN", snaps[320], fits)
    for c in cells:
        assert c["mc_cov_by_gain"]["1.0"] == c["mc_refit_by_gain"]
        assert c["mc_cov_by_gain"]["1.0"] == c["mc_by_gain"]


def test_f_star_needs_every_higher_f_no_harm():
    margins = {"rank1": 0.02, "multi": 0.04}
    good, bad = {f: 0.0 for f in fr.COV_F}, {f: 0.0 for f in fr.COV_F}
    bad[1.0] = -0.5  # f 1.0 fails: no labelled f qualifies (the f* rule needs every f above it)

    def cells(level):
        out = []
        for s in fr.DOSE_STREAMS:
            for seed in range(6):
                jit = 0.0001 * seed
                for arm, cov in (("NOCOIN", 1.0), ("COIN", None)):
                    v = {str(f): (1.0 if cov else 1.0 + level[f] + jit) for f in fr.COV_F}
                    out.append(
                        {
                            "seed": seed,
                            "arm": arm,
                            "stream": s,
                            "gains": [1.0],
                            "mc": 1.0 if arm == "NOCOIN" else 0.5,
                            "mc_by_gain": [1.0],
                            "mc_refit_by_gain": [v["1.0"]],
                            "mc_cov": v,
                            "mc_cov_by_gain": {k: [x] for k, x in v.items()},
                            "law_not_met": [],
                        }
                    )
        return out

    born = [
        {"seed": i, "stream": s, "mc_by_gain": [1.0]} for s in fr.DOSE_STREAMS for i in range(6)
    ]
    good_read = fr.cov_reading(born, cells(good), margins)
    assert good_read["f_star"] == 0.9  # r2: f* from the labelled 1.0 and 0.9 only
    assert set(good_read["cells"]) == {f"{s}@f{f}" for s in fr.DOSE_STREAMS for f in (1.0, 0.9)}
    assert fr.cov_reading(born, cells(bad), margins)["f_star"] == "no tested coverage recovers"


# Drift read (docs/handoff/join-scale/DRIFT-READ-LINE-1211.md)


def test_joiner_depths_follow_the_rows_and_label_reach():
    snaps, _ = fr.dose_snapshots(SEED, coin=False, marks=(256, 384))
    pool = snaps[384]
    depth, label = fr.joiner_depths(pool)
    for j in range(rp.N, 384):
        pres = {int(p) for p in pool.pre[j]} - {j}
        joiners = [p for p in pres if p >= rp.N]
        assert depth[j] == (1 + max(depth[p] for p in joiners) if joiners else 0)
        assert (label[j] == "BORN_FED") == any(p < rp.N for p in pres)
    groups, deepest = fr.drift_bands(depth)
    assert sum(len(u) for _, u in groups) == 384 - rp.N
    assert set(deepest[1]) <= set(groups[-1][1])
    assert all(len(u) >= fr.DRIFT_MIN_BAND for _, u in groups[1:])


def test_drift_bands_merge_a_thin_deep_band_downward():
    depth = {i: 0 for i in range(40)} | {100: 9} | {200 + i: 1 for i in range(20)}
    groups, deepest = fr.drift_bands(depth)
    groups = dict(groups)
    assert set(groups) == {"0-0", "1-"} and 100 in groups["1-"]  # the 1-joiner 8+ band merged
    assert deepest == ("8-", [100])  # reported beside, unmerged


def test_drift_bands_merge_a_thin_middle_band_too():
    # C's find on seed 48493: a thin "1-1" band (19 joiners) between full bands stayed gated
    depth = {i: 0 for i in range(30)} | {100 + i: 1 for i in range(19)}
    depth |= {200 + i: 9 for i in range(40)}
    groups, _ = fr.drift_bands(depth)
    assert all(len(u) >= fr.DRIFT_MIN_BAND for _, u in groups)
    assert dict(groups).keys() == {"0-1", "8-"}


def test_drift_reading_gates_gain_one_on_every_band():
    def cell(joiner_p90, band_p90, gain=1.0):
        q = lambda v: [0.0, 0.0, 0.1, v, 1.0]  # noqa: E731
        return {
            "seed": 1,
            "n": 1024,
            "stream": "rank1",
            "gain": gain,
            "born": q(0.8),
            "joiners": q(joiner_p90),
            "bands": {"0-0": {"n": 9, "q": q(band_p90)}},
            "law_not_met": [],
        }

    assert fr.drift_reading([cell(0.84, 0.85)])["verdict"] == "PASS"
    assert fr.drift_reading([cell(0.84, 0.86)])["verdict"] == "FAIL"  # the deep band breaches
    assert fr.drift_reading([cell(0.84, 0.85), cell(1.0, 1.0, gain=3.0)])["verdict"] == "PASS"
    assert fr.drift_reading([cell(0.9, 0.85)])["verdict"] == "FAIL"


def x3_wrap(pool):
    """Planted fail (C+D r1 item 3, D's blocker): the same coin-off joins with each joiner's row
    weights scaled x3 within sign."""

    class X3(type(pool)):
        def apply_join(self, record, *, dry=False):
            record = dict(record, w_row=[3.0 * x for x in record["w_row"]])
            return super().apply_join(record, dry=dry)

    pool.__class__ = X3
    return pool


def test_the_x3_plant_reads_fail_at_1024():
    """Dev seed 0 (the tests' seed): the plant must FAIL the gain-1.0 gate at 1,024; the
    confirmatory plant run repeats it on its own board seed."""
    cells = fr.drift_seed(SEED, marks=(1024,), wrap=x3_wrap)
    assert fr.drift_reading(cells)["by_mark"][1024] == "FAIL"


def test_the_lift_binds_to_the_largest_mark_that_passed_with_all_below():
    def cell(n, p90):
        q = [0.0, 0.0, 0.1, p90, 1.0]
        return {
            "seed": 1,
            "n": n,
            "stream": "rank1",
            "gain": 1.0,
            "born": [0.0, 0.0, 0.1, 0.8, 1.0],
            "joiners": q,
            "bands": {},
            "law_not_met": [],
        }

    r = fr.drift_reading([cell(1024, 0.8), cell(2048, 0.8), cell(4096, 0.9)])
    assert r["by_mark"] == {1024: "PASS", 2048: "PASS", 4096: "FAIL"} and r["lift_to"] == 2048
    assert fr.drift_reading([cell(1024, 0.9), cell(2048, 0.8)])["lift_to"] is None
    assert fr.drift_reading([cell(n, 0.8) for n in fr.DRIFT_MARKS])["lift_to"] == 4096


# ---- drift attribution diagnostic (DRIFT-ATTRIBUTION-PREDATA-1211.md r1) -----------------------


def _attr_snap(mark=400):
    snaps, _ = fr.dose_snapshots(0, coin=False, marks=(256, mark))
    return snaps[mark]


def _rank1_rate(pool, gain=1.0):
    inputs, _ = fr.pool_stream(0, "rank1", pool, n=200)
    return fr.pool_raster(pool, inputs, "drive", gain)


def test_attr_rebuilt_pool_runs_like_the_snapshot():
    # every non-BASE arm is a fresh pool over the snapshot's arrays: unchanged, it must tick alike
    from snn_data_lake.reservoir import recurrent_pool as rp

    snap = _attr_snap()
    copy = rp.KernelLsmPool(
        snap.pre.copy(),
        snap.w.copy(),
        snap.config,
        snap.form,
        snap.w_in.copy(),
        window=0,
        s_settle=snap.s_settle,
    )
    assert np.array_equal(_rank1_rate(fr.copy_pool(snap)), _rank1_rate(copy))


def test_attr_law_per_arm_base_meets_dale_unsigned_does_not():
    snap = _attr_snap()
    _, w_base, _, _ = fr.attr_arm_pool(snap, 0, "BASE")
    _, w_uns, _, _ = fr.attr_arm_pool(snap, 0, "UNSIGNED")
    assert fr.dale_met(snap, w_base) and not fr.dale_met(snap, w_uns)
    # the re-drawn u keep |w| and the pres; only signs from signed pres differ
    assert np.allclose(np.abs(w_uns), np.abs(w_base))
    assert np.array_equal(w_uns[:256], w_base[:256])


def test_attr_matched_arms_hit_their_targets_on_a_planted_cause():
    snap = _attr_snap()
    snap.w_in[256:] *= 3.0  # plant: joiner encoder rows three times too large
    snap.w[256:] *= 2.0  # plant: joiner rows twice the born |w|
    _, _, w_in, _ = fr.attr_arm_pool(snap, 0, "ENC_MATCHED")
    born_norm = np.median(np.linalg.norm(w_in[:256], axis=1))
    assert np.allclose(np.linalg.norm(w_in[256:], axis=1), born_norm)
    _, w, _, past = fr.attr_arm_pool(snap, 0, "ROW_MATCHED")
    born_sum = np.median(np.abs(w[:256]).sum(axis=1))
    assert np.isclose(np.median(np.abs(w[256:]).sum(axis=1)), born_sum)
    assert past >= 0


def test_attr_enc_arm_removes_a_planted_encoder_excess():
    snap = _attr_snap()
    snap.w_in[256:] *= 3.0
    base = _rank1_rate(fr.attr_arm_pool(snap, 0, "BASE")[0]).mean(axis=0)
    enc = _rank1_rate(fr.attr_arm_pool(snap, 0, "ENC_MATCHED")[0]).mean(axis=0)
    gap = lambda r: np.quantile(r[256:], 0.9) - np.quantile(r[:256], 0.9)  # noqa: E731
    assert gap(enc) < gap(base)


def test_attr_base_reproduces_the_drift_read_gap():
    # section 4's anchor, in small: BASE's gain-1 rank1 gap = drift_seed's, within 1e-9
    rows = fr.attr_seed(0, marks=(400,), streams=("rank1",), arms=("BASE",))
    drift = fr.drift_seed(0, marks=(400,), streams=("rank1",))
    c = next(c for c in rows[0]["arms"]["BASE"]["cells"] if c["gain"] == 1.0)
    d = next(d for d in drift if d["gain"] == 1.0)
    assert abs(c["gap"] - (d["joiners"][3] - d["born"][3])) < 1e-9
    assert rows[0]["arms"]["BASE"]["dale_met"] and "null" in c


def test_attr_reading_rule():
    def rows(gaps):
        def cells(gap):
            return [{"stream": "rank1", "gain": 1.0, "gap": gap, "born_p90": 0.7, "depth": {}}]

        return [{"n": 1024, "arms": {a: {"cells": cells(gaps[a])} for a in fr.ATTR_ARMS}}]

    forcing = dict(BASE=0.06, UNSIGNED=0.0, ENC_MATCHED=0.055, ROW_MATCHED=0.06, BOTH=0.0)
    assert fr.attr_reading(rows(forcing))[1024]["reading"] == "forcing"
    mixed = dict(BASE=0.06, UNSIGNED=0.03, ENC_MATCHED=0.03, ROW_MATCHED=0.06, BOTH=0.0)
    assert fr.attr_reading(rows(mixed))[1024]["reading"] == "mixed: forcing, encoder row"
    none = dict(BASE=0.06, UNSIGNED=0.06, ENC_MATCHED=0.06, ROW_MATCHED=0.06, BOTH=0.05)
    assert fr.attr_reading(rows(none))[1024]["reading"] == "unexplained"


# ---- forcing-rule stage 1 (FORCING-RULE-PREDATA-1211.md r1) ------------------------------------


def test_force_factors_give_mean_zero_and_keep_their_moment():
    p_e, p_i = 8 / 9, 1 / 9
    c_e, c_i = fr.force_factors(p_e, p_i, "MAG")
    assert np.isclose(p_e * c_e, p_i * c_i) and np.isclose(p_e * c_e + p_i * c_i, 1.0)
    assert np.isclose(p_e * c_e**2 + p_i * c_i**2, 2.53125)  # MAG's ~2.5x second moment
    c_e, c_i = fr.force_factors(p_e, p_i, "MAG_RMS")
    assert np.isclose(p_e * c_e, p_i * c_i) and np.isclose(p_e * c_e**2 + p_i * c_i**2, 1.0)
    assert fr.force_factors(1.0, 0.0, "MAG") is None  # before the first I joiner: counted


def _force_check(arm, mark=1024):
    snaps, _ = fr.dose_snapshots(0, coin=False, marks=(256, mark))
    snap = snaps[mark]
    pool, pre, w, unbalanced = fr.force_arm_pool(snap, 0, arm)
    signs = np.asarray(snap.signs)
    signed = signs[pre[256:]] != 0
    return snap, pool, pre, w, unbalanced, signs, signed


def test_force_mag_arms_balance_keep_dale_and_round_trip_above_the_bound():
    for arm in ("MAG", "MAG_RMS"):
        snap, pool, pre, w, unbalanced, signs, signed = _force_check(arm)
        check = type("S", (), {"signs": signs, "pre": pre})()
        assert fr.dale_met(check, w)
        assert np.array_equal(pre, snap.pre) and np.array_equal(w[:256], snap.w[:256])
        assert unbalanced > 0  # joins 256-263 (no I joiner yet) are counted, never forced
        ok, wmax = fr.fixed_point_check(fr.copy_pool(pool), w)
        assert ok and wmax > float(snap.config["w"])  # D's red: weights past w round-trip
        base_mean = np.mean(snap.w[256:][signed])
        assert abs(np.mean(w[256:][signed])) < base_mean / 5  # expected-zero balance, large fixture


def test_force_pres_draws_signed_pres_half_and_half_inside_the_bound():
    snap, pool, pre, w, unbalanced, signs, signed = _force_check("PRES")
    check = type("S", (), {"signs": signs, "pre": pre})()
    assert fr.dale_met(check, w)
    assert np.allclose(np.abs(w), np.abs(snap.w))  # |u| as BASE
    assert np.array_equal(pre[:256], snap.pre[:256])
    share_i = np.mean(signs[pre[256:]][signed] < 0)
    assert 0.4 < share_i < 0.6
    assert np.abs(w).max() <= float(snap.config["w"])


def test_force_reading_choice_rule():
    def row(n, gaps, w2):
        def arm(a):
            return {
                "dale_met": True,
                "law_met": True,
                "fixed_point_ok": True,
                "moments": {"born": {"E_w2": 1.0}, "joiners": {"E_w2_signed_pre": w2[a]}},
                "cells": [{"stream": "rank1", "gain": 1.0, "gap": gaps[a], "born_p90": 0.7}],
            }

        return {"n": n, "arms": {a: arm(a) for a in fr.FORCE_ARMS}}

    w2 = {"BASE": 1.0, "MAG": 2.5, "MAG_RMS": 1.0, "PRES": 1.0}
    gaps = {"BASE": 0.06, "MAG": 0.0, "MAG_RMS": 0.002, "PRES": 0.002}
    r = fr.force_reading([row(1024, gaps, w2), row(4096, gaps, w2)])
    # all eligible, all within 0.05 at 4,096; MAG loses on E[w^2]; PRES changes fewer laws
    assert set(r["eligible"]) == {"MAG", "MAG_RMS", "PRES"} and r["choice"] == "PRES"
    gaps = {"BASE": 0.06, "MAG": 0.0, "MAG_RMS": 0.03, "PRES": 0.04}
    r = fr.force_reading([row(1024, gaps, w2), row(4096, gaps, w2)])
    assert r["eligible"] == ["MAG"] and r["choice"] == "MAG"


def test_mag_rms_bound_is_four_w_at_any_n_and_round_trips():
    # FORCING-RULE-AMENDMENTS-CONDITIONAL A2 + D: the derived bound, and no built entry past it
    from snn_data_lake.reservoir.kernel_tick import _quantise

    c_i, c_e = fr.mag_rms_factor_max(10**6)
    assert c_i == fr.MAG_RMS_C_I_MAX == 4.0 and np.isclose(c_e, 1 / np.sqrt(8))
    snaps, _ = fr.dose_snapshots(0, coin=False, marks=(256, 4096))
    snap = snaps[4096]
    pool, pre, w, _ = fr.force_arm_pool(snap, 0, "MAG_RMS")
    bound = float(snap.config["w"])
    signs = np.asarray(snap.signs)[pre]
    assert np.all(np.abs(w[signs < 0]) <= fr.MAG_RMS_C_I_MAX * bound)
    assert np.all(np.abs(w[signs >= 0]) <= bound)
    ok, _ = fr.fixed_point_check(fr.copy_pool(pool), w)
    edge = np.array([fr.MAG_RMS_C_I_MAX * bound, -fr.MAG_RMS_C_I_MAX * bound])
    q = _quantise(edge, pool.frac_bits)
    assert ok and np.array_equal(
        q / 2.0**pool.frac_bits, np.rint(edge * 2**pool.frac_bits) / 2.0**pool.frac_bits
    )
    assert float(np.abs(q).max()) * pre.size < 2.0**62


def test_pres_bound_is_w_at_any_n_and_round_trips():
    # FORCING-RULE-AMENDMENTS-CONDITIONAL B2 + D: no PRES entry past w; +-w round-trips
    snaps, _ = fr.dose_snapshots(0, coin=False, marks=(256, 4096))
    snap = snaps[4096]
    pool, pre, w, _ = fr.force_arm_pool(snap, 0, "PRES")
    assert np.abs(w).max() <= float(snap.config["w"])
    ok, _ = fr.fixed_point_check(fr.copy_pool(pool), w)
    assert ok


def _s2_rows(gaps, n=1024, born=0.4, degree=(30, 100)):
    """Constructed stage 2 rows: gaps[arm] = (rank1 g1 gap, multi g0.1 gap)."""

    def arm(a):
        r1, mu = gaps[a]
        return {
            "dale_met": True,
            "law_met": True,
            "born_rows_equal": True,
            "degree": {"max_I": degree[0] if a == "BASE" else degree[1]},
            "cells": [
                {"stream": "rank1", "gain": 1.0, "gap": r1, "born_p90": 0.7, "bands": {}},
                {"stream": "multi", "gain": 0.1, "gap": mu, "born_p90": born, "bands": {}},
            ],
        }

    return [{"seed": 1, "n": n, "arms": {a: arm(a) for a in gaps}}]


def test_stage2_reading_rules():
    good = {"BASE": (0.06, 0.04), "MAG_RMS": (0.0, 0.0), "PRES": (0.001, 0.0)}
    plant = {"MAG_RMS": (0.2, 0.1), "PRES": (0.2, 0.1)}
    r = fr.stage2_reading(_s2_rows(good), _s2_rows(plant), pres_signed=False)
    assert not r["void"] and r["passed"] == ["MAG_RMS", "PRES"] and r["choice"] == "MAG_RMS"
    assert r["arms"]["MAG_RMS"]["lift_to"] == 1024
    r = fr.stage2_reading(_s2_rows(good), _s2_rows(plant), pres_signed=True)
    assert r["choice"] == "PRES"  # fewer laws once G3's owner signed (d)
    # BASE passing multi is reported only (C+D 06:49Z); BASE passing rank1 VOIDs the read
    r = fr.stage2_reading(
        _s2_rows({**good, "BASE": (0.06, 0.0)}), _s2_rows(plant), pres_signed=False
    )
    assert not r["void"] and r["base_fails"]["multi"] is False
    r = fr.stage2_reading(
        _s2_rows({**good, "BASE": (0.0, 0.04)}), _s2_rows(plant), pres_signed=False
    )
    assert r["void"] and r["choice"] is None
    # a candidate that harms the multi cell where BASE passes is still gated (D's fold)
    bad = {**good, "MAG_RMS": (0.0, 0.03)}
    r = fr.stage2_reading(_s2_rows(bad), _s2_rows(plant), pres_signed=False)
    assert r["passed"] == ["PRES"] and r["choice"] == "PRES"
    # a plant that does not fire VOIDs that candidate
    r = fr.stage2_reading(_s2_rows(good), _s2_rows({**plant, "PRES": (0.0, 0.1)}), pres_signed=True)
    assert r["arms"]["PRES"]["void"] and r["choice"] == "MAG_RMS"
    # saturated multi (born p90 >= 0.95) is unreadable, not gated
    r = fr.stage2_reading(_s2_rows(good, born=0.97), _s2_rows(plant, born=0.97), False)
    assert r["readable_multi"][1024] is False


def test_stage2_plant_fires_on_mag_rms_at_1024_dev_seed():
    rows = fr.force_seed(0, marks=(1024,), streams=("rank1",), arms=("MAG_RMS",), plant=True)
    c = next(c for c in rows[0]["arms"]["MAG_RMS"]["cells"] if c["gain"] == 1.0)
    assert c["gap"] > fr.DRIFT_SLACK


def test_mag_rms_refuses_an_entry_past_the_bound_when_the_mix_changes(monkeypatch):
    # C's fold: a mix with no I joiner after the first (for the 135 joins to 400, >= C's 30)
    # pushes c_I past 4 (sqrt(135) at 400): refused by name on dev seed 0
    real = fr.dose_sign

    def drifted(j):
        i = j - 256
        return -1 if i == 8 else (1 if i < 144 else real(j))

    monkeypatch.setattr(fr, "dose_sign", drifted)
    snaps, _ = fr.dose_snapshots(0, coin=False, marks=(256, 400))
    with pytest.raises(ValueError, match="REFUSED: MAG_RMS bound"):
        fr.force_arm_arrays(snaps[400], 0, "MAG_RMS")


# ---- forcing gate 2 (FORCING-GATE2-PREDATA-1211.md r1) -----------------------------------------


def test_gate2_binomial_bound_is_exact():
    table = {60: 4, 64: 4, 68: 5, 88: 5, 92: 6, 112: 6, 116: 7, 124: 7}
    assert all(fr.binom_bound(m) == c for m, c in table.items())
    assert fr.binom_bound(0) == 0


def test_gate2_null_shrinks_with_band_size_and_uses_linear_quantiles():
    rate = np.random.default_rng(1).random(256)
    small, large = fr.gate2_null(rate, 20, 0, 0), fr.gate2_null(rate, 2000, 0, 0)
    assert small > large > 0
    assert fr.gate2_null(rate, 20, 0, 0) == small  # keyed rng: reproducible
    assert np.quantile([0.0, 1.0], 0.9) == 0.9  # numpy's default "linear" method (2d)


def _g2(marks=(400, 512)):
    import json

    n = json.loads(json.dumps(fr.gate2_null_seed(0, marks=marks)))
    r = json.loads(json.dumps(fr.gate2_seed(0, n, marks=marks)))
    return fr.int_keys(n), fr.int_keys(r), fr.gate2_summary([n], marks)


def test_gate2_phase2_refuses_cells_that_differ_from_phase1():
    n, _, _ = _g2()
    arm = next(iter(n["cells"]))
    n["cells"][arm].popitem()
    with pytest.raises(ValueError, match="cells differ from phase 1"):
        fr.gate2_seed(0, n, marks=(400, 512))


def test_gate2_count_rule_overall_rule_and_void():
    n, r, s = _g2()
    marks = (400, 512)
    res = fr._gate2_marks("PRES", [r], [n], s, marks)
    assert res[512]["M"] == s["M"]["PRES"][512] and res[512]["c"] == fr.binom_bound(res[512]["M"])
    # plant breaches in band cells: up to c(M) passes, one more fails
    cells = [cid for cid, c in n["cells"]["PRES"].items() if c["first"] == 400]
    c400 = s["c"]["PRES"][400]
    for k, cid in enumerate(cells[: c400 + 1]):
        r["arms"]["PRES"][400]["cells"][cid] = 1.0
        assert fr._gate2_marks("PRES", [r], [n], s, marks)[400]["pass"] == (k + 1 <= c400)
    # an overall breach fails the mark whatever the count
    _, r2, _ = _g2()
    r2["arms"]["MAG_RMS"][512]["overall"]["rank1"] = 0.051
    assert not fr._gate2_marks("MAG_RMS", [r2], [n], s, marks)[512]["pass"]
    # BASE passing rank1 everywhere VOIDs the read
    out = fr.gate2_reading([r2], [n], s, [r2], [n], s, True)
    assert out["void"] == all(v["pass"] for v in out["base_rank1"].values())


# ---- forcing gate 3: shadow-born reference (FORCING-GATE3-SHADOW-PREDATA-1211.md r0) ----------


def test_gate3_shadow_rows_are_born_law_keyed_and_prefix_stable():
    assert fr.born_law_reproduces(0)  # red (iii): the row function is the born draw
    pre, w, enc = fr.shadow_rows(0, 8, 0.25, 20)
    pre2, w2, enc2 = fr.shadow_rows(0, 8, 0.25, 40)
    assert np.array_equal(pre, pre2[:20]) and np.array_equal(w, w2[:20])
    assert np.array_equal(enc, enc2[:20])
    assert pre.min() >= 0 and pre.max() < 256 and np.abs(w).max() <= 0.25
    assert not np.array_equal(fr.shadow_rows(1, 8, 0.25, 20)[0], pre)  # keyed by seed


def test_gate3_two_sample_null_is_keyed_and_shrinks_with_n():
    rate = np.random.default_rng(1).random(400)
    two = fr.gate3_null(rate, 300, 0, 0)
    assert two > 0 and two == fr.gate3_null(rate, 300, 0, 0)  # keyed rng: reproducible
    assert fr.gate3_null(rate, 30, 0, 0) > fr.gate3_null(rate, 300, 0, 0)


def _g3(marks=(400, 512)):
    import json

    n = json.loads(json.dumps(fr.gate3_null_seed(0, marks=marks, arms=fr.GATE2_ARMS)))
    r = json.loads(json.dumps(fr.gate3_seed(0, n, marks=marks)))
    return fr.int_keys(n), fr.int_keys(r), fr.gate2_summary([n], marks)


def test_gate3_reds_hold_and_phase2_refuses_changed_shadows_and_judges_against_shadow():
    n, r, s = _g3()
    assert all(n["reds"].values()), n["reds"]  # (i)-(v) on a real seed
    bad = dict(n, shadow_rate_sha={k: "0" * 16 for k in n["shadow_rate_sha"]})
    with pytest.raises(ValueError, match="shadow rates differ"):
        fr.gate3_seed(0, bad, marks=(400, 512))
    marks = (400, 512)
    # an overall gap just above the fixed slack passes when the shadow null is wider, fails above it
    bar = max(0.05, n["null"]["rank1:256"])
    r["arms"]["MAG_RMS"][512]["overall"]["rank1"] = bar - 1e-9
    for cid in n["cells"]["MAG_RMS"]:
        for m in marks:
            r["arms"]["MAG_RMS"][m]["cells"][cid] = -1.0
    r["arms"]["MAG_RMS"][400]["overall"] = {"rank1": -1.0, "multi": -1.0}
    r["arms"]["MAG_RMS"][512]["overall"]["multi"] = -1.0
    assert fr._gate3_marks("MAG_RMS", [r], [n], s, marks)[512]["pass"]
    r["arms"]["MAG_RMS"][512]["overall"]["rank1"] = bar + 1e-9
    assert not fr._gate3_marks("MAG_RMS", [r], [n], s, marks)[512]["pass"]
    # a false phase-1 red VOIDs the read
    n2 = dict(n, reds=dict(n["reds"], i_born_equal=False))
    assert fr.gate3_reading([r], [n2], s, [r], [n2], s, True)["void"]


# ---- forcing gate 4: bar-sized plant (FORCING-GATE4-PLANT-PREDATA-1211.md) --------------------


@pytest.mark.parametrize("arm", ["MAG_RMS", "PRES"])
def test_gate4_plant_shift_keeps_dale_bound_and_touches_only_signed_joiner_entries(arm):
    snaps, _ = fr.dose_snapshots(0, coin=False, marks=(256, 512))
    snap = snaps[512]
    pre, w, _ = fr.force_arm_arrays(snap, 0, arm)
    bound = float(snap.config["w"])
    signs = np.asarray(snap.signs)
    for d in (0.05, 0.4, 1.0):
        new, info = fr.plant_shift(pre, w, signs, arm, d, bound)
        assert np.array_equal(new[:256], w[:256])  # born rows byte-equal
        signed = np.zeros_like(pre, dtype=bool)
        signed[256:] = pre[256:] >= 256
        assert np.array_equal(new[~signed], w[~signed])  # only joiner signed-pre entries move
        s = signs[pre[signed]]
        c_i = fr.MAG_RMS_C_I_MAX if arm == "MAG_RMS" else 1.0
        assert np.all(new[signed][s > 0] >= 0) and np.all(new[signed][s > 0] <= bound)
        assert np.all(new[signed][s < 0] <= 0) and np.all(new[signed][s < 0] >= -c_i * bound)
        assert 0 < info["mean_shift"] <= d * bound + 1e-12 and 0 <= info["clip_share"] <= 1
    # the pool takes the float: planted pool differs from unplanted only where plant_shift moved
    pool, _, pw, _ = fr.force_arm_pool(snap, 0, arm, plant=0.4)
    assert np.array_equal(np.asarray(pool.w), fr.plant_shift(pre, w, signs, arm, 0.4, bound)[0])


def test_gate4_delta_rule_prefers_both_streams_then_rank1_then_none():
    def row(vals):
        return {"delta": {d: {a: v for a in fr.STAGE2_CANDIDATES} for d, v in vals.items()}}

    both = row({0.1: {"rank1": 0.11, "multi": 0.04}, 0.2: {"rank1": 0.12, "multi": 0.06}})
    grid = (0.1, 0.2)
    assert fr.gate4_delta([both], grid) == {"delta": 0.2, "basis": "both", "multi_sensitive": True}
    only = row({0.1: {"rank1": 0.11, "multi": 0.0}, 0.2: {"rank1": 0.2, "multi": 0.01}})
    assert fr.gate4_delta([only], grid) == {
        "delta": 0.1,
        "basis": "rank1",
        "multi_sensitive": False,
    }
    none = row({0.1: {"rank1": 0.05, "multi": 0.0}, 0.2: {"rank1": 0.09, "multi": 0.0}})
    assert fr.gate4_delta([none], grid)["delta"] is None
    # sensitive multi but never both at one delta: no delta*, never a silent fall back to rank1
    odd = row({0.1: {"rank1": 0.2, "multi": 0.0}, 0.2: {"rank1": 0.05, "multi": 0.06}})
    assert fr.gate4_delta([odd], grid) == {"delta": None, "basis": None, "multi_sensitive": True}


def test_gate4_structure_carries_the_float_plant_not_x3():
    # found at the dev-seed smoke: `plant and arm != "BASE"` turned a float delta into True (x3)
    s, snaps = fr.gate2_structure(0, (512,), ("MAG_RMS",), plant=0.4)
    pool, pre, w, _ = s[512]["MAG_RMS"]
    base_pre, base_w, _ = fr.force_arm_arrays(snaps[512], 0, "MAG_RMS")
    want, _ = fr.plant_shift(base_pre, base_w, snaps[512].signs, "MAG_RMS", 0.4, 0.25)
    assert np.array_equal(np.asarray(pool.w), want)
