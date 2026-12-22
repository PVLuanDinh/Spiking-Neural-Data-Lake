"""G4 Part D / T2's positive control on fixtures (g4-part-d-amendment-DRAFT-1205.md, 1, 2, 6).

Every record here is a SYNTHETIC Part B-shaped dict (no H01 file, no Part B run); every seed is
from G4's generator-development block 10500-10599 (3.4), never the registered 10400-10499.
"""

import math

import pytest

from snn_data_lake.growth import wiring_prior
from snn_data_lake.instruments import g4_part_d as d
from snn_data_lake.reservoir.cortical_microcircuit import CONN_PROB

DEV = tuple(range(10500, 10508))


def record(sigma=30.0, density=2.7e4):
    return {
        "source": "part_b",
        "frame": "tangential",
        "a": 1.0,
        "sigma_um": sigma,
        "c": 0.0,
        "lambda_um": 100.0,
        "density_per_mm2": {"pooled": density},
    }


def unit(uid, x, y, layer="Layer 4", sign=1, cell=(0, 0)):
    return {"unit_id": uid, "position": (cell[0], cell[1], x, y, 0.5), "layer": layer, "sign": sign}


def test_density_comes_from_the_record_and_a_record_without_it_is_refused():
    assert d.density(record(density=1.5e4)) == 1.5e4
    rec = record()
    del rec["density_per_mm2"]
    with pytest.raises(wiring_prior.RecordRefused):
        d.density(rec)
    with pytest.raises(wiring_prior.RecordRefused):
        d.density(dict(record(), frame="3d"))


def test_sheet_size_refuses_the_lateral_kernel_whatever_its_density_field():
    # design 1217 section 34: 6 x sigma ignores the exponential part, 92 % of that kernel
    lateral = dict(record(), source="part_b_lateral", frame="f4_laminar_lateral")
    with pytest.raises(d.RecordRefused, match="no sheet-size rule"):
        d.sheet_size(lateral)


def test_sheet_size_is_the_smallest_listed_n_whose_diameter_covers_six_sigma():
    # 1000 units at 2.7e4/mm^2: diameter 2 * sqrt(1000 / (2.7e4 pi)) mm = 217 um
    assert d.sheet_size(record(sigma=30.0)) == 1000  # 6 sigma = 180 um
    assert d.sheet_size(record(sigma=43.0)) == 2000  # 258 um > 217, 2000 units -> 307 um
    with pytest.raises(d.Infeasible):
        d.sheet_size(record(sigma=200.0))  # 1200 um: not even 4000 units cover it


def test_afferent_weights_read_conn_prob_with_the_new_unit_as_postsynaptic():
    new = unit("n", 0.0, 0.0, "Layer 5", 1)
    old = [unit("a", 0.0, 0.0, "Layer 4", 1), unit("b", 0.0, 0.0, "Layer 5", 1)]
    w = d.afferent_weights(new, old, record())
    # L4e (pop 2) -> L5e (pop 4): CONN_PROB[4][2]; the swapped read would be CONN_PROB[2][4]
    assert w[0] == CONN_PROB[4][2] and CONN_PROB[4][2] != CONN_PROB[2][4]
    assert w[1] == CONN_PROB[4][4]


def test_shared_partner_term_reads_on_the_existing_to_new_orientation():
    new = unit("n", 0.0, 0.0, "Layer 5", 1)
    old = [unit("a", 0.0, 0.0, "Layer 4", 1)]
    shared = {"n": {"q1", "q2"}, "a": {"q1", "q2"}}
    w = d.afferent_weights(new, old, dict(record(), beta=0.5), partners=shared)
    assert math.isclose(
        w[0], CONN_PROB[4][2] * (1.0 + 0.5 * 2)
    )  # the swapped call: CONN_PROB[2][4]
    assert d.afferent_weights(new, old, dict(record(), beta=0.5))[0] == CONN_PROB[4][2]  # W1: off


def test_no_afferent_from_another_map_cell():
    new = unit("n", 0.0, 0.0)
    old = [unit("a", 0.0, 0.0, cell=(1, 0)), unit("b", 0.0, 0.0)]
    assert d.afferent_weights(new, old, record())[0] == 0.0


