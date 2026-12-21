"""Incremental compile r1 (docs/handoff/INCREMENTAL-COMPILE-DESIGN-1205.md, C+D confirmed
2026-12-05): a join or a leave patches only the touched rows' segments of the transaction copy's
table, byte-identical to a fresh full compile; a table-wide change falls back to the full compile,
logged; per-source-chunk edge-digest sums from the rows, the table and the patch agree, and a stray
edge, a stray+missing pair, a wrong weight or a wrong delay breaks them.
Library only: no live caller.
Written red first."""

import ast
import copy
import json
from pathlib import Path

import numpy as np
import pytest

from snn_data_lake.engine import brain as B
from snn_data_lake.growth.neuron_zoo import NeuronSpec
from snn_data_lake.reservoir import kernel_tick as kt
from snn_data_lake.reservoir import recurrent_pool as rp

SEED = 0
TAG = "brain.reservoir"
AUT = NeuronSpec(("lif", "autapse"), "mixed_r")
#: self edges at delays 1-3: bundles stay in flight across ticks
AUT3 = NeuronSpec(("lif", "autapse"), "mixed_r", autapse_delays=(1, 2, 3))
SRC = Path(__file__).resolve().parents[1] / "src" / "snn_data_lake"


def _make(p_parts=1, autapse=False):
    from snn_data_lake.instruments.g5_readout_cells import PD_POOL_CONFIG

    host = {"p_parts": p_parts}
    if autapse:
        host["neuron_models"] = AUT3 if autapse == 3 else AUT
    return rp.make_pool(
        "lsm", PD_POOL_CONFIG, B.reservoir_recording_seed(SEED), "carried", window=0, **host
    )


def _join_row(pool, sign, join_seed, model=None):
    encoder_row = rp.w_in(B.reservoir_recording_seed(SEED), pool.n + 1)[pool.n]
    row = pool.draw_join(sign, join_seed, encoder_row)
    if model is not None:
        row = dict(row, model=model, unit_crc=rp.unit_crc(row["sign"], row["encoder_row"], model))
    return dict(row, unit_id=join_seed, pool=TAG)


def _leave_row(pool, unit):
    return dict(pool.plan_leave(unit), unit_id=unit, pool=TAG)


def _same_table(a, b):
    assert a.n_units == b.n_units and a.max_delay == b.max_delay
    assert a.p_parts == b.p_parts and a.frac_bits == b.frac_bits
    assert sorted(a.bundles) == sorted(b.bundles)
    for key in a.bundles:
        for x, y in zip(a.bundles[key], b.bundles[key], strict=True):
            assert x.dtype == y.dtype == np.int64 and x.tobytes() == y.tobytes(), key
    assert a.by_pre == b.by_pre  # same lists, (partition, delay) order


def _patch_op(pool, op):
    """Apply `op` to `pool` (full compile, today's path) and patch a copy of the pre-op table from
    the touched rows; the patched copy must equal the full compile byte for byte."""
    before = copy.deepcopy(pool)
    syn = copy.deepcopy(before._syn)
    rec = op(pool)
    drop = (rec["unit"],) if rec["schema"] == rp.LEAVE_SCHEMA else ()
    patched, old, new = before._patched(
        syn, rec["rows_touched"], pool.pre, pool.w, pool._self_w, drop
    )
    _same_table(patched, pool._syn)
    return before, old, new


def _apply_join(row):
    def op(pool):
        row2 = dict(row, params=pool.apply_join(row, dry=True))
        return pool.apply_join(row2)

    return op


def _apply_leave(unit):
    def op(pool):
        row = _leave_row(pool, unit)
        return pool.apply_leave(dict(row, params=pool.apply_leave(row, dry=True)))

    return op


def _repoint_earlier(pool, row, earlier):
    """`row` with its first retargeted entry replaced by one the earlier join `earlier` re-pointed
    (an entry re-pointed twice: the chain case)."""
    cell = next(iter(sorted(pool._joined[earlier])))
    assert int(pool.pre[cell]) == earlier and np.sign(pool.w[cell]) == row["sign"]
    cells = [list(cell)] + [c for c in row["retargeted"][1:] if tuple(c) != cell]
    prior = [int(pool.pre[i, c]) for i, c in cells]
    return dict(row, retargeted=cells, prior=prior)


