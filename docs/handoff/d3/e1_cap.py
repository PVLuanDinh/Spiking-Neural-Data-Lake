"""D3 E1 seed cap from the pilot (PREREG A8 B1(a)-(b) and (d); A14 items 2 and 4, 09:40Z line).

Reads the pilot record (e1_run.py pilot, selection seeds) and, per contrast and stream, prints
the pilot mean and paired SD of the per-seed statistic (mean over the 5 gains of the MC
difference), sigma_plan (SD x the 80% upper-confidence factor), delta_c, and seq_design.guard's
n_cap at the family's target. The rate-matched contrast joins F_M on a stream whose gain-1 mean
drive (const arm) is more than 2% off k.
The wake stream is not sized (A14 item 5); its pilot d_const and d_rm are printed for the record.

seq_design.py is A8's frozen rule file (origin/claude/design-rows-docs-1205:
docs/handoff/design-rows/D3/seq_design.py). It is loaded from the given path and refused unless its
sha12 is r1 0fbdedf730f6 (A8 (d)) or r3 beside this file (seq_design_r3.py). r1 is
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

SEQ_SHA12 = ("0fbdedf730f6", "edb169deba08")  # r1 (A8 pin); r3, A14 09:51Z (the decided remedy)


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
M_E2_FM, M_E2_FT = 4, 3
CAMPAIGN_CAP = 106  # max(r1 103, r3 106), A14 09:43Z item 2; used for a wake-only file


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


def sized(seq_design, label, delta, sigma, m, reps, ni):
    """One contrast's guard; on r2, a FAIL gets A14 09:43Z item 3's one 200,000-rep re-run (final).
    Returns the cap (the higher of the two when re-run)."""
    g = seq_design.guard(delta, sigma, alpha=ALPHA, m=m, reps=reps)
    print(
        f"{label}sigma_plan {sigma:.4f} delta {delta:.4f}{' (NI)' if ni else ''} "
        f"n_fixed {g['n_fixed']} n_cap {g['n_cap']} looks {g['looks']} "
        f"guard {g['GUARD']} null {g['null_reject']:.4f} power {g['power']:.4f}"
    )
    if g["GUARD"] == "PASS" or not hasattr(seq_design, "RERUN_SEED"):
        return g["n_cap"]
    r = seq_design.guard(
        delta, sigma, alpha=ALPHA, m=m, reps=seq_design.RERUN_REPS, seed_base=seq_design.RERUN_SEED
    )
    print(
        f"    RE-RUN (final) at {seq_design.RERUN_REPS} reps, seed base {seq_design.RERUN_SEED}: "
        f"n_cap {r['n_cap']} guard {r['GUARD']} null {r['null_reject']:.5f} "
        f"power {r['power']:.4f}{'' if r['GUARD'] == 'PASS' else ' -> RETURNS TO THE REVIEWERS'}"
    )
    return max(g["n_cap"], r["n_cap"])


def main(argv):
    mc, drive = load(argv[0])
    with open(argv[0]) as fh:  # a wake file names its adaptive arm (A14 11:14Z: the twin may be it)
        wake_arm = json.loads(fh.readline()).get("wake_arm", "adapt")
    seq_design = load_seq(argv[1])
    reps = int(argv[2]) if len(argv) > 2 else seq_design.REPS
    seeds = sorted({k[3] for k in mc})
    n_p = len(seeds)
    ucf = math.sqrt((n_p - 1) / stats.chi2.ppf(0.20, n_p - 1))
    print(f"pilot seeds {seeds}, upper-confidence factor {ucf:.4f}, guard reps {reps}")
    rm_required = {}
    for s in [s_ for s_ in ("rank1", "multi", "wake") if s_ in drive]:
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
    for s in [s_ for s_ in ("rank1", "multi") if s_ in drive]:
        fam["F_M"] += [(n, s, a, b, ni) for n, a, b, ni in fm]
        if rm_required[s]:
            fam["F_M"].append(("RM", s, "adapt", "ratematched", False))
        fam["F_T"] += [(n, s, a, b, ni) for n, a, b, ni in ft]
    caps = {}
    for name, members in [(n_, m_) for n_, m_ in fam.items() if m_]:
        m = len(members) + (M_E2_FM if name == "F_M" else M_E2_FT)
        print(f"== {name}: m = {m}, target power {1 - 0.2 / m:.4f}")
        for c, s, a, b, ni in members:
            x = per_seed(mc, s, a, b, seeds)
            sd = float(np.std(x, ddof=1))
            sigma = sd * ucf
            delta = NI_MARGIN if ni else max(FLOOR, 0.5 * float(np.mean(x)))
            label = f"{c:4s} {s:5s} {a}-{b}: mean {np.mean(x):+.4f} sd {sd:.4f} "
            caps[(name, c, s)] = sized(seq_design, label, delta, sigma, m, reps, ni)
    if caps:
        print(f"E1 CAMPAIGN CAP = {max(caps.values())} (max over contrasts)")
    for b in ("const", "ratematched"):
        x = per_seed(mc, "wake", wake_arm, b, seeds)
        print(f"wake pilot d_{b}: per-seed {np.round(x, 4).tolist()} mean {np.mean(x):+.4f}")
    # A14 09:43Z item 4: the wake rate-matched contrast, same rule, m = 2 (both wake contrasts)
    x = per_seed(mc, "wake", wake_arm, "ratematched", seeds)
    sd = float(np.std(x, ddof=1))
    label = f"WAKE RM wake  adapt-ratematched: mean {np.mean(x):+.4f} sd {sd:.4f} "
    # n_cap >= n_fixed by construction, so a wake n_fixed above the campaign cap already does not
    # fit; the guard (whose cap search is slow at large n) runs only when n_fixed could fit.
    sigma, campaign = sd * ucf, (max(caps.values()) if caps else CAMPAIGN_CAP)
    nf = seq_design.n_fixed(NI_MARGIN / sigma, ALPHA, 1.0 - 0.2 / 2)
    print(f"{label}sigma_plan {sigma:.4f} n_fixed {nf} (campaign cap {campaign})")
    if nf > campaign:
        print(f"WAKE DOES NOT FIT: n_fixed {nf} > campaign cap {campaign} (n_cap >= n_fixed)")
    else:
        cap = sized(seq_design, label, NI_MARGIN, sigma, 2, reps, True)
        print(f"WAKE CAP = {cap} -> {'FITS' if cap <= campaign else 'DOES NOT FIT'}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
