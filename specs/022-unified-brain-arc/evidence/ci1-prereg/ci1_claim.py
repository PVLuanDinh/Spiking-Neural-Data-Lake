"""CI1 claim analysis (step 6): s5 endpoints, the rule g, the VOID bound and the s9 single-bar sequential design.

PREREG-DRAFT v6 s5 / s9. Reads run_ci1.py's per-arm results (<out>/<seed>_<arm>.json); runs nothing heavy.

  python ci1_claim.py metrics  --out DIR --seeds S1 S2 ...   per seed: ACC_final, F, BWT per arm; g; R - P_NAIVE
  python ci1_claim.py design   --s-pilot SD --cap N          n0, looks, boundaries, guards (sigma_plan = 1.728 x SD)
  python ci1_claim.py decide   --out DIR --seeds ... --s-pilot SD --cap N   the verdict at the current look
  python ci1_claim.py selftest                               planted null / planted effect / VOID bound, no data

s5 (fixed text, not tuned here):
  ACC_final = mean over the 20 classes of per-class dev accuracy after the last task (class-mean, not recording-weighted;
              the dev subset is 15 per class so the two agree, and the class mean is what s5 names).
  g_i = (E - P) - 0.5 (R - P) = E - 0.5 R - 0.5 P, E = E_SCOPED, P = P_NAIVE, R = P_NAIVE + replay.
  PASS iff the sequential test rejects H0: mean g <= 0, one-sided alpha .05.
  VOID iff the one-sided UPPER 80% bound of mean(R - P_NAIVE) < 3 pp (calibration: STOP, INCONCLUSIVE-BY-DESIGN).
  F = mean_{j<T} (max_{t<T} a(t,j) - a(T,j));  BWT = mean_{j<T} (a(T,j) - a(j,j)).
s9: Lan-DeMets O'Brien-Fleming spending calibrated by Monte Carlo on the t statistic at the actual looks and cap
(a single-bar sibling of D14's d14_seq_sim.py, which is NOT edited). The seed cap is the OWNER's (s9 table), so it is an
argument, never a constant here.
PROPOSAL (author, reviewers may amend before freeze): non-binding futility at look k = (mean g - EFFECT)/se <= -c_k,
the mirror of D14's two-sided bar; boundaries are calibrated ignoring futility, so stopping for futility can only lower
the false-claim rate.
"""

from __future__ import annotations

import argparse
import json
import math
import os
import sys

import numpy as np

EFFECT, ALPHA, POWER, VOID_PP = 0.03, 0.05, 0.80, 0.03
N_MIN, SEED, DRAWS = 5, 20261205, 20_000
SIGMA_INFLATION = 1.728  # s9: 80% upper bound of an SD from 4 seeds (3 df)
GATE_SLACK = 1.5  # guard (a): planted-null false claim <= 1.5 x ALPHA at sigma_plan, 2x and 0.5x
T80 = {1: 1.3764, 2: 1.0607, 3: 0.9785, 4: 0.9410, 5: 0.9195, 6: 0.9057, 7: 0.8960, 8: 0.8889, 9: 0.8834, 10: 0.8791}
CLAIM_ARMS = ("E_SCOPED", "P_NAIVE", "R")
REPORT_ARMS = ("E_REFIT", "P_SCOPED", "E_DEFAULT", "P_DEFAULT", "F", "PERMUTED", "J")


# ---------- endpoints ----------


def _task_classes(seed, t):
    from snn_data_lake.instruments import ci1_stream

    return [int(c) for c in ci1_stream.task_classes(seed, t)]


def a_matrix(tasks, seed):
    """a[t][j] = mean per-class accuracy on task j's classes after task t (1-based)."""
    T = len(tasks)
    cls = {j: _task_classes(seed, j) for j in range(1, T + 1)}
    return {
        t: {j: float(np.mean([tasks[t - 1]["accuracy"].get(str(c), 0.0) for c in cls[j]])) for j in range(1, T + 1)}
        for t in range(1, T + 1)
    }