@pytest.mark.parametrize("p_parts", [1, 4])
@pytest.mark.parametrize("autapse", [False, True, 3])
def test_patch_equals_full_compile_on_join_and_leave_chains(p_parts, autapse):
    pool = _make(p_parts, autapse)
    model = "autapse" if autapse else None
    a = pool.n
    _patch_op(pool, _apply_join(_join_row(pool, +1, 1, model)))
    b = pool.n
    _patch_op(pool, _apply_join(_join_row(pool, +1, 2)))
    # a join re-pointing an entry an earlier join already re-pointed
    row = _repoint_earlier(pool, _join_row(pool, +1, 3, model), a)
    _patch_op(pool, _apply_join(row))
    _patch_op(pool, _apply_leave(a))  # a leave in the middle of the chain
    _patch_op(pool, _apply_join(_join_row(pool, -1, 4)))
    _patch_op(pool, _apply_leave(b))
    assert pool._joined[pool.n - 2][tuple(row["retargeted"][0])] == a


def test_patch_runs_on_the_copy_and_leaves_the_live_table_alone():
    pool = _make()
    live = copy.deepcopy(pool._syn)
    trial = copy.deepcopy(pool)
    rec = trial.apply_join(_join_row(trial, +1, 1))
    pool._patched(copy.deepcopy(pool._syn), rec["rows_touched"], trial.pre, trial.w, None)
    _same_table(pool._syn, live)


def _fly(pool):
    rng = np.random.default_rng(3)
    for _ in range(200):
        pool.step(rng.uniform(0.0, 1.5, pool.n))
        if pool.in_flight() is not None:
            return
    raise AssertionError("no self bundle in flight")


def test_a_spike_held_in_flight_across_a_join_and_a_leave_follows_the_full_compile():
    pool = _make(4, autapse=3)
    _fly(pool)
    flight = pool.in_flight()
    _patch_op(pool, _apply_join(_join_row(pool, +1, 1, "autapse")))
    assert pool.in_flight() is not None and np.array_equal(pool.in_flight(), flight)
    _fly(pool)
    _patch_op(pool, _apply_leave(pool.n - 1))


def test_a_patch_that_changes_an_in_flight_bundle_is_refused():
    pool = _make(autapse=3)
    _fly(pool)
    unit = int(pool.in_flight()[0, 1])
    self_w = pool._self_w.copy()
    self_w[unit] = -np.asarray(self_w[unit]) + 0.25  # the staged table re-weights a flying bundle
    with pytest.raises(ValueError, match="in-flight bundle"):
        pool._patched(copy.deepcopy(pool._syn), [unit], pool.pre, pool.w, self_w)


def test_table_wide_changes_refuse_the_patch_and_fall_back_logged(monkeypatch):
    pool = _make()
    syn = copy.deepcopy(pool._syn)
    edges = pool._row_edges([0])
    far = (edges[0], edges[1], edges[2], np.full(len(edges[3]), syn.max_delay + 1))
    with pytest.raises(kt.TableWideChange, match="max_delay"):
        kt.plan_patch(syn, [0], edges, far, pool.n, pool.frac_bits)
    with pytest.raises(kt.TableWideChange, match="frac_bits"):
        kt.plan_patch(syn, [0], edges, edges, pool.n, pool.frac_bits + 1)

    def wide(*_a, **_k):
        raise kt.TableWideChange("REFUSED: a delay above the table's max_delay (full compile)")

    monkeypatch.setattr(rp, "plan_patch", wide)
    trial = copy.deepcopy(pool)
    rec = trial.apply_join(_join_row(trial, +1, 1))
    out, _old, _new = pool._patched(syn, rec["rows_touched"], trial.pre, trial.w, None)
    _same_table(out, trial._syn)
    reason = "REFUSED: a delay above the table's max_delay (full compile)"
    assert pool.compile_log == [{"fallback": "full compile", "reason": reason}]


