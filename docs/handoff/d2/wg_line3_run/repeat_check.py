"""D2 owed line 3, report-only repeat check (C+D, 2026-12-07 04:13Z). Runs on Luan's machine only;
reads WORK/percepts.npy, prints numbers only (no percept values leave the machine).

  python -I repeat_check.py <WORK>

Prints:
  D: share of ticks t >= 256 with u[t] == u[t-256] exactly (whole 64-vector), and the longest run of
     consecutive such ticks (with its first tick);
  C: ticks inside any exactly repeating 256-tick run (runs of the equality above lasting >= 256
     ticks; counted with and without the first copy the run repeats), and the distinct vector count
     of the first 7,160 ticks.
"""

import hashlib
import json
import sys
from pathlib import Path

import numpy as np

P, HEAD = 256, 7160


def main(work):
    work = Path(work)
    rec = json.loads((work / "record.json").read_text())
    u = np.load(work / "percepts.npy")
    sha = hashlib.sha256(np.ascontiguousarray(u, dtype=np.float64).tobytes()).hexdigest()
    if sha != rec["percepts_sha256"]:
        raise SystemExit("REFUSED: percepts.npy does not match record.json")
    n = len(u)
    eq = np.all(u[P:] == u[:-P], axis=1)  # eq[i] is tick t = i + P
    runs, start = [], None
    for i, e in enumerate(np.append(eq, False)):
        if e and start is None:
            start = i
        elif not e and start is not None:
            runs.append((start + P, i - start))  # (first tick t, length)
            start = None
    longest = max(runs, key=lambda r: r[1], default=(None, 0))
    long_runs = [r for r in runs if r[1] >= P]
    covered = np.zeros(n, dtype=bool)
    for t0, length in long_runs:
        covered[t0 - P : t0 + length] = True  # the repeated copy plus the repeats
    out = {
        "ticks": n,
        "sha_ok": True,
        "D_share_t_ge_256_equal_to_t_minus_256": round(float(eq.mean()), 4),
        "D_equal_ticks": int(eq.sum()),
        "D_longest_run_ticks": int(longest[1]),
        "D_longest_run_first_tick": None if longest[0] is None else int(longest[0]),
        "C_runs_ge_256": len(long_runs),
        "C_ticks_in_runs_ge_256_repeats_only": int(sum(r[1] for r in long_runs)),
        "C_ticks_in_runs_ge_256_with_first_copy": int(covered.sum()),
        "C_share_with_first_copy": round(float(covered.mean()), 4),
        "C_distinct_first_7160": int(len(np.unique(u[:HEAD], axis=0))),
        "distinct_all": int(len(np.unique(u, axis=0))),
    }
    print(json.dumps(out, indent=1))
    return 0


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    sys.exit(main(sys.argv[1]))
