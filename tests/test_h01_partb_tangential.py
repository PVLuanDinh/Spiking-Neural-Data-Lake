"""G4 Part B instrument (amendment 2026-10-07): the tangential frame, the F / G / P arms, the
planted generator, the reading and the exposure gate, on SYNTHETIC populations (a few hundred
units near the white-matter circle); no H01 file, no network, no Brain, no lake.

  PYTHONUTF8=1 PYTHONPATH=src pytest tests/test_h01_partb_tangential.py -q --no-cov
"""

import json
import math

import numpy as np
import pytest

from snn_data_lake.growth import grown_cascade as gc
from snn_data_lake.instruments import h01_distance_kernel as t3
from snn_data_lake.instruments import h01_partb_tangential as pb

N = 240


def _pop(seed=0, n=N, monotone=True):
    rng = np.random.default_rng(seed)
    cx, cy = t3.region_centre()
    r = rng.uniform(1500.0, 1800.0, n)
    th = rng.uniform(-1.0, -0.85, n)
    z = rng.uniform(0.0, 60.0, n)
    band = np.minimum(((1800.0 - r) / 300.0 * 7).astype(int), 6)  # layer 0 outermost
    if not monotone:
        band = rng.permutation(band)
    xyz = np.c_[cx + r * np.cos(th), cy + r * np.sin(th), z]
    return pb.make_pop(xyz, band, rng.choice([-1, 1], n))


_POP = _pop()
_PATH_CELLS = pb.pathway_expected(next(r.truth for r in pb.PLAN if r.truth.get("pathway")), _POP)[0]


@pytest.fixture(scope="module")
def pop():
    return _POP


@pytest.fixture(scope="module")
def n_all(pop):
    return pb._all_pairs_n(pop)


def test_frame_violation_monotone_vs_shuffled():
    p, q = _pop(), _pop(monotone=False)
    assert pb.frame_violation(p.layer, p.fr[0]) == (0.0, 0)
    assert pb.frame_violation(q.layer, q.fr[0])[0] > 0.25


def test_dtan_wraps_theta_and_ignores_nothing_in_z():
    fr = (
        np.array([1000.0, 1000.0]),
        np.array([math.pi - 0.005, -math.pi + 0.005]),
        np.array([0.0, 30.0]),
    )
    d = pb.d_tan(fr, np.array([0]), np.array([1]))[0]
    assert math.isclose(
        d, math.hypot(1000.0 * 0.01, 30.0), rel_tol=1e-9
    )  # unwrapped it would be ~6283


def test_all_pairs_counts_every_ordered_pair_once(pop, n_all):
    assert int(n_all.sum()) == N * (N - 1)


def test_hists_partition_the_same_pairs_and_are_deterministic(pop, n_all):
    truth = {"form": "gauss", "width": 60.0}
    h, _ = pb.build_hists(pop, 10020, n_all=n_all, truth=truth, n_edges=1200)
    assert int(h.n_fold.sum()) == int(h.n_block.sum()) == N * (N - 1)
    assert int(h.k_fold.sum()) == int(h.k_block.sum()) > 0
    assert 0.85 * 1200 < int(h.k_fold.sum()) < 1.15 * 1200
    h2, _ = pb.build_hists(pop, 10020, n_all=n_all, truth=truth, n_edges=1200)
    assert np.array_equal(h.k_fold, h2.k_fold) and np.array_equal(h.n_fold, h2.n_fold)
    h3, _ = pb.build_hists(pop, 10021, n_all=n_all, truth=truth, n_edges=1200)
    assert not np.array_equal(h.n_fold, h3.n_fold)


def test_planted_scale_refuses_a_clipped_world(pop, n_all):
    with pytest.raises(ValueError):
        pb.planted_scale({"form": "gauss", "width": 60.0}, pop, n_all, 10**8, np.ones(pb.N_CELL))


def test_kernel_world_beats_its_flat_twin_and_flat_world_does_not(pop, n_all):
    g = pb._unit(pop, 10030, n_all, {"form": "gauss", "width": 60.0}, 1200)
    f = pb._unit(pop, 10031, n_all, {"form": "flat"}, 1200)
    assert g["neuron"]["G-F"] > 100.0 and g["interior"]["G-F"] != 0.0
    assert all(r["G-F"] > 0 for r in g["region"])
    assert abs(f["neuron"]["G-F"]) < 0.05 * g["neuron"]["G-F"]


def test_gate_refuses_before_a_planted_record_and_on_a_perturbed_one(pop):
    with pytest.raises(pb.ExposureRefused):
        pb.validate_planted(None, pop)
    with pytest.raises(pb.ExposureRefused):
        pb.validate_planted({"population_sha256": "x", "n_edges_target": 1}, pop)


def _st(g_f=1, p_g=1, z_gf=1, z_pg=1, r_gf=1, r_pg=1, blocks=(1, 1, 1, 1)):
    return {
        "region_blocks": [{"G-F": b, "P-G": 1} for b in blocks],
        "neuron": {"G-F": g_f, "P-G": p_g},
        "interior": {"G-F": z_gf, "P-G": z_pg},
        "region_aggregate": {"G-F": r_gf, "P-G": r_pg},
    }


@pytest.mark.parametrize(
    "kw, want",
    [
        ({}, ("PASS", "pooled")),
        ({"p_g": 0}, ("RED_POOL", "global")),
        ({"g_f": 0}, ("RED_PATHWAY_FLAT", None)),
        ({"g_f": -1}, ("RED_PATHWAY_FLAT", None)),
        ({"z_pg": -1}, ("NOT_READ_BOUNDARY", None)),
        ({"r_gf": -1}, ("NOT_READ_DISAGREE", None)),
        ({"blocks": (1, 1, -1, 1)}, ("RED_PATHWAY_FLAT_REGION", None)),  # one region is enough
        ({"blocks": (1, 0, 1, 1)}, ("RED_PATHWAY_FLAT_REGION", None)),
        ({"r_pg": 0, "z_pg": 0}, ("PASS", "pooled")),  # an unresolved state never vetoes
    ],
)
def test_reading_rows(kw, want):
    assert pb.read_partb(_st(**kw)) == want


def test_reading_refusals_come_first():
    assert pb.read_partb(_st(g_f=0), frame_ok=False) == ("REFUSED_FRAME", None)
    assert pb.read_partb(_st(), planted_ok=False) == ("REFUSED", None)


def test_band_boundary_is_strict_and_degenerate_is_not_met():
    vals = [5.0] * 8
    assert pb._state(vals, 1.0) == 0  # zero variance: NOT MET whatever its value (ruling 9)
    vals = [5.0 + 0.1 * i for i in range(8)]
    assert pb._state(vals, 1.0) == 1
    assert pb._state(vals, 6.0) == 0  # mean 5.35 does not exceed the band


def test_dbar_on_a_known_graph():
    layer = np.array([1, 1, 2, 0, 6])
    pre = np.array([0, 1, 0, 2, 3, 4])
    post = np.array([1, 0, 2, 3, 0, 1])
    got = pb.dbar(layer, pre, post)
    # in-layer nodes {0, 1, 2}; edges 0-1 (both directions), 0-2; 2->3 and 3->0 leave the layers
    assert got["N"] == 3 and got["E"] == 2 and got["dbar"] == 4 / 3 and got["reciprocal_pairs"] == 1


def test_tangential_density_is_positive_per_band(pop):
    d = pb.tangential_density(pop)
    assert d["pooled"] > 0 and all(v > 0 for v in d.values())


def _mk(name, truth, first, expect):
    return pb.PlanRow(name, truth, tuple(range(first, first + 8)), expect)


def _mini_plan():
    return (
        _mk("flat_calibration", {"form": "flat"}, 10040, None),
        _mk("flat_validation", {"form": "flat"}, 10048, "red_flat"),
        _mk("gauss", {"form": "gauss", "width": 60.0}, 10030, "red_pool"),
    )


def test_planted_stage_holds_and_the_gate_recomputes_it(pop):
    plan = _mini_plan()
    # workers=4: the units are independent and the threaded record is byte-equal to the serial
    # one (proved in test_the_threaded_planted_stage_is_byte_equal_to_the_serial_one); this test
    # is about the gate, not the path
    rec = pb.run_planted(pop, plan=plan, n_edges=1200, workers=4)
    assert rec["all_rows_hold"], {k: v.get("reading") for k, v in rec["rows"].items()}
    assert pb.validate_planted(rec, pop, plan, 1200) == rec["bands"]
    bad = dict(rec, bands={**rec["bands"], "neuron": {c: 0.0 for c in pb.CONTRASTS}})
    with pytest.raises(pb.ExposureRefused):
        pb.validate_planted(bad, pop, plan, 1200)
    other = dict(rec, population_sha256="0" * 64)
    with pytest.raises(pb.ExposureRefused):
        pb.validate_planted(other, pop, plan, 1200)


def test_pooling_positive_control_and_its_null():
    """Pathway widths planted -> P beats G by a wide margin; the same world without them -> P does
    not beat G (RED_POOL is reachable). Two classes, so every cell is populous."""
    rng = np.random.default_rng(1)
    p0 = _pop()
    p2 = pb.make_pop(p0.xyz, np.where(rng.random(N) < 0.5, 1, 2), np.ones(N, dtype=int))
    n_all = pb._all_pairs_n(p2)
    wide = {"form": "gauss", "width": 60.0, "pathway": (20.0, 250.0)}
    flat = {"form": "gauss", "width": 60.0}
    pw = [pb._unit(p2, s, n_all, wide, 1500)["neuron"]["P-G"] for s in (10050, 10051, 10052)]
    nl = [pb._unit(p2, s, n_all, flat, 1500)["neuron"]["P-G"] for s in (10060, 10061, 10062)]
    assert min(pw) > 50.0 and max(nl) < 25.0


# ---- constructed reds, the pooling gate and the record (fast: no planted stage) ----
def test_unit_trap_nm_fed_as_um_is_refused(pop):
    with pytest.raises(t3.ArtifactRefused):
        pb.make_pop(pop.xyz * 1000.0, pop.layer, pop.sign)


def test_inner_split_never_trains_on_a_held_out_fold():
    n = np.ones((pb.K, pb.K, 1, 1), dtype=np.int64)
    k = np.zeros_like(n)
    f, g = 1, 3
    k[g, :, :, :] = 1  # a pair touching the inner-held-out fold g, any partner
    k[:, g, :, :] = 1
    k[f, :, :, :] = 1  # a pair touching the outer-held-out fold f
    k[:, f, :, :] = 1
    ntr, ktr, nte, kte = pb.inner_split(n, k, f, g)
    assert int(ktr.sum()) == 0 and int(kte.sum()) > 0  # nothing touching f or g is in train
    assert (
        int(ntr.sum()) == 3 * 3 and int(nte.sum()) == 4 * 4 - 3 * 3
    )  # test = pairs touching g, not f


def test_leak_check_catches_a_leaky_split():
    assert pb.leak_free([0, 2, 4], [0, 2, 3, 4], f=1, g=3)
    assert not pb.leak_free([0, 2, 3, 4], [0, 2, 3, 4], f=1, g=3)  # g left in train
    assert not pb.leak_free([0, 1, 2], [0, 1, 2, 3], f=1, g=3)  # f left in train


