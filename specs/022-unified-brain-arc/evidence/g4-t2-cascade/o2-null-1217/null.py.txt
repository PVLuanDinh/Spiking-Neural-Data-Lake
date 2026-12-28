"""O2 null for the PC-X readout arm: P(an independent unit earns a given label within 3 windows)."""
import json, sys
import numpy as np
from scipy.stats import beta as B

T = 64; W = 64; WINDOWS = 3; NMIN = T
D_MAX, L = 64, 9
P_MAX = 0.01 / (L * WINDOWS)  # B r1 10(d): per decoy over 9 labels and 3 windows <= 0.01 (R-SEL-2)

def sim(n, p_spike, pi, sign_e, seed, chunk=20000):
    """Max over updates NMIN..W*WINDOWS of r (per window set); e = sign_e w.p. pi else 0, i.i.d. per trial."""
    rng = np.random.default_rng(seed)
    out = []
    for c0 in range(0, n, chunk):
        m = min(chunk, n - c0)
        r = np.zeros(m); ebar = np.zeros(m); spikes = np.zeros(m, int); best = np.full(m, -np.inf)
        while spikes.min() < W * WINDOWS:
            e = np.where(rng.random(m) < pi, float(sign_e), 0.0)
            sp = (rng.random(m) < p_spike) & (spikes < W * WINDOWS)
            s = e - ebar
            r = np.where(sp, (1 - 1 / T) * r + s / T, r)
            spikes += sp
            best = np.where(sp & (spikes >= NMIN), np.maximum(best, r), best)
            ebar = (1 - 1 / T) * ebar + e / T
        out.append(best)
    return np.concatenate(out)

def upper(k, n, conf=0.99):
    return 1.0 if k == n else float(B.ppf(conf, k + 1, n - k))

def main(n=400_000):
    # configs: (name, pi, sign_e). Start: targets 0.5 (pred never a target at start, fixture seeds 0/9900),
    # chosen labels up to 18/32; late: 10 % error -> 0.05 each way.
    configs = [("start_target", 0.5, +1), ("start_chosen_max", 18 / 32, -1), ("late_target", 0.05, +1), ("late_chosen", 0.05, -1)]
    res = {"N": n, "T": T, "W": W, "windows": WINDOWS, "n_min": NMIN, "D_max": D_MAX, "L": L, "P_max": P_MAX, "conf": 0.99, "runs": []}
    maxes = {}
    for p in (0.1, 0.25, 0.5, 0.9):
        for name, pi, sg in configs:
            best = sim(n, p, pi, sg, seed=(int(p * 100) * 1000 + [c[0] for c in configs].index(name)))
            maxes[(p, name)] = best
    # E unit: earns iff r >= theta (sign +1). theta = smallest grid value whose 99 % CP upper bound <= P_MAX everywhere.
    grid = np.round(np.arange(0.0, 0.6, 0.0025), 4)
    theta = None
    for th in grid:
        ok = all(upper(int((b >= th).sum()), n) <= P_MAX for b in maxes.values())
        if ok:
            theta = float(th); break
    res["theta"] = theta
    for (p, name), b in maxes.items():
        k = int((b >= theta).sum())
        res["runs"].append({"p_spike": p, "config": name, "earned": k, "cp99_upper": upper(k, n), "max_r_q999": float(np.quantile(b, 0.999))})
    # expected false earns per row (A, r1 10 d): D_max x L x the largest per-(unit, label) estimate, reported, not a bar
    res["expected_false_earns_per_row_upper"] = D_MAX * L * max(r["cp99_upper"] for r in res["runs"])
    print(json.dumps(res, indent=1))

if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 400_000)
