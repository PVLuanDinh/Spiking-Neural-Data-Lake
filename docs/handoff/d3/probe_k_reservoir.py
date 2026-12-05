"""D3 exploratory probe (A14 draft): k's basis re-measured on TODAY's reservoir.

The PREREG's k (0.65896, probe_k_engine.py) was measured at int3 on pd_pool's posed-door pool fed
taught-problem texts. Since D14 the reservoir is Brain.reservoir (make_reservoir), driven by the
brain's own wake percepts. This probe builds a non-persisting brain on a throwaway home, runs wake
ticks, and records mean|drive| (|acc + ext_q| in quanta over n, the quantity D3's rule divides) per
reservoir tick, with the constant-THR spike rate beside it. Read-only, CPU. Exploratory: it fixes the
basis only; no confirmatory seed is read.

usage: python -I probe_k_reservoir.py <ticks> <brain seed> [<brain seed> ...]
"""

import os
import sys
import tempfile

import numpy as np


def run(seed, ticks):
    from snn_data_lake.engine.brain import make_brain

    b = make_brain(seed=seed, persist=False)
    pool = b.reservoir
    md, rates = [], []
    orig = pool.step
    scale = float(2**pool.frac_bits)

    def step(u):
        ext = pool._quantize_drive(pool.g * np.asarray(u, dtype=np.float64))
        md.append(float(np.abs(pool.acc + ext).sum()) / (pool.n * scale))
        out = orig(u)
        rates.append(float(out.mean()))
        return out

    pool.step = step
    for _ in range(ticks):
        b.clock.phase = 0.25  # awake: the default wake tick drives the reservoir
        b.tick()
    b.close()
    return np.mean(md), np.std(md), np.mean(rates), len(md), b.state()["reservoir_ticks"]


def main(argv):
    ticks, seeds = int(argv[0]), [int(s) for s in argv[1:]]
    os.environ["NORD_HOME"] = tempfile.mkdtemp(prefix="d3-k-probe-")
    rows = []
    for seed in seeds:
        mean_md, sd_md, rate, steps, res_ticks = run(seed, ticks)
        rows.append((mean_md, rate))
        print(
            f"seed {seed}: reservoir ticks {res_ticks} pool steps {steps} mean|drive| {mean_md:.5f} "
            f"(step sd {sd_md:.5f}) const-THR rate {rate:.4f}"
        )
    a = np.array(rows)
    sd = a[:, 0].std(ddof=1) if len(a) > 1 else float("nan")
    print(
        f"ALL: mean|drive| {a[:, 0].mean():.5f} sd_seed {sd:.5f} rate {a[:, 1].mean():.4f} "
        f"-> k = mean|drive| / LSM_THRESH = {a[:, 0].mean():.5f}, c_q = {round(2**16 / a[:, 0].mean())}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