def test_unsighted_pooling_turns_pg_into_not_read_and_keeps_earlier_rows():
    assert pb.read_partb(_st(), pooling_sighted=False) == ("NOT_READ_POOLING_UNSIGHTED", None)
    assert pb.read_partb(_st(g_f=0), pooling_sighted=False) == ("RED_PATHWAY_FLAT", None)
    assert pb.read_partb(_st(), frame_ok=False, pooling_sighted=False) == ("REFUSED_FRAME", None)


def _fake_unit(seed, gf=0.0, pg=0.0, form="gauss", w=60.0, block_gf=None, pathway=None):
    z = {"G-F": gf, "P-G": pg}
    region = [dict(z) for _ in range(pb.NB_REG)]
    if block_gf is not None:
        region[0] = {"G-F": block_gf, "P-G": pg}
    chk = {
        "cells": list(_PATH_CELLS),
        "planted": [60.0, 160.0],
        "fitted": list(pathway or (60.0, 160.0)),
    }
    return {
        "seed": seed,
        "pathway_check": chk,
        "neuron": dict(z),
        "interior": dict(z),
        "region": region,
        "forms": {
            "gauss": 10.0 if form == "gauss" else 0.0,
            "exp": 0.0 if form == "gauss" else 10.0,
            "mix": 11.0,
        },
        "th_forms": {f: [[math.log(w), math.log(w), 0.0]] * pb.K for f in pb.KINDS},
        "pen": [4.0] * pb.K,
        "edge_instances": 100,
    }


def _fb(x):
    """A form-band pair, the same width for both comparisons."""
    return {"form_gap_gauss": x, "form_gap_exp": x}


def _fake_rows(plan, pg_gate):
    rows = {}
    for r in plan:
        ramp = [100.0 + i for i in range(8)]
        if r.expect is None or r.expect == "red_flat":
            units = [_fake_unit(s) for s in r.seeds]
        elif r.expect == "pooling_gate":
            units = [
                _fake_unit(s, gf=ramp[i], pg=ramp[i] if pg_gate else 0.0)
                for i, s in enumerate(r.seeds)
            ]
        else:
            units = [
                _fake_unit(s, gf=ramp[i], form=r.truth["form"], w=r.truth.get("width", 60.0))
                for i, s in enumerate(r.seeds)
            ]
        rows[r.name] = {"units": units}
    return rows


def test_pooling_gate_is_a_gate_not_a_caveat(pop):
    plan = pb.PLAN
    for sighted in (True, False):
        rows = _fake_rows(plan, sighted)
        bands = pb.calibrate_bands(rows[plan[0].name]["units"])
        assert pb.pooling_sighted(plan, rows, bands, _POP) is sighted
    assert (
        pb.pooling_sighted(plan[:2], rows, bands, _POP) is False
    )  # no gate row at all: not sighted
    # the strict gate does not refuse an unsighted record; the reading does
    rec = {
        "population_sha256": pb.fingerprint(pop),
        "n_edges_target": 1200,
        "identity": pb.identity(),
        "plan": [r._asdict() for r in plan],
        "rows": _fake_rows(plan, False),
        "bands": pb.calibrate_bands(_fake_rows(plan, False)[plan[0].name]["units"]),
    }
    assert pb.validate_planted(rec, pop, plan, 1200) == rec["bands"]
    rec["rows"]["gauss100"]["units"] = [
        _fake_unit(s, w=75.0) for s in plan[2].seeds
    ]  # width off by 25%
    with pytest.raises(pb.ExposureRefused):
        pb.validate_planted(rec, pop, plan, 1200)


def test_record_is_readable_by_wiring_prior(pop, n_all):
    from snn_data_lake.growth import wiring_prior as wp

    truth = {"form": "gauss", "width": 60.0}
    h, _ = pb.build_hists(pop, 10020, n_all=n_all, truth=truth, n_edges=1200)
    rng = np.random.default_rng(0)
    edges = (rng.integers(0, N, 400), rng.integers(0, N, 400))
    units = [_fake_unit(10020 + i) for i in range(8)]
    bands = _fb(0.5)  # constant gaps: the mixture is not a MET upgrade, the Gaussian is selected
    t3_ref = {"blob_sha256": "b" * 64, "K": "mix"}
    rec = pb.build_record(pop, h, units, "PASS", "pooled", edges, "a" * 64, t3_ref, bands)
    for key in (
        "source",
        "frame",
        "a",
        "c",
        "sigma_um",
        "lambda_um",
        "beta",
        "beta_fallback",
        "dbar",
    ):
        assert key in rec
    assert rec["beta"] == 0.0 and rec["beta_fallback"] is True and rec["pathway_amplitudes"]
    assert (
        20.0 < rec["sigma_um"] < 200.0
    )  # the planted 60 um, recovered to within a factor of a few
    cells = {int(c): v for c, v in rec["pathway_amplitudes"].items()}
    assert all(0.0 < v for v in cells.values())
    a = {"unit_id": "a", "position": (0, 0, 0.0, 0.0, 0.5), "layer": "Layer 4", "sign": 1}
    b = dict(a, unit_id="b", position=(0, 0, 25.0, 0.0, 0.5))
    p = wp.attach_probabilities([a], [b], rec)[0, 0]
    assert (
        0.0 < p < 1.0
        and p < wp.attach_probabilities([a], [dict(b, position=(0, 0, 1.0, 0.0, 0.5))], rec)[0, 0]
    )


def test_region_blocks_use_the_nested_training_only_split():
    n = np.ones((pb.NB_REG, pb.NB_REG, 1, 1), dtype=np.int64)
    k = np.zeros_like(n)
    k[2, :], k[:, 2], k[0, :], k[:, 0] = (
        1,
        1,
        1,
        1,
    )  # touching the inner-held-out block 2 or outer block 0
    ntr, ktr, nte, kte = pb.inner_split(n, k, 0, 2)
    assert int(ktr.sum()) == 0 and int(ntr.sum()) == 2 * 2 and int(nte.sum()) == 3 * 3 - 2 * 2


def test_development_seeds_only_in_the_synthetic_tests():
    import pathlib
    import re

    lines = pathlib.Path(__file__).read_text(encoding="utf-8").splitlines()
    text = " ".join(ln for ln in lines if "campaign" not in ln and "findall" not in ln)
    campaign = set(range(10100, 10300)) | set(range(10300, 10358)) | {10007}
    drawn = {int(m) for m in re.findall(r"\b(1\d{4})\b", text)}
    assert not drawn & campaign, sorted(drawn & campaign)


def test_frame_statistic_is_soma_level_and_a_small_disorder_is_a_small_fraction():
    r = np.linspace(2000.0, 1000.0, 1000)  # pia outward first
    layer = np.repeat(np.arange(7), [143, 143, 143, 143, 143, 143, 142])
    assert pb.frame_violation(layer, r) == (0.0, 0)  # a clean boundary is not a violation
    mixed = layer.copy()
    mixed[500], mixed[501] = mixed[501] + 3, mixed[500]  # one deep soma stranded among shallow ones
    frac, count = pb.frame_violation(mixed, r)
    assert (
        0 < count <= 2 * pb.FRAME_WINDOW + 1 and frac == count / 1000
    )  # per soma, not per cross-band pair


def test_flat_validation_bar_is_no_positive_under_any_scoring():
    row = pb.PLAN[1]
    ramp = [50.0 + i for i in range(8)]
    calib = [_fake_unit(s) for s in pb.PLAN[0].seeds]
    bands = pb.calibrate_bands(calib)
    quiet = [_fake_unit(s) for s in row.seeds]
    assert pb._holds(row, quiet, bands, _POP)
    # a positive in ONE region block alone (neuron folds quiet): RED verdict, but the bar fails
    leak = [_fake_unit(s, block_gf=ramp[i]) for i, s in enumerate(row.seeds)]
    assert not pb._holds(row, leak, bands, _POP)
    assert not pb.no_positive_kernel(pb.states(leak, bands))


T3_PATH = t3.REPO / "tools" / "g4_t3_campaign.json"


def test_t3_gate_accepts_the_real_record_and_refuses_each_defect(tmp_path):
    import json

    ref = pb.check_t3_record(T3_PATH)
    assert (
        ref["verdict"] == "RED_EXP" and ref["K"] == "mix" and ref["git_head"] and ref["blob_sha256"]
    )
    good = json.loads(T3_PATH.read_text(encoding="utf-8"))

    def defect(name, edit, why):
        rec = json.loads(json.dumps(good))
        edit(rec)
        f = tmp_path / f"{name}.json"
        f.write_text(json.dumps(rec), encoding="utf-8")
        with pytest.raises(pb.ExposureRefused, match=why):
            pb.check_t3_record(f)

    defect("sha", lambda r: r.__setitem__("artifact_sha256", "0" * 64), "different artifact")
    defect(
        "verdict", lambda r: r["h01"]["reading"].__setitem__("verdict", "RED_FLAT"), "not a READ"
    )
    defect("refused", lambda r: r["h01"]["reading"].__setitem__("verdict", "REFUSED"), "not a READ")
    defect("nokernel", lambda r: r["h01"]["reading"].__setitem__("K", None), "not a READ")
    defect("head", lambda r: r.pop("git_head"), "no git head")
    defect("harness", lambda r: r.pop("harness_sha256"), "no git head")
    # F7 (fold-lens round 2): fields that all look right on a file that is NOT the committed blob
    fake = json.loads(json.dumps(good))
    fake["git_head"], fake["harness_sha256"] = "fake", {"x": "y"}
    f = tmp_path / "fake.json"
    f.write_text(json.dumps(fake), encoding="utf-8")
    with pytest.raises(pb.ExposureRefused, match="committed"):
        pb.check_t3_record(f)
    copy = tmp_path / "copy.json"
    copy.write_bytes(T3_PATH.read_bytes())  # the same bytes anywhere are the same record
    assert pb.check_t3_record(copy)["blob_sha256"] == ref["blob_sha256"]


def test_score_h01_demands_the_verified_t3_reference_not_any_truthy_value():
    ref = pb.check_t3_record(T3_PATH)
    pb.verify_t3_ref(ref)
    for bad in (
        {"K": "mix"},
        {**ref, "blob_sha256": "0" * 64},
        {**ref, "verdict": "REFUSED"},
        {**ref, "K": None},
        "yes",
    ):
        with pytest.raises(pb.ExposureRefused):
            pb.verify_t3_ref(bad)
    with pytest.raises(pb.ExposureRefused, match="T3"):
        pb.score_h01("no-such-artifact.npz", {"rows": {}}, t3_ref={"K": "mix"})


def test_score_h01_needs_a_t3_ref_and_provenance_names_the_harness():
    with pytest.raises(pb.ExposureRefused):
        pb.score_h01(
            "no-such-artifact.npz", {"rows": {}}, t3_ref=None
        )  # refused before any file is read
    prov = pb.provenance()
    assert len(prov["git_head"]) == 40 and set(prov["harness_sha256"]) == set(pb.HARNESS)


