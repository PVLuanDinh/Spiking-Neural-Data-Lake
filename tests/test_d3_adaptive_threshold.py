"""D3 Change B (PREREG docs/handoff/design-rows/D3/PREREG.md section 2, A3 formula, A5 refusals),
restored 2026-12-05 under the P8 amendment (null record specs/022-unified-brain-arc/evidence/
d3-per-tick-null-record.md; kept off every live path until its 10x re-test):
the opt-in pool-level threshold thr_q = max(1, (S * c_q) // (n << 16)), S = sum over units of
|acc + ext_q| read before the tick, set on every tick. Experiment-only (A2): the constant host stays
the default, byte for byte. Written red first."""

import copy

import numpy as np
import pytest

from snn_data_lake.gates.replay_gate import capture, restore
from snn_data_lake.reservoir import recurrent_pool as rp

C_Q = 99454  # round(2**16 / 0.65896), the PREREG's engine k; a placeholder until k is re-measured
CONFIG = {"k": 8, "w": 0.25, "lambda": 0.9, "g": 4, "T_in": 1}


def _pool(thr_c_q=C_Q, **kw):
    return rp.make_pool("lsm", CONFIG, rp.DEV_SEED, "carried", window=0, thr_c_q=thr_c_q, **kw)


def _drives(count, seed=7, scale=1.0):
    rng = np.random.default_rng(seed)
    return [scale * rp.drive(rp.w_in(rp.DEV_SEED), rng.random(rp.N_IN)) for _ in range(count)]


