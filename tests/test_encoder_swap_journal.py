"""Encoder swap journal reds (encoder-swap note r2); 9900-block fixtures, no claim."""

import numpy as np
import pytest

import snn_data_lake.reservoir.recurrent_pool as rp
from snn_data_lake.growth.feed_readout import join_fed_unit, journal_swap, rebuild_joined_pool
from tests.test_feed_readout import _admitted, _born_pool, _feed, _row


def _block(pool, value=0.02):
    return np.full((rp.born_units(pool), 64), value) + np.arange(64) * 1e-4


def _crc(pool):
    return rp._crc_arrays({"w_in": pool.w_in})


def test_swap_joined_refuses_a_rewrite_of_a_joined_row(tmp_path):
    """R-SWAP-JOINED: after one join, a full swap that changes row n0 is refused, naming it."""
    ledger, batch = _admitted(tmp_path)
    pool = _born_pool()
    join_fed_unit(pool, _feed(rp.N, batch), batch, 41, _row(pool), ledger)
    full = pool.w_in.copy()
    full[rp.N] += 1.0
    with pytest.raises(ValueError, match=f"joined row {rp.N}"):
        pool.replace_encoder(full)
    kept = pool.w_in[rp.N].copy()
    pool.replace_encoder(_block(pool))  # the born-row block keeps the joined row
    assert np.array_equal(pool.w_in[rp.N], kept) and np.all(pool.w_in[: rp.N] == _block(pool))


def test_swap_replay_rebuilds_the_swapped_encoder_in_a_fresh_pool(tmp_path):
    """R-SWAP-REPLAY: block swap then join, journaled; a fresh pool replays both in lake order."""
    ledger, batch = _admitted(tmp_path)
    live, w = _born_pool(), _feed(rp.N, batch)
    journal_swap(live, ledger, "block", block=_block(live), sleep_id=1, pool_tag="t")
    join_fed_unit(live, w, batch, 41, _row(live), ledger)
    fresh, _, _ = rebuild_joined_pool(_born_pool(), w, batch, ledger)
    assert fresh.n == live.n and _crc(fresh) == _crc(live)
    assert fresh.params_fingerprint() == live.params_fingerprint()


def test_swap_order_is_lake_order(tmp_path):
    """R-SWAP-ORDER: swap-then-join and join-then-swap replay to the matrices their order says."""
    (tmp_path / "a").mkdir()
    (tmp_path / "b").mkdir()
    a_ledger, batch = _admitted(tmp_path / "a")
    b_ledger, _ = _admitted(tmp_path / "b")
    w = _feed(rp.N, batch)
    a, b = _born_pool(), _born_pool()
    journal_swap(a, a_ledger, "fresh", recording_seed=9901, sleep_id=1, pool_tag="t")
    join_fed_unit(a, w, batch, 41, _row(a), a_ledger)
    join_fed_unit(b, w, batch, 41, _row(b), b_ledger)
    journal_swap(b, b_ledger, "fresh", recording_seed=9901, sleep_id=1, pool_tag="t")
    ra, _, _ = rebuild_joined_pool(_born_pool(), w, batch, a_ledger)
    rb, _, _ = rebuild_joined_pool(_born_pool(), w, batch, b_ledger)
    assert _crc(ra) == _crc(a) and _crc(rb) == _crc(b)
    assert np.array_equal(a.w_in[: rp.N], b.w_in[: rp.N])  # n0 fixed, the fresh draw is the same
    kinds = [r["kind"] for r in a_ledger.events()]
    assert kinds.index(rp.SWAP_ROW) < kinds.index("join")


def test_swap_unjournaled_write_failure_leaves_the_encoder_unswapped(tmp_path, monkeypatch):
    """R-SWAP-UNJOURNALED: a failed journal write must leave w_in exactly as it was."""
    ledger, _ = _admitted(tmp_path)
    pool = _born_pool()
    before = _crc(pool)

    def boom(row):
        raise OSError("planted journal write failure")

    monkeypatch.setattr(ledger, "record_event", boom)
    with pytest.raises(OSError, match="planted"):
        journal_swap(pool, ledger, "block", block=_block(pool), sleep_id=1, pool_tag="t")
    assert _crc(pool) == before


def test_swap_cadence_refuses_a_second_swap_in_one_sleep(tmp_path):
    """R-SWAP-CADENCE, plus the sleep and tag preconditions."""
    ledger, _ = _admitted(tmp_path)
    pool = _born_pool()
    journal_swap(pool, ledger, "fresh", recording_seed=9901, sleep_id=7, pool_tag="t")
    with pytest.raises(ValueError, match="already swapped"):
        journal_swap(pool, ledger, "fresh", recording_seed=9902, sleep_id=7, pool_tag="t")
    with pytest.raises(ValueError, match="inside a sleep"):
        journal_swap(pool, ledger, "fresh", recording_seed=9902, sleep_id=None, pool_tag="t")
    with pytest.raises(ValueError, match="pool's tag"):
        journal_swap(pool, ledger, "fresh", recording_seed=9902, sleep_id=8, pool_tag="")


def test_swap_block_is_stored_once_and_tamper_is_refused(tmp_path):
    """The block lives in the lake by sha256 (written once); a tampered block row is refused."""
    ledger, batch = _admitted(tmp_path)
    pool = _born_pool()
    block = _block(pool)
    journal_swap(pool, ledger, "block", block=block, sleep_id=1, pool_tag="t")
    journal_swap(pool, ledger, "fresh", recording_seed=9901, sleep_id=2, pool_tag="t")
    journal_swap(pool, ledger, "block", block=block, sleep_id=3, pool_tag="t")
    rows = [r for r in ledger.events() if r["kind"] == rp.BLOCK_ROW]
    assert len(rows) == 1 and rows[0]["sha256"] == rp.block_sha256(block)
    bad = dict(rows[0], values=[v + 1e-9 for v in rows[0]["values"]])
    with pytest.raises(ValueError, match="does not hash"):
        rp.block_from_row(bad)


def test_swap_unjournaled_block_is_refused_on_replay(tmp_path):
    """A swap row whose block row is missing cannot replay: refused, never a silent fresh draw."""
    pool = _born_pool()
    row, _ = rp.draw_swap(pool, "block", block=_block(pool), sleep_id=1)
    with pytest.raises(ValueError, match="not journaled"):
        rp.apply_swap(_born_pool(), row, {})


def test_swap_live_home_is_refused(tmp_path, monkeypatch):
    """R-SWAP-LIVE-HOME: the one guard keyed on the live home refuses every swap there today."""
    import snn_data_lake.substrate.home as home

    ledger, _ = _admitted(tmp_path)

    def live(path, live_home=None):
        raise RuntimeError("planted: this path is the live home")

    monkeypatch.setattr(home, "assert_not_live_home", live)
    with pytest.raises(ValueError, match="no encoder swap on the live home"):
        journal_swap(_born_pool(), ledger, "fresh", recording_seed=9901, sleep_id=1, pool_tag="t")


def test_brain_reservoir_refuses_a_direct_swap():
    """A brain's own reservoir takes a swap only through journal_swap."""
    pool = _born_pool()
    pool.swap_requires_journal = True
    with pytest.raises(ValueError, match="goes through journal_swap"):
        pool.replace_encoder(pool.w_in.copy())
