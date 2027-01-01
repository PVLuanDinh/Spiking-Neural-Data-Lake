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
    row = pool.draw_join(sign, join_seed, encoder_row, coin=True)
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


# ---- lens A folds on the PR 79 record path (2026-12-15, H' merge of origin/main bd479a81a) ----


def test_a_record_write_carries_a_whole_leave_history_and_refuses_a_partial_one():
    """brain._recordable_joins. Dated 2026-12-21 (R2 flip owed, lens A HIGH; this test replaces
    test_a_record_write_refuses_a_pool_with_a_leave_by_name): a pool with a leave and its whole
    join and leave history is recorded with its leave rows, and the record alone restores it; a
    partial join history with a leave is still refused at the write (never a joinless record), and
    a record carrying leaves beside journal structure rows is refused at restore (v4 owed)."""
    live, rows = _grown()
    rows.append(_leave(live, rp.N))
    rec = json.loads(json.dumps(B.reservoir_carrier(live, SEED, 12)))
    assert [r["unit"] for r in rec["leaves"]] == [rp.N]
    pool, _ = B.restore_reservoir(rec, SEED)
    assert pool.fingerprint() == live.fingerprint() and pool._left == {rp.N}
    with pytest.raises(ValueError, match="REFUSED: a record carrying leave rows beside journal"):
        B.restore_reservoir(rec, SEED, joins=rows, pool_tag=TAG)
    live.joins = live.joins[1:]  # a partial history (as a batched replay leaves it)
    with pytest.raises(ValueError, match="REFUSED: a reservoir with a leave whose join or leave"):
        B.reservoir_carrier(live, SEED, 12)


def _journal_case():
    """A record that carries its join rows beside journal rows that rebuild the structure."""
    live, rows = _grown()
    rec = json.loads(json.dumps(B.reservoir_carrier(live, SEED, 12)))
    assert len(rec["joins"]) == len(rows) == 2
    return live, rows, rec


def test_on_the_journal_path_the_record_rows_become_the_pool_history_only_when_exact():
    """brain._check_record_joins (lens A fold): control first, then a forged `retargeted` (a drawn
    key the old (n, sign, seed, params) prefix check never read) and a dropped join (the old check
    took any prefix) are each refused by name, nothing installed."""
    live, rows, rec = _journal_case()
    pool, _ = B.restore_reservoir(rec, SEED, joins=rows, pool_tag=TAG)
    assert pool.fingerprint() == live.fingerprint() and pool.joins == rec["joins"]

    forged = json.loads(json.dumps(rec))
    forged["joins"][1]["retargeted"] = [*forged["joins"][1]["retargeted"], [0, 0]]
    want = r"disagrees with the record's join row \(\['retargeted'\]"
    with pytest.raises(ValueError, match=want):
        B.restore_reservoir(forged, SEED, joins=rows, pool_tag=TAG)

    # 2026-12-15 lens A re-check fold: the row's identity keys too (a forged unit_id was adopted)
    for key, value in (
        ("pre_row", [0] * len(rows[0]["pre_row"])),
        ("repoint", "planted"),
        ("unit_id", 999),
        ("schema", "x"),
    ):
        forged = json.loads(json.dumps(rec))
        forged["joins"][0][key] = value
        want = rf"disagrees with the record's join row \(\['{key}'\]"
        with pytest.raises(ValueError, match=want):
            B.restore_reservoir(forged, SEED, joins=rows, pool_tag=TAG)

    dropped = json.loads(json.dumps(rec))
    dropped["joins"] = dropped["joins"][:1]
    with pytest.raises(ValueError, match="holds 2 join rows of pool .* up to the record point"):
        B.restore_reservoir(dropped, SEED, joins=rows, pool_tag=TAG)


def test_a_join_after_the_record_point_is_not_counted_against_the_record():
    """The exact length is the journal's join rows UP TO the record point: a later join row (a kill
    before the next flush) is replayed after the record and is not one of the record's rows."""
    live = B.make_reservoir(SEED)
    _feed(live, 4, 1)
    rows = [_join(live, 1, 41)]
    _feed(live, 3, 2)
    rec = json.loads(json.dumps(B.reservoir_carrier(live, SEED, 7)))
    rows.append(_join(live, -1, 42))
    assert len(rec["joins"]) == 1
    pool, _ = B.restore_reservoir(rec, SEED, joins=rows, pool_tag=TAG)
    assert pool.fingerprint() == live.fingerprint()
    extra = json.loads(json.dumps(rec))
    extra["joins"] = [*extra["joins"], rows[1]]  # the later row claimed by the record
    with pytest.raises(ValueError, match="REFUSED"):
        B.restore_reservoir(extra, SEED, joins=rows, pool_tag=TAG)


def _coin_off_join(pool, sign, join_seed):
    """A join as the live caller draws it (join_in_transaction, coin off): the row carries
    feed_readout's REPOINT_RULE."""
    from snn_data_lake.growth.feed_readout import REPOINT_RULE

    encoder_row = rp.w_in(B.reservoir_recording_seed(SEED), pool.n + 1)[pool.n]
    row = pool.draw_join(sign, join_seed, encoder_row, coin=False)
    row = dict(row, unit_id=join_seed, pool=TAG, repoint=REPOINT_RULE)
    row["params"] = pool.apply_join(row, dry=True)
    pool.apply_join(row)


def test_the_record_redraw_takes_each_rows_own_coin():
    """brain._replay_record_joins (lens A fold): a coin-off row (REPOINT_RULE) restores from the
    record alone; the same row with its marker stripped is redrawn coin-on and refused, and a
    coin-on row with the marker wrongly added is redrawn coin-off and refused."""
    from snn_data_lake.growth.feed_readout import REPOINT_RULE

    live = B.make_reservoir(SEED)
    _feed(live, 4, 1)
    _coin_off_join(live, 1, 41)
    _feed(live, 3, 2)
    rec = json.loads(json.dumps(B.reservoir_carrier(live, SEED, 7)))
    (row,) = rec["joins"]
    assert row["repoint"] == REPOINT_RULE and row["retargeted"] == []
    pool, _ = B.restore_reservoir(rec, SEED)
    assert pool.fingerprint() == live.fingerprint()
    # control: the coin-on draw of the same seed does re-point, so the redraw tells them apart
    assert (
        B.make_reservoir(SEED).draw_join(1, 41, row["encoder_row"], coin=True)["retargeted"] != []
    )

    stripped = json.loads(json.dumps(rec))
    stripped["joins"][0].pop("repoint")
    with pytest.raises(
        ValueError, match="REFUSED: reservoir join row: .*re-pointed entries are not its draw"
    ):
        B.restore_reservoir(stripped, SEED)

    live, _ = _grown()  # coin-on rows
    rec = json.loads(json.dumps(B.reservoir_carrier(live, SEED, 12)))
    assert rec["joins"][0]["retargeted"] != []
    assert B.restore_reservoir(rec, SEED)[0].fingerprint() == live.fingerprint()
    added = json.loads(json.dumps(rec))
    added["joins"][0]["repoint"] = REPOINT_RULE
    with pytest.raises(
        ValueError, match="REFUSED: reservoir join row: .*re-pointed entries are not its draw"
    ):
        B.restore_reservoir(added, SEED)
