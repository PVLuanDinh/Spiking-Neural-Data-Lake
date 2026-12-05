"""Encoder swap journal reds (encoder-swap note r2); 9900-block fixtures, no claim."""

import numpy as np
import pytest

import snn_data_lake.reservoir.recurrent_pool as rp
from snn_data_lake.growth.feed_readout import (
    commit_swap,
    join_fed_unit,
    journal_swap,
    rebuild_joined_pool,
)
from tests.test_feed_readout import _admitted, _born_pool, _feed, _row


def _block(pool, value=0.02):
    return np.full((rp.born_units(pool), 64), value) + np.arange(64) * 1e-4


def _crc(pool):
    return rp._crc_arrays({"w_in": pool.w_in})


def _swap(pool, ledger, swap, **kw):
    """Stage then commit (retention judged kept); returns the staged swap."""
    staged, _ = journal_swap(pool, ledger, swap, **kw)
    commit_swap(pool, ledger, staged, sleep_id=kw["sleep_id"])
    return staged


def test_swap_joined_refuses_a_rewrite_of_a_joined_row(tmp_path):
    """R-SWAP-JOINED: after one join, a full swap that changes row n0 is refused, naming it."""
    ledger, batch = _admitted(tmp_path)
    pool = _born_pool()
    join_fed_unit(pool, _feed(rp.N, batch), batch, 41, _row(pool), ledger, pool_tag="t")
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
    _swap(live, ledger, "block", block=_block(live), sleep_id=1, pool_tag="t")
    join_fed_unit(live, w, batch, 41, _row(live), ledger, pool_tag="t")
    fresh, _, _ = rebuild_joined_pool(_born_pool(), w, batch, ledger, pool_tag="t")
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
    _swap(a, a_ledger, "fresh", recording_seed=9901, sleep_id=1, pool_tag="t")
    join_fed_unit(a, w, batch, 41, _row(a), a_ledger, pool_tag="t")
    join_fed_unit(b, w, batch, 41, _row(b), b_ledger, pool_tag="t")
    _swap(b, b_ledger, "fresh", recording_seed=9901, sleep_id=1, pool_tag="t")
    ra, _, _ = rebuild_joined_pool(_born_pool(), w, batch, a_ledger, pool_tag="t")
    rb, _, _ = rebuild_joined_pool(_born_pool(), w, batch, b_ledger, pool_tag="t")
    assert _crc(ra) == _crc(a) and _crc(rb) == _crc(b)
    assert np.array_equal(a.w_in[: rp.N], b.w_in[: rp.N])  # n0 fixed, the fresh draw is the same
    kinds = [r["kind"] for r in a_ledger.events()]
    assert kinds.index(rp.SWAP_ROW) < kinds.index("join")


def test_swap_unjournaled_write_failure_leaves_the_encoder_unswapped(tmp_path, monkeypatch):
    """R-SWAP-UNJOURNALED: a failed commit write must leave w_in exactly as it was."""
    ledger, _ = _admitted(tmp_path)
    pool = _born_pool()
    before = _crc(pool)

    def boom(row):
        raise OSError("planted journal write failure")

    staged, _ = journal_swap(pool, ledger, "block", block=_block(pool), sleep_id=1, pool_tag="t")
    monkeypatch.setattr(ledger, "record_event", boom)
    with pytest.raises(OSError, match="planted"):
        commit_swap(pool, ledger, staged, sleep_id=1)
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
    """R-SWAP-LIVE-HOME through the REAL guard: the ledger's lake sits inside the live home."""
    import snn_data_lake.substrate.home as home

    ledger, _ = _admitted(tmp_path)
    monkeypatch.setattr(home, "_default_live_home", lambda: str(tmp_path))
    pool = _born_pool()
    with pytest.raises(ValueError, match="no encoder swap on the live home.*contained"):
        journal_swap(pool, ledger, "fresh", recording_seed=9901, sleep_id=1, pool_tag="t")
    assert _crc(pool) == _crc(_born_pool())
    assert not any(r["kind"] == rp.SWAP_ROW for r in ledger.events())


def test_swap_in_memory_ledger_is_refused_by_its_own_name(tmp_path):
    """An in-memory view has no lake: refused as that, not mislabelled as the live home."""
    ledger, _ = _admitted(tmp_path)
    ledger._path = None
    with pytest.raises(ValueError, match="lake-backed ledger"):
        journal_swap(_born_pool(), ledger, "fresh", recording_seed=9901, sleep_id=1, pool_tag="t")


