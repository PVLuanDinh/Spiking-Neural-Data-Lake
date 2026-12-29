"""The ONE reservoir record v4 (decided by reviewers C and D, 2026-12-05 10:20Z; defined here once,
cited by Phase B and the autapse-delay branches): `models`, `structure_watermark` and `in_flight`
are all required; v3 reads as watermark-by-size and empty rings except after a leave row of its
pool; v2 reads as before. Design: docs/handoff/RESERVOIR-RECORD-V4-1205.md. Written red first."""

import json

import numpy as np
import pytest

from snn_data_lake.engine import brain as B
from snn_data_lake.reservoir import recurrent_pool as rp

SEED = 0
TAG = "brain.reservoir"


def _join(pool, sign, join_seed):
    encoder_row = rp.w_in(B.reservoir_recording_seed(SEED), pool.n + 1)[pool.n]
    row = pool.draw_join(sign, join_seed, encoder_row, coin=True)
    row = dict(row, unit_id=join_seed, pool=TAG, params=pool.apply_join(row, dry=True))
    pool.apply_join(row)
    return json.loads(json.dumps({"kind": "join", **row}))


def _leave(pool, unit):
    row = pool.plan_leave(unit)
    row = dict(row, unit_id=unit, pool=TAG, params=pool.apply_leave(row, dry=True))
    pool.apply_leave(row)
    return json.loads(json.dumps({"kind": "leave", **row}))


def _v4(**over):
    rec = {"schema": B.RESERVOIR_SCHEMA_V4, "models": {"kind": "pure_lif"}}
    rec.update(structure_watermark=0, in_flight=[])
    rec.update(over)
    return rec


# ---- the member rules ----------------------------------------------------------------------------


def test_a_v4_record_with_every_member_and_empty_rings_is_read():
    plan = B.reservoir_record_plan(_v4(structure_watermark=2), [], pool_tag=TAG)
    assert plan == {"until_rows": 2, "in_flight": []}


@pytest.mark.parametrize("member", B.RESERVOIR_V4_MEMBERS)
def test_a_v4_record_missing_any_member_is_refused_by_name(member):
    rec = _v4()
    del rec[member]
    with pytest.raises(ValueError, match=f"REFUSED: a v4 reservoir record without {member!r}"):
        B.reservoir_record_plan(rec, [], pool_tag=TAG)


@pytest.mark.parametrize("bad", [-1, 1.0, True, "2", None])
def test_a_v4_watermark_that_is_not_a_count_is_refused(bad):
    with pytest.raises(ValueError, match="REFUSED: v4 structure_watermark"):
        B.reservoir_record_plan(_v4(structure_watermark=bad), [], pool_tag=TAG)


@pytest.mark.parametrize("bad", [None, {}, "[]", 0])
def test_a_v4_in_flight_that_is_not_a_list_is_refused(bad):
    with pytest.raises(ValueError, match="REFUSED: v4 in_flight"):
        B.reservoir_record_plan(_v4(in_flight=bad), [], pool_tag=TAG)


def test_charge_in_flight_is_placed_on_a_build_with_delay_rings():
    """DATED 2026-12-05 (Phase B PR 33, after PR 38 met it): this build has autapse delay-2/3 rings,
    so a well-formed non-empty member is placed (the rings come from kernel_hex and the restored
    in_flight() is compared with it, check_restored_in_flight). The refusal this test held
    ("refused until its content format is built") belonged to builds without rings."""
    plan = B.reservoir_record_plan(_v4(in_flight=[[1, 5, 2]]), [], pool_tag=TAG)
    assert plan["in_flight"] == [[1, 5, 2]]


def test_a_v3_record_reads_as_watermark_by_size_and_empty_rings():
    rec = {"schema": B.RESERVOIR_SCHEMA_V3, "models": {"kind": "pure_lif"}, "fired": [False] * 9}
    assert B.reservoir_record_plan(rec, [], pool_tag=TAG) == {"until_n": 9, "in_flight": []}


