"""Owed read 4 (WG-LONGWAKE-PREDATA-1206.md): long wake, 22,400 ticks of recorded SHD audio
(models/shd_pack.npz, unlabelled drive) through CI1's PROJ front end, into TUNED and W1 at N 256
and N 2,048. Measure only.

  python wg_longwake.py <seed> [...]   # writes wg_longwake/<seed>.jsonl (.part until complete)
  python wg_longwake.py --apply-red    # run inside a PR 14 checkout: prints the apply-rule hash
"""

import copy
import hashlib
import importlib.util
import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
VENDOR = HERE / "ci1_stream_vendored.py"
VENDOR_SHA = "1fb26a6d1ea8f06fed534a75a736c04638d94551dde6495af9c2c033e796d44c"  # PR 14 39ea306d
PACK = ROOT / "models" / "shd_pack.npz"
FIT_REC, BLOCK_REC, BLOCKS, FRAMES = 32, 16, 14, 100
PROBE_AFTER, QUIET = (1, 7, 14), 200
W1 = 0.8125
#: hash of clip(c * max(P x_n, 0), 0, 1) on the first 200 stream frames at seed 0, as PR 14's
#: EncoderInput.projection(P, mean, sd, c).apply computes it (`--apply-red` in a PR 14 checkout)
APPLY_RED = "6264e212d9c2d1bb"  # measured in a PR 14 39ea306d checkout, 2026-12-06


def _ci1():
    if hashlib.sha256(VENDOR.read_bytes()).hexdigest() != VENDOR_SHA:
        raise RuntimeError("REFUSED: vendored ci1_stream.py is not PR 14 39ea306d's")
    spec = importlib.util.spec_from_file_location("ci1_stream_vendored", VENDOR)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _check(ok, what):
    if not ok:
        raise RuntimeError(f"RED: {what}")


def front_end(seed):
    """(P, mean, sd, c, stream frames): fit on the first 32 recordings in pack order, frozen; the
    stream is the other 224 recordings in pack order, played once."""
    ci1 = _ci1()
    frames = np.load(PACK)["frames"].astype(np.float64)  # labels are never read
    P = ci1.projection_matrix(seed)
    mean, sd, c, reached = ci1.fit_front_end(lambda r: frames[r], range(FIT_REC), P)
    _check(reached == ci1.TARGET_NORM, "front-end target norm not reached")
    rows = [[float(v) for v in r] for r in P]  # PR 14 holds P, mean and sd as Python floats
    return rows, mean.tolist(), sd.tolist(), c, frames[FIT_REC:].reshape(-1, frames.shape[2])


def apply(P, mean, sd, c, x):
    """PR 14's projection map in its own arithmetic (normalise, math.sumprod per row), so
    the apply red is bit for bit; a numpy matmul differs from it in the last bits."""
    xn = [(v - m) / s if s > 0 else 0.0 for v, m, s in zip(x.tolist(), mean, sd, strict=True)]
    return np.array([min(1.0, max(0.0, c * max(0.0, math.sumprod(row, xn)))) for row in P])


def _hash(us):
    return hashlib.sha256(np.ascontiguousarray(us, dtype=np.float64).tobytes()).hexdigest()[:16]


def apply_red_reference():
    """Run with PYTHONPATH=<PR 14 checkout>/src: PR 14's own projection map on 200 frames."""
    from snn_data_lake.sensorimotor.eprop_shd import EncoderInput

    P, mean, sd, c, xs = front_end(0)
    m = EncoderInput.projection(P, mean, sd, c)
    return _hash(np.array([m.apply(x) for x in xs[:200]]))


def quiet(p):
    q = copy.deepcopy(p)
    zero = np.zeros(q.n)
    rates = [float((q.step(zero) > 0).mean()) for _ in range(QUIET)]
    below = next((i + 1 for i, r in enumerate(rates) if r < 0.01), None)
    return {"rate_last": rates[-1], "first_below_1pct": below}


