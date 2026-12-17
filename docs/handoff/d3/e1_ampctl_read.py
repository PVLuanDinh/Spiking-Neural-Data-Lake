"""A14 18:02Z items 3-4 read: per nuisance level v, twin minus tmatch and twin minus const at
gain 1, 95% two-sided paired-t CI, each labelled VANISHES (upper bound < +0.10) / STAYS (lower
bound > +0.10) / INCONCLUSIVE; then the measured cut (largest v > 0 where twin minus tmatch
VANISHES, or none). Quoted beside it every time: read (i)'s rank1 at gain 1, +0.751
[+0.719, +0.784].

usage: python -I e1_ampctl_read.py <rows.jsonl>
"""

import json
import sys

import numpy as np
from scipy import stats

BAR = 0.10


def ci(x):
    h = stats.t.ppf(0.975, len(x) - 1) * x.std(ddof=1) / np.sqrt(len(x))
    return x.mean(), x.mean() - h, x.mean() + h


def main(argv):
    rec = {}
    for line in open(argv[0]):
        r = json.loads(line)
        if "level" in r:
            rec[(r["level"], r["seed"], r["arm"])] = r["mc"]
    seeds = sorted({k[1] for k in rec})
    cut = None
    for v in sorted({k[0] for k in rec}, key=lambda x: -1 if x is None else x):
        out = []
        for b in ("tmatch", "const"):
            m, lo, hi = ci(np.array([rec[(v, s, "broken")] - rec[(v, s, b)] for s in seeds]))
            label = "VANISHES" if hi < BAR else ("STAYS" if lo > BAR else "INCONCLUSIVE")
            if v is None:
                label = "(reference, unlabelled)"
            out.append(f"twin-{b} {m:+.3f} [{lo:+.3f}, {hi:+.3f}] {label}")
            if b == "tmatch" and v and label == "VANISHES":
                cut = v
        name = "plain multi" if v is None else f"level {v:.4f}"
        print(f"{name} (n {len(seeds)}): " + " | ".join(out))
    none = "none (any live CV >= 0.05 counts as varying)"
    print(f"measured cut: {cut if cut is not None else none}")
    print(
        "beside it (read (i)): rank1 gain 1, amplitude is the signal, twin +0.751 [+0.719, +0.784]"
    )


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
