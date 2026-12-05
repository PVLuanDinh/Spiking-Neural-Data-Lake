"""A14 17:49Z rule 1: the constant-amplitude control. Streams: multi-norm (E1's multi stream, each
tick's drive rescaled so sum|drive| equals the seed's stream mean; direction kept) and rank1-sign
(y in {-m, +m}, m = the seed's mean y, times rank1's pattern; targets the same y). Arms: twin
("broken", C_Q_EXT), const 1.0, tmatch (the twin's own mean thr on that stream and gain, fixed).
All five gains, E1's capacity function. One JSON line per (stream, gain, seed, arm). Read with
e1_ampctl_read.py at gain 1 under the 17:49Z rule.

usage: python -I e1_ampctl.py <out.jsonl> <seed> [...]
"""

import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import e1_run  # noqa: E402

CONTROL_SEEDS = ()  # board line for the 24 dev seeds, filled when the coordinator passes it


def streams(seed):
    from snn_data_lake.reservoir import recurrent_pool as rp

    inputs, ys, _, _ = e1_run.stream(seed, "multi")
    amp = np.array([np.abs(u).sum() for u in inputs])
    norm = [u * (amp.mean() / a) for u, a in zip(inputs, amp, strict=True)]
    w_in = e1_run._pool(seed, False).w_in
    rng = np.random.default_rng(seed * 1000 + 17)  # e1_run.stream's rank1 draws, in its order
    pat = rp.drive(w_in, rng.random(rp.N_IN))
    y = rng.random((e1_run.TICKS, 1))
    ysign = y.mean() * np.where(y >= 0.5, 1.0, -1.0)
    return {"multi_norm": (norm, ys), "rank1_sign": ([v[0] * pat for v in ysign], ysign)}


def main(argv):
    out, seeds = argv[0], [int(s) for s in argv[1:]]
    e1_run._refuse(seeds, CONTROL_SEEDS, "control")
    with open(out, "a") as fh:
        e1_run._write(fh, e1_run.host())
        for s in seeds:
            for name, (inputs, ys) in streams(s).items():
                for g in e1_run.GAINS:
                    twin = e1_run.cell(s, g, "broken", inputs, ys, "drive")
                    for arm, r in (
                        ("broken", twin),
                        ("const", e1_run.cell(s, g, 1.0, inputs, ys, "drive")),
                        ("tmatch", e1_run.cell(s, g, twin["thr"], inputs, ys, "drive")),
                    ):
                        e1_run._write(fh, {"stream": name, "gain": g, "seed": s, "arm": arm, **r})


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
