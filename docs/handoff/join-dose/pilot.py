"""Dose read pilot driver (DOSE-READ-PREDATA-DRAFT-1211.md r1, section 5): COIN, NOCOIN and
the tests' PLANT-FLIP on the claimed dev seeds. Usage: python pilot.py <out dir> <seed> ...  (run
from a detached checkout; PYTHONPATH=src, OMP_NUM_THREADS=1). Writes born-<seed>.json (BORN
cells only, read first for the margin) and arms-<seed>.json (sealed until the margin sha
exists); prints no MC value."""

import json
import pathlib
import sys
import time

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3] / "tests"))

from test_join_dose import _flip_wrap  # noqa: E402

from snn_data_lake.growth import feed_readout as fr  # noqa: E402

ARMS = (("COIN", True, None), ("NOCOIN", False, None), ("PLANT-FLIP", True, _flip_wrap))


CONFIRM_ARMS = ARMS[:2]  # section 5: the confirmatory run is COIN and NOCOIN only


def main(out, seeds, arms=ARMS):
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
    confirm = sys.argv[1] == "--confirm"  # pre-confirmatory line 2026-12-11
    args = sys.argv[2:] if confirm else sys.argv[1:]
    main(args[0], [int(s) for s in args[1:]], CONFIRM_ARMS if confirm else ARMS)