def test_fewer_positive_candidates_than_k_is_refused_never_padded():
    import numpy as np

    new = unit("n", 0.0, 0.0)
    old = [unit("a", 0.0, 0.0), unit("b", 0.0, 0.0, cell=(1, 0))]
    with pytest.raises(d.Infeasible):
        d.draw_afferents(new, old, record(), 2, np.random.default_rng(0))


def test_world_places_two_witnesses_at_the_site_and_fills_the_sheet():
    w = d.planted_world(record(), seed=DEV[0])
    ids = [u["unit_id"] for u in w["units"]]
    assert len(ids) == d.sheet_size(record()) == len(set(ids))
    assert w["witness"] == (0, 1) and set(w["witness"]) <= set(ids)
    xy = {u["unit_id"]: u["position"][2:4] for u in w["units"]}
    assert all(math.hypot(*xy[i]) < 10.0 for i in w["witness"])  # a ~5 um cluster at the centre
    assert all(u["sign"] > 0 for u in w["units"])
    lw = d.witness_layer()
    assert lw == "Layer 2"  # L2/3 is the best-targeted E population; Layer 2 is listed first
    assert all(u["layer"] == lw for u in w["units"] if u["unit_id"] in w["witness"])


def test_shuffle_moves_positions_only_and_moves_witnesses_with_decoys():
    w = d.planted_world(record(), seed=DEV[0])
    s = d.shuffle_positions(w["units"], DEV[0])
    keep = ("unit_id", "layer", "sign", "batch_id", "problem_id")
    assert [{k: u[k] for k in keep} for u in s] == [{k: u[k] for k in keep} for u in w["units"]]
    assert sorted(u["position"] for u in s) == sorted(u["position"] for u in w["units"])
    moved = {
        u["unit_id"] for u, v in zip(s, w["units"], strict=True) if u["position"] != v["position"]
    }
    assert set(w["witness"]) <= moved
    assert s == d.shuffle_positions(w["units"], DEV[0])  # deterministic per seed


def test_reach_is_censored_at_budget_plus_batch_when_the_witnesses_are_out_of_reach():
    w = d.planted_world(record(), seed=DEV[0])
    far = [
        dict(u, position=(9, 9, *u["position"][2:])) if u["unit_id"] in w["witness"] else u
        for u in w["units"]
    ]
    out = d.reach_u(far, w["witness"], record(), seed=DEV[0], budget=8)
    assert out == {"u": 9, "censored": True}


def test_reach_is_deterministic_per_seed():
    w = d.planted_world(record(), seed=DEV[1])
    a = d.reach_u(w["units"], w["witness"], record(), seed=DEV[1])
    assert a == d.reach_u(w["units"], w["witness"], record(), seed=DEV[1])


def test_positive_control_separates_on_a_narrow_kernel():
    out = d.positive_control(record(sigma=30.0), DEV)
    assert out["reading"] == "SEPARATES", out


def test_positive_control_is_refused_never_red_on_a_flat_kernel():
    # the same world (sigma 30 sizes the sheet); the kernel: a pure exponential, 1e9 um long (flat)
    out = d.positive_control(dict(record(), a=0.0, c=1.0, lambda_um=1e9), DEV)
    assert out["reading"] == "REFUSED (insensitive instrument)", out


def test_registered_seeds_need_the_written_go():
    with pytest.raises(d.SeedRefused):
        d.positive_control(record(), d.POSITIVE_CONTROL_SEEDS)
    with pytest.raises(d.SeedRefused):
        d.positive_control(record(), DEV[:7])  # S = 8 exactly


def test_distance_shuffle_keeps_in_degree_and_pathway_cells_and_ignores_distance():
    units = [unit(i, 10.0 * i, 0.0, "Layer 4" if i % 2 else "Layer 5", 1) for i in range(40)]
    by_id = {u["unit_id"]: u for u in units}
    aff = {10: [1, 2, 3], 15: [4, 6]}
    out = d.distance_shuffle(aff, units, DEV[0])
    for post, pres in aff.items():
        cells = sorted(wiring_prior.pathway_cell(by_id[p], by_id[post]) for p in pres)
        got = out[post]
        assert len(got) == len(set(got)) == len(pres) and post not in got
        assert sorted(wiring_prior.pathway_cell(by_id[p], by_id[post]) for p in got) == cells
    assert out == d.distance_shuffle(aff, units, DEV[0])
    assert out != d.distance_shuffle(aff, units, DEV[1])  # partners redrawn, seed-dependent


