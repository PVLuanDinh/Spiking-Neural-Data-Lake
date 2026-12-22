# report-only: does ONE witness relay (0 or 1) let the learner solve c1d? (PORT, budget 1)
import json
import sys
from dataclasses import replace

import snn_data_lake.instruments.g4_t2_cascade as x

w = int(sys.argv[1])
orig = x.Sources.__init__


def init(self, arm, pair):
    orig(self, arm, pair)
    if w == 1:
        a, b = self.units[0], self.units[1]
        self.units[0], self.units[1] = replace(b, unit_id=0), replace(a, unit_id=1)


x.Sources.__init__ = init
for s in x.DEV_SEEDS:
    r = x.run_cell(s, "PORT", x.planted_record(), budget=1, epochs=400)
    print(
        json.dumps(
            {"witness": w, "seed": s, "state": r["state"], "future": r.get("future_solved")}
        ),
        flush=True,
    )
