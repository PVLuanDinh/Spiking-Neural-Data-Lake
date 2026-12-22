"""Filtered births (DESIGN g3-filtered-births-DESIGN-1208.md r1): the pure pieces and their reds.
The planted reds (R1 spill, R2 silent, R7 broad units), R5 and R6 need the real stager and
run in the dev gate. survive_pick / best_rejected / birth_key tests restored from b7b9f19dc."""

import pytest

from snn_data_lake.growth import growth_loop as gl

PAIRS = [(0, 7), (1, 5), (2, 3), (4, 6)]
BASE = {(0, 7): 0.0596, (1, 5): 0.0211, (2, 3): 1.0583, (4, 6): 1.0427}


def test_conflicting_pairs_same_probe_other_label():
    texts = [["a", "p"], ["b", "q"], ["c", "p"], ["d", "q"], ["e", "p"]]
    assert gl.conflicting_pairs(texts, [0, 0, 1, 0, 1]) == [(0, 2), (0, 4)]


def test_stuck_pair_is_the_lowest_lead_item_with_a_partner():
    leads = [0.3, 0.2, 0.4, 0.5, 0.6, 0.1, 0.7, -0.2]
    assert gl.stuck_pair(PAIRS, leads) == (0, 7)
    assert gl.stuck_pair([(2, 3)], leads) == (2, 3)  # 7, 5, 1, 0 have no partner here
    assert gl.stuck_pair([], leads) is None


def test_r1_spill_fails_clause_2_and_its_lift_does_not_save_it():
    # 50191 cold SHAM unit 53's numbers on the 50193 pair layout: lifts two pairs, collapses two
    spill = {(0, 7): 0.7256, (1, 5): 0.8149, (2, 3): 0.0068, (4, 6): 0.2086}
    assert gl.pair_clauses(PAIRS, BASE, spill, (0, 7)) == (True, False, False)


def test_r2_silent_candidate_fails_clause_1():
    assert gl.pair_clauses(PAIRS, BASE, dict(BASE), (0, 7)) == (False, True, False)


def test_r7_broad_unit_passes_both_and_the_floor_is_exact():
    broad = {(0, 7): 0.3508, (1, 5): 0.5288, (2, 3): 1.2551, (4, 6): 1.2548}  # cold SHAM 50193
    assert gl.pair_clauses(PAIRS, BASE, broad, (0, 7)) == (True, True, False)
    assert gl.pair_clauses(PAIRS, BASE, broad | {(0, 7): 0.3499}, (0, 7))[0] is False


def test_clause_1_trivial_when_no_pair_is_below_the_floor():
    high = {p: 0.5 for p in PAIRS}
    assert gl.pair_clauses(PAIRS, high, dict(high), (0, 7)) == (True, True, True)
    assert gl.pair_clauses(PAIRS, BASE, dict(BASE), None) == (True, True, True)


def test_clause_2_exact_compare_no_tolerance():
    worse = dict(BASE) | {(0, 7): 0.4, (2, 3): 1.0583 - 1e-12}
    assert gl.pair_clauses(PAIRS, BASE, worse, (0, 7))[1] is False


def test_r3_none_eligible_grows_nothing_and_logs_best_rejected():
    staged = [(0, "CLAUSE", 0.1), (1, "CLAUSE", 0.3), (2, "DOOR", None), (3, "CLAUSE", 0.2)]
    assert gl.survive_pick(staged, "POOL-RANDOM", "k") is None
    assert gl.best_rejected(staged) == {"j": 1, "margin": 0.3, "refusal": "CLAUSE"}
    assert gl.best_rejected([(0, None, 1.0)]) is None


def test_pool_random_is_seeded_by_key_and_spans_the_pool():
    staged = [(j, None, float(j)) for j in range(gl.SURVIVE_K)]
    picks = {gl.survive_pick(staged, "POOL-RANDOM", f"key{i}") for i in range(40)}
    assert picks == set(range(gl.SURVIVE_K))
    assert gl.survive_pick(staged, "POOL-RANDOM", "a") == gl.survive_pick(
        staged, "POOL-RANDOM", "a"
    )


def test_birth_key_and_unknown_arm():
    assert gl.birth_key("s:p:3", 2) == "s:p:3:b2"
    with pytest.raises(ValueError):
        gl.survive_pick([(0, None, 1.0)], "GROWTH", "k")
