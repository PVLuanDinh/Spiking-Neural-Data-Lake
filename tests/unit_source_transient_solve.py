"""Transient-solve detail for the pick (A, 2026-12-07 12:10Z), report-only, dev seed 0, no seeds.

Same bind and teach as check 3 of the Step 0' pick (unit_source_step0.candidate_checks: RSTDP_D,
silent seed unit, 200 epochs of learn_part_d_episode, all masks on). After every epoch: the held
items (the c3 read); on every all-right epoch the certificate's units: lead = min over taught items
of (w_y . psp(x) - max_k!=y w_k . psp(x)) on the posed keys, as cone_core's base drive, and max|w|
over the reader's neurons. An all-right epoch with max|w| > w_max (canonical, 4.0) is outside the
band and does not count as an in-band solve.

Usage: PYTHONPATH=src:tests python tests/unit_source_transient_solve.py OUT.jsonl [PID ...]
"""

import json
import os
import sys

import numpy as np
from unit_source_step0 import CHECK3_ARM, CHECK3_EPOCHS, _seed_unit, check3_arm

DEFAULT = ("i.S1C0", "U", "i.S0C1")


def lead_and_w(learner, codes, ys):
    w = np.array([list(n.w) for n in learner.neurons])
    psp = np.array([[learner._psp(learner.t_post - t) for t in c] for c in codes])
    drive = psp @ w.T
    leads = [
        drive[x, y] - max(drive[x, k] for k in range(w.shape[0]) if k != y)
        for x, y in enumerate(ys)
    ]
    return float(min(leads)), float(np.abs(w).max())


def run(pid, seed=0):
    from test_g9_posed_actor import _bind

    from snn_data_lake.engine.brain import make_brain
    from snn_data_lake.growth.growth_loop import held_items
    from snn_data_lake.readout import inseparable_problem as ip
    from snn_data_lake.readout.posed_problem import canonical_out_w_max
    from snn_data_lake.readout.taught_problems import PROBLEMS
    from snn_data_lake.substrate import home

    arm = check3_arm(CHECK3_ARM)
    with home.throwaway_home():
        home.require_isolated_home()
        b = make_brain(seed=0, persist=True)
        unit = _seed_unit(len(ip._probe().responses))
        _bind(b, problem_id=pid, origin="constructed", arm=arm, population=(unit,))
        a = b._g9_actors[pid]
        learner = a.reader.learner
        w_max = canonical_out_w_max(len(learner.neurons), learner.seed)
        (epoch,) = PROBLEMS[pid].teach_epochs(seed, 1)
        eps = list(epoch)
        ys = [learner.responses.index(ep[-1].label) for ep in eps]
        masks = {
            "neuron_mask": [True] * len(learner.neurons),
            "return_mask": [True] * len(a.port.rows),
            "return_neutered": False,
        }
        rows = []
        for e in range(1, CHECK3_EPOCHS + 1):
            for ep in eps:
                b.learn_part_d_episode(pid, tuple(ep), **masks)
            held = list(held_items(b, PROBLEMS[pid], seed))
            if all(held) or e == CHECK3_EPOCHS:
                keys = a.posed_keys([[(t.text, t.role, None) for t in ep] for ep in eps])["keys"]
                lead, mw = lead_and_w(a.reader.learner, [list(c) for c in keys], ys)
                rows.append(
                    {
                        "epoch": e,
                        "all_right": all(held),
                        "held": held,
                        "lead": lead,
                        "max_abs_w": mw,
                        "in_band": mw <= w_max,
                    }
                )
        right = [r for r in rows if r["all_right"]]
        return {
            "problem": pid,
            "arm": arm,
            "w_max": w_max,
            "all_right_epochs": [r["epoch"] for r in right],
            "first_all_right": right[0] if right else None,
            "all_right_in_band_epochs": [r["epoch"] for r in right if r["in_band"]],
            "end": rows[-1],
        }


def main(out, pids):
    done = set()
    if os.path.exists(out):
        with open(out) as f:
            done = {json.loads(line)["problem"] for line in f if line.strip()}
    for pid in pids:
        if pid in done:
            continue
        r = run(pid)
        with open(out, "a") as f:
            f.write(json.dumps(r, sort_keys=True) + "\n")
        print(pid, r["all_right_epochs"], r["first_all_right"], r["end"], flush=True)


if __name__ == "__main__":
    main(sys.argv[1], tuple(sys.argv[2:]) or DEFAULT)
