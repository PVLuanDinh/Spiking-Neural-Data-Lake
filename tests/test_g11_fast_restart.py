"""G11 fast restart (2026-12-21): a restart's table check, same sums, less work. The edge digests
are hashed from one packed buffer (threads on large inputs) and summed per chunk before the one
modular add, the same values as the entry-by-entry loop kept here as the reference; a replay with
no structure rows takes no whole-pool snapshot and no recompile; a journal restore whose replay
already checked the table does not check it a second time. Build fixtures only (dev seed)."""

import hashlib
import json
import random

import numpy as np
import pytest

from snn_data_lake.engine import brain as B
from snn_data_lake.reservoir import recurrent_pool as rp

SEED, TAG = 0, "brain.reservoir"


def _old_add_edges(sums, pre, post, q, delay, sign=1):
    for a, b, c, d in zip(pre.tolist(), post.tolist(), q.tolist(), delay.tolist(), strict=True):
        raw = np.asarray([a, b, c, d], dtype="<i8").tobytes()
        digest = int.from_bytes(hashlib.blake2b(raw, digest_size=32).digest(), "little")
        chunk = a // rp.CHUNK_ROWS
        sums[chunk] = (sums.get(chunk, 0) + sign * digest) % rp.ROOT_MOD
    return sums


def _old_table_edge_sums(syn):
    sums = {}
    for key in sorted(syn.bundles):
        posts, qs = syn.bundles[key]
        n = len(posts)
        _old_add_edges(sums, np.full(n, key[0], np.int64), posts, qs, np.full(n, key[2], np.int64))
    return sums


@pytest.mark.parametrize("split", (1 << 20, 7))  # one slice, and many slices over threads
def test_edge_sums_are_the_entry_by_entry_sums(monkeypatch, split):
    monkeypatch.setattr(rp, "_SLICE", split)
    monkeypatch.setattr(rp.os, "cpu_count", lambda: 4)  # threads even on a one-CPU runner
    rng = np.random.default_rng(3)
    m = 3_000
    pre = rng.integers(0, 3 * rp.CHUNK_ROWS, m)
    post, q = rng.integers(0, 5_000, m), rng.integers(-(2**20), 2**20, m)
    delay = rng.integers(1, 4, m)
    pre[:40], post[:40], q[:40], delay[:40] = pre[40:80], post[40:80], q[40:80], delay[40:80]
    for sign in (1, -1):
        start = {0: 5, 1: rp.ROOT_MOD - 1}
        assert rp._add_edges(dict(start), pre, post, q, delay, sign) == _old_add_edges(
            dict(start), pre, post, q, delay, sign
        )
    assert rp._add_edges({}, *(np.zeros(0, np.int64),) * 4) == {}


@pytest.mark.parametrize("split", (1 << 20, 50))
def test_table_and_row_sums_match_the_reference_on_a_grown_pool(monkeypatch, split):
    monkeypatch.setattr(rp, "_SLICE", split)
    pool = B.make_reservoir(SEED)
    for j, sign in enumerate((1, -1, 1)):
        pool.join(
            sign, 70 + j, rp.w_in(B.reservoir_recording_seed(SEED), pool.n + 1)[pool.n], coin=True
        )
    assert rp.table_edge_sums(pool._syn) == _old_table_edge_sums(pool._syn)
    q = rp._quantise(pool._all_edges()[2], pool.frac_bits)
    pre, post, _w, delay = pool._all_edges()
    assert rp.edge_sums(pool._all_edges(), pool.frac_bits) == _old_add_edges(
        {}, pre, post, q, delay
    )


def test_a_replay_with_no_structure_rows_takes_no_snapshot_and_still_checks():
    pool = B.make_reservoir(SEED)
    calls = []
    pool._begin_deferral = lambda: calls.append("snapshot")
    assert pool.replay_structure([{"kind": "percept"}], pool_tag=TAG) == []
    assert calls == [] and pool.batch_log[-1] == {"route": "none", "reason": "no structure rows"}
    assert pool._edge_sums == pool.table_check()
    with pytest.raises(ValueError, match="structure watermark 1 is past"):
        pool.replay_structure([], pool_tag=TAG, until_rows=1)