def test_distance_shuffle_refuses_a_cell_without_enough_candidates():
    units = [unit(1, 0.0, 0.0, "Layer 6"), unit(2, 0.0, 0.0), unit(0, 0.0, 0.0)]
    other_cell = unit(3, 0.0, 0.0, "Layer 6", cell=(1, 0))
    with pytest.raises(d.Infeasible):  # two L6 afferents needed, one L6 unit in the cell
        d.distance_shuffle({0: [1, 3]}, [other_cell] + units, DEV[0])
    assert d.distance_shuffle({0: [2]}, units, DEV[0]) == {0: [2]}


def test_distance_shuffle_never_wires_a_unit_born_after_the_post_unit():
    early, post, late = unit(0, 0.0, 0.0), unit(1, 0.0, 0.0), unit(2, 0.0, 0.0)
    assert d.distance_shuffle({1: [0]}, [early, post, late], DEV[0]) == {1: [0]}
    with pytest.raises(
        d.Infeasible
    ):  # the only same-cell candidate other than `early` is born later
        d.distance_shuffle({1: [0, 2]}, [early, post, late], DEV[0])


def test_conn_prob_even_indices_are_the_excitatory_populations():
    for layer in ("Layer 2", "Layer 3", "Layer 4", "Layer 5", "Layer 6"):
        assert wiring_prior.population(layer, 1) % 2 == 0
        assert wiring_prior.population(layer, -1) % 2 == 1


def test_twin_reads_the_pathway_cells_own_kernel():
    pooled = dict(record(), keep="pooled", pathway_widths={})
    new, pre = unit("n", 0.0, 0.0, "Layer 4", 1), unit("a", 100.0, 0.0, "Layer 4", 1)
    cell = wiring_prior.pathway_cell(pre, new)
    pooled["pathway_widths"] = {cell: [160.0, 160.0]}
    wide, glob = d.twin_weights(new, [pre], pooled)[0], d.twin_weights(new, [pre], record())[0]
    assert math.isclose(
        wide / glob, math.exp(-(100.0**2) / (2 * 160.0**2) + 100.0**2 / (2 * 30.0**2))
    )


def test_twin_removes_layer_and_target_sign_and_keeps_distance_and_source_sign():
    rec = record()
    e4, e5 = unit("a", 0.0, 0.0, "Layer 4", 1), unit("b", 0.0, 0.0, "Layer 5", 1)
    i4 = unit("c", 0.0, 0.0, "Layer 4", -1)
    far = unit("e", 40.0, 0.0, "Layer 4", 1)
    for new in (unit("n", 0.0, 0.0, "Layer 5", 1), unit("m", 0.0, 0.0, "Layer 2", -1)):
        w = d.twin_weights(new, [e4, e5, i4, far], rec)
        assert w[0] == w[1]  # source layer removed
        assert w[0] != w[2]  # source sign kept
        assert math.isclose(w[3], w[0] * math.exp(-(40.0**2) / (2 * 30.0**2)))  # distance kept
    a = d.twin_weights(unit("n", 0.0, 0.0, "Layer 5", 1), [e4], rec)
    b = d.twin_weights(unit("m", 0.0, 0.0, "Layer 2", -1), [e4], rec)
    assert a[0] == b[0]  # target layer and target sign removed


def _row(seed, cell, state, future=False):
    return {"seed": seed, "cell": cell, "state": state, "future_solved": future}


def test_pc_r_cells_have_no_decoys_only_comparator():
    assert d.PC_R_CELLS == (
        "WITNESS+D",
        "MASKED+D",
        "INCAPABLE+D",
    )  # MASKED+D is the decoys-only red


