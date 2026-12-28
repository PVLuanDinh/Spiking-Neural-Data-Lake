"""The one 2,560-unit re-test the D3 and D2 null records owe (RETEST-2560-PREDATA-1228.md).
Measure only: the three measured runners with one thing changed, the pool's born size.

  python retest2560.py d3 <OUT_DIR> <seed> [...]   # C4 cells (per-tick rule vs ext-only twin) + the amplitude control
  python retest2560.py d2 <OUT_DIR> <seed> [...]   # the mask sweep
  python retest2560.py smoke <OUT_DIR> [d3|d2]     # fixture seed 0, code and cost check, not data

One file per seed and part, `<part>-<seed>.jsonl` (`.part` until complete; a leftover .part or a
finished file refuses). Parity reds run first in every process.
"""

import hashlib
import json
import platform
import random
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(ROOT / "src"), str(HERE), str(HERE.parent / "d2")]
import d2_sweep as sw  # noqa: E402
import e1_ampctl as amp  # noqa: E402
import e1_run as e1  # noqa: E402
import probe_basis as pb  # noqa: E402

from snn_data_lake.engine.brain import make_reservoir  # noqa: E402
from snn_data_lake.reservoir import recurrent_pool as rp  # noqa: E402
from snn_data_lake.reservoir.d3_per_tick import per_tick_pool  # noqa: E402

N = 2560
TICKS = 6000  # train half 3,000 rows > 2,561 readout features (E1's 600 would give 300)
D3_SEEDS = tuple(range(52860, 52892))  # board SEEDS.md line 261
D2_SEEDS = tuple(range(52892, 52900))
D3_STREAMS = ("rank1", "multi")
LEVELS = (0.0, 0.05, 0.15, 0.30, amp.WAKE_W)
CLIMB_MOVES = 80  # the same share of the mask's entries as 8 at 256 units


def _check(ok, what):
    if not ok:
        raise SystemExit(f"RED: {what}")


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()[:12]


def source():
    import snn_data_lake
    from snn_data_lake import _native

    _check(Path(snn_data_lake.__file__).resolve().is_relative_to(ROOT), "src is not this checkout's")
    git = ["git", "-C", str(ROOT)]
    dirty = subprocess.run([*git, "status", "--porcelain", "--", "src"], capture_output=True, text=True, check=True)
    _check(not dirty.stdout.strip(), "src is not clean")
    tree = subprocess.run([*git, "rev-parse", "HEAD:src"], capture_output=True, text=True, check=True)
    files = [e1.__file__, amp.__file__, sw.__file__, pb.__file__, HERE.parent / "d2/d2_read.py", _native.__file__,
             __file__, HERE / "retest2560_read.py"]
    return {"src_tree": tree.stdout.strip(), "python": platform.python_version(), "numpy": np.__version__,
            **{Path(f).name: sha(f) for f in files}}


def capacity(raster, ys):
    """e1_run.capacity with one factorisation per delay (the matrix does not depend on the channel)."""
    half = len(ys) // 2
    feats = np.hstack([raster.astype(float), np.ones((len(ys), 1))])
    total = 0.0
    for d in range(1, e1.DELAYS + 1):
        x_tr, x_te = feats[d:half], feats[half + d :]
        a = x_tr.T @ x_tr + e1.RIDGE * np.eye(x_tr.shape[1])
        pred = x_te @ np.linalg.solve(a, x_tr.T @ ys[: half - d])
        for j in range(ys.shape[1]):
            y = ys[half : len(ys) - d, j]
            r = np.corrcoef(pred[:, j], y)[0, 1] if np.std(pred[:, j]) > 0 else 0.0
            total += float(r * r) if np.isfinite(r) else 0.0
    return total


def wide_pool(seed, adaptive):
    pool = make_reservoir(seed, N)
    return per_tick_pool(pool, e1.C_Q) if adaptive else pool


def parity_d3(seed):
    """At 256 units and 600 ticks: this capacity equals e1_run's, on every arm kind."""
    xs, ys, kind, _ = e1.stream(seed, "multi", 600)
    for arm in ("broken", 1.0):
        s, _, _ = e1.run(seed, 1.0, arm, xs, kind)
        _check(abs(capacity(s, ys) - e1.capacity(s, ys)) < 1e-9, f"capacity parity, {arm}")
    s, _, _ = e1.run(0, 1.0, "adapt", xs, kind)
    _check(abs(capacity(s, ys) - e1.capacity(s, ys)) < 1e-9, "capacity parity, adapt")


