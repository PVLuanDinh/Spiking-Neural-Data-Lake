"""D3 PHASE-1 read-only probe: the basis for k and the reachability of the constant-THR red.

Builds the engine's own pool (g5_readout_cells.PD_POOL_CONFIG via make_pool, the PosedActor path),
drives it with random DEV percepts at input-gain multipliers, and records per tick:
  * mean|drive| in the host's fixed point (sum of the partitions' integer accumulators + the quantized
    external drive, i.e. exactly what _propagate integrates), divided by 2**frac_bits;
  * the constant-THR pool's spike rate.
No src edit, no lake write, CPU only. Output: printed table (and probe_k_basis.out via the caller).
"""

import sys

import numpy as np

from snn_data_lake.instruments.g5_readout_cells import PD_POOL_CONFIG
from snn_data_lake.reservoir import recurrent_pool as rp

GAINS = (0.1, 0.3, 1.0, 3.0, 10.0)
SEEDS = (100, 101, 102, 103)  # DEV_SEED and its neighbours (section 2.10's development seeds)
TICKS = 400


def run(seed, gain):
    pool = rp.make_pool("lsm", PD_POOL_CONFIG, seed, "carried", window=0)
    pool.reset_carriers()
    rng = np.random.default_rng(seed * 1000 + 17)
    scale = float(2**pool.frac_bits)
    md, rate = [], []
    for _ in range(TICKS):
        u = gain * rp.drive(pool.w_in, rng.random(rp.N_IN))
        ext = pool._quantize_drive(pool.g * u)
        acc = sum(pool._kt._acc[p] for p in range(pool.p_parts))
        md.append(float(np.abs(acc + ext).sum()) / (pool.n * scale))
        rate.append(float(pool.step(u).mean()))
    burn = TICKS // 4
    return float(np.mean(md[burn:])), float(np.mean(rate[burn:])), float(np.std(md[burn:]))


def main():
    print("config", PD_POOL_CONFIG)
    rows = {}
    for gain in GAINS:
        for seed in SEEDS:
            rows[(gain, seed)] = run(seed, gain)
            m, r, s = rows[(gain, seed)]
            print(f"gain {gain:5.2f} seed {seed}: mean|drive| {m:.5f} (tick sd {s:.5f})  const-THR rate {r:.4f}")
    for gain in GAINS:
        ms = [rows[(gain, s)][0] for s in SEEDS]
        rs = [rows[(gain, s)][1] for s in SEEDS]
        print(
            f"GAIN {gain:5.2f}: mean|drive| {np.mean(ms):.5f} sd_seed {np.std(ms, ddof=1):.5f}  "
            f"rate {np.mean(rs):.4f} sd_seed {np.std(rs, ddof=1):.4f}"
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())
