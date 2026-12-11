"""Drift read (DRIFT-READ-LINE-1211.md). Run: python drift_read.py <out dir> <seed> ...; read:
python drift_read.py --read <out dir>. Detached checkout; PYTHONPATH=src, OMP_NUM_THREADS=1."""

import json
import pathlib
import sys
import time

from snn_data_lake.growth import feed_readout as fr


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


def read(out):
    cells = []
    for f in sorted(pathlib.Path(out).glob("drift-*.json")):
        cells += json.loads(f.read_text())["cells"]
    print(json.dumps(fr.drift_reading(cells), indent=1))


if __name__ == "__main__":
    if sys.argv[1] == "--read":
        read(sys.argv[2])
    else:
        run(sys.argv[1], [int(s) for s in sys.argv[2:]])
