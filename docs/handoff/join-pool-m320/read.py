"""Rung 5a m = 320 sized read, frozen reader (plan "m = 320 sized read, pre-data line r2" + cap
escalation). Usage: read.py <dir with seed files>."""

import json
import sys
from pathlib import Path

from snn_data_lake.growth import feed_readout as fr

BLOCK = range(48500, 48665)  # SEEDS.md line 86, 165 seeds, claimed 18:06Z
N = 165
M = fr.POOL_REPORT_M
#: P1 margins: frozen from the A1 re-run pilot's BASE arm (10% of the five-gain MC)
MEAN_MARGINS = {"rank1": 0.022427042924816665, "multi": 0.03481107064181281}
#: P2 margins: 10% of BASE's gain-1.0 MC on block 48400-48442 (no JOIN data used)
G1_MARGINS = {"rank1": 0.030959471330219375, "multi": 0.041701867007496916}

rows = []
for s in BLOCK:
    rows += [json.loads(x) for x in Path(sys.argv[1], f"{s}.jsonl").read_text().splitlines()]
hosts = [r for r in rows if "host" in r]
cells = [r for r in rows if "host" not in r]
if len({r["seed"] for r in hosts}) != N:
    raise SystemExit("REFUSED: not every block seed has a record")
out = {
    "n": N,
    "hosts_identical": all(h["host"] == hosts[0]["host"] for h in hosts),
    "host": hosts[0]["host"],
    "margins": {"P1": MEAN_MARGINS, "P2 gain 1.0": G1_MARGINS},
    "streams": {},
}
KEYS = ("label", "capacity_label", "guard", "harm_from", "mean", "lo", "hi", "sd", "mde", "n")


def paired(a, b, st, ma="mc"):
    def pick(arm):
        mm = 0 if arm in ("BASE", "ZERO_REC") else M
        return {
            c["seed"]: c
            for c in cells
            if c["stream"] == st and c["arm"] == arm and not c.get("plant") and c.get("m") == mm
        }

    A, B = pick(a), pick(b)
    return [A[s][ma] - B[s]["mc"] for s in sorted(A) if s in B]


def combine(p1, p2):
    labels = (p1, p2)
    if "HARM" in labels:
        return "HARM"
    if labels == ("NO-HARM", "NO-HARM"):
        return "NO-HARM"
    if "LOSS WITHIN MARGIN" in labels:
        return "LOSS WITHIN MARGIN"
    return "NOT SHOWN"


for st in MEAN_MARGINS:
    m1, m2 = MEAN_MARGINS[st], G1_MARGINS[st]
    r = {}
    pre1 = fr.pool_h_reading(cells, st, m1, arm="ZERO_REC", measure="mc", m=M)
    pre2 = fr.pool_h_reading(cells, st, m2, arm="ZERO_REC", measure="mc", m=M, gain=1.0)
    pl1 = fr.pool_permute_reading(cells, st, m1, 1.0, m=M)
    pl2 = fr.pool_permute_reading(cells, st, m2, 1.0, m=M, gain=1.0)
    r["gates"] = {
        "precondition mean": pre1["capacity_label"],
        "precondition gain 1": pre2["capacity_label"],
        "plant (i) 100% mean": pl1["label"],
        "plant (i) 100% gain 1": pl2["label"],
    }
    read = all(v == "HARM" for v in r["gates"].values())
    p1 = fr.pool_h_reading(cells, st, m1, m=M, guard_per_gain=True)
    p2 = fr.pool_h_reading(cells, st, m2, m=M, gain=1.0, guard_per_gain=True)
    r["P1 five-gain mean"] = {k: p1[k] for k in KEYS}
    r["P2 gain 1.0"] = {k: p2[k] for k in KEYS}
    r["guard breaches (seed, gain)"] = [
        (g["seed"], g["gain"]) for g in p1["guard_by_gain"] if g["breach"]
    ]
    r["H"] = combine(p1["label"], p2["label"]) if read else "NOT READ"
    rep = fr.pool_h_reading(cells, st, m2, m=fr.POOL_M, gain=1.0, guard_per_gain=True)
    r["replication m=32 gain 1.0" + (" (pre-registered)" if st == "rank1" else " (report)")] = {
        k: rep[k] for k in KEYS
    }
    r["C1 JOIN-ISOLATED m=320 (secondary)"] = fr.pool_c1_reading(
        paired("JOIN", "ISOLATED", st), margin=m1
    )
    r["H by gain (report)"] = fr.pool_h_by_gain(cells, st, m1, m=M)
    r["C2 JOIN-BASE (report)"] = fr._bounds(paired("JOIN", "BASE", st))
    r["C3 JOIN-BORN_LARGE (report)"] = fr._bounds(paired("JOIN", "BORN_LARGE", st))
    r["BORN_LARGE swing (report)"] = fr._bounds(paired("BORN_LARGE", "BASE", st))
    out["streams"][st] = r
print(json.dumps(out, indent=1, default=str))
