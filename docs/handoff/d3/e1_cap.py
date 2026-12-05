"""D3 E1 seed cap from the pilot (PREREG A8 B1(a)-(b) and (d); A14 items 2 and 4, 09:40Z line).

Reads the pilot record (e1_run.py pilot, selection seeds) and, per contrast and stream, prints
the pilot mean and paired SD of the per-seed statistic (mean over the 5 gains of the MC
difference), sigma_plan (SD x the 80% upper-confidence factor), delta_c, and seq_design.guard's
n_cap at the family's target. The rate-matched contrast joins F_M on a stream whose gain-1 mean
drive (const arm) is more than 2% off k.
The wake stream is not sized (A14 item 5); its pilot d_const and d_rm are printed for the record.

seq_design.py is A8's frozen rule file (origin/claude/design-rows-docs-1205:
docs/handoff/design-rows/D3/seq_design.py). It is loaded from the given path and refused unless its
sha12 is r1 0fbdedf730f6 (A8 (d)) or the r2 draft beside this file (seq_design_r2.py). r1 is
not copied here, so it stays byte-identical.

usage: python -I e1_cap.py <pilot.jsonl> <seq_design.py> [reps]
"""

import hashlib
import importlib.util
import json
import math
import sys
from collections import defaultdict

import numpy as np
from scipy import stats

SEQ_SHA12 = ("0fbdedf730f6", "d89185d585b2")  # r1 (A8 pin); r2 draft, A8 (d) remedy


def load_seq(path):
    with open(path, "rb") as fh:
        sha = hashlib.sha256(fh.read()).hexdigest()
    if sha[:12] not in SEQ_SHA12:
        raise SystemExit(f"REFUSED: seq_design sha {sha[:12]}, A8 pins {SEQ_SHA12}")
    spec = importlib.util.spec_from_file_location("seq_design", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


K = 0.66545  # A14 item 1, twelve seeds
GAINS = (0.1, 0.3, 1.0, 3.0, 10.0)
FLOOR, NI_MARGIN, ALPHA = 0.10, 0.10, 0.025
M_E2_FM, M_E2_FT = 4, 3  # A8 B1(a): E2's members of each family


def load(path):
    mc, drive = {}, defaultdict(list)
    with open(path) as fh:
        for line in fh:
            r = json.loads(line)
            if "arm" not in r or "gain" not in r:
                continue
            mc[(r["stream"], r["arm"], r["gain"], r["seed"])] = r["mc"]
            if r["arm"] == "const" and r["gain"] == 1.0:
                drive[r["stream"]].append(r["drive"])
    return mc, drive


def per_seed(mc, stream, a, b, seeds):
    return np.array(
        [np.mean([mc[(stream, a, g, s)] - mc[(stream, b, g, s)] for g in GAINS]) for s in seeds]
    )


def main(argv):
    mc, drive = load(argv[0])
    seq_design = load_seq(argv[1])
    reps = int(argv[2]) if len(argv) > 2 else seq_design.REPS
    seeds = sorted({k[3] for k in mc})
    n_p = len(seeds)
    ucf = math.sqrt((n_p - 1) / stats.chi2.ppf(0.20, n_p - 1))
    print(f"pilot seeds {seeds}, upper-confidence factor {ucf:.4f}, guard reps {reps}")
    rm_required = {}
    for s in ("rank1", "multi", "wake"):
        d = float(np.mean(drive[s]))
        rm_required[s] = abs(d - K) / K > 0.02
        print(
            f"stream {s}: gain-1 mean drive {d:.5f} vs k {K} ({100 * (d - K) / K:+.1f}%), "
            f"rate-matched {'REQUIRED' if rm_required[s] else 'reported only'}"
        )
    fm = [
        ("C1", "adapt", "const", False),
        ("C2", "adapt", "cmatch", False),
        ("C3a", "adapt", "best_gain", True),
        ("C3b", "adapt", "best_single", False),
        ("C4", "adapt", "broken", False),
    ]
    ft = [
        ("T1", "broken", "const", False),
        ("T2", "broken", "tmatch", False),
        ("T3a", "broken", "best_gain", True),
        ("T3b", "broken", "best_single", False),
    ]
    fam = {"F_M": [], "F_T": []}
    for s in ("rank1", "multi"):
        fam["F_M"] += [(n, s, a, b, ni) for n, a, b, ni in fm]
        if rm_required[s]:
            fam["F_M"].append(("RM", s, "adapt", "ratematched", False))
        fam["F_T"] += [(n, s, a, b, ni) for n, a, b, ni in ft]
    caps = {}
    for name, members in fam.items():
        m = len(members) + (M_E2_FM if name == "F_M" else M_E2_FT)
        print(f"== {name}: m = {m}, target power {1 - 0.2 / m:.4f}")
        for c, s, a, b, ni in members:
            x = per_seed(mc, s, a, b, seeds)
            sd = float(np.std(x, ddof=1))
            sigma = sd * ucf
            delta = NI_MARGIN if ni else max(FLOOR, 0.5 * float(np.mean(x)))
            g = seq_design.guard(delta, sigma, alpha=ALPHA, m=m, reps=reps)
            caps[(name, c, s)] = g["n_cap"]
            print(
                f"{c:4s} {s:5s} {a}-{b}: mean {np.mean(x):+.4f} sd {sd:.4f} "
                f"sigma_plan {sigma:.4f} delta {delta:.4f}{' (NI)' if ni else ''} "
                f"n_fixed {g['n_fixed']} n_cap {g['n_cap']} looks {g['looks']} "
                f"guard {g['GUARD']} null {g['null_reject']:.4f} power {g['power']:.4f}"
            )
    print(f"E1 CAMPAIGN CAP = {max(caps.values())} (max over contrasts)")
    for b in ("const", "ratematched"):
        x = per_seed(mc, "wake", "adapt", b, seeds)
        print(
            f"wake pilot d_{b}: per-seed {np.round(x, 4).tolist()} "
            f"mean {np.mean(x):+.4f} (not sized)"
        )
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
