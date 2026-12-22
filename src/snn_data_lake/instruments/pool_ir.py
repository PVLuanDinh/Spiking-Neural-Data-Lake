# distinct-from: instruments/carried_state_controls.py -- its controls are R-b7 shuffle tables over decoder accuracies; this builds two delay-line banks on a harness-built Synapses and reads an impulse-response curve
# distinct-from: reservoir/recurrent_pool.py -- KernelLsmPool.DELAY is 1 and its synapse table has one delay; these controls need delays 1..5 (v26) and run through KernelTick directly
"""POOL-IR delay-line controls: the impulse-response instrument's positive controls and its trace rule.

G1C-NEW PREREG-NEW v26 (frozen, sha256 555fe10d...20e8) section 4 as re-pinned by section 0a item 4. Two feed-forward banks, A (receives the
impulse drive) and B (the read bank), joined by identity edges of delay 1..5 ticks through a harness-built
`Synapses` handed to `KernelTick` directly: KernelLsmPool.DELAY is 1 and other pool code states every delay is 1,
so the controls never go through the pool. Registered for the live pin (T_in, lambda) = (1, 0.9) (v26 0a; v25's (8, 0.9) values are void); N = 256 is the
registered size and the cuts and sparse counts scale with N (PREREG 8b); any other pin is a new PREREG version.

Quantity: d(L) = fraction of bank-B units whose frame output (mean fired mask over the frame's T_in ticks)
differs between the IMPULSED and BASE pool at frame lag L. Trace present at lag L iff d(L) >= 0.02 in at least
80% of the R impulses; L_IR = the largest L <= 64 with trace at every lag 1..L.
"""

import math

import numpy as np

from snn_data_lake.reservoir.kernel_state import KernelState
from snn_data_lake.reservoir.kernel_tick import KernelTick, Synapses

N, T_IN, FRAMES, FRAC_BITS, P_PARTS = 256, 1, 64, 16, 4
DECAY, THRESHOLD = 0.9, 1.0
CUT, RUN_FRACTION, R = 0.02, 0.8, 20
CONTROL_DRIVE_TAG, CONTROL_IMPULSE_TAG = 404, 505
SINGLE_DELAY = 5  # ticks = frame lag 5 at T_in 1
TAPS = (1, 2, 3, 4, 5)  # ticks = frame lags 1..5
SUB_WEIGHT = 0.854  # x threshold: ONE delivery per frame at T_in 1 = what v25's 8 deliveries of 0.15 summed to
#: case -> (delays in ticks, bank-B self edges, driven, impulse kind, weight x threshold)
GRADIENT_CLAIM = {
    "build_control": (
        "NOT_A_RULE",
        "Builds a fixed feed-forward delay-line harness (weights set once from the case); nothing is "
        "learned, no weight changes after construction.",
    ),
}
CASES = {
    1: ((SINGLE_DELAY,), False, False, "bernoulli", 1.0),
    2: (TAPS, False, False, "bernoulli", 1.0),
    3: ((SINGLE_DELAY,), False, True, "bernoulli", 1.0),
    4: (TAPS, False, True, "bernoulli", 1.0),
    5: ((SINGLE_DELAY,), False, False, 10, 1.0),
    6: ((SINGLE_DELAY,), False, False, 4, 1.0),
    7: ((SINGLE_DELAY,), False, "both", "bernoulli", SUB_WEIGHT),
    8: ((SINGLE_DELAY,), True, False, "bernoulli", 1.0),
}


def control_rng(tag: int, case: int, i: int) -> np.random.Generator:
    """Three-element key only: SeedSequence([T, x, 0]) equals SeedSequence([T, x]) (section 1b)."""
    return np.random.default_rng(np.random.SeedSequence([tag, case, i]))


def sparse_count(per_256: int, n: int) -> int:
    """floor(x + 0.5) with x = per_256 * n / 256, never Python's round (half to even)."""
    return math.floor(per_256 * n / 256 + 0.5)


def build_control(delays, *, self_edges=False, weight=1.0, n=N) -> KernelTick:
    """Bank A = units 0..n-1 (driven), bank B = n..2n-1 (read); A_i -> B_i at each delay (ticks).
    self_edges: bank-B self edges, delay 3, weight 1.0 (the re-firing loop a feed-forward control must lack)."""
    pre, post, w, d = [], [], [], []
    for delay in delays:
        pre += range(n)
        post += range(n, 2 * n)
        w += [weight] * n
        d += [delay] * n
    if self_edges:
        pre += range(n, 2 * n)
        post += range(n, 2 * n)
        w += [1.0] * n
        d += [3] * n
    syn = Synapses(pre, post, w, d, 2 * n, P_PARTS, FRAC_BITS)
    state = KernelState([("a", n), ("b", n)])
    state.arrays["thr"][:] = THRESHOLD
    return KernelTick(state, syn, decay=DECAY, v_reset=0.0, refrac_ticks=0)


def _ext(mask: np.ndarray, n: int) -> np.ndarray:
    """Drive amplitude rint(mask x threshold x 2^frac_bits) x 2: twice threshold, a driven unit fires every tick."""
    ext = np.zeros(2 * n, dtype=np.int64)
    ext[:n] = np.rint(mask * THRESHOLD * 2**FRAC_BITS).astype(np.int64) * 2
    return ext


