"""CI1 claim analysis (step 6): s5 endpoints, the rule g, the VOID bound and the s9 single-bar sequential design.

PREREG-DRAFT v6 s5 / s9. Reads run_ci1.py's per-arm results (<out>/<seed>_<arm>.json); runs nothing heavy.

  python ci1_claim.py metrics  --out DIR --seeds S1 S2 ...   per seed: ACC_final, F, BWT per arm; g; R - P_NAIVE
  python ci1_claim.py design   --s-pilot SD --cap N          n0, looks, boundaries, guards (sigma_plan = 1.728 x SD)
  python ci1_claim.py decide   --out DIR --seeds ... --s-pilot SD --cap N   the verdict at the current look
  python ci1_claim.py selftest                               planted null / planted effect / VOID bound, no data

s5 (fixed text, not tuned here):
  ACC_final = mean over the 20 classes of per-class dev acc after the last task (class mean, not recording-weighted;
              the dev subset is 15 per class so the two agree, and the class mean is what s5 names).
  g_i = (E - P) - 0.5 (R - P) = E - 0.5 R - 0.5 P, E = E_SCOPED, P = P_NAIVE, R = P_NAIVE + replay.
  PASS iff the sequential test rejects H0: mean g <= 0, one-sided alpha .05.
  VOID iff the one-sided UPPER 80% bound of mean(R - P_NAIVE) < 3 pp (calibration: STOP, INCONCLUSIVE-BY-DESIGN).
  F = mean_{j<T} (max_{t<T} a(t,j) - a(T,j));  BWT = mean_{j<T} (a(T,j) - a(j,j)).
  Note (reviewer B): F's max over t < T includes boundaries before task j was trained (a(t,j) near 0 there), so it
  equals the max over j <= t < T unless an untrained class scores above its trained peak; reported as written in s5.
s9: Lan-DeMets O'Brien-Fleming spending calibrated by Monte Carlo on the t statistic at the actual looks and cap
(a single-bar sibling of D14's d14_seq_sim.py, which is NOT edited). The seed cap is the OWNER's (s9 table), so it is an
argument, never a constant here.
Folded reviewer round 1 (both CHALLENGE on bf942ef9):
  n0 = the fixed-sample n (smallest n whose design with the cap SET TO n reaches power .80 at sigma_plan); looks at
  max(5, ceil(n0/2)), n0 and the owner's cap; boundaries calibrated on those looks against the real cap.
  Guard (a) runs with futility OFF (non-binding: it must hold for an analyst who ignores futility); power keeps it on.
  Labels: t vs 0 >= c_k PASS; t vs 0 <= -c_k RED (R-A, "does not retain half of replay's advantage at this scale");
  t vs EFFECT <= -c_k FUTILE ("a 3 pp surplus is ruled out at look k"), only where the look's mde <= 3 pp (P1
  amendment), else CONTINUE; undecided at the cap RED-AT-CAP only if mde <= 3 pp, else INCONCLUSIVE (P8 item 4).
  The mde (one-sided .05, power .80, measured SD) is printed beside every verdict.
  The design is frozen ONCE after calibration (`design --write FILE`); `decide` reads that file (its sha256 is printed
  and pinned in the A-section), never recomputes. VOID is read only at registered looks, on the full sample so far.
"""

from __future__ import annotations

import argparse
import json
import math
import os
import sys

import numpy as np
from scipy import stats

EFFECT, ALPHA, POWER, VOID_PP = 0.03, 0.05, 0.80, 0.03
N_MIN, SEED, DRAWS = 5, 20261205, 200_000  # reviewer A: >= 200k for the frozen design
SIGMA_INFLATION = 1.728  # s9: 80% upper bound of an SD from 4 seeds (3 df)
GATE_SLACK = 1.5  # guard (a): planted-null false claim <= 1.5 x ALPHA at sigma_plan, 2x and 0.5x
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
    t = float(stats.t.ppf(0.80, n - 1))  # exact for any df (3 df: 0.9785, s5)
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


def mde(sd, n):
    """One-sided .05, power .80 minimal detectable mean at n seeds and SD sd (t quantiles)."""
    if n < 2 or sd is None:
        return float("inf")
    return float((stats.t.ppf(1 - ALPHA, n - 1) + stats.t.ppf(POWER, n - 1)) * sd / math.sqrt(n))


def _power(sp, looks, cap, draws):
    cs = boundaries(looks, cap, draws, np.random.default_rng(SEED))
    return cs, simulate(EFFECT, sp, looks, cs, cap, draws, np.random.default_rng(SEED + 1))["PASS"]


