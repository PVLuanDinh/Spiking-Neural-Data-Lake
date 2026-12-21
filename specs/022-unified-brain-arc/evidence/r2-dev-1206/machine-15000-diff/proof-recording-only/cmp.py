"""Rows of one spent cloud seed: new tree (a92ccd42 + instrument blob) vs the counted-era rows.
Byte-equal after removing ONLY the new fields (each arm's `perception`); the job stamp fields
(seconds, instrument_blob, tree) differ by construction and are listed, not compared."""

import json
import sys

old = {(r["seed"], r["head"]): r for r in map(json.loads, open(sys.argv[1]))}
new = {(r["seed"], r["head"]): r for r in map(json.loads, open(sys.argv[2]))}
STAMP = {"seconds", "instrument_blob", "tree"}
out = {}
for key, n in sorted(new.items()):
    o = old[key]
    arms_n = {
        role: {k: v for k, v in a.items() if k != "perception"} for role, a in n["arms"].items()
    }
    with_per = sum("perception" in a for a in n["arms"].values())
    diff = [
        r
        for r in sorted(set(o["arms"]) | set(arms_n))
        if json.dumps(o["arms"].get(r), sort_keys=True) != json.dumps(arms_n.get(r), sort_keys=True)
    ]
    rest = sorted(k for k in set(o) | set(n) if k not in STAMP | {"arms"} and o.get(k) != n.get(k))
    tiers = sorted({json.dumps(a.get("perception"), sort_keys=True) for a in n["arms"].values()})
    out[f"{key[0]}-{key[1]}"] = {
        "arms": len(arms_n),
        "arms_with_perception": with_per,
        "arms_differing_apart_from_perception": diff,
        "other_fields_differing": rest,
        "perception_records": [json.loads(t) for t in tiers],
        "stamp_old": {k: o.get(k) for k in STAMP},
        "stamp_new": {k: n.get(k) for k in STAMP},
    }
print(json.dumps(out, indent=1))
