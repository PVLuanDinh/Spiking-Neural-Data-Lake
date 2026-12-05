"""A14 17:49Z rule 2 (cloud first): per-tick input amplitude spread at gain 1. S_t = sum|ext_q| on
the brain's factory pool for each tick's input; per seed CV = sd/mean of S_t. Wake: the 66 look-2
seeds' recorded streams (re-recorded, 4,800 percepts). For scale: E1's rank1 and multi streams on
seeds 212-227. "Does not vary" = median wake CV below 0.05. One JSON line per (stream, seed).

usage: python -I e1_ampspread.py <out.jsonl> wake|synthetic <seed> [...]
"""

import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import e1_run  # noqa: E402

WAKE_SEEDS = tuple(range(47200, 47266))
SYN_SEEDS = tuple(range(212, 228))


def s_series(pool, drives):
    return np.array([int(np.abs(pool._quantize_drive(pool.g * u)).sum()) for u in drives])


def main(argv):
    from snn_data_lake.engine.brain import make_reservoir
    from snn_data_lake.reservoir import recurrent_pool as rp

    out, kind, seeds = argv[0], argv[1], [int(s) for s in argv[2:]]
    allowed = WAKE_SEEDS if kind == "wake" else SYN_SEEDS
    if any(s not in allowed for s in seeds):
        raise SystemExit("REFUSED: seed outside the 17:49Z rule's set")
    with open(out, "a") as fh:
        for s in seeds:
            pool = make_reservoir(s)
            if kind == "wake":
                xs, _ = e1_run.wake_percepts(s, 4800, 48000)
                series = {"wake": s_series(pool, [rp.drive(pool.w_in, x) for x in xs])}
            else:
                series = {n: s_series(pool, e1_run.stream(s, n)[0]) for n in ("rank1", "multi")}
            for name, S in series.items():
                row = {"stream": name, "seed": s, "n": len(S), "cv": float(S.std() / S.mean())}
                row.update(
                    mean=float(S.mean()),
                    p05=float(np.percentile(S, 5)),
                    p95=float(np.percentile(S, 95)),
                )
                fh.write(json.dumps(row) + "\n")
                fh.flush()


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
