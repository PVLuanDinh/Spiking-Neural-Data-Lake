"""D3 PHASE-1 read-only probe #3: k's basis on the ENGINE's own percepts.

pd_pool(seed, "carried"-mode) + pool_features(pool, text) over every taught problem's teach texts
(DEV seeds), the PosedActor feature path. Records mean|drive| (fixed point, the quantity the rule
divides) per pool tick by wrapping the instance's step; constant-THR rate alongside.
"""

import sys

import numpy as np

from snn_data_lake.instruments import g5_readout_cells as rc
from snn_data_lake.instruments import taught_problems as tp

SEEDS = (100, 101, 102, 103)


def main():
    mode = next(iter(rc.PD_POOL_MODES))
    for m, (form, neuter) in rc.PD_POOL_MODES.items():
        if not neuter and form == "carried":
            mode = m
    print("mode", mode, rc.PD_POOL_MODES[mode], "config", rc.PD_POOL_CONFIG)
    per_seed = []
    for seed in SEEDS:
        pool = rc.pd_pool(seed, mode)
        md, rates = [], []
        orig = pool.step
        scale = float(2**pool.frac_bits)

        def step(u, _orig=orig, _pool=pool, _md=md, _rates=rates):
            ext = _pool._quantize_drive(_pool.g * np.asarray(u, dtype=np.float64))
            acc = sum(_pool._kt._acc[p] for p in range(_pool.p_parts))
            _md.append(float(np.abs(acc + ext).sum()) / (_pool.n * scale))
            out = _orig(u)
            _rates.append(float(out.mean()))
            return out

        pool.step = step
        texts = 0
        for pid in sorted(tp.PROBLEMS):
            prob = tp.PROBLEMS[pid]
            for epoch in prob.teach_epochs(seed, 1):
                for ep in epoch:
                    for turn in ep:
                        rc.pool_features(pool, turn.text)
                        texts += 1
                    pool.reset_carriers()
        per_seed.append((np.mean(md), np.mean(rates)))
        print(f"seed {seed}: texts {texts} ticks {len(md)} mean|drive| {np.mean(md):.5f} "
              f"(tick sd {np.std(md):.5f}) const-THR rate {np.mean(rates):.4f}")
    a = np.array(per_seed)
    print(f"ALL: mean|drive| {a[:, 0].mean():.5f} sd_seed {a[:, 0].std(ddof=1):.5f} "
          f"rate {a[:, 1].mean():.4f} sd_seed {a[:, 1].std(ddof=1):.4f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
