"""Refit-recovery read driver (REFIT-RECOVERY-PREDATA-DRAFT-1211.md r1). Usage:
python refit_pilot.py [--confirm] <out dir> <seed> ...  (detached checkout; PYTHONPATH=src,
OMP_NUM_THREADS=1). The pilot runs COIN, NOCOIN and the tests' two raster plants (PERMUTE on COIN's
pools, HALFPERM on NOCOIN's); --confirm runs COIN and NOCOIN only."""

import json
import pathlib
import sys
import time

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3] / "tests"))

from test_join_dose import halfperm_plant, permute_plant  # noqa: E402

from snn_data_lake.growth import feed_readout as fr  # noqa: E402

ARMS = (
    ("COIN", True, None),
    ("NOCOIN", False, None),
    ("PERMUTE", True, None, permute_plant),
    ("HALFPERM", False, None, halfperm_plant),
)
CONFIRM_ARMS = ARMS[:2]


def main(out, seeds, arms):
    out = pathlib.Path(out)
    out.mkdir(parents=True, exist_ok=True)
    for seed in seeds:
        if (out / f"arms-{seed}.json").exists():
            continue
        t = time.time()
        born, cells = fr.dose_seed(seed, arms)
        host = fr.pool_host()
        (out / f"born-{seed}.json").write_text(json.dumps({**host, "cells": born}))
        (out / f"arms-{seed}.json").write_text(json.dumps({**host, "cells": cells}))
        print(f"seed {seed} done in {time.time() - t:.0f}s, {len(cells)} arm cells", flush=True)


if __name__ == "__main__":
    confirm = sys.argv[1] == "--confirm"
    args = sys.argv[2:] if confirm else sys.argv[1:]
    main(args[0], [int(s) for s in args[1:]], CONFIRM_ARMS if confirm else ARMS)
