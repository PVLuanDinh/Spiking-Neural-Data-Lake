"""Before/after measurement for the wake-store rotation fix (the wake tick stored assembly 0 only).

Run at the commit BEFORE the fix and again AFTER it; each run prints one JSON line per seed.
Descriptive only: no bar (the fix restores stated intent, P3). Seeds 9060-9066 are exposed dev
seeds (board claim F32). Control: seed 9060 is run twice and both digests must agree, else the
digest is not a function of the build and the comparison is VOID.
Run: PYTHONPATH=src python research/wake_store_rotation_ab.py [ticks]
"""

import hashlib
import json
import sys

from snn_data_lake.engine.brain import make_brain
from snn_data_lake.substrate import home

SEEDS = range(9060, 9067)
TICKS = int(sys.argv[1]) if len(sys.argv) > 1 else 200


def _sha(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True, default=str).encode()).hexdigest()[:16]


def run(seed):
    with home.throwaway_home():
        brain = make_brain(seed=seed)
        try:
            pats, stored, nights, real = brain._patterns, [0, 0, 0], [], brain.attractor.store

            def spy(pattern, reps):
                stored[pats.index(pattern)] += 1
                return real(pattern, reps)

            brain.attractor.store = spy
            last = brain._nights
            for _ in range(TICKS):
                brain.tick()
                if brain._nights != last:
                    last = brain._nights
                    nights.append(round(brain._consolidation_acc, 6))
            att = brain.attractor
            per = [
                sum(att.classify(p, pats, 100 + ci * 97 + tr) == ci for tr in range(12))
                for ci, p in enumerate(pats)
            ]
            answers = [att.classify(p, pats, 100 + ci * 97) for ci, p in enumerate(pats)]
            state = brain.state()
            return {
                "seed": seed,
                "stored": stored,
                "per_pattern_correct_of_12": per,
                "pooled_recall": round(att.accuracy(pats, 100), 6),
                "first_answers": answers,
                "nights": len(nights),
                "night_acc_mean": round(sum(nights) / len(nights), 6) if nights else None,
                "night_acc_last": nights[-1] if nights else None,
                "retention": {k: v for k, v in state.items() if "retain" in k or "retention" in k},
                "attractor_W": _sha(att.W),
                "state": _sha(state),
                "state_minus_attractor": _sha(
                    {
                        k: v
                        for k, v in state.items()
                        if "consolidation" not in k and "attractor" not in k
                    }
                ),
            }
        finally:
            brain.close()


if __name__ == "__main__":
    twin = [run(9060), run(9060)]
    same = twin[0] == twin[1]
    print("CONTROL twin 9060:", "EQUAL" if same else "VOID (digests differ run to run)")
    if twin[0] != twin[1]:
        print(json.dumps([k for k in twin[0] if twin[0][k] != twin[1][k]]))
    for seed in SEEDS:
        print(json.dumps(twin[0] if seed == 9060 else run(seed)), flush=True)
