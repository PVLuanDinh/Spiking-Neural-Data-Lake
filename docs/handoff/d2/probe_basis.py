"""D2 PHASE-1 basis probe (read-only; writes only probe_basis.json beside this file).

Measures, on the LIVE pool config (carried_state_campaign.TUNED via make_pool's host), for several
masks at the SAME weights and SAME in-degree k:
  * sigma_cascade: the criticality_regulator protocol (undriven, 4 forced seed units, ratio of sums
    over the unsaturated window) through BranchingNetwork.measured_branching_ratio
  * sigma_damage: perturbation (damage-spreading) branching under the live drive: twin pool, one
    unit's membrane kicked to threshold, Hamming distance d(t) of the fired masks; pairs (d_t, d_t+1)
    while 0 < d_t < sat_cap, through the SAME measured_branching_ratio
  * C, L: undirected clustering coefficient and mean shortest path of the mask graph
No lake, no brain, no SHD. CPU only.
"""

import copy
import json
import random
import sys
import time
from collections import deque
from pathlib import Path

import numpy as np

from snn_data_lake.instruments.carried_state_campaign import TUNED
from snn_data_lake.instruments.neuronal_avalanches import BranchingNetwork
from snn_data_lake.reservoir import recurrent_pool as rp

N = rp.N
SEEDS = (100, 101, 102, 103)
PERTURB = 160
HORIZON = 10
BURN = 32
SAT = int(0.6 * N)
KICK = 2.0  # v=1.0 decays to 0.9 before the threshold test: the first run read sigma_cascade=0 everywhere (instrument red)


def ring_mask(n, k, beta, rng):
    half = k // 2
    offs = [o for o in range(-half, half + 1) if o != 0][:k]
    pre = np.empty((n, k), dtype=np.int64)
    for i in range(n):
        for j, o in enumerate(offs):
            pre[i, j] = rng.randrange(n) if rng.random() < beta else (i + o) % n
    return pre


def self_mask(n, k):
    return np.repeat(np.arange(n, dtype=np.int64)[:, None], k, axis=1)


def graph_stats(pre):
    n = pre.shape[0]
    adj = [set() for _ in range(n)]
    for i in range(n):
        for j in pre[i]:
            j = int(j)
            if j != i:
                adj[i].add(j)
                adj[j].add(i)
    cs = []
    for i in range(n):
        nb = list(adj[i])
        d = len(nb)
        if d < 2:
            cs.append(0.0)
            continue
        links = sum(1 for a in range(d) for b in range(a + 1, d) if nb[b] in adj[nb[a]])
        cs.append(2 * links / (d * (d - 1)))
    tot, cnt, unreach = 0, 0, 0
    for s in range(0, n, 8):
        dist = {s: 0}
        q = deque([s])
        while q:
            u = q.popleft()
            for v in adj[u]:
                if v not in dist:
                    dist[v] = dist[u] + 1
                    q.append(v)
        unreach += n - len(dist)
        tot += sum(dist.values())
        cnt += len(dist) - 1
    return {"C": float(np.mean(cs)), "L": tot / cnt if cnt else None, "unreachable_pairs": unreach}


def pool_for(pre, w, config, seed):
    return rp.KernelLsmPool(pre, w, config, "carried", rp.w_in(seed), window=0)


def sigma_cascade(pool, rng, n_casc=12, steps=30):
    a_tot = d_tot = 0
    zero = np.zeros(pool.n)
    for _ in range(n_casc):
        pool.reset_carriers()
        seeds = rng.sample(range(pool.n), 4)
        v = pool.v.copy()
        v[seeds] = KICK
        pool.v = v
        raster = [int(pool.step(zero).sum())]
        for _ in range(steps - 1):
            if raster[-1] == 0:
                break
            raster.append(int(pool.step(zero).sum()))
        for t in range(len(raster) - 1):
            a = raster[t]
            if a <= 0 or a >= SAT:
                break
            a_tot += a
            d_tot += raster[t + 1]
    return BranchingNetwork.measured_branching_ratio([(a_tot, d_tot)] if a_tot else [])


def sigma_damage(pool, seed, rng):
    xs = rp.random_percepts(seed * 7 + 3, BURN + PERTURB * HORIZON)
    pool.reset_carriers()
    rates = []
    for x in xs[:BURN]:
        rates.append(pool.percept(x).mean())
    trace = []
    pos = BURN
    for _ in range(PERTURB):
        twin = copy.deepcopy(pool)
        unit = rng.randrange(pool.n)
        v = twin.v.copy()
        v[unit] = KICK if not pool._s[unit] else 0.0
        twin.v = v
        prev = None
        for x in xs[pos : pos + HORIZON]:
            a = pool.percept(x)
            b = twin.percept(x)
            rates.append(a.mean())
            d = int(np.sum(a != b))
            if prev is not None:
                if prev <= 0 or prev >= SAT:
                    break
                trace.append((prev, d))
            prev = d
        pos += HORIZON
    return BranchingNetwork.measured_branching_ratio(trace), float(np.mean(rates)), len(trace)


def main():
    out = {"config": TUNED, "seeds": SEEDS, "rows": []}
    t0 = time.time()
    cfg = rp.canonical("lsm", TUNED)
    hot = rp.canonical("lsm", rp.R_B3_WITNESS["lsm"])
    for seed in SEEDS:
        _, pre0, w0 = rp._lsm_draw(rp.realization_seed("lsm", seed), N, cfg["k"], cfg["w"])
        r = random.Random(seed * 1000 + 17)
        masks = {
            "random(incumbent)": pre0,
            "ring(beta=0)": ring_mask(N, cfg["k"], 0.0, r),
            "smallworld(beta=0.1)": ring_mask(N, cfg["k"], 0.1, r),
            "smallworld(beta=0.3)": ring_mask(N, cfg["k"], 0.3, r),
            "self-loop(red-sub)": self_mask(N, cfg["k"]),
        }
        for name, pre in masks.items():
            row = {"seed": seed, "mask": name, "config": "TUNED"}
            row.update(graph_stats(pre))
            row["sigma_cascade"] = sigma_cascade(pool_for(pre, w0, cfg, seed), random.Random(seed))
            sd, rate, npairs = sigma_damage(pool_for(pre, w0, cfg, seed), seed, random.Random(seed + 1))
            row.update(sigma_damage=sd, rate=rate, pairs=npairs)
            out["rows"].append(row)
            print(json.dumps(row), flush=True)
        _, preh, wh = rp._lsm_draw(rp.realization_seed("lsm", seed), N, hot["k"], hot["w"])
        row = {"seed": seed, "mask": "random", "config": "R_B3_WITNESS(k32,w1,g8)(red-super)"}
        row["sigma_cascade"] = sigma_cascade(pool_for(preh, wh, hot, seed), random.Random(seed))
        sd, rate, npairs = sigma_damage(pool_for(preh, wh, hot, seed), seed, random.Random(seed + 1))
        row.update(sigma_damage=sd, rate=rate, pairs=npairs)
        out["rows"].append(row)
        print(json.dumps(row), flush=True)
    out["seconds"] = time.time() - t0
    Path(__file__).with_name("probe_basis.json").write_text(json.dumps(out, indent=1), newline="\n")
    print("seconds", out["seconds"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
