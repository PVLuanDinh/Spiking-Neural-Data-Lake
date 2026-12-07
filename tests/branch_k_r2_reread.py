"""Gate 10 branch K r2 RE-READ (report-only, dev, brain seed 0, no seeds; A+B GO 2026-12-07 05:43Z on
build ac01c7c3). Same fixture and reads as tests/branch_k_first_read.py. Prediction (A+B and G3, on
record 05:37Z, before the read): ii.xor CAPACITY_IN_BAND with needed |w| ~1e4; ii.twin
SEPARABLE_IN_CONE at band edge.

Usage: PYTHONPATH=src:tests python tests/branch_k_r2_reread.py OUT.json
"""

import json
import sys

from test_g9_posed_actor import _bind

from snn_data_lake.engine.brain import make_brain
from snn_data_lake.growth import capacity_certificate as cc
from snn_data_lake.readout.taught_problems import PROBLEMS
from snn_data_lake.substrate import home

PREDICTION = {
    "ii.xor": "CAPACITY_IN_BAND (needed |w| ~1e4)",
    "ii.twin": "SEPARABLE_IN_CONE at band edge",
}


def read(pid, arm):
    with home.throwaway_home():
        home.require_isolated_home()
        b = make_brain(seed=0, persist=True)
        try:
            _bind(b, problem_id=pid, origin="constructed", arm=arm)
            a = b._g9_actors[pid]
            eps = list(next(iter(PROBLEMS[pid].teach_epochs(0, 1))))
            r = a.posed_keys([[(t.text, t.role, None) for t in ep] for ep in eps])
            d = cc.diagnose_posed(
                a.reader.learner,
                r["keys"],
                r["turns"],
                tuple(ep[-1].label for ep in eps),
                units=tuple(a.units),
                digests=r["digests"],
                arm=arm,
                # the fixture teaches with every neuron free (alpha Home.masks), so C is exact
                teach_mask=[True] * len(a.reader.learner.neurons),
            )
            log = {k: v for k, v in (d.log or {}).items() if k != "digests"}
            return {
                "pid": pid,
                "arm": arm,
                "kind": d.kind,
                "prediction_A_B_G3": PREDICTION[pid],
                "log": log,
            }
        finally:
            b.close()


def main(out):
    rows = [read(p, a) for p in PREDICTION for a in ("RSTDP_D", "RSTDP_BRAIN")]
    with open(out, "w") as f:
        json.dump(rows, f, indent=1, default=repr)
    for r in rows:
        lg = r["log"]
        print(
            r["pid"],
            r["arm"],
            r["kind"],
            "pred",
            r["prediction_A_B_G3"],
            {
                k: lg.get(k)
                for k in (
                    "decided_by",
                    "step1_why",
                    "lp_status_no_band",
                    "lp_status_band",
                    "needed_w",
                    "lp_status_needed_w",
                    "band_edge",
                    "farkas_band_source",
                    "farkas_band_support",
                    "margin_no_band",
                    "margin",
                    "gap",
                    "D1",
                    "threshold",
                    "max_abs_w",
                    "real_read_reached",
                    "teach_mask_held",
                    "why",
                )
            },
        )


if __name__ == "__main__":
    main(sys.argv[1])