def frame_outputs(
    kt: KernelTick, impulse: np.ndarray, drive: np.ndarray | None, n: int = N
) -> np.ndarray:
    """The impulse frame (T_IN ticks of drive on A), then FRAMES frames; the per-frame mean fired mask of bank B,
    shape (FRAMES + 1, n). drive=None: zero drive after the impulse frame; else the SAME drive frames follow."""
    out = np.zeros((FRAMES + 1, n))
    for f in range(FRAMES + 1):
        ext = _ext(impulse, n) if f == 0 else (None if drive is None else _ext(drive[f - 1], n))
        for _ in range(T_IN):
            fired = kt.tick(ext)
            out[f, fired[fired >= n] - n] += 1.0 / T_IN
    return out


def d_curve(impulsed: np.ndarray, base: np.ndarray) -> np.ndarray:
    """d(L) for L = 0..FRAMES: the fraction of read-bank units whose frame output differs."""
    return (impulsed != base).mean(axis=1)


def trace_lags(d: np.ndarray) -> list[int]:
    return [lag for lag in range(1, FRAMES + 1) if d[lag] >= CUT]


def present_lags(per_impulse: list[list[int]]) -> list[int]:
    """The lags with trace in at least 80% of the impulses."""
    need = RUN_FRACTION * len(per_impulse)
    return [lag for lag in range(1, FRAMES + 1) if sum(lag in p for p in per_impulse) >= need]


def l_ir(lags: list[int]) -> int:
    run = 0
    while (run + 1) in lags:
        run += 1
    return run


def _impulse(case: int, i: int, kind, n: int) -> np.ndarray:
    rng = control_rng(CONTROL_IMPULSE_TAG, case, i)
    if kind == "bernoulli":
        return (rng.random(n) < 0.5).astype(float)
    mask = np.zeros(n)
    mask[rng.choice(n, sparse_count(kind, n), replace=False)] = 1.0
    return mask


def _drive(case: int, i: int, n: int) -> np.ndarray:
    return (control_rng(CONTROL_DRIVE_TAG, case, i).random((FRAMES, n)) < 0.25).astype(float)


def _lags(case: int, i: int, n: int, driven: bool) -> list[int]:
    delays, self_edges, _, kind, weight = CASES[case]
    impulse = _impulse(case, i, kind, n)  # case 7: the zero-drive and driven legs share these masks
    drive = _drive(case, i, n) if driven else None
    imp = frame_outputs(
        build_control(delays, self_edges=self_edges, weight=weight, n=n), impulse, drive, n
    )
    base = frame_outputs(
        build_control(delays, self_edges=self_edges, weight=weight, n=n), np.zeros(n), drive, n
    )
    return trace_lags(d_curve(imp, base))


def _legs(case: int) -> tuple[str, ...]:
    driven = CASES[case][2]
    return ("zero", "driven") if driven == "both" else (("driven",) if driven else ("zero",))


def _per_impulse(case: int, n_impulses: int, n: int) -> dict[str, list[list[int]]]:
    return {
        leg: [_lags(case, i, n, leg == "driven") for i in range(1, n_impulses + 1)]
        for leg in _legs(case)
    }


def measure_case(case: int, n_impulses: int = R, n: int = N) -> dict[str, list[int]]:
    """{'zero': lags, 'driven': lags} for one registered control case (the leg the case does not run is absent)."""
    return {leg: present_lags(per) for leg, per in _per_impulse(case, n_impulses, n).items()}


def measure_case_spread(case: int, n_impulses: int = R, n: int = N) -> dict[str, dict[int, int]]:
    """{leg: {lag: number of impulses with trace at that lag}}: the measured spread, so a lag decided by one
    impulse (the 80% rule's edge) is visible rather than hidden behind the present/absent set."""
    out: dict[str, dict[int, int]] = {}
    for leg, per in _per_impulse(case, n_impulses, n).items():
        counts: dict[int, int] = {}
        for lags in per:
            for lag in lags:
                counts[lag] = counts.get(lag, 0) + 1
        out[leg] = dict(sorted(counts.items()))
    return out


def no_impulse_twin_curve(case: int, n: int = N, *, driven: bool = False) -> np.ndarray:
    """An impulse of nothing against the base pool in one reading (zero-drive or driven): a determinism
    check, zero by construction."""
    delays, self_edges, _, _, weight = CASES[case]
    zero = np.zeros(n)
    drive = _drive(case, 1, n) if driven else None
    a = frame_outputs(
        build_control(delays, self_edges=self_edges, weight=weight, n=n), zero, drive, n
    )
    b = frame_outputs(
        build_control(delays, self_edges=self_edges, weight=weight, n=n), zero, drive, n
    )
    return d_curve(a, b)


def main() -> int:
    """Brain-free self-check on the pure rule (the slow KernelTick controls are pinned by tests/test_pool_ir.py)."""
    assert l_ir([1, 2, 3, 4, 5]) == 5 and l_ir([5]) == 0 and l_ir([]) == 0
    assert present_lags([[3]] * 4 + [[]]) == [3] and present_lags([[3]] * 3 + [[], []]) == []
    d = np.zeros(FRAMES + 1)
    d[2], d[3] = 0.0195, CUT
    assert trace_lags(d) == [3]
    assert sparse_count(10, 256) == 10 and sparse_count(1, 128) == 1
    assert np.array_equal(control_rng(404, 1, 1).random(3), control_rng(404, 1, 1).random(3))
    print(
        "pool_ir: l_ir, the 80% rule, the 0.02 cut, floor-half-up counts and the three-element seeds OK"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
