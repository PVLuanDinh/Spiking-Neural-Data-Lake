"""D3 sequential-design RULE + simulation guard (A8, P1 amendment items 1-2, enforcer #8749 B1).

This file IS the pre-registered boundary-computing rule. Phase 2 imports it unchanged; its sha is in A8.
Run as a script it executes the guard on a STANDARDIZED demonstration (sigma = 1, planted effects in SD
units). The real guard re-runs `guard()` with each contrast's pilot sigma_plan and claimed effect before look 1.

Rule
  alpha_f      one-sided family alpha (0.025: Bonferroni over the two candidate rules, method and ext-only twin)
  spending     Lan-DeMets O'Brien-Fleming type: a(t) = 2 * (1 - Phi(z_{1 - alpha_f / 2} / sqrt(t)))
  looks        K = max(1, min(4, n_cap // 4)) equally spaced; n_k = ceil(k * n_cap / K); every look n_k >= 4
  boundaries   z-scale c_k by Monte Carlo of standardized Brownian motion at t_k = n_k / n_cap
               (BM_PATHS paths, seed BM_SEED), each c_k the (1 - incremental spend) quantile of the paths
               that have not crossed earlier
  statistic    paired t at n_k, mapped to z by z = Phi^-1(F_t(t; n_k - 1)); efficacy if z >= c_k
  futility     NON-BINDING; allowed only at a look k < K whose mde(n_k) <= delta_claimed (mde from the
               pre-registered sigma_plan at alpha_f, power .8, noncentral t); stop if mean d < 0 there
  n_fixed      smallest n with noncentral-t power >= target at alpha_f (target = 1 - 0.2 / m, m contrasts
               in the family, so the all-must-pass family keeps power >= .8 by a union bound)
  n_cap        smallest n >= n_fixed (step 1) whose simulated sequential power >= target; IF = n_cap / n_fixed
  guard        at n_cap, R reps each: planted null keeps rejection <= alpha_f + 2 MCSE; planted delta reaches
               power >= target - 2 MCSE; heavy-tail (t, df 5) variant reported; outcome table reported
               (efficacy, futility stop, cap without crossing with mde <= delta = NULL, else INCONCLUSIVE)
"""

import math
import sys

import numpy as np
from scipy import stats

BM_PATHS = 400_000
BM_SEED = 20261106
REPS = 20_000
SIM_SEED = 1106


def spend(t, alpha):
    return 2.0 * (1.0 - stats.norm.cdf(stats.norm.ppf(1.0 - alpha / 2.0) / math.sqrt(t)))