def test_a_v3_record_on_a_home_with_a_leave_row_of_its_pool_is_refused():
    pool = B.make_reservoir(SEED)
    rows = [_join(pool, +1, 1), _join(pool, +1, 2)]
    rows.append(_leave(pool, rp.N))  # the first joined unit leaves
    rec = {"schema": B.RESERVOIR_SCHEMA_V3, "models": {}, "fired": [False] * pool.n}
    with pytest.raises(ValueError, match="REFUSED: a v3 reservoir record .* leave row"):
        B.reservoir_record_plan(rec, rows, pool_tag=TAG)
    other = [dict(r, pool="other.pool") for r in rows]  # another pool's leave does not count
    assert B.reservoir_record_plan(rec, other, pool_tag=TAG)["until_n"] == pool.n


def test_a_v2_record_reads_as_before():
    rec = {"schema": B.RESERVOIR_SCHEMA, "fired": [False] * 7}
    assert B.reservoir_record_plan(rec, [], pool_tag=TAG) == {"until_n": 7, "in_flight": []}


def test_an_unknown_schema_is_refused():
    with pytest.raises(ValueError, match="REFUSED: reservoir record schema"):
        B.reservoir_record_plan({"schema": "d14.reservoir.v5"}, [], pool_tag=TAG)


# ---- the watermark replay ------------------------------------------------------------------------


def test_the_watermark_places_a_leave_and_returns_the_later_rows():
    live = B.make_reservoir(SEED)
    rows = [_join(live, +1, 1), _join(live, -1, 2)]
    rows.append(_leave(live, rp.N))
    rows.append(_join(live, +1, 3))
    fresh = B.make_reservoir(SEED)
    rest = fresh.replay_structure(rows, pool_tag=TAG, until_rows=3)
    assert [r["kind"] for r in rest] == ["join"] and rest[0]["unit_id"] == 3
    fresh.replay_structure(rest, pool_tag=TAG)
    assert fresh.params_fingerprint() == live.params_fingerprint()


def test_a_watermark_past_the_journal_is_refused():
    live = B.make_reservoir(SEED)
    rows = [_join(live, +1, 1)]
    with pytest.raises(ValueError, match="REFUSED: the record's structure watermark 2"):
        B.make_reservoir(SEED).replay_structure(rows, pool_tag=TAG, until_rows=2)


def test_until_rows_and_until_n_together_are_refused():
    with pytest.raises(ValueError, match="REFUSED: one of until_n or until_rows"):
        B.make_reservoir(SEED).replay_structure([], pool_tag=TAG, until_n=256, until_rows=0)


def test_the_watermark_counts_only_this_pools_structure_rows():
    live = B.make_reservoir(SEED)
    mine = _join(live, +1, 1)
    noise = [{"kind": "turn"}, dict(mine, pool="other.pool")]
    fresh = B.make_reservoir(SEED)
    assert fresh.replay_structure([*noise, mine], pool_tag=TAG, until_rows=1) == []
    assert fresh.n == live.n
    np.testing.assert_array_equal(fresh.w_in, live.w_in)


# ---- the 10:32Z fold (reviewers C and D) ---------------------------------------------------


def _feed(pool, count, rng_seed):
    for x in np.random.default_rng(rng_seed).uniform(0, 1, (count, rp.N_IN)):
        pool.percept(x)


def _grown():
    pool = B.make_reservoir(SEED)
    _feed(pool, 4, 1)
    rows = [_join(pool, 1, 41)]
    _feed(pool, 3, 2)
    rows.append(_join(pool, -1, 42))
    _feed(pool, 5, 3)
    return pool, rows


def test_the_watermark_row_kinds_are_declared_once_with_the_committed_swap():
    assert rp.WATERMARK_ROW_KINDS == ("join", "leave", "reservoir_encoder_swap_commit")