def test_a_staged_edge_outside_the_touched_rows_is_refused():
    pool = _make()
    w = pool.w.copy()
    w[5, 0] += 0.5
    with pytest.raises(ValueError, match="not a touched target"):
        kt.plan_patch(
            pool._syn,
            [4],
            pool._row_edges([4]),
            pool._row_edges([5], pool.pre, w),
            pool.n,
            pool.frac_bits,
        )


@pytest.mark.parametrize("autapse", [False, True, 3])
def test_maintained_edge_sums_follow_the_patch_and_agree_with_rows_and_table(autapse):
    pool = _make(autapse=autapse)
    sums = pool.table_check()
    a = pool.n
    for make_op in (
        lambda: _apply_join(_join_row(pool, +1, 1, "autapse" if autapse else None)),
        lambda: _apply_join(_join_row(pool, -1, 2)),
        lambda: _apply_leave(a),
    ):
        _before, old, new = _patch_op(pool, make_op())
        sums = rp.patch_edge_sums(sums, old, new, pool.frac_bits)
        assert pool.table_check(maintained=sums) == sums
    with pytest.raises(ValueError, match="maintained"):
        pool.table_check(maintained={0: 1})


def _corrupt(pool, how):
    syn = pool._syn
    key = sorted(syn.bundles)[0]
    posts, qs = syn.bundles[key]
    if how == "stray":  # an extra entry the rows never list
        syn.bundles[key] = (np.append(posts, posts[0]), np.append(qs, qs[0]))
    elif how == "moved":  # a stray + missing pair: same count, one entry from another source
        other = next(
            k
            for k in sorted(syn.bundles)
            if k[0] != key[0]
            and k[1:] == key[1:]
            and k[0] // rp.CHUNK_ROWS == key[0] // rp.CHUNK_ROWS
        )
        syn.bundles[key] = (posts[1:], qs[1:])
        op, oq = syn.bundles[other]
        order = np.argsort(np.append(op, posts[0]), kind="stable")
        syn.bundles[other] = (np.append(op, posts[0])[order], np.append(oq, qs[0])[order])
    elif how == "weight":
        syn.bundles[key] = (posts, qs + np.eye(1, len(qs), 0, dtype=np.int64)[0])
    elif how == "delay":
        syn.bundles[(key[0], key[1], key[2] + 1)] = syn.bundles.pop(key)


@pytest.mark.parametrize("how", ["stray", "moved", "weight", "delay"])
def test_the_boot_check_sees_a_table_that_disagrees_with_the_rows(how):
    pool = _make()
    pool.table_check()
    _corrupt(pool, how)
    with pytest.raises(ValueError, match="disagrees with the rows"):
        pool.table_check()


def test_equal_entries_add_twice_and_never_cancel():
    one = rp.edge_sums(([3], [4], [0.5], [1]), 12)
    two = rp.edge_sums(([3, 3], [4, 4], [0.5, 0.5], [1, 1]), 12)
    assert two[0] == (2 * one[0]) % rp.ROOT_MOD and two != one


def test_compile_bundles_is_unchanged_by_the_shared_helpers():
    """The refactor that shares the refusals and the quantisation (P2) leaves the compile's bytes
    and refusals as they were."""
    pool = _make(4, autapse=3)
    edges = pool._all_edges()
    a = kt.Synapses(*edges, pool.n, 4, pool.frac_bits, max_delay=3)
    q = np.rint(np.asarray(edges[2]) * (1 << pool.frac_bits)).astype(np.int64)
    assert sum(len(v[0]) for v in a.bundles.values()) == len(q)
    with pytest.raises(ValueError, match="parallel"):
        kt.compile_bundles([0], [0, 1], [0.1], [1], 2, 1, 12)
    with pytest.raises(ValueError, match="out of range"):
        kt.compile_bundles([0], [2], [0.1], [1], 2, 1, 12)
    with pytest.raises(ValueError, match="start at 1"):
        kt.compile_bundles([0], [1], [0.1], [0], 2, 1, 12)
    with pytest.raises(ValueError, match="exceeds max_delay"):
        kt.compile_bundles([0], [1], [0.1], [3], 2, 1, 12, max_delay=2)


