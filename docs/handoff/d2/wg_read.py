"""Part P reader (WG-MEASURE-PREDATA-1205.md s3): picks w* and g* from wg_band.jsonl by the rule
fixed before data. Refuses duplicate rows, mixed hashes, a seed list other than SEEDS, failing reds.

Usage: python wg_read.py [wg_band/]   (reads the completed <seed>.jsonl files; a .part refuses)
"""

import json
import statistics
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import d2_sweep as sw  # noqa: E402

SEEDS = tuple(range(49073, 49081))  # board SEEDS.md line 101 (sha 8a6f41a675db), dev
IN_BAND_MIN = 6
TUNED_W, TUNED_G = 0.25, 4  # carried_state_campaign.TUNED (checked in main)
CENTRE = 0.985


def _check(ok, msg):
    """C (r1 low): a red that `python -O` cannot strip."""
    if not ok:
        raise RuntimeError(f"RED: {msg}")


def pick(rows, lever, seeds):
    """-> (value, label, per-setting table). Label IN BAND, NEAR-BAND or NOT REACHED."""
    lo, hi = sw.BAND
    by = defaultdict(dict)
    for r in rows:
        if r["lever"] == lever:
            by[r["value"]].setdefault(r["seed"], {})[r["kicks"]] = r
        elif lever == "g" and r["lever"] == "w" and r["value"] == TUNED_W:
            # D (r0): the TUNED point is g = TUNED_G on the g lever, never "g = 0.25"
            by[TUNED_G].setdefault(r["seed"], {})[r["kicks"]] = r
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


def selfcheck():
    """Red on a planted table: a TUNED winner on the g lever reads g* = 4, never 0.25."""
    rows = []
    for seed in range(8):
        for lever, val, sig in (("w", TUNED_W, 0.98), ("g", 8, 0.5), ("w", 0.5, 0.5)):
            for kicks in ("A", "B"):
                rows.append({"seed": seed, "lever": lever, "value": val, "kicks": kicks,
                             "sigma": sig, "pairs": 100})
    _check(pick(rows, "g", tuple(range(8)))[:2] == (TUNED_G, "IN BAND"), pick(rows, "g", range(8)))
    _check(pick(rows, "w", tuple(range(8)))[:2] == (TUNED_W, "IN BAND"), "planted w table")


def main(path):
    from snn_data_lake.instruments.carried_state_campaign import TUNED

    _check((TUNED["w"], TUNED["g"]) == (TUNED_W, TUNED_G), "TUNED moved")
    selfcheck()
    d = Path(path)
    crashed = sorted(p.name for p in d.glob("*.part"))
    if crashed:
        raise SystemExit(f"REFUSED: crashed attempts present: {crashed}")
    rows = []
    for f in sorted(d.glob("*.jsonl")):
        rows += [json.loads(x) for x in f.read_text().splitlines() if x.strip()]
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
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).with_name("wg_band")))
