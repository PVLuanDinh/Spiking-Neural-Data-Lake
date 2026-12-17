"""Row (a), report only (WG-CURVE-PREDATA-1205.md): E1 memory (MC) against sigma_damage at every
w of part P's grid, on the 8 spent dev seeds 49073-49080. No test, no claim.

  python wg_curve.py run      # writes wg_curve/<seed>.jsonl (.part until complete)
  python wg_curve.py read     # the pre-written reading rule, printed once
"""

import json
import statistics
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import wg_measure as wm  # noqa: E402

SEEDS = tuple(range(49073, 49081))  # board SEEDS.md line 101, SPENT (dev), re-used report only
OUT = HERE / "wg_curve"
EXT_W = (1.125, 1.25, 1.5, 2.0)  # C+D (r0): past w 1.0, each with its own report-only sigma read
CURVE_W = wm.W_GRID + EXT_W
SIGMA_FLOOR = 0.9  # C: a peak with median sigma below this is named as neither reading


def run_seed(seed, out):
    wm.parity(seed)
    hs = wm.hashes()
    for w in EXT_W:  # part P's band read at the new w (same instrument, kick sets A and B)
        for kicks in ("A", "B"):
            row = {"seed": seed, "kind": "sigma", "w": w, "kicks": kicks}
            row.update(wm.sigma(seed, w, wm.TUNED["g"], kicks))
            out.write(json.dumps({**row, "hashes": hs}) + "\n")
    for name in wm.STREAMS:
        inputs, ys, _, _ = wm.e1.stream(seed, name)
        for w in CURVE_W:
            r = wm.run_mc(wm.pool(seed, w, wm.TUNED["g"]), inputs, ys)
            row = {"seed": seed, "kind": "mc", "stream": name, "w": w, "mc": r["mc"]}
            out.write(json.dumps({**row, "rate": r["rate"], "hashes": hs}) + "\n")


def sigma_medians(curve_rows):
    """Median kick-set-A sigma per w: part P's wg_band/ for the grid, this run's rows past 1.0."""
    files = (HERE / "wg_band").glob("*.jsonl")
    band = [json.loads(x) for f in files for x in f.read_text().splitlines()]
    a = [(r["value"], r["sigma"]) for r in band if r["lever"] == "w" and r["kicks"] == "A"]
    ext = [r for r in curve_rows if r["kind"] == "sigma" and r["kicks"] == "A"]
    a += [(r["w"], r["sigma"]) for r in ext]
    return {w: statistics.median(s for v, s in a if v == w) for w in CURVE_W}


def label(mean, by, sig, peak):
    """C (r0): peak on the 8-seed MEAN curve; PEAKS THEN FALLS needs (i) MC(peak) - MC(top) paired
    above 2 SE and (ii) the next two grid points past the peak each below the peak."""
    top = CURVE_W[-1]
    i = CURVE_W.index(peak)
    after = CURVE_W[i + 1 : i + 3]
    drop = by[peak] - by[top]
    se = drop.std(ddof=1) / np.sqrt(len(drop)) if peak != top else 0.0
    falls = peak != top and drop.mean() > 2 * se and len(after) == 2
    falls = falls and all(mean[w] < mean[peak] for w in after)
    if sig[peak] < SIGMA_FLOOR:
        out = "NEITHER (peak well below the band)"
    elif falls:
        out = "PEAKS THEN FALLS (criticality reading)"
    else:
        out = "STILL RISING OR FLAT AT THE TOP (stronger-recurrence reading)"
    return out, drop.mean(), 2 * se


def read():
    if list(OUT.glob("*.part")) or len(list(OUT.glob("*.jsonl"))) != len(SEEDS):
        raise SystemExit("REFUSED: incomplete or crashed seeds")
    rows = [json.loads(x) for f in sorted(OUT.glob("*.jsonl")) for x in f.read_text().splitlines()]
    sig = sigma_medians(rows)
    for name in wm.STREAMS:
        mine = [r for r in rows if r["kind"] == "mc" and r["stream"] == name]
        by = {w: np.array([r["mc"] for r in mine if r["w"] == w]) for w in CURVE_W}
        rate = {w: float(np.mean([r["rate"] for r in mine if r["w"] == w])) for w in CURVE_W}
        mean = {w: float(v.mean()) for w, v in by.items()}
        peak = max(mean, key=mean.get)
        for w in CURVE_W:
            line = f"mean MC {mean[w]:.3f}  rate {rate[w]:.3f}  median sigma {sig[w]:.3f}"
            print(f"{name} w {w}: {line}")
        out, d, two_se = label(mean, by, sig, peak)
        at = f"median sigma {sig[peak]:.3f}, rate {rate[peak]:.3f}"
        gap = f"MC(peak) - MC(w {CURVE_W[-1]}) mean {d:+.3f}, 2 SE {two_se:.3f}"
        print(f"{name}: peak w {peak} ({at}); {gap} -> {out} (report only)")


def main(argv):
    if argv[0] == "run":
        OUT.mkdir(exist_ok=True)
        for seed in SEEDS:
            part, done = OUT / f"{seed}.part", OUT / f"{seed}.jsonl"
            if part.exists() or done.exists():
                raise SystemExit(f"REFUSED: seed {seed} already attempted")
            with part.open("w", newline="\n") as f:
                run_seed(seed, f)
            part.rename(done)
    elif argv[0] == "read":
        read()
    else:
        raise SystemExit(__doc__)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