#: every read of a table's `bundles` that walks it in dict order, with why order cannot matter
ORDER_FREE_BUNDLE_WALKS = {
    "growth/h01_ingest.py": "out-degree sums per pre, then sorted",
    "reservoir/kernel_tick.py": "compile_bundles builds by_pre from its own fresh dict",
    "growth/feed_readout.py": "fixed_point_check concatenates every bundle, then np.sort",
    # G11 fast restart 2026-12-21: table_edge_sums batches bundles into additive (mod 2^256) sums;
    # _live_edges/_edges_crc read bundles in dict order before a full sort (order-free values)
    "reservoir/recurrent_pool.py": "table_edge_sums: additive sums; live edges: sorted after",
}


def test_no_consumer_walks_a_table_in_dict_order():
    """The patch may leave `bundles` in another insertion order than a full compile (by_pre is kept
    in order). So every walk over `.bundles` outside `sorted(...)` is in the allow list above."""
    found = set()
    for path in SRC.rglob("*.py"):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            target = None
            if isinstance(node, ast.For):
                target = node.iter
            elif isinstance(node, ast.comprehension):
                target = node.iter
            if target is None:
                continue
            base = (
                target.func.value
                if (
                    isinstance(target, ast.Call)
                    and isinstance(target.func, ast.Attribute)
                    and target.func.attr in ("items", "keys", "values")
                )
                else target
            )
            name = base.attr if isinstance(base, ast.Attribute) else getattr(base, "id", None)
            if name == "bundles":
                found.add(path.relative_to(SRC).as_posix())  # "/" on win32 too
    assert found <= set(ORDER_FREE_BUNDLE_WALKS), found - set(ORDER_FREE_BUNDLE_WALKS)


def test_rows_carry_rows_touched_that_cover_every_changed_edge():
    """The patch's input is the apply path's derived rows_touched: a JSON round trip keeps it."""
    pool = _make()
    rec = pool.apply_join(_join_row(pool, +1, 1))
    assert json.loads(json.dumps(rec["rows_touched"])) == rec["rows_touched"]


def test_old_edges_that_miss_an_entry_into_a_touched_target_are_refused():
    """C (low on 2490c3d8): plan_patch checks the caller passed every old edge into the targets."""
    pool = _make()
    old = pool._row_edges([4])
    short = tuple(x[1:] for x in old)
    with pytest.raises(ValueError, match="old edges passed"):
        kt.plan_patch(pool._syn, [4], short, old, pool.n, pool.frac_bits)


# ---- (e) as agreed (C+D 2026-12-05 ~21:50Z): numpy growth instead of the list round trips -------


def test_grow_array_equals_the_list_round_trip_byte_for_byte():
    from snn_data_lake.growth.growable import grow_array, grow_rows, grow_vector

    rng = np.random.default_rng(0)
    pre = rng.integers(0, 256, (256, 8)).astype(np.int64)
    w = rng.normal(size=(256, 8))
    w[0, 0] = -0.0
    for a, dtype in ((pre, np.int64), (w, np.float64)):
        ref = np.array(grow_rows(a.tolist(), 257), dtype=dtype)
        got = grow_array(a, 257)
        assert got.dtype == ref.dtype and got.tobytes() == ref.tobytes()
    for vec, fill in ((rng.normal(size=256), 0.5), (rng.integers(0, 9, 256), 3)):
        ref = np.array(grow_vector(vec.tolist(), 257, fill=fill), dtype=vec.dtype)
        assert grow_array(vec, 257, fill=fill).tobytes() == ref.tobytes()
    s = rng.random(256) < 0.5
    ref = np.array(grow_vector(s.tolist(), 257, fill=False), dtype=bool)
    assert grow_array(s, 257, fill=False).tobytes() == ref.tobytes()
    with pytest.raises(ValueError, match="monotone"):
        grow_array(w, 10)


