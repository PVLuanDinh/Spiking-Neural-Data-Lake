import json
import sys
import time

from snn_data_lake.instruments import g4_t2_cascade as x

seed, cell, out = int(sys.argv[1]), sys.argv[2], sys.argv[3]
t0 = time.time()


def log(t, r):
    with open(out + ".log", "a") as f:
        f.write(json.dumps({**r, "wall_s": round(time.time() - t0, 1)}) + "\n")


r = x.run_cell(seed, cell, x.planted_record(), log=log)
r["wall_s"] = round(time.time() - t0, 1)
with open(out, "a") as f:
    f.write(json.dumps(r, sort_keys=True) + "\n")
