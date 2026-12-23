"""GAP4 step 3a: the episode boundary function of the standing family's pause rule.

`ng_snn.episode_boundary(k, buffer_cap)` is B(k) of r11 section 3.3a item 8: B(1) = 9 and
B(k + 1) = B(k) + refit_holdout(min(B(k), buffer_cap)), refused below its domain (k < 1 or
buffer_cap < 9). Every expected number below is hand-computed from
refit_holdout(n) = min(60, n // 3).
CPU, no engine, no home, no lake. Nothing in src reads the function yet (P3 DISPOSITION D-715).
"""

import pytest

pytest.importorskip("torch")

from snn_data_lake.growth import ng_snn  # noqa: E402

# Hand-computed with a cap of 1000 (so min(B, cap) = B throughout): steps 3, 4, 5, 7, 9, 12, 16, 21,
# 28, 38, 50, then 202 // 3 = 67 capped at 60.
FIRST_THIRTEEN = [9, 12, 16, 21, 28, 37, 49, 65, 86, 114, 152, 202, 262]

# Hand-computed per cap. Cap 9 and 10: min(B, cap) is 9 or 10, step 3 every time. Cap 12: 12 // 3
# = 4 from the second boundary on. Cap 100: steps as above to 114, then min(114, 100) // 3 = 33, so
# 147 and 180 (and not 152).
# Caps 11 and 101 are 2 mod 3, where cap and cap + 1 floor to DIFFERENT thirds (review C1): cap 11:
# min(B, 11) is 9 then 11 from the second boundary on, 11 // 3 = 3 every time, so 9, 12, 15, 18, 21
# (a step computed on min(B, cap + 1) gives 12 // 3 = 4 and 16 at k = 3). Cap 101: steps as for
# cap 1000 to 86 (86 // 3 = 28, so 114), then min(114, 101) // 3 = 33, so 147, 180 and 213 (a step
# on min(B, cap + 1) gives 102 // 3 = 34 and 148 at k = 11). Caps 9, 10, 12 and 100 are 0 or 1 mod 3
# and cannot tell cap from cap + 1.
BY_CAP = {
    9: [9, 12, 15, 18, 21],
    10: [9, 12, 15, 18, 21],
    11: [9, 12, 15, 18, 21],
    12: [9, 12, 16, 20, 24],
    100: [9, 12, 16, 21, 28, 37, 49, 65, 86, 114, 147, 180],
    101: [9, 12, 16, 21, 28, 37, 49, 65, 86, 114, 147, 180, 213],
}


def _grid(buffer_cap, count):
    return [ng_snn.episode_boundary(k, buffer_cap) for k in range(1, count + 1)]


def test_the_first_thirteen_boundaries_equal_the_hand_list():
    assert _grid(1000, 13) == FIRST_THIRTEEN


def test_after_the_thirteenth_the_step_is_sixty():
    # 262 + 7 * 60 = 682 at k = 20 (hand-computed); every step from k = 13 on is 60.
    grid = _grid(1000, 20)
    assert [b - a for a, b in zip(grid[12:], grid[13:], strict=False)] == [60] * 7
    assert grid[19] == 682


@pytest.mark.parametrize("buffer_cap", sorted(BY_CAP))
def test_a_cap_below_the_step_ceiling_clamps_the_step(buffer_cap):
    expected = BY_CAP[buffer_cap]
    assert _grid(buffer_cap, len(expected)) == expected


def test_the_first_boundary_is_nine_at_the_smallest_cap():
    assert ng_snn.episode_boundary(1, 9) == 9


def test_boundaries_are_plain_ints():
    assert all(type(b) is int for b in _grid(1000, 13))


def test_the_function_is_pure_across_caps_and_calls():
    # 262 at (13, 1000) and 180 at (12, 100), hand-computed above; a cache that ignores the cap or
    # keeps state between calls would give the first value back for the second.
    assert ng_snn.episode_boundary(13, 1000) == 262
    assert ng_snn.episode_boundary(12, 100) == 180
    assert ng_snn.episode_boundary(13, 1000) == 262
    assert ng_snn.episode_boundary(12, 100) == 180


@pytest.mark.parametrize("buffer_cap", [-1, 0, 2, 8])
def test_a_cap_below_nine_is_refused(buffer_cap):
    with pytest.raises(ValueError):
        ng_snn.episode_boundary(1, buffer_cap)
    with pytest.raises(ValueError):
        ng_snn.episode_boundary(5, buffer_cap)


@pytest.mark.parametrize("k", [0, -1])
def test_a_boundary_index_below_one_is_refused(k):
    with pytest.raises(ValueError):
        ng_snn.episode_boundary(k, 1000)


def test_the_step_is_refit_holdout_itself(monkeypatch):
    # refit_holdout stubbed to a constant 7: B(1) stays the named floor 9, then 9 + 7 = 16 and
    # 16 + 7 = 23 (hand-computed). An inlined copy of min(60, n // 3) would not follow the stub.
    monkeypatch.setattr(ng_snn, "refit_holdout", lambda n: 7)
    assert _grid(100, 3) == [9, 16, 23]


def test_the_first_boundary_brackets_the_named_refit_floor():
    # refit_holdout(9) = 3 and refit_holdout(8) = 2 (hand-computed), so with the floor at 3 the
    # first boundary is the smallest n that reaches it.
    floor = ng_snn.REFIT_MIN_HOLDOUT
    first = ng_snn.EPISODE_FIRST_BOUNDARY
    assert floor == 3
    assert ng_snn.refit_holdout(first) >= floor > ng_snn.refit_holdout(first - 1)
    assert first == 9


def test_the_engine_and_the_staleness_instrument_read_the_one_floor():
    import inspect

    from snn_data_lake.growth import neurogenesis_engine
    from snn_data_lake.instruments import readout_staleness

    assert neurogenesis_engine.REFIT_MIN_HOLDOUT is ng_snn.REFIT_MIN_HOLDOUT
    refit = neurogenesis_engine.NeurogenesisSelfImprove._refit_once  # the body since 59967b1fc
    assert "REFIT_MIN_HOLDOUT" in inspect.getsource(refit)
    assert "holdout < 3" not in inspect.getsource(readout_staleness)


def test_no_refit_floor_comparison_is_a_bare_literal_again():
    import inspect
    import re

    from snn_data_lake.growth import neurogenesis_engine
    from snn_data_lake.instruments import readout_staleness

    bare = re.compile(r"<\s*3\b")
    refit_src = inspect.getsource(neurogenesis_engine.NeurogenesisSelfImprove._refit_once)
    stale_src = inspect.getsource(readout_staleness)
    assert not bare.search(refit_src)
    assert not bare.search(stale_src)
    # _refit: two comparisons. Module: one import plus two comparisons.
    assert refit_src.count("REFIT_MIN_HOLDOUT") == 2
    assert stale_src.count("REFIT_MIN_HOLDOUT") == 3
