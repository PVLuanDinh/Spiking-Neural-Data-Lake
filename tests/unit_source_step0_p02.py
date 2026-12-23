"""G3 unit-source Step 0, P0-2 probe (report-only, dev, brain seed 0, throwaway home, no seeds).

Binds PID alone (fixture `_bind`, arm ARM, uniform feed FEED, sign SIGN) with the first K P0-1
detectors (one per distinct probe text; K=0 = one all-zero unit, the no-unit baseline) and prints
`diagnose_posed` on the posed keys. For ii.xor the detectors are fitted on its own texts only (its
held-text LP is CODE-LIMITED by identity with ii.twin).

Usage: PYTHONPATH=src:tests python tests/unit_source_step0_p02.py PID ARM FEED SIGN K
"""

import json
import sys
import time


def detectors(pid, sign, k, out):
    import unit_source_step0 as s0

    from snn_data_lake.growth.grown_code import GrownUnit

    eps = s0.episode_texts(pid)
    probes, own = [], []
    for ep in eps:
        if ep[-1][0] not in probes:
            probes.append(ep[-1][0])
        for text, _r, _l in ep:
            if text not in own:
                own.append(text)
    neg = [] if pid == "ii.xor" else s0.negative_texts("forced", 0, exclude=(pid,))
    units = []
    for j, text in enumerate(probes[:k]):
        silent = [t for t in own if t != text] + [t for t in neg if t not in own]
        lp = s0.selective_lp(text, silent)
        units.append(GrownUnit(100 + j, tuple(lp["w"]), 1.0, 12, sign, out))
    return units or [GrownUnit(100, (0.0,) * 52, 1.0, 12, sign, out)]


def main(pid, arm, feed, sign, k):
    from test_g9_posed_actor import _bind

    from snn_data_lake.engine.brain import make_brain
    from snn_data_lake.growth import capacity_certificate as cc
    from snn_data_lake.readout import inseparable_problem as ip
    from snn_data_lake.readout.taught_problems import PROBLEMS
    from snn_data_lake.substrate import home

    units = detectors(pid, sign, k, (0.0,) * len(ip._probe().responses))
    t0 = time.time()
    with home.throwaway_home():
        home.require_isolated_home()
        b = make_brain(seed=0, persist=True)
        _bind(b, problem_id=pid, origin="constructed", arm=arm, population=tuple(units), feed=feed)
        a = b._g9_actors[pid]
        (epoch,) = PROBLEMS[pid].teach_epochs(0, 1)
        eps = list(epoch)
        r = a.posed_keys([[(t.text, t.role, None) for t in ep] for ep in eps])
        d = cc.diagnose_posed(
            a.reader.learner,
            r["keys"],
            r["turns"],
            tuple(ep[-1].label for ep in eps),
            units=tuple(a.units),
            digests=r["digests"],
            arm=a.reader.arm,
            teach_mask=[True] * len(a.reader.learner.neurons),
        )
        log = d.log or {}
        keys = tuple(tuple(x) for x in r["keys"])
        print(
            json.dumps(
                {
                    "pid": pid,
                    "arm": arm,
                    "feed": feed,
                    "sign": sign,
                    "k": k,
                    "kind": d.kind,
                    "why": log.get("why"),
                    "label": log.get("label"),
                    "keys_distinct": len(set(keys)),
                    "s": round(time.time() - t0, 1),
                    "margin": log.get("margin"),
                    "margin_no_band": log.get("margin_no_band"),
                    "keyhash": hash(keys),
                },
                default=repr,
            )
        )


if __name__ == "__main__":
    a = sys.argv[1:]
    main(a[0], a[1], float(a[2]), int(a[3]), int(a[4]))