def test_planted_plan_is_compared_in_full_not_by_names(pop):
    plan = pb.PLAN
    rows = _fake_rows(plan, False)
    rec = {
        "population_sha256": pb.fingerprint(pop),
        "n_edges_target": 1200,
        "identity": pb.identity(),
        "plan": pb.plan_dicts(plan),
        "rows": rows,
        "bands": pb.calibrate_bands(rows[plan[0].name]["units"]),
    }
    assert pb.validate_planted(rec, pop, plan, 1200) == rec["bands"]
    for edit in (
        lambda p: p[2]["truth"].__setitem__(
            "width", 150.0
        ),  # a different truth under the same name
        lambda p: p[3].__setitem__("expect", "red_flat"),  # a weakened expectation
        lambda p: p[2].__setitem__("seeds", p[2]["seeds"][::-1]),  # reordered seeds
        lambda p: p.reverse(),  # reordered rows
    ):
        bad = dict(rec, plan=pb._plan_json(pb.plan_dicts(plan)))
        edit(bad["plan"])
        with pytest.raises(pb.ExposureRefused):
            pb.validate_planted(bad, pop, plan, 1200)


def test_form_bands_are_calibrated_for_the_contrast_selection_uses():
    """F4 (fold-lens round 2): the band for 'mixture over the chosen single form' is calibrated on
    that contrast, one band per single form, not on the mixture over the better of the two."""

    def units(triples):
        return [
            dict(_fake_unit(10020 + i), forms={"gauss": g, "exp": e, "mix": m})
            for i, (g, e, m) in enumerate(triples * 4)
        ]

    cal = units(
        [(100.0, 0.0, 101.0), (0.0, 100.0, 101.0)]
    )  # the mixture beats the better form by 1
    bands = pb.calibrate_bands(cal)
    assert bands["form_gap_gauss"] == 101.0 and bands["form_gap_exp"] == 101.0
    # its edge over the CHOSEN single form swings 1 / 101 (mean 51): inside its own band, no upgrade
    assert pb.select_form(cal, bands) == "gauss"
    clear = units(
        [(0.0, -500.0, 300.0), (0.0, -500.0, 310.0)]
    )  # a large, varying advantage over Gaussian
    assert pb.select_form(clear, _fb(1.0)) == "mix"


def _banded_frame(order):
    """Somata whose r falls from 1800 to 1500 um; `order` is each one's band, outermost first."""
    n = len(order)
    r = np.linspace(1800.0, 1500.0, n)
    th = np.linspace(-1.0, -0.85, n)
    cx, cy = t3.region_centre()
    xyz = np.c_[cx + r * np.cos(th), cy + r * np.sin(th), np.linspace(0.0, 60.0, n)]
    return xyz, np.asarray(order)


def test_a_wholly_inverted_band_order_is_refused_though_few_somata_straddle_a_boundary(monkeypatch):
    """M1 / F3 (fold-lens round 2): bands [2]*333 + [1]*333 + [0]*334 from the outside in is a
    reversed frame that only 20 / 1000 somata can see at W = 5; the whole-band order catches it."""
    inverted = [2] * 333 + [1] * 333 + [0] * 334
    xyz, layer = _banded_frame(inverted)
    pop = pb.make_pop(xyz, layer, np.ones(len(layer), dtype=int))
    assert (
        pb.frame_violation(pop.layer, pop.fr[0])[0] <= pb.FRAME_VIOLATION_MAX
    )  # the soma statistic is blind
    assert pb.frame_order_refused(pop.layer, pop.fr[0])
    xyz, layer = _banded_frame(sorted(inverted))  # the right way round: deeper bands further in
    ok = pb.make_pop(xyz, layer, np.ones(len(layer), dtype=int))
    assert not pb.frame_order_refused(ok.layer, ok.fr[0])
    assert not pb.frame_order_refused(
        np.array([0, 0, 2, 2]), np.array([9.0, 8.0, 7.0, 6.0])
    )  # a gap band
    z = {
        "xyz_nm": pop.xyz * 1000.0,
        "layer": pop.layer,
        "sign": pop.sign,
        "pre_idx": [0],
        "post_idx": [1],
    }
    monkeypatch.setattr(t3, "_verified", lambda path, pin=None: (z, "s" * 64))
    monkeypatch.setattr(pb, "validate_planted", lambda *a, **k: {})
    out = pb.score_h01("x.npz", {}, t3_ref=pb.check_t3_record(T3_PATH))
    assert out["reading"] == "REFUSED_FRAME"


def test_a_source_change_during_the_campaign_cannot_be_stamped_with_the_new_identity(
    pop, monkeypatch
):
    """S3 / F8 (fold-lens round 2): results drawn under source A must not leave stamped with B's
    hashes, in the planted stage or in the H01 read."""
    state = {"src": "A"}
    monkeypatch.setattr(pb, "_file_sha", lambda rel: state["src"])
    real_unit = pb._unit

    def unit(*a, **k):
        state["src"] = "B"  # the file changes on disk while the campaign draws
        return real_unit(*a, **k)

    monkeypatch.setattr(pb, "_unit", unit)
    plan = (pb.PlanRow("flat_calibration", {"form": "flat"}, (10020, 10021), None),)
    with pytest.raises(pb.ExposureRefused, match="changed"):
        pb.run_planted(pop, plan=plan, n_edges=600)
    state["src"] = "A"
    monkeypatch.setattr(pb, "_unit", real_unit)
    assert pb.run_planted(pop, plan=plan, n_edges=600)["identity"]["impl_sha256"]  # no drift: fine
    # the H01 read: same guard around its draws
    z = {
        "xyz_nm": pop.xyz * 1000.0,
        "layer": pop.layer,
        "sign": pop.sign,
        "pre_idx": [0, 1],
        "post_idx": [1, 2],
    }
    monkeypatch.setattr(t3, "_verified", lambda path, pin=None: (z, "s" * 64))
    monkeypatch.setattr(pb, "validate_planted", lambda *a, **k: {})

    def flip_unit(*a, **k):
        state["src"] = "B"
        return {}

    monkeypatch.setattr(pb, "score_unit", flip_unit)
    state["src"] = "A"
    with pytest.raises(pb.ExposureRefused, match="changed"):
        pb.score_h01("x.npz", {}, t3_ref=pb.check_t3_record(T3_PATH))


def test_h01_read_holds_one_seeds_histograms_at_a_time(monkeypatch, pop):
    """s2 / F10 (fold-lens round 2): the previous seed's histogram set is freed before the next
    one is allocated (about 1.7 GB each at the archived 4,000-bin size)."""
    import weakref

    refs, alive_at_build = [], []

    def build(pop_, seed, edges=None, **kw):
        alive_at_build.append(sum(r() is not None for r in refs))
        z = np.zeros((1, 1, 1, 1), dtype=np.int64)
        h = pb.Hists(*([z] * 6))
        refs.append(weakref.ref(h))
        return h, None

    monkeypatch.setattr(pb, "build_hists", build)
    monkeypatch.setattr(pb, "score_unit", lambda pop_, h: {})
    units, first = pb._score_seeds(pop, (np.zeros(1), np.ones(1)), (1, 2, 3))
    assert alive_at_build == [0, 0, 0] and [u["seed"] for u in units] == [1, 2, 3]
    assert first[0].shape == (1, 1) and len(refs) == 3


def test_pathway_recovery_is_derived_from_the_authorised_truth_not_the_record():
    """F6 (fold-lens round 2): the record's own `planted` and `cells` are never trusted."""
    truth = next(r.truth for r in pb.PLAN if r.truth.get("pathway"))
    cells, planted = pb.pathway_expected(truth, _POP)
    assert len(cells) == 2 and planted == [60.0, 160.0]

    def rec(**edit):
        chk = {"cells": list(cells), "planted": list(planted), "fitted": [60.0, 160.0]}
        return [{"pathway_check": {**chk, **edit}}]

    assert pb.pathway_recovered(truth, rec(), _POP)
    assert not pb.pathway_recovered(truth, rec(planted=[], fitted=[75.0, 190.0]), _POP)
    assert not pb.pathway_recovered(truth, rec(fitted=[75.0, 190.0], planted=[75.0, 190.0]), _POP)
    assert not pb.pathway_recovered(
        truth, rec(cells=[1, 2]), _POP
    )  # wrong pathways, self-consistent
    assert not pb.pathway_recovered(truth, rec(fitted=[60.0]), _POP)
    assert not pb.pathway_recovered(truth, rec(fitted=[60.0, float("nan")]), _POP)
    assert not pb.pathway_recovered(truth, [{}], _POP)
    assert not pb.pathway_recovered(
        {"form": "gauss", "width": 100.0}, rec(), _POP
    )  # no pathway truth


def test_pathway_recovery_is_enforced_by_the_gate_on_both_widths():
    plan = pb.PLAN
    base = _fake_rows(plan, True)
    bands = pb.calibrate_bands(base[plan[0].name]["units"])
    assert pb.pooling_sighted(plan, base, bands, _POP) is True
    gate = next(r for r in plan if r.expect == "pooling_gate")
    cases = (
        ((60.0, 160.0), True),
        ((68.0, 150.0), True),
        ((75.0, 160.0), False),
        ((60.0, 190.0), False),
        ((60.0, 160.0, 1.0), False),
    )
    for fitted, ok in cases:
        units = [
            dict(u, pathway_check={**u["pathway_check"], "fitted": list(fitted)})
            for u in base[gate.name]["units"]
        ]
        rows = {**base, gate.name: {"units": units}}
        assert pb.pooling_sighted(plan, rows, bands, _POP) is ok, fitted  # P-G fires in every case


def test_exported_form_is_the_scored_form_and_the_selection_is_disclosure_only(pop, n_all):
    """F1 (fold-lens round 2): the verdict was earned by the mixture's G / P scores, so the mixture
    is what the record exports whatever form the tangential selection prefers; the selection and
    its disagreement with T3's K are recorded."""
    truth = {"form": "gauss", "width": 60.0}
    h, _ = pb.build_hists(pop, 10020, n_all=n_all, truth=truth, n_edges=1200)
    edges = (np.zeros(2, dtype=int), np.ones(2, dtype=int))

    def rec(units, t3_k, gap):
        return pb.build_record(
            pop, h, units, "PASS", "global", edges, "a" * 64, {"K": t3_k}, _fb(gap)
        )

    gauss_units = [_fake_unit(10020 + i) for i in range(8)]
    r = rec(gauss_units, "mix", 0.5)
    assert pb.select_form(gauss_units, _fb(0.5)) == "gauss"
    assert (
        r["form"] == "mix" and r["a"] == 1.0 and r["c"] > 0.0
    )  # the scored kernel, not the selected one
    assert r["form_selected"] == "gauss" and r["form_disagrees_t3"] is True
    exp_units = [_fake_unit(10020 + i, form="exp") for i in range(8)]
    r = rec(exp_units, "exp", 0.5)
    assert r["form"] == "mix" and r["form_selected"] == "exp" and r["form_disagrees_t3"] is False
    mix_units = [_fake_unit(10020 + i) for i in range(8)]
    for i, u in enumerate(mix_units):
        u["forms"] = {
            "gauss": 10.0,
            "exp": 0.0,
            "mix": 20.0 + i,
        }  # a varying, large mixture advantage
    r = rec(mix_units, "mix", 5.0)
    assert r["form"] == "mix" and r["form_selected"] == "mix" and r["form_disagrees_t3"] is False
    assert pb.select_form(mix_units, _fb(50.0)) == "gauss"  # inside the band: no upgrade


