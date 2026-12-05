"""A14 17:49Z rule 1 read: on multi_norm at gain 1, twin minus tmatch, 95% two-sided paired-t CI:
upper bound < +0.10 -> VANISHES (explanation holds); lower bound > +0.10 -> STAYS (explanation
wrong, read (ii) decides nothing); otherwise INCONCLUSIVE. twin minus const beside it;
rank1_sign read the same way, report-only; other gains report-only.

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
        if "gain" in r:
            rec[(r["stream"], r["gain"], r["seed"], r["arm"])] = r["mc"]
    seeds = sorted({k[2] for k in rec})
    for st in ("multi_norm", "rank1_sign"):
        for g in (1.0, 0.1, 0.3, 3.0, 10.0):
            d = {
                b: np.array([rec[(st, g, s, "broken")] - rec[(st, g, s, b)] for s in seeds])
                for b in ("tmatch", "const")
            }
            m, lo, hi = ci(d["tmatch"])
            label = "VANISHES" if hi < BAR else ("STAYS" if lo > BAR else "INCONCLUSIVE")
            tag = "RULE" if (st, g) == ("multi_norm", 1.0) else "report-only"
            mc, lc, hc = ci(d["const"])
            print(
                f"{st} gain {g}: twin-tmatch {m:+.3f} [{lo:+.3f}, {hi:+.3f}] -> {label} ({tag}) | "
                f"twin-const {mc:+.3f} [{lc:+.3f}, {hc:+.3f}] (n {len(seeds)})"
            )


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