def test_pc_r_verdict_rules():
    from snn_data_lake.instruments.growth_campaign import C16_SEEDS

    good = [_row(s, "WITNESS+D", "SOLVED", True) for s in C16_SEEDS]
    reds = [_row(s, c, "UNSOLVED") for s in C16_SEEDS for c in d.PC_R_REDS]
    assert d.pc_r_verdict(good + reds) == "PASS"
    assert d.pc_r_verdict(good[1:] + reds) == "INCOMPLETE"
    assert d.pc_r_verdict([_row(C16_SEEDS[0], "WITNESS+D", "UNSOLVED")] + good[1:] + reds) == "FAIL"
    assert d.pc_r_verdict(good + reds[1:] + [_row(reds[0]["seed"], reds[0]["cell"], "SOLVED")]) == (
        "FAIL"
    )
    assert d.pc_r_verdict(good + reds[1:] + [dict(reds[0], state="REFUSED")]) == "REFUSED"


def test_pc_r_refuses_seeds_outside_g3s_fixture_block():
    with pytest.raises(d.SeedRefused):
        d.pc_r_cell(DEV[0], "WITNESS+D")


def test_check_ii_reads_any_decoys_only_solve_as_a_switch():
    clear = [_row(s, "MASKED+D", "UNSOLVED") for s in d.CHECK_II_SEEDS]
    assert d.check_ii(clear) == "CLEAR"
    assert d.check_ii(clear[1:] + [_row(d.CHECK_II_SEEDS[0], "MASKED+D", "SOLVED")]) == "SWITCH"
    assert d.check_ii(clear[1:]) == "INCOMPLETE"
    with pytest.raises(d.SeedRefused):
        d.pc_r_cell(d.CHECK_II_SEEDS[0], "WITNESS+D")


def test_still_rising_is_one_item_over_fifty_epochs():
    assert d.still_rising([0] * 50 + [1] * 50)
    assert not d.still_rising([0] * 50 + [0.98] * 50)
    assert not d.still_rising([0] * 99)


def test_sweep_reading_rules():
    def cell(dd, n_solved, rising=False):
        tail = [0] * 50 + [2] * 50 if rising else [1] * 100
        return [
            {"d": dd, "state": "SOLVED" if i < n_solved else "UNSOLVED", "items_right": tail}
            for i in range(8)
        ]

    rows = cell(0, 8) + cell(8, 7) + cell(26, 3, rising=True) + cell(52, 0)
    assert d.sweep_reading(rows) == {"precondition": True, "floor": 8, "rising": [26]}
    bad = cell(0, 6) + cell(8, 8) + cell(26, 8) + cell(52, 8)
    assert d.sweep_reading(bad)["precondition"] is False and d.sweep_reading(bad)["floor"] is None


def test_sweep_seeds_are_disjoint_and_refused_off_their_d():
    seeds = [s for v in d.SWEEP_SEEDS.values() for s in v]
    assert len(seeds) == len(set(seeds)) == 32
    with pytest.raises(d.SeedRefused):
        d.sweep_cell(d.SWEEP_SEEDS[8][0], 0)


def test_selection_cells_are_refused_off_their_claimed_block():
    with pytest.raises(d.SeedRefused):
        d.selection_cell(d.SEL_SEEDS[26][0], 26, "L")  # loop cells live in their own block
    with pytest.raises(d.SeedRefused):
        d.selection_cell(d.SEL_LOOP_SEEDS[26][0], 26, "RS")
    seeds = [s for b in (d.SEL_SEEDS, d.SEL_LOOP_SEEDS) for v in b.values() for s in v]
    assert len(seeds) == len(set(seeds)) == 48


# ---- the selection contest (selective-readout note sections 7-8) ----
def test_contest_refuses_without_board_line_or_outside_block(monkeypatch):
    monkeypatch.setattr(d, "CONTEST_BOARD_LINE", None)
    with pytest.raises(d.SeedRefused):
        d.contest_cell("c1d", 10704, 26, "O1")
    monkeypatch.setattr(d, "CONTEST_BOARD_LINE", 66)
    with pytest.raises(d.SeedRefused):
        d.contest_cell("c1d", 10752, 26, "O1")  # an S0C1 seed
    with pytest.raises(d.SeedRefused):
        d.contest_cell("i.S0C1", 10752, 26, "CEIL")  # no witnesses on S0C1


