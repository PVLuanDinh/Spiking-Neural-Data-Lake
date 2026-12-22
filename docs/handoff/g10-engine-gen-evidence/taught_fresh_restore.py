import sys

sys.path.insert(0, "/home/claude/g10e/tests")
from snn_data_lake.substrate import home as H
import test_engine_generation as T

gt, SEED = T.gt, T.SEED
with H.throwaway_home() as root:
    with T._taught(root, B=60) as e:  # fresh_process default (on)
        for g in range(2):
            ixn = e.make_learner() if g == 0 else e.brain.brain._ixn
            led = e.make_ledger(g)
            s = e.bind(e.brain.brain._ixn, gt.tp.PROBLEMS[("ii.xor", "ii.twin")[g]], SEED)
            out = e.runner(s, led)
            print(
                "gen",
                g,
                "state",
                out["state"],
                "ticks",
                out["ticks"],
                "admitted",
                out["admitted"],
                "actor units",
                len(
                    e.brain._g9_actors[
                        s.problem_id if hasattr(s, "problem_id") else ("ii.xor", "ii.twin")[g]
                    ].factory["units"]
                ),
            )
            if g == 0:
                e.between(0, e.brain.brain._ixn, None)
    for r in e.receipts:
        print(
            "receipt gen",
            r["generation"],
            "closed==child",
            r["closed"] == r.get("child"),
            "posed==child",
            r["posed"] == r.get("child_posed"),
        )
