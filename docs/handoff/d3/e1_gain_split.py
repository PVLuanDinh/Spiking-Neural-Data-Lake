"""A14 17:39Z read (i), report-only: the twin ("broken") per gain on E1's rank1/multi (106
confirmatory seeds, e1_confirm.jsonl.gz) and on the wake read's look-2 seeds (66). Contrasts: twin
minus const 1.0; twin minus its own matched constant (E1: tmatch, the twin's mean thr held fixed;
confirm's "ratematched" was matched to the per-tick method, so it is not the twin's); wake: twin
minus its rate-matched constant. Mean, 95% two-sided paired-t CI, mean rates.

usage: python -I e1_gain_split.py <e1_confirm.jsonl.gz> <wake launch dir>
"""

import glob
import gzip
import json
import os
import sys

import numpy as np
from scipy import stats

GAINS = (0.1, 0.3, 1.0, 3.0, 10.0)
WAKE_SEEDS = tuple(range(47200, 47266))


def ci(x):
    h = stats.t.ppf(0.975, len(x) - 1) * x.std(ddof=1) / np.sqrt(len(x))
    return f"{x.mean():+.3f} [{x.mean() - h:+.3f}, {x.mean() + h:+.3f}]"


def table(rec, streams, seeds, matched):
    for st in streams:
        print(f"-- {st} (n {len(seeds)}) --")
        for g in GAINS:
            m = {
                a: np.array([rec[(st, a, g, s)]["mc"] for s in seeds])
                for a in ("broken", "const", matched)
            }
            r = {
                a: np.mean([rec[(st, a, g, s)]["rate"] for s in seeds]) for a in ("broken", "const")
            }
            d_c, d_m = ci(m["broken"] - m["const"]), ci(m["broken"] - m[matched])
            rates = f"rate twin {r['broken']:.4f} const {r['const']:.4f}"
            print(f"gain {g:>4}: twin-const {d_c} | twin-{matched} {d_m} | {rates}")


def main(argv):
    rec = {}
    for line in gzip.open(argv[0], "rt"):
        r = json.loads(line)
        if "gain" in r:
            rec[(r["stream"], r["arm"], r["gain"], r["seed"])] = r
    seeds = sorted({k[3] for k in rec})
    table(rec, ("rank1", "multi"), seeds, "tmatch")
    wake = {}
    for f in glob.glob(os.path.join(argv[1], "seed_*.jsonl")):
        for line in open(f):
            r = json.loads(line)
            if "gain" in r and r["seed"] in WAKE_SEEDS:
                wake[("wake", r["arm"], r["gain"], r["seed"])] = r
    table(wake, ("wake",), WAKE_SEEDS, "ratematched")


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