def looks(n_cap):
    k_looks = max(1, min(4, n_cap // 4))
    return [max(4, math.ceil(k * n_cap / k_looks)) for k in range(1, k_looks + 1)]


def boundaries(ns, alpha):
    rng = np.random.default_rng(BM_SEED)
    t = np.array(ns, dtype=float) / ns[-1]
    inc = rng.standard_normal((BM_PATHS, len(t))) * np.sqrt(np.diff(np.concatenate([[0.0], t])))
    z = np.cumsum(inc, axis=1) / np.sqrt(t)
    alive = np.ones(BM_PATHS, dtype=bool)
    out, spent = [], 0.0
    for k, tk in enumerate(t):
        target = spend(tk, alpha) - spent
        zk = z[alive, k]
        c = np.quantile(zk, 1.0 - target * BM_PATHS / max(1, len(zk))) if target > 0 else np.inf
        out.append(float(c))
        crossed = alive.copy()
        crossed[alive] = zk >= c
        spent += crossed.sum() / BM_PATHS
        alive &= ~crossed
    return out


def power_fixed(n, d, alpha):
    df = n - 1
    tc = stats.t.ppf(1.0 - alpha, df)
    return 1.0 - stats.nct.cdf(tc, df, d * math.sqrt(n))


def mde(n, sigma, alpha, power=0.8):
    lo, hi = 0.0, 50.0 * sigma
    for _ in range(60):
        mid = (lo + hi) / 2
        lo, hi = (lo, mid) if power_fixed(n, mid / sigma, alpha) >= power else (mid, hi)
    return hi


def n_fixed(d, alpha, target):
    n = 4
    while power_fixed(n, d, alpha) < target:
        n += 1
    return n


def simulate(n_cap, mu, sigma, alpha, delta, sigma_plan, reps=REPS, heavy=False, seed=SIM_SEED):
    ns = looks(n_cap)
    cs = boundaries(ns, alpha)
    fut_ok = [k < len(ns) - 1 and mde(n, sigma_plan, alpha) <= delta for k, n in enumerate(ns)]
    rng = np.random.default_rng(seed)
    if heavy:
        draws = rng.standard_t(5, (reps, n_cap)) / math.sqrt(5 / 3)
    else:
        draws = rng.standard_normal((reps, n_cap))
    x = mu + sigma * draws
    # efficacy crossing ignoring futility (non-binding: the alpha accounting never uses futility)
    cross_at = np.full(reps, -1)
    fut_at = np.full(reps, -1)
    for k, n in enumerate(ns):
        xs = x[:, :n]
        tstat = xs.mean(1) / (xs.std(1, ddof=1) / math.sqrt(n))
        z = stats.norm.ppf(stats.t.cdf(tstat, n - 1))
        cross_at = np.where((cross_at < 0) & (z >= cs[k]), k, cross_at)
        if fut_ok[k]:
            fut_at = np.where((fut_at < 0) & (cross_at < 0) & (xs.mean(1) < 0), k, fut_at)
    eff = (cross_at >= 0) & ((fut_at < 0) | (cross_at < fut_at))
    fut = (fut_at >= 0) & ~eff
    rest = ~eff & ~fut
    cap_null = mde(ns[-1], sigma_plan, alpha) <= delta
    tally = {
        "efficacy": float(eff.mean()),
        "futility": float(fut.mean()),
        "cap_null": float(rest.mean()) if cap_null else 0.0,
        "cap_inconclusive": 0.0 if cap_null else float(rest.mean()),
    }
    return tally, float((cross_at >= 0).mean()), ns, cs


def guard(delta, sigma_plan, alpha=0.025, m=1, reps=REPS):
    target = 1.0 - 0.2 / m
    d = delta / sigma_plan
    nf = n_fixed(d, alpha, target)
    n_cap = nf
    while True:
        outcome, _, ns, cs = simulate(n_cap, delta, sigma_plan, alpha, delta, sigma_plan, reps=reps, seed=SIM_SEED + 1)
        if outcome["efficacy"] >= target:
            break
        n_cap += 1
    null, null_rej, ns, cs = simulate(n_cap, 0.0, sigma_plan, alpha, delta, sigma_plan, reps=reps)
    alt, _, _, _ = simulate(n_cap, delta, sigma_plan, alpha, delta, sigma_plan, reps=reps, seed=SIM_SEED + 5)
    alt_h, _, _, _ = simulate(n_cap, delta, sigma_plan, alpha, delta, sigma_plan, reps=reps, heavy=True, seed=SIM_SEED + 2)
    null_h, null_rej_h, _, _ = simulate(n_cap, 0.0, sigma_plan, alpha, delta, sigma_plan, reps=reps, heavy=True, seed=SIM_SEED + 3)
    mcse_a = math.sqrt(alpha * (1 - alpha) / reps)
    mcse_p = math.sqrt(target * (1 - target) / reps)
    ok = null_rej <= alpha + 2 * mcse_a and alt["efficacy"] >= target - 2 * mcse_p
    return {
        "d": d, "target": target, "n_fixed": nf, "n_cap": n_cap, "IF": n_cap / nf, "looks": ns,
        "bounds_z": [round(c, 4) for c in cs], "null_reject": null_rej, "null_reject_t5": null_rej_h,
        "power": alt["efficacy"], "power_t5": alt_h["efficacy"], "alt_outcomes": alt, "null_outcomes": null,
        "null_outcomes_t5": null_h, "GUARD": "PASS" if ok else "FAIL",
    }


def main():
    print("demonstration guard: sigma_plan = 1, planted effects in SD units, alpha_f = 0.025")
    for d, m in ((1.0, 1), (1.0, 10), (0.6, 1), (2.0, 10)):
        g = guard(d, 1.0, m=m)
        print(f"d {d} m {m}: " + ", ".join(f"{k}={v}" for k, v in g.items()), flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
