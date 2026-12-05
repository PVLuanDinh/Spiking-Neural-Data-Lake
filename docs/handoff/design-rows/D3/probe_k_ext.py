"""D3 PHASE-1 read-only probe #5 (A7, reviewer-4 #8718): fit k_ext for the C4 broken-rule twin by k's
procedure, then measure the method's, the twin's and the constant's spike rates on the engine percepts.

Procedure (identical to probe_k_engine.py except for the statistic): pd_pool(seed, "carry"), every
teach text of one teach epoch of each FROZEN id (A6), DEV seeds 100..103. Statistic: mean_u |ext_q[u]| /
2**fb per tick (the twin's S without the recurrent charge), on the CONSTANT-threshold pool (as k was).
k_ext = that mean / LSM_THRESH. Then the three arms' rates on the same percepts:
  method : thr_q = max(1, (sum|acc+ext| * C_Q) // (n << 16)),     C_Q     = round(2**16 / 0.65896)
  twin   : thr_q = max(1, (sum|ext|     * C_Q_EXT) // (n << 16)), C_Q_EXT = round(2**16 / k_ext)
  const  : thr = 1.0
Iterates the FROZEN list only; reports unlisted registered ids; voids on a missing listed id.
"""

import sys

import numpy as np

from snn_data_lake.instruments import g5_readout_cells as rc
from snn_data_lake.instruments import taught_problems as tp
from snn_data_lake.reservoir import recurrent_pool as rp

FROZEN = ("U", "U_S", "ac1d", "aii", "c1d", "i.S0C0", "i.S0C1", "i.S1C0", "i.S1C1", "ii.twin", "ii.xor")
SEEDS = (100, 101, 102, 103)
C_Q = int(round(2**16 / 0.65896))


def _walk(seed, hook):
    pool = rc.pd_pool(seed, "carry")
    orig = pool.step

    def step(u, _o=orig, _p=pool):
        ext = _p._quantize_drive(_p.g * np.asarray(u, dtype=np.float64))
        hook(_p, ext)
        out = _o(u)
        rates.append(float(out.mean()))
        return out

    rates = []
    pool.step = step
    for pid in FROZEN:
        for epoch in tp.PROBLEMS[pid].teach_epochs(seed, 1):
            for ep in epoch:
                for turn in ep:
                    rc.pool_features(pool, turn.text)
                pool.reset_carriers()
    return float(np.mean(rates)), len(rates)


def _set(pool, s, c_q):
    thr_q = max(1, (int(s) * c_q) // (pool.n << 16))
    pool._kt.state.arrays["thr"][:] = np.float32(thr_q / float(2**pool.frac_bits))


def main():
    missing = [pid for pid in FROZEN if pid not in tp.PROBLEMS]
    if missing:
        print("VOID: listed ids missing from the registry:", missing)
        return 2
    extra = sorted(set(tp.PROBLEMS) - set(FROZEN))
    print(f"unlisted registered ids: {len(extra)} {extra}")
    fits = []
    for seed in SEEDS:
        md = []

        def stat(p, ext, _md=md):
            _md.append(float(np.abs(ext).sum()) / (p.n * float(2**p.frac_bits)))

        _, ticks = _walk(seed, stat)
        fits.append(float(np.mean(md)))
        print(f"seed {seed}: ticks {ticks} mean|ext| {fits[-1]:.5f}")
    k_ext = float(np.mean(fits))
    c_q_ext = int(round(2**16 / k_ext))
    print(f"K_EXT {k_ext:.5f} sd_seed {np.std(fits, ddof=1):.5f} C_Q_EXT {c_q_ext} (method C_Q {C_Q})")

    def method(p, ext):
        acc = sum(p._kt._acc[q] for q in range(p.p_parts))
        _set(p, np.abs(acc + ext).sum(dtype=np.int64), C_Q)

    def twin(p, ext):
        _set(p, np.abs(ext).sum(dtype=np.int64), c_q_ext)

    for name, hook in (("const", lambda p, e: None), ("method", method), ("twin", twin)):
        rates = [_walk(seed, hook)[0] for seed in SEEDS]
        print(f"RATE {name}: {np.mean(rates):.4f} sd_seed {np.std(rates, ddof=1):.4f} per-seed {np.round(rates, 4).tolist()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
