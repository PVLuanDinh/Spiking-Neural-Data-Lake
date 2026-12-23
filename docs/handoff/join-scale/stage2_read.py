"""Forcing-rule stage 2 (FORCING-RULE-AMENDMENTS-CONDITIONAL-1211.md C).
Run: python stage2_read.py <out dir> <seed> ...;
plant: python stage2_read.py --plant <out dir> <seed>;
read: python stage2_read.py --read <out dir> [--pres-signed].
Detached checkout; PYTHONPATH=src, OMP_NUM_THREADS=1."""

import json
import pathlib
import sys
import time

from snn_data_lake.growth import feed_readout as fr

ARMS = ("BASE", *fr.STAGE2_CANDIDATES)


def run(out, seeds):
    out = pathlib.Path(out)
    out.mkdir(parents=True, exist_ok=True)
    for seed in seeds:
        if (out / f"s2-{seed}.json").exists():
            continue
        t = time.time()
        rows = fr.force_seed(seed, arms=ARMS)
        (out / f"s2-{seed}.json").write_text(json.dumps({**fr.pool_host(), "rows": rows}))
        print(f"seed {seed} done in {time.time() - t:.0f}s", flush=True)


def plant(out, seed):
    out = pathlib.Path(out)
    out.mkdir(parents=True, exist_ok=True)
    rows = fr.force_seed(seed, marks=(1024,), arms=fr.STAGE2_CANDIDATES, plant=True)
    (out / f"plant-{seed}.json").write_text(json.dumps({**fr.pool_host(), "rows": rows}))


def read(out, pres_signed):
    out = pathlib.Path(out)
    rows, planted = [], []
    for f in sorted(out.glob("s2-*.json")):
        rows += json.loads(f.read_text())["rows"]
    for f in sorted(out.glob("plant-*.json")):
        planted += json.loads(f.read_text())["rows"]
    reading = fr.stage2_reading(rows, planted, pres_signed)
    reading["seeds"] = sorted({r["seed"] for r in rows})
    reading["pres_signed"] = pres_signed
    print(json.dumps(reading, indent=1))


if __name__ == "__main__":
    if sys.argv[1] == "--read":
        read(sys.argv[2], "--pres-signed" in sys.argv)
    elif sys.argv[1] == "--plant":
        plant(sys.argv[2], int(sys.argv[3]))
    else:
        run(sys.argv[1], [int(s) for s in sys.argv[2:]])
