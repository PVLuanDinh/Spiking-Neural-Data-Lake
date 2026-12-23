"""Replay-coverage read driver (REPLAY-COVERAGE-PREDATA-DRAFT-1211.md r1). Usage:
python cov_pilot.py <out dir> <seed> ...  (detached checkout; PYTHONPATH=src, OMP_NUM_THREADS=1).
Arms COIN, NOCOIN and the tests' HALFPERM plant (on NOCOIN's pools) at the 1,024 mark; pilot and
confirmatory run the same arms (the plant is re-checked on the confirmatory seeds)."""

import json
import pathlib
import sys
import time

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3] / "tests"))

from test_join_dose import halfperm_plant  # noqa: E402

from snn_data_lake.growth import feed_readout as fr  # noqa: E402

ARMS = (("COIN", True, None), ("NOCOIN", False, None), ("HALFPERM", False, None, halfperm_plant))


def main(out, seeds):
    out = pathlib.Path(out)
    out.mkdir(parents=True, exist_ok=True)
    for seed in seeds:
        if (out / f"arms-{seed}.json").exists():
            continue
        t = time.time()
        born, cells = fr.cov_seed(seed, ARMS)
        host = fr.pool_host()
        (out / f"born-{seed}.json").write_text(json.dumps({**host, "cells": born}))
        (out / f"arms-{seed}.json").write_text(json.dumps({**host, "cells": cells}))
        print(f"seed {seed} done in {time.time() - t:.0f}s, {len(cells)} arm cells", flush=True)


if __name__ == "__main__":
    main(sys.argv[1], [int(s) for s in sys.argv[2:]])
