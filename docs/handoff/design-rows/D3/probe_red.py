"""D3 PHASE-1 read-only probe #2: does the proposed rule make the constant-THR red reachable?

Engine pool (PD_POOL_CONFIG via make_pool). Two arms on IDENTICAL input streams:
  const : the incumbent, thr = LSM_THRESH every tick (untouched src);
  adapt : the PROPOSED rule simulated from outside the class (no src edit): before each step,
          S = sum_u |sum_p acc_p[u] + ext_q[u]| (int64), thr_q = max(1, (S << KB) // (n * k_q)),
          thr = float32(thr_q / 2**frac_bits) written into state.arrays["thr"].
Reads per (gain, seed): spike rate; raster Hamming distance to the SAME arm at gain 1 (fraction of
unit-ticks differing); a scalar memory-capacity proxy MC = sum_{d=1..D} R^2 of a ridge readout of the
scalar input x(t-d) from the spike raster (train first half, score second half; DEV only).
"""

import sys

import numpy as np

from snn_data_lake.instruments.g5_readout_cells import PD_POOL_CONFIG
from snn_data_lake.reservoir import recurrent_pool as rp

GAINS = (0.01, 0.1, 0.3, 1.0, 3.0, 10.0, 100.0)
SEEDS = (100, 101, 102, 103)
TICKS = 600
KB = 16  # fixed-point bits of k
K = 1.88865  # probe #1: mean|drive| at gain 1 / LSM_THRESH
K_Q = int(round(K * 2**KB))
DELAYS = 5
RIDGE = 1e-2


def run(seed, gain, arm, fixed_thr=None):
    pool = rp.make_pool("lsm", PD_POOL_CONFIG, seed, "carried", window=0)
    pool.reset_carriers()
    rng = np.random.default_rng(seed * 1000 + 17)
    direction = rng.random(rp.N_IN)  # one fixed input pattern, scalar x(t) modulates it
    xs = rng.random(TICKS)
    raster = np.zeros((TICKS, pool.n), dtype=bool)
    thr_trace = []
    for t in range(TICKS):
        u = gain * xs[t] * rp.drive(pool.w_in, direction)
        if fixed_thr is not None:
            pool._kt.state.arrays["thr"][:] = np.float32(fixed_thr)
        if arm == "adapt":
            ext = pool._quantize_drive(pool.g * u)
            acc = sum(pool._kt._acc[p] for p in range(pool.p_parts))
            s = int(np.abs(acc + ext).sum())
            thr_q = max(1, (s << KB) // (pool.n * K_Q))
            pool._kt.state.arrays["thr"][:] = np.float32(thr_q / float(2**pool.frac_bits))
            thr_trace.append(thr_q / float(2**pool.frac_bits))
        raster[t] = pool.step(u) > 0
    return raster, xs, (np.mean(thr_trace) if thr_trace else rp.LSM_THRESH)


def capacity(raster, xs):
    half = len(xs) // 2
    feats = np.hstack([raster.astype(float), np.ones((len(xs), 1))])
    total = 0.0
    for d in range(1, DELAYS + 1):
        x_tr, y_tr = feats[d:half], xs[: half - d]
        x_te, y_te = feats[half + d :], xs[half : len(xs) - d]
        w = np.linalg.solve(x_tr.T @ x_tr + RIDGE * np.eye(x_tr.shape[1]), x_tr.T @ y_tr)
        pred = x_te @ w
        r = np.corrcoef(pred, y_te)[0, 1] if np.std(pred) > 0 else 0.0
        total += float(r * r) if np.isfinite(r) else 0.0
    return total


def main():
    print("config", PD_POOL_CONFIG, "k_q", K_Q, "KB", KB)
    res = {}
    for arm in ("const", "adapt"):
        for seed in SEEDS:
            ref, xs, _ = run(seed, 1.0, arm)
            for gain in GAINS:
                ras, _, mthr = (ref, xs, None) if gain == 1.0 else run(seed, gain, arm)
                if mthr is None:
                    mthr = run(seed, 1.0, arm)[2]
                res[(arm, gain, seed)] = (
                    float(ras.mean()),
                    float((ras != ref).mean()),
                    capacity(ras, xs),
                    float(mthr),
                )
    # neuter controls (not the method): constant thr = the adaptive arm's measured mean thr,
    # (cmatch) at the SAME gain, (cfix) at gain 1 for every gain
    for seed in SEEDS:
        ref_c, xs, _ = run(seed, 1.0, "c", fixed_thr=res[("adapt", 1.0, seed)][3])
        for gain in GAINS:
            for arm, thr in (("cmatch", res[("adapt", gain, seed)][3]), ("cfix", res[("adapt", 1.0, seed)][3])):
                ras = run(seed, gain, arm, fixed_thr=thr)[0]
                res[(arm, gain, seed)] = (float(ras.mean()), float((ras != ref_c).mean()), capacity(ras, xs), float(thr))
    for arm in ("const", "adapt", "cmatch", "cfix"):
        for gain in GAINS:
            v = np.array([res[(arm, gain, s)] for s in SEEDS])
            m, sd = v.mean(0), v.std(0, ddof=1)
            print(
                f"{arm:5s} gain {gain:6.2f}: rate {m[0]:.4f}+-{sd[0]:.4f}  hamming_vs_g1 {m[1]:.4f}  "
                f"MC {m[2]:.3f}+-{sd[2]:.3f}  mean_thr {m[3]:.4f}"
            )
    return 0


if __name__ == "__main__":
    sys.exit(main())
