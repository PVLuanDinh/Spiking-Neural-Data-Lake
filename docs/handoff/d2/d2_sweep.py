"""D2 re-probe step 2 (D-355 (c) on the constant-threshold head): can ANY mask move
sigma_damage into CriticalityRegulator.band at the live config (TUNED, constant thr 1.0,
256 units, same weights w0, same k)?

Reuses probe_basis.py (sha d559a0a25f22, verbatim beside this file) for its masks, reds,
pool and kick. damage_trace() is probe_basis.sigma_damage split per kick so a bootstrap
over kicks gives an upper bound; every read asserts its pooled ratio equals sigma_damage's
bit for bit.

Usage: python d2_sweep.py <seed> [<seed> ...]
(seeds from the board only; appends d2_sweep.jsonl here)
No lake, no brain, no posed problem. CPU only.
"""

import copy
import hashlib
import inspect
import json
import random
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import probe_basis as pb  # noqa: E402

from snn_data_lake.instruments.neuronal_avalanches import BranchingNetwork  # noqa: E402
from snn_data_lake.reservoir import recurrent_pool as rp  # noqa: E402
from snn_data_lake.reservoir.criticality_regulator import CriticalityRegulator  # noqa: E402

N, K = pb.N, 8
# read, not restated
BAND = inspect.signature(CriticalityRegulator.__init__).parameters["band"].default
M_RANDOM = 32
BETAS = (0.0, 0.05, 0.1, 0.2, 0.3, 0.5, 1.0)
MODULES = (8, 16, 32)
BOOT = 2000
LADDER = (2, 4, 8)
CLIMB_EVALS = 64  # C (r1): fixed budget, written before any seed
CLIMB_MOVES = 8  # (row, position) entries re-drawn per proposal
PAIRS_FLOOR = 60  # D (r1): fewer pairs = NOT READ
REDS = ("self-loop(red-sub)", "witness-k32w1g8(red-super)")
OUT = Path(__file__).with_name("d2_sweep.jsonl")


def damage_trace(pool, seed, rng):
    """probe_basis.sigma_damage with the pairs kept per kick (same drive, kick, horizon, cap)."""
    xs = rp.random_percepts(seed * 7 + 3, pb.BURN + pb.PERTURB * pb.HORIZON)
    pool.reset_carriers()
    for x in xs[: pb.BURN]:
        pool.percept(x)
    kicks, pos = [], pb.BURN
    for _ in range(pb.PERTURB):
        twin = copy.deepcopy(pool)
        unit = rng.randrange(pool.n)
        v = twin.v.copy()
        v[unit] = pb.KICK if not pool._s[unit] else 0.0
        twin.v = v
        prev, pairs = None, []
        for x in xs[pos : pos + pb.HORIZON]:
            d = int(np.sum(pool.percept(x) != twin.percept(x)))
            if prev is not None:
                if prev <= 0 or prev >= pb.SAT:
                    break
                pairs.append((prev, d))
            prev = d
        kicks.append(pairs)
        pos += pb.HORIZON
    return kicks


def ratio(kicks):
    return BranchingNetwork.measured_branching_ratio([p for k in kicks for p in k])


def upper_bound(kicks, seed):
    """97.5% percentile bootstrap over kicks (ratio of sums), seeded per seed."""
    g = np.random.default_rng([seed, 0xD2B])
    a = np.array([sum(p for p, _ in k) for k in kicks], float)
    d = np.array([sum(q for _, q in k) for k in kicks], float)
    idx = g.integers(0, len(kicks), (BOOT, len(kicks)))
    sa = a[idx].sum(1)
    r = np.where(sa > 0, d[idx].sum(1) / np.maximum(sa, 1), 0.0)
    return float(np.quantile(r, 0.975))


