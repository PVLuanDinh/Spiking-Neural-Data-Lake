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
    row = pool.draw_join(sign, join_seed, encoder_row, coin=True)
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
    # the compile's edges come from _edges via _all_edges; the patch's from _row_edges (r1)
    methods = ("_compile", "_edges", "_all_edges", "_row_edges")
    src = "".join(inspect.getsource(getattr(rp.KernelLsmPool, m)) for m in methods)
    read = set(re.findall(r"self\.(\w+)", src)) - set(methods)
    assert read <= rp.ROOT_COVERED | rp.ROOT_EXEMPT, read - rp.ROOT_COVERED - rp.ROOT_EXEMPT


# ---- C+D fold on ef84460a ------------------------------------------------------------------------


def test_the_header_uses_explicit_types_and_raises_on_an_unknown_one(monkeypatch):
    pool = B.make_reservoir(SEED)
    h = pool.header_digest()
    twin = copy.deepcopy(pool)
    twin.lam = np.float64(twin.lam)  # a numpy float and a Python float: one digest (C)
    twin.config = dict(twin.config, g=np.float32(twin.config["g"]))
    assert twin.header_digest() == h
    monkeypatch.setattr(type(pool._spec), "record", lambda self, lam: {"fps": [object()]})
    with pytest.raises(TypeError, match="header"):
        pool.header_digest()


def test_the_header_agrees_across_two_fresh_processes():
    import os
    import subprocess
    import sys

    code = "from snn_data_lake.engine import brain as B; print(B.make_reservoir(0).header_digest())"
    out = []
    for hashseed in ("1", "2"):
        env = dict(os.environ, PYTHONHASHSEED=hashseed)
        run = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, env=env)
        assert run.returncode == 0, run.stderr[-500:]
        out.append(run.stdout.strip())
    assert out[0] == out[1] == B.make_reservoir(0).header_digest()


def _ledger_rows():
    live = B.make_reservoir(SEED)
    rows = [_join(live, +1, 1), _join(live, -1, 2), _leave(live, rp.N), _join(live, +1, 3)]
    return live, rows


def _recomputed(pool):
    fresh = copy.deepcopy(pool)
    fresh._chunk_sums = None
    return fresh.structure_root()


def test_maintained_sums_equal_a_recompute_after_a_batched_replay_and_after_a_fallback():
    live, rows = _ledger_rows()
    pool = B.make_reservoir(SEED)
    pool.structure_root()
    pool.replay_structure(rows, pool_tag=TAG, batch=True)
    assert pool.batch_log[-1]["route"] == "batched"
    assert pool.structure_root() == _recomputed(pool) == live.structure_root()
    bad = [dict(r) for r in rows]
    bad[-1]["params"] = int(bad[-1]["params"]) ^ 1  # falls back, then the row-by-row refusal
    pool = B.make_reservoir(SEED)
    pool.structure_root()
    with pytest.raises(ValueError):
        pool.replay_structure(bad, pool_tag=TAG, batch=True)
    assert pool.batch_log[-1]["route"] == "row by row"
    assert pool.structure_root() == _recomputed(pool)


def test_whole_array_writers_restart_the_sums():
    """D: an encoder swap (PR 14) or a lesion rewrites a covered array; the maintained sums are
    restarted there, so the next scrub raises no false fault."""
    pool = B.make_reservoir(SEED)
    pool.structure_root()
    pool.replace_encoder(pool.w_in * 2.0)
    pool.scrub(range(len(pool._chunk_sums)))
    assert pool.structure_root() == _recomputed(pool)
    pool.lesion()
    pool.scrub(range(len(pool._chunk_sums)))
    assert pool.structure_root() == _recomputed(pool)


def _writers():
    """(module, function) pairs that assign a covered pool array: `self.<attr>` inside
    recurrent_pool, and `<name>.<attr>` on a variable named like a pool anywhere in src."""
    import ast
    import pathlib

    import snn_data_lake

    covered = {"pre", "w", "w_in", "_self_w", "_signs", "_model_ids", "_left", "_unit_ids"}
    found = set()
    root = pathlib.Path(snn_data_lake.__file__).parent
    for path in root.rglob("*.py"):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        mod = path.relative_to(root).as_posix()
        for fn in ast.walk(tree):
            if not isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)):
                continue
            for node in ast.walk(fn):
                targets = (
                    node.targets
                    if isinstance(node, ast.Assign)
                    else [node.target]
                    if isinstance(node, (ast.AugAssign, ast.AnnAssign))
                    else []
                )
                for t in targets:
                    for tt in t.elts if isinstance(t, ast.Tuple) else [t]:
                        base = tt
                        while isinstance(base, ast.Subscript):
                            base = base.value
                        if not (isinstance(base, ast.Attribute) and base.attr in covered):
                            continue
                        if not isinstance(base.value, ast.Name):
                            continue
                        name = base.value.id
                        if (name == "self" and mod == "reservoir/recurrent_pool.py") or (
                            "pool" in name or "reservoir" in name
                        ):
                            found.add(f"{mod}::{fn.name}")
    return found


def test_every_writer_of_a_covered_array_is_registered_with_a_disposition():
    assert _writers() == set(rp.ROOT_WRITERS), sorted(_writers() ^ set(rp.ROOT_WRITERS))
