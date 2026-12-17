"""Rung 5a confirmatory driver: one seed of 48400-48442 (SEEDS.md line 78), drive streams only,
m = 320 JOIN/ISOLATED report cells; host line first. Usage: one.py <seed> <commit> <outdir>."""

import json
import sys
import time
from pathlib import Path

from snn_data_lake.growth import feed_readout as fr

BLOCK = range(48400, 48443)
seed, commit, outdir = int(sys.argv[1]), sys.argv[2], Path(sys.argv[3])
if seed not in BLOCK:
    raise SystemExit(f"REFUSED: {seed} is not in the claimed block 48400-48442")
out, done = outdir / f"{seed}.jsonl", outdir / f"{seed}.done"
if done.exists():
    sys.exit(0)
t = time.time()
rows = [{**fr.pool_host(), "seed": seed, "commit": commit}]
cells = fr.pool_seed_cells(seed, streams=("rank1", "multi"), report_m=(fr.POOL_REPORT_M,))
rows += [{**c, "commit": commit} for c in cells]
out.write_text("".join(json.dumps(r, sort_keys=True, default=str) + "\n" for r in rows))
done.write_text(str(round(time.time() - t, 1)))
