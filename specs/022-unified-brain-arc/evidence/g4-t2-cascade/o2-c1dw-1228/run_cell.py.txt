"""One r7 cell on c1dw.t64 (DESIGN-r7). Usage: run_cell.py SEED CELL READOUT BUDGET. Registered seeds are refused."""

import sys, json, time
from snn_data_lake.instruments import g4_t2_cascade as x

seed, cell, mode, budget = int(sys.argv[1]), sys.argv[2], sys.argv[3], int(sys.argv[4])
t = time.time()
r = x.run_cell(
    seed,
    cell,
    x.planted_record(),
    readout=mode,
    budget=budget,
    problem=x.WIDE,
    log=lambda k, v: print(k + 1, v["solved"], round(time.time() - t, 1), flush=True),
)
r["wall_s"] = round(time.time() - t, 1)
print(json.dumps(r, sort_keys=True, default=str))