def test_pooled_record_amplitudes_belong_to_the_delivered_widths_and_the_consumer_uses_them(
    pop, n_all
):
    from snn_data_lake.growth import wiring_prior as wp

    p2 = pb.make_pop(
        pop.xyz, np.where(np.random.default_rng(1).random(N) < 0.5, 1, 2), np.ones(N, dtype=int)
    )
    h, _ = pb.build_hists(
        p2,
        10020,
        n_all=pb._all_pairs_n(p2),
        truth={"form": "gauss", "width": 60.0, "pathway": (20.0, 250.0)},
        n_edges=1500,
    )
    units = [_fake_unit(10020 + i, form="gauss") for i in range(8)]
    edges = (np.zeros(2, dtype=int), np.ones(2, dtype=int))
    rec = pb.build_record(p2, h, units, "PASS", "pooled", edges, "a" * 64, {"K": "gauss"}, _fb(9))
    d = (np.arange(p2.nb) + 0.5) * pb.BIN
    n, k = h.n_fold.sum((0, 1)), h.k_fold.sum((0, 1))
    th = pb.fit_global(d, n, k, "mix")
    delta = pb.fit_delta(d, n, k, th, "mix", rec["penalty"])
    amp, _ = pb._profile(n, k, pb.shape(d[None, :] * np.exp(-delta)[:, None], th, "mix"))
    for c, v in rec["pathway_amplitudes"].items():
        assert math.isclose(
            v, float(amp[int(c)]), rel_tol=1e-9
        )  # N1: profiled AFTER the final offsets
    cells = [int(c) for c in rec["pathway_widths"]]
    assert cells, "no pooled pathway widths: the consumer half would be vacuous"
    # B2: the consumer's kernel for that pathway is the record's own width, not the global one
    c = cells[0]
    f = wp.kernel_shape(rec, c)
    sg, lam = rec["pathway_widths"][c]
    want = (rec["a"] * math.exp(-(40.0**2) / (2 * sg**2)) + rec["c"] * math.exp(-40.0 / lam)) / (
        rec["a"] + rec["c"]
    )
    assert math.isclose(float(f(np.array([40.0]))[0]), want)


def test_pathway_check_measures_the_scored_estimator_the_record_exports(pop):
    """F2 (fold-lens round 2): B1's recovery check fits the SAME mixture P that decides and exports,
    not a separate Gaussian fit: its fitted widths are the record's own pathway widths."""
    rng = np.random.default_rng(1)
    p2 = pb.make_pop(pop.xyz, np.where(rng.random(N) < 0.5, 1, 2), np.ones(N, dtype=int))
    truth = {"form": "gauss", "width": 100.0, "pathway": (60.0, 160.0)}
    h, _ = pb.build_hists(p2, 10052, n_all=pb._all_pairs_n(p2), truth=truth, n_edges=1500)
    unit = {"pen": [4.0] * pb.K}
    chk = pb.pathway_check(p2, h, truth, unit)
    edges = (np.zeros(2, dtype=int), np.ones(2, dtype=int))
    units = [_fake_unit(10020 + i) for i in range(8)]
    rec = pb.build_record(p2, h, units, "PASS", "pooled", edges, "a" * 64, {"K": "mix"}, _fb(9))
    assert rec["penalty"] == 4.0 and chk["cells"]
    for c, w in zip(chk["cells"], chk["fitted"], strict=True):
        assert math.isclose(w, rec["pathway_widths"][c][0], rel_tol=1e-9), (c, w)


def test_zero_exposure_cell_takes_the_pooled_amplitude_in_both_arms():
    nb = 50
    d = (np.arange(nb) + 0.5) * pb.BIN
    ntr = np.zeros((pb.N_CELL, nb))
    ktr = np.zeros_like(ntr)
    ntr[1], ktr[1, :5] = 1000.0, 20.0  # one trained cell; cell 0 has no training exposure
    nte = np.zeros_like(ntr)
    kte = np.zeros_like(ntr)
    nte[0], kte[0, :3] = 200.0, 6.0
    th = np.log([20.0, 30.0, 0.1])
    p = pb.shaped_p(d, ntr, ktr, th, "gauss")
    g = pb.shape(d[None, :], th, "gauss")
    pooled = ktr.sum() / float((ntr * g).sum())
    assert np.allclose(p[0], pooled * g[0])  # not 0.5 / 1e-300
    flat_rate = ktr.sum() / ntr.sum()
    ll_f = pb.flat_ll(ntr, ktr, nte, kte)
    want = float((kte[0] * math.log(flat_rate) + (nte[0] - kte[0]) * math.log1p(-flat_rate)).sum())
    assert math.isclose(ll_f, want)
    ll_g = pb._ll(p, nte, kte)
    assert ll_g > -2000.0 and ll_f > -2000.0  # neither arm is flung to the probability clip


def test_inner_penalty_shape_never_sees_the_inner_held_out_edges(monkeypatch):
    n = np.full((pb.K, pb.K, pb.N_CELL, 8), 50, dtype=np.int64)
    k = np.zeros_like(n)
    for g in range(
        pb.K
    ):  # a distinct, huge edge count touching each fold, so any leak shows in k.sum()
        k[g, :, 1, 0] += 3**g
        k[:, g, 1, 0] += 3**g
    seen = []
    real = pb.fit_global

    def spy(
        d, nn, kk, kind="mix"
    ):  # no `init`: a warm start carried in from the outer fit would TypeError
        seen.append(float(kk.sum()))
        return real(d, nn, kk, kind)

    monkeypatch.setattr(pb, "fit_global", spy)
    f = 1
    pb.choose_penalty(np.arange(8) + 0.5, n, k, f, "gauss")
    expect = []
    for g in (h for h in range(pb.K) if h != f):
        _, ktr, _, _ = pb.inner_split(n, k, f, g)
        expect.append(float(ktr.sum()))
    assert seen == expect  # fitted once per inner TRAINING split, on that split's counts only


def test_output_guard_refuses_protected_inputs_aliases_and_existing_files(tmp_path):
    art = tmp_path / "a.npz"
    art.write_bytes(b"x")
    alias = tmp_path / "alias.json"
    try:
        alias.symlink_to(art)
    except OSError:  # symlinks need privileges on Windows: a hard link is the same alias
        import os

        os.link(art, alias)
    for bad in (
        art,  # an input
        alias,  # an alias of an input (resolved path / samefile)
        t3.LIVE_HOME / "out.json",  # inside the live lake
        tmp_path / "brain_lake.bin",
        tmp_path / "no_such_dir" / "o.json",
    ):
        with pytest.raises(t3.OutputRefused):
            t3.safe_output(bad, [art])
    fresh = t3.safe_output(tmp_path / "ok.json", [art])
    t3.write_exclusive(fresh, "{}")
    with pytest.raises(t3.OutputRefused):  # now it exists: never truncated
        t3.safe_output(fresh, [art])
    with pytest.raises(FileExistsError):  # a path that appeared after the check: O_EXCL
        t3.write_exclusive(fresh, "{}")


def test_cli_refuses_before_computing_when_out_is_an_input(tmp_path):
    art = tmp_path / "a.npz"
    art.write_bytes(b"not an artifact")  # never read: the refusal comes first
    with pytest.raises(t3.OutputRefused):
        pb.main(["planted", "--artifact", str(art), "--out", str(art)])
    assert art.read_bytes() == b"not an artifact"


def test_a_stale_planted_record_cannot_authorise_a_changed_instrument(pop, monkeypatch):
    plan = pb.PLAN
    rows = _fake_rows(plan, False)
    rec = {
        "population_sha256": pb.fingerprint(pop),
        "n_edges_target": 1200,
        "identity": pb.identity(),
        "plan": pb.plan_dicts(plan),
        "rows": rows,
        "bands": pb.calibrate_bands(rows[plan[0].name]["units"]),
    }
    assert pb.validate_planted(rec, pop, plan, 1200) == rec["bands"]
    monkeypatch.setattr(pb, "PENALTIES", (2.0, 8.0))  # a changed frozen setting
    with pytest.raises(pb.ExposureRefused):
        pb.validate_planted(rec, pop, plan, 1200)
    monkeypatch.undo()
    cx, cy = t3.region_centre()
    monkeypatch.setattr(t3, "region_centre", lambda: (cx + 5.0, cy))  # a moved frame centre
    with pytest.raises(pb.ExposureRefused):
        pb.validate_planted(rec, pop, plan, 1200)
    monkeypatch.undo()
    monkeypatch.setattr(pb, "_file_sha", lambda rel: "0" * 64)  # changed implementation
    with pytest.raises(pb.ExposureRefused):
        pb.validate_planted(rec, pop, plan, 1200)
    monkeypatch.undo()
    for edit in (lambda r: r.pop("identity"), lambda r: r["identity"]["impl_sha256"].popitem()):
        bad = json.loads(json.dumps(rec))
        edit(bad)
        with pytest.raises(pb.ExposureRefused):
            pb.validate_planted(bad, pop, plan, 1200)


def test_penalty_grid_is_computed_once_per_inner_split_and_picks_match_fit_delta(monkeypatch):
    rng = np.random.default_rng(3)
    n = np.full((pb.K, pb.K, pb.N_CELL, 12), 40, dtype=np.int64)
    k = rng.binomial(n, 0.05)
    calls = []
    real = pb.delta_table

    def spy(*a, **kw):
        calls.append(1)
        return real(*a, **kw)

    monkeypatch.setattr(pb, "delta_table", spy)
    pb.choose_penalty(np.arange(12) + 0.5, n, k, 0, "gauss")
    assert len(calls) == pb.K - 1  # one table per inner split, not len(PENALTIES) of them
    monkeypatch.undo()
    d, th = np.arange(12) + 0.5, np.log([4.0, 4.0, 1.0])
    nn, kk = n.sum((0, 1)), k.sum((0, 1))
    table = pb.delta_table(d, nn, kk, th, "gauss")
    for pen in pb.PENALTIES:
        assert np.array_equal(pb.pick_delta(table, pen), pb.fit_delta(d, nn, kk, th, "gauss", pen))


def test_build_record_takes_aggregates_only_and_matches_the_full_histogram(pop, n_all):
    h, _ = pb.build_hists(
        pop, 10020, n_all=n_all, truth={"form": "gauss", "width": 60.0}, n_edges=1200
    )
    units = [_fake_unit(10020 + i) for i in range(8)]
    edges = (np.zeros(2, dtype=int), np.ones(2, dtype=int))
    args = (units, "PASS", "global", edges, "a" * 64, {"K": "gauss"}, _fb(0.5))
    full = pb.build_record(pop, h, *args)
    agg = pb.build_record(pop, (h.n_fold.sum((0, 1)), h.k_fold.sum((0, 1))), *args)
    assert full == agg


def test_no_argument_self_check_runs_and_passes(capsys):
    assert pb.main([]) == 0
    assert "self-check OK" in capsys.readouterr().out