@pytest.mark.parametrize("kind", ["reservoir_encoder_swap", "reservoir_encoder_swap_commit"])
def test_swap_rows_are_refused_by_name_at_replay_until_built(kind):
    with pytest.raises(ValueError, match=f"REFUSED: a {kind!r} row changes the pool"):
        B.make_reservoir(SEED).replay_structure([{"kind": kind, "pool": TAG}], pool_tag=TAG)


@pytest.mark.parametrize(
    "ring",
    [
        [[1, 5]],  # not a triple
        [[1, 5, 4]],  # delay outside 2-3
        [[2, 5, 2]],  # offset past delay - 1
        [[0, 5, 3]],  # offset below 1
        [[1, 5, 2], [1, 3, 2]],  # not sorted
        [[1, 5, 2], [1, 5, 2]],  # not unique
        [[1, 5.0, 2]],  # not an int
        [[1, True, 2]],  # a bool is not an int
        [[1, -1, 2]],  # negative unit
    ],
)
def test_a_malformed_in_flight_entry_is_refused(ring):
    with pytest.raises(ValueError, match="REFUSED: v4 in_flight entry"):
        B.reservoir_record_plan(_v4(in_flight=ring), [], pool_tag=TAG)


def test_a_record_saved_at_another_partition_count_is_refused_by_name():
    live, rows = _grown()
    rec = json.loads(json.dumps(B.reservoir_carrier(live, SEED, 12)))
    rec["host"][1] = live.p_parts + 1
    with pytest.raises(ValueError, match="REFUSED: reservoir record saved at P="):
        B.restore_reservoir(rec, SEED, joins=rows, pool_tag=TAG)


def test_after_replay_the_pool_size_must_equal_the_record_size_by_name():
    live, rows = _grown()
    rec = json.loads(json.dumps(B.reservoir_carrier(live, SEED, 12)))
    with pytest.raises(ValueError, match=r"REFUSED: the replayed pool has \d+ units, the record"):
        B.restore_reservoir(rec, SEED, joins=rows[:1], pool_tag=TAG)


def test_altered_first_rows_with_a_count_that_still_fits_are_refused_by_the_binding():
    """The watermark is a count; prefix identity rests on the binding's params comparison."""
    live, rows = _grown()
    rec = json.loads(json.dumps(B.reservoir_carrier(live, SEED, 12)))
    other = B.make_reservoir(SEED)
    forged = [_join(other, -1, 77), _join(other, -1, 42)]  # same count, other first row
    with pytest.raises(ValueError, match="REFUSED: reservoir record bound to another"):
        B.restore_reservoir(rec, SEED, joins=forged, pool_tag=TAG)


def test_restored_ring_charge_must_equal_the_records_member():
    pool = B.make_reservoir(SEED)
    B.check_restored_in_flight(pool, [])  # every delay is 1: nothing in flight, as recorded
    with pytest.raises(ValueError, match="REFUSED: the restored pool's in_flight"):
        B.check_restored_in_flight(pool, [[1, 5, 2]])


class _RingPool:
    """Stands in for Phase B's pool until both are on one branch: in_flight() is None for empty
    rings and an int64 array of [offset, pre, delay] rows otherwise (PR 33 fe2d6ffa)."""

    def __init__(self, rows):
        self._rows = rows

    def in_flight(self):
        return None if self._rows is None else np.asarray(self._rows, dtype=np.int64)


def test_phase_b_ring_forms_are_normalised_before_the_comparison():
    B.check_restored_in_flight(_RingPool(None), [])
    B.check_restored_in_flight(_RingPool([[1, 5, 2], [2, 7, 3]]), [[1, 5, 2], [2, 7, 3]])
    with pytest.raises(ValueError, match="REFUSED: the restored pool's in_flight"):
        B.check_restored_in_flight(_RingPool([[1, 5, 2]]), [[1, 6, 2]])