def test_forced_in_replaces_lowest_ranked_and_records_displaced():
    units = tuple(type("U", (), {"unit_id": i})() for i in range(12))
    order = [5, 6, 0, 7, 8, 9, 10, 11, 2, 3, 1, 4]
    kept, displaced = d.forced_in(units, order, m=9)
    assert sorted(u.unit_id for u in kept) == [0, 1, 5, 6, 7, 8, 9, 10, 11]
    assert displaced == [2]
    kept, displaced = d.forced_in(units, [0, 1, *range(2, 12)], m=9)
    assert displaced == []


def test_exact_one_sided_and_contest_reading():
    assert d.exact_one_sided(5, 0) == pytest.approx(1 / 32)
    assert d.exact_one_sided(0, 0) == 1.0
    rows = []
    for dd, seeds in d.CONTEST_SEEDS["c1d"].items():
        for s in seeds:
            for cell, fut in (
                ("P0", True),
                ("INC", False),
                ("O1", True),
                ("CEIL", True),
                ("FORCED", True),
            ):
                rows.append({"problem": "c1d", "seed": s, "d": dd, "cell": cell, "future": fut})
    for dd, seeds in d.CONTEST_SEEDS["i.S0C1"].items():
        for s in seeds:
            for cell in ("N0", "INC", "O1", "ALL"):
                rows.append(
                    {"problem": "i.S0C1", "seed": s, "d": dd, "cell": cell, "future": False}
                )
    out = d.contest_reading(rows)
    assert out["c1d"]["pass"] and out["c1d"]["cause"] == "CONFIRMED"
    assert out["i.S0C1"]["informative_d"] == [] and not out["i.S0C1"]["pass"]
    assert (
        out["adopt_O1"] is False
    )  # 8.4 item 2: S0C1 NOT INFORMATIVE everywhere -> not adopted on c1d alone


def test_o1_select_drops_silent_and_duplicate_and_leaves_the_live_learner_untouched():
    import pickle
    from dataclasses import replace

    from snn_data_lake.instruments import growth_campaign as gc
    from snn_data_lake.readout import taught_problems as tp

    learner = tp.canonical_incumbent(9000)
    learner.stack = None
    writes = []
    learner.event_sink = writes.append
    arm = gc.ArmLearner(learner, tp.PROBLEMS["c1d"], 9000)
    pair = gc.c16_units(arm, "WITNESS", "c1d")
    extra = d.random_expressible(arm, 3, first_id=2)
    units = (
        pair + extra + (replace(pair[0], unit_id=5), replace(extra[0], unit_id=6, threshold=1e9))
    )
    before = pickle.dumps({k: v for k, v in vars(learner).items() if k != "event_sink"})
    kept, report = d.o1_select(arm, units, block=(9000, 10000), m=3, e_res=3)
    after = pickle.dumps({k: v for k, v in vars(learner).items() if k != "event_sink"})
    assert (
        before == after and writes == []
    )  # learner bytes and its sink (the lake stand-in) untouched
    assert 6 in report["silent"] and 5 in report["duplicate"]
    assert {u.unit_id for u in kept}.isdisjoint({5, 6})
    assert len(report["picks"]) == len(kept) <= 3
    assert all(p["copy_epochs"] <= 3 for p in report["picks"])
    assert report["o1_teach_presentations"] == sum(p["copy_epochs"] for p in report["picks"]) * len(
        arm.texts
    )


# ---- PL, the pairwise look-ahead (pairwise-lookahead note sections 2 and 6) ----
def test_pl_refuses_without_board_line_or_outside_block(monkeypatch):
    monkeypatch.setattr(d, "PL_BOARD_LINE", None)
    with pytest.raises(d.SeedRefused):
        d.pl_cell("c1d", 10800, 26, "PL")
    monkeypatch.setattr(d, "PL_BOARD_LINE", 1)
    with pytest.raises(d.SeedRefused):
        d.pl_cell("c1d", 10704, 26, "PL")  # the exposed O1 block
    with pytest.raises(d.SeedRefused):
        d.pl_cell("i.S0C1", 10848, 26, "CEIL")


