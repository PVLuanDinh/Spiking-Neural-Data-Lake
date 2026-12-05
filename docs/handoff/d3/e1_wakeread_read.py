"""D3 long wake read, the read (A14 10:59Z / 11:15Z item 4): the ext-only twin ("broken") at 4,800
percepts, seeds 47200-47330 in order, looks 33/66/99/131, r3 t boundaries.

Gating pair (item 5's rule, m = 2, non-inferiority at margin 0.10): d_rm = twin - its rate-matched
constant, d_const = twin - constant 1.0; the paired t of d + 0.10 against each look's boundary;
PASS when both have crossed. Non-binding futility (A8 (c)) at a look k < K whose mde(n_k) <= 0.10:
a contrast whose mean d is below -0.10 there stops. Printed at each look: n, means, t, boundary,
naive lower bounds, and which outcome the look gives. A no-crossing cap reads per A14 11:40Z: HARM
when a gating contrast's one-sided 97.5% upper bound is below 0 (harm record); otherwise
"NO-HARM NOT SHOWN (powered), no harm record", with a words flag when a point mean is below -0.10.
Report-only: the per-tick method vs its own rate-matched constant, the 2,400-prefix differences,
each arm's rate and drive.

usage: python -I e1_wakeread_read.py <launch dir> <seq_design_r3.py>
"""

import glob
import hashlib
import importlib.util
import json
import os
import sys

import numpy as np
from scipy import stats

ORDER = tuple(range(47200, 47331))
GAINS = (0.1, 0.3, 1.0, 3.0, 10.0)
ALPHA, MARGIN, SIGMA_PLAN, CAP = 0.025, 0.10, 0.3473, 131


def load_seq(path):
    with open(path, "rb") as fh:
        if not hashlib.sha256(fh.read()).hexdigest().startswith("edb169deba08"):
            raise SystemExit("REFUSED: not seq_design r3")
    spec = importlib.util.spec_from_file_location("seq_design", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def main(argv):
    seq = load_seq(argv[1])
    rec = {}
    for f in glob.glob(os.path.join(argv[0], "seed_*.jsonl")):
        if not os.path.exists(f.replace(".jsonl", ".done")):
            continue
        for line in open(f):
            r = json.loads(line)
            if "host" in r:
                assert r["host"]["blas_threads"]["OMP_NUM_THREADS"] == "1", f
            elif "gain" in r:
                rec[(r["arm"], r["gain"], r["seed"])] = r
    done = [s for s in ORDER if ("broken", 1.0, s) in rec]
    prefix = []
    for s in ORDER:  # looks read the first n_k seeds IN ORDER: stop at the first missing seed
        if s not in done:
            break
        prefix.append(s)
    print(f"seeds finished {len(done)}, in-order prefix {len(prefix)}")

    def d(a, b, seeds, key="mc"):
        return np.array(
            [np.mean([rec[(a, g, s)][key] - rec[(b, g, s)][key] for g in GAINS]) for s in seeds]
        )

    ns = seq.looks(CAP)
    cs = seq.boundaries(ns, ALPHA)
    out = "continue"
    for k, n in enumerate(ns):
        if n > len(prefix):
            print(f"look {k + 1} (n {n}): not reached")
            break
        line = [f"look {k + 1}/{len(ns)} n {n} boundary {cs[k]:.3f}"]
        crossed, futile, bounds = [], [], []
        fut_ok = k < len(ns) - 1 and seq.mde(n, SIGMA_PLAN, ALPHA) <= MARGIN
        for name, b in (("d_rm", "ratematched"), ("d_const", "const")):
            x = d("broken", b, prefix[:n])
            t = (x.mean() + MARGIN) / (x.std(ddof=1) / np.sqrt(n))
            lb = x.mean() - stats.t.ppf(1 - ALPHA, n - 1) * x.std(ddof=1) / np.sqrt(n)
            crossed.append(t >= cs[k])
            futile.append(fut_ok and x.mean() < -MARGIN)
            ub = x.mean() + stats.t.ppf(1 - ALPHA, n - 1) * x.std(ddof=1) / np.sqrt(n)
            bounds.append((name, x.mean(), lb, ub))
            line.append(f"{name} mean {x.mean():+.4f} t(d+0.10) {t:.3f} naive LB {lb:+.4f}")
        out = "PASS" if all(crossed) else ("FUTILITY (harm)" if any(futile) else "continue")
        if not all(crossed) and not any(futile) and k == len(ns) - 1:  # A14 11:40Z cap labels
            harm = any(ub < 0 for _, _, _, ub in bounds)
            out = "NO-HARM NOT SHOWN (powered), no harm record"
            if harm:
                out = "HARM (cap, upper bound < 0)"
        print(" | ".join(line) + f" -> {out}")
        if k == len(ns) - 1 and not all(crossed) and not any(futile):
            for name, m, lb, ub in bounds:
                flag = " (estimated below the margin, not demonstrated)" if m < -MARGIN else ""
                print(f"  cap {name}: mean {m:+.4f} 97.5% LB {lb:+.4f} UB {ub:+.4f}{flag}")
            print("  re-bind ask: NOT SENT (no crossing)")
        if out != "continue":
            break
    if out == "continue":  # nothing beyond the gating looks is read before the read has ended
        return 0
    print("-- report only (in-order prefix) --")
    for name, a, b, key in (
        ("method - its rate-matched", "adapt", "ratematched_adapt", "mc"),
        ("method - 1.0", "adapt", "const", "mc"),
        ("twin - method", "broken", "adapt", "mc"),
        ("twin - rate-matched, 2,400 prefix", "broken", "ratematched", "mc_prefix2400"),
        ("method - its rate-matched, 2,400 prefix", "adapt", "ratematched_adapt", "mc_prefix2400"),
    ):
        x = d(a, b, prefix, key)
        print(f"{name}: mean {x.mean():+.4f} sd {x.std(ddof=1):.4f} (n {len(x)})")
    for arm in ("broken", "ratematched", "adapt", "ratematched_adapt", "const"):
        rate = np.mean([rec[(arm, g, s)]["rate"] for g in GAINS for s in prefix])
        drive = np.mean([rec[(arm, 1.0, s)]["drive"] for s in prefix])
        print(f"arm {arm}: mean rate {rate:.4f}, gain-1 mean drive {drive:.4f}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
