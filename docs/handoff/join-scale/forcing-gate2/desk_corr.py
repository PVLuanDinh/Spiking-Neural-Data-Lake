"""Report-only desk measures (C+D 07:18Z) on gate 2's three failing seeds, same rasters as
desk_diag.py (multi, gain 0.1, 0fcf0918's law, deterministic). Per unit, born vs joiner depth band:
(a) input variance over ticks of the recurrent input I_j(t) = sum_k w[j,k] s[t-1, pre[j,k]], and
    its ratio to the independent-pres sum sum_k w^2 var(s_pre)
    (1 = pres uncorrelated; >1 = correlation);
(b) mean pairwise spike-count correlation among the unit's distinct pres (self excluded), counts in
    10-tick bins (60 bins); pairs with a silent pre are undefined and skipped (share reported).
Run: python desk_corr.py <out dir> <seed>; detached checkout, PYTHONPATH=src, OMP_NUM_THREADS=1."""

import json
import pathlib
import sys

import numpy as np

from snn_data_lake.growth import feed_readout as fr
from snn_data_lake.reservoir import recurrent_pool as rp

ARMS = ("BASE", "MAG_RMS", "PRES")
BIN = 10


def med(x):
    x = np.asarray(x, dtype=float)
    x = x[np.isfinite(x)]
    return float(np.median(x)) if len(x) else None


def unit_measures(raster, pre, w, j):
    s = raster.astype(float)
    p, wj = np.asarray(pre[j]), np.asarray(w[j], dtype=float)
    inp = s[:-1][:, p] @ wj
    var_in = float(inp.var())
    ind = float((wj**2 * s[:, p].var(axis=0)).sum())
    u = np.array(sorted({int(x) for x in p} - {int(j)}))
    counts = s[: len(s) // BIN * BIN].reshape(-1, BIN, s.shape[1]).sum(axis=1)[:, u]
    live = counts.std(axis=0) > 0
    pairs = len(u) * (len(u) - 1) // 2
    c = counts[:, live]
    if c.shape[1] >= 2:
        cc = np.corrcoef(c.T)
        corr = float(cc[np.triu_indices(c.shape[1], 1)].mean())
    else:
        corr = float("nan")
    defined = c.shape[1] * (c.shape[1] - 1) // 2
    return var_in, var_in / ind if ind > 0 else float("nan"), corr, defined, pairs


def seed_corr(seed, stream="multi", gain=0.1):
    struct, _ = fr.gate2_structure(seed)
    out = {"seed": seed, "stream": stream, "gain": gain, "bin": BIN, "marks": {}}
    for mark in fr.DRIFT_MARKS:
        out["marks"][mark] = {}
        for arm in ARMS:
            pool0, pre, w, _ = struct[mark][arm]
            pool = fr.copy_pool(pool0)
            inputs, _ = fr.pool_stream(seed, stream, pool)
            raster = fr.pool_raster(pool, inputs, "drive", gain)
            depth, _ = fr.joiner_depths(pool)
            groups = {"born": list(range(rp.N))}
            for lo, hi in fr.DRIFT_BANDS:
                name = f"{lo}-{'' if hi is None else hi}"
                groups[name] = [
                    j
                    for j in range(rp.N, mark)
                    if depth[j] >= lo and (hi is None or depth[j] <= hi)
                ]
            res = {}
            for g, units in groups.items():
                if not units:
                    continue
                m = [unit_measures(raster, pre, w, j) for j in units]
                v, r, c, d, t = (np.array(x, dtype=float) for x in zip(*m, strict=True))
                res[g] = {
                    "n": len(units),
                    "var_in_median": med(v),
                    "var_ratio_median": med(r),
                    "pre_corr_median": med(c),
                    "pre_corr_mean": float(np.nanmean(c)) if np.isfinite(c).any() else None,
                    "pairs_defined_share": float(d.sum() / t.sum()) if t.sum() else None,
                }
            out["marks"][mark][arm] = res
    return out


if __name__ == "__main__":
    o = pathlib.Path(sys.argv[1])
    o.mkdir(parents=True, exist_ok=True)
    s = int(sys.argv[2])
    (o / f"corr-{s}.json").write_text(json.dumps({**fr.pool_host(), **seed_corr(s)}))
