"""D-355 option (b), measure only (Luan 2026-12-05 21:44Z "Yes I approve it"): does the
reservoir's weight scale w or input gain g reach the criticality band, and does a pool in the
band hold more memory than TUNED? Pre-data text: WG-MEASURE-PREDATA-1205.md (beside this file).
Nothing live changes.

  python wg_measure.py band    <seed> [...]   # part P: sigma_damage over the w and g grids
  python wg_measure.py memory  <w> <g> <seed> [...]   # part M dev pilot (planning SD)
  python wg_measure.py confirm <w> <g> <seed> [...]   # part M confirmatory block (wg_conf/)

Seeds are BRAIN seeds. Every arm comes from one builder (the brain reservoir's draw law on
reservoir_recording_seed(seed)) with only w or g changed; parity() pins it to make_reservoir.
Rows go to wg_band/<seed>.jsonl and wg_memory/<seed>.jsonl here (written as .part, renamed when
the seed completes), with file hashes.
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


def _check(ok, msg):
    """C (r1 low): a red that `python -O` cannot strip."""
    if not ok:
        raise RuntimeError(f"RED: {msg}")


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
    """ONE builder for every arm, TUNED included (C+D r0 condition 1): the brain reservoir's
    draw law (`_lsm_draw` on its realization seed, uniform(-w, w), same mask at any w) and its
    encoder, with only w or g changed. Built directly because make_pool refuses values off
    G1(b)'s grid (w 0.25/0.5/1.0, g 1/2/4/8); parity() pins it to make_reservoir and make_pool."""
    rs = reservoir_recording_seed(seed)
    _, pre, wts = rp._lsm_draw(rp.realization_seed("lsm", rs), rp.N, TUNED["k"], w)
    cfg = {**TUNED, "w": w, "g": g}
    return rp.KernelLsmPool(pre, wts, cfg, "carried", rp.w_in(rs), window=0)


def _same(a, b, seed):
    """params, config, host, encoder, state fingerprint and a 50-tick rank1 raster, bit for bit."""
    _check(a.params_fingerprint() == b.params_fingerprint(), "params_fingerprint")
    _check(dict(a.config) == dict(b.config), "config")
    _check((a.frac_bits, a.p_parts, a.threads) == (b.frac_bits, b.p_parts, b.threads), "host")
    _check(np.array_equal(a.w_in, b.w_in), "w_in")
    _check(a.fingerprint() == b.fingerprint(), "state fingerprint")
    inputs, _, _, _ = e1.stream(seed, "rank1", n=50)
    ra = np.array([a.step(GAIN * x) for x in inputs])
    rb = np.array([b.step(GAIN * x) for x in inputs])
    _check(np.array_equal(ra, rb), "raster")


def parity(seed):
    """Red A: the builder at TUNED equals make_reservoir(seed). Red B: at grid values w 0.5 and g 8
    it equals make_pool. Run on every seed before part P and part M."""
    rs = reservoir_recording_seed(seed)
    _same(pool(seed), make_reservoir(seed), seed)
    for w, g in ((0.5, TUNED["g"]), (TUNED["w"], 8)):
        ref = rp.make_pool("lsm", {**TUNED, "w": w, "g": g}, rs, "carried", window=0)
        _same(pool(seed, w, g), ref, seed)


def sigma(seed, w, g, kicks):
    rng = sw.kick_rng(reservoir_recording_seed(seed), kicks)
    kt = sw.damage_trace(pool(seed, w, g), reservoir_recording_seed(seed), rng)
    return {"sigma": sw.ratio(kt), "ub": sw.upper_bound(kt, seed), "pairs": sum(map(len, kt))}