# ---- the fan-out (amendment 2026-10-08): threaded units equal the serial result -----
def _fan_plan():
    return (
        pb.PlanRow("flat_calibration", {"form": "flat"}, (10020, 10021, 10022), None),
        pb.PlanRow("gauss", {"form": "gauss", "width": 100.0}, (10023, 10024, 10025), "red_pool"),
    )


def test_the_threaded_planted_stage_is_byte_equal_to_the_serial_one(pop):
    serial = pb.run_planted(pop, plan=_fan_plan(), n_edges=900)
    threaded = pb.run_planted(pop, plan=_fan_plan(), n_edges=900, workers=3)
    assert json.dumps(pb._jsonable(threaded), sort_keys=True) == json.dumps(
        pb._jsonable(serial), sort_keys=True
    )


def test_a_source_change_during_a_threaded_campaign_is_still_refused(pop, monkeypatch):
    state = {"src": "A"}
    monkeypatch.setattr(pb, "_file_sha", lambda rel: state["src"])
    real_unit = pb._unit

    def unit(*a, **k):
        state["src"] = "B"
        return real_unit(*a, **k)

    monkeypatch.setattr(pb, "_unit", unit)
    with pytest.raises(pb.ExposureRefused, match="changed"):
        pb.run_planted(pop, plan=_fan_plan(), n_edges=900, workers=3)


def test_workers_are_bounded_and_builds_hold_one_histogram_set_at_a_time(pop, monkeypatch):
    live, peak_build = [0], [0]
    real = pb.build_hists

    def watch(*a, **k):
        live[0] += 1
        peak_build[0] = max(peak_build[0], live[0])
        try:
            return real(*a, **k)
        finally:
            live[0] -= 1

    monkeypatch.setattr(pb, "build_hists", watch)
    pb.run_planted(pop, plan=_fan_plan(), n_edges=900, workers=3)
    assert peak_build[0] == 1  # the build phase (the transient peak) is serialised
    with pytest.raises(ValueError):
        pb.run_planted(pop, plan=_fan_plan(), n_edges=900, workers=0)


# ---- F2 local laminar-depth frame (frame redesign DRAFT 7, 7.1) ----
def _tilted_sheet(n=1500, seed=3):
    """Bands by depth along a tilted plane; one centre's radius is NOT monotone in band."""
    import numpy as np

    from snn_data_lake.instruments import h01_distance_kernel as t3

    cx, cy = t3.region_centre()
    rng = np.random.default_rng(seed)
    x = cx + rng.uniform(1000, 3000, n)
    y = cy + rng.uniform(-1500, 1500, n)
    z = rng.uniform(0, 150, n)
    d = 0.3 * (x - cx) + 0.95 * (y - cy)  # depth mostly along y: radius mixes bands
    d = d + rng.normal(0.0, 20.0, n)  # label noise near boundaries (no perfect separation)
    band = np.digitize(d, np.quantile(d, [1 / 7 * i for i in range(1, 7)]))
    return np.stack([x, y, z], axis=1), band


def test_f2_beats_one_centre_and_reports_its_references():
    xyz, band = _tilted_sheet()
    single = pb.frame_violation(band, pb.frame(xyz)[0])[0]
    out = pb.f2_validity(xyz, band, pairs=False)
    assert out["in_sample_fraction"] < single and out["cross_fitted_fraction"] < single
    assert out["fit_converged"] and not out["vanishing_normal"] and not out["order_refused"]
    for key in ("noise_floor_median", "boundary_shuffle_median", "grad_min_hull_over_median_note"):
        assert 0.0 <= out[key]
    # the reading is the 5 % bar on the cross-fitted fraction, whatever it is
    want = (
        "VALID" if out["cross_fitted_fraction"] <= pb.FRAME_VIOLATION_MAX else "REFUSED_FRAME (F2)"
    )
    assert out["reading"] == want


def test_f2_refuses_unordered_bands():
    import numpy as np

    xyz, _ = _tilted_sheet()
    band = np.random.default_rng(0).integers(0, 7, len(xyz))
    assert pb.f2_validity(xyz, band, pairs=False)["reading"] == "REFUSED_FRAME (F2)"


def test_f2_pair_report_counts_every_pair_and_sets_d_max():
    xyz, band = _tilted_sheet(n=200)
    rep = pb.pair_angles(xyz, pb.fit_depth(xyz, band))
    assert sum(t for _, t, _ in rep["bins"]) == 200 * 199 // 2
    first_bad = next(
        (lo for lo, t, e in rep["bins"] if t and e / t >= pb.F2_EXCL_MAX),
        rep["bins"][-1][0] + pb.F2_REPORT_BIN_UM,
    )
    assert rep["d_max_um"] == first_bad


def test_reader_refuses_an_unpinned_npz(tmp_path):
    import numpy as np

    f = tmp_path / "h01_c3_graph.npz"
    np.savez(f, xyz_nm=np.zeros((2, 3)), layer=np.zeros(2), sign=np.ones(2))
    with pytest.raises(t3.ArtifactRefused):
        pb.load_pop(f)


# ---- F3: the labelled Euclidean fallback (frame redesign 7 item 7, section 8 cascade) ----------
def test_f3_distance_is_the_3d_norm_and_never_shorter_than_tangential(pop):
    e = pb.make_pop(pop.xyz, pop.layer, pop.sign, kind="euclid")
    i, j = np.arange(0, 50), np.arange(50, 100)
    assert np.allclose(pb.d_tan(e.fr, i, j), np.linalg.norm(pop.xyz[i] - pop.xyz[j], axis=1))
    # Euclidean >= tangential up to the chord-vs-arc shortfall sin(x)/x, x = half the polar angle
    x = 0.5 * np.abs(pop.fr[1][i] - pop.fr[1][j])
    assert np.all(pb.d_tan(e.fr, i, j) >= pb.d_tan(pop.fr, i, j) * np.sinc(x / np.pi) - 1e-9)
    assert (
        np.mean(pb.d_tan(e.fr, i, j) > pb.d_tan(pop.fr, i, j)) > 0.5
    )  # radial offsets usually add
    assert e.kind == "euclid" and pb.fingerprint(e) == pb.fingerprint(pop)
    with pytest.raises(ValueError):
        pb.make_pop(pop.xyz, pop.layer, pop.sign, kind="f2")


def test_f3_plan_is_the_same_rows_on_10900_10947_and_its_identity_differs():
    assert [r.name for r in pb.PLAN_F3] == [r.name for r in pb.PLAN]
    assert [s for r in pb.PLAN_F3 for s in r.seeds] == list(range(10900, 10948))
    assert pb.plan_for("tangential") is pb.PLAN and pb.plan_for("euclid") is pb.PLAN_F3
    assert "frame" not in pb.identity()  # the tangential identity is unchanged by the F3 build
    assert pb.identity("euclid") == pb.identity() | {"frame": "euclid"}


def test_a_tangential_planted_record_cannot_authorise_an_f3_read(pop):
    plan = _mini_plan()
    rec = pb.run_planted(pop, plan=plan, n_edges=1200, workers=4)
    e = pb.make_pop(pop.xyz, pop.layer, pop.sign, kind="euclid")
    with pytest.raises(pb.ExposureRefused, match="identity"):
        pb.validate_planted(rec, e, plan, 1200)
    rec_e = pb.run_planted(e, plan=plan, n_edges=1200, workers=4)
    assert rec_e["identity"]["frame"] == "euclid"
    with pytest.raises(pb.ExposureRefused, match="identity"):
        pb.validate_planted(rec_e, pop, plan, 1200)


def test_f3_skips_the_frame_check_and_its_record_is_marked(pop, monkeypatch):
    z = {
        "xyz_nm": pop.xyz * 1000.0,
        "layer": pop.layer[::-1].copy(),  # bands reversed: the tangential read refuses its frame
        "sign": pop.sign,
        "pre_idx": [0, 1],
        "post_idx": [1, 2],
    }
    monkeypatch.setattr(t3, "_verified", lambda path, pin=None: (z, "s" * 64))
    monkeypatch.setattr(pb, "validate_planted", lambda *a, **k: {})
    assert (
        pb.score_h01("x.npz", {}, t3_ref=pb.check_t3_record(T3_PATH))["reading"] == "REFUSED_FRAME"
    )
    seen = {}

    def stop(pop_, *a, **k):
        seen["kind"] = pop_.kind
        raise RuntimeError("past the frame check")

    monkeypatch.setattr(pb, "_score_seeds", stop)
    with pytest.raises(RuntimeError, match="past the frame check"):
        pb.score_h01("x.npz", {}, t3_ref=pb.check_t3_record(T3_PATH), kind="euclid")
    assert seen["kind"] == "euclid"
    e = pb.make_pop(pop.xyz, pop.layer, pop.sign, kind="euclid")
    cm = pb.chord_margin(e)
    assert len(cm["by_bin"]) == e.nb and cm["at_largest_bin"] == max(cm["by_bin"]) > 0
    assert cm["r_min_um"] == min(
        float(np.median(pop.fr[0][pop.layer == b])) for b in set(pop.layer)
    )
    dens = pb.volume_density(e)
    assert (
        dens["pooled"] > 0 and "Euclidean, not tangential" in pb.F3_BIAS[0] and len(pb.F3_BIAS) == 6
    )


# ---- F4 (Part B-L design section 3) ----------------------------------------------
def _f4_points():
    rng = np.random.default_rng(1217)
    xy = np.column_stack([rng.uniform(640, 3800, 4000), rng.uniform(340, 2290, 4000)])
    return xy


def test_f4_band_is_layer_of():
    from snn_data_lake.growth.placement import LAYER_NAMES, WHITE_MATTER, layer_of

    xy = _f4_points()
    _, b = pb.f4_depth(xy)
    names = ["White matter"] + [f"Layer {6 - k}" for k in range(5)] + ["Layer 1"]
    assert WHITE_MATTER == "White matter" and "Layer 1" in LAYER_NAMES
    assert [names[k] for k in b] == [layer_of(x, y) for x, y in xy]


def test_f4_depth_is_monotone_in_band():
    u, b = pb.f4_depth(_f4_points())
    o = np.argsort(u)
    assert (np.diff(b[o]) >= 0).all()  # by construction: no soma-order violation at all


def test_f4_v1_nested_on_the_slab():
    assert pb.f4_nested(_f4_points()) == 0


def test_f4_lateral_pair_along_an_iso_depth_line_is_lateral():
    # two points on the same boundary circle, 50 um apart along it: d_rad ~ 0, d_lat ~ chord
    c, r = pb._f4_circles()
    th0 = np.arctan2(1500 - c[3, 1], 2000 - c[3, 0])
    dth = 50.0 / r[3]
    xy = np.array(
        [c[3] + r[3] * np.array([np.cos(t), np.sin(t)]) * 0.999 for t in (th0, th0 + dth)]
    )
    fr = pb.f4_frame(np.column_stack([xy, [0.0, 0.0]]))
    lat, rad = pb.f4_lat_rad(fr, np.array([0]), np.array([1]))
    assert rad[0] < 2.0 and abs(lat[0] - 50.0) < 1.0