def _join_row(pool, sign, join_seed):
    row = pool.draw_join(
        sign, join_seed, rp.w_in(B.reservoir_recording_seed(SEED), pool.n + 1)[pool.n], coin=True
    )
    return dict(row, unit_id=join_seed, pool=TAG, params=pool.apply_join(row, dry=True))


def test_a_journal_restore_checks_the_table_once_and_a_later_row_still_checks(monkeypatch):
    live = B.make_reservoir(SEED)
    rows = []
    for j, sign in enumerate((1, -1)):
        row = _join_row(live, sign, 90 + j)
        live.apply_join(row)
        rows.append(json.loads(json.dumps({"kind": "join", **row})))
    rec = json.loads(json.dumps(B.reservoir_carrier(live, SEED, 0)))
    checks = []
    real = rp.KernelLsmPool.table_check
    monkeypatch.setattr(
        rp.KernelLsmPool, "table_check", lambda self, *a: checks.append(1) or real(self, *a)
    )
    pool, _ticks = B.restore_reservoir(rec, SEED, joins=rows, pool_tag=TAG)
    assert len(checks) == 1 and pool.fingerprint() == live.fingerprint()
    later = _join_row(live, 1, 99)
    live.apply_join(later)
    checks.clear()
    pool, _ticks = B.restore_reservoir(
        rec, SEED, joins=[*rows, json.loads(json.dumps({"kind": "join", **later}))], pool_tag=TAG
    )
    assert len(checks) == 2 and pool.n == live.n  # the later row's replay checks again


def test_a_record_joins_restore_still_ends_in_one_table_check(monkeypatch):
    live = B.make_reservoir(SEED)
    for j, sign in enumerate((1, -1)):
        live.apply_join(_join_row(live, sign, 60 + j))
    rec = json.loads(json.dumps(B.reservoir_carrier(live, SEED, 0)))
    assert rec.get("joins")
    checks = []
    real = rp.KernelLsmPool.table_check
    monkeypatch.setattr(
        rp.KernelLsmPool, "table_check", lambda self, *a: checks.append(1) or real(self, *a)
    )
    pool, _ticks = B.restore_reservoir(rec, SEED)
    assert len(checks) == 1 and pool._edge_sums == real(pool)
    assert pool.fingerprint() == live.fingerprint()


def test_rows_given_as_an_iterator_are_all_replayed():
    live = B.make_reservoir(SEED)
    rows = []
    for j, sign in enumerate((1, -1)):
        row = _join_row(live, sign, 80 + j)
        live.apply_join(row)
        rows.append({"kind": "join", **row})
    pool = B.make_reservoir(SEED)
    pool.replay_structure(iter([{"kind": "percept"}, *rows]), pool_tag=TAG)
    assert pool.n == live.n and pool.params_fingerprint() == live.params_fingerprint()


@pytest.mark.parametrize(
    ("seed", "n", "k", "w"),
    [
        (5, 256, 8, 0.25),
        (rp.realization_seed("lsm", rp.DEV_SEED), rp.N, 8, 0.25),
        (7, 3, 2, 1.0),
        (9, 1, 4, 0.5),
        (11, 65_536, 8, 0.3),  # a power of two: half the words are rejected
        (12, 65_537, 8, 0.3),
        (2**40 + 1, 1_000, 16, 2),  # an int bound
        (13, 50, 0, 0.25),  # no slots
    ],
)
def test_the_bulk_born_draw_is_the_per_call_draw(seed, n, k, w):
    fast, loop = rp._lsm_draw_words(seed, n, k, w), rp._lsm_draw_loop(seed, n, k, w)
    assert np.array(fast[0]).tobytes() == np.array(loop[0]).tobytes()
    for a, b in zip(fast[1:], loop[1:], strict=True):
        assert a.dtype == b.dtype and a.shape == b.shape and a.tobytes() == b.tobytes()


