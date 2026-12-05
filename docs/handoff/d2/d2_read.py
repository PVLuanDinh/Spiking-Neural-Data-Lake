"""D2 re-probe reader: applies the pre-data decision table (D2-REPROBE-PREDATA-1205.md r1, s3) to
d2_sweep.jsonl. Committed before any sweep seed (D, r1).

Refuses: a duplicate (seed, mask, kicks) row; rows whose script/pool hashes differ from each other
or from the tree now; a seed list other than SEEDS (board line 96).

Usage: python d2_read.py [path/to/d2_sweep.jsonl]
"""

import json
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import d2_sweep as sw  # noqa: E402

N_SEEDS = 8
SEEDS = tuple(range(48713, 48721))  # board line 96 (D, r1 fold)
REACH_MIN = 6


def seed_class(rows):
    """One seed's rows -> (class, note). Classes: VOID, REACH, CROSS, BELOW, NOT READ, OTHER."""
    lo, hi = sw.BAND
    a = {r["mask"]: r for r in rows if r["kicks"] == "A"}
    b = {r["mask"]: r for r in rows if r["kicks"] == "B"}
    sub, sup = a.get(sw.REDS[0]), a.get(sw.REDS[1])
    if not sub or not sup:
        return "VOID", "a red is missing"
    if sup["pairs"] < sw.PAIRS_FLOOR or sup["sigma"] <= hi:
        return "VOID", f"supercritical red did not fire ({sup['sigma']:.3f}, {sup['pairs']} pairs)"
    if sub["pairs"] < sw.PAIRS_FLOOR or sub["sigma"] >= lo:
        return "VOID", f"subcritical red did not fire ({sub['sigma']:.3f}, {sub['pairs']} pairs)"
    cand = {n: r for n, r in a.items() if n not in sw.REDS}
    if "climb(best)" not in cand or "climb(best)" not in b:
        return "VOID", "the hill-climb's rows are missing"
    confirmed = [
        n
        for n, r in b.items()
        if lo <= cand[n]["sigma"] <= hi
        and lo <= r["sigma"] <= hi
        and min(cand[n]["pairs"], r["pairs"]) >= sw.PAIRS_FLOOR
    ]
    if confirmed:
        return "REACH", f"in band on A and again on B: {confirmed}"
    # D (r1 fold): only candidates with >= PAIRS_FLOOR pairs can define CROSS
    sig = [r["sigma"] for r in cand.values() if r["pairs"] >= sw.PAIRS_FLOOR]
    if sig and not any(lo <= s <= hi for s in sig) and max(sig) > hi and min(sig) < lo:
        return "CROSS", f"above {hi} and below {lo}, none in band"
    thin = [n for n, r in cand.items() if r["pairs"] < sw.PAIRS_FLOOR]
    if thin:
        return "NOT READ", f"{len(thin)} candidates under {sw.PAIRS_FLOOR} pairs: {thin[:4]}"
    top = max(cand.values(), key=lambda r: r["ub"])
    if top["ub"] < lo:
        return "BELOW", f"largest upper bound {top['ub']:.3f} ({top['mask']})"
    return "OTHER", f"largest upper bound {top['ub']:.3f} ({top['mask']}), not confirmed in band"


def verdict(classes):
    """Per-seed classes -> the overall label (s3 table, applied in this order)."""
    vals = list(classes.values())
    if "VOID" in vals:
        return "VOID"
    if sum(v == "REACH" for v in vals) >= REACH_MIN:
        return "REACHES"
    if all(v == "BELOW" for v in vals):
        return "NULL (not reached at 256 units)"
    if "CROSS" in vals:
        return "CROSSES BAND (returns to C+D)"
    return "INCONCLUSIVE"


def main(path):
    rows = [json.loads(line) for line in Path(path).read_text().splitlines() if line.strip()]
    keys = [(r["seed"], r["mask"], r["kicks"]) for r in rows]
    dup = {k for k in keys if keys.count(k) > 1}
    if dup:
        raise SystemExit(f"REFUSED: duplicate rows {sorted(dup)[:4]}")
    hashes = {json.dumps(r["hashes"], sort_keys=True) for r in rows}
    now = json.dumps(sw._hashes(), sort_keys=True)
    if hashes != {now}:
        raise SystemExit(f"REFUSED: row hashes {sorted(hashes)} differ from the tree {now}")
    by_seed = defaultdict(list)
    for r in rows:
        by_seed[r["seed"]].append(r)
    if len(by_seed) != N_SEEDS or tuple(sorted(by_seed)) != SEEDS:
        raise SystemExit(f"REFUSED: seeds {sorted(by_seed)}, the table needs {SEEDS}")
    classes = {}
    for seed in sorted(by_seed):
        c, note = seed_class(by_seed[seed])
        classes[seed] = c
        print(f"seed {seed}: {c}  {note}")
    print("VERDICT:", verdict(classes))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else sw.OUT))
