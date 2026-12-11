"""Report-only (07:18Z follow-up): per unit mean/sd of the gain-0.1 encoder drive, mean recurrent input,
and rate, born vs depth-8+ joiners (50th/90th pct). Run: python desk_drive.py <seed> > out.json."""

import json
import sys

import numpy as np

from snn_data_lake.growth import feed_readout as fr
from snn_data_lake.reservoir import recurrent_pool as rp

s = int(sys.argv[1])
out = {}
struct, _ = fr.gate2_structure(s)
for mark in (1024, 4096):
    for arm in ("BASE", "MAG_RMS", "PRES"):
        pool0, pre, w, _ = struct[mark][arm]
        pool = fr.copy_pool(pool0)
        inputs, _ = fr.pool_stream(s, "multi", pool)
        X = 0.1 * np.array(inputs)
        r = fr.pool_raster(pool, inputs, "drive", 0.1).astype(float)
        rec = np.stack([r[:-1][:, pre[j]] @ w[j] for j in range(mark)], 1)
        depth, _ = fr.joiner_depths(pool)
        deep = [j for j in range(rp.N, mark) if depth[j] >= 8]
        rate = r.mean(0)

        def q(v, u):
            return [round(float(np.quantile(v[u], x)), 4) for x in (0.5, 0.9)]

        B = list(range(rp.N))
        out[f"{mark}/{arm}"] = {
            "drive_mean": [q(X.mean(0), B), q(X.mean(0), deep)],
            "drive_sd": [q(X.std(0), B), q(X.std(0), deep)],
            "rec_mean": [q(rec.mean(0), B), q(rec.mean(0), deep)],
            "rate": [q(rate, B), q(rate, deep)],
        }
print(json.dumps({s: out}))
