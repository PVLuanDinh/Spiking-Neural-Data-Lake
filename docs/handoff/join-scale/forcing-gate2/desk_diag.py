"""Report-only desk diagnostic on gate 2's three failing seeds (C+D 07:14Z). No gate, no new seeds:
re-runs the multi gain-0.1 rasters of seeds 50410, 50412, 50413 (deterministic) at 0fcf0918's law.
Run: python desk_diag.py <out dir> <seed>; detached checkout, PYTHONPATH=src, OMP_NUM_THREADS=1."""

import json
import pathlib
import sys

import numpy as np

from snn_data_lake.growth import feed_readout as fr
from snn_data_lake.reservoir import recurrent_pool as rp

ARMS = ("BASE", "MAG_RMS", "PRES")
EARLY = range(rp.N, rp.N + 8)  # joins 256-263: before the first I joiner, today's law in every arm


def q(x):
    return [float(v) for v in np.quantile(x, (0.1, 0.5, 0.9))] if len(x) else None


def seed_diag(seed, stream="multi", gain=0.1):
    struct, snaps = fr.gate2_structure(seed)
    out = {"seed": seed, "stream": stream, "gain": gain, "marks": {}}
    born_rate = None
    for mark in fr.DRIFT_MARKS:
        signs = np.asarray(snaps[mark].signs, dtype=np.int64)
        out["marks"][mark] = {}
        for arm in ARMS:
            pool0, pre, w, _ = struct[mark][arm]
            pool = fr.copy_pool(pool0)
            inputs, _ = fr.pool_stream(seed, stream, pool)
            rate = fr.pool_raster(pool, inputs, "drive", gain).mean(axis=0)
            born = rate[: rp.N]
            born_rate = born if born_rate is None else born_rate
            bp90 = float(np.quantile(born, 0.9))
            joiners = np.arange(rp.N, mark)
            gap = float(np.quantile(rate[joiners], 0.9)) - bp90
            # (1) overall-size null
            null = fr.gate2_null(born, mark - rp.N, seed, 1)
            # (2) depth and early-join descendants
            depth, _ = fr.joiner_depths(pool)
            desc = {}
            for j in joiners:
                hears = {int(p) for p in pre[j]} - {int(j)}
                desc[int(j)] = j in EARLY or any(desc.get(p, False) for p in hears if p >= rp.N)
            d_units = [j for j in joiners if desc[int(j)]]
            nd_units = [j for j in joiners if not desc[int(j)]]
            by_depth = {}
            for lo, hi in fr.DRIFT_BANDS:
                u = [
                    j
                    for j in joiners
                    if depth[int(j)] >= lo and (hi is None or depth[int(j)] <= hi)
                ]
                if u:
                    name = f"{lo}-{'' if hi is None else hi}"
                    by_depth[name] = {"n": len(u), "gap": float(np.quantile(rate[u], 0.9)) - bp90}
            # (3) rate asymmetry and rate-weighted net input
            e = [j for j in joiners if signs[j] > 0]
            i = [j for j in joiners if signs[j] < 0]
            net = (w[joiners] * rate[pre[joiners]]).sum(axis=1)
            net_born = (w[: rp.N] * rate[pre[: rp.N]]).sum(axis=1)
            signed_pre = signs[pre[joiners]] != 0
            net_signed = (w[joiners] * rate[pre[joiners]] * signed_pre).sum(axis=1)
            out["marks"][mark][arm] = {
                "gap": gap,
                "null_975": null,
                "gap_over_null": gap > null,
                "by_depth": by_depth,
                "early_descendants": {
                    "n": len(d_units),
                    "share": len(d_units) / len(joiners),
                    "gap": float(np.quantile(rate[d_units], 0.9)) - bp90 if d_units else None,
                },
                "not_descendants": {
                    "n": len(nd_units),
                    "gap": float(np.quantile(rate[nd_units], 0.9)) - bp90 if nd_units else None,
                },
                "rate": {"born": q(born), "E": q(rate[e]), "I": q(rate[i])},
                "net_input": {
                    "born": q(net_born),
                    "joiners": q(net),
                    "joiners_signed_pre": q(net_signed),
                },
                "net_input_mean": {"born": float(net_born.mean()), "joiners": float(net.mean())},
            }
    return out


if __name__ == "__main__":
    o = pathlib.Path(sys.argv[1])
    o.mkdir(parents=True, exist_ok=True)
    s = int(sys.argv[2])
    (o / f"desk-{s}.json").write_text(json.dumps({**fr.pool_host(), **seed_diag(s)}))
