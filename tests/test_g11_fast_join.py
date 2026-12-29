"""G11 fast join (2026-12-17): the join's two remaining O(n k) Python/sort costs replaced, same law,
same draws, same journaled values. draw_join's coin draws its rng.random() values as one numpy
MT19937 array from the stream's state (the per-cell loop is kept here as the reference), and
apply_join reads the staged params fingerprint from the rows (each row's (pre, q) pairs sorted in
the row) instead of a lexsort over the staged table's n k edges. Each red pins the new form to the
old one. Build fixtures only (dev seed)."""

import random

import numpy as np
import pytest

import snn_data_lake.reservoir.recurrent_pool as rp
from snn_data_lake.reservoir.recurrent_pool import KernelLsmPool

TUNED = {"k": 8, "w": 0.25, "lambda": 0.9, "g": 4, "T_in": 1}


def _born():
    _, pre, w = rp._lsm_draw(rp.realization_seed("lsm", rp.DEV_SEED), rp.N, TUNED["k"], TUNED["w"])
    return KernelLsmPool(pre, w, TUNED, w_in=rp.w_in(rp.DEV_SEED), window=0)


def _row(pool):
    return rp.w_in(rp.DEV_SEED, pool.n + 1)[pool.n]


def _old_draw_join(pool, sign, join_seed, encoder_row):
    """draw_join as it stood on main b4480db3 (the per-cell coin loop), the reference."""
    n, k = pool.n, pool.pre.shape[1]
    bound = float(pool.config["w"])
    rng = pool._join_stream(join_seed)
    signs = np.append(pool.signs, np.int8(sign))
    pre_row, w_row = [], []
    for _ in range(k):
        p, u = rng.randrange(n + 1), rng.uniform(-bound, bound)
        pre_row.append(p)
        w_row.append(u if signs[p] == 0 else int(signs[p]) * abs(u))
    matched = np.sign(pool.w) == sign
    m = pool._matched(sign)
    chance = pool._retarget_p(m) if m else 0.0
    cells = [[int(i), int(c)] for i, c in zip(*np.nonzero(matched), strict=True)]
    retargeted = [cell for cell in cells if rng.random() < chance]
    return {
        "schema": rp.JOIN_SCHEMA,
        "n": n,
        "matched": m,
        "coin_p": float(chance),
        "law_met": m > 0,
        "sign": sign,
        "seed": int(join_seed),
        "retargeted": retargeted,
        "prior": [int(pool.pre[i, c]) for i, c in retargeted],
        "pre_row": pre_row,
        "w_row": w_row,
        "encoder_row": [float(x) for x in encoder_row],
        "rows_without_sign": int(np.count_nonzero(~matched.any(axis=1))),
        "unit_crc": rp.unit_crc(sign, [float(x) for x in encoder_row], None),
    }


@pytest.mark.parametrize("skip", (0, 8, 623))
@pytest.mark.parametrize("seed", ("g3-join|5|256", "x", 7, 2**40 + 3))
def test_mt_stream_gives_the_streams_next_random_values_bit_for_bit(seed, skip):
    rng = random.Random(seed)
    [rng.random() for _ in range(skip)]  # fresh (pos 624), part-way, and one word from a refill
    twin = random.Random()
    twin.setstate(rng.getstate())
    drawn = rp._mt_stream(rng).random_sample(10_007)
    assert drawn.tobytes() == np.array([twin.random() for _ in range(10_007)]).tobytes()


def test_draw_join_is_the_old_loops_row_on_a_born_and_a_growing_pool():
    pool = _born()
    for j, sign in enumerate((1, -1, -1, 1, 1, -1)):
        row = _row(pool)
        for seed in (900 + j, 77_000 + j):
            assert pool.draw_join(sign, seed, row, coin=True) == _old_draw_join(
                pool, sign, seed, row
            )
        pool.join(sign, 900 + j, row, coin=True)


def test_apply_join_journals_the_compiled_tables_fingerprint():
    pool = _born()
    pool.boundary = pool.params_fingerprint()
    for j, sign in enumerate((1, -1, 1, 1, -1)):
        record = pool.draw_join(sign, 1_300 + j, _row(pool), coin=True)
        dry = pool.apply_join(record, dry=True)
        applied = pool.apply_join(record)
        full = pool.params_fingerprint()  # lexsort over the live compiled table
        assert dry == applied["params"] == full == pool.boundary
        assert pool.frozen() is True


def test_rows_fingerprint_is_the_tables_and_steps_aside_for_self_edges():
    pool = _born()
    pool.join(1, 4, _row(pool), coin=True)
    assert pool._rows_fingerprint(pool.params()) == pool.params_fingerprint()
    assert pool._rows_fingerprint(dict(pool.params(), self_w=np.zeros(pool.n))) is None


def test_a_table_write_the_rows_never_saw_is_still_seen_after_a_join():
    pool = _born()
    pool.boundary = pool.params_fingerprint()
    record = pool.draw_join(1, 31, _row(pool), coin=True)
    touched = {int(i) for i, _c in record["retargeted"]} | {pool.n}
    key = next(
        key
        for key in sorted(pool._syn.bundles)
        if not touched & {int(p) for p in pool._syn.bundles[key][0]}
    )
    posts, q = pool._syn.bundles[key]
    q = q.copy()
    q[0] += 1
    pool._syn.bundles[key] = (posts, q)  # the plant: a live table write outside every apply
    assert pool.frozen() is False
    pool.apply_join(record)
    assert pool.frozen() is False  # the join's boundary is the rows', so the write still shows


