"""KernelTick (specs/022 T014, FR-005) -- delivery exactness, thread-count train equality,
integer order-invariance, and the P-vs-growth imbalance metric.

The delay contract is EXACT: a spike at tick t through an edge of delay d moves the post
membrane at tick t+d -- the first draft delivered at t+d+1 and the self-check's arrival arm
caught it. Thread equality here is the smoke form; the T∈{1..16} gate with its broken-control
arm is T015's (`gates/determinism_gate.py`), which must run at a constructed fixed P>1
because the MEASURED lineage P is 1 (tools/kernel_partition_baseline.json: P1/T1 = 784 ticks/s,
every parallel cell 40-60% slower at 4,096 units) and thread-invariance at P=1 has no
reachable red.
"""

import numpy as np
import pytest

from snn_data_lake.reservoir.kernel_state import KernelState
from snn_data_lake.reservoir.kernel_tick import KernelTick, Synapses

FRAC = 16


def _drive(n, ix, level=2.0):
    ext = np.zeros(n, dtype=np.int64)
    ext[ix] = int(level * (1 << FRAC))
    return ext


def _build(pre, post, weight, delay, n, p_parts, threads, thr=1.0, decay=0.5):
    state = KernelState([("net", n)])
    state.arrays["thr"][:] = thr
    syn = Synapses(pre, post, weight, delay, n, p_parts, FRAC)
    return KernelTick(state, syn, decay=decay, v_reset=0.0, refrac_ticks=1, threads=threads)


def test_delay_arrival_is_exact():
    # a 3-link chain with distinct delays: 0 -(2)-> 1 -(3)-> 2 -(1)-> 3
    kt = _build([0, 1, 2], [1, 2, 3], [2.0, 2.0, 2.0], [2, 3, 1], n=4, p_parts=2, threads=1)
    fired = {0: kt.tick(_drive(4, [0])).tolist()}
    for t in range(1, 8):
        fired[t] = kt.tick().tolist()
    assert fired[0] == [0], fired
    assert fired[2] == [1], f"delay 2 must land at tick 2 exactly: {fired}"
    assert fired[5] == [2], f"the chain hop (2+3) must land at tick 5: {fired}"
    assert fired[6] == [3], f"the final hop (5+1) must land at tick 6: {fired}"
    quiet = [t for t in (1, 3, 4, 7) if fired[t]]
    assert not quiet, f"spikes on ticks where nothing is due: {fired}"


def test_trains_byte_equal_across_thread_counts_at_fixed_p():
    rng = np.random.default_rng(3)
    n, edges = 64, 512
    args = (
        rng.integers(0, n, edges),
        rng.integers(0, n, edges),
        rng.normal(0.4, 0.2, edges),
        rng.integers(1, 6, edges),
    )
    # ONE drive drawn BEFORE the loop: the first draft drew it inside, so each thread count ran
    # a different input and the "divergence" was the test's own rng advancing (instrument bug,
    # caught on first run -- validate the validator).
    drive = _drive(n, rng.integers(0, n, 8))
    runs = {}
    for threads in (1, 2, 8):
        kt = _build(*args, n=n, p_parts=4, threads=threads)
        runs[threads] = b"".join(kt.tick(drive if t == 0 else None).tobytes() for t in range(30))
    assert runs[1] == runs[2] == runs[8], (
        "trains diverged across thread counts at fixed P -- the FR-005 invariant the "
        "partition-owned integer accumulators exist to guarantee"
    )


def test_integer_accumulation_is_exact():
    # two pres converge on one post the same tick; the fixed-point sum must be exact
    kt = _build([0, 1], [2, 2], [0.6, 0.6], [1, 1], n=3, p_parts=2, threads=1, thr=1.1)
    kt.tick(_drive(3, [0, 1]))
    fired = kt.tick().tolist()
    assert fired == [2], (
        "0.6 + 0.6 in fixed-point must clear a 1.1 threshold -- convergent delivery lost charge"
    )


def test_refractory_gates_firing():
    kt = _build([0], [1], [2.0], [1], n=2, p_parts=1, threads=1)
    assert kt.tick(_drive(2, [0])).tolist() == [0]
    # drive unit 0 again immediately: refrac_ticks=1 must gate it this tick
    assert 0 not in kt.tick(_drive(2, [0])).tolist(), "a refractory unit fired"
    assert kt.tick(_drive(2, [0])).tolist()[0:1] == [0], "refractory never released"


