import json
import pathlib
import shutil
import sys
import time

import unit_source_recut as R

from snn_data_lake.growth import growth_loop as gl


def cert(brain, seed):
    n = len(brain._g9_actors[R.P].segment_units())
    if n <= 1:
        return {"kind": "CAPACITY_IN_BAND", "support": [1, 3, 6, 7], "margin": 0.1, "T": 0.2}
    return {"kind": "SEPARABLE_IN_CONE", "support": [], "margin": 0.3, "T": 0.2}


def col(brain, seed, cand, kind):
    return {
        "column": gl.sham_column(cand["key"], range(256), n=256, dale=-1),
        "seconds": 0.0,
        "nonzero_d": 0,
    }


HOOKS = {"certificate": cert, "column": col}
out = pathlib.Path(sys.argv[1])
shutil.rmtree(out, ignore_errors=True)
out.mkdir(parents=True)
t0 = time.time()
r = R.run_resumable(0, "GROWTH", out, e_cap=4, checkpoint=2, e_held=2, hooks=HOOKS)
print(time.time() - t0)
print(
    json.dumps(
        {k: r.get(k) for k in ("void", "tier", "faults", "loop", "checkpoints")}, default=str
    )[:3000]
)
