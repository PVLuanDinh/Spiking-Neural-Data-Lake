"""Row (b): weight-scale memory and stability read at N = 2,048 (WG-WIDE-PREDATA-1205.md).
Measure only.

  python wg_wide.py curve   <seed> [...]  # part 1: MC, rate, sigma at every w (dev, report only)
  python wg_wide.py confirm <seed> [...]  # part 2: TUNED, W1, W2, RATE_1, RATE_2 + stability
  python wg_wide.py block   <seed> [...]  # the same on the confirmatory block -> wg_wide_block/

Pools: widening's 64_2048 cell law (PR 17 83a424b8: n 2048, n_in 64, k_in 64), TUNED
config with only w changed, built by one builder (`_lsm_draw` at the arm's w +
`w_in(rs, n, 64, 64)`); parity() pins it to make_pool at TUNED and at w 0.5, and the
256-unit builder to make_reservoir. Rows go to wg_wide_<part>/<seed>.jsonl (.part until
complete; a leftover .part refuses), each with file hashes.
"""

import json
import math
import sys
import tempfile
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import wg_curve as wc  # noqa: E402
import wg_measure as wm  # noqa: E402

rp, e1, sw, TUNED, _check = wm.rp, wm.e1, wm.sw, wm.TUNED, wm._check
N_WIDE, N_IN, K_IN = 2048, 64, 64
TICKS = 6000  # readout rows: train 3,000 > 2,049 features at N 2,048 (E1's 600 would give 300)
W1, W2 = 0.8125, 1.5  # named before data (C+D 23:21Z)
CURVE_W = wc.CURVE_W
BLOCKS = 6  # long-stream rate blocks of 1,000 ticks
REPEAT = 600  # repeated-presentation prefix
WAKE_N = 2400  # recorded wake percepts fed to each arm
QUIET = 200  # zero-input ticks after the multi and wake streams (C, 23:37Z)
FILES = {**wm.FILES, "wg_curve": HERE / "wg_curve.py", "wg_wide": Path(__file__).resolve()}


def hashes():
    import hashlib

    return {k: hashlib.sha256(v.read_bytes()).hexdigest()[:12] for k, v in FILES.items()}


def pool(seed, w=TUNED["w"], n=N_WIDE):
    rs = wm.reservoir_recording_seed(seed)
    _, pre, wts = rp._lsm_draw(rp.realization_seed("lsm", rs), n, TUNED["k"], w)
    cfg = {**TUNED, "w": w}
    return rp.KernelLsmPool(pre, wts, cfg, "carried", rp.w_in(rs, n, N_IN, K_IN), window=0)


def stream(seed, name, n=N_WIDE, ticks=TICKS):
    """E1's rank1/multi law (e1_run.stream: rng seed*1000+17, same draw order) on the wide
    encoder. w_in is prefix-stable, so rows 0..255 of each drive equal the 256-unit stream's."""
    w_in = rp.w_in(wm.reservoir_recording_seed(seed), n, N_IN, K_IN)
    rng = np.random.default_rng(seed * 1000 + 17)
    nch = 1 if name == "rank1" else e1.CH
    pats = [rp.drive(w_in, rng.random(rp.N_IN)) for _ in range(nch)]
    ys = rng.random((ticks, nch))
    return [sum(ys[t, j] * pats[j] for j in range(nch)) for t in range(ticks)], ys