def test_imbalance_metric_is_exact():
    kt = _build([0], [1], [1.0], [1], n=10, p_parts=4, threads=1)
    # 10 units over 4 partitions -> counts (3, 3, 2, 2); max/mean = 3 / 2.5
    assert abs(kt.partition_imbalance() - 3 / 2.5) < 1e-12


def _plain_kernel(n=4):
    state = KernelState([("net", n)])
    state.arrays["thr"][:] = 1.0
    syn = Synapses([0], [2], [2.0], [1], n, 1, FRAC)
    return KernelTick(state, syn, decay=0.5, v_reset=0.0, refrac_ticks=1)


def test_the_kernel_round_trips_through_capture_and_restore():
    """G5 (T017): a captured kernel resumes THE SAME trajectory.

    This was the POSITIVE CONTROL inside a paged-kernel refusal test until 2026-09-09, when the
    paging layer was deleted on its null (T068 LOSS, evidence/s5-paging-null.md 3.4/3.5) and
    `replay_gate._PAGED_REFUSAL` went with it: `KernelTick` no longer takes a `resident` mask, so
    that criterion's red can no longer be CONSTRUCTED, and a criterion with no reachable red is
    deleted rather than weakened (P8 clause 1 / F11). The control outlives the claim it
    controlled, deliberately -- it is the only round-trip pin `capture` and `restore` have in the
    suite, so deleting it with the refusal would have removed live coverage of a surviving
    mechanism."""
    from snn_data_lake.gates.replay_gate import capture, restore

    n = 4
    plain = _plain_kernel(n)
    plain.tick(_drive(n, [0]))
    blob = capture(plain, {})
    resumed = _plain_kernel(n)
    assert restore(blob, resumed) == {}
    assert resumed.tick_index == plain.tick_index
    assert np.array_equal(resumed.state.arrays["v"], plain.state.arrays["v"])


def test_refusals():
    with pytest.raises(ValueError):
        Synapses([0], [1], [1.0], [0], 2, 1, FRAC)  # 0-tick delay
    with pytest.raises(ValueError):
        Synapses([0], [5], [1.0], [1], 2, 1, FRAC)  # endpoint out of range
    with pytest.raises(ValueError):
        _build([0], [1], [1.0], [1], n=2, p_parts=1, threads=1, decay=0.0)  # decay bound
    state = KernelState([("net", 3)])
    syn = Synapses([0], [1], [1.0], [1], 2, 1, FRAC)
    with pytest.raises(ValueError):
        KernelTick(state, syn, decay=0.5, v_reset=0.0, refrac_ticks=1)  # unit-count mismatch


def test_determinism_bench_reads_trains_through_the_flag():
    """D6 commit 1: _run_kernel reads trains via D11's TickTrace; bytes equal an own loop."""
    from snn_data_lake.gates import determinism_gate as dg

    net = dg._bench_net()
    blob, v, total = dg._run_kernel(net, 1, 12)
    state = KernelState([("bench", net["n"])])
    state.arrays["thr"][:] = 1.0
    syn = Synapses(net["pre"], net["post"], net["weight"], net["delay"], net["n"], dg.GATE_P, 12)
    kt = KernelTick(state, syn, decay=0.8, v_reset=0.0, refrac_ticks=2, threads=1)
    ext = np.zeros(net["n"], dtype=np.int64)
    ext[net["drive_ix"]] = int(1.5 * (1 << 12))
    rows = [kt.tick(ext if t % 7 == 0 else None).tobytes() for t in range(40)]
    assert total > 0 and blob == b"".join(rows) and np.array_equal(v, state.arrays["v"])


def test_determinism_bench_refuses_a_lost_trace_row(monkeypatch):
    """The red: a recorder that drops calls must raise, never hand back a shorter train."""
    from snn_data_lake.gates import determinism_gate as dg
    from snn_data_lake.reservoir.kernel_state import TickTrace

    orig = TickTrace.__call__

    def lossy(self, kt, fired):
        if kt.tick_index % 2:
            orig(self, kt, fired)

    monkeypatch.setattr(TickTrace, "__call__", lossy)
    with pytest.raises(RuntimeError, match="recorded"):
        dg._run_kernel(dg._bench_net(), 1, 12)


