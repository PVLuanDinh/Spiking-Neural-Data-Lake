"""REPORT-ONLY per-seed identity table for oracle block 3 (route R3, ORACLE-ROUTE-R3-1216.md). Read
ONCE beside `oracle_block3_win32.py --read` on the same two JSON-lines files; it never decides.

IDENTITY BASIS = the attribution's: a seed is EQUAL when the oracle arm (ORACLE_PREVCAT) reads the
same accuracy on both sides (|d| <= 1e-6, as attrib3's "equal to main"). Any unequal seed voids the
identity claim (never the block's outcome) and opens a fourth-difference investigation; no re-run,
no pooling. STRICTER, report-only columns: per arm (ORACLE_PREVCAT, CAP1) the fields that differ
among unified, acc, pers, units, heldout_n, and abstentions like for like (main predates e50b20b9f,
so its all-tie rows are added from the driver's spy, as oracle_block2_rb6_read._dead does; `tied`
itself is not compared: main's cell has no such key); and the rb6 margin difference.

    python -P tests\\oracle_block3_identity.py m3.jsonl l3.jsonl
"""

import json
import sys

BLOCK = (54200, 54247)
ARMS = ("ORACLE_PREVCAT", "CAP1")
EXACT = ("unified", "acc", "pers", "units", "heldout_n")


def _load(p):
    with open(p) as f:
        return {r["seed"]: r for r in map(json.loads, filter(str.strip, f))}


def _none(c):
    return (c.get("abstentions") or 0) + (
        (c.get("tied_scores_last") or 0) if c.get("tied") is None else 0
    )


def table(main, land):
    out = []
    for s in range(BLOCK[0], BLOCK[1] + 1):
        m, lnd = main.get(s), land.get(s)
        if m is None or lnd is None:
            out.append((s, "MISSING", [], None))
            continue
        d = lnd["ORACLE_PREVCAT"]["acc"] - m["ORACLE_PREVCAT"]["acc"]
        diff = [f"{a}.{k}" for a in ARMS for k in EXACT if m[a].get(k) != lnd[a].get(k)]
        diff += [f"{a}.abstentions" for a in ARMS if _none(m[a]) != _none(lnd[a])]
        rb6 = lnd["rb6"]["margin"] - m["rb6"]["margin"]
        out.append((s, "EQUAL" if abs(d) <= 1e-6 else "UNEQUAL", diff, rb6))
    return out


def main(argv):
    rows = table(_load(argv[0]), _load(argv[1]))
    for s, verdict, diff, rb6 in rows:
        rb = "" if rb6 is None else f" rb6_d={rb6:+.4f}"
        print(f"{s} {verdict} differ=[{','.join(diff)}]{rb}")
    n = sum(v == "EQUAL" for _, v, _, _ in rows)
    strict = sum(v == "EQUAL" and not d for _, v, d, _ in rows)
    print(f"IDENTITY (report-only, oracle basis): {n}/{len(rows)} seeds equal")
    print(f"stricter (every compared field, report-only): {strict}/{len(rows)}")
    if n != len(rows):
        print("IDENTITY CLAIM VOID: a fourth difference exists; investigate, do not re-run")


if __name__ == "__main__":
    main(sys.argv[1:])
