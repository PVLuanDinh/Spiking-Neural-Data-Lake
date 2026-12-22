"""cap4d, the denser capacity family version for G10 rungs 2-3 (contract amendment 6, dated
2026-12-14). Construction only: no learner is taught, no seed is read."""

import pytest

from snn_data_lake.instruments import capacity_family as cf
from snn_data_lake.readout import problem_generator_pure as pg

# Golden digest of cap4d's served table on worlds 0 and 1, written at the dated commit that
# generated it.
GOLDEN_TABLE = "aeddf41b5966a06f7ced55eb1e29949c4d694db8bd124501c47e4fdf42131c84"


def _served(world):
    return [tuple(q) for q in pg.cap_table()["cap4d"][world] if q]


def test_golden_table():
    assert cf.table_content_digest("cap4d") == GOLDEN_TABLE


def test_each_world_serves_many_more_than_cap4r_and_obeys_the_draw():
    for world in cf.WORLDS:
        served = _served(world)
        assert len(served) >= 150  # cap4r serves at most 21 per world
        assert cf.check_draw("cap4d", served) == [] and cf.check_texts(served) == []
        assert len(set(served)) == len(served)


def test_the_draw_rule_catches_a_met_pair_and_a_fresh_context_code():
    a, b, c, d = _served(0)[0]
    assert cf.check_draw("cap4d", [(a, b, c, d)]) == []
    whys = {w for _, w in cf.check_draw("cap4d", [(a, b, c, d), (c, 50, a, 51)])}
    assert "cap4d meets no unordered code pair twice" in whys  # text "c a" = pair {a, c} again
    whys = {w for _, w in cf.check_draw("cap4d", [(a, b, c, d), (49, 50, a, 51)])}
    assert "cap4d context codes are codes of earlier problems" in whys


def test_train_only_ids_reach_positions_0_to_99_and_stay_out_of_the_set():
    ids = pg.all_ids("cap4d", 0)
    assert len(ids) == 100 and ids[-1] == "gen.cap4d.v1.w0.i990"
    assert pg.cap_quad("gen.cap4d.v1.w0.i990") == _served(0)[99]
    with pytest.raises(pg.Refused, match="TRAIN problems only"):
        pg.resolve("gen.cap4d.v1.w0.i9")
    with pytest.raises(pg.Refused, match="not a canonical"):
        pg.resolve("gen.cap4d.v1.w0.i1000")
    with pytest.raises(pg.Refused, match="world 100 is not in the committed"):
        pg.resolve("gen.cap4d.v1.w100.i0")
    with pytest.raises(pg.Refused, match="outside the registered set"):
        pg.scoreable(ids[0])
    assert pg.generations("cap4d", 0) == len(ids) == 100


def test_a_taught_code_counts_through_any_of_its_holders():
    problems = [(8, 9, 10, 11), (12, 13, 10, 8), (14, 15, 10, 12)]
    par = cf.parents(problems)
    assert par[2] == {10: (0, 1), 12: (1,)}
    assert cf._taught_class(par, 2, {1}) == 0
    assert cf._taught_class(par, 2, {0}) == 1


def test_the_dense_candidate_stream_obeys_its_rule_without_the_table():
    """Fast red on the generator itself: a refused problem 0 is redrawn fresh; after serves, every
    candidate's context codes are served codes and none of its texts' unordered pairs is met."""
    gen = pg.cap_candidates("cap4d", 0)
    first = next(gen)
    second = gen.send(False)  # problem 0 refused: four fresh codes again
    assert len(set(second)) == 4 and second != first
    served, quad = [], second
    for i in range(30):
        if i % 3 != 2:  # serve two, refuse one
            served.append(quad)
        quad = gen.send(i % 3 != 2)
        codes = {c for q in served for c in q}
        met = {p for q in served for p in pg.cap_pairs(q)}
        assert set(quad[2:]) <= codes and not set(pg.cap_pairs(quad)) & met
        assert len(set(quad)) == 4
    again = pg.cap_candidates("cap4d", 0)
    assert next(again) == first  # deterministic
