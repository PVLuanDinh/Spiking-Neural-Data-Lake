"""D3 E1 confirmatory read (PREREG A8 B1(c)-(d), A14 09:43Z-10:46Z; rule file seq_design_r3).

Per contrast: its own cap, sigma_plan and delta from the pilot guard output (e1_cap_pilot_r3.out),
its looks = looks(n_cap), its t-scale boundaries from r3; the seeds are consumed in the frozen order
(212..227, 47100..47189). At each look: efficacy if the paired t (of d, or of d + margin for a
non-inferiority contrast) reaches the boundary; non-binding futility at a look k < K whose
mde(n_k) <= delta, if the mean of d is below 0 (non-inferiority: below -margin). At the cap without
a crossing: NULL if mde(n_cap) <= delta, else INCONCLUSIVE. The wake stream is INCONCLUSIVE by
design (A14 10:43Z) and is reported only. E2's family members are not run, so family verdicts are
E1-partial.

usage: python -I e1_read.py <confirm.jsonl> <e1_cap_pilot_r3.out> <seq_design_r3.py>
"""

import hashlib
import importlib.util
import json
import re
import sys

import numpy as np
from scipy import stats

ORDER = tuple(range(212, 228)) + tuple(range(47100, 47190))
GAINS = (0.1, 0.3, 1.0, 3.0, 10.0)
ALPHA, MARGIN = 0.025, 0.10
R3_SHA12 = "edb169deba08"
LINE = re.compile(
    r"^(\w+)\s+(\w+) (\w+)-(\w+): .*sigma_plan ([0-9.]+) delta ([0-9.]+)( \(NI\))? "
    r"n_fixed \d+ n_cap (\d+)"
)


def load_seq(path):
    with open(path, "rb") as fh:
        if not hashlib.sha256(fh.read()).hexdigest().startswith(R3_SHA12):
            raise SystemExit("REFUSED: not seq_design r3")
    spec = importlib.util.spec_from_file_location("seq_design", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def main(argv):
    rows = [json.loads(x) for x in open(argv[0])]
    seq = load_seq(argv[2])
    mc, unmatched = {}, {}
    for r in rows:
        if "gain" in r:
            mc[(r["stream"], r["arm"], r["gain"], r["seed"])] = r["mc"]
            if r["arm"] == "ratematched" and r.get("UNMATCHED"):
                unmatched[(r["stream"], r["seed"])] = True
    seeds = [s for s in ORDER if ("rank1", "adapt", 1.0, s) in mc]
    print(
        f"seeds read: {len(seeds)} (frozen order), UNMATCHED rate-matched cells: {len(unmatched)}"
    )

    def d(stream, a, b, n):
        return np.array(
            [
                np.mean([mc[(stream, a, g, s)] - mc[(stream, b, g, s)] for g in GAINS])
                for s in seeds[:n]
            ]
        )

    contrasts = []
    for line in open(argv[1]):
        m = LINE.match(line)
        if m:
            c, s, a, b, sig, delta, ni, cap = m.groups()
            contrasts.append((c, s, a, b, float(sig), float(delta), bool(ni), int(cap)))
    verdicts = {}
    for c, s, a, b, sig, delta, ni, cap in contrasts:
        if cap > len(seeds):
            raise SystemExit(f"REFUSED: {c} {s} needs {cap} seeds, {len(seeds)} read")
        ns = seq.looks(cap)
        cs = seq.boundaries(ns, ALPHA)
        out = None
        for k, n in enumerate(ns):
            x = d(s, a, b, n)
            y = x + MARGIN if ni else x
            t = y.mean() / (y.std(ddof=1) / np.sqrt(n))
            lb = y.mean() - stats.t.ppf(1 - ALPHA, n - 1) * y.std(ddof=1) / np.sqrt(n)
            note = f"look {k + 1}/{len(ns)} n {n}: mean d {x.mean():+.4f} t {t:.3f} vs {cs[k]:.3f}"
            if t >= cs[k]:
                out = (
                    f"PASS ({note}; naive 97.5% lower bound of d {lb - (MARGIN if ni else 0):+.4f})"
                )
                break
            fut_ok = k < len(ns) - 1 and seq.mde(n, sig, ALPHA) <= delta
            if fut_ok and x.mean() < (-MARGIN if ni else 0.0):
                mde = seq.mde(n, sig, ALPHA)
                out = (
                    f"FUTILITY STOP ({note}; detectable effect mde {mde:.4f} vs delta {delta:.4f})"
                )
                break
        if out is None:
            kind = "NULL" if seq.mde(ns[-1], sig, ALPHA) <= delta else "INCONCLUSIVE"
            out = f"{kind} at cap ({note})"
        verdicts[(c, s)] = out
        print(f"{c:4s} {s:5s} {a}-{b}{' (NI 0.10)' if ni else ''}: {out}")
    for fam, prefix in (("F_M (E1 part)", ("C", "RM")), ("F_T (E1 part)", ("T",))):
        members = {k: v for k, v in verdicts.items() if k[0].startswith(prefix)}
        allpass = all(v.startswith("PASS") for v in members.values())
        print(
            f"{fam}: {sum(v.startswith('PASS') for v in members.values())}/{len(members)} PASS"
            f" -> {'all E1 members pass (E2 members owed)' if allpass else 'FAILS on E1'}"
        )
    print("-- report only --")
    for st in ("rank1", "multi", "wake"):
        for b in ("const", "cmatch", "ratematched", "broken", "best_gain", "best_single"):
            x = d(st, "adapt", b, len(seeds))
            lb = x.mean() - stats.t.ppf(1 - ALPHA, len(x) - 1) * x.std(ddof=1) / np.sqrt(len(x))
            print(
                f"{st:5s} adapt-{b:11s}: mean {x.mean():+.4f} sd {x.std(ddof=1):.4f} "
                f"one-sided 97.5% lower bound {lb:+.4f} (n {len(x)})"
            )
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
