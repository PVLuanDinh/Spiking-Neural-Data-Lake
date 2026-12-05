"""CLOSED 2026-12-05 (plan section 18): T13 closed UNSIZED at width 64 and the code this script calls
was removed (P3, history kept). It runs only at the commit that produced its evidence: the r3 dev block at
717a9f58, the r4 dev block at 6ea78d98, the smoke at f2ae8da3. Kept as the record of what ran.

One-grower T13: the mechanics smoke on the EXPOSED red fixture seed 9950 (board line 59; outside
every T13 block; nothing from it is ever a reading). Reproduces the numbers the plan's r3 cites for
its endpoint: every arm at the engine's train-RMSE stop (0.28) and with the stop off (0).

    PYTHONPATH=src python t13_smoke_9950_1205.py > t13-smoke-9950-1205.jsonl
"""

import json

from snn_data_lake.instruments import growth_campaign as gc

for eps in (0.28, 0.0):
    gc.T13_EPS = eps
    for arm in gc.T13_ARMS:
        row = gc.t13_run(9950, arm, k=6, fine=0.10, a=None if arm == "R" else 0.5)
        print(json.dumps({"eps_tol": eps, **row}, sort_keys=True), flush=True)