def endpoints(result, seed, n_classes=20):
    tasks = result["tasks"]
    acc = tasks[-1]["accuracy"]
    acc_final = float(np.mean([acc.get(str(c), 0.0) for c in range(n_classes)]))  # an unscored class counts 0
    a, T = a_matrix(tasks, seed), len(tasks)
    if T < 2:
        return {"acc_final": acc_final, "F": None, "BWT": None, "T": T}
    F = float(np.mean([max(a[t][j] for t in range(1, T)) - a[T][j] for j in range(1, T)]))
    bwt = float(np.mean([a[T][j] - a[j][j] for j in range(1, T)]))
    return {"acc_final": acc_final, "F": F, "BWT": bwt, "T": T, "l_peak": result.get("l_peak")}


def g_of(e, r, p):
    return e - 0.5 * r - 0.5 * p


def upper80(x):
    """One-sided upper 80% bound of the mean (s5's VOID statistic); t(0.80; n-1)."""
    x = np.asarray(x, float)
    n = len(x)
    if n < 2:
        return float("inf")
    t = T80.get(n - 1, 0.8416)
    return float(x.mean() + t * x.std(ddof=1) / math.sqrt(n))


def load_metrics(out, seeds):
    rows = {}
    for s in seeds:
        row = {}
        for arm in CLAIM_ARMS + REPORT_ARMS:
            path = os.path.join(out, f"{s}_{arm}.json")
            if os.path.exists(path):
                row[arm] = endpoints(json.load(open(path)), s)
        missing = [a for a in CLAIM_ARMS if a not in row]
        if missing:
            raise SystemExit(f"REFUSED: seed {s} lacks claim arm(s) {missing}; g needs all three")
        e, r, p = (row[a]["acc_final"] for a in CLAIM_ARMS)
        row["g"], row["r_minus_p"] = g_of(e, r, p), r - p
        rows[s] = row
    return rows


# ---------- s9 sequential design (single bar) ----------


def phi_inv(p):
    lo, hi = -10.0, 10.0
    for _ in range(200):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if 0.5 * (1 + math.erf(mid / math.sqrt(2))) < p else (lo, mid)
    return (lo + hi) / 2


def obf_spent(frac):
    z = phi_inv(1 - ALPHA / 2)
    return 2 * (1 - 0.5 * (1 + math.erf(z / math.sqrt(frac) / math.sqrt(2))))


def looks_for(n0, cap):
    return sorted({max(N_MIN, math.ceil(n0 / 2)), n0, cap})


def _t(x, n, mu=0.0):
    f = x[:, :n]
    return (f.mean(1) - mu) / (f.std(1, ddof=1) / math.sqrt(n))


def boundaries(looks, cap, draws, rng):
    """c_k so P(first cross at look k | mean g = 0) = obf_spent(n_k/cap) increment; on t, so sigma-free."""
    x = rng.standard_normal((draws, cap))
    stats = np.stack([_t(x, n) for n in looks], 1)
    alive, cs, spent = np.ones(draws, bool), [], 0.0
    for k, n in enumerate(looks):
        target = obf_spent(n / cap) - spent
        s = np.sort(stats[alive, k])[::-1]
        idx = max(0, min(len(s) - 1, int(round(target * draws)) - 1))
        c = float(s[idx]) if target * draws >= 1 else float("inf")
        cs.append(c)
        hit = alive & (stats[:, k] >= c)
        spent += hit.sum() / draws
        alive &= ~hit
    return cs


def simulate(mean, sigma, looks, cs, cap, draws, rng, futility=True):
    x = mean + sigma * rng.standard_normal((draws, cap))
    out = {"PASS": 0, "FUTILE": 0}
    done = np.zeros(draws, bool)
    for n, c in zip(looks, cs, strict=True):
        p = ~done & (_t(x, n) >= c)
        f = ~done & ~p & (_t(x, n, EFFECT) <= -c) if futility else np.zeros(draws, bool)
        out["PASS"] += int(p.sum())
        out["FUTILE"] += int(f.sum())
        done |= p | f
    return {k: v / draws for k, v in out.items()} | {"INCONCLUSIVE": float((~done).mean())}