@pytest.mark.parametrize("autapse", [False, 3])
def test_a_join_grows_every_array_as_the_list_round_trip_did(autapse):
    """The joined pool's arrays and runtime equal the old list-round-trip growth byte for byte."""
    from snn_data_lake.growth.growable import grow_rows, grow_vector

    pool = _make(2, autapse)
    if autapse:
        _fly(pool)
    else:
        rng = np.random.default_rng(1)
        for _ in range(5):
            pool.step(rng.uniform(0.0, 1.5, pool.n))
    old = copy.deepcopy(pool)
    n = pool.n
    row = _join_row(pool, +1, 1, "autapse" if autapse else None)
    pool.apply_join(row)
    ref_pre = np.array(grow_rows(old.pre.tolist(), n + 1), dtype=np.int64)
    ref_pre[n] = row["pre_row"]
    for i, c in row["retargeted"]:
        ref_pre[i, c] = n
    assert pool.pre.tobytes() == ref_pre.tobytes()
    ref_w_in = np.array(grow_rows(old.w_in.tolist(), n + 1), dtype=np.float64)
    ref_w_in[n] = row["encoder_row"]
    assert pool.w_in.tobytes() == ref_w_in.tobytes()
    for key, a in old._kt.state.arrays.items():
        got = pool._kt.state.arrays[key]
        ref = np.array(grow_vector(a.tolist(), n + 1, fill=got[n].item()), dtype=a.dtype)
        assert got.tobytes() == ref.tobytes(), key
    for part in range(old.p_parts):
        ref = np.array(
            grow_vector(old._kt._acc[part].tolist(), n + 1), dtype=old._kt._acc[part].dtype
        )
        assert pool._kt._acc[part].tobytes() == ref.tobytes()
    ref_s = np.array(grow_vector(old._s.tolist(), n + 1, fill=False), dtype=bool)
    assert pool._s.tobytes() == ref_s.tobytes() and pool._s.dtype == bool


# ---- (i) shared read-only bundle arrays in copies (C+D 2026-12-05 ~22:00Z) ----------------------


def test_every_compiled_and_patched_bundle_array_is_read_only():
    pool = _make(2, autapse=3)
    for posts, qs in pool._syn.bundles.values():
        assert not posts.flags.writeable and not qs.flags.writeable
    with pytest.raises(ValueError, match="read-only"):
        next(iter(pool._syn.bundles.values()))[0][0] = 7
    trial = copy.deepcopy(pool)
    rec = trial.apply_join(_join_row(trial, +1, 1, "autapse"))
    syn, _o, _n = pool._patched(
        copy.deepcopy(pool)._syn, rec["rows_touched"], trial.pre, trial.w, trial._self_w
    )
    assert all(not a.flags.writeable for v in syn.bundles.values() for a in v)


def test_a_held_then_dropped_transaction_leaves_the_live_table_byte_identical():
    pool = _make(2, autapse=3)
    _fly(pool)
    live = {k: (p.tobytes(), q.tobytes()) for k, (p, q) in pool._syn.bundles.items()}
    by_pre = {p: list(v) for p, v in pool._syn.by_pre.items()}
    trial = copy.deepcopy(pool)  # the transaction copy shares the read-only arrays
    rec = trial.apply_join(_join_row(trial, +1, 1, "autapse"))  # full compile on the copy
    trial._patched(trial._syn, rec["rows_touched"], trial.pre, trial.w, trial._self_w)
    held = copy.deepcopy(trial)
    held.apply_leave(_leave_row(held, held.n - 1))
    del trial, held  # dropped
    assert {k: (p.tobytes(), q.tobytes()) for k, (p, q) in pool._syn.bundles.items()} == live
    assert pool._syn.by_pre == by_pre and pool._syn.n_units == pool.n


#: handoff runners scanned beside src (C): in-place writes to a bundle array
RUNNER_DIRS = ("docs/handoff",)