def test_f4_red_rotated_normal_swaps_lateral_and_radial():
    # constructed red (b): a frame whose normal is rotated 90 deg reads the same pair as radial
    c, r = pb._f4_circles()
    th0 = np.arctan2(1500 - c[3, 1], 2000 - c[3, 0])
    xy = np.array(
        [c[3] + r[3] * 0.999 * np.array([np.cos(t), np.sin(t)]) for t in (th0, th0 + 50.0 / r[3])]
    )
    tag, xyz, n = pb.f4_frame(np.column_stack([xy, [0.0, 0.0]]))
    rot = np.column_stack([-n[:, 1], n[:, 0]])
    lat, rad = pb.f4_lat_rad((tag, xyz, rot), np.array([0]), np.array([1]))
    assert rad[0] > 45.0 and lat[0] < 5.0


def test_f4_curvature_flag():
    xy = _f4_points()[:200]
    fr = pb.f4_frame(np.column_stack([xy, np.zeros(len(xy))]))
    i, j = np.array([0, 1]), np.array([0, 2])
    assert not pb.f4_curved(fr, i[:1], j[:1])[0]  # a soma with itself


# ---- F4's H01 read path and its reds (Part B-L r1-r5; synthetic only, no H01 edge) ----------
def _f4_small_pop(n=150, seed=1218, d_max=200.0):
    rng = np.random.default_rng(seed)
    xyz = np.column_stack(
        [rng.uniform(640, 3800, n), rng.uniform(340, 2290, n), rng.uniform(0, 168, n)]
    )
    _, band = pb.f4_depth(xyz[:, :2])
    return pb.make_pop_f4(xyz, band, rng.choice([-1, 1], n), d_max=d_max)


def _f4_fake_record(pop):
    """A complete planted record whose units carry seeds only (reaches the seed check)."""
    return {
        "population_sha256": pb.fingerprint(pop),
        "n_edges_target": t3.N_EDGES,
        "plan": pb.plan_dicts(pb.PLAN_F4),
        "d_max_um": pop.d_max,
        "rows": {r.name: {"units": [{"seed": s} for s in r.seeds]} for r in pb.PLAN_F4},
        "bands": {},
    }


def _f4_fake_unit(seed, gf):
    z = {"G-F": gf}
    return {
        "seed": seed,
        "converged": True,
        "neuron": dict(z),
        "interior": dict(z),
        "region": [dict(z) for _ in range(pb.NB_REG)],
        "forms": {"gauss": 10.0, "exp": 0.0, "mix": 11.0 + 0.1 * (seed % 8)},
        "th_forms": {f: [[math.log(60.0), math.log(100.0), 0.0]] * pb.K for f in pb.KINDS},
        "edge_instances": 100,
    }


def test_f4_score_h01_refuses_without_a_planted_record():
    pop = _f4_small_pop()
    edges = (np.array([0, 1]), np.array([1, 2]))
    for rec in (None, {}):
        with pytest.raises(pb.ExposureRefused):
            pb.score_h01_f4(pop, edges, rec, edges_source="planted: test")


def test_f4_score_h01_refuses_a_tampered_planted_record():
    pop = _f4_small_pop()
    rec = _f4_fake_record(pop)
    with pytest.raises(pb.ExposureRefused, match="does not hold|bands|converge"):
        pb.validate_planted_f4(rec, pop)  # untampered fake still fails later: it carries no scores
    rec["rows"]["R2b_gauss60"]["units"].pop(3)  # a row's unit removed
    with pytest.raises(pb.ExposureRefused, match="R2b_gauss60: its units are not the plan's seeds"):
        pb.score_h01_f4(pop, (np.array([0]), np.array([1])), rec, edges_source="planted: test")
    other = _f4_fake_record(pop)
    other["population_sha256"] = "0" * 64
    with pytest.raises(pb.ExposureRefused, match="different population"):
        pb.validate_planted_f4(other, pop)
    other = _f4_fake_record(pop)
    other["plan"] = other["plan"][:-1]
    with pytest.raises(pb.ExposureRefused, match="plan differs"):
        pb.validate_planted_f4(other, pop)


def test_f4_check_shell_refuses_a_pair_beyond_200_um():
    pb.f4_check_shell(np.array([0.0, 120.0, 200.0]))
    with pytest.raises(ValueError, match="laminar shell"):
        pb.f4_check_shell(np.array([10.0, 200.5]))


def test_f4_profile_capped_at_one_sweep_reads_not_converged():
    rng = np.random.default_rng(5)
    n = rng.integers(50, 100, (4, pb.F4_NR, 6)).astype(np.float64)
    k = rng.binomial(n.astype(np.int64), 0.05).astype(np.float64)
    g = np.exp(-np.arange(6) / 3.0)
    with pytest.raises(pb.F4NotConverged):
        pb.f4_profile(n, k, g, sweeps=1)
    pb.f4_profile(n, k, g)  # the default cap converges on the same counts


def test_f4_record_has_no_pathway_width_and_unmeasured_cells_are_assumed(monkeypatch):
    # 600 somata: at 150 the all-pairs A / R profile is too sparse to converge (it reads REFUSED)
    pop = _f4_small_pop(n=600)
    calib = [_f4_fake_unit(s, 0.1 * ((s % 3) - 1)) for s in range(16)]
    bands = pb.calibrate_bands(calib, contrasts=pb.F4_CONTRASTS)
    monkeypatch.setattr(pb, "validate_planted_f4", lambda rec, p: bands)
    rng = np.random.default_rng(7)
    si, sj, _ = pb.f4_shell_pairs(pop)
    lat, _ = pb.f4_lat_rad(pop.fr, si, sj)
    hit = rng.random(len(si)) < 0.2 * np.exp(-(lat**2) / (2 * 60.0**2))  # a planted 60 um Gaussian
    edges = (si[hit], sj[hit])
    calls = iter(range(100))

    def fake_unit(h, d):  # a clear, varying G-F win per seed (the scorer is tested elsewhere)
        i = next(calls)
        return _f4_fake_unit(i, 50.0 + i % 5)

    monkeypatch.setattr(pb, "f4_score_unit", fake_unit)
    with pytest.raises(pb.ExposureRefused, match="edges_source"):
        pb.score_h01_f4(pop, edges, {"stand-in": True}, edges_source="synthetic")
    for sha in (None, "0" * 64):  # an H01 read must name the pinned artifact it loaded
        with pytest.raises(pb.ExposureRefused, match="artifact_sha256"):
            pb._score_f4(pop, edges, {"stand-in": True}, edges_source="h01", artifact_sha256=sha)
    # D (r11): the public scorer never takes "h01", even with the pinned sha and these planted edges
    with pytest.raises(pb.ExposureRefused, match="read_h01_f4 only"):
        pb.score_h01_f4(pop, edges, {"stand-in": True}, edges_source="h01")
    out = pb.score_h01_f4(
        pop, edges, {"stand-in": True}, edges_source="planted: 60 um Gaussian test world"
    )
    assert out["reading"] == "PASS", (out["reading"], out.get("why"))
    rec = out["record"]

    def keys(x):
        if isinstance(x, dict):
            for kk, v in x.items():
                yield str(kk)
                yield from keys(v)
        elif isinstance(x, list):
            for v in x:
                yield from keys(v)

    assert not any("pathway_width" in kk for kk in keys(rec))
    assert rec["usable_by_t2"] is False and rec["why"]
    assert rec["um_per_step"] == 600.0 and rec["frame"] == "f4_laminar_lateral"
    # r10 (B): a planted-edges record says so and names its edges, never reading as the H01 read
    assert rec["planted"] is True and rec["edges_source"].startswith("planted: ")
    assert rec["exposure_note"].startswith("PLANTED FIXTURE") and len(rec["edges_sha256"]) == 64
    assert rec["artifact_sha256"] is None and rec["provenance"] is None
    assert rec["density_scope"].startswith("neurons in the c3 graph only")
    gc.check_um_per_step_source(
        rec["um_per_step_source"]
    )  # the signed tag passes check_wiring's rule
    # small box, no full-depth strip: the density refuses inside the record; the kernel stands
    assert rec["density"]["pooled_per_mm2"] is None and rec["density"]["refused"].startswith(
        "REFUSED"
    )
    dh = rec["delay_histogram"]
    assert set(dh) == {"300_floor", "600_floor", "900_floor", "600_ceil"}
    assert dh["600_ceil"]["delay0_share"] == 0.0 and dh["600_floor"]["delay0_share"] > 0.5
    cells = rec["cell_amplitudes"]
    assert len(cells) == pb.N_CELL
    planted = pb.cell_amplitude()
    for c, e in cells.items():
        if e["shell_pairs"] < pb.F4_CELL_MIN_PAIRS:
            assert e["source"] == "assumed: CONN_PROB" and e["value"] == planted[c]
        else:
            assert e["source"] == "measured"
    assert rec["sigma_um"] > 0 and rec["lambda_um"] > 0 and rec["a"] == 1.0
    assert rec["c"] == (rec["rho_fitted"] if "exp" in rec["parts_judged"] else 0.0)
    width = {"gauss": rec["sigma_um"], "exp": rec["lambda_um"]}
    assert rec["degenerate"] == any(width[k] > pop.d_max / 3 for k in rec["parts_judged"])
    assert "form_note" in rec
    assert len(rec["excluded_share_by_lat_bin"]) == pop.nl
    assert abs(rec["sigma_um"] - 60.0) < 15.0  # the real all-pairs fit sees the planted width
    # the measured branch, on a census where one cell clears the 10,000-pair minimum
    cen = {
        "cell_shell_pairs": [pb.F4_CELL_MIN_PAIRS if c == 5 else 9 for c in range(pb.N_CELL)],
        "amplitude_measured": [c == 5 for c in range(pb.N_CELL)],
    }
    tab = pb.f4_cell_table(cen, np.full(pb.N_CELL, 0.123))
    assert tab[5] == {"value": 0.123, "source": "measured", "shell_pairs": pb.F4_CELL_MIN_PAIRS}
    assert all(tab[c]["source"] == "assumed: CONN_PROB" for c in range(pb.N_CELL) if c != 5)


def test_f4_units_trap_nm_coordinates_are_refused():
    rng = np.random.default_rng(3)
    xyz_um = np.column_stack(
        [rng.uniform(640, 3800, 50), rng.uniform(340, 2290, 50), rng.uniform(0, 168, 50)]
    )
    _, band = pb.f4_depth(xyz_um[:, :2])
    with pytest.raises(t3.ArtifactRefused, match="units"):
        pb.make_pop_f4(xyz_um * 1000.0, band, np.ones(50))


def _f4_sector(n=4000, seed=11, scale=1.0):
    """Somata uniform in area in a sector about the u = 3 circle (LAYER_CIRCLES[3]), z uniform."""
    from snn_data_lake.growth.cortical_prior import LAYER_CIRCLES

    (cx, cy), r3 = LAYER_CIRCLES["value"][3]
    rng = np.random.default_rng(seed)
    th0, th1 = math.radians(-105.0), math.radians(-25.0)  # where the circles nest (V1)
    r = np.sqrt(rng.uniform((r3 - 150.0) ** 2, (r3 + 150.0) ** 2, n))
    th = rng.uniform(th0, th1, n)
    z = rng.uniform(0.0, 160.0, n)
    xyz = np.c_[cx + r * np.cos(th), cy + r * np.sin(th), z]
    _, band = pb.f4_depth(xyz[:, :2])
    z_ext = z.max() - z.min()
    truth = n / (r3 * (th1 - th0) * z_ext) * 1e6  # per mm^2 of the u = 3 sheet
    return xyz * scale, band, rng.choice([-1, 1], n), truth


