"""D3 PHASE-1 read-only probe #4 (A3, reviewer-4 #8628): bases for C3, the broken-rule separation,
the adaptive arm's rate at the engine k, and the paired SD. No src edit; CPU; selection seeds only.

Rule (the ONE formula proposed in A3): thr_q = max(floor_q, (S * c_q) // (n << 16)),
  S = sum_u |sum_p acc_p[u] + ext_q[u]| (Python int), c_q = round(2**16 / k).
  adaptive point: c_q = round(65536 / 0.65896), floor_q = 1.   constant point: c_q = 0, floor_q = 2**fb.
broken rule (reviewer-4's): S_ext = sum_u |ext_q[u]| only (no recurrent charge), same c_q.
Streams: rank1 = x(t) * one pattern (E1 as pre-registered); multi = sum_{j<4} x_j(t) * p_j, MC summed
over the 4 channels (each channel's own d = 1..5 ridge readouts).
Constant sweep: thr = 2**(j/2), j = -8, -6, ..., 8 (0.0625 .. 16), 9 levels.
Seeds 300..303: SELECTION seeds (disjoint from confirmatory 200..215 and from probes' 100..103).
"""

import functools
import sys

import numpy as np

print = functools.partial(print, flush=True)  # noqa: A001

from snn_data_lake.instruments import g5_readout_cells as rc
from snn_data_lake.instruments import taught_problems as tp
from snn_data_lake.instruments.g5_readout_cells import PD_POOL_CONFIG
from snn_data_lake.reservoir import recurrent_pool as rp

GAINS = tuple(float(g) for g in sys.argv[2].split(",")) if len(sys.argv) > 2 else (0.1, 0.3, 1.0, 3.0, 10.0)
SEEDS = (300, 301, 302, 303)
TICKS = 600
K = 0.65896
C_Q = int(round(2**16 / K))
LEVELS = tuple(2.0 ** (j / 2) for j in range(-8, 9, 2))
DELAYS, RIDGE, CH = 5, 1e-2, 4


def _set_thr(pool, ext, rule):
    if rule in ("adapt", "broken"):
        if rule == "adapt":
            acc = sum(pool._kt._acc[p] for p in range(pool.p_parts))
            s = int(np.abs(acc + ext).sum())
        else:
            s = int(np.abs(ext).sum())
        thr_q = max(1, (s * C_Q) // (pool.n << 16))
        pool._kt.state.arrays["thr"][:] = np.float32(thr_q / float(2**pool.frac_bits))
        return thr_q / float(2**pool.frac_bits)
    pool._kt.state.arrays["thr"][:] = np.float32(rule)
    return float(rule)


def run(seed, gain, rule, stream):
    pool = rp.make_pool("lsm", PD_POOL_CONFIG, seed, "carried", window=0)
    pool.reset_carriers()
    rng = np.random.default_rng(seed * 1000 + 17)
    nch = 1 if stream == "rank1" else CH
    pats = [rp.drive(pool.w_in, rng.random(rp.N_IN)) for _ in range(nch)]
    xs = rng.random((TICKS, nch))
    raster = np.zeros((TICKS, pool.n), dtype=bool)
    thrs = []
    for t in range(TICKS):
        u = gain * sum(xs[t, j] * pats[j] for j in range(nch))
        ext = pool._quantize_drive(pool.g * u)
        thrs.append(_set_thr(pool, ext, rule))
        raster[t] = pool.step(u) > 0
    return raster, xs, float(np.mean(thrs))


def capacity(raster, xs):
    half = len(xs) // 2
    feats = np.hstack([raster.astype(float), np.ones((len(xs), 1))])
    total = 0.0
    for j in range(xs.shape[1]):
        for d in range(1, DELAYS + 1):
            x_tr, y_tr = feats[d:half], xs[: half - d, j]
            x_te, y_te = feats[half + d :], xs[half : len(xs) - d, j]
            w = np.linalg.solve(x_tr.T @ x_tr + RIDGE * np.eye(x_tr.shape[1]), x_tr.T @ y_tr)
            pred = x_te @ w
            r = np.corrcoef(pred, y_te)[0, 1] if np.std(pred) > 0 else 0.0
            total += float(r * r) if np.isfinite(r) else 0.0
    return total


def engine_rate():
    """Adaptive-arm rate vs constant rate on the ENGINE's percepts (pd_pool carry, all teach texts)."""
    out = {}
    for rule in ("const", "adapt"):
        rates = []
        for seed in SEEDS:
            pool = rc.pd_pool(seed, "carry")
            orig, rs = pool.step, []

            def step(u, _o=orig, _p=pool, _rs=rs, _rule=rule):
                ext = _p._quantize_drive(_p.g * np.asarray(u, dtype=np.float64))
                if _rule == "adapt":
                    _set_thr(_p, ext, "adapt")
                out_ = _o(u)
                _rs.append(float(out_.mean()))
                return out_

            pool.step = step
            for pid in sorted(tp.PROBLEMS):
                for epoch in tp.PROBLEMS[pid].teach_epochs(seed, 1):
                    for ep in epoch:
                        for turn in ep:
                            rc.pool_features(pool, turn.text)
                        pool.reset_carriers()
            rates.append(np.mean(rs))
        out[rule] = rates
    return out


def main(which=None):
    which = which or (sys.argv[1] if len(sys.argv) > 1 else "all")
    er = engine_rate() if which in ("all", "engine") else {}
    for rule, rates in er.items():
        print(f"ENGINE {rule}: rate {np.mean(rates):.4f} sd_seed {np.std(rates, ddof=1):.4f} per-seed {np.round(rates, 4).tolist()}")
    for stream in [s_ for s_ in ("rank1", "multi") if which in ("all", s_)]:
        res = {}
        for seed in SEEDS:
            for gain in GAINS:
                for rule in ("adapt", "broken", *LEVELS):
                    ras, xs, mthr = run(seed, gain, rule, stream)
                    res[(rule, gain, seed)] = (capacity(ras, xs), float(ras.mean()), mthr)
        print(f"== stream {stream}")
        best_single = max(LEVELS, key=lambda lv: np.mean([res[(lv, g, s)][0] for g in GAINS for s in SEEDS]))
        print(f"best single constant over all gains (selection seeds): thr {best_single:.4f}")
        for gain in GAINS:
            cm = {lv: np.mean([res[(lv, gain, s)][0] for s in SEEDS]) for lv in LEVELS}
            best = max(cm, key=cm.get)
            edge = best in (LEVELS[0], LEVELS[-1])
            a = np.array([res[("adapt", gain, s)][0] for s in SEEDS])
            b = np.array([res[("broken", gain, s)][0] for s in SEEDS])
            c = np.array([res[(best, gain, s)][0] for s in SEEDS])
            g1 = np.array([res[(best_single, gain, s)][0] for s in SEEDS])
            ar = np.mean([res[("adapt", gain, s)][1] for s in SEEDS])
            at = np.mean([res[("adapt", gain, s)][2] for s in SEEDS])
            print(
                f"gain {gain:5.2f}: adapt MC {a.mean():.3f} (rate {ar:.3f}, thr {at:.3f}) | broken {b.mean():.3f} | "
                f"best-const@gain thr {best:.4f}{' EDGE' if edge else ''} MC {c.mean():.3f} | best-single MC {g1.mean():.3f} | "
                f"paired sd adapt-bestconst {np.std(a - c, ddof=1):.3f} adapt-broken {np.std(a - b, ddof=1):.3f} "
                f"adapt-single {np.std(a - g1, ddof=1):.3f}"
            )
    return 0


if __name__ == "__main__":
    sys.exit(main())
