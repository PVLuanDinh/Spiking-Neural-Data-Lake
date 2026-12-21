"""Property test of the reservoir's restart (P4b; PLAN-FINAL rows G3 and G11), dated 2026-12-21.

The example tests each pin one hand-picked history (test_pool_structure_root.py: 3 joins and a
leave; test_join_determinism_n.py: one sleep's batch of joins). This one draws many short
histories from a seeded program generator, mixing what the live pool does in any order: percepts
(ticks), joins of either sign (coin on), a leave, the first structure_root call (which starts the
maintained sums), and a save/restore (reservoir_carrier -> JSON -> restore_reservoir). After
every step it checks:

  * the maintained structure root equals a full recompute, and the scrub of every chunk passes;
  * the maintained edge sums, when on, agree with the rows and the compiled table (table_check);
  * the program runs in lockstep on a never-restored twin: after every step the two are equal in
    behaviour (continuation and params fingerprints, structure root, every covered row, join and
    leave history, unit ids, model ids, boundary, the leave plans) and tick the same percepts to
    the same spikes. A restore replaces only one of the two, so a restore that is consistent with
    itself but wrong (reviewer C's plant: one restored unit's recorded prior source moved) shows up
    at a later step; the program continues on the RESTORED pool;
  * a pool with a leave is refused by name at save (the record has no leave row, brain.py).

Why a generator and not the Hypothesis library: installing a package on the PC wipes the battery's
pytest-testmon data (the next battery is a full run, which only the owner may ask for; rule of
2026-12-13), and Hypothesis >= 6.171 ships a native part with no cp315t wheel. Research basis:
/mnt/project-files/research-1221/TESTING-METHODS.md (stateful property testing). A failure names
the program seed and its steps, so it replays with `_run(seed)`.
"""

import copy
import functools
import json

import numpy as np
import pytest

from snn_data_lake.engine import brain as B
from snn_data_lake.reservoir import recurrent_pool as rp

SEED = 0
TAG = "brain.reservoir"
PROGRAMS = 24  # dev programs, seeds 0..23 of this generator; no counted claim
STEPS = 10
STEP_KINDS = ("percept", "join+", "join-", "root", "leave", "restore")


def _program(seed):
    """The steps of program `seed`: STEPS kinds drawn uniformly (a restore may come first)."""
    rng = np.random.default_rng([2026_12_21, seed])
    return [STEP_KINDS[i] for i in rng.integers(len(STEP_KINDS), size=STEPS)]


def _join(pool, sign, join_seed):
    encoder_row = rp.w_in(B.reservoir_recording_seed(SEED), pool.n + 1)[pool.n]
    row = dict(pool.draw_join(sign, join_seed, encoder_row), unit_id=join_seed, pool=TAG)
    row["params"] = pool.apply_join(row, dry=True)
    pool.apply_join(row)


def _leave(pool, unit, unit_id):
    row = dict(pool.plan_leave(unit), unit_id=unit_id, pool=TAG)
    row["params"] = pool.apply_leave(row, dry=True)
    pool.apply_leave(row)


def _root(pool):
    return copy.deepcopy(pool).structure_root()  # on a copy: never starts the maintained sums


def _rows_json(rows):
    return json.dumps(rows, default=lambda o: o.tolist(), sort_keys=True)


def _same(a, b):
    """Pools equal in behaviour: continuation and params fingerprints, structure root, every
    covered row, the join/leave history the leave plans read, unit and model ids, boundary.
    Side-effect free."""
    assert a.n == b.n
    assert a.fingerprint() == b.fingerprint(), "fingerprint"
    assert a.params_fingerprint() == b.params_fingerprint(), "params fingerprint"
    assert _root(a) == _root(b), "structure root"
    for name in ("pre", "w", "w_in", "signs"):
        x, y = getattr(a, name), getattr(b, name)
        assert x.dtype == y.dtype and np.array_equal(x, y), name
    assert a._joined == b._joined, "_joined"
    assert a._left == b._left, "_left"
    assert a._unit_ids == b._unit_ids, "_unit_ids"
    assert a.n0 == b.n0 and a.count == b.count, "n0/count"
    assert np.array_equal(a._model_ids, b._model_ids), "model ids"
    assert a.boundary == b.boundary, "boundary"
    assert _rows_json(a.joins) == _rows_json(b.joins), "joins history"


def _raster(pool, seed, count=4):
    seen, observer = [], pool.observer
    pool.observer = lambda _, activity: seen.append(np.asarray(activity).copy())
    try:
        for x in rp.random_percepts(seed, count):
            pool.percept(x)
    finally:
        pool.observer = observer
    return np.array(seen)