def parity(seed):
    """Red A: wide builder at TUNED == make_pool(n 2048, n_in 64, k_in 64). Red B: the same at grid
    w 0.5. Red C: the 256-unit builder == make_reservoir (wg_measure.parity). Red D: the stream law
    at 256 units == e1_run.stream (first 50 ticks). Red E: rate_matched at 256 units picks the same
    level and rate as e1_run.rate_matched, bit for bit (the RATE-path red lives in confirm_seed)."""
    rs = wm.reservoir_recording_seed(seed)
    for w in (TUNED["w"], 0.5):
        ref = rp.make_pool("lsm", {**TUNED, "w": w}, rs, "carried", window=0,
                           n=N_WIDE, n_in=N_IN, k_in=K_IN)
        _same_wide(pool(seed, w), ref, seed)
    wm.parity(seed)  # red C: the 256-unit builder is the brain's reservoir
    mine, ys = stream(seed, "multi", n=rp.N, ticks=50)
    ref, rys, _, _ = e1.stream(seed, "multi", n=50)
    same = all(np.array_equal(a, b) for a, b in zip(mine, ref, strict=True))
    _check(same and np.array_equal(ys, rys), "stream law")  # red D
    xs, ys, kind, _ = e1.stream(seed, "multi")  # red E, on E1's own 600-tick stream at 256 units
    r_a = float(raster(pool(seed, W1, n=rp.N), xs).mean())
    mine = rate_matched(seed, xs, ys, r_a, n=rp.N)
    ref = e1.rate_matched(seed, wm.GAIN, xs, ys, kind, r_a, 1.0)
    _check(mine["level"] == ref["level"] and mine["rate"] == ref["rate"], "rate_matched != e1")


def _same_wide(a, b, seed):
    _check(a.params_fingerprint() == b.params_fingerprint(), "params_fingerprint")
    _check(dict(a.config) == dict(b.config), "config")
    _check(np.array_equal(a.w_in, b.w_in), "w_in")
    _check(a.fingerprint() == b.fingerprint(), "state fingerprint")
    xs, _ = stream(seed, "rank1", ticks=50)
    _check(np.array_equal([a.step(x) for x in xs], [b.step(x) for x in xs]), "raster")


def raster(p, xs, thr=None):
    if thr is not None:
        p._kt.state.arrays["thr"][:] = np.float32(thr)
    return np.array([p.step(wm.GAIN * x) > 0 for x in xs])


def rate_matched(seed, xs, ys, r_a, n=N_WIDE):
    """e1_run.rate_matched's rule (bracket by 2^(1/8), geometric bisection, tolerances) on the wide
    TUNED pool; the bisection reads rates only, MC is computed once at the chosen level."""
    seen = {}

    def ev(t):
        if t not in seen:
            seen[t] = float(raster(pool(seed, n=n), xs, t).mean())
        return seen[t]

    lo = hi = 1.0
    r0 = ev(1.0)
    while len(seen) < e1.RM_MAX and not (min(ev(lo), ev(hi)) <= r_a <= max(ev(lo), ev(hi))):
        if r0 > r_a:
            hi *= e1.RM_STEP
        else:
            lo /= e1.RM_STEP
    bracketed = min(ev(lo), ev(hi)) <= r_a <= max(ev(lo), ev(hi))
    for _ in range(e1.RM_BISECT if bracketed else 0):
        if len(seen) >= e1.RM_MAX or min(abs(ev(t) - r_a) for t in (lo, hi)) <= e1.RM_TOL:
            break
        mid = math.sqrt(lo * hi)
        lo, hi = (lo, mid) if (ev(lo) - r_a) * (ev(mid) - r_a) <= 0 else (mid, hi)
    best = min(sorted(seen), key=lambda t: abs(seen[t] - r_a))
    s = raster(pool(seed, n=n), xs, best)
    out = {"mc": e1.capacity(s, ys), "rate": float(s.mean()), "level": best}
    out["residual"] = abs(out["rate"] - r_a)
    out["UNMATCHED"] = (not bracketed) or out["residual"] > e1.RM_UNMATCHED
    return out


def quiet(p):
    """C (23:37Z): QUIET ticks of zero input after a stream, state carried. Firing rate at the last
    tick, and the first tick (1-based) whose rate is below 1% (None if never)."""
    zero = np.zeros(p.n)
    rates = [float((p.step(zero) > 0).mean()) for _ in range(QUIET)]
    below = next((i + 1 for i, r in enumerate(rates) if r < 0.01), None)
    return {"rate_last": rates[-1], "first_below_1pct": below}


