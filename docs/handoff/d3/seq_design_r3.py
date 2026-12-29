"""D3 sequential-design rule, revision 3 (LAST; A14 09:51Z, reviewers C and D): r2 with the first
look's boundary taken exactly from the t quantile at that look's spend and df.

r2 calibrated every boundary on 2,000,000 simulated paths of the sequential paired t; its one-look
boundary came out 2.7694 against the exact 2.7764 (df 4), a defect shown against an exact known
value. r3 sets look 1's boundary to t_{1 - spend(t_1), n_1 - 1} exactly (so a one-look design is the
plain one-sided t test at alpha_f) and simulates only the later looks, on the paths that did not
cross look 1, with r2's calibration stream (BM_SEED, 2,000,000 paths). Everything else is r2's.
"""

import functools
import math
import sys

import numpy as np
from scipy import stats

BM_PATHS = 2_000_000  # A14 09:46Z: at least 10x the largest guard run (200,000 re-run)
BM_SEED = 20261106
REPS = 20_000
SIM_SEED = 1106
RERUN_SEED = 20261205  # A14 09:43Z item 3: the one 200,000-rep re-run of a failing guard
RERUN_REPS = 200_000
CHUNK = 50_000


def spend(t, alpha):
    return 2.0 * (1.0 - stats.norm.cdf(stats.norm.ppf(1.0 - alpha / 2.0) / math.sqrt(t)))


def looks(n_cap):
    k_looks = max(1, min(4, n_cap // 4))
    return [max(4, math.ceil(k * n_cap / k_looks)) for k in range(1, k_looks + 1)]


def _t_at_looks(x, ns):
    """Paired t statistic of each row of x at each look n_k (columns = looks)."""
    out = np.empty((x.shape[0], len(ns)))
    c1, c2 = np.cumsum(x, axis=1), np.cumsum(x * x, axis=1)
    for k, n in enumerate(ns):
        s1, s2 = c1[:, n - 1], c2[:, n - 1]
        mean = s1 / n
        var = np.maximum((s2 - n * mean * mean) / (n - 1), 1e-300)
        out[:, k] = mean / np.sqrt(var / n)
    return out


@functools.cache
def _boundaries(ns, alpha):
    # r3: look 1 exactly from the t quantile at its spend and df; later looks simulated, conditional
    # on not having crossed look 1 at that exact boundary.
    first_spend = spend(ns[0] / ns[-1], alpha)
    c1 = float(stats.t.ppf(1.0 - first_spend, ns[0] - 1))
    if len(ns) == 1:
        return (c1,)
    rng = np.random.default_rng(BM_SEED)
    t = np.concatenate(
        [_t_at_looks(rng.standard_normal((CHUNK, ns[-1])), ns) for _ in range(BM_PATHS // CHUNK)]
    )
    alive = t[:, 0] < c1
    out, spent = [c1], first_spend
    for k, n in enumerate(ns):
        if k == 0:
            continue
        target = spend(n / ns[-1], alpha) - spent
        tk = t[alive, k]
        c = np.quantile(tk, 1.0 - target * BM_PATHS / max(1, len(tk))) if target > 0 else np.inf
        out.append(float(c))
        crossed = alive.copy()
        crossed[alive] = tk >= c
        spent += crossed.sum() / BM_PATHS
        alive &= ~crossed
    return tuple(out)


def boundaries(ns, alpha):
    return list(_boundaries(tuple(ns), alpha))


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
    tstats = _t_at_looks(x, ns)
    cross_at = np.full(reps, -1)
    fut_at = np.full(reps, -1)
    for k, n in enumerate(ns):
        cross_at = np.where((cross_at < 0) & (tstats[:, k] >= cs[k]), k, cross_at)
        if fut_ok[k]:
            below = x[:, :n].mean(1) < 0
            fut_at = np.where((fut_at < 0) & (cross_at < 0) & below, k, fut_at)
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


def guard(delta, sigma_plan, alpha=0.025, m=1, reps=REPS, seed_base=SIM_SEED):
    """seed_base: SIM_SEED for the guard; RERUN_SEED for A14 09:43Z item 3's one re-run."""
    target = 1.0 - 0.2 / m
    d = delta / sigma_plan
    nf = n_fixed(d, alpha, target)
    n_cap = nf
    sim = simulate
    while True:
        outcome, _, ns, cs = sim(
            n_cap, delta, sigma_plan, alpha, delta, sigma_plan, reps=reps, seed=seed_base + 1
        )
        if outcome["efficacy"] >= target:
            break
        n_cap += 1
    null, null_rej, ns, cs = sim(
        n_cap, 0.0, sigma_plan, alpha, delta, sigma_plan, reps=reps, seed=seed_base
    )
    alt, _, _, _ = sim(
        n_cap, delta, sigma_plan, alpha, delta, sigma_plan, reps=reps, seed=seed_base + 5
    )
    alt_h, _, _, _ = sim(
        n_cap,
        delta,
        sigma_plan,
        alpha,
        delta,
        sigma_plan,
        reps=reps,
        heavy=True,
        seed=seed_base + 2,
    )
    null_h, null_rej_h, _, _ = sim(
        n_cap, 0.0, sigma_plan, alpha, delta, sigma_plan, reps=reps, heavy=True, seed=seed_base + 3
    )
    mcse_a = math.sqrt(alpha * (1 - alpha) / reps)
    mcse_p = math.sqrt(target * (1 - target) / reps)
    ok = null_rej <= alpha + 2 * mcse_a and alt["efficacy"] >= target - 2 * mcse_p
    return {
        "d": d,
        "target": target,
        "n_fixed": nf,
        "n_cap": n_cap,
        "IF": n_cap / nf,
        "looks": ns,
        "bounds_t": [round(c, 4) for c in cs],
        "null_reject": null_rej,
        "null_reject_t5": null_rej_h,
        "power": alt["efficacy"],
        "power_t5": alt_h["efficacy"],
        "alt_outcomes": alt,
        "null_outcomes": null,
        "null_outcomes_t5": null_h,
        "GUARD": "PASS" if ok else "FAIL",
    }


def main():
    print("demonstration guard (r2, exact t boundaries): sigma_plan = 1, alpha_f = 0.025")
    for d, m in ((1.0, 1), (1.0, 10), (0.6, 1), (2.0, 10)):
        g = guard(d, 1.0, m=m)
        print(f"d {d} m {m}: " + ", ".join(f"{k}={v}" for k, v in g.items()), flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
