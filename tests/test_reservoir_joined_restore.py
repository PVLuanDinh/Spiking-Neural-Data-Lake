"""A grown (joined) reservoir restores from its record plus its journaled join rows (P4b: a
restart is not amnesia). Design: docs/handoff/RESERVOIR-JOINED-RESTORE-1205.md.
Written red first."""

import json

import numpy as np
import pytest

from snn_data_lake.engine import brain as B
from snn_data_lake.reservoir import recurrent_pool as rp

SEED = 0
TAG = "brain.reservoir"


def _feed(pool, count, rng_seed):
    for x in np.random.default_rng(rng_seed).uniform(0, 1, (count, rp.N_IN)):
        pool.percept(x)


def _join(pool, sign, join_seed):
    """One join as the live seam journals it (feed_readout.join_fed_unit): drawn, dry-applied for
    its params, journaled, then applied. Returns the journaled row, JSON round-tripped like a lake
    row."""
    encoder_row = rp.w_in(B.reservoir_recording_seed(SEED), pool.n + 1)[pool.n]
    row = pool.draw_join(sign, join_seed, encoder_row)
    row = dict(row, unit_id=join_seed, pool=TAG, params=pool.apply_join(row, dry=True))
    pool.apply_join(row)
    return json.loads(json.dumps({"kind": "join", **row}))


def _leave(pool, unit):
    """One leave as feed_readout.leave_joined_unit journals it: planned, dry-applied, applied."""
    row = pool.plan_leave(unit)
    row = dict(row, unit_id=unit, pool=TAG, params=pool.apply_leave(row, dry=True))
    pool.apply_leave(row)
    return json.loads(json.dumps({"kind": "leave", **row}))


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
    pool, ticks = B.restore_reservoir(rec, SEED, joins=rows, pool_tag=TAG)
    assert ticks == 12 and pool.n == live.n == rp.N + 2
    assert pool.fingerprint() == live.fingerprint()
    assert np.array_equal(pool.signs, live.signs) and np.array_equal(pool.w_in, live.w_in)
    # and it continues as the live pool does
    _feed(pool, 4, 9)
    _feed(live, 4, 9)
    assert pool.fingerprint() == live.fingerprint()


def test_without_its_join_rows_a_joined_record_is_still_refused():
    """Dated 2026-12-15 (merge of origin/main bd479a81a, PR 79): a record now carries its pool's
    join rows, so the record alone restores; stripped of them (and with no journal rows) it is
    still refused."""
    live, _ = _grown()
    rec = B.reservoir_carrier(live, SEED, 12)
    assert B.restore_reservoir(rec, SEED)[0].fingerprint() == live.fingerprint()
    rec.pop("joins")
    with pytest.raises(ValueError, match="REFUSED"):
        B.restore_reservoir(rec, SEED)


def test_a_join_row_without_params_is_refused():
    live, rows = _grown()
    rec = B.reservoir_carrier(live, SEED, 12)
    rows[1].pop("params")
    with pytest.raises(ValueError, match="REFUSED.*params"):
        B.restore_reservoir(rec, SEED, joins=rows, pool_tag=TAG)


def test_join_rows_out_of_lake_order_are_refused():
    live, rows = _grown()
    rec = B.reservoir_carrier(live, SEED, 12)
    with pytest.raises(ValueError, match="REFUSED"):
        B.restore_reservoir(rec, SEED, joins=rows[::-1], pool_tag=TAG)


def test_rows_that_are_not_joins_are_ignored():
    live, rows = _grown()
    rec = B.reservoir_carrier(live, SEED, 12)
    mixed = [{"kind": "sleep_bout", "n": 3}, rows[0], {"kind": "unit"}, rows[1]]
    assert (
        B.restore_reservoir(rec, SEED, joins=mixed, pool_tag=TAG)[0].fingerprint()
        == live.fingerprint()
    )


def test_join_rows_alone_rebuild_the_structure_with_carriers_at_rest():
    live, rows = _grown()
    pool = B.reservoir_from_joins(SEED, rows, pool_tag=TAG)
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
    pool, ticks = B.restore_reservoir(rec, SEED, joins=rows, pool_tag=TAG)
    assert ticks == 7 and pool.n == live.n == rp.N + 2
    assert pool.fingerprint() == live.fingerprint()


def test_join_and_leave_rows_alone_rebuild_the_structure_in_lake_order():
    live, rows = _grown()
    rows.append(_leave(live, rp.N))  # the first joined unit leaves
    _feed(live, 2, 4)
    rows.append(_join(live, 1, 43))
    pool = B.reservoir_from_joins(SEED, rows, pool_tag=TAG)
    assert pool.n == live.n == rp.N + 3
    assert pool.params_fingerprint() == live.params_fingerprint()
    assert np.array_equal(pool.w_in, live.w_in)


def test_a_leave_row_with_a_record_but_no_watermark_is_refused_by_name():
    live, rows = _grown()
    rec = B.reservoir_carrier(live, SEED, 12)
    rows.append(_leave(live, rp.N))
    # the record's own schema names the reason (agreed with Phase B, Dec 5): a v3 record (models,
    # no watermark) is refused by reservoir_record_plan before any replay; a v2 record is read by
    # size and the replay refuses the leave
    want = {
        B.RESERVOIR_SCHEMA_V3: "REFUSED: a v3 reservoir record on a home whose journal holds",
    }.get(rec["schema"], "REFUSED: a 'leave' row needs the record's structure")
    with pytest.raises(ValueError, match=want):
        B.restore_reservoir(rec, SEED, joins=rows, pool_tag=TAG)


def test_an_untagged_structure_row_is_refused_by_name_and_other_pools_are_passed_over():
    live, rows = _grown()
    rec = B.reservoir_carrier(live, SEED, 12)
    untagged = {k: v for k, v in rows[0].items() if k != "pool"}
    with pytest.raises(ValueError, match="REFUSED: a 'join' row with no pool tag"):
        B.restore_reservoir(rec, SEED, joins=[untagged, rows[1]], pool_tag=TAG)
    other = dict(rows[0], pool="posed.door")
    pool, _ = B.restore_reservoir(rec, SEED, joins=[other, *rows], pool_tag=TAG)
    assert pool.fingerprint() == live.fingerprint()
    with pytest.raises(ValueError, match="REFUSED: join rows given without"):
        B.restore_reservoir(rec, SEED, joins=rows)


def test_an_encoder_swap_row_is_refused_by_name_until_its_replay_is_built():
    """Reviewer C on PR 38: a structure kind the replay does not apply is never skipped."""
    live, rows = _grown()
    swap = {"kind": "reservoir_encoder_swap", "swap": "fresh", "n0": rp.N, "n": live.n}
    with pytest.raises(ValueError, match="REFUSED: a 'reservoir_encoder_swap' row"):
        B.reservoir_from_joins(SEED, [*rows, swap], pool_tag=TAG)
