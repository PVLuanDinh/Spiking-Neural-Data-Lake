"""Part P reader (WG-MEASURE-PREDATA-1205.md s3): picks w* and g* from wg_band.jsonl by the rule
fixed before data. Refuses duplicate rows, mixed hashes, a seed list other than SEEDS, failing reds.

Usage: python wg_read.py [wg_band.jsonl]
"""

import json
import statistics
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import d2_sweep as sw  # noqa: E402

SEEDS = ()  # filled from the board line before any run
IN_BAND_MIN = 6
CENTRE = 0.985


def pick(rows, lever, seeds):
    """-> (value, label, per-setting table). Label IN BAND, NEAR-BAND or NOT REACHED."""
    lo, hi = sw.BAND
    by = defaultdict(dict)
    for r in rows:
        if r["lever"] == lever or (r["lever"] == "w" and r["value"] == 0.25 and lever == "g"):
            by[r["value"]].setdefault(r["seed"], {})[r["kicks"]] = r
    table = {}
    for v, per in sorted(by.items()):
        ok = sum(
            1
            for s in seeds
            if all(
                lo <= per[s][k]["sigma"] <= hi and per[s][k]["pairs"] >= sw.PAIRS_FLOOR
                for k in ("A", "B")
            )
        )
        med = statistics.median(per[s]["A"]["sigma"] for s in seeds)
        table[v] = {"confirmed_in_band": ok, "median_A": med}
    best = max(table, key=lambda v: (table[v]["confirmed_in_band"], -v))
    if table[best]["confirmed_in_band"] >= IN_BAND_MIN:
        return best, "IN BAND", table
    if max(t["median_A"] for t in table.values()) < lo:
        return None, "NOT REACHED", table
    near = min(table, key=lambda v: (abs(table[v]["median_A"] - CENTRE), v))
    return near, "NEAR-BAND", table


def main(path):
    rows = [json.loads(x) for x in Path(path).read_text().splitlines() if x.strip()]
    keys = [(r["seed"], r["lever"], r["value"], r.get("kicks")) for r in rows]
    if len(keys) != len(set(keys)):
        raise SystemExit("REFUSED: duplicate rows")
    if len({json.dumps(r["hashes"], sort_keys=True) for r in rows}) != 1:
        raise SystemExit("REFUSED: rows carry more than one hash set")
    seeds = tuple(sorted({r["seed"] for r in rows}))
    if seeds != tuple(sorted(SEEDS)):
        raise SystemExit(f"REFUSED: seeds {seeds}, the rule needs {SEEDS}")
    lo, hi = sw.BAND
    for r in rows:
        if r["lever"] != "red":
            continue
        bad = r["pairs"] < sw.PAIRS_FLOOR or (
            r["sigma"] >= lo if r["value"] == sw.REDS[0] else r["sigma"] <= hi
        )
        if bad:
            raise SystemExit(f"VOID: red {r['value']} on seed {r['seed']} did not fire")
    for lever in ("w", "g"):
        v, label, table = pick(rows, lever, seeds)
        for val, t in table.items():
            n, med = t["confirmed_in_band"], t["median_A"]
            print(f"{lever}={val}: confirmed in band {n}/8, median A {med:.3f}")
        print(f"{lever}*: {v} ({label})")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).with_name("wg_band.jsonl")))