def masks(seed, pre0, w0):
    r = random.Random(f"d2-sweep|{seed}")
    out = {"random(incumbent)": pre0}
    for i in range(M_RANDOM):
        g = np.random.default_rng([seed, i, 0xD2])
        out[f"random#{i}"] = g.integers(0, N, (N, K)).astype(np.int64)
    for b in BETAS:
        out[f"smallworld(beta={b})"] = pb.ring_mask(N, K, b, r)
    for m in MODULES:
        out[f"modular(m={m})"] = np.array(
            [[(i // m) * m + r.randrange(m) for _ in range(K)] for i in range(N)], dtype=np.int64
        )
    zipf = np.array([1.0 / (j + 1) for j in range(N)])
    perm = list(range(N))
    r.shuffle(perm)
    out["hub(zipf)"] = np.array(
        [[perm[j] for j in r.choices(range(N), weights=zipf, k=K)] for _ in range(N)],
        dtype=np.int64,
    )
    for m in LADDER:  # D (r1): 8/m distinct non-self sources per row, each repeated m times
        rows = []
        for i in range(N):
            src = r.sample([j for j in range(N) if j != i], K // m)
            rows.append([j for j in src for _ in range(m)])
        out[f"ladder(m={m})"] = np.array(rows, dtype=np.int64)
    # C+D (r1 fold): one source on every positive-weight position, a second on the rest
    rows = []
    for i in range(N):
        a, b = r.sample([j for j in range(N) if j != i], 2)
        rows.append([a if w0[i, j] > 0 else b for j in range(K)])
    out["sign-aligned"] = np.array(rows, dtype=np.int64)
    out["self-loop(red-sub)"] = pb.self_mask(N, K)
    return out


def _hashes():
    root = Path(__file__).resolve().parents[3]
    files = {
        "recurrent_pool": root / "src/snn_data_lake/reservoir/recurrent_pool.py",
        "probe_basis": Path(__file__).with_name("probe_basis.py"),
        "d2_sweep": Path(__file__),
    }
    return {k: hashlib.sha256(v.read_bytes()).hexdigest()[:12] for k, v in files.items()}


def kick_rng(seed, kicks):
    """A = probe_basis's own kick stream; B = an independent one for the re-read (C, r1)."""
    return random.Random(seed + 1) if kicks == "A" else random.Random(f"d2-reread|{seed}")


def read(pre, w, cfg, seed, kicks="A", parity=True):
    kt = damage_trace(pb.pool_for(pre, w, cfg, seed), seed, kick_rng(seed, kicks))
    s = ratio(kt)
    if parity and kicks == "A":
        ref, _, _ = pb.sigma_damage(pb.pool_for(pre, w, cfg, seed), seed, random.Random(seed + 1))
        assert s == ref, f"damage_trace parity broken: {s} vs {ref}"
    return {"kicks": kicks, "sigma": s, "ub": upper_bound(kt, seed), "pairs": sum(map(len, kt))}


def climb(pre0, w, cfg, seed):
    """C (r1): seeded hill-climb that tries to RAISE sigma at the same weights and k, on kick set A.
    CLIMB_EVALS evaluations including the start; a proposal re-draws CLIMB_MOVES entries
    (any source, multigraph semantics as _lsm_draw); accepted only if sigma rises."""
    r = random.Random(f"d2-climb|{seed}")
    best, best_s = pre0.copy(), read(pre0, w, cfg, seed, parity=False)["sigma"]
    for _ in range(CLIMB_EVALS - 1):
        cand = best.copy()
        for _ in range(CLIMB_MOVES):
            cand[r.randrange(N), r.randrange(K)] = r.randrange(N)
        s = read(cand, w, cfg, seed, parity=False)["sigma"]
        if s > best_s:
            best, best_s = cand, s
    return best


def main(seeds):
    assert all(0 < s <= 999_999 for s in seeds), "recording seeds must be in (0, 999,999]"
    cfg = rp.canonical("lsm", pb.TUNED)
    hot = rp.canonical("lsm", rp.R_B3_WITNESS["lsm"])
    hashes = _hashes()
    lo, hi = BAND
    with OUT.open("a", newline="\n") as f:

        def emit(seed, name, res):
            f.write(json.dumps({"seed": seed, "mask": name, **res, "hashes": hashes}) + "\n")
            f.flush()

        for seed in seeds:
            _, pre0, w0 = rp._lsm_draw(rp.realization_seed("lsm", seed), N, cfg["k"], cfg["w"])
            pools = masks(seed, pre0, w0)
            pools["climb(best)"] = climb(pre0, w0, cfg, seed)
            got = {}
            for name, pre in pools.items():
                got[name] = read(pre, w0, cfg, seed)
                emit(seed, name, got[name])
            _, preh, wh = rp._lsm_draw(rp.realization_seed("lsm", seed), N, hot["k"], hot["w"])
            emit(seed, REDS[1], read(preh, wh, hot, seed))
            # C (r1): select on A, read on B: the in-band candidate nearest the band centre, and
            # the climb's winner always.
            inband = [n for n, g in got.items() if n not in REDS and lo <= g["sigma"] <= hi]
            again = {"climb(best)"}
            if inband:
                again.add(min(inband, key=lambda n: abs(got[n]["sigma"] - (lo + hi) / 2)))
            for name in sorted(again):
                emit(seed, name, read(pools[name], w0, cfg, seed, kicks="B"))
    return 0


if __name__ == "__main__":
    sys.exit(main([int(a) for a in sys.argv[1:]]))
