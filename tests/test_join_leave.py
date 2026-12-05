"""T117a r3 point 2 (docs/handoff/JOIN-CALLER-DESIGN-1205.md, DECIDED): a joined unit can leave.

The join row journals the prior source of every entry it re-points; a leave row restores them
(following the chain when a later join re-pointed the same entry) and masks the unit's own row and
encoder row. N never shrinks, no ledger row is deleted. Build fixtures only."""

import copy

import numpy as np
import pytest

import snn_data_lake.reservoir.recurrent_pool as rp
from snn_data_lake.growth.feed_readout import join_fed_unit, leave_joined_unit, rebuild_joined_pool
from snn_data_lake.growth.grown_code import GrownUnit
from snn_data_lake.growth.growth_loop import BudgetValues, Ledger, make_admission
from snn_data_lake.reservoir.recurrent_pool import KernelLsmPool

TUNED = {"k": 8, "w": 0.25, "lambda": 0.9, "g": 4, "T_in": 1}
VALUES = BudgetValues(first=52, beta=1.5, k_max=3)
ADMISSION = make_admission(
    site=(0.5 / 14, 1.5 / 4), centre_um=(0.0, 0.0), density_per_mm2=2.7e4, seed=9000
)


def _born():
    _, pre, w = rp._lsm_draw(rp.realization_seed("lsm", rp.DEV_SEED), rp.N, TUNED["k"], TUNED["w"])
    return KernelLsmPool(pre, w, TUNED, w_in=rp.w_in(rp.DEV_SEED), window=0)


def _row(pool):
    return rp.w_in(rp.DEV_SEED, pool.n + 1)[pool.n]


def _admitted(tmp_path, ids=(40, 41, 42)):
    ledger = Ledger(tmp_path / "lake.bin", VALUES)
    batch = tuple(
        GrownUnit(uid, (0.0,) * 52, 1.0, 12, -1 if i == len(ids) - 1 else 1, (0.0,))
        for i, uid in enumerate(ids)
    )
    labels, _ = ADMISSION(batch, "p", 0, resolve_problem=lambda p: True, known_unit=lambda u: False)
    ledger.record_units(batch, labels, "p", 0)
    return ledger, batch


def _feed(rows, batch):
    magnitude = np.abs(np.random.default_rng(5).standard_normal((rows, len(batch))))
    return magnitude * np.array([u.sign for u in sorted(batch, key=lambda u: u.unit_id)])


def _restored_to_born(pool, born):
    """The earlier pool, restored: every born row bit for bit, every joined unit masked (no entry
    points at it, its own row and encoder row are zero), so the born units run as before."""
    n = born.n
    assert np.array_equal(pool.pre[:n], born.pre) and np.array_equal(pool.w[:n], born.w)
    assert np.array_equal(pool.w_in[:n], born.w_in)
    assert not np.any(pool.pre[:n] >= n) and not np.any(pool.w[n:]) and not np.any(pool.w_in[n:])
    for x in rp.random_percepts(9900, 6):
        np.testing.assert_array_equal(pool.percept(x)[:n], born.percept(x))


def test_join_row_journals_prior_sources_and_a_version():
    pool = _born()
    before = pool.pre.copy()
    record = pool.join(1, 9901, _row(pool))
    assert record["schema"] == rp.JOIN_SCHEMA
    assert len(record["prior"]) == len(record["retargeted"]) > 0  # non-vacuous
    assert record["prior"] == [int(before[i, c]) for i, c in record["retargeted"]]


def test_join_then_leave_restores_the_earlier_pool():
    born, pool = _born(), _born()
    pool.join(1, 9901, _row(pool))
    assert np.any(pool.pre == rp.N)  # the join re-pointed something
    leave = pool.plan_leave(rp.N)
    pool.apply_leave(leave)
    assert pool.n == rp.N + 1  # N never shrinks
    _restored_to_born(pool, born)


def test_leave_follows_the_chain_in_either_order():
    """A later join can re-point an entry the earlier joined unit took; leaving restores the
    original source whichever unit leaves first."""
    seed = next(
        s
        for s in range(9900, 10000)
        if (lambda p: (p.join(1, 9901, _row(p)), p.join(1, s, _row(p)))[1])(_born())["prior"].count(
            rp.N
        )
    )
    for order in ((rp.N, rp.N + 1), (rp.N + 1, rp.N)):
        born, pool = _born(), _born()
        pool.join(1, 9901, _row(pool))
        pool.join(1, seed, _row(pool))
        for unit in order:
            pool.apply_leave(pool.plan_leave(unit))
        _restored_to_born(pool, born)


