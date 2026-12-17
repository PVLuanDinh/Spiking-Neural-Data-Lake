"""Why-look (A+B 2026-12-07 04:58Z step 2), report-only, dev, brain seed 0, no seeds: why do really
taught ii.xor and ii.twin stop at 2/4 on the posed path? Records per-item held answers and the
reader's drives at epochs 1, 10, 50, 200 under the fixture's arm (RSTDP_BRAIN, reward on the answer)
and under the label-taught arm RSTDP_D, with the fixture's feed 0.0 (units reach no pool line) and
with feed 0.5. One port-free Brain per (arm, feed).

Usage: PYTHONPATH=src:tests python tests/alpha_parts_whylook.py OUT.json
"""

import json
import sys

from test_g9_posed_actor import _bind

from snn_data_lake.engine.brain import make_brain
from snn_data_lake.readout.taught_problems import PROBLEMS, Turn
from snn_data_lake.substrate import home

MARKS = (1, 10, 50, 200)


def run(pid, arm, feed):
    with home.throwaway_home():
        home.require_isolated_home()
        b = make_brain(seed=0, persist=True)
        try:
            _bind(b, problem_id=pid, origin="constructed", arm=arm, feed=feed)
            a = b._g9_actors[pid]
            masks = {
                "neuron_mask": [True] * len(a.reader.learner.neurons),
                "return_mask": [True] * len(a.port.rows),
                "return_neutered": False,
            }
            items = list(next(iter(PROBLEMS[pid].teach_epochs(0, 1))))
            labels = list(a.reader.labels)
            learner = a.reader.learner
            rec, first = [], None
            for e in range(1, max(MARKS) + 1):
                for ep in items:
                    b.learn_part_d_episode(pid, tuple(ep), **masks)
                answers = [
                    b.read_part_d_episode(
                        pid, tuple(Turn(t.text, t.role, None) for t in ep), **masks
                    )
                    for ep in items
                ]
                right = [x == ep[-1].label for x, ep in zip(answers, items, strict=True)]
                if first is None and all(right):
                    first = e
                if e in MARKS:
                    w = [list(n.w) for n in learner.neurons]
                    idx = [learner.responses.index(lab) for lab in labels]
                    rec.append(
                        {
                            "epoch": e,
                            "answers": answers,
                            "right": sum(right),
                            "label_neuron_w_norm": {
                                lab: sum(abs(v) for v in w[i])
                                for lab, i in zip(labels, idx, strict=True)
                            },
                        }
                    )
            return {
                "pid": pid,
                "arm": arm,
                "feed": feed,
                "targets": [ep[-1].label for ep in items],
                "first_all_right": first,
                "marks": rec,
            }
        finally:
            b.close()


def main(out):
    rows = [
        run(pid, arm, feed)
        for pid in ("ii.xor", "ii.twin")
        for arm in ("RSTDP_BRAIN", "RSTDP_D")
        for feed in (0.0, 0.5)
    ]
    with open(out, "w") as f:
        json.dump(rows, f, indent=1)
    for r in rows:
        last = r["marks"][-1]
        print(r["pid"], r["arm"], r["feed"], r["first_all_right"], last["answers"], r["targets"])


if __name__ == "__main__":
    main(sys.argv[1])
