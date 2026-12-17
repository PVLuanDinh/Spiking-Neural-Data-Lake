import sys, time
import numpy as np

sys.path.insert(0, "tests")
import test_recurrent_pool as t


class NoCoin(t.rp.KernelLsmPool):
    def _retarget_p(self):
        return 0.0


for cls in (t.rp.KernelLsmPool, NoCoin):
    pool = t._born(cls)
    for n in (512, 1024, 2048, 4096):
        t0 = time.time()
        pool, _ = t._join_to(pool, n)
        top, mean = t._spectrum(pool)
        print(
            cls.__name__,
            n,
            f"mean|J|={mean:.4f} top={top:.3f} outlier_line={t.OUTLIER_FACTOR * t.BULK:.3f} drift_line={t.DRIFT_THRESHOLD}",
            f"{time.time() - t0:.0f}s",
            flush=True,
        )