def test_leave_refusals_write_nothing():
    pool = _born()
    with pytest.raises(ValueError, match="REFUSED"):  # a born unit never joined
        pool.plan_leave(0)
    pool.join(1, 9901, _row(pool))
    leave = pool.plan_leave(rp.N)
    forged = dict(leave, restored=[[0, 0, 1]])
    before = copy.deepcopy(pool.params())
    with pytest.raises(ValueError, match="REFUSED"):  # not the plan the pool's history makes
        pool.apply_leave(forged)
    with pytest.raises(ValueError, match="REFUSED"):  # made for another N
        pool.apply_leave(dict(leave, n=rp.N + 5))
    assert all(np.array_equal(before[k], v) for k, v in pool.params().items())
    pool.apply_leave(leave)
    with pytest.raises(ValueError, match="REFUSED"):  # a unit leaves once
        pool.plan_leave(rp.N)


def test_leave_is_journaled_write_ahead_and_rebuilt_on_restart(tmp_path):
    ledger, batch = _admitted(tmp_path)
    live, w = _born(), _feed(rp.N, batch)
    w, rest, _ = join_fed_unit(live, w, batch, 40, _row(live), ledger, pool_tag="t")
    w, rest, _ = join_fed_unit(live, w, rest, 42, _row(live), ledger, pool_tag="t")
    leave_joined_unit(live, 40, ledger, pool_tag="t")
    kinds = [r["kind"] for r in ledger.events() if r["kind"] in ("join", "leave")]
    assert kinds == ["join", "join", "leave"]
    assert any(r["unit_id"] == 40 for r in ledger.units())  # its birth row stays
    pool, feed, _ = rebuild_joined_pool(_born(), _feed(rp.N, batch), batch, ledger, pool_tag="t")
    assert pool.n == live.n == rp.N + 2
    assert pool.params_fingerprint() == live.params_fingerprint()
    assert np.array_equal(pool.w_in, live.w_in) and np.array_equal(feed, w)
    with pytest.raises(ValueError, match="REFUSED"):  # a unit that never joined cannot leave
        leave_joined_unit(live, 41, ledger, pool_tag="t")


def test_join_row_stores_a_digest_of_the_retired_feed_column(tmp_path):
    """D round 1 point 3: the immortal ledger keeps a crc32 of the column, not the column."""
    ledger, batch = _admitted(tmp_path)
    pool, w = _born(), _feed(rp.N, batch)
    join_fed_unit(pool, w, batch, 41, _row(pool), ledger, pool_tag="t")
    (row,) = [r for r in ledger.events() if r["kind"] == "join"]
    assert "retired_feed" not in row and type(row["retired_feed_crc"]) is int


def test_join_and_leave_rows_carry_a_pool_tag_and_rebuild_reads_only_theirs(tmp_path):
    """PR 34 review point 1: rows are immortal, so each names the pool it grew."""
    ledger, batch = _admitted(tmp_path)
    live, w = _born(), _feed(rp.N, batch)
    w, rest, _ = join_fed_unit(live, w, batch, 40, _row(live), ledger, pool_tag="brain.reservoir")
    leave_joined_unit(live, 40, ledger, pool_tag="brain.reservoir")
    rows = [r for r in ledger.events() if r["kind"] in ("join", "leave")]
    assert [r["pool"] for r in rows] == ["brain.reservoir"] * 2
    other, _, _ = rebuild_joined_pool(_born(), _feed(rp.N, batch), batch, ledger, pool_tag="other")
    assert other.n == rp.N  # another pool's rows are not this pool's
    with pytest.raises(TypeError):  # no untagged row can be written
        join_fed_unit(_born(), _feed(rp.N, batch), batch, 41, _row(live), ledger)


def test_join_row_digest_covers_the_unit_sign_and_encoder_row(tmp_path):
    """PR 34 review point 2: apply_join's params check covers the wiring only; unit_crc covers
    the joined unit's sign and encoder row, and a rebuild refuses a row that breaks it."""
    ledger, batch = _admitted(tmp_path)
    live, w = _born(), _feed(rp.N, batch)
    join_fed_unit(live, w, batch, 41, _row(live), ledger, pool_tag="t")
    (row,) = [r for r in ledger.events() if r["kind"] == "join"]
    assert row["unit_crc"] == rp.unit_crc(row["sign"], row["encoder_row"])
    pool = _born()
    with pytest.raises(ValueError, match="REFUSED"):
        pool.apply_join(dict(row, encoder_row=[x * 2 for x in row["encoder_row"]]))
    assert pool.n == rp.N
