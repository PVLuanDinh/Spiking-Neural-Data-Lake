"""Drift read (DRIFT-READ-LINE-1211.md r1). Run: python drift_read.py <out dir> <seed> ...; the
planted fail: python drift_read.py --plant <out dir> <seed>; read: python drift_read.py --read <out
dir>. Detached checkout; PYTHONPATH=src, OMP_NUM_THREADS=1."""

import json
import pathlib
import sys
import time

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3] / "tests"))

from test_join_dose import x3_wrap  # noqa: E402

from snn_data_lake.growth import feed_readout as fr  # noqa: E402


def run(out, seeds):
    out = pathlib.Path(out)
    out.mkdir(parents=True, exist_ok=True)
    for seed in seeds:
        if (out / f"drift-{seed}.json").exists():
            continue
        t = time.time()
        cells = fr.drift_seed(seed)
        (out / f"drift-{seed}.json").write_text(json.dumps({**fr.pool_host(), "cells": cells}))
        print(f"seed {seed} done in {time.time() - t:.0f}s", flush=True)


def plant(out, seed):
    out = pathlib.Path(out)
    out.mkdir(parents=True, exist_ok=True)
    cells = fr.drift_seed(seed, marks=(1024,), wrap=x3_wrap)
    (out / f"plant-{seed}.json").write_text(json.dumps({**fr.pool_host(), "cells": cells}))


def read(out):
    """Line r1 item 3: the plant must read FAIL at 1,024, or the read is VOID and lifts nothing."""
    cells, planted = [], []
    for f in sorted(pathlib.Path(out).glob("drift-*.json")):
        cells += json.loads(f.read_text())["cells"]
    for f in sorted(pathlib.Path(out).glob("plant-*.json")):
        planted += json.loads(f.read_text())["cells"]
    reading = fr.drift_reading(cells)
    fires = bool(planted) and fr.drift_reading(planted)["by_mark"].get(1024) == "FAIL"
    reading["plant_fires"] = fires
    if not fires:
        reading.update(verdict="VOID", lift_to=None)
    print(json.dumps(reading, indent=1))


if __name__ == "__main__":
    if sys.argv[1] == "--read":
        read(sys.argv[2])
    elif sys.argv[1] == "--plant":
        plant(sys.argv[2], int(sys.argv[3]))
    else:
        run(sys.argv[1], [int(s) for s in sys.argv[2:]])
