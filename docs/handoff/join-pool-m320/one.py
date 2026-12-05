"""Rung 5a m = 320 sized read driver: one seed of the claimed block, drive streams, m = 320 arms,
m = 32 replication cells, no plants (ii)/(iii); host line first.
Usage: one.py <seed> <commit> <dir>."""

import json
import sys
import time
from pathlib import Path

from snn_data_lake.growth import feed_readout as fr

BLOCK = None  # set to the claimed block (165 seeds) in the claim commit; refuses until then
seed, commit, outdir = int(sys.argv[1]), sys.argv[2], Path(sys.argv[3])
if BLOCK is None or seed not in BLOCK:
    raise SystemExit(f"REFUSED: {seed} is not in the claimed block {BLOCK}")
out, done = outdir / f"{seed}.jsonl", outdir / f"{seed}.done"
if done.exists():
    sys.exit(0)
t = time.time()
rows = [{**fr.pool_host(), "seed": seed, "commit": commit}]
cells = fr.pool_seed_cells(
    seed, m=fr.POOL_REPORT_M, streams=("rank1", "multi"), report_m=(fr.POOL_M,), plants=False
)
rows += [{**c, "commit": commit} for c in cells]
out.write_text("".join(json.dumps(r, sort_keys=True, default=str) + "\n" for r in rows))
done.write_text(str(round(time.time() - t, 1)))
