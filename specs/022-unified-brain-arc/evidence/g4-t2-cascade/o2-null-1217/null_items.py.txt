"""Item-level O2 null for PC-X (lens A fold 2): P(a unit firing on a FIXED set of m of the 32 repeated teach
items earns label k by chance), as the r6 gate rules it: warm-up 4T turns from a cold ebar, then the unit's
first W = 64 spikes traced, earned iff r_k >= theta at its 64th spike. Label k's error is +1 on a items (the
items of k the learner currently misses; start: a = 16 of c1d's 16/16 split) and 0 elsewhere; items where the
learner wrongly chooses k (e = -1) only lower a decoy's trace and are left out (worst case). Each epoch teaches
the 32 items once in a fresh order. M_MIN = the smallest m such that every m' >= m, every a in 1..16 has a
one-sided 99 % Clopper-Pearson upper bound <= P_MAX = 0.01 / (9 labels x 3 windows)."""
import json, sys
import numpy as np
from scipy.stats import beta as B

T = W = 64; WARM = 4 * T; THETA = 0.2875; ITEMS = 32
P_MAX = 0.01 / (9 * 3)

def earned(m, a, n, rng, batches=4):
    k = 0
    for _ in range(batches):
        nb = n // batches
        S = np.argsort(rng.random((nb, ITEMS)), axis=1) < m  # each row: exactly m items fired on
        r = np.zeros(nb); cnt = np.zeros(nb, int); ebar = 0.0; seen = 0
        while cnt.min() < W:
            for it in rng.permutation(ITEMS):
                e = 1.0 if it < a else 0.0
                if seen >= WARM:
                    sp = S[:, it] & (cnt < W)
                    r = np.where(sp, (1 - 1 / T) * r + (e - ebar) / T, r)
                    cnt += sp
                ebar = (1 - 1 / T) * ebar + e / T
                seen += 1
        k += int((r >= THETA).sum())
    return k

def upper(k, n, conf=0.99):
    return 1.0 if k == n else float(B.ppf(conf, k + 1, n - k))

def main(n):
    rng = np.random.default_rng(20261217)
    rows = []
    for m in range(1, 21):
        worst = max(((earned(m, a, n, rng), a) for a in range(1, 17)))
        rows.append({"m": m, "worst_a": worst[1], "earned": worst[0], "cp99_upper": upper(worst[0], n)})
        print(rows[-1], flush=True)
    ok = [r["m"] for r in rows if all(q["cp99_upper"] <= P_MAX for q in rows if q["m"] >= r["m"])]
    out = {"N": n, "T": T, "W": W, "warm": WARM, "theta": THETA, "items": ITEMS, "P_max": P_MAX, "conf": 0.99,
           "rows": rows, "m_min": min(ok) if ok else None}
    print(json.dumps(out, indent=1))

if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 20_000)