def run_arm(p, us, probes=PROBE_AFTER, blocks=BLOCKS):
    per = BLOCK_REC * FRAMES
    scale = float(2**p.frac_bits)
    n_blocks, blocks, probe = blocks, [], {}
    for b in range(n_blocks):
        s, drive = [], []
        for u in us[b * per : (b + 1) * per]:
            drive.append(float(np.abs(p._quantize_drive(p.g * p.w_in @ u)).mean()) / scale)
            s.append(p.percept(u) > 0)
        s = np.array(s)
        blocks.append({"rate": float(s.mean()), "saturated": float((s.mean(0) > 0.9).mean()),
                       "silent": float((s.mean(0) < 0.01).mean()), "drive": float(np.mean(drive))})
        if b + 1 in probes:
            probe[b + 1] = quiet(p)
    return blocks, probe


def pools(seed):
    sys.path.insert(0, str(HERE))
    import wg_measure as wm
    import wg_wide as ww

    return {("tuned", 256): lambda: wm.pool(seed), ("w1", 256): lambda: wm.pool(seed, W1),
            ("tuned", 2048): lambda: ww.pool(seed), ("w1", 2048): lambda: ww.pool(seed, W1)}, ww


def input_stats(us):
    per = BLOCK_REC * FRAMES
    bl = [us[b * per : (b + 1) * per] for b in range(BLOCKS)]
    means = [float(b.mean()) for b in bl]
    return {
        "block_mean": means, "block_sd": [float(b.std()) for b in bl],
        "block_norm": [float(np.linalg.norm(b, axis=1).mean()) for b in bl],
        "block_nonzero": [float((b > 0).mean()) for b in bl],
        "max_step_change": max(abs(a - b) for a, b in zip(means, means[1:], strict=False))
        / float(us.mean()),
        "distinct_after_front_end": len({u.tobytes() for u in us}),
        "ticks": len(us),
    }


def run_seed(seed, out, files):
    P, mean, sd, c, xs = front_end(seed)
    us = np.array([apply(P, mean, sd, c, x) for x in xs])
    _check(APPLY_RED is not None and _hash(apply_ref_rows()) == APPLY_RED, "apply rule != PR 14")
    builders, ww = pools(seed)
    ww.parity(seed)  # row (b)'s reds A-E: both builders are the brain's reservoir law
    stats = input_stats(us)
    _check(stats["distinct_after_front_end"] >= stats["ticks"] // 10, "VOID: distinct inputs")
    # D: the probe copy leaves the stream untouched (block 2 byte-identical with and without it)
    two = us[: 2 * BLOCK_REC * FRAMES]
    a, _ = run_arm(builders[("w1", 256)](), two, probes=(1,), blocks=2)
    b, _ = run_arm(builders[("w1", 256)](), two, probes=(), blocks=2)
    _check(json.dumps(a[1]) == json.dumps(b[1]), "probe disturbed the stream")
    hs = {k: hashlib.sha256(v.read_bytes()).hexdigest()[:12] for k, v in files.items()}
    out.write(json.dumps({"seed": seed, "kind": "input", **stats, "c": c, "hashes": hs}) + "\n")
    for (arm, n), build in builders.items():
        blocks, probe = run_arm(build(), us)
        row = {"seed": seed, "kind": "arm", "arm": arm, "n": n, "blocks": blocks,
               "probes": {str(k): v for k, v in probe.items()}, "hashes": hs}
        out.write(json.dumps(row) + "\n")


def apply_ref_rows():
    P, mean, sd, c, xs = front_end(0)
    return np.array([apply(P, mean, sd, c, x) for x in xs[:200]])


def main(argv):
    if argv[:1] == ["--apply-red"]:
        print(apply_red_reference())
        return 0
    if not argv:
        raise SystemExit(__doc__)
    sys.path.insert(0, str(HERE))
    import wg_measure as wm
    import wg_wide as ww

    files = {**ww.FILES, "wg_longwake": Path(__file__).resolve(), "ci1_stream_vendored": VENDOR,
             "shd_pack": PACK}
    wm._per_seed("wg_longwake", [int(s) for s in argv], lambda s, f: run_seed(s, f, files))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
