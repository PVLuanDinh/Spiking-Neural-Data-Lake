"""Pool structure root v5 library (POOL-FINGERPRINT-V5-DESIGN-1205.md r1, C+D confirmed 0343e9b7):
per-row BLAKE2b digests summed mod 2^256 per chunk of 4,096 rows, a header digest, touched rows
derived by the apply path, the scrub. No record writer here. Written red first."""

import copy
import inspect
import json
import re

import numpy as np
import pytest

from snn_data_lake.engine import brain as B
from snn_data_lake.growth.neuron_zoo import AUTAPSE, NeuronSpec
from snn_data_lake.reservoir import recurrent_pool as rp

SEED = 0
TAG = "brain.reservoir"


def _join(pool, sign, join_seed, *, unit_id=None, model=None):
    encoder_row = rp.w_in(B.reservoir_recording_seed(SEED), pool.n + 1)[pool.n]
    row = pool.draw_join(sign, join_seed, encoder_row)
    if model is not None:
        row = dict(row, model=model, unit_crc=rp.unit_crc(row["sign"], row["encoder_row"], model))
    row = dict(row, unit_id=join_seed if unit_id is None else unit_id, pool=TAG)
    row["params"] = pool.apply_join(row, dry=True)
    out = pool.apply_join(row)
    return json.loads(json.dumps({"kind": "join", **row, "rows_touched": out["rows_touched"]}))


def _leave(pool, unit):
    row = dict(pool.plan_leave(unit), unit_id=unit, pool=TAG)
    row["params"] = pool.apply_leave(row, dry=True)
    out = pool.apply_leave(row)
    return json.loads(json.dumps({"kind": "leave", **row, "rows_touched": out["rows_touched"]}))


def test_the_root_is_the_sum_of_chunk_sums_of_row_digests():
    pool = B.make_reservoir(SEED)
    root = pool.structure_root()
    assert root["scheme"] == rp.STRUCTURE_ROOT_SCHEME and root["n"] == pool.n
    assert rp.CHUNK_ROWS == 4096 and len(root["chunks"]) == 32  # one chunk at n = 256, binary
    chunk = sum(pool.row_digest(i) for i in range(pool.n)) % rp.ROOT_MOD
    assert int.from_bytes(root["chunks"], "little") == chunk
    assert root["root"] == chunk.to_bytes(32, "little").hex()
    assert B.make_reservoir(SEED).structure_root() == root  # deterministic
    assert B.make_reservoir(SEED + 1).structure_root()["root"] != root["root"]


def test_every_covered_field_moves_its_row_digest():
    pool = B.make_reservoir(SEED)
    d = pool.row_digest(5)
    for change in (
        lambda p: p.w.__setitem__((5, 0), p.w[5, 0] + 2**-12),
        lambda p: p.pre.__setitem__((5, 0), (p.pre[5, 0] + 1) % p.n),
        lambda p: p.w_in.__setitem__((5, 0), p.w_in[5, 0] + 1.0),
    ):
        twin = copy.deepcopy(pool)
        change(twin)
        assert twin.row_digest(5) != d
    assert copy.deepcopy(pool).row_digest(5) == d


def test_canonical_bytes_fold_negative_zero_refuse_nan_and_tag_every_field():
    assert rp.canonical_row([("w", np.array([0.0]))]) == rp.canonical_row([("w", np.array([-0.0]))])
    with pytest.raises(ValueError, match="NaN"):
        rp.canonical_row([("w", np.array([np.nan]))])
    # an absent self_w and an absent encoder row never hash alike (D, length/tag per field)
    a = rp.canonical_row([("self_w", None), ("w_in", np.array([1.0]))])
    b = rp.canonical_row([("self_w", np.array([1.0])), ("w_in", None)])
    assert a != b


def test_the_header_covers_the_pool_level_terms():
    pool = B.make_reservoir(SEED)
    h = pool.header_digest()
    twin = copy.deepcopy(pool)
    twin.lam = twin.lam * 0.5
    assert twin.header_digest() != h
    twin = copy.deepcopy(pool)
    twin.frac_bits = twin.frac_bits + 1
    assert twin.header_digest() != h


def test_maintained_chunk_sums_equal_a_full_recompute_across_joins_and_a_leave():
    pool = B.make_reservoir(SEED)
    pool.structure_root()  # starts the maintained sums
    _join(pool, +1, 1)
    _join(pool, -1, 2)
    _leave(pool, rp.N)
    _join(pool, +1, 3)
    maintained = pool.structure_root()
    fresh = copy.deepcopy(pool)
    fresh._chunk_sums = None
    assert fresh.structure_root() == maintained


def test_the_unit_id_is_in_a_joined_rows_digest():
    a, b = B.make_reservoir(SEED), B.make_reservoir(SEED)
    _join(a, +1, 1, unit_id=1)
    _join(b, +1, 1, unit_id=99)
    assert a.row_digest(rp.N) != b.row_digest(rp.N)
    assert a.params_fingerprint() == b.params_fingerprint()  # the CRC cannot see it


def test_the_apply_path_derives_rows_touched_and_refuses_a_journaled_mismatch():
    live = B.make_reservoir(SEED)
    rows = [_join(live, +1, 1), _join(live, -1, 2), _leave(live, rp.N)]
    assert rows[0]["rows_touched"][-1] == rp.N  # the new row is touched
    for k, row in enumerate(rows):
        bad = [dict(r) for r in rows]
        bad[k]["rows_touched"] = row["rows_touched"][:-1]  # an unlisted row
        with pytest.raises(ValueError, match="rows_touched"):
            B.make_reservoir(SEED).replay_structure(bad, pool_tag=TAG, batch=False)
    ok = B.make_reservoir(SEED)
    ok.replay_structure(rows, pool_tag=TAG)
    assert ok.structure_root() == live.structure_root()


def test_the_scrub_names_the_chunk_of_a_planted_unlisted_row_change():
    pool = B.make_reservoir(SEED)
    pool.structure_root()
    pool.scrub([0])  # clean
    pool.w[5, 0] = pool.w[5, 0] + 2**-12  # a write outside any apply: no rows_touched
    with pytest.raises(ValueError, match="chunk 0"):
        pool.scrub([0])


def test_an_autapse_pool_root_covers_self_weights_and_model_ids():
    spec = NeuronSpec(("lif", "autapse"), "mixed_r")
    pool = B.make_reservoir(SEED, neuron_models=spec)
    pool.structure_root()
    _join(pool, +1, 1, model=AUTAPSE)
    fresh = copy.deepcopy(pool)
    fresh._chunk_sums = None
    assert fresh.structure_root() == pool.structure_root()
    twin = copy.deepcopy(pool)
    i = int(np.flatnonzero(np.atleast_2d(twin._self_w.T).T.any(axis=1))[0])
    d = twin.row_digest(i)
    twin._self_w[i] = twin._self_w[i] * 2
    assert twin.row_digest(i) != d


def test_every_array_the_compile_reads_is_covered_by_the_row_or_the_header():
    """D's static red: a stored attribute the compile reads but no digest covers is red."""
    src = inspect.getsource(rp.KernelLsmPool._compile) + inspect.getsource(rp.KernelLsmPool._edges)
    read = set(re.findall(r"self\.(\w+)", src)) - {"_edges", "_compile"}
    assert read <= rp.ROOT_COVERED | rp.ROOT_EXEMPT, read - rp.ROOT_COVERED - rp.ROOT_EXEMPT
