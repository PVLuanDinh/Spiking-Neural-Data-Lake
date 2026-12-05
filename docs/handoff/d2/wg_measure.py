"""D-355 option (b), measure only (Luan 2026-12-05 21:44Z "Yes I approve it"): does the
reservoir's weight scale w or input gain g reach the criticality band, and does a pool in the
band hold more memory than TUNED? Pre-data text: WG-MEASURE-PREDATA-1205.md (beside this file).
Nothing live changes.

  python wg_measure.py band    <seed> [...]   # part P: sigma_damage over the w and g grids
  python wg_measure.py memory  <w> <g> <seed> [...]   # part M: E1 rank1/multi MC, arms per seed

Seeds are BRAIN seeds; pools come from the brain's own factory path (make_pool on
reservoir_recording_seed(seed)), with only w or g changed. Rows append to wg_band.jsonl /
wg_memory.jsonl here, each with the hashes of the files it read.
"""

import hashlib
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT / "docs/handoff/d3"))
import d2_sweep as sw  # noqa: E402
import e1_run as e1  # noqa: E402

from snn_data_lake.engine.brain import make_reservoir, reservoir_recording_seed  # noqa: E402
from snn_data_lake.instruments.carried_state_campaign import TUNED  # noqa: E402
from snn_data_lake.reservoir import recurrent_pool as rp  # noqa: E402

W_GRID = (0.25, 0.375, 0.5, 0.5625, 0.625, 0.6875, 0.75, 0.8125, 0.875, 0.9375, 1.0)  # at g 4
G_GRID = (4, 6, 8, 12, 16)  # at w 0.25
GAIN = 1.0  # E1's input scale at the brain's own gain
STREAMS = ("rank1", "multi")
FILES = {
    "recurrent_pool": ROOT / "src/snn_data_lake/reservoir/recurrent_pool.py",
    "d2_sweep": HERE / "d2_sweep.py",
    "e1_run": ROOT / "docs/handoff/d3/e1_run.py",
    "wg_measure": Path(__file__).resolve(),
}


def hashes():
    return {k: hashlib.sha256(v.read_bytes()).hexdigest()[:12] for k, v in FILES.items()}


def pool(seed, w=TUNED["w"], g=TUNED["g"]):
    """The brain's reservoir (make_reservoir) with only the weight scale or the gain changed. Built
    from that pool's own mask, weights and encoder, because make_pool refuses values outside G1(b)'s
    grid (w 0.25/0.5/1.0, g 1/2/4/8); `_lsm_draw` weights are uniform(-w, w), so scaling them by
    w / 0.25 is the same draw at the new w."""
    base = make_reservoir(seed)
    if (w, g) == (TUNED["w"], TUNED["g"]):
        return base
    scaled = base.w * (w / TUNED["w"])
    cfg = {**TUNED, "w": w, "g": g}
    return rp.KernelLsmPool(base.pre, scaled, cfg, "carried", base.w_in, window=0)


def sigma(seed, w, g, kicks):
    rng = sw.kick_rng(reservoir_recording_seed(seed), kicks)
    kt = sw.damage_trace(pool(seed, w, g), reservoir_recording_seed(seed), rng)
    return {"sigma": sw.ratio(kt), "ub": sw.upper_bound(kt, seed), "pairs": sum(map(len, kt))}


def band(seeds, out):
    """Part P: every grid setting on every seed, kick sets A and B, plus the two reds."""
    hs = hashes()
    for seed in seeds:
        settings = [("w", w, w, TUNED["g"]) for w in W_GRID] + [
            ("g", g, TUNED["w"], g) for g in G_GRID[1:]
        ]
        for lever, val, w, g in settings:
            for kicks in ("A", "B"):
                row = {"seed": seed, "lever": lever, "value": val, "kicks": kicks}
                out.write(json.dumps({**row, **sigma(seed, w, g, kicks), "hashes": hs}) + "\n")
                out.flush()
        rs = reservoir_recording_seed(seed)
        cfg = rp.canonical("lsm", TUNED)
        _, pre0, w0 = rp._lsm_draw(rp.realization_seed("lsm", rs), rp.N, cfg["k"], cfg["w"])
        inc = sw.read(pre0, w0, cfg, rs)  # parity: the factory pool at TUNED reads as the sweep's
        first = sigma(seed, TUNED["w"], TUNED["g"], "A")["sigma"]
        assert inc["sigma"] == first, f"factory/sweep parity broken: {first} vs {inc['sigma']}"
        sub = sw.read(sw.pb.self_mask(rp.N, 8), w0, cfg, rs)
        hot = rp.canonical("lsm", rp.R_B3_WITNESS["lsm"])
        _, preh, wh = rp._lsm_draw(rp.realization_seed("lsm", rs), rp.N, hot["k"], hot["w"])
        sup = sw.read(preh, wh, hot, rs)
        for name, r in ((sw.REDS[0], sub), (sw.REDS[1], sup)):
            row = {"seed": seed, "lever": "red", "value": name, **r, "hashes": hs}
            out.write(json.dumps(row) + "\n")


def run_mc(p, inputs, ys):
    s = np.array([p.step(GAIN * x) > 0 for x in inputs])
    return {"mc": e1.capacity(s, ys), "rate": float(s.mean())}


def memory(w, g, seeds, out):
    """Part M arms per seed and stream: TUNED, CRIT (w, g), RATE (TUNED weights, constant threshold
    matched to CRIT's rate by E1's rule), NEUTER (CRIT with recurrence zeroed, report only)."""
    hs = hashes()
    for seed in seeds:
        for name in STREAMS:
            inputs, ys, kind, _ = e1.stream(seed, name)
            tuned = run_mc(pool(seed), inputs, ys)
            crit = run_mc(pool(seed, w, g), inputs, ys)
            c = pool(seed, w, g)
            neu = rp.KernelLsmPool(c.pre, np.zeros_like(c.w), c.config, "carried", c.w_in, window=0)
            neuter = run_mc(neu, inputs, ys)
            rate = e1.rate_matched(seed, GAIN, inputs, ys, kind, crit["rate"], 1.0)
            keep = ("mc", "rate", "level", "residual", "UNMATCHED")
            row = {"seed": seed, "stream": name, "w": w, "g": g, "tuned": tuned, "crit": crit,
                   "rate_matched": {k: rate[k] for k in keep}, "neuter": neuter, "hashes": hs}
            out.write(json.dumps(row) + "\n")
            out.flush()


def main(argv):
    mode = argv[0]
    if mode == "band":
        with (HERE / "wg_band.jsonl").open("a", newline="\n") as f:
            band([int(s) for s in argv[1:]], f)
    elif mode == "memory":
        with (HERE / "wg_memory.jsonl").open("a", newline="\n") as f:
            g = float(argv[2])
            memory(float(argv[1]), int(g) if g.is_integer() else g, [int(s) for s in argv[3:]], f)
    else:
        raise SystemExit(__doc__)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