def test_cone_gains_respect_sign_and_find_the_joint_pair():
    f_or, f_and, f_x = [0, 1, 1, 1], [0, 0, 0, 1], [1, 0, 0, 0]
    r = [[-0.5], [0.5], [0.5], [-0.5]]  # XOR minus chance
    single, pair = d.cone_gains([f_or, f_and, f_x], [1, -1, 1], r)
    assert (
        single[0] > 0 and single[1] > 0 and single[2] == 0.0
    )  # f_x only reaches r with a negative E weight
    flipped, _ = d.cone_gains([f_and], [1], r)
    assert flipped[0] == 0.0  # AND as an E unit cannot reach the error
    assert pair[0, 1] > max(single[0], single[1])
    picked, gain, _ = d._pick_step(
        [0, 1, 2], {0: f_or, 1: f_and, 2: f_x}, {0: 1, 1: -1, 2: 1}, r, 9
    )
    assert picked == (0, 1) and gain == pytest.approx(pair[0, 1])
    picked, _, _ = d._pick_step([0, 1, 2], {0: f_or, 1: f_and, 2: f_x}, {0: 1, 1: -1, 2: 1}, r, 1)
    assert len(picked) == 1  # no room for a pair


def _pl_rows(counts):
    rows = []
    for cell, per_d in counts.items():
        for dd, n in per_d.items():
            for i, s in enumerate(d.PL_SEEDS["c1d"][dd]):
                rows.append({"problem": "c1d", "seed": s, "d": dd, "cell": cell, "future": i < n})
    return rows


def test_pl_reading_outcomes():
    def read(pl, inc, ceil):
        cnt = {"PL": pl, "INC": inc, "CEIL": ceil, "O1": inc, "P0": dict.fromkeys(d.CONTEST_D, 16)}
        return d.pl_reading(_pl_rows(cnt))["c1d"]

    full, low = dict.fromkeys(d.CONTEST_D, 16), dict.fromkeys(d.CONTEST_D, 4)
    assert read(full, low, full)["outcome"] == "PASS"
    assert read(dict.fromkeys(d.CONTEST_D, 12), low, full)["outcome"] == "IMPROVES, BELOW THE BAR"
    assert read(full, full, full)["outcome"] == "AT THE BAR, NOT BEATING INC"
    assert read(low, low, full)["outcome"] == "FAIL"
    assert read(full, low, {26: 16, 52: 10, 104: 10})["outcome"] == "UNREAD"
    r = read({26: 16, 52: 16, 104: 0}, {26: 4, 52: 4, 104: 16}, {26: 16, 52: 16, 104: 10})
    assert r["informative_d"] == [26, 52] and r["PL_vs_INC"]["losses"] == 0  # 104 not pooled


def test_pl_select_leaves_learner_stream_and_sink_untouched():
    import pickle
    from dataclasses import replace

    from snn_data_lake.instruments import growth_campaign as gc
    from snn_data_lake.readout import taught_problems as tp

    learner = tp.canonical_incumbent(9000)
    learner.stack = None
    writes = []
    learner.event_sink = writes.append
    arm = gc.ArmLearner(learner, tp.PROBLEMS["c1d"], 9000)
    pair = gc.c16_units(arm, "WITNESS", "c1d")
    extra = d.random_expressible(arm, 3, first_id=2)
    units = (
        pair + extra + (replace(pair[0], unit_id=5), replace(extra[0], unit_id=6, threshold=1e9))
    )
    schedule, taught = arm._schedule, arm.epochs_taught
    before = pickle.dumps({k: v for k, v in vars(learner).items() if k != "event_sink"})
    kept, report = d.pl_select(arm, units, block=(9000, 10000), m=3, e_step=3)
    after = pickle.dumps({k: v for k, v in vars(learner).items() if k != "event_sink"})
    assert before == after and writes == []
    assert (
        arm._schedule is schedule and arm.epochs_taught == taught == 0
    )  # the copy's stream is its own
    assert report["silent"] >= 1 and report["duplicate"] >= 1
    assert {u.unit_id for u in kept}.isdisjoint({5, 6}) and 1 <= len(kept) <= 3
    assert report["kept_e"] + report["kept_i"] == len(kept)
    assert report["stop"] in ("m", "right", "gain", "pool")
    assert report["pl_teach_presentations"] == sum(s["copy_epochs"] for s in report["steps"]) * len(
        arm.texts
    )
