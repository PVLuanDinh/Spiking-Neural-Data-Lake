"""A14 18:02Z item 3 (amended 18:06Z): the nuisance-amplitude control. E1's multi stream, each
tick first rescaled to the seed's mean sum|drive|, then multiplied by a_t = exp(s z - s^2/2)
(mean 1, CV v; z from default_rng(seed * 1000 + 29), independent of the targets), levels v = 0,
0.05, 0.15, 0.30 and W (the wake median per-tick CV), plus the plain multi stream as an unlabelled
reference row. Gain 1. Arms: twin ("broken", C_Q_EXT), tmatch (the twin's own mean thr, fixed),
const 1.0. E1's capacity function. One JSON line per (level, seed, arm). Read with
e1_ampctl_read.py.

usage: python -I e1_ampctl.py <out.jsonl> <seed> [...]
"""

import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import e1_run  # noqa: E402

CONTROL_SEEDS = ()  # board line for the 32 dev seeds, filled when the coordinator passes it
WAKE_W = None  # the wake median per-tick CV from e1_ampspread.py (A14 18:02Z item 2), written first
LEVELS = (0.0, 0.05, 0.15, 0.30)  # + WAKE_W, appended in main once written


def nuisance(seed, v):
    """A14 18:02Z item 3 as amended 18:06Z: E1's multi stream with each tick rescaled to the seed's
    mean sum|drive|, then times a_t (mean 1, CV v), independent of the targets. v None = plain."""
    inputs, ys, _, _ = e1_run.stream(seed, "multi")
    if v is None:  # A14 18:06Z: the plain multi stream, the unlabelled reference row
        return inputs, ys
    amp = np.array([np.abs(u).sum() for u in inputs])
    inputs = [u * (amp.mean() / m) for u, m in zip(inputs, amp, strict=True)]  # normalised first
    s = math.sqrt(math.log1p(v * v))
    z = np.random.default_rng(seed * 1000 + 29).standard_normal(len(inputs))
    a = np.exp(s * z - s * s / 2)
    return [u * ai for u, ai in zip(inputs, a, strict=True)], ys


def main(argv):
    out, seeds = argv[0], [int(s) for s in argv[1:]]
    e1_run._refuse(seeds, CONTROL_SEEDS, "control")
    if WAKE_W is None:
        raise SystemExit("REFUSED: level W (the wake median CV) is not written yet")
    global LEVELS
    LEVELS = (None, *LEVELS, WAKE_W)
    with open(out, "a") as fh:
        e1_run._write(fh, e1_run.host())
        for s in seeds:
            for v in LEVELS:
                inputs, ys = nuisance(s, v)
                twin = e1_run.cell(s, 1.0, "broken", inputs, ys, "drive")
                for arm, r in (
                    ("broken", twin),
                    ("const", e1_run.cell(s, 1.0, 1.0, inputs, ys, "drive")),
                    ("tmatch", e1_run.cell(s, 1.0, twin["thr"], inputs, ys, "drive")),
                ):
                    e1_run._write(fh, {"level": v, "seed": s, "arm": arm, **r})


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
