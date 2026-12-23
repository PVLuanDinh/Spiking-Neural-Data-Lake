"""Rung 5a confirmatory reading (frozen before the block). Usage: read.py <dir with seed files>."""

import json
import sys
from pathlib import Path

from snn_data_lake.growth import feed_readout as fr

SEEDS = range(48400, 48443)
N = 43
#: frozen from the A1 re-run pilot's BASE arm (rerun-7c150a2a/reading.json), 10% of BASE's MC
MARGINS = {"rank1": 0.022427042924816665, "multi": 0.03481107064181281}

rows = []
for s in SEEDS:
    rows += [json.loads(x) for x in Path(sys.argv[1], f"{s}.jsonl").read_text().splitlines()]
hosts = [r for r in rows if "host" in r]
cells = [r for r in rows if "host" not in r]
if len({r["seed"] for r in hosts}) != N:
    raise SystemExit("REFUSED: not every block seed has a record")
out = {
    "n": N,
    "hosts_identical": all(h["host"] == hosts[0]["host"] for h in hosts),
    "host": hosts[0]["host"],
    "margins": MARGINS,
    "streams": {},
}


def paired(a, b, st, m=fr.POOL_M, ma="mc"):
    def pick(arm, mm):
        return {
            c["seed"]: c
            for c in cells
            if c["stream"] == st and c["arm"] == arm and not c.get("plant") and c.get("m") == mm
        }

    A, B = pick(a, 0 if a == "BASE" else m), pick(b, 0 if b == "BASE" else m)
    return [A[s][ma] - B[s]["mc"] for s in sorted(A) if s in B]


for st, margin in MARGINS.items():
    r = {}
    pre = fr.pool_h_reading(cells, st, margin, arm="ZERO_REC", measure="mc")
    r["precondition"] = {k: pre[k] for k in ("capacity_label", "mean", "lo", "hi", "mde")}
    r["plant_i_100"] = fr.pool_permute_reading(cells, st, margin, 1.0)["label"]
    h = fr.pool_h_reading(cells, st, margin)
    r["H"] = {
        k: h[k]
        for k in (
            "label",
            "capacity_label",
            "guard",
            "harm_from",
            "mean",
            "lo",
            "hi",
            "sd",
            "mde",
            "n",
        )
    }
    r["H_guard_breach_gains"] = [(g["seed"], g["gain"]) for g in h["guard_by_gain"] if g["breach"]]
    r["H_by_gain (report)"] = fr.pool_h_by_gain(cells, st, margin)
    r["C1 JOIN-ISOLATED"] = fr.pool_c1_reading(paired("JOIN", "ISOLATED", st), margin=margin)
    r["C2 JOIN-BASE (report)"] = fr._bounds(paired("JOIN", "BASE", st))
    r["C3 JOIN-BORN_LARGE (report)"] = fr._bounds(paired("JOIN", "BORN_LARGE", st))
    r["BORN_LARGE swing (report)"] = fr._bounds(paired("BORN_LARGE", "BASE", st))
    r["plants (report)"] = {
        **{
            f"mech {f}": fr.pool_h_reading(cells, st, margin, plant=("mech", f))["capacity_label"]
            for f in fr.PLANT_MECH
        },
        **{
            f"scale {x}": fr._bounds(
                [
                    v["T"]["mc_born"] - v["BASE"]["mc"]
                    for v in fr._pairs(cells, st, "JOIN", ("scale", x))
                ]
            )["mean"]
            for x in fr.PLANT_SCALE
        },
    }
    big = fr.POOL_REPORT_M
    r[f"m={big} (report)"] = {
        "JOIN mc_born - BASE": fr._bounds(paired("JOIN", "BASE", st, big, "mc_born")),
        "JOIN - ISOLATED": fr._bounds(paired("JOIN", "ISOLATED", st, big)),
    }
    r["gate"] = (
        "READ"
        if pre["capacity_label"] == "HARM" and r["plant_i_100"] == "HARM"
        else "NOT READ (precondition or plant (i) failed on the block)"
    )
    out["streams"][st] = r
print(json.dumps(out, indent=1, default=str))
