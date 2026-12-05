"""A grown (joined) reservoir restores from its record plus its journaled join rows (P4b: a
restart is not amnesia). Design: docs/handoff/RESERVOIR-JOINED-RESTORE-1205.md.
Written red first."""

import json

import numpy as np
import pytest

from snn_data_lake.engine import brain as B
from snn_data_lake.reservoir import recurrent_pool as rp

SEED = 0


def _feed(pool, count, rng_seed):
    for x in np.random.default_rng(rng_seed).uniform(0, 1, (count, rp.N_IN)):
        pool.percept(x)


def _join(pool, sign, join_seed):
    """One join as the live seam journals it (feed_readout.join_fed_unit): drawn, dry-applied for
    its params, journaled, then applied. Returns the journaled row, JSON round-tripped like a lake
    row."""
    encoder_row = rp.w_in(B.reservoir_recording_seed(SEED), pool.n + 1)[pool.n]
    row = pool.draw_join(sign, join_seed, encoder_row)
    row = dict(row, unit_id=join_seed, params=pool.apply_join(row, dry=True))
    pool.apply_join(row)
    return json.loads(json.dumps({"kind": "join", **row}))


def _grown():
    pool = B.make_reservoir(SEED)
    _feed(pool, 4, 1)
    rows = [_join(pool, 1, 41)]
    _feed(pool, 3, 2)
    rows.append(_join(pool, -1, 42))
    _feed(pool, 5, 3)
    return pool, rows


def test_a_joined_pool_restores_from_its_record_and_join_rows():
    live, rows = _grown()
    rec = json.loads(json.dumps(B.reservoir_carrier(live, SEED, 12)))
    pool, ticks = B.restore_reservoir(rec, SEED, joins=rows)
    assert ticks == 12 and pool.n == live.n == rp.N + 2
    assert pool.fingerprint() == live.fingerprint()
    assert np.array_equal(pool.signs, live.signs) and np.array_equal(pool.w_in, live.w_in)
    # and it continues as the live pool does
    _feed(pool, 4, 9)
    _feed(live, 4, 9)
    assert pool.fingerprint() == live.fingerprint()


def test_without_its_join_rows_a_joined_record_is_still_refused():
    live, _ = _grown()
    rec = B.reservoir_carrier(live, SEED, 12)
    with pytest.raises(ValueError, match="REFUSED"):
        B.restore_reservoir(rec, SEED)


def test_a_join_row_without_params_is_refused():
    live, rows = _grown()
    rec = B.reservoir_carrier(live, SEED, 12)
    rows[1].pop("params")
    with pytest.raises(ValueError, match="REFUSED.*params"):
        B.restore_reservoir(rec, SEED, joins=rows)


def test_join_rows_out_of_lake_order_are_refused():
    live, rows = _grown()
    rec = B.reservoir_carrier(live, SEED, 12)
    with pytest.raises(ValueError, match="REFUSED"):
        B.restore_reservoir(rec, SEED, joins=rows[::-1])


def test_rows_that_are_not_joins_are_ignored():
    live, rows = _grown()
    rec = B.reservoir_carrier(live, SEED, 12)
    mixed = [{"kind": "sleep_bout", "n": 3}, rows[0], {"kind": "unit"}, rows[1]]
    assert B.restore_reservoir(rec, SEED, joins=mixed)[0].fingerprint() == live.fingerprint()


def test_join_rows_alone_rebuild_the_structure_with_carriers_at_rest():
    live, rows = _grown()
    pool = B.reservoir_from_joins(SEED, rows)
    assert pool.n == live.n
    assert pool.params_fingerprint() == live.params_fingerprint()
    assert np.array_equal(pool.signs, live.signs) and np.array_equal(pool.w_in, live.w_in)
    assert pool.count == 0 and not pool._s.any()


def test_a_record_flushed_between_two_joins_restores_and_then_takes_the_later_join():
    """A kill after a join's write-ahead row and before the next record flush (reviewers C, D)."""
    live = B.make_reservoir(SEED)
    _feed(live, 4, 1)
    rows = [_join(live, 1, 41)]
    _feed(live, 3, 2)
    rec = json.loads(json.dumps(B.reservoir_carrier(live, SEED, 7)))  # the last flush, at N + 1
    rows.append(_join(live, -1, 42))  # journaled and applied, then the process dies
    pool, ticks = B.restore_reservoir(rec, SEED, joins=rows)
    assert ticks == 7 and pool.n == live.n == rp.N + 2
    assert pool.fingerprint() == live.fingerprint()


def test_a_pool_affecting_row_the_replay_does_not_apply_is_refused_by_name():
    live, rows = _grown()
    rec = B.reservoir_carrier(live, SEED, 12)
    leave = {"kind": "leave", "unit_id": 41}
    with pytest.raises(ValueError, match="REFUSED: a 'leave' row"):
        B.restore_reservoir(rec, SEED, joins=[*rows, leave])
    with pytest.raises(ValueError, match="REFUSED: a 'leave' row"):
        B.reservoir_from_joins(SEED, [rows[0], leave])