def test_f4_density_uniform_sector_recovers_the_known_density():
    xyz, band, sign, truth = _f4_sector()
    rec = pb.f4_density(pb.make_pop_f4(xyz, band, sign))
    assert abs(rec["pooled_per_mm2"] / truth - 1.0) < 0.10
    assert rec["n_strips_interior"] == len(rec["per_strip_per_mm2"]) >= 5
    assert abs(sum(rec["per_band_per_mm2"].values()) - rec["pooled_per_mm2"]) < 1e-6 * truth
    assert rec["scale_factor_vs_assumed"] == pytest.approx(
        math.sqrt(rec["assumed_per_mm2"] / rec["pooled_per_mm2"])
    )
    assert "z" in rec["edge_effects"] and rec["strip_um"] == 200.0


def test_f4_density_nm_population_is_refused():
    xyz, band, sign, _ = _f4_sector(n=200, scale=1000.0)
    with pytest.raises(t3.ArtifactRefused, match="units"):
        pb.make_pop_f4(xyz, band, sign)


def _f4_full_sheet(n=6000, seed=5, u_hi=4.95):
    """Somata uniform per unit of u (0.05 .. u_hi) and per radian about LAYER_CIRCLES[3]'s centre,
    z uniform: a uniform sheet through bands 1..5 laid on rays from that centre (r by bisection
    on f4_depth)."""
    from snn_data_lake.growth.cortical_prior import LAYER_CIRCLES

    (cx, cy), r3 = LAYER_CIRCLES["value"][3]
    rng = np.random.default_rng(seed)
    th0, th1 = math.radians(-105.0), math.radians(-25.0)
    th = rng.uniform(th0, th1, n)
    ut = rng.uniform(0.05, u_hi, n)
    d = np.c_[np.cos(th), np.sin(th)]
    lo, hi = np.full(n, 500.0), np.full(n, 3500.0)
    for _ in range(60):
        m = (lo + hi) / 2
        below = pb.f4_depth(np.c_[cx, cy] + m[:, None] * d)[0] < ut
        lo, hi = np.where(below, m, lo), np.where(below, hi, m)
    r = (lo + hi) / 2
    z = rng.uniform(0.0, 160.0, n)
    xyz = np.c_[cx + r * d[:, 0], cy + r * d[:, 1], z]
    _, band = pb.f4_depth(xyz[:, :2])
    truth = n / (r3 * (th1 - th0) * (z.max() - z.min())) * 1e6  # per mm^2 of the u = 3 sheet
    return xyz, band, rng.choice([-1, 1], n), truth


def test_f4_density_full_depth_recovers_a_slab_cut_sheet_where_all_strips_does_not():
    xyz, band, sign, truth = _f4_full_sheet()
    uncut = pb.f4_density_full_depth(pb.make_pop_f4(xyz, band, sign))
    assert abs(uncut["pooled_per_mm2"] / truth - 1.0) < 0.10
    assert uncut["n_full_depth_strips"] == uncut["n_strips_interior"]
    keep = xyz[:, 1] < 1600.0  # a straight slab face: the sector ends lose their inner bands
    pop = pb.make_pop_f4(xyz[keep], band[keep], sign[keep])
    fd = pb.f4_density_full_depth(pop)
    allr = pb.f4_density(pop)
    assert 0 < fd["n_full_depth_strips"] < fd["n_strips_interior"] and fd["tapered_strips"]
    assert abs(fd["pooled_per_mm2"] / uncut["pooled_per_mm2"] - 1.0) < 0.10
    assert abs(fd["pooled_per_mm2"] / truth - 1.0) < 0.10
    assert (
        abs(allr["pooled_per_mm2"] / uncut["pooled_per_mm2"] - 1.0) > 0.10
    )  # the red: why the rule exists
    assert fd["all_strips_pooled_per_mm2"] == pytest.approx(allr["pooled_per_mm2"])
    assert abs(sum(fd["per_band_per_mm2"].values()) - fd["pooled_per_mm2"]) < 1e-6 * truth
    assert fd["scale_factor_vs_assumed"] == pytest.approx(
        math.sqrt(fd["assumed_per_mm2"] / fd["pooled_per_mm2"])
    )
    assert fd["scale_factor_vs_dec5"] == pytest.approx(math.sqrt(2.7e4 / fd["pooled_per_mm2"]))
    pooled = set(fd["full_depth_strip_indices"])
    assert not pooled & {t["strip"] for t in fd["tapered_strips"]}
    assert all(min(t["band_span_u"].values()) < 0.80 for t in fd["tapered_strips"])


def test_f4_density_full_depth_fails_closed_without_a_full_depth_strip():
    xyz, band, sign, _ = _f4_full_sheet(n=1500, u_hi=2.95)  # bands 1..3 only
    with pytest.raises(ValueError, match="no full-depth strip"):
        pb.f4_density_full_depth(pb.make_pop_f4(xyz, band, sign))


def test_f4_dbar_slab_cut_reads_lower_and_centre_higher():
    # r8 red: a distance-dependent graph in a thick box, cut to a 167.6 um slab: the slab dbar
    # falls below the box dbar, its central third reads higher than its faces;
    # label always LOWER BOUND
    rng = np.random.default_rng(1221)
    n = 1500
    xyz = np.column_stack(
        [rng.uniform(2000, 2400, n), rng.uniform(900, 1300, n), rng.uniform(0, 600, n)]
    )
    i, j = np.triu_indices(n, 1)
    dist = np.linalg.norm(xyz[i] - xyz[j], axis=1)
    hit = rng.random(len(dist)) < 0.5 * np.exp(-dist / 60.0)
    pre, post = i[hit], j[hit]
    box = pb.make_pop_f4(xyz, np.full(n, 2), np.ones(n))
    full = pb.f4_dbar_by_z(box, pre, post)
    keep = (xyz[:, 2] >= 216.0) & (xyz[:, 2] <= 383.6)
    idx = np.flatnonzero(keep)
    remap = -np.ones(n, dtype=np.int64)
    remap[idx] = np.arange(len(idx))
    e = keep[pre] & keep[post]
    slab = pb.make_pop_f4(xyz[idx], np.full(len(idx), 2), np.ones(len(idx)))
    cut = pb.f4_dbar_by_z(slab, remap[pre[e]], remap[post[e]])
    assert cut["dbar"] < full["dbar"]
    assert cut["degree_central_third"] > cut["degree_outer_thirds"]
    assert cut["lower_bound"] is True and cut["label"].startswith("LOWER BOUND")


def test_f4_types_outside_neurons_fail_closed():
    pb.f4_check_types([3, 4, 7, 8])
    with pytest.raises(pb.t3.ArtifactRefused):
        pb.f4_check_types([7, 1])


def test_f4_read_h01_refuses_a_file_that_is_not_the_pinned_artifact(tmp_path, monkeypatch):
    monkeypatch.setattr(pb, "F4_H01_RECORD", tmp_path / "none.json")  # the real one exists: spent
    # A's low on r10+1: the driver's sha is the sha of the file it loaded;
    # a different file is refused at load, before any planted check or edge read
    other = tmp_path / "other.npz"
    np.savez(other, xyz_nm=np.zeros((3, 3)), pre_idx=np.zeros(1, dtype=np.int64))
    with pytest.raises(pb.t3.ArtifactRefused, match="sha256"):
        pb.read_h01_f4(other, {"stand-in": True})


def test_f4_read_h01_is_single_use(tmp_path, monkeypatch):
    # D (r11): while a committed F4 H01 record exists, the driver refuses before loading anything
    done = tmp_path / "RECORD-f4-h01.json"
    done.write_text("{}")
    monkeypatch.setattr(pb, "F4_H01_RECORD", done)
    with pytest.raises(pb.ExposureRefused, match="single use"):
        pb.read_h01_f4(tmp_path / "never-loaded.npz", {"stand-in": True})


def test_f4_read_h01_writes_its_record_and_the_second_read_refuses(tmp_path, monkeypatch):
    # D (r12 low): the driver writes RECORD-f4-h01.json itself; the read is spent once it returns
    rec_path = tmp_path / "ev" / "RECORD-f4-h01.json"
    monkeypatch.setattr(pb, "F4_H01_RECORD", rec_path)
    z = {
        "type": np.array([7, 4]),
        "xyz_nm": np.zeros((2, 3)),
        "layer": np.array([2, 3]),
        "sign": np.array([1, -1]),
        "pre_idx": np.array([0]),
        "post_idx": np.array([1]),
    }
    monkeypatch.setattr(pb.t3, "_verified", lambda path, pin: (z, "a" * 64))
    monkeypatch.setattr(pb, "make_pop_f4", lambda *a: "pop")
    monkeypatch.setattr(
        pb, "_score_f4", lambda *a, **k: {"reading": "PASS", "sha": k["artifact_sha256"]}
    )
    out = pb.read_h01_f4("h01.npz", {"stand-in": True})
    assert json.loads(rec_path.read_text()) == out == {"reading": "PASS", "sha": "a" * 64}
    with pytest.raises(pb.ExposureRefused, match="single use"):
        pb.read_h01_f4("h01.npz", {"stand-in": True})


def test_f4_read_h01_a_failed_write_does_not_spend_the_read(tmp_path, monkeypatch):
    # C (r13): a write that fails part-way leaves no record (the read is not spent) and no temp file
    rec_path = tmp_path / "ev" / "RECORD-f4-h01.json"
    monkeypatch.setattr(pb, "F4_H01_RECORD", rec_path)
    z = {
        "type": np.array([7]),
        "xyz_nm": np.zeros((1, 3)),
        "layer": np.array([2]),
        "sign": np.array([1]),
    }
    z |= {"pre_idx": np.array([0]), "post_idx": np.array([0])}
    monkeypatch.setattr(pb.t3, "_verified", lambda path, pin: (z, "a" * 64))
    monkeypatch.setattr(pb, "make_pop_f4", lambda *a: "pop")
    monkeypatch.setattr(pb, "_score_f4", lambda *a, **k: {"reading": "PASS"})

    def killed_link(src, dst):
        raise OSError("killed mid-write")

    monkeypatch.setattr(pb.os, "link", killed_link)
    with pytest.raises(OSError, match="killed"):
        pb.read_h01_f4("h01.npz", {"stand-in": True})
    assert not rec_path.exists() and list(rec_path.parent.iterdir()) == []
    monkeypatch.undo()
    monkeypatch.setattr(pb, "F4_H01_RECORD", rec_path)
    monkeypatch.setattr(pb.t3, "_verified", lambda path, pin: (z, "a" * 64))
    monkeypatch.setattr(pb, "make_pop_f4", lambda *a: "pop")
    monkeypatch.setattr(pb, "_score_f4", lambda *a, **k: {"reading": "PASS"})
    assert pb.read_h01_f4("h01.npz", {"stand-in": True}) == {
        "reading": "PASS"
    }  # not spent: it runs again
    assert json.loads(rec_path.read_text()) == {"reading": "PASS"}