def stability(seed, w, wake):
    """C: long-stream block rates, saturation/silent shares, repeated-presentation drift, zero-input
    decay. D: wake rate, saturation, per-tick drive, zero-input decay."""
    xs, _ = stream(seed, "multi")
    p0 = pool(seed, w)
    s = raster(p0, xs)
    quiet_multi = quiet(p0)
    blocks = [float(b.mean()) for b in np.array_split(s, BLOCKS)]
    p = pool(seed, w)
    first, second = raster(p, xs[:REPEAT]), raster(p, xs[:REPEAT])  # carried state between them
    q = pool(seed, w)
    scale = float(2**q.frac_bits)
    drive, ws = [], []
    for x in wake:
        drive.append(float(np.abs(q._quantize_drive(q.g * q.w_in @ x)).mean()) / scale)
        ws.append(q.percept(x) > 0)
    ws = np.array(ws)
    quiet_wake = quiet(q)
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
        "quiet_wake": quiet_wake,
    }


def curve_seed(seed, out):
    parity(seed)
    hs = hashes()
    for w in CURVE_W:
        row = {"seed": seed, "kind": "sigma", "w": w}
        kt = sw.damage_trace(pool(seed, w), wm.reservoir_recording_seed(seed),
                             sw.kick_rng(wm.reservoir_recording_seed(seed), "A"))
        row.update(sigma=sw.ratio(kt), ub=sw.upper_bound(kt, seed), pairs=sum(map(len, kt)))
        out.write(json.dumps({**row, "hashes": hs}) + "\n")
    for name in wm.STREAMS:
        xs, ys = stream(seed, name)
        for w in CURVE_W:
            s = raster(pool(seed, w), xs)
            row = {"seed": seed, "kind": "mc", "stream": name, "w": w, "mc": e1.capacity(s, ys)}
            out.write(json.dumps({**row, "rate": float(s.mean()), "hashes": hs}) + "\n")


def wake_percepts(seed):
    """Recorded from a throwaway 256-unit brain (temp NORD_HOME, persist False), never live."""
    import os

    os.environ["NORD_HOME"] = tempfile.mkdtemp(prefix="wg-wide-wake-")
    xs, _ = e1.wake_percepts(seed, WAKE_N, e1.WAKE_CAP * WAKE_N // e1.TICKS)
    return xs


def confirm_seed(seed, out):
    parity(seed)
    hs = hashes()
    wake = wake_percepts(seed)
    for name in wm.STREAMS:
        xs, ys = stream(seed, name)
        st = raster(pool(seed), xs)
        tuned = {"mc": e1.capacity(st, ys), "rate": float(st.mean())}
        ref = raster(pool(seed), xs, 1.0)  # RATE path red: threshold 1.0 is the TUNED arm
        _check(np.array_equal(ref, st), "RATE path raster != TUNED")
        row = {"seed": seed, "stream": name, "tuned": tuned}
        for tag, w in (("w1", W1), ("w2", W2)):
            s = raster(pool(seed, w), xs)
            row[tag] = {"w": w, "mc": e1.capacity(s, ys), "rate": float(s.mean())}
            row[f"rate_{tag}"] = rate_matched(seed, xs, ys, row[tag]["rate"])
        out.write(json.dumps({**row, "hashes": hs}) + "\n")
    for tag, w in (("tuned", TUNED["w"]), ("w1", W1), ("w2", W2)):
        row = {"seed": seed, "stream": "stability", "arm": tag, "w": w, **stability(seed, w, wake)}
        out.write(json.dumps({**row, "hashes": hs}) + "\n")


def main(argv):
    # block = the confirmatory block (its own dir; same function as the dev pilot's confirm)
    fn = {"curve": curve_seed, "confirm": confirm_seed, "block": confirm_seed}.get(argv[0])
    if fn is None:
        raise SystemExit(__doc__)
    wm._per_seed(f"wg_wide_{argv[0]}", [int(s) for s in argv[1:]], fn)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
