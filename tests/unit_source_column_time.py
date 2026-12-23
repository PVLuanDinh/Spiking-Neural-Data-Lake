"""Layer 2 scale line (A+B 2026-12-07 12:47Z), report-only, dev seed 0, no seeds: THE column
producer (growth_loop.witness_column) on the pick i.S1C0 at the check-3 bind (RSTDP_D, silent seed
unit, brain seed 0, problem seed 0). A probe unit that fires on every item (w_in 1.0, the grower's
threshold and window, sign -1) stands in for a candidate; the licensing kind is the pick's
(CAPACITY_IN_BAND). Records seconds per candidate, the lines probed, nonzero d_l count, the column,
and that the actor's snapshot is unchanged after the call.

Usage: PYTHONPATH=src:tests python tests/unit_source_column_time.py OUT.json [PID]
"""

import json
import re
import sys

from unit_source_step0 import CHECK3_ARM, THETA, WINDOW, _seed_unit, check3_arm


def main(out, pid="i.S1C0", seed=0):
    from test_g9_posed_actor import _bind

    from snn_data_lake.engine.brain import make_brain
    from snn_data_lake.growth import growth_loop as gl
    from snn_data_lake.growth.grown_code import GrownUnit
    from snn_data_lake.readout import inseparable_problem as ip
    from snn_data_lake.readout.taught_problems import PROBLEMS
    from snn_data_lake.substrate import home

    arm = check3_arm(CHECK3_ARM)
    with home.throwaway_home():
        home.require_isolated_home()
        b = make_brain(seed=0, persist=True)
        n_out = len(ip._probe().responses)
        _bind(b, problem_id=pid, origin="constructed", arm=arm, population=(_seed_unit(n_out),))
        a = b._g9_actors[pid]
        (epoch,) = PROBLEMS[pid].teach_epochs(seed, 1)
        eps = list(epoch)
        episodes = [[(t.text, t.role, None) for t in ep] for ep in eps]
        labels = [ep[-1].label for ep in eps]
        probe = GrownUnit(101, (1.0,) * 52, THETA, WINDOW, -1, (0.0,) * n_out)

        def state():  # object addresses masked: snapshot() deep-copies the pool each call
            raw = json.dumps(a.snapshot(), default=repr, sort_keys=True)
            pool = a.reader.drive._pool.fingerprint()
            return re.sub(r" at 0x[0-9a-f]+", "", raw), pool, a.population.state()

        before = state()
        column, d, secs = gl.witness_column(a, probe, "CAPACITY_IN_BAND", episodes, labels)
        after = state()
        res = {
            "problem": pid,
            "arm": arm,
            "probe_unit": "w_in 1.0 x 52, theta/window of the grower, sign -1 (fires on all items)",
            "kind": "CAPACITY_IN_BAND",
            "seconds": secs,
            "lines_probed": len(d),
            "pool_lines": len(a.population.feed),
            "nonzero_d": sum(1 for v in d.values() if v != 0.0),
            "d_top": sorted(d.items(), key=lambda kv: -kv[1])[:10],
            "column_nonzero": {i: v for i, v in enumerate(column) if v},
            "snapshot_unchanged": before == after,
        }
    with open(out, "w") as f:
        json.dump(res, f, indent=1, default=str)
    print(
        json.dumps(
            {
                k: res[k]
                for k in (
                    "seconds",
                    "lines_probed",
                    "pool_lines",
                    "nonzero_d",
                    "snapshot_unchanged",
                )
            }
        )
    )


if __name__ == "__main__":
    main(*sys.argv[1:])