def design(s_pilot, cap, draws=DRAWS):
    if cap < N_MIN:
        raise SystemExit(f"REFUSED: cap {cap} < {N_MIN}")
    sp = SIGMA_INFLATION * s_pilot
    n0 = next((n for n in range(N_MIN, cap + 1) if _power(sp, looks_for(n, n), n, draws)[1] >= POWER), None)
    if n0 is None:
        return {"sigma_plan": sp, "cap": cap, "n0": None, "refused": True,
                "why": "the fixed-sample n at sigma_plan exceeds the cap (INCONCLUSIVE-BY-DESIGN; cap back to owner)"}
    looks = looks_for(n0, cap)
    cs, power = _power(sp, looks, cap, draws)
    # s9 freezes three gates; for a t-based design they are ONE check (t is sigma-free), so each gets its own stream
    # and the three read as independent Monte Carlo replicates (reviewer A)
    guard = {
        f"null_x{m}": simulate(
            0.0, m * sp, looks, cs, cap, draws, np.random.default_rng(SEED + 2 + i), futility=False
        )["PASS"]
        for i, m in enumerate((1, 2, 0.5))
    }
    mc_se = math.sqrt(ALPHA * (1 - ALPHA) / draws)
    ok = all(v <= GATE_SLACK * ALPHA for v in guard.values()) and power >= POWER
    return {"sigma_plan": sp, "s_pilot": s_pilot, "cap": cap, "n0": n0, "looks": looks, "cs": cs, "power": power,
            "guard_a_futility_off": guard, "null_mc_se": mc_se, "guard_ok": ok, "refused": not ok,
            "draws": draws, "seed": SEED}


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
    m = mde(float(x.std(ddof=1)), n)
    powered = m <= EFFECT
    if t0 >= c:
        v = "PASS"
    elif t0 <= -c:
        v = "RED"  # R-A: "does not retain half of replay's advantage at this scale"
    elif te <= -c and powered and n < des["cap"]:
        v = "FUTILE"  # a 3 pp surplus is ruled out at look k
    elif n == des["cap"]:
        v = "RED-AT-CAP" if powered else "INCONCLUSIVE"  # P8 item 4: a null names its mde
    else:
        v = "CONTINUE"
    return {"verdict": v, "n": n, "look": k + 1, "c": c, "t_vs_0": t0, "t_vs_effect": te,
            "mean_g": float(x.mean()), "mde": m}


# ---------- self-check ----------


def selftest():
    des = design(0.03, 20, draws=4000)
    assert des["n0"] and des["guard_ok"], des
    wide = design(0.03, 60, draws=4000)  # reviewer A: a generous cap must not collapse n0 to N_MIN
    assert wide["n0"] == des["n0"] and wide["n0"] > N_MIN, (wide["n0"], des["n0"])
    rng = np.random.default_rng(7)
    big = list(0.08 + 0.01 * rng.standard_normal(des["cap"]))
    neg = list(-0.05 + 0.01 * rng.standard_normal(des["cap"]))
    noisy = list(0.0 + 0.2 * rng.standard_normal(des["cap"]))
    l1 = des["looks"][0]
    assert decide(big[:l1], des)["verdict"] == "PASS"
    assert decide(neg[:l1], des)["verdict"] == "RED"
    assert decide(big[: l1 + 1], des)["verdict"] in ("NOT-A-LOOK", "PASS")
    assert decide(noisy, des)["verdict"] in ("INCONCLUSIVE", "PASS", "RED")  # mde 0.2-SD at the cap > 3 pp
    assert decide(noisy, des)["verdict"] != "RED-AT-CAP"
    assert upper80([0.01, 0.0, 0.02, 0.01]) < VOID_PP and upper80([0.10, 0.08, 0.12, 0.09]) > VOID_PP
    assert abs(g_of(0.5, 0.6, 0.2) - 0.1) < 1e-12
    print(json.dumps({"selftest": "OK", "n0": des["n0"], "looks": des["looks"], "wide_looks": wide["looks"],
                      "power": des["power"], "guard": des["guard_a_futility_off"]}))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=("metrics", "design", "decide", "selftest"))
    ap.add_argument("--out")
    ap.add_argument("--seeds", type=int, nargs="*")
    ap.add_argument("--s-pilot", type=float)
    ap.add_argument("--cap", type=int)
    ap.add_argument("--calibration", action="store_true", help="the 4-seed block: report-only, STOP rule applies")
    ap.add_argument("--write", help="design: freeze the design JSON here (once, after calibration)")
    ap.add_argument("--design", help="decide: the frozen design JSON (its sha256 is printed for the A-section pin)")
    a = ap.parse_args()
    if a.cmd == "selftest":
        return selftest()
    if a.cmd == "design":
        des = design(a.s_pilot, a.cap)
        if a.write:
            if os.path.exists(a.write):
                raise SystemExit(f"REFUSED: {a.write} exists; the design is frozen once")
            json.dump(des, open(a.write, "w"), indent=1)
        print(json.dumps(des))
        return
    rows = load_metrics(a.out, a.seeds)
    gs = [rows[s]["g"] for s in a.seeds]
    rp = [rows[s]["r_minus_p"] for s in a.seeds]
    out = {"seeds": rows, "mean_g": float(np.mean(gs)), "sd_g": float(np.std(gs, ddof=1)) if len(gs) > 1 else None,
           "r_minus_p_upper80": upper80(rp)}
    out["void"] = out["r_minus_p_upper80"] < VOID_PP  # read as VOID only at a registered look (decide) or calibration
    if a.calibration:  # s5: STOP (INCONCLUSIVE-BY-DESIGN) only on the bound; s_pilot = sd_g
        out["calibration"] = {"stop": out["void"], "s_pilot": out["sd_g"]}
    if a.cmd == "decide":
        import hashlib

        if not a.design:
            raise SystemExit("REFUSED: decide reads the frozen design (--design FILE), never recomputes it")
        des = json.load(open(a.design))
        out["design_sha256"] = hashlib.sha256(open(a.design, "rb").read()).hexdigest()
        at_look = not des.get("refused") and len(gs) in des["looks"]
        out["decision"] = "VOID" if (at_look and out["void"]) else decide(gs, des)
    print(json.dumps(out, default=str))


if __name__ == "__main__":
    sys.exit(main())
