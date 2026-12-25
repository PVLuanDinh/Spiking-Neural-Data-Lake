"""D3, the ext-only twin as draft plumbing (A14 11:15Z; wake read PASS 89e4be28): the opt-in
pool-level threshold thr_q = max(1, (S * c_q) // (live << 16)), S = sum over units of |ext_q| (this
tick's external drive only; the per-tick form with the recurrent charge is a null record), set on
every tick. Off the live path: no factory or brain default uses it; the constant host stays the
default, byte for byte. Written red first."""

import copy

import numpy as np
import pytest

from snn_data_lake.gates.replay_gate import capture, restore
from snn_data_lake.reservoir import d3_per_tick as pt
from snn_data_lake.reservoir import recurrent_pool as rp

C_Q = 99416  # C_Q_EXT, the twin's own constant (k_ext 0.65921, A8 C2)
CONFIG = {"k": 8, "w": 0.25, "lambda": 0.9, "g": 4, "T_in": 1}


def _pool(thr_ext_c_q=C_Q, **kw):
    base = rp.make_pool("lsm", CONFIG, rp.DEV_SEED, "carried", window=0, **kw)
    return base if thr_ext_c_q is None else pt.ext_only_pool(base, thr_ext_c_q)


def _drives(count, seed=7, scale=1.0):
    rng = np.random.default_rng(seed)
    return [scale * rp.drive(rp.w_in(rp.DEV_SEED), rng.random(rp.N_IN)) for _ in range(count)]


