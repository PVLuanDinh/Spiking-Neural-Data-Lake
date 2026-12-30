"""The join path's O(N) Python loops replaced by numpy, byte for byte (G11 / T142: one join cost
about 3.6e-5 s per existing unit, so growth by joins went as N^2; fed-unit join thread 2026-12-14).
Each red pins the new form to the old loop, kept here as the reference: check_feed's verdict and
refusal text, _retire_column's grown feed, _live_edges' triples (and so every params fingerprint a
join row journals), and draw_join's coin-OFF row. Build fixtures only (dev seed)."""

from types import SimpleNamespace

import numpy as np
import pytest

import snn_data_lake.reservoir.recurrent_pool as rp
from snn_data_lake.growth import feed_readout as fr
from snn_data_lake.growth.growable import grow_rows
from snn_data_lake.growth.grown_code import GrownUnit
from snn_data_lake.growth.grown_feed import _by_id, _matrix, check_feed
from snn_data_lake.growth.neuron_zoo import NeuronSpec
from snn_data_lake.reservoir.recurrent_pool import KernelLsmPool

TUNED = {"k": 8, "w": 0.25, "lambda": 0.9, "g": 4, "T_in": 1}


def _old_check_feed(w_feed, units):
    w = _matrix(w_feed, units)
    for j, u in enumerate(_by_id(units)):
        for i, x in enumerate(w[:, j]):
            if not np.isfinite(x) or x * u.sign < 0:
                raise ValueError(
                    f"REFUSED: unit {u.unit_id} (sign {u.sign:+d}): "
                    f"synapse to pool unit {i} is {x!r}"
                )


def _verdict(fn, *args):
    try:
        fn(*args)
    except ValueError as exc:
        return str(exc)
    return None


def _units(signs, ids=None):
    ids = ids or range(10, 10 + len(signs))
    pairs = zip(ids, signs, strict=True)
    return tuple(GrownUnit(u, (0.0,) * 52, 1.0, 12, s, (0.0,)) for u, s in pairs)


def test_check_feed_gives_the_old_loops_verdict_and_first_named_synapse():
    rng = np.random.default_rng(0)
    units = _units((1, -1, 1, 1, -1), ids=(14, 11, 12, 10, 13))  # out of id order on purpose
    signs = np.array([u.sign for u in _by_id(units)], dtype=np.float64)
    clean = np.abs(rng.standard_normal((40, 5))) * signs
    clean[3, 1] = 0.0
    clean[4, 2] = -0.0  # a negative zero on an E column is on its Dale side (x * s < 0 is False)
    cases = [clean]
    for value in (np.nan, np.inf, -np.inf, -1e-300, 1e-300, -5.0, 5.0):
        for i, j in ((0, 0), (39, 4), (17, 2), (5, 3)):
            bad = clean.copy()
            bad[i, j] = value
            cases.append(bad)
    two = clean.copy()
    two[30, 1], two[2, 3] = -clean[30, 1], np.nan  # column 1 comes first, whatever its row
    cases.append(two)
    seen = set()
    for bad_sign in (None, "x"):  # a non-number sign is refused as the loop refused it
        odd = _units((1, bad_sign))
        with pytest.raises(TypeError):
            _old_check_feed(np.ones((3, 2)), odd)
        with pytest.raises(TypeError):
            check_feed(np.ones((3, 2)), odd)
    cases.append(np.asfortranarray(clean[:, ::-1][:, ::-1]))
    cases.append(clean.astype(np.float32))
    for w in cases:
        old, new = _verdict(_old_check_feed, w, units), _verdict(check_feed, w, units)
        assert old == new
        seen.add(old is None)
    assert seen == {True, False}  # both verdicts were exercised


def test_retire_column_grows_the_feed_as_grow_rows_did():
    pool = KernelLsmPool(
        *rp._lsm_draw(rp.realization_seed("lsm", rp.DEV_SEED), 30, 4, 0.25)[1:], TUNED, window=0
    )
    rng = np.random.default_rng(1)
    for cols in (1, 2, 5):
        units = _units((1,) * cols)
        w = rng.standard_normal((pool.n - 1, cols))
        for j in range(cols):
            kept = np.delete(w, j, axis=1)
            want = np.array(grow_rows(kept.tolist(), pool.n, ncols=kept.shape[1]), dtype=np.float64)
            got, rest = fr._retire_column(pool, w, list(units), j)
            assert got.dtype == want.dtype and got.shape == want.shape
            assert got.tobytes() == want.tobytes()
            assert len(rest) == cols - 1