def widen():
    """Rebind the born size (and the readout solve) in the measured modules; nothing else."""
    e1._pool, e1.capacity = wide_pool, capacity
    law = e1.stream
    e1.stream = lambda seed, name, n=TICKS: law(seed, name, n)
    pb.N = sw.N = N
    pb.SAT = int(0.6 * N)
    pb.pool_for = lambda pre, w, cfg, seed: rp.KernelLsmPool(
        pre, w, cfg, "carried", rp.w_in(seed, N), window=0
    )
    sw.CLIMB_MOVES = CLIMB_MOVES


def d3_seed(seed, emit):
    for name in D3_STREAMS:
        xs, ys, kind, _ = e1.stream(seed, name)
        for g in e1.GAINS:
            twin = e1.cell(seed, g, "broken", xs, ys, kind)
            for arm, r in (("adapt", e1.cell(seed, g, "adapt", xs, ys, kind)), ("broken", twin),
                           ("const", e1.cell(seed, g, 1.0, xs, ys, kind))):
                emit({"part": "c4", "stream": name, "gain": g, "arm": arm, **r})
    for v in LEVELS:
        xs, ys = amp.nuisance(seed, v)
        twin = e1.cell(seed, 1.0, "broken", xs, ys, "drive")
        for arm, r in (("broken", twin), ("const", e1.cell(seed, 1.0, 1.0, xs, ys, "drive")),
                       ("tmatch", e1.cell(seed, 1.0, twin["thr"], xs, ys, "drive"))):
            emit({"part": "amp", "level": v, "arm": arm, **r})


def d2_seed(seed, emit):
    """d2_sweep.main's loop for one seed (same masks, climb, reds, kick sets), at N units."""
    cfg = rp.canonical("lsm", pb.TUNED)
    hot = rp.canonical("lsm", rp.R_B3_WITNESS["lsm"])
    lo, hi = sw.BAND
    _, pre0, w0 = rp._lsm_draw(rp.realization_seed("lsm", seed), N, cfg["k"], cfg["w"])
    pools = sw.masks(seed, pre0, w0)
    pools["climb(best)"] = sw.climb(pre0, w0, cfg, seed)
    got = {}
    for i, (name, pre) in enumerate(pools.items()):
        got[name] = sw.read(pre, w0, cfg, seed, parity=i == 0)
        emit({"mask": name, **got[name]})
    _, preh, wh = rp._lsm_draw(rp.realization_seed("lsm", seed), N, hot["k"], hot["w"])
    emit({"mask": sw.REDS[1], **sw.read(preh, wh, hot, seed, parity=False)})
    inband = [n for n, g in got.items() if n not in sw.REDS and lo <= g["sigma"] <= hi]
    again = {"climb(best)"}
    if inband:
        again.add(min(inband, key=lambda n: abs(got[n]["sigma"] - (lo + hi) / 2)))
    for name in sorted(again):
        emit({"mask": name, **sw.read(pools[name], w0, cfg, seed, kicks="B")})


def main(argv):
    if len(argv) < 2 or argv[0] not in ("d3", "d2", "smoke"):
        raise SystemExit(__doc__)
    out = Path(argv[1])
    if argv[0] == "smoke":
        jobs = [(p, 0) for p in (argv[2:] or ["d3", "d2"])]
    else:
        allowed = {"d3": D3_SEEDS, "d2": D2_SEEDS}[argv[0]]
        jobs = [(argv[0], int(s)) for s in argv[2:]]
        _check(jobs and all(s in allowed for _, s in jobs), "a seed without a board line")
    out.mkdir(parents=True, exist_ok=True)
    src = source()
    parity_d3(0)
    widen()
    for part, seed in jobs:
        final, tmp = out / f"{part}-{seed}.jsonl", out / f"{part}-{seed}.part"
        _check(not final.exists() and not tmp.exists(), f"{final} or its .part exists")
        t0 = time.time()
        with open(tmp, "x") as f:

            def emit(row, f=f, seed=seed):
                f.write(json.dumps({"seed": seed, **row}) + "\n")
                f.flush()

            emit({"part": "input", "n": N, "ticks": TICKS, "source": src, "host": e1.host()["host"]})
            {"d3": d3_seed, "d2": d2_seed}[part](seed, emit)
        tmp.rename(final)
        print(f"{part} seed {seed}: {time.time() - t0:.0f} s")
    return 0


if __name__ == "__main__":
    random.seed(0)
    sys.exit(main(sys.argv[1:]))
