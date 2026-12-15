"""Determinism red at each measured reservoir size past 256 (PLAN-FINAL row G3, still-owed line of
2026-12-11, PR 66: "the determinism red at each measured N (257, 512)"; C15: at EVERY tested N).
Fed units join the born 256-unit pool through the live join path (join_sleep_batch ->
join_in_transaction, coin OFF) up to N = 257, 512 and 1,024 (JOIN_GROWTH_LIMIT). Two independent
lakes grow byte-identical pools, a restart's replay (batched and the row-by-row audit) rebuilds the
same pool, and the grown pools tick to identical spike trains. Build fixtures only (dev seed)."""

import numpy as np
import pytest

import snn_data_lake.reservoir.recurrent_pool as rp
from snn_data_lake.growth.feed_readout import (
    JOIN_GROWTH_LIMIT,
    REPOINT_RULE,
    join_sleep_batch,
    rebuild_joined_pool,
)
from snn_data_lake.growth.grown_code import GrownUnit
from snn_data_lake.growth.growth_loop import BudgetValues, Ledger, make_admission
from snn_data_lake.reservoir.recurrent_pool import KernelLsmPool

TUNED = {"k": 8, "w": 0.25, "lambda": 0.9, "g": 4, "T_in": 1}
VALUES = BudgetValues(first=52, beta=1.5, k_max=3)
ADMISSION = make_admission(
    site=(0.5 / 14, 1.5 / 4), centre_um=(0.0, 0.0), density_per_mm2=2.7e4, seed=9000
)
TAG = "brain.reservoir"
FIRST_ID = 40


def _born():
    _, pre, w = rp._lsm_draw(rp.realization_seed("lsm", rp.DEV_SEED), rp.N, TUNED["k"], TUNED["w"])
    return KernelLsmPool(pre, w, TUNED, w_in=rp.w_in(rp.DEV_SEED), window=0)


def _units(m):
    """m fed units, 8 excitatory to 1 inhibitory (COL's mix), unit ids ascending from FIRST_ID."""
    return tuple(
        GrownUnit(FIRST_ID + i, (0.0,) * 52, 1.0, 12, -1 if i % 9 == 8 else 1, (0.0,))
        for i in range(m)
    )


def _born_feed(m):
    batch = _units(m)
    magnitude = np.abs(np.random.default_rng(5).standard_normal((rp.N, m)))
    return magnitude * np.array([u.sign for u in batch])


def _grow(tmp_path, n_target):
    """A born pool grown to `n_target` by one sleep's joins on a fresh lake; (pool, ledger)."""
    m = n_target - rp.N
    batch = _units(m)
    tmp_path.mkdir(parents=True, exist_ok=True)
    ledger = Ledger(tmp_path / "lake.bin", VALUES)
    labels, _ = ADMISSION(batch, "p", 0, resolve_problem=lambda p: True, known_unit=lambda u: False)
    ledger.record_units(batch, labels, "p", 0)
    rows = rp.w_in(rp.DEV_SEED, n_target)[
        rp.N :
    ]  # prefix-stable: unit N's row is w_in(seed, N+1)[N]
    joins = {u.unit_id: rows[i] for i, u in enumerate(batch)}
    pool = _born()
    _, rest, out = join_sleep_batch(
        pool,
        _born_feed(m),
        batch,
        joins,
        ledger,
        pool_tag=TAG,
        read_held=lambda _pool, _left: {},
        readers=(),
    )
    assert pool.n == n_target and rest == ()
    rows = [r for r in ledger.events() if r["kind"] != "trial_cost"]  # P9e guard cost rows
    assert all(r["kind"] == "join" and r["repoint"] == REPOINT_RULE for r in rows[-m:])
    assert all(r["retargeted"] == [] for r in out)  # coin OFF: no born entry points at a joiner
    return pool, ledger