def test_uncommitted_swap_leaves_the_running_pool_and_replay_unswapped(tmp_path):
    """C/D 3: staging changes only the trial copy; without its own commit row the swap never
    replays. A mask commit of the same sleep does not count (the gate is the swap's own row)."""
    ledger, batch = _admitted(tmp_path)
    live, w = _born_pool(), _feed(rp.N, batch)
    born = _crc(_born_pool())
    staged, trial = journal_swap(
        live, ledger, "fresh", recording_seed=9901, sleep_id=1, pool_tag="t"
    )
    assert _crc(live) == born and _crc(trial) != born
    mask = {"kind": "sleep_mask_commit", "sleep_id": 1, "mask_digest": "m", "state_digest": "s"}
    ledger.record_event(mask)
    assert _crc(rebuild_joined_pool(_born_pool(), w, batch, ledger, pool_tag="t")[0]) == born
    other = _born_pool()
    other.replay_structure(ledger.events(), pool_tag="t")
    assert _crc(other) == born
    commit_swap(live, ledger, staged, sleep_id=1)
    assert _crc(live) == _crc(trial)
    assert _crc(rebuild_joined_pool(_born_pool(), w, batch, ledger, pool_tag="t")[0]) == _crc(live)
    with pytest.raises(ValueError, match="already committed"):
        commit_swap(live, ledger, staged, sleep_id=1)


def test_a_swap_after_a_rolled_back_one_commits_and_replays(tmp_path):
    """C/D red: sleep 1's swap is dropped (retention failed); sleep 2's swap draws from the running
    encoder, commits, and a restart replays to the same pool (no boot refusal)."""
    ledger, batch = _admitted(tmp_path)
    live, w = _born_pool(), _feed(rp.N, batch)
    journal_swap(live, ledger, "fresh", recording_seed=9901, sleep_id=1, pool_tag="t")  # dropped
    _swap(live, ledger, "fresh", recording_seed=9902, sleep_id=2, pool_tag="t")
    fresh, _, _ = rebuild_joined_pool(_born_pool(), w, batch, ledger, pool_tag="t")
    assert _crc(fresh) == _crc(live) != _crc(_born_pool())


def test_sleep_ids_are_unique_across_restarts(tmp_path):
    """A restarted process (fresh pool, same lake) that reuses a sleep id cannot swap under it."""
    ledger, _ = _admitted(tmp_path)
    journal_swap(_born_pool(), ledger, "fresh", recording_seed=9901, sleep_id=5, pool_tag="t")
    with pytest.raises(ValueError, match="already swapped"):
        journal_swap(_born_pool(), ledger, "fresh", recording_seed=9903, sleep_id=5, pool_tag="t")


def test_a_commit_row_without_its_pending_swap_is_refused_on_replay(tmp_path):
    """A commit before its swap, or one citing another digest, is refused by name."""
    pool = _born_pool()
    row, _ = rp.draw_swap(pool, "fresh", recording_seed=9901, sleep_id=1)
    row["pool"] = "t"
    commit = rp.swap_commit_row(row)
    with pytest.raises(ValueError, match="cites no pending swap"):
        _born_pool().replay_structure([commit, row], pool_tag="t")
    with pytest.raises(ValueError, match="cites no pending swap"):
        _born_pool().replay_structure([row, dict(commit, swap_digest="x")], pool_tag="t")
    fresh = _born_pool()
    fresh.replay_structure([row, commit], pool_tag="t")
    assert fresh.w_in is not None and _crc(fresh) != _crc(_born_pool())


def test_n0_is_recorded_at_birth_not_inferred(tmp_path):
    """C/D condition 2: n0 is the born size, kept through a join; a pool without it is refused."""
    ledger, batch = _admitted(tmp_path)
    pool = _born_pool()
    assert pool.n0 == rp.N
    join_fed_unit(pool, _feed(rp.N, batch), batch, 41, _row(pool), ledger, pool_tag="t")
    assert pool.n0 == rp.N and rp.born_units(pool) == rp.N and pool.n == rp.N + 1
    pool.n0 = rp.N + 1  # a born size past a joined (signed) unit
    with pytest.raises(ValueError, match="below the born size"):
        rp.born_units(pool)
    del pool.n0
    with pytest.raises(ValueError, match="no born size"):
        rp.born_units(pool)