def _expected_thr(pool, u):
    ext_q = pool._quantize_drive(pool.g * np.asarray(u))
    s = int(np.sum(np.abs(pool.acc + ext_q)))
    thr_q = max(1, (s * C_Q) // (pool.n << 16))
    return np.float32(thr_q / 2**pool.frac_bits)


def test_each_tick_sets_the_threshold_from_this_ticks_drive():
    pool = _pool()
    for u in _drives(12):
        want = _expected_thr(pool, u)
        pool.step(u)
        thr = pool._kt.state.arrays["thr"]
        assert thr.dtype == np.float32 and np.all(thr == want), (thr[0], want)


def test_the_threshold_moves_with_the_drive_scale():
    lo, hi = _pool(), _pool()
    for u in _drives(6):
        lo.step(0.3 * u)
        hi.step(3.0 * u)
    assert hi._kt.state.arrays["thr"][0] > 5 * lo._kt.state.arrays["thr"][0]


def test_a_zero_drive_floors_the_threshold_at_one_quantum():
    pool = _pool()
    pool.step(np.zeros(pool.n))
    assert pool._kt.state.arrays["thr"][0] == np.float32(1 / 2**pool.frac_bits)


def test_a_drive_past_the_float32_exact_bound_is_refused():
    pool = _pool()
    with pytest.raises(ValueError, match="REFUSED"):
        pool.step(np.full(pool.n, 1e5))


@pytest.mark.parametrize("bad", [0, -1, 1.5, True, "99454"])
def test_a_degenerate_or_non_int_c_q_is_refused(bad):
    with pytest.raises(ValueError, match="REFUSED"):
        _pool(thr_c_q=bad)


def test_the_rule_is_independent_of_partitions_and_threads():
    a, b = _pool(p_parts=1, threads=1), _pool(p_parts=8, threads=4)
    for u in _drives(40):
        assert np.array_equal(a.step(u), b.step(u))
    assert a.fingerprint() == b.fingerprint()


def test_the_constant_host_is_unchanged_and_policies_tell_them_apart():
    const, adapt = _pool(thr_c_q=None), _pool()
    assert "thr_c_q" not in const.host_policy()
    assert const.host_policy() == rp.KernelLsmPool.lineage_policy(CONFIG)
    assert adapt.host_policy() == {**const.host_policy(), "thr_c_q": C_Q}
    for u in _drives(5):
        const.step(u)
    assert np.all(const._kt.state.arrays["thr"] == np.float32(rp.LSM_THRESH))


def test_an_adaptive_pool_snapshots_and_resumes_byte_identically():
    pool = _pool()
    drives = _drives(30)
    for u in drives[:12]:
        pool.step(u)
    snap = capture(pool._kt, {})
    twin = copy.deepcopy(pool)
    tail = [pool.step(u).tobytes() for u in drives[12:]]
    fresh = _pool()
    restore(snap, fresh._kt)
    fresh._s = twin._s.copy()
    assert [fresh.step(u).tobytes() for u in drives[12:]] == tail
    assert [twin.step(u).tobytes() for u in drives[12:]] == tail


def test_the_float_twin_follows_the_same_rule():
    base = _pool(thr_c_q=None)
    twin = rp._ForwardTwin(
        base.pre, base.w, base.config, "carried", base.w_in, window=0, thr_c_q=C_Q
    )
    twin.reset_carriers()
    u = np.full(twin.n, 0.5)  # first tick: nothing in flight, so S = sum |ext_q|
    ext_q = base._quantize_drive(twin.g * u)
    want = max(1, (int(np.sum(np.abs(ext_q))) * C_Q) // (twin.n << 16))
    twin.step(u)
    assert np.all(twin._kt.state.arrays["thr"] == np.float32(want / 2**twin.frac_bits))


def test_a_pool_refusal_on_the_live_path_is_named_not_only_counted():
    """Reviewer D: the float-bound refusal raises inside the pool's step and Brain._drive_reservoir
    catches it; the brain must name the reason, so a large drive cannot quietly stop the pool."""
    from snn_data_lake.engine.brain import make_brain, make_reservoir
    from snn_data_lake.substrate.home import throwaway_home

    with throwaway_home():
        b = make_brain(seed=0, persist=False)
        try:
            base = make_reservoir(0)
            b.reservoir = rp.KernelLsmPool(
                base.pre, base.w, base.config, "carried", base.w_in, window=0, thr_c_q=C_Q
            )
            b.reservoir.reset_carriers()
            before = b.state()
            b._drive_reservoir(np.full(rp.N_IN, 1e5))
            after = b.state()
        finally:
            b.close()
    assert after["reservoir_refusals"] == before["reservoir_refusals"] + 1
    assert "float32 bound" in after["reservoir_last_refusal"], after["reservoir_last_refusal"]


def test_the_mean_is_over_live_units_so_a_left_unit_does_not_lower_the_threshold():
    """Reviewer D: N counts units that left; the divisor is the live count. `_left` is the set
    PR 31's apply_leave writes (on main no pool has one); set here only to pin the divisor."""
    pool = _pool()
    pool._left = {0, 1, 2, 3}
    u = _drives(1)[0]
    ext_q = pool._quantize_drive(pool.g * np.asarray(u))
    s = int(np.sum(np.abs(pool.acc + ext_q)))
    want = max(1, (s * C_Q) // ((pool.n - 4) << 16))
    pool.step(u)
    assert pool._kt.state.arrays["thr"][0] == np.float32(want / 2**pool.frac_bits)


def test_the_two_opt_ins_are_exclusive_and_a_per_tick_record_is_refused_by_name():
    """A14 18:18Z (C+D): restored off every live path beside the twin; a pool given both rules is
    refused, and the record binds the per-tick constant so this build refuses it by name."""
    from snn_data_lake.engine.brain import make_reservoir, reservoir_carrier, restore_reservoir

    with pytest.raises(ValueError, match="REFUSED: thr_c_q and thr_ext_c_q are exclusive"):
        _pool(thr_ext_c_q=99416)
    base = make_reservoir(5)
    pool = rp.KernelLsmPool(
        base.pre, base.w, base.config, "carried", base.w_in, window=0, thr_c_q=C_Q
    )
    pool.reset_carriers()
    rec = reservoir_carrier(pool, 5, 0)
    assert rec["thr_c_q"] == C_Q
    with pytest.raises(ValueError, match="REFUSED: reservoir record bound to thr_c_q"):
        restore_reservoir(rec, 5)


def test_no_source_module_turns_the_per_tick_rule_on():
    """P8 amendment item 3: the null method stays off every live path until its 10x re-test."""
    import pathlib

    src = pathlib.Path(rp.__file__).resolve().parents[1]
    callers = [p for p in src.rglob("*.py") if "thr_c_q=" in p.read_text(encoding="utf-8")]
    assert callers == [pathlib.Path(rp.__file__).resolve()], callers