# ---- D6 commit 2 (PREREG b1c8fac18cd3 A5.N1 + A6): derived storage / accumulator dtype ----------
BIG = 1 << 31  # one past int32's max: the value every carry-path red holds


def test_d6_t3_storage_and_accumulator_dtypes_are_derived_from_the_table():
    """E4 re-pinned (A6.B3): m x S_u = 2^31 derives int64, 2^31 - 1 derives int32; both compile.
    Storage: max |W| 32767 -> int16, 32768 -> int32, 2^31 -> int64 (F = 0, so W = w)."""

    def table(ws, posts):
        return Synapses([0] * len(ws), posts, ws, [1] * len(ws), 3, 1, 0)

    assert table([2**30, 2**30], [2, 2]).acc_dtype == np.int64  # S_2 = 2^31
    assert table([2**30, 2**30 - 1], [2, 2]).acc_dtype == np.int32  # S_2 = 2^31 - 1
    assert table([2**30, 2**30], [1, 2]).acc_dtype == np.int32  # split over posts: no sum binds
    for w_max, want in ((32767, np.int16), (32768, np.int32), (BIG, np.int64)):
        syn = table([w_max, 1], [1, 2])
        assert all(b[1].dtype == want for b in syn.bundles.values()), w_max
    assert Synapses([], [], [], [], 3, 1, FRAC, max_delay=2).acc_dtype == np.int32  # empty table
    syn = table([2**30, 2**30], [2, 2])
    kt = KernelTick(KernelState([("net", 3)]), syn, decay=0.5, v_reset=0.0, refrac_ticks=1)
    assert all(a.dtype == np.int64 for a in kt._acc)  # the kernel allocates the derived dtype


def test_d6_t5_delivered_is_the_int64_lattice_and_the_selfcheck_table_is_int32():
    """delivered(key) == rint(w * 2^F) as int64 on every bundle (the test-only int64 oracle), and
    the width count's known positive: the self-check table (w 2.0 at F 16) derives int32."""
    from snn_data_lake.gates import determinism_gate as dg

    net = dg._bench_net()
    syn = Synapses(net["pre"], net["post"], net["weight"], net["delay"], net["n"], 8, 12)
    oracle = np.rint(np.asarray(net["weight"]) * (1 << 12)).astype(np.int64)
    got = {}
    for key, b in syn.bundles.items():
        d = syn.delivered(key)
        assert d.dtype == np.int64 and b[1].dtype == np.int16
        rows = zip(b[0].tolist(), key[2:] * len(d), d.tolist(), strict=True)
        got.setdefault(key[0], []).extend(rows)
    want = {}
    cols = (net["pre"], net["post"], net["delay"], oracle.tolist())
    for pre, post, dl, w in zip(*cols, strict=True):
        want.setdefault(int(pre), []).append((int(post), int(dl), w))
    assert {k: sorted(v) for k, v in got.items()} == {k: sorted(v) for k, v in want.items()}
    st = Synapses([0, 1], [1, 2], [2.0, 2.0], [1, 1], 3, 1, 16)
    assert {b[1].dtype for b in st.bundles.values()} == {np.dtype(np.int32)}


def _lsm_pool():
    from snn_data_lake.reservoir import recurrent_pool as rp

    return rp, rp.make_pool("lsm", rp.R_B3_WITNESS["lsm"], rp.DEV_SEED, "carried", window=4)


def _plain_writes(monkeypatch, *modules):
    """The 641fc38b bodies: a carried write is a plain numpy assignment (it WRAPS into int32)."""

    def store(dst, values, site, index=None):
        if index is None:
            dst[:] = values
        else:
            dst[index] = values

    for mod in modules:
        monkeypatch.setattr(mod, "check_acc", lambda v, dtype, site: np.asarray(v, np.int64))
        monkeypatch.setattr(mod, "store_acc", store)