def test_f4_degenerate_judges_only_parts_carrying_one_percent():
    # r14 (A, pre-data): an empty exponential part (Gaussian-only world) is "not identified",
    # never DEGENERATE; a part that carries the kernel is judged on its width
    pop = _f4_small_pop(n=300)
    census = pb.f4_shell_census(pop)
    bar = pop.d_max / 3.0
    empty = pb.f4_degenerate_parts(pop, census, 60.0, 5.0 * bar, 1e-9)
    assert empty["degenerate"] is False and empty["parts_not_identified"] == ["exp"]
    wide = pb.f4_degenerate_parts(pop, census, 60.0, 1.5 * bar, 0.35)
    assert wide["degenerate"] is True and wide["parts_judged"] == ["gauss", "exp"]
    assert pb.f4_degenerate_parts(pop, census, 1.5 * bar, 100.0, 0.35)["degenerate"] is True


def _planted_census():
    import types

    r = json.loads(
        (
            pb.t3.REPO / "specs/022-unified-brain-arc/evidence/g4-partb-f4/planted-f4.json"
        ).read_text()
    )
    c = r["shell_census"]
    return types.SimpleNamespace(nl=len(c["shell_by_bin"]), d_max=r["d_max_um"]), c


def test_f4_export_drops_a_part_that_is_not_identified():
    # r15/r16 (B, pre-data), on the planted record's shell census:
    # (a) a real planted spike, R4_gauss80 seed 56060 (sigma 80.1, lambda 0.115, rho 3589):
    #     exponential part not identified, c = 0, the true Gaussian within 10 % at 20 and 50 um
    #     (c = rho would serve under 1 %);
    # (b) the sigma 60 / lambda 1 / rho 3590 spike IS judged (share 0.66) and reads DEGENERATE
    pop, census = _planted_census()
    sigma, lam, rho = 80.1, 0.115, 3589.0
    parts = pb.f4_degenerate_parts(pop, census, sigma, lam, rho)
    assert parts["parts_not_identified"] == ["exp"] and parts["degenerate"] is False
    a, c = pb.f4_export_weights(parts, rho)
    assert (a, c) == (1.0, 0.0)

    def shape(d, a, c):
        return (a * np.exp(-(d**2) / (2 * sigma**2)) + c * np.exp(-d / lam)) / (a + c)

    for d in (20.0, 50.0):
        true = np.exp(-(d**2) / (2 * sigma**2))
        assert abs(shape(d, a, c) / true - 1.0) < 0.10
        assert shape(d, 1.0, rho) / true < 0.01  # what exporting c = rho would have served
    spike = pb.f4_degenerate_parts(pop, census, 60.0, 1.0, 3590.0)
    assert spike["parts_judged"] == ["gauss", "exp"] and spike["degenerate"] is True
    assert pb.f4_degenerate_parts(pop, census, 42.757, 104.266, 0.352)["degenerate"] is False  # R3
    assert pb.f4_export_weights({"parts_judged": ["gauss", "exp"]}, 0.352) == (1.0, 0.352)
    assert pb.f4_export_weights({"parts_judged": ["exp"]}, 0.352) == (0.0, 0.352)


# ---- section 31 (post-data): two planted worlds at the H01 fit -------------------------------
def _fit_unit(k, sigma=1.0, lam=1.0, rho=1.0, gap=300.0, unlit=0.0):
    t = pb.F4_FIT_TWO
    u = _f4_fake_unit(k, 1e5 + k)  # identical units are a degenerate t
    u["th_all"] = [
        math.log(t["width"] * sigma * (1 + 0.001 * (k % 3))),
        math.log(t["lambda"] * lam),
        math.log(t["rho"] * rho),
    ]
    u["forms"] = {"gauss": 0.0, "exp": 100.0, "mix": 100.0 + gap}
    u["forms_unlit"] = {"gauss": 0.0, "exp": 0.0, "mix": unlit}
    return u


def _fit_read(two=None, exp=None):
    pop, census = _planted_census()
    zero = {"G-F": 1.0}
    bands = {"neuron": zero, "interior": zero, "region": [zero] * pb.NB_REG}
    two = [_fit_unit(k) for k in range(12)] if two is None else two
    exp = [_fit_unit(k, gap=-1.0) for k in range(8)] if exp is None else exp
    return pb.read_f4_fit_worlds(two, exp, bands, pop, census)


def test_f4_fit_truths_are_the_h01_record_and_plan_f4_is_unchanged():
    path = pb.t3.REPO / "specs/022-unified-brain-arc/evidence/g4-partb-f4/RECORD-f4-h01.json"
    doc = json.loads(path.read_text())
    r, t = doc["record"], pb.F4_FIT_TWO
    want = [r["sigma_um"], r["lambda_um"], r["rho_fitted"]]
    assert [t["width"], t["lambda"], t["rho"]] == pytest.approx(want, rel=1e-4)
    lone = [math.exp(th[1]) for u in doc["units"] for th in u["th_forms"]["exp"]]
    assert pb.F4_FIT_EXP["lambda"] == pytest.approx(np.mean(lone), abs=0.05)
    assert pb.F4_FIT_GAP_MAX <= min(pb.form_gap(u, "exp") for u in doc["units"]) / 10
    lat = np.array([0.0, 50.0])
    r3 = next(row.truth for row in pb.PLAN_F4 if row.name == "R3_mixture")
    assert pb.f4_truth_lat(r3, lat)[0] == 1.0 + pb.F4_MIX_RHO  # no per-truth rho: the old constant
    assert pb.f4_truth_lat(pb.F4_FIT_EXP, lat) == pytest.approx([1.0, math.exp(-50.0 / 50.2)])


def test_f4_fit_worlds_draw_nothing_without_claimed_seeds(monkeypatch):
    monkeypatch.setattr(pb, "F4_FIT_SEEDS", None)
    with pytest.raises(pb.ExposureRefused, match="not claimed"):
        pb.f4_fit_plan()
    monkeypatch.setattr(pb, "F4_FIT_SEEDS", (range(8), range(8)))
    with pytest.raises(pb.ExposureRefused, match="needs"):
        pb.f4_fit_plan()


def test_f4_fit_world_one_readings():
    assert _fit_read()["two_part"] == "RECOVERED"
    for bad in ({"sigma": 1.2}, {"lam": 0.8}, {"rho": 1.2}, {"gap": -1.0}):
        assert _fit_read([_fit_unit(k, **bad) for k in range(12)])["two_part"] == "NOT_RECOVERED"
    # ahead only through the cells with no training edge
    assert _fit_read([_fit_unit(k, unlit=301.0) for k in range(12)])["two_part"] == "NOT_RECOVERED"
    # right on average but too scattered to say so
    loose = [_fit_unit(k, rho=1.4 if k % 2 else 0.6) for k in range(12)]
    assert _fit_read(loose)["two_part"] == "INCONCLUSIVE"
    assert _fit_read([_fit_unit(k) for k in range(11)])["two_part"] == "INCONCLUSIVE"
    lost = [_fit_unit(k) for k in range(11)] + [{"seed": 11, "converged": False}]
    assert _fit_read(lost)["two_part"] == "INCONCLUSIVE"


def test_f4_fit_world_two_readings():
    assert _fit_read()["exp_only"] == "NO_MIXTURE_GAIN"
    ok = [_fit_unit(k, gap=-1.0) for k in range(7)]
    assert _fit_read(exp=ok + [_fit_unit(7, gap=33.0)])["exp_only"] == "MIXTURE_GAINS"
    # a real gain hidden by the cells with no training edge (B: 10 = 60 - 50, 60 elsewhere)
    hidden = ok + [_fit_unit(7, gap=10.0, unlit=-50.0)]
    assert _fit_read(exp=hidden)["exp_only"] == "MIXTURE_GAINS"
    # past the bar only through those cells: neither a pass nor a gain
    only_unlit = ok + [_fit_unit(7, gap=68.0, unlit=69.0)]
    assert _fit_read(exp=only_unlit)["exp_only"] == "INCONCLUSIVE"
    assert _fit_read(exp=ok)["exp_only"] == "INCONCLUSIVE"


def test_f4_fit_record_refuses_mixed_dirty_or_unplanned_units(monkeypatch):
    pop, census = _planted_census()
    zero = {"G-F": 1.0}
    bands = {"neuron": zero, "interior": zero, "region": [zero] * pb.NB_REG}
    monkeypatch.setattr(pb, "validate_planted_f4", lambda rec, pop: bands)
    monkeypatch.setattr(pb, "fingerprint", lambda pop: "pop")

    def units():
        out = {
            "W1_two_parts": [_fit_unit(s) for s in pb.F4_FIT_SEEDS[0]],
            "W2_exp_only": [_fit_unit(s, gap=-1.0) for s in pb.F4_FIT_SEEDS[1]],
        }
        for u in out["W1_two_parts"] + out["W2_exp_only"]:
            u |= {"git_head": "abc", "git_dirty": False}
        return out

    planted = {"shell_census": census}
    rec = pb.f4_fit_record(units(), planted, pop)
    assert (rec["reading"]["two_part"], rec["reading"]["exp_only"]) == (
        "RECOVERED",
        "NO_MIXTURE_GAIN",
    )
    for field, bad in (
        ("git_head", "def"),
        ("git_head", None),
        ("git_dirty", True),
        ("git_dirty", None),
        ("seed", 56032),
    ):
        u = units()
        u["W2_exp_only"][3][field] = bad
        with pytest.raises(pb.ExposureRefused):
            pb.f4_fit_record(u, planted, pop)
    short = units()
    short["W1_two_parts"].pop()
    with pytest.raises(pb.ExposureRefused):
        pb.f4_fit_record(short, planted, pop)


def test_f4_unlit_share_is_the_cells_with_no_training_edge(monkeypatch):
    th = [math.log(60.0), math.log(50.0), 0.0]
    monkeypatch.setattr(pb, "f4_fit", lambda *a: th)
    d = np.array([1.0, 101.0])
    n = np.zeros((pb.K, pb.K, pb.N_CELL, pb.F4_NR, 2), dtype=np.int64)
    k = np.zeros_like(n)
    n[:, :, 0] = 400
    k[:, :, 0] = [40, 10]
    n[1:, 1:, 1, 0, 1] = 5  # cell 1 never holds an edge
    n[0, 1, 1, 0, 0] = 5
    recs = pb.f4_score_labels(d, n, k, pb.K, forms=True)
    for r in recs:
        assert all(r[f"form_{f}"] < r[f"unlit_{f}"] <= 0.0 for f in pb.KINDS)
    k[0, 1, 1, 0, 0] = k[1, 2, 1, 0, 1] = k[3, 4, 1, 0, 1] = 1
    n[:, :, 2:] = 0
    lit = pb.f4_score_labels(d, n, k, pb.K, forms=True)
    assert all(r[f"unlit_{f}"] == 0.0 for r in lit for f in pb.KINDS)
