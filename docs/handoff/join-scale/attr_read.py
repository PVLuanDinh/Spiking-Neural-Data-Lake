"""Drift attribution diagnostic (DRIFT-ATTRIBUTION-PREDATA-1211.md r1). Run: python attr_read.py
<out dir> <seed> ...; the anchor (section 4): python attr_read.py --anchor <out dir>; read: python
attr_read.py --read <out dir>. Detached checkout; PYTHONPATH=src, OMP_NUM_THREADS=1."""

import json
import pathlib
import sys
import time

from snn_data_lake.growth import feed_readout as fr

ANCHOR_SEED = 48487
SIGNED = pathlib.Path(__file__).resolve().parent / "drift-read" / f"drift-{ANCHOR_SEED}.json"


def run(out, seeds):
    out = pathlib.Path(out)
    out.mkdir(parents=True, exist_ok=True)
    for seed in seeds:
        if (out / f"attr-{seed}.json").exists():
            continue
        t = time.time()
        rows = fr.attr_seed(seed)
        (out / f"attr-{seed}.json").write_text(json.dumps({**fr.pool_host(), "rows": rows}))
        print(f"seed {seed} done in {time.time() - t:.0f}s", flush=True)


def anchor(out):
    """BASE on 48487 must reproduce the signed drift file's gain-1.0 gaps, overall and per band, at
    every mark, within 1e-9; else the diagnostic is VOID."""
    out = pathlib.Path(out)
    out.mkdir(parents=True, exist_ok=True)
    rows = fr.attr_seed(ANCHOR_SEED, arms=("BASE",))
    signed = json.loads(SIGNED.read_text())["cells"]
    worst = 0.0
    for r in rows:
        for c in r["arms"]["BASE"]["cells"]:
            if c["gain"] != 1.0:
                continue
            s = next(
                x
                for x in signed
                if x["n"] == r["n"] and x["stream"] == c["stream"] and x["gain"] == 1.0
            )
            worst = max(worst, abs(c["gap"] - (s["joiners"][3] - s["born"][3])))
            for b, v in c["bands"].items():
                worst = max(worst, abs(v["gap"] - (s["bands"][b]["q"][3] - s["born"][3])))
    result = {"anchor_seed": ANCHOR_SEED, "max_abs_diff": worst, "ok": worst <= 1e-9}
    (out / "anchor.json").write_text(json.dumps(result))
    print(json.dumps(result))


def read(out):
    out = pathlib.Path(out)
    a = json.loads((out / "anchor.json").read_text())
    rows = []
    for f in sorted(out.glob("attr-*.json")):
        rows += json.loads(f.read_text())["rows"]
    reading = {"anchor": a, "seeds": sorted({r["seed"] for r in rows})}
    reading["by_mark"] = "VOID (anchor)" if not a["ok"] else fr.attr_reading(rows)
    reading["law"] = {
        f"{r['seed']}:{r['n']}:{arm}": [v["law_met"], v["dale_met"], v["entries_past_w"]]
        for r in rows
        for arm, v in r["arms"].items()
    }
    print(json.dumps(reading, indent=1))


if __name__ == "__main__":
    if sys.argv[1] == "--read":
        read(sys.argv[2])
    elif sys.argv[1] == "--anchor":
        anchor(sys.argv[2])
    else:
        run(sys.argv[1], [int(s) for s in sys.argv[2:]])