def _check_root(pool):
    """The maintained sums, when on: the structure root equals a full recompute and the scrub of
    every chunk passes; the edge sums agree with the rows and the compiled table."""
    if pool._chunk_sums is not None:
        fresh = copy.deepcopy(pool)
        fresh._chunk_sums = None
        assert fresh.structure_root() == pool.structure_root(), "maintained root != recompute"
        pool.scrub(range(len(pool._chunk_sums)))
    if pool._edge_sums is not None:
        pool.table_check(pool._edge_sums)


def _restore(pool):
    rec = json.loads(json.dumps(B.reservoir_carrier(pool, SEED, pool.count)))
    restored, ticks = B.restore_reservoir(rec, SEED)
    assert ticks == pool.count
    return restored


def _twin_check(ref, pool):
    _same(ref, pool)
    a, b = copy.deepcopy(ref), copy.deepcopy(pool)
    np.testing.assert_array_equal(_raster(a, 77), _raster(b, 77))
    _same(a, b)


@functools.cache  # the coverage red reads the same runs the per-program tests made
def _run(seed):
    """Run program `seed`; returns (steps, counts of each outcome): every step kind that did
    something, `restore_ok` (a pool holding joins came back from its record), `restore_refused`
    (refused at save) and `join_after_restore` (a join on a pool restored with joins)."""
    steps = _program(seed)
    done = dict.fromkeys((*STEP_KINDS, "restore_ok", "restore_refused", "join_after_restore"), 0)
    ref, pool = B.make_reservoir(SEED), B.make_reservoir(SEED)  # ref is never restored
    joined, left, restored_grown = {}, set(), False
    for i, kind in enumerate(steps):
        where = f"program {seed} step {i} ({kind}) of {steps}"
        try:
            if kind == "percept":
                for p in (ref, pool):
                    for x in rp.random_percepts(1000 * seed + i, 2):
                        p.percept(x)
            elif kind in ("join+", "join-"):
                join_seed = 100_000 + 100 * seed + i
                for p in (ref, pool):
                    _join(p, 1 if kind == "join+" else -1, join_seed)
                joined[pool.n - 1] = join_seed  # pool index -> the join row's unit_id
                done["join_after_restore"] += restored_grown
            elif kind == "root":
                ref.structure_root()
                pool.structure_root()
            elif kind == "leave":
                alive = [u for u in joined if u not in left]
                if not alive:
                    continue
                unit = alive[i % len(alive)]
                assert ref.plan_leave(unit) == pool.plan_leave(unit), "leave plan"
                for p in (ref, pool):
                    _leave(p, unit, joined[unit])
                left.add(unit)
            elif left:
                # refused by name at save: the record has no leave row (brain.py). When the record
                # carries leave rows, this branch becomes a real restore.
                with pytest.raises(ValueError, match="cannot carry its join rows"):
                    B.reservoir_carrier(pool, SEED, pool.count)
                done["restore_refused"] += 1
            else:
                pool = _restore(pool)
                if pool.n > rp.N:
                    done["restore_ok"] += 1
                    restored_grown = True
            done[kind] += 1
            for p in (ref, pool):
                _check_root(p)
            _twin_check(ref, pool)
        except AssertionError as e:
            raise AssertionError(f"{where}: {e}") from e
    return steps, done


@pytest.mark.parametrize("seed", range(PROGRAMS))
def test_any_history_restores_byte_for_byte_and_keeps_its_root(seed):
    _run(seed)


def test_the_programs_reach_every_step_kind_and_restore_a_grown_pool_then_grow_it():
    """Coverage red: the drawn programs together exercise every step kind, restore a pool that
    holds joins at least once, join onto such a restored pool at least once, and refuse a pool with
    a leave at save at least once (a refusal never counts as a restore)."""
    totals = {}
    for seed in range(PROGRAMS):
        for k, v in _run(seed)[1].items():
            totals[k] = totals.get(k, 0) + v
    assert all(totals.values()), totals


def test_the_root_check_sees_one_bumped_chunk_sum():
    """Planted: a maintained chunk sum off by one fails both the recompute check and the scrub."""
    pool = B.make_reservoir(SEED)
    _join(pool, 1, 100_001)
    pool.structure_root()
    _check_root(pool)
    pool._chunk_sums[0] = (pool._chunk_sums[0] + 1) % rp.ROOT_MOD
    with pytest.raises(AssertionError, match="recompute"):
        _check_root(pool)
    with pytest.raises(ValueError, match="scrub mismatch"):
        pool.scrub([0])


def test_the_comparison_sees_one_ulp_in_one_joined_weight():
    """Planted: the byte-equality the restore check uses fires on the smallest join difference."""
    pool = B.make_reservoir(SEED)
    _join(pool, 1, 100_001)
    twin = copy.deepcopy(pool)
    w = twin.w.copy()
    w[rp.N, 0] = np.nextafter(w[rp.N, 0], np.inf)
    twin.w = w
    with pytest.raises(AssertionError):
        _same(pool, twin)
