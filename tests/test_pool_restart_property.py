"""Property test of the reservoir's restart (P4b; PLAN-FINAL rows G3 and G11), dated 2026-12-21.

The example tests each pin one hand-picked history (test_pool_structure_root.py: 3 joins and a
leave; test_join_determinism_n.py: one sleep's batch of joins). This one draws many short
histories from a seeded program generator, mixing what the live pool does in any order: percepts
(ticks), joins of either sign (coin on), a leave, the first structure_root call (which starts the
maintained sums), and a save/restore (reservoir_carrier -> JSON -> restore_reservoir). After
every step it checks:

  * the maintained structure root equals a full recompute, and the scrub of every chunk passes;
  * a restore reproduces the pool byte for byte (continuation fingerprint, params fingerprint,
    structure root, every covered row), then both tick the same percepts to the same spikes; the
    program continues on the RESTORED pool, so later joins run on a pool restored from a record;
  * a pool with a leave is refused by name at save (the record has no leave row, brain.py).

Why a generator and not the Hypothesis library: installing a package on the PC wipes the battery's
pytest-testmon data (the next battery is a full run, which only the owner may ask for; rule of
2026-12-13), and Hypothesis >= 6.171 ships a native part with no cp315t wheel. Research basis:
/mnt/project-files/research-1221/TESTING-METHODS.md (stateful property testing). A failure names
the program seed and its steps, so it replays with `_run(seed)`.
"""

import copy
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
    """The steps of program `seed`: STEPS kinds drawn uniformly, each restore preceded by work."""
    rng = np.random.default_rng([2026_12_21, seed])
    return [STEP_KINDS[i] for i in rng.integers(len(STEP_KINDS), size=STEPS)]


def _join(pool, sign, join_seed):
    encoder_row = rp.w_in(B.reservoir_recording_seed(SEED), pool.n + 1)[pool.n]
    row = dict(pool.draw_join(sign, join_seed, encoder_row), unit_id=join_seed, pool=TAG)
    row["params"] = pool.apply_join(row, dry=True)
    pool.apply_join(row)


def _leave(pool, unit):
    row = dict(pool.plan_leave(unit), unit_id=unit, pool=TAG)
    row["params"] = pool.apply_leave(row, dry=True)
    pool.apply_leave(row)


def _same(a, b):
    """Byte-equal pools: continuation and params fingerprints, structure root, every covered row."""
    assert a.n == b.n
    assert a.fingerprint() == b.fingerprint()
    assert a.params_fingerprint() == b.params_fingerprint()
    assert a.structure_root() == b.structure_root()
    for name in ("pre", "w", "w_in", "signs"):
        x, y = getattr(a, name), getattr(b, name)
        assert x.dtype == y.dtype and np.array_equal(x, y), name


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
    if pool._chunk_sums is None:
        return
    fresh = copy.deepcopy(pool)
    fresh._chunk_sums = None
    assert fresh.structure_root() == pool.structure_root(), "maintained root != recompute"
    pool.scrub(range(len(pool._chunk_sums)))


def _restore(pool):
    rec = json.loads(json.dumps(B.reservoir_carrier(pool, SEED, pool.count)))
    restored, ticks = B.restore_reservoir(rec, SEED)
    assert ticks == pool.count
    _same(pool, restored)
    a, b = copy.deepcopy(pool), copy.deepcopy(restored)
    np.testing.assert_array_equal(_raster(a, 77), _raster(b, 77))
    _same(a, b)
    return restored


def _run(seed):
    """Run program `seed`; returns (steps, counts of each step that did something)."""
    steps, done = _program(seed), dict.fromkeys(STEP_KINDS, 0)
    pool, joined, left = B.make_reservoir(SEED), [], set()
    for i, kind in enumerate(steps):
        where = f"program {seed} step {i} ({kind}) of {steps}"
        try:
            if kind == "percept":
                for x in rp.random_percepts(1000 * seed + i, 2):
                    pool.percept(x)
            elif kind in ("join+", "join-"):
                _join(pool, 1 if kind == "join+" else -1, 100_000 + 100 * seed + i)
                joined.append(pool.n - 1)
            elif kind == "root":
                pool.structure_root()
            elif kind == "leave":
                alive = [u for u in joined if u not in left]
                if not alive:
                    continue
                unit = alive[i % len(alive)]
                _leave(pool, unit)
                left.add(unit)
            elif left:  # restore of a pool with a leave: refused by name at save
                with pytest.raises(ValueError, match="cannot carry its join rows"):
                    B.reservoir_carrier(pool, SEED, pool.count)
            else:
                pool = _restore(pool)
            done[kind] += 1
            _check_root(pool)
        except AssertionError as e:
            raise AssertionError(f"{where}: {e}") from e
    return steps, done


@pytest.mark.parametrize("seed", range(PROGRAMS))
def test_any_history_restores_byte_for_byte_and_keeps_its_root(seed):
    _run(seed)


def test_the_programs_reach_every_step_kind_and_a_restore_after_joins():
    """Coverage red: the drawn programs together exercise every step, and at least one restore
    follows a join (so a record carrying join rows is restored and then grown further)."""
    totals = dict.fromkeys(STEP_KINDS, 0)
    restore_after_join = False
    for seed in range(PROGRAMS):
        steps, done = _program(seed), _run(seed)[1]
        for k, v in done.items():
            totals[k] += v
        first_join = next((i for i, s in enumerate(steps) if s.startswith("join")), None)
        if first_join is not None and "restore" in steps[first_join:] and done["restore"]:
            restore_after_join = True
    assert all(totals.values()), totals
    assert restore_after_join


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