def _old_live_edges(pool, syn=None):
    syn = pool._syn if syn is None else syn
    keys = sorted(syn.bundles)
    if not keys:
        empty = np.zeros(0, dtype=np.int64)
        return {"edge_post": empty, "edge_pre": empty, "edge_q": empty}
    posts = np.concatenate([syn.bundles[key][0] for key in keys])
    pres = np.concatenate([np.full(len(syn.bundles[key][0]), key[0], np.int64) for key in keys])
    qs = np.concatenate([syn.bundles[key][1] for key in keys])
    if all(key[2] == pool.DELAY for key in keys):
        order = np.lexsort((qs, pres, posts))
        return {"edge_post": posts[order], "edge_pre": pres[order], "edge_q": qs[order]}
    ds = np.concatenate([np.full(len(syn.bundles[key][0]), key[2], np.int64) for key in keys])
    order = np.lexsort((ds, qs, pres, posts))
    return {
        "edge_post": posts[order],
        "edge_pre": pres[order],
        "edge_q": qs[order],
        "edge_delay": ds[order],
    }


def _born(**kw):
    _, pre, w = rp._lsm_draw(rp.realization_seed("lsm", rp.DEV_SEED), rp.N, TUNED["k"], TUNED["w"])
    return KernelLsmPool(pre, w, TUNED, w_in=rp.w_in(rp.DEV_SEED), window=0, **kw)


def _assert_edges_equal(pool, syn=None):
    old, new = _old_live_edges(pool, syn), pool._live_edges(syn)
    assert sorted(old) == sorted(new)
    for key in old:
        assert old[key].dtype == new[key].dtype and old[key].tobytes() == new[key].tobytes(), key


def test_live_edges_are_the_old_triples_on_born_joined_autapse_and_delayed_tables():
    pool = _born()
    _assert_edges_equal(pool)
    for i, sign in enumerate((1, 1, -1, 1)):
        pool.join(sign, 500 + i, rp.w_in(rp.DEV_SEED, pool.n + 1)[pool.n], coin=True)
        _assert_edges_equal(pool)
    from snn_data_lake.engine import brain as B

    spec = NeuronSpec(("lif", "autapse"), "mixed_r")
    _assert_edges_equal(B.make_reservoir(0, neuron_models=spec))
    # the delay branch (autapse delays 2-3): a staged table whose bundles carry other delays
    rng = np.random.default_rng(2)
    bundles = {
        (pre, part, delay): (rng.integers(0, 40, 5).astype(np.int64), rng.integers(-9, 9, 5))
        for pre, part, delay in ((3, 0, 1), (0, 0, 2), (7, 1, 3), (3, 0, 2), (1, 0, 1))
    }
    _assert_edges_equal(pool, SimpleNamespace(bundles=bundles))
    _assert_edges_equal(pool, SimpleNamespace(bundles={}))


def _old_draw_retargeted(pool, sign):
    matched = np.sign(pool.w) == sign
    return [[int(i), int(c)] for i, c in zip(*np.nonzero(matched), strict=True)]


@pytest.mark.parametrize("sign", (1, -1))
def test_draw_join_coin_off_row_is_unchanged_and_the_coin_on_row_too(sign):
    pool = _born()
    row = rp.w_in(rp.DEV_SEED, pool.n + 1)[pool.n]
    off = pool.draw_join(sign, 777, row, coin=False)
    assert off["retargeted"] == [] and off["prior"] == []
    on = pool.draw_join(sign, 777, row, coin=True)
    # row N comes first from the stream, so both draws agree on it and on every count
    for key in ("n", "matched", "coin_p", "law_met", "pre_row", "w_row", "rows_without_sign"):
        assert off[key] == on[key], key
    assert on["retargeted"] and set(map(tuple, on["retargeted"])) <= set(
        map(tuple, _old_draw_retargeted(pool, sign))
    )
