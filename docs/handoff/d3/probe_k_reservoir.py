"""D3 exploratory probe (A14 draft): k's basis re-measured on TODAY's reservoir.

The PREREG's k (0.65896, probe_k_engine.py) was measured at int3 on pd_pool's posed-door pool fed
taught-problem texts. Since D14 the reservoir is Brain.reservoir (make_reservoir), driven by the
brain's own wake percepts. This probe builds a non-persisting brain on a throwaway home, runs wake
ticks, and records mean|drive| (|acc + ext_q| in quanta over n, the quantity D3's rule divides) per
reservoir tick, with the constant-THR spike rate beside it. Read-only, CPU. Exploratory: it fixes
the basis only; no confirmatory seed is read.

Two streams (A14 as decided 2026-12-05, both reviewers): "wake" = the brain's default wake stimulus
stream into Brain.reservoir (clock phase held at 0.25); "posed" = every taught problem's teach texts
(instruments/taught_problems, one epoch, teach seed = the brain seed) through
g5_readout_cells.pool_features into a RESET COPY of Brain.reservoir (copy.deepcopy, reset_carriers
per episode), the read F32 gives posed episodes. The POSED stream sets c_q; wake is reported. Seeds:
board claim SEEDS.md line 52 (104-107, k probe). The host settings are printed with the result.

usage: python -I probe_k_reservoir.py <stream: wake|posed> <wake ticks> <brain seed> [<seed> ...]
"""

import os
import sys
import tempfile

import numpy as np

EXT = []  # mean|ext_q| per step (A8 C2's k_ext basis for the ext-only twin's C_Q_EXT)


def _wrap(pool, md, rates):
    orig = pool.step
    scale = float(2**pool.frac_bits)

    def step(u):
        ext = pool._quantize_drive(pool.g * np.asarray(u, dtype=np.float64))
        md.append(float(np.abs(pool.acc + ext).sum()) / (pool.n * scale))
        EXT.append(float(np.abs(ext).sum()) / (pool.n * scale))
        out = orig(u)
        rates.append(float(out.mean()))
        return out

    pool.step = step


def run_posed(seed):
    import copy

    from snn_data_lake.engine.brain import make_brain
    from snn_data_lake.instruments import g5_readout_cells as rc
    from snn_data_lake.instruments import taught_problems as tp

    b = make_brain(seed=seed, persist=False)
    pool = copy.deepcopy(b.reservoir)  # the reset copy; the brain's own pool is never driven
    b.close()
    md, rates = [], []
    _wrap(pool, md, rates)
    texts = 0
    for pid in sorted(tp.PROBLEMS):
        for epoch in tp.PROBLEMS[pid].teach_epochs(seed, 1):
            for episode in epoch:
                pool.reset_carriers()
                for turn in episode:
                    rc.pool_features(pool, turn.text)
                    texts += 1
    return np.mean(md), np.std(md), np.mean(rates), len(md), texts


def run_wake(seed, ticks):
    from snn_data_lake.engine.brain import make_brain

    b = make_brain(seed=seed, persist=False)
    md, rates = [], []
    _wrap(b.reservoir, md, rates)
    for _ in range(ticks):
        b.clock.phase = 0.25  # awake: the default wake tick drives the reservoir
        b.tick()
    res_ticks = b.state()["reservoir_ticks"]
    b.close()
    return np.mean(md), np.std(md), np.mean(rates), len(md), res_ticks


def host():
    import platform
    import sysconfig

    from snn_data_lake.engine.brain import make_reservoir

    pool = make_reservoir(0)
    return (
        f"host: frac_bits {pool.frac_bits} p_parts {pool.p_parts} threads {pool.threads} "
        f"python {sys.version.split()[0]} "
        f"gil_disabled {sysconfig.get_config_var('Py_GIL_DISABLED')} "
        f"machine {platform.machine()} processor {platform.processor() or platform.platform()}"
    )


def main(argv):
    stream, ticks, seeds = argv[0], int(argv[1]), [int(s) for s in argv[2:]]
    if stream not in ("wake", "posed"):
        raise SystemExit("stream must be wake or posed")
    os.environ["NORD_HOME"] = tempfile.mkdtemp(prefix="d3-k-probe-")
    print(host())
    rows = []
    for seed in seeds:
        EXT.clear()
        if stream == "wake":
            mean_md, sd_md, rate, steps, n_in = run_wake(seed, ticks)
        else:
            mean_md, sd_md, rate, steps, n_in = run_posed(seed)
        rows.append((mean_md, rate, np.mean(EXT)))
        print(
            f"{stream} seed {seed}: inputs {n_in} pool steps {steps} "
            f"mean|drive| {mean_md:.5f} (step sd {sd_md:.5f}) const-THR rate {rate:.4f} "
            f"mean|ext| {np.mean(EXT):.5f}"
        )
    a = np.array(rows)
    sd = a[:, 0].std(ddof=1) if len(a) > 1 else float("nan")
    k = a[:, 0].mean()
    print(
        f"{stream} ALL: mean|drive| {k:.5f} sd_seed {sd:.5f} ({100 * sd / k:.2f}% of k) "
        f"rate {a[:, 1].mean():.4f} -> k = {k:.5f}, c_q = {round(2**16 / k)}"
    )
    ke, sde = a[:, 2].mean(), (a[:, 2].std(ddof=1) if len(a) > 1 else float("nan"))
    print(
        f"{stream} ALL ext-only: mean|ext| {ke:.5f} sd_seed {sde:.5f} ({100 * sde / ke:.2f}%) "
        f"-> k_ext = {ke:.5f}, c_q_ext = {round(2**16 / ke)}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
