"""Amendment A2 (JOIN-CONTRAST-PREREG-DRAFT-1205.md, proposed): a grown unit's posed-path feed
column by the pool's join law -- sparse, gain-corrected, one coin per sign-matched entry keyed
(seed, unit id, row, slot), journaled as kept pairs. Build fixtures only."""

import numpy as np
import pytest

import snn_data_lake.reservoir.recurrent_pool as rp
from snn_data_lake.growth.feed_readout import (
    check_feed_record,
    expected_out_degree,
    feed_column_digest,
    feed_column_record,
    join_law_feed_column,
    require_out_degree,
    return_fallback_weight,
    return_start_reading,
    solved_once,
)
from snn_data_lake.growth.grown_code import GrownUnit
from snn_data_lake.growth.grown_feed import check_feed
from snn_data_lake.reservoir.recurrent_pool import KernelLsmPool

TUNED = {"k": 8, "w": 0.25, "lambda": 0.9, "g": 4, "T_in": 1}


def _born():
    _, pre, w = rp._lsm_draw(rp.realization_seed("lsm", rp.DEV_SEED), rp.N, TUNED["k"], TUNED["w"])
    return KernelLsmPool(pre, w, TUNED, w_in=rp.w_in(rp.DEV_SEED), window=0)


@pytest.mark.parametrize("sign", [1, -1])
def test_the_column_is_sparse_signed_bounded_by_w_over_g_and_deterministic(sign):
    pool = _born()
    col = join_law_feed_column(pool, 9901, 7, sign)
    assert col.shape == (rp.N,) and np.all(col * sign >= 0)
    hits = np.count_nonzero(col)
    assert 0 < hits < rp.N // 4  # sparse: about k targets, not every pool unit
    per_entry = TUNED["w"] / TUNED["g"]
    matched = (np.sign(pool.w) == sign).sum(axis=1)
    assert np.all(np.abs(col) <= matched * per_entry + 1e-12)
    assert np.array_equal(col, join_law_feed_column(pool, 9901, 7, sign))
    assert not np.array_equal(col, join_law_feed_column(pool, 9901, 8, sign))
    unit = GrownUnit(7, (0.0,) * 52, 1.0, 12, sign, (0.0,))
    check_feed(col[:, None], (unit,))  # Dale-side by construction


def test_each_entry_comes_from_its_own_row_slot_stream():
    """Entry i depends only on (seed, unit id, i, slot) and row i of the pool: a row's entry does
    not move when another row changes, and a zero weight never matches."""
    pool = _born()
    col = join_law_feed_column(pool, 9901, 7, 1)
    other = _born()
    r = int(np.flatnonzero(col)[0])
    other.w[r] = 0.0  # one row only: zero weights match neither sign
    moved = join_law_feed_column(other, 9901, 7, 1)
    assert moved[r] == 0.0 and join_law_feed_column(other, 9901, 7, -1)[r] == 0.0
    keep = np.arange(rp.N) != r
    assert np.array_equal(moved[keep], col[keep])
    assert type(feed_column_digest(col)) is int and feed_column_digest(col) != feed_column_digest(
        moved
    )


def test_the_record_journals_law_key_kept_pairs_and_digest():
    pool = _born()
    col = join_law_feed_column(pool, 9901, 7, 1)
    rec = feed_column_record(col, 9901, 7, pool)
    assert rec["law"] == "join_law_feed.v1" and rec["key"] == [9901, 7]
    assert rec["pool_n"] == rp.N and rec["pool_params_crc"] == pool.params_fingerprint()
    assert rec["digest"] == feed_column_digest(col)
    rebuilt = np.zeros(rp.N)
    for i, w in rec["pairs"]:
        rebuilt[i] = w
    assert np.array_equal(rebuilt, col)  # the column comes back from the journal, not a re-draw


RULE = {
    "lr": 0.01,
    "a_plus": 0.5,
    "a_minus": 0.5,
    "tau_plus": 20.0,
    "tau_minus": 20.0,
    "tau_e": 50.0,
}


def test_the_return_red_reads_one_percent_of_the_ports_own_step_after_a_crossing():
    assert return_fallback_weight(RULE, -1) == -0.005
    bar = 0.01 * 0.005
    assert return_start_reading([[0.0]] * 10, 0, RULE, 1) == "TARGETS_SILENT"
    assert return_start_reading([[0.0]] * 9 + [[2 * bar]], 1, RULE, 1) == "MET"
    assert return_start_reading([[bar / 2]] * 10, 3, RULE, 1) == "RED"
    assert return_start_reading([[0.0]] * 10 + [[1.0]], 3, RULE, 1) == "RED"  # past episode 10


def test_the_floor_guard_reads_the_expected_out_degree_from_the_pool():
    pool = _born()
    for sign in (1, -1):
        expected = expected_out_degree(pool, sign)
        matched = int(np.count_nonzero(np.sign(pool.w) == sign))
        assert np.isclose(expected, matched * 2 / (rp.N + 1))
        assert expected >= max(TUNED["k"] / 2, 4)  # the guard holds on the fixture pool


def test_admission_refuses_a_column_drawn_on_another_structure():
    """A2 condition 5 (reviewer D): projections are fixed at bind, so a join between bind and
    admission must refuse the column."""
    pool = _born()
    rec = feed_column_record(join_law_feed_column(pool, 9901, 7, 1), 9901, 7, pool)
    check_feed_record(rec, pool)  # same structure: passes
    pool.join(1, 9901, rp.w_in(rp.DEV_SEED, rp.N + 1)[rp.N])
    with pytest.raises(ValueError, match="REFUSED: feed column"):
        check_feed_record(rec, pool)


def test_the_out_degree_pin_refuses_a_starved_pool():
    """A2 condition 4: the pin is enforced, not only reported."""
    pool = _born()
    assert set(require_out_degree(pool)) == {1, -1}
    pool.w[:] = np.abs(pool.w)  # no inhibitory-matched entries left
    with pytest.raises(ValueError, match="REFUSED: A2 floor guard"):
        require_out_degree(pool)


def test_a_solved_is_read_once_from_the_shared_prefix():
    """A1 condition 1: every arm carries one pre-join digest and verdict, or the seed refuses."""
    same = {arm: (True, 123) for arm in ("FEED", "JOIN", "JOIN_RAND", "JOIN_PERM")}
    assert solved_once(same) is True
    assert solved_once({a: (False, 9) for a in same}) is False
    with pytest.raises(ValueError, match="REFUSED: the arms differ"):
        solved_once({**same, "JOIN": (True, 124)})
