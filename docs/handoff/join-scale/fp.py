import hashlib, json, sys, time
import numpy as np
import snn_data_lake.reservoir.recurrent_pool as rp
from snn_data_lake.reservoir.recurrent_pool import KernelLsmPool
from snn_data_lake.growth.growable import grow_rows

TUNED = {"k": 8, "w": 0.25, "lambda": 0.9, "g": 4, "T_in": 1}
n = int(sys.argv[1])
_, pre, w = rp._lsm_draw(rp.realization_seed("lsm", rp.DEV_SEED), n, TUNED["k"], TUNED["w"])
pool = KernelLsmPool(pre, w, TUNED, w_in=rp.w_in(rp.DEV_SEED, n), window=0)
M = 1 << 256
signs = pool.signs
left = np.zeros(n, np.int8)


def row_digest(i):
    b = (
        b"sndl.pool.row.v1"
        + int(i).to_bytes(8, "little")
        + pool.pre[i].tobytes()
        + pool.w[i].tobytes()
        + pool.w_in[i].tobytes()
        + bytes([int(signs[i]) & 0xFF, 0, int(left[i])])
    )
    return int.from_bytes(hashlib.blake2b(b, digest_size=32).digest(), "little")


out = {"n": n}
t = time.perf_counter()
pool.params_fingerprint()
out["crc_params_fingerprint_s"] = time.perf_counter() - t
t = time.perf_counter()
pool._compile()
out["compile_s"] = time.perf_counter() - t
t = time.perf_counter()
root = 0
for i in range(n):
    root = (root + row_digest(i)) % M
out["adhash_full_s"] = time.perf_counter() - t
# one join-sized update: 1 new row + 12 touched rows (subtract old, add new)
touched = list(range(12))
t = time.perf_counter()
for _ in range(100):
    r = root
    for i in touched:
        r = (r - row_digest(i)) % M
    for i in touched + [0]:
        r = (r + row_digest(i)) % M
out["adhash_join_update_s"] = (time.perf_counter() - t) / 100
# chunk digests (4096 rows) as one blake2b over the chunk's bytes
t = time.perf_counter()
for s in range(0, n, 4096):
    e = min(n, s + 4096)
    hashlib.blake2b(
        pool.pre[s:e].tobytes() + pool.w[s:e].tobytes() + pool.w_in[s:e].tobytes(), digest_size=32
    ).digest()
out["chunk4096_full_s"] = time.perf_counter() - t
t = time.perf_counter()
grow_rows(pool.w.tolist(), n + 1)
grow_rows(pool.pre.tolist(), n + 1)
grow_rows(pool.w_in.tolist(), n + 1)
out["grow_rows_tolist_s"] = time.perf_counter() - t
t = time.perf_counter()
np.concatenate([pool.w, np.zeros((1, pool.w.shape[1]))])
np.concatenate([pool.pre, np.zeros((1, pool.pre.shape[1]), np.int64)])
np.concatenate([pool.w_in, np.zeros((1, 64))])
out["np_concat_s"] = time.perf_counter() - t
print(json.dumps(out))
