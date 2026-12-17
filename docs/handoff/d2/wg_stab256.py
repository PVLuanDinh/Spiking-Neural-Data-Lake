"""Row (b) owed read: the same stability read at 256 units, the live width
(WG-STAB256-PREDATA-1206.md).
Measure only. Arms are part M's pools (wg_measure.pool, the builder that carried the 256 claim):
TUNED, W1 0.8125, and report-only W 1.5 and 2.0 (the 256 curve's top). Lines and thresholds are
row (b)'s, frozen.

  python wg_stab256.py <seed> [...]  # writes wg_stab256/<seed>.jsonl (.part until complete)
"""

import hashlib
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import wg_wide as ww  # noqa: E402

wm, rp, _check = ww.wm, ww.rp, ww._check
ARMS = (("tuned", ww.TUNED["w"]), ("w1", 0.8125), ("w15", 1.5), ("w20", 2.0))
FILES = {**ww.FILES, "wg_stab256": Path(__file__).resolve()}


def stability(seed, w, wake, n=rp.N, build=None):
    """wg_wide.stability's measures, with the pool width and builder as arguments."""
    build = build or (lambda: wm.pool(seed, w))
    xs, _ = ww.stream(seed, "multi", n=n)
    p0 = build()
    s = ww.raster(p0, xs)
    quiet_multi = ww.quiet(p0)
    blocks = [float(b.mean()) for b in np.array_split(s, ww.BLOCKS)]
    p = build()
    first, second = ww.raster(p, xs[: ww.REPEAT]), ww.raster(p, xs[: ww.REPEAT])
    q = build()
    scale = float(2**q.frac_bits)
    drive, ws = [], []
    for x in wake:
        drive.append(float(np.abs(q._quantize_drive(q.g * q.w_in @ x)).mean()) / scale)
        ws.append(q.percept(x) > 0)
    ws = np.array(ws)
    return {
        "block_rates": blocks,
        "block_drift": max(blocks) - min(blocks),
        "saturated": float((s.mean(0) > 0.9).mean()),
        "silent": float((s.mean(0) < 0.01).mean()),
        "repeat_hamming": float((first != second).mean()),
        "wake_rate": float(ws.mean()),
        "wake_saturated": float((ws.mean(0) > 0.9).mean()),
        "wake_drive": float(np.mean(drive)),
        "quiet_multi": quiet_multi,
        "quiet_wake": ww.quiet(q),
    }


def parity(seed, wake):
    """Red F: wm.pool (256) == wg_wide.pool(n 256) at every arm's w (weights, w_in, config).
    Red G: this stability() at n 2,048 with wg_wide's builder == wg_wide.stability, value for
    value."""
    for _, w in ARMS:
        a, b = wm.pool(seed, w), ww.pool(seed, w, n=rp.N)
        _check(a.params_fingerprint() == b.params_fingerprint(), f"red F params at w {w}")
        _check(np.array_equal(a.w_in, b.w_in) and dict(a.config) == dict(b.config), f"red F at {w}")
    short = wake[:200]
    mine = stability(seed, ww.W1, short, n=ww.N_WIDE, build=lambda: ww.pool(seed, ww.W1))
    _check(mine == ww.stability(seed, ww.W1, short), "red G: stability != wg_wide.stability")


def run_seed(seed, out):
    ww.parity(seed)
    wake = ww.wake_percepts(seed)
    parity(seed, wake)
    hs = {k: hashlib.sha256(v.read_bytes()).hexdigest()[:12] for k, v in FILES.items()}
    for tag, w in ARMS:
        row = {"seed": seed, "stream": "stability", "arm": tag, "w": w, "n": rp.N}
        out.write(json.dumps({**row, **stability(seed, w, wake), "hashes": hs}) + "\n")


def main(argv):
    if not argv:
        raise SystemExit(__doc__)
    wm._per_seed("wg_stab256", [int(s) for s in argv], run_seed)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
