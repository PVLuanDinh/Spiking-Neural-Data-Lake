import copy, statistics, sys
import numpy as np

sys.path.insert(0, "tests")
import test_recurrent_pool as t

rp = t.rp
k = t.TUNED["k"]
pool, _ = t._join_to(t._born(), 1023)
n = pool.n
m = int(np.count_nonzero(np.sign(pool.w) == 1))
for lo in (t.JOIN_SEED, 900000):
    c = []
    for s in range(lo, lo + 256):
        r = pool.draw_join(1, s)
        c.append(sum(1 for i, _ in r["retargeted"]))
    print(
        lo,
        "matched",
        m,
        "expected",
        m * 2 / (n + 1),
        "mean",
        statistics.fmean(c),
        "sd",
        statistics.pstdev(c),
    )
