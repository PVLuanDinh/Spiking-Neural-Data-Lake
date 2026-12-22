import copy, statistics, sys, time
import numpy as np

sys.path.insert(0, "tests")
import test_recurrent_pool as t

rp = t.rp
k = t.TUNED["k"]
t0 = time.time()
pool = t._born()
for target in (512, 1024):
    pool, _ = t._join_to(pool, target - 1)
    n = pool.n
    pos = float(np.mean(pool.w > 0))
    seeds = range(t.JOIN_SEED, t.JOIN_SEED + 64)
    counts = []
    for s in seeds:
        p = copy.deepcopy(pool)
        p.join(1, s, rp.w_in(rp.DEV_SEED, n + 1)[n])
        counts.append(int(np.count_nonzero(p.pre[:n] == n)))
    exp = n * k / (n + 1)
    tol = 4 * np.sqrt(exp / 64)
    print(
        f"N={n} pos_frac={pos:.4f} mean_new_outdeg={statistics.fmean(counts):.2f} law={exp:.2f} tol={tol:.2f} "
        f"pred=2*k*pos={2 * k * pos:.2f} t={time.time() - t0:.0f}s",
        flush=True,
    )
