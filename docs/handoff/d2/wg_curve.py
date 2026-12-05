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


def run_seed(seed, out):
    wm.parity(seed)
    hs = wm.hashes()
    for name in wm.STREAMS:
        inputs, ys, _, _ = wm.e1.stream(seed, name)
        for w in wm.W_GRID:
            r = wm.run_mc(wm.pool(seed, w, wm.TUNED["g"]), inputs, ys)
            row = {"seed": seed, "stream": name, "w": w, "mc": r["mc"], "rate": r["rate"]}
            row["hashes"] = hs
            out.write(json.dumps(row) + "\n")


def sigma_medians():
    files = (HERE / "wg_band").glob("*.jsonl")
    rows = [json.loads(x) for f in files for x in f.read_text().splitlines()]
    a = [r for r in rows if r["lever"] == "w" and r["kicks"] == "A"]
    return {w: statistics.median(r["sigma"] for r in a if r["value"] == w) for w in wm.W_GRID}


def read():
    if list(OUT.glob("*.part")) or len(list(OUT.glob("*.jsonl"))) != len(SEEDS):
        raise SystemExit("REFUSED: incomplete or crashed seeds")
    rows = [json.loads(x) for f in sorted(OUT.glob("*.jsonl")) for x in f.read_text().splitlines()]
    sig = sigma_medians()
    for name in wm.STREAMS:
        mine = [r for r in rows if r["stream"] == name]
        by = {w: np.array([r["mc"] for r in mine if r["w"] == w]) for w in wm.W_GRID}
        med = {w: float(np.median(v)) for w, v in by.items()}
        peak = max(med, key=med.get)
        top = wm.W_GRID[-1]
        drop = by[peak] - by[top]  # paired over seeds
        se = drop.std(ddof=1) / np.sqrt(len(drop)) if peak != top else 0.0
        for w in wm.W_GRID:
            print(f"{name} w {w}: median MC {med[w]:.3f}  median sigma {sig[w]:.3f}")
        if peak != top and drop.mean() > 2 * se:
            label = "PEAKS THEN FALLS (criticality reading)"
        else:
            label = "STILL RISING OR FLAT AT THE TOP (stronger-recurrence reading)"
        print(f"{name}: peak w {peak} (median sigma {sig[peak]:.3f}); MC(peak) - MC(w {top}) "
              f"mean {drop.mean():+.3f}, 2 SE {2 * se:.3f} -> {label} (report only)")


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