def test_a_deepcopy_fork_carries_the_journal_flag():
    """A per-episode deepcopy fork of a brain's reservoir refuses a direct swap too."""
    import copy

    pool = _born_pool()
    pool.swap_requires_journal = True
    with pytest.raises(ValueError, match="goes through journal_swap"):
        copy.deepcopy(pool).replace_encoder(pool.w_in.copy())


def test_brain_reservoir_refuses_a_direct_swap():
    """A brain's own reservoir takes a swap only through journal_swap."""
    pool = _born_pool()
    pool.swap_requires_journal = True
    with pytest.raises(ValueError, match="goes through journal_swap"):
        pool.replace_encoder(pool.w_in.copy())


def test_swap_cadence_is_per_pool(tmp_path):
    """D3: the one-swap-per-sleep check is per pool tag; another pool may swap in the same sleep."""
    ledger, _ = _admitted(tmp_path)
    journal_swap(_born_pool(), ledger, "fresh", recording_seed=9901, sleep_id=7, pool_tag="t")
    journal_swap(_born_pool(), ledger, "fresh", recording_seed=9901, sleep_id=7, pool_tag="u")


def test_replay_structure_applies_a_swap_in_lake_order(tmp_path):
    """The restore side (KernelLsmPool.replay_structure) replays swap rows of its own tag only."""
    ledger, batch = _admitted(tmp_path)
    live, w = _born_pool(), _feed(rp.N, batch)
    _swap(live, ledger, "block", block=_block(live), sleep_id=1, pool_tag="t")
    join_fed_unit(live, w, batch, 41, _row(live), ledger, pool_tag="t")
    fresh = _born_pool()
    fresh.replay_structure(ledger.events(), pool_tag="t")
    assert fresh.n == live.n and _crc(fresh) == _crc(live)
    other = _born_pool()
    other.replay_structure(ledger.events(), pool_tag="u")  # another pool's rows pass over
    assert _crc(other) == _crc(_born_pool())
    with pytest.raises(ValueError, match="structure watermark"):
        _born_pool().replay_structure(ledger.events(), pool_tag="t", until_n=rp.N + 1)


CHILD = r"""
import json
from snn_data_lake.engine.brain import make_brain
b = make_brain(seed=0, persist=True)
pool = b.reservoir
try:
    pool.replace_encoder(pool.w_in.copy())
    out = "swapped"
except ValueError as e:
    out = str(e)
b.close()
print("@@" + json.dumps([b._reservoir_restore_note, out]))
"""


def test_a_restarted_brain_reservoir_refuses_a_direct_swap(tmp_path):
    """Reviewer D's restarted-brain red: two processes over one persisted lake; the second one's
    RESTORED reservoir (not only a fresh one) refuses a direct replace_encoder."""
    import json
    import os
    import subprocess
    import sys
    from pathlib import Path

    src = str(Path(__file__).resolve().parents[1] / "src")
    env = dict(os.environ, NORD_HOME=str(tmp_path), PYTHONPATH=src, PYTHONUTF8="1")
    outs = []
    for _ in range(2):
        r = subprocess.run(  # noqa: S603 - our interpreter, our literal source
            [sys.executable, "-c", CHILD], env=env, capture_output=True, text=True, timeout=600
        )
        assert r.returncode == 0, r.stderr[-2000:]
        outs.append(json.loads(r.stdout.split("@@")[-1]))
    assert outs[0][0].startswith("absent") and outs[1][0] is None, outs  # 2nd run RESTORED
    assert all("goes through journal_swap" in o for _, o in outs), outs


def test_a_swap_commits_only_in_the_sleep_it_was_staged_in(tmp_path):
    """D low 1: a kept staged swap cannot commit in a later sleep; its digest ignores new fields."""
    ledger, _ = _admitted(tmp_path)
    pool = _born_pool()
    staged, _ = journal_swap(pool, ledger, "fresh", recording_seed=9901, sleep_id=1, pool_tag="t")
    with pytest.raises(ValueError, match="staged in sleep 1, not 2"):
        commit_swap(pool, ledger, staged, sleep_id=2)
    assert rp.swap_digest(dict(staged["row"], later_field=1)) == rp.swap_digest(staged["row"])
