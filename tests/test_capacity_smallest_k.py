"""G10 capacity family: the smallest-k search (A, owed before the judged rung's pre-registration).
Construction only: no learner is taught and no seed is read."""

import itertools

from snn_data_lake.growth.capacity_certificate import lift_keys
from snn_data_lake.instruments import capacity_family as cf
from snn_data_lake.readout import problem_generator_pure as pg

# hand XOR on four one-hot codes: (a, c) -> 0, (a, d) -> 1, (b, c) -> 1, (b, d) -> 0
XOR_KEYS = [lift_keys(r) for r in ((1, 9, 1, 9), (1, 9, 9, 1), (9, 1, 1, 9), (9, 1, 9, 1))]
XOR_YS = [0, 1, 1, 0]


def test_one_conjunction_unit_is_enough_on_hand_xor():
    pool = cf.pool_of(XOR_KEYS, [])
    out = cf.search_k(XOR_KEYS, XOR_YS, 2, pool)
    assert out["k"] == 1 and [[0]] in out["sets"]  # a unit firing on (a, c) alone separates


def test_the_xor_dichotomies_are_not_single_units():
    pool = cf.pool_of(XOR_KEYS, [])
    assert frozenset({0, 3}) not in pool and frozenset({1, 2}) not in pool
    assert len(pool) == 13  # 15 non-empty sets minus the two XOR pairs


def test_a_planted_pool_of_literal_sets_reaches_no_k_and_says_so():
    literal = [frozenset({0, 1}), frozenset({2, 3}), frozenset({1, 3}), frozenset({0, 2})]
    out = cf.search_k(XOR_KEYS, XOR_YS, 2, literal)
    assert out == {"k": None, "sets": []}


def test_silence_on_a_text_sharing_an_item_code_removes_that_items_sets():
    pool = cf.pool_of(XOR_KEYS, [XOR_KEYS[0]])  # a silent text with item 0's exact code
    assert all(0 not in s for s in pool)


def test_restricted_k_is_never_below_unrestricted_on_every_served_id():
    for family, world in itertools.product(("cap4r", "cap4"), cf.WORLDS):
        for pid in pg.all_ids(family, world):
            out = cf.smallest_k_id(pid)
            u, r = out["unrestricted"]["k"], out["restricted"]["k"]
            assert u is not None and (r is None or r >= u), (pid, out)
            assert r is not None and r <= 4, (pid, out)  # the signed 4-unit witness bounds it