def test_an_unknown_stream_layout_falls_back_to_the_loop(monkeypatch):
    pool = _born()
    row = _row(pool)
    want = _old_draw_join(pool, 1, 55, row)
    monkeypatch.setattr(rp, "_mt_stream", lambda _rng: None)
    assert pool.draw_join(1, 55, row, coin=True) == want


# -- G11 fast fingerprint (2026-12-21): the live edges' packed sort and per-table cache ----------


def _lexsorted(posts, pres, qs):
    order = np.lexsort((qs, pres, posts))
    return posts[order], pres[order], qs[order]


@pytest.mark.parametrize("seed", range(6))
def test_packed_sort_is_the_lexsort_and_steps_aside_when_too_wide(seed):
    rng = np.random.default_rng(seed)
    m, n = 5_000, int(rng.integers(1, 3_000))
    posts, pres = rng.integers(0, n, m), rng.integers(0, n, m)
    qs = rng.integers(-(2 ** int(rng.integers(0, 20))), 2**10, m)
    posts[:50], pres[:50] = posts[50:100], pres[50:100]  # duplicate (post, pre) pairs, other q
    got = rp._packed_sort(posts, pres, qs)
    for a, b in zip(got, _lexsorted(posts, pres, qs), strict=True):
        assert a.dtype == b.dtype and a.tobytes() == b.tobytes()
    same = np.full(m, 7, np.int64)  # q all equal: a zero-width q field
    for a, b in zip(rp._packed_sort(posts, pres, same), _lexsorted(posts, pres, same), strict=True):
        assert a.tobytes() == b.tobytes()
    wide = np.full(m, 2**40, np.int64)
    assert rp._packed_sort(posts, pres, qs * 0 + wide) is not None  # q range 0: still fits
    assert rp._packed_sort(posts + 2**30, pres, qs) is None  # 2 x 31 + q bits > 63


def _old_crc(pool, syn=None, crc=0):
    return rp._crc_arrays(pool._live_edges(syn), crc)


def test_packed_sort_fits_pres_wider_than_posts_and_refuses_64_bits():
    posts, pres = np.array([0, 1, 1, 0]), np.array([2**20, 3, 2**20, 5])
    qs = np.array([4, -4, 1, 4])
    for a, b in zip(rp._packed_sort(posts, pres, qs), _lexsorted(posts, pres, qs), strict=True):
        assert a.tobytes() == b.tobytes()
    n31 = np.array([2**31 - 1, 0])  # 31 bits each for post and pre
    fits = rp._packed_sort(n31, n31, np.array([0, 1]))  # + 1 q bit = 63: packed
    for x, y in zip(fits, _lexsorted(n31, n31, np.array([0, 1])), strict=True):
        assert x.tobytes() == y.tobytes()
    assert rp._packed_sort(n31, n31, np.array([0, 2])) is None  # + 2 q bits = 64: lexsort
    assert rp._packed_sort(np.array([0, 1]), n31, np.array([0, 2])) is None  # pre's width counts
    huge = np.array([np.iinfo(np.int64).max, np.iinfo(np.int64).min + 1, 0])
    assert rp._packed_sort(np.zeros(3, np.int64), np.zeros(3, np.int64), huge) is None
    assert rp._packed_sort(*(np.zeros(0, np.int64),) * 3) is None


def test_the_edge_crc_is_the_old_value_and_misses_on_every_table_write():
    pool = _born()
    assert pool._edges_crc(None, 5) == _old_crc(pool, None, 5)
    assert pool._edges_crc(None, 5) == _old_crc(pool, None, 5)  # served from the kept crcs
    assert pool._syn in rp._EDGE_CRC
    syn = pool._syn
    key = sorted(syn.bundles)[0]
    posts, q = syn.bundles[key]
    first = pool._edges_crc()
    syn.bundles[key] = (posts, q + 1)  # rebind one bundle
    assert pool._edges_crc() == _old_crc(pool) != first
    syn.bundles[(key[0], key[1], key[2] + 1)] = syn.bundles.pop(key)  # move a bundle's key
    assert pool._edges_crc() == _old_crc(pool)
    syn.bundles.pop((key[0], key[1], key[2] + 1))  # drop it
    assert pool._edges_crc() == _old_crc(pool)
    syn.bundles = dict(reversed(list(syn.bundles.items())))  # same bundles, another order
    assert pool._edges_crc() == _old_crc(pool)


def test_the_continuation_fingerprint_follows_joins_and_the_cache_frees_dropped_tables():
    import gc
    import weakref

    pool = _born()
    for j, sign in enumerate((1, -1, 1)):
        before = pool.fingerprint()
        pool.join(sign, 4_000 + j, _row(pool), coin=True)
        assert pool.fingerprint() != before
        assert pool._edges_crc() == _old_crc(pool)
        assert pool.params_fingerprint() == rp._crc_arrays(
            pool._live_edges(), rp._crc_arrays(pool.params())
        )
    gone = weakref.ref(pool._syn)
    pool._syn = pool._compile()  # the old table object is dropped
    pool._kt.syn = pool._syn
    gc.collect()
    assert gone() is None  # the kept crcs held no strong reference to it
