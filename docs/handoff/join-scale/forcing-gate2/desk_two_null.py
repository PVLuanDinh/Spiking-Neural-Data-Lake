"""Report-only (07:18Z follow-up): one-sample null (born p90 fixed) vs two-sample null (born p90 also
resampled at 256), 97.5th pct, multi gain 0.1, n = 768/1,792/3,840. Run: python desk_two_null.py <seed>."""

import json
import sys

import numpy as np

from snn_data_lake.growth import feed_readout as fr
from snn_data_lake.reservoir import recurrent_pool as rp

s = int(sys.argv[1])
struct, _ = fr.gate2_structure(s)
pool = fr.copy_pool(struct[1024]["BASE"][0])
inputs, _ = fr.pool_stream(s, "multi", pool)
born = fr.pool_raster(pool, inputs, "drive", 0.1).mean(0)[: rp.N]
rng = np.random.default_rng([s, 7])
out = {"seed": s}
for n in (768, 1792, 3840):
    one = [np.quantile(rng.choice(born, n), 0.9) - np.quantile(born, 0.9) for _ in range(2000)]
    two = [
        np.quantile(rng.choice(born, n), 0.9) - np.quantile(rng.choice(born, rp.N), 0.9)
        for _ in range(2000)
    ]
    out[n] = {
        "one_sample_975": float(np.quantile(one, 0.975)),
        "two_sample_975": float(np.quantile(two, 0.975)),
    }
print(json.dumps(out))