def test_the_born_draw_falls_back_to_the_loop_off_the_getrandbits_sampler(monkeypatch):
    calls = []
    monkeypatch.setattr(rp, "_lsm_draw_words", lambda *a: calls.append(a))
    monkeypatch.setattr(rp.random.Random, "_randbelow", lambda self, n: 0)
    assert rp._lsm_draw(3, 10, 2, 0.25)[1].tolist() == [[0, 0]] * 10 and calls == []


def test_the_bulk_born_draw_regrows_its_words_to_the_same_values(monkeypatch):
    monkeypatch.setattr(rp, "_DRAW_WORDS", lambda m, bits, n: 1)  # far too few: regrow many times
    for seed, n, k in ((1, 300, 8), (2, 2**10 + 1, 3), (3, 4, 5)):
        fast, loop = rp._lsm_draw_words(seed, n, k, 0.25), rp._lsm_draw_loop(seed, n, k, 0.25)
        assert np.array(fast[0]).tobytes() == np.array(loop[0]).tobytes()
        assert fast[1].tobytes() == loop[1].tobytes() and fast[2].tobytes() == loop[2].tobytes()


def test_a_numpy_bound_or_size_takes_the_loops_values():
    want = rp._lsm_draw_loop(4, 100, 8, np.float32(0.25))
    got = rp._lsm_draw(4, np.int64(100), 8, np.float32(0.25))
    assert got[2].dtype == want[2].dtype and got[2].tobytes() == want[2].tobytes()


@pytest.mark.parametrize("n", [2**31, 2**31 + 12_345, 2**32 - 1])
def test_the_word_rule_at_bit_length_32_is_randrange(n):
    # a born draw at n >= 2**31 is out of reach (n * k slots), so this holds the rule the bulk
    # draw applies there: shift 32 - 32 = 0, accept a whole word while it is < n (reviewer D, low)
    rng = random.Random(7)
    gen = np.random.MT19937()
    state = rng.getstate()[1]
    gen.state = {
        "bit_generator": "MT19937",
        "state": {"key": np.array(state[:-1], dtype=np.uint32), "pos": state[-1]},
    }
    words = gen.random_raw(4_000).astype(np.uint32)
    bits = n.bit_length()
    kept = words[(words >> np.uint32(32 - bits)) < n][:500]
    assert len(kept) == 500 and [rng.randrange(n) for _ in range(500)] == kept.tolist()


@pytest.mark.parametrize("spare", [1, 2])
def test_a_buffer_ending_inside_the_last_edge_regrows_to_the_same_values(monkeypatch, spare):
    # the m-th edge's accepted word lands in the buffer but its two weight words do not: the
    # regrow test must catch that (reviewer C, L1: without it the bulk draw reads past the words)
    seed, n, k = 5, 300, 4
    rng = random.Random(seed)
    for _ in range(2 * n):
        rng.getrandbits(32)
    at = -3
    for _ in range(n * k):  # each edge: rejected words, its accepted word, then two weight words
        at += 3
        while rng.getrandbits(32) >> (32 - n.bit_length()) >= n:
            at += 1
        rng.getrandbits(32), rng.getrandbits(32)
    monkeypatch.setattr(rp, "_DRAW_WORDS", lambda m, bits, n: at + spare)
    fast, loop = rp._lsm_draw_words(seed, n, k, 0.25), rp._lsm_draw_loop(seed, n, k, 0.25)
    assert np.array(fast[0]).tobytes() == np.array(loop[0]).tobytes()
    assert fast[1].tobytes() == loop[1].tobytes() and fast[2].tobytes() == loop[2].tobytes()