def band_seed(seed, out):
    """Part P on one seed: every grid setting, kick sets A and B, plus the two reds."""
    hs = hashes()
    parity(seed)
    settings = [("w", w, w, TUNED["g"]) for w in W_GRID] + [
        ("g", g, TUNED["w"], g) for g in G_GRID[1:]
    ]
    for lever, val, w, g in settings:
        for kicks in ("A", "B"):
            row = {"seed": seed, "lever": lever, "value": val, "kicks": kicks}
            out.write(json.dumps({**row, **sigma(seed, w, g, kicks), "hashes": hs}) + "\n")
    rs = reservoir_recording_seed(seed)
    cfg = rp.canonical("lsm", TUNED)
    _, pre0, w0 = rp._lsm_draw(rp.realization_seed("lsm", rs), rp.N, cfg["k"], cfg["w"])
    inc = sw.read(pre0, w0, cfg, rs)  # parity: the builder at TUNED reads as the D2 sweep's
    first = sigma(seed, TUNED["w"], TUNED["g"], "A")["sigma"]
    _check(inc["sigma"] == first, f"builder/sweep parity broken: {first} vs {inc['sigma']}")
    sub = sw.read(sw.pb.self_mask(rp.N, 8), w0, cfg, rs)
    hot = rp.canonical("lsm", rp.R_B3_WITNESS["lsm"])
    _, preh, wh = rp._lsm_draw(rp.realization_seed("lsm", rs), rp.N, hot["k"], hot["w"])
    sup = sw.read(preh, wh, hot, rs)
    for name, r in ((sw.REDS[0], sub), (sw.REDS[1], sup)):  # r carries kicks "A" (D: own key)
        row = {"seed": seed, "lever": "red", "value": name, **r, "hashes": hs}
        out.write(json.dumps(row) + "\n")


def run_mc(p, inputs, ys):
    s = np.array([p.step(GAIN * x) > 0 for x in inputs])
    return {"mc": e1.capacity(s, ys), "rate": float(s.mean()), "raster": s}


def memory_seed(seed, w, g, out):
    """Part M on one seed, per stream: TUNED, CRIT (w, g), RATE (TUNED weights, constant threshold
    matched to CRIT's rate by E1's rule), NEUTER (CRIT with recurrence zeroed, report only)."""
    hs = hashes()
    parity(seed)
    keep = ("mc", "rate", "level", "residual", "UNMATCHED")
    for name in STREAMS:
        inputs, ys, kind, _ = e1.stream(seed, name)
        tuned = run_mc(pool(seed), inputs, ys)
        # C+D r0 condition 2: the RATE path at threshold 1.0 IS the TUNED arm, mc, rate and raster
        raster1, _, _ = e1.run(seed, GAIN, 1.0, inputs, kind)
        ref = e1.cell(seed, GAIN, 1.0, inputs, ys, kind)
        _check(np.array_equal(raster1, tuned["raster"]), "RATE path raster != TUNED")
        _check((ref["mc"], ref["rate"]) == (tuned["mc"], tuned["rate"]), "RATE path != TUNED")
        crit = run_mc(pool(seed, w, g), inputs, ys)
        c = pool(seed, w, g)
        neu = rp.KernelLsmPool(c.pre, np.zeros_like(c.w), c.config, "carried", c.w_in, window=0)
        neuter = run_mc(neu, inputs, ys)
        rate = e1.rate_matched(seed, GAIN, inputs, ys, kind, crit["rate"], 1.0)
        arms = {"tuned": tuned, "crit": crit, "neuter": neuter}
        row = {"seed": seed, "stream": name, "w": w, "g": g}
        row.update({k: {"mc": v["mc"], "rate": v["rate"]} for k, v in arms.items()})
        row["rate_matched"] = {k: rate[k] for k in keep}
        out.write(json.dumps({**row, "hashes": hs}) + "\n")


def _per_seed(kind, seeds, fn):
    """D (r0 low): one file per seed, written as <seed>.part and renamed on completion. A seed with
    a .part left by a crash, or already complete, is refused (it cannot be counted twice)."""
    d = HERE / kind
    d.mkdir(exist_ok=True)
    for seed in seeds:
        part, done = d / f"{seed}.part", d / f"{seed}.jsonl"
        if part.exists() or done.exists():
            raise SystemExit(f"REFUSED: {kind} seed {seed} already attempted ({part.name})")
        with part.open("w", newline="\n") as f:
            fn(seed, f)
        part.rename(done)


def main(argv):
    mode = argv[0]
    if mode == "band":
        _per_seed("wg_band", [int(s) for s in argv[1:]], band_seed)
    elif mode in ("memory", "confirm"):  # memory = the dev pilot; confirm = the confirmatory block
        w, g = float(argv[1]), float(argv[2])
        g = int(g) if g.is_integer() else g
        kind = "wg_memory" if mode == "memory" else "wg_conf"
        _per_seed(kind, [int(s) for s in argv[3:]], lambda s, f: memory_seed(s, w, g, f))
    else:
        raise SystemExit(__doc__)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