def _expected_thr(pool, u):
    ext_q = pool._quantize_drive(pool.g * np.asarray(u))
    s = int(np.sum(np.abs(ext_q)))
    thr_q = max(1, (s * C_Q) // (pool.n << 16))
    return np.float32(thr_q / 2**pool.frac_bits)


def test_each_tick_sets_the_threshold_from_this_ticks_external_drive_only():
    pool = _pool()
    charged = False
    for u in _drives(12):
        charged |= bool(np.any(pool.acc))  # recurrent charge in flight must not enter S
        want = _expected_thr(pool, u)
        pool.step(u)
        thr = pool._kt.state.arrays["thr"]
        assert thr.dtype == np.float32 and np.all(thr == want), (thr[0], want)
    assert charged


def test_the_threshold_moves_with_the_drive_scale():
    lo, hi = _pool(), _pool()
    for u in _drives(6):
        lo.step(0.3 * u)
        hi.step(3.0 * u)
    assert hi._kt.state.arrays["thr"][0] > 5 * lo._kt.state.arrays["thr"][0]


def test_a_zero_drive_tick_holds_the_previous_threshold():
    """Reviewer D: with S = 0 the formula gives one quantum, so every unit with any positive charge
    would fire at once on a blank percept. A zero-drive tick keeps the threshold as it stands; on a
    fresh pool that is the host's constant."""
    pool = _pool()
    pool.step(np.zeros(pool.n))
    assert np.all(pool._kt.state.arrays["thr"] == np.float32(rp.LSM_THRESH))
    for u in _drives(4):
        pool.step(u)
    held = pool._kt.state.arrays["thr"].copy()
    pool.step(np.zeros(pool.n))
    assert np.array_equal(pool._kt.state.arrays["thr"], held)


def test_the_float_twin_holds_on_a_zero_drive_tick_too():
    base = _pool(thr_ext_c_q=None)
    twin = pt.ExtOnlyForwardTwin(
        base.pre, base.w, base.config, "carried", base.w_in, window=0, thr_ext_c_q=C_Q
    )
    twin.reset_carriers()
    twin.step(_drives(1)[0])
    held = twin._kt.state.arrays["thr"].copy()
    twin.step(np.zeros(twin.n))
    assert np.array_equal(twin._kt.state.arrays["thr"], held)


def test_a_drive_past_the_float32_exact_bound_is_refused():
    pool = _pool()
    with pytest.raises(ValueError, match="REFUSED"):
        pool.step(np.full(pool.n, 1e5))


@pytest.mark.parametrize("bad", [0, -1, 1.5, True, "99454"])
def test_a_degenerate_or_non_int_c_q_is_refused(bad):
    with pytest.raises(ValueError, match="REFUSED"):
        _pool(thr_ext_c_q=bad)


def test_the_rule_is_independent_of_partitions_and_threads():
    a, b = _pool(p_parts=1, threads=1), _pool(p_parts=8, threads=4)
    for u in _drives(40):
        assert np.array_equal(a.step(u), b.step(u))
    assert a.fingerprint() == b.fingerprint()


def test_the_constant_host_is_unchanged_and_policies_tell_them_apart():
    const, adapt = _pool(thr_ext_c_q=None), _pool()
    assert "thr_ext_c_q" not in const.host_policy()
    assert const.host_policy() == rp.KernelLsmPool.lineage_policy(CONFIG)
    assert adapt.host_policy() == {**const.host_policy(), "thr_ext_c_q": C_Q}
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
    base = _pool(thr_ext_c_q=None)
    twin = pt.ExtOnlyForwardTwin(
        base.pre, base.w, base.config, "carried", base.w_in, window=0, thr_ext_c_q=C_Q
    )
    twin.reset_carriers()
    for u in _drives(6):
        want = _expected_thr(twin, u)
        twin.step(u)
        assert np.all(twin._kt.state.arrays["thr"] == want)


def test_a_pool_refusal_on_the_live_path_is_named_not_only_counted():
    """Reviewer D: the float-bound refusal raises inside the pool's step and Brain._drive_reservoir
    catches it; the brain must name the reason, so a large drive cannot quietly stop the pool."""
    from snn_data_lake.engine.brain import make_brain, make_reservoir
    from snn_data_lake.substrate.home import throwaway_home

    with throwaway_home():
        b = make_brain(seed=0, persist=False)
        try:
            base = make_reservoir(0)
            b.reservoir = pt.ExtOnlyPool(
                base.pre, base.w, base.config, "carried", base.w_in, window=0, thr_ext_c_q=C_Q
            )
            b.reservoir.reset_carriers()
            before = b.state()
            b._drive_reservoir(np.full(rp.N_IN, 1e5))
            after = b.state()
        finally:
            b.close()
    assert after["reservoir_refusals"] == before["reservoir_refusals"] + 1
    assert "float32 bound" in after["reservoir_last_refusal"], after["reservoir_last_refusal"]


def test_a_left_units_drive_is_not_in_the_sum():
    """Reviewer D: a left unit takes no part in the pool, so its encoder drive must not raise the
    threshold either: the sum and the divisor are both over live units."""
    pool = _pool()
    pool._left = {0, 1, 2, 3}
    u = _drives(1)[0]
    ext_q = pool._quantize_drive(pool.g * np.asarray(u))
    s = int(np.sum(np.abs(ext_q[4:])))
    want = max(1, (s * C_Q) // ((pool.n - 4) << 16))
    pool.step(u)
    assert pool._kt.state.arrays["thr"][0] == np.float32(want / 2**pool.frac_bits)


def test_a_copy_is_the_same_twin_and_a_record_of_one_refuses_on_this_build():
    """Reviewer C: the constant is part of what a pool is. A fork (deepcopy, as the posed fork does)
    keeps it and fires the same spikes; the reservoir record binds it, and since this build restores
    the constant host only, a twin's record is refused, never restored as a constant pool."""
    from snn_data_lake.engine.brain import (
        make_reservoir,
        reservoir_carrier,
        restore_reservoir,
    )

    base = make_reservoir(5)
    twin = pt.ExtOnlyPool(
        base.pre, base.w, base.config, "carried", base.w_in, window=0, thr_ext_c_q=C_Q
    )
    twin.reset_carriers()
    rng = np.random.default_rng(2)
    for x in rng.random((20, rp.N_IN)):
        twin.percept(x)
    fork = copy.deepcopy(twin)
    assert fork.thr_ext_c_q == C_Q
    for x in rng.random((20, rp.N_IN)):
        assert np.array_equal(twin.percept(x), fork.percept(x))
    rec = reservoir_carrier(twin, 5, 40)
    assert rec["thr_ext_c_q"] == C_Q
    assert "thr_ext_c_q" not in reservoir_carrier(base, 5, 0)  # constant records unchanged
    with pytest.raises(ValueError, match="REFUSED: .*thr_ext_c_q"):
        restore_reservoir(rec, 5)


def test_the_plumbing_reproduces_the_arm_the_wake_read_measured():
    """The wake read's twin ("broken" in docs/handoff/d3/e1_run.py) was the factory pool with
    thr written before each step from |ext_q|; the plumbed pool must fire the same spikes."""
    from snn_data_lake.engine.brain import make_reservoir

    measured = make_reservoir(3)
    plumbed = pt.ExtOnlyPool(
        measured.pre,
        measured.w,
        measured.config,
        "carried",
        measured.w_in,
        window=0,
        thr_ext_c_q=C_Q,
    )
    plumbed.reset_carriers()
    thr_arr, orig, scale = measured._kt.state.arrays["thr"], measured.step, 2**measured.frac_bits

    def step(u):
        ext = measured._quantize_drive(measured.g * np.asarray(u, dtype=np.float64))
        thr_arr[:] = np.float32(
            max(1, (int(np.abs(ext).sum()) * C_Q) // (measured.n << 16)) / scale
        )
        return orig(u)

    measured.step = step
    rng = np.random.default_rng(11)
    for x in rng.random((200, rp.N_IN)):
        assert np.array_equal(measured.percept(x), plumbed.percept(x))
    assert measured.fingerprint() == plumbed.fingerprint()


def test_no_factory_or_brain_default_turns_the_twin_on():
    from snn_data_lake.engine.brain import make_reservoir

    assert not hasattr(make_reservoir(0), "thr_ext_c_q")
    assert not hasattr(_pool(thr_ext_c_q=None), "thr_ext_c_q")
    with pytest.raises(TypeError):  # A14 19:01Z: the live pool carries no threshold rule at all
        rp.make_pool("lsm", CONFIG, rp.DEV_SEED, "carried", window=0, thr_ext_c_q=C_Q)


def test_on_constant_amplitude_input_the_twin_is_its_own_fixed_threshold_arm():
    """Reviewer D (A14 18:01Z): when every tick's sum |ext_q| is equal, the twin's threshold is
    one fixed value, so the twin and a constant pool at that value fire identically. Inputs here are
    permutations of one drive vector, so the quantised sum is exactly equal on every tick."""
    base = _drives(1)[0]
    rng = np.random.default_rng(4)
    inputs = [base[rng.permutation(len(base))] for _ in range(40)]
    twin, fixed = _pool(), _pool(thr_ext_c_q=None)
    probe = _pool()
    probe.step(inputs[0])
    level = probe._kt.state.arrays["thr"].copy()
    fixed._kt.state.arrays["thr"][:] = level
    for u in inputs:
        assert np.array_equal(twin.step(u), fixed.step(u))
    assert np.array_equal(twin._kt.state.arrays["thr"], level)


def test_the_moved_twin_and_the_default_pool_fire_the_rasters_recorded_before_the_move():
    """A14 19:01Z/19:02Z (C+D): the twin moved off the live pool byte for byte (digests recorded at
    7e7fbc4f, rule inline in KernelLsmPool), and the default pool is a plain constant whose spikes
    and fingerprint equal main f37dd1bf's. Brain seed 0, 100 percepts each at gains 0.3, 1, 3 from
    default_rng(31); the forward float twin over 60 percepts at gain 1."""
    import hashlib

    from snn_data_lake.engine.brain import make_reservoir

    def digest(pool, gains, count):
        rng, h = np.random.default_rng(31), hashlib.sha256()
        for g in gains:
            for x in rng.random((count, rp.N_IN)):
                h.update(pool.percept(g * x).astype(np.uint8).tobytes())
        return h.hexdigest(), pool.fingerprint()

    default = make_reservoir(0)
    assert digest(default, (0.3, 1.0, 3.0), 100) == (
        "dc39f2c52eba23c1a0726c341403e94c6d926af4dd22905e70cfef59b4df4b3b",
        1515018828,
    )
    twin = pt.ext_only_pool(make_reservoir(0), 99416)
    assert digest(twin, (0.3, 1.0, 3.0), 100) == (
        "ae15cfc919bf992693238d6ce68efc3264faec19b2be621c55aedf52266de96b",
        3574340688,
    )
    base = make_reservoir(0)
    fwd = pt.ExtOnlyForwardTwin(
        base.pre, base.w, base.config, "carried", base.w_in, window=0, thr_ext_c_q=99416
    )
    fwd.reset_carriers()
    assert digest(fwd, (1.0,), 60)[0] == (
        "7adafaeebe1b2f8129b35e24cda05637b51f95362e6e3e668c8ce26af86aab65"
    )