def _same(a, b):
    """Byte-equal pools: the whole continuation fingerprint, the params fingerprint, every row."""
    assert a.n == b.n
    assert a.fingerprint() == b.fingerprint()
    assert a.params_fingerprint() == b.params_fingerprint()
    for name in ("pre", "w", "w_in", "signs"):
        x, y = getattr(a, name), getattr(b, name)
        assert x.dtype == y.dtype and np.array_equal(x, y), name


def _raster(pool, count=12):
    seen, observer = [], pool.observer
    pool.observer = lambda _, activity: seen.append(np.asarray(activity).copy())
    try:
        for x in rp.random_percepts(9900, count):
            pool.percept(x)
    finally:
        pool.observer = observer
    return np.array(seen)


SIZES = (257, 512, pytest.param(JOIN_GROWTH_LIMIT, marks=pytest.mark.slow))  # ~40 s at 1,024


@pytest.mark.parametrize("n_target", SIZES)
def test_two_lakes_grow_the_same_pool_and_a_restart_rebuilds_it(tmp_path, n_target):
    a, _ = _grow(tmp_path / "a", n_target)
    b, _ = _grow(tmp_path / "b", n_target)
    _same(a, b)
    m = n_target - rp.N
    # a restart reads the lake back: lake b's file, reopened, not the in-memory ledger
    reopened = Ledger(tmp_path / "b" / "lake.bin", VALUES)
    batched, _, left = rebuild_joined_pool(
        _born(), _born_feed(m), _units(m), reopened, pool_tag=TAG
    )
    assert left == () and batched.batch_log[-1]["route"] == "batched"
    _same(a, batched)
    audit, _, _ = rebuild_joined_pool(
        _born(), _born_feed(m), _units(m), reopened, pool_tag=TAG, batch=False
    )
    _same(a, audit)
    spikes = _raster(a)
    assert spikes[:, : rp.N].any(), "no born unit fired: the raster compares nothing"
    if n_target > rp.N + 1:  # one joiner may stay silent (its carriers are in the fingerprint)
        assert spikes[:, rp.N :].any(), "no joined unit fired: the raster would not see a joiner"
    for other in (b, batched, audit):
        np.testing.assert_array_equal(spikes, _raster(other))
        _same(a, other)  # and they stay equal after ticking


def test_the_red_sees_one_ulp_in_one_joined_weight(tmp_path):
    """Planted: the comparison fires on the smallest change a nondeterministic join could make."""
    a, _ = _grow(tmp_path / "a", 257)
    b, _ = _grow(tmp_path / "b", 257)
    w = b.w.copy()
    w[rp.N, 0] = np.nextafter(w[rp.N, 0], np.inf)
    b.w = w
    with pytest.raises(AssertionError):
        _same(a, b)


def test_the_live_path_refuses_one_join_past_the_limit(tmp_path):
    """A pool already at JOIN_GROWTH_LIMIT takes no live join (the dated safety hold, C+D 12-11)."""
    _, pre, w = rp._lsm_draw(rp.realization_seed("lsm", rp.DEV_SEED), JOIN_GROWTH_LIMIT, 8, 0.25)
    full = KernelLsmPool(pre, w, TUNED, w_in=rp.w_in(rp.DEV_SEED, JOIN_GROWTH_LIMIT), window=0)
    batch = _units(1)
    ledger = Ledger(tmp_path / "lake.bin", VALUES)
    labels, _ = ADMISSION(batch, "p", 0, resolve_problem=lambda p: True, known_unit=lambda u: False)
    ledger.record_units(batch, labels, "p", 0)
    feed = np.ones((JOIN_GROWTH_LIMIT, 1))
    row = {FIRST_ID: rp.w_in(rp.DEV_SEED, JOIN_GROWTH_LIMIT + 1)[JOIN_GROWTH_LIMIT]}
    with pytest.raises(ValueError, match="past 1024 units"):
        join_sleep_batch(
            full, feed, batch, row, ledger, pool_tag=TAG, read_held=lambda *_: {}, readers=()
        )
    assert full.n == JOIN_GROWTH_LIMIT and not any(r["kind"] == "join" for r in ledger.events())
