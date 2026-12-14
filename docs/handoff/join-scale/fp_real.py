"""Real v5 row digest cost (KernelLsmPool.row_digest via canonical_row), fixture pools, k = 8."""
import json, sys, time
import snn_data_lake.reservoir.recurrent_pool as rp
from snn_data_lake.reservoir.recurrent_pool import KernelLsmPool
TUNED = {"k": 8, "w": 0.25, "lambda": 0.9, "g": 4, "T_in": 1}
n = int(sys.argv[1])
_, pre, w = rp._lsm_draw(rp.realization_seed("lsm", rp.DEV_SEED), n, TUNED["k"], TUNED["w"])
pool = KernelLsmPool(pre, w, TUNED, w_in=rp.w_in(rp.DEV_SEED, n), window=0)
t = time.perf_counter(); pool.structure_root(); full = time.perf_counter() - t
print(json.dumps({"n": n, "structure_root_full_s": full, "per_row_us": 1e6 * full / n}))
