import copy, sys
import numpy as np

sys.path.insert(0, "tests")
import test_recurrent_pool as t

rp = t.rp


def raster(pool, xs):
    seen = []
    pool.observer = lambda _c, a: seen.append(np.asarray(a)[: rp.N].copy())
    for x in xs:
        pool.percept(x)
    return np.array(seen)


xs = rp.cycled_fixture(40)
born = t._born()
base = raster(copy.deepcopy(born), xs)
for coin in (False, True):
    pool = copy.deepcopy(born)
    for j in range(rp.N, 384):
        pool.apply_join(
            pool.draw_join(
                t._col_sign(j - rp.N), t.JOIN_SEED + j, rp.w_in(rp.DEV_SEED, j + 1)[j], coin=coin
            )
        )
    r = raster(pool, xs)
    print(
        "coin",
        coin,
        "born-unit raster identical:",
        np.array_equal(r, base),
        "diff spikes",
        int(np.abs(r.astype(int) - base.astype(int)).sum()),
        "ticks",
        len(r),
    )