def test_no_source_writes_into_a_bundle_array_in_place():
    """C's static scan: an assignment or augmented assignment whose target subscripts something
    reached through `.bundles` (e.g. `syn.bundles[k][1][0] += 1`). Limit: a write through a name
    bound from a bundle earlier is not seen statically; the read-only flag raises on it at run
    time."""
    roots = [SRC] + [SRC.parents[1] / d for d in RUNNER_DIRS]
    found = []
    for root in roots:
        for path in root.rglob("*.py"):
            try:
                tree = ast.parse(path.read_text(encoding="utf-8"))
            except SyntaxError:
                continue
            for node in ast.walk(tree):
                targets = (
                    node.targets
                    if isinstance(node, ast.Assign)
                    else [node.target]
                    if isinstance(node, ast.AugAssign)
                    else []
                )
                for t in targets:
                    if isinstance(t, ast.Subscript) and isinstance(t.value, ast.Subscript):
                        if ".bundles" in ast.unparse(t.value):
                            found.append(f"{path}:{node.lineno}")
    assert not found, found


# ---- wiring (own sha): joins and leaves patch; a restart starts and checks the edge sums -------


def test_live_joins_and_leaves_patch_and_match_a_fresh_compile(monkeypatch):
    pool = _make(2, autapse=3)
    _fly(pool)
    calls = []
    real = rp.KernelLsmPool._compile
    monkeypatch.setattr(
        rp.KernelLsmPool, "_compile", lambda self, *a, **k: calls.append(1) or real(self, *a, **k)
    )
    a = pool.n
    pool.apply_join(dict(_join_row(pool, +1, 1, "autapse")))
    pool.apply_join(dict(_join_row(pool, -1, 2)))
    _fly(pool)
    pool.apply_leave(_leave_row(pool, a))
    assert calls == [] and pool.compile_log == []  # no full compile on the live path
    monkeypatch.undo()
    _same_table(pool._syn, pool._compile())
    assert pool._kt.syn is pool._syn


def test_a_restart_replay_checks_the_table_and_the_maintained_sums_follow_live_joins():
    live = _make()
    rows = []
    for sign, seed in ((+1, 1), (-1, 2)):
        row = _join_row(live, sign, seed)
        row = dict(row, params=live.apply_join(row, dry=True))
        live.apply_join(row)
        rows.append(json.loads(json.dumps({"kind": "join", **row})))
    for batch in (False, True):
        fresh = _make()
        assert fresh._edge_sums is None
        fresh.replay_structure(rows, pool_tag=TAG, batch=batch)
        assert fresh._edge_sums == fresh.table_check()
        unit = fresh.n - 1
        fresh.apply_leave(_leave_row(fresh, unit))
        fresh.apply_join(_join_row(fresh, +1, 3))
        assert fresh.table_check(maintained=fresh._edge_sums) == fresh._edge_sums


def test_a_restart_refuses_a_table_that_disagrees_with_its_rows():
    """A stray entry the rows never list: the restart's check refuses it by name. (Until the G11
    fast join, 2026-12-17, a join row's params fingerprint read the staged table and refused first;
    it now reads the rows, so the table check after the replay is the one that refuses.)"""
    pool = _make()
    _corrupt_table(pool._syn)
    with pytest.raises(ValueError, match="disagrees with the rows"):
        pool.replay_structure([], pool_tag=TAG, batch=False)
    trial = _make()
    row = _join_row(trial, +1, 1)
    row = dict(row, params=trial.apply_join(row, dry=True))
    _corrupt_table(trial._syn)
    with pytest.raises(ValueError, match="disagrees with the rows"):
        trial.replay_structure([{"kind": "join", **row}], pool_tag=TAG, batch=False)


def test_a_synapses_table_holds_only_the_fields_share_table_copies():
    """D (low on 38c56967): share_table is copy.copy plus a fresh bundles dict and by_pre lists, so
    a mutable attribute added to Synapses later would be shared silently; pin the field set."""
    pool = _make()
    assert set(vars(pool._syn)) == {
        "n_units",
        "p_parts",
        "frac_bits",
        "max_delay",
        "bundles",
        "by_pre",
    }


def _corrupt_table(syn):
    key = sorted(syn.bundles)[0]
    posts, qs = syn.bundles[key]
    syn.bundles[key] = (np.append(posts, posts[0]), np.append(qs, qs[0]))
