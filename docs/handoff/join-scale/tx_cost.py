import copy, json, sys, time
import numpy as np
import snn_data_lake.reservoir.recurrent_pool as rp
from snn_data_lake.reservoir.recurrent_pool import KernelLsmPool
TUNED = {"k": 8, "w": 0.25, "lambda": 0.9, "g": 4, "T_in": 1}
n = int(sys.argv[1])
_, pre, w = rp._lsm_draw(rp.realization_seed("lsm", rp.DEV_SEED), n, TUNED["k"], TUNED["w"])
pool = KernelLsmPool(pre, w, TUNED, w_in=rp.w_in(rp.DEV_SEED, n), window=0)
out = {"n": n}
t = time.perf_counter(); cp = copy.deepcopy(pool); out["deepcopy_pool_s"] = time.perf_counter() - t
t = time.perf_counter(); copy.deepcopy(pool._syn); out["deepcopy_syn_s"] = time.perf_counter() - t
t = time.perf_counter(); pool._start(); out["start_s"] = time.perf_counter() - t
t = time.perf_counter(); pool._compile(); out["compile_s"] = time.perf_counter() - t
row = cp.draw_join(+1, 1, rp.w_in(rp.DEV_SEED, n + 1)[n])
t = time.perf_counter(); rec = cp.apply_join(row); out["apply_join_full_s"] = time.perf_counter() - t
syn = copy.deepcopy(pool._syn)
t = time.perf_counter(); pool._patched(syn, rec["rows_touched"], cp.pre, cp.w, None); out["patch_s"] = time.perf_counter() - t
print(json.dumps({k: (round(v, 5) if isinstance(v, float) else v) for k, v in out.items()}))