def design(s_pilot, cap, draws=DRAWS):
    if cap < N_MIN:
        raise SystemExit(f"REFUSED: cap {cap} < {N_MIN}")
    sp = SIGMA_INFLATION * s_pilot
    for n0 in range(N_MIN, cap + 1):
        looks = looks_for(n0, cap)
        cs = boundaries(looks, cap, draws, np.random.default_rng(SEED))
        power = simulate(EFFECT, sp, looks, cs, cap, draws, np.random.default_rng(SEED + 1))["PASS"]
        if power >= POWER:
            guard = {
                f"null_x{m}": simulate(0.0, m * sp, looks, cs, cap, draws, np.random.default_rng(SEED + 2))["PASS"]
                for m in (1, 2, 0.5)
            }
            ok = all(v <= GATE_SLACK * ALPHA for v in guard.values())
            return {"sigma_plan": sp, "cap": cap, "n0": n0, "looks": looks, "cs": cs, "power": power,
                    "guard_a": guard, "guard_ok": ok, "refused": not ok}
    return {"sigma_plan": sp, "cap": cap, "n0": None, "refused": True, "why": "no n0 <= cap reaches power .80"}


def decide(gs, des):
    """Verdict at the current number of counted seeds; only at a pre-registered look."""
    n = len(gs)
    if des.get("refused"):
        return {"verdict": "INCONCLUSIVE-BY-DESIGN", "n": n}
    if n not in des["looks"]:
        return {"verdict": "NOT-A-LOOK", "n": n, "looks": des["looks"]}
    x = np.asarray(gs, float)[None, :]
    k = des["looks"].index(n)
    c, t0, te = des["cs"][k], float(_t(x, n)[0]), float(_t(x, n, EFFECT)[0])
    if t0 >= c:
        v = "PASS"
    elif te <= -c:
        v = "RED"  # R-A: "does not retain half of replay's advantage at this scale"
    else:
        v = "RED-AT-CAP" if n == des["cap"] else "CONTINUE"
    return {"verdict": v, "n": n, "look": k + 1, "c": c, "t_vs_0": t0, "t_vs_effect": te, "mean_g": float(x.mean())}


# ---------- self-check ----------


def selftest():
    des = design(0.03, 20, draws=4000)
    assert des["n0"] and des["guard_ok"], des
    rng = np.random.default_rng(7)
    big = list(0.08 + 0.01 * rng.standard_normal(des["looks"][-1]))
    zero = list(-0.02 + 0.01 * rng.standard_normal(des["looks"][-1]))
    vb = decide(big[: des["looks"][0]], des)["verdict"]
    vz = decide(zero[: des["looks"][0]], des)["verdict"]
    assert vb == "PASS", vb  # planted effect passes at the first look
    assert vz in ("RED", "CONTINUE"), vz and vz != "PASS"
    assert decide(big[: des["looks"][0] + 1], des)["verdict"] in ("NOT-A-LOOK", "PASS")
    assert upper80([0.01, 0.0, 0.02, 0.01]) < VOID_PP and upper80([0.10, 0.08, 0.12, 0.09]) > VOID_PP  # VOID reachable
    assert abs(g_of(0.5, 0.6, 0.2) - 0.1) < 1e-12
    print(json.dumps({"selftest": "OK", "n0": des["n0"], "looks": des["looks"], "power": des["power"],
                      "guard_a": des["guard_a"]}))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=("metrics", "design", "decide", "selftest"))
    ap.add_argument("--out")
    ap.add_argument("--seeds", type=int, nargs="*")
    ap.add_argument("--s-pilot", type=float)
    ap.add_argument("--cap", type=int)
    ap.add_argument("--calibration", action="store_true", help="the 4-seed block: report-only, STOP rule applies")
    a = ap.parse_args()
    if a.cmd == "selftest":
        return selftest()
    if a.cmd == "design":
        print(json.dumps(design(a.s_pilot, a.cap)))
        return
    rows = load_metrics(a.out, a.seeds)
    gs = [rows[s]["g"] for s in a.seeds]
    rp = [rows[s]["r_minus_p"] for s in a.seeds]
    out = {"seeds": rows, "mean_g": float(np.mean(gs)), "sd_g": float(np.std(gs, ddof=1)) if len(gs) > 1 else None,
           "r_minus_p_upper80": upper80(rp)}
    out["void"] = out["r_minus_p_upper80"] < VOID_PP
    if a.calibration:  # s5: STOP (INCONCLUSIVE-BY-DESIGN) only on the bound; s_pilot = sd_g
        out["calibration"] = {"stop": out["void"], "s_pilot": out["sd_g"]}
    if a.cmd == "decide":
        out["decision"] = "VOID" if out["void"] else decide(gs, design(a.s_pilot, a.cap))
    print(json.dumps(out, default=str))


if __name__ == "__main__":
    sys.exit(main())