def test_d6_t15_acc_setter_refuses_a_value_outside_the_derived_dtype(monkeypatch):
    from snn_data_lake.reservoir.kernel_tick import AccRangeRefused

    rp, pool = _lsm_pool()
    assert pool._kt._acc[0].dtype == np.int32
    v = np.zeros(pool.n, np.int64)
    v[3] = BIG - 1  # non-method control: the int32 edge restores exactly
    pool.acc = v
    assert int(pool.acc[3]) == BIG - 1
    v[3] = BIG
    with pytest.raises(AccRangeRefused, match="acc setter"):
        pool.acc = v
    assert int(pool.acc[3]) == BIG - 1  # refused before any write
    _plain_writes(monkeypatch, rp)  # positive control: the old body wraps silently
    pool.acc = v
    assert int(pool.acc[3]) == -BIG


def _join(rp, pool):
    return pool.join(-1, 4100, rp.w_in(rp.DEV_SEED, rp.N + 1)[rp.N])


def test_d6_t16_join_carry_refuses_before_any_state_is_replaced(monkeypatch):
    from snn_data_lake.reservoir.kernel_tick import AccRangeRefused

    rp, pool = _lsm_pool()
    for x in rp.cycled_fixture(2):
        pool.percept(x)
    # a pre-join kernel that derived int64 and holds 2^31; the joined table derives int32
    pool._kt._acc = [a.astype(np.int64) for a in pool._kt._acc]
    pool._kt._acc[0][5] = BIG
    n, kt, fp = pool.n, pool._kt, pool.fingerprint()
    with pytest.raises(AccRangeRefused, match="join carry"):
        _join(rp, pool)
    assert (pool.n, pool._kt, pool.fingerprint()) == (n, kt, fp)  # un-joined, untouched
    pool._kt._acc[0][5] = BIG - 1  # non-method control
    _join(rp, pool)
    assert pool.n == n + 1 and int(pool._kt._acc[0][5]) == BIG - 1
    # positive control, re-pinned by PREREG A7: the 641fc38b body does not wrap on this path (a
    # Python list into int32 raises OverflowError on numpy 2) -- it crashes AFTER the state was
    # replaced, leaving the pool half-joined. That is the failure check-before-replace removes.
    rp2, pool2 = _lsm_pool()
    pool2._kt._acc = [a.astype(np.int64) for a in pool2._kt._acc]
    pool2._kt._acc[0][5] = BIG
    n2, kt2 = pool2.n, pool2._kt
    _plain_writes(monkeypatch, rp2)
    with pytest.raises(OverflowError):
        _join(rp2, pool2)
    assert pool2.n == n2 + 1 and pool2._kt is not kt2  # half-joined


def _small_kernel(weight, frac_bits):
    syn = Synapses([0, 1], [2, 2], [weight, weight], [1, 1], 3, 1, frac_bits)
    return KernelTick(KernelState([("net", 3)]), syn, decay=0.5, v_reset=0.0, refrac_ticks=1)


def test_d6_t9_t17_restore_checks_the_restoring_kernels_dtype(monkeypatch):
    """T17: an int64 snapshot holding 2^31 into an int32-derived kernel -> SnapshotRefused, never a
    wrap; T9: the same snapshot restores byte-exactly into an int64-derived kernel."""
    from snn_data_lake.gates import replay_gate as rg
    from snn_data_lake.reservoir import kernel_tick as ktm

    k64 = _small_kernel(2.0**30, 0)  # S_2 = 2^31 -> int64
    k32 = _small_kernel(2.0**29, 0)  # S_2 = 2^30 -> int32 (same params, different weights)
    assert (k64._acc[0].dtype, k32._acc[0].dtype) == (np.int64, np.int32)
    k64._acc[0][2] = BIG
    blob = rg.capture(k64, {})
    with pytest.raises(rg.SnapshotRefused, match="restore"):
        rg.restore(blob, k32)
    assert int(k32._acc[0][2]) == 0  # refused before any write
    fresh = _small_kernel(2.0**30, 0)
    rg.restore(blob, fresh)
    assert int(fresh._acc[0][2]) == BIG  # T9
    k64._acc[0][2] = BIG - 1  # non-method control
    rg.restore(rg.capture(k64, {}), k32)
    assert int(k32._acc[0][2]) == BIG - 1
    k64._acc[0][2] = BIG
    _plain_writes(monkeypatch, ktm)  # positive control: the old body wraps
    rg.restore(rg.capture(k64, {}), k32)
    assert int(k32._acc[0][2]) == -BIG
