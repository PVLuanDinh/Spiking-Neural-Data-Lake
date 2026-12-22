import json, sys
from pathlib import Path
import numpy as np
from snn_data_lake.growth import feed_readout as fr

seeds = range(48310, 48318)
cells, hosts = [], []
for s in seeds:
    for line in Path(f"/tmp/p5a2/{s}.jsonl").read_text().splitlines():
        r = json.loads(line)
        (hosts if "host" in r else cells).append(r)
out = {
    "hosts_identical": all(h["host"] == hosts[0]["host"] for h in hosts),
    "host": hosts[0]["host"],
}
# digest reproduction on the old pilot seeds at gain 1.0
old = [
    json.loads(l)
    for l in Path(
        "/home/claude/Spiking-Neural-Data-Lake/docs/handoff/join-pool-pilot/pilot-cc25185c.jsonl"
    )
    .read_text()
    .splitlines()
]
old = {
    (r["seed"], r["stream"], r["arm"]): r["digest"]
    for r in old
    if "digest" in r and not r.get("planted_harm")
}
new = {
    (c["seed"], c["stream"], c["arm"]): c["digest"]
    for c in cells
    if "digest" in c and not c.get("plant") and c["arm"] in fr.POOL_ARMS
}
both = [k for k in old if k in new]
out["digest_reproduced"] = f"{sum(old[k] == new[k] for k in both)}/{len(both)}"
out["digest_mismatch"] = [k for k in both if old[k] != new[k]]
streams = {}
sd_h, sd_c1, margins = {}, {}, {}


def pd(a, b, ma="mc", mb="mc", st=None):
    A = {
        c["seed"]: c
        for c in cells
        if c.get("stream") == st and c["arm"] == a and not c.get("plant")
    }
    B = {
        c["seed"]: c
        for c in cells
        if c.get("stream") == st and c["arm"] == b and not c.get("plant")
    }
    return [A[s][ma] - B[s][mb] for s in sorted(A) if s in B]


for st in ("rank1", "multi", "wake"):
    base = [
        c["mc"]
        for c in cells
        if c.get("stream") == st and c["arm"] == "BASE" and not c.get("plant")
    ]
    if len(base) < 2:
        streams[st] = {"note": "fewer than 2 seeds"}
        continue
    m, frac = fr.pool_margin(base, st)
    r = {"base_mc_mean": float(np.mean(base)), "margin": m, "margin_frac_of_base": frac}
    pre = fr.pool_h_reading(cells, st, m, arm="ZERO_REC", measure="mc")
    raw = [c["mc"] for c in cells if c.get("stream") == st and c["arm"] == "RAW_INPUT"]
    zr = [c["mc"] for c in cells if c.get("stream") == st and c["arm"] == "ZERO_REC"]
    r["precondition"] = {k: pre[k] for k in ("capacity_label", "mean", "lo", "hi", "mde")} | {
        "zero_rec_mc": float(np.mean(zr)),
        "raw_input_mc": float(np.mean(raw)),
    }
    r["plant_i"] = {
        f: {
            k: v
            for k, v in fr.pool_permute_reading(cells, st, m, f).items()
            if k in ("label", "mean", "hi")
        }
        for f in fr.PLANT_PERMUTE
    }
    r["plant_ii"] = {}
    for f in fr.PLANT_MECH:
        x = fr.pool_h_reading(cells, st, m, plant=("mech", f))
        r["plant_ii"][f] = {k: x[k] for k in ("capacity_label", "guard", "harm_from", "mean", "hi")}
    r["plant_iii"] = {}
    for f in fr.PLANT_SCALE:
        x = fr.pool_h_reading(cells, st, m, plant=("scale", f))
        r["plant_iii"][f] = {
            k: x[k] for k in ("label", "capacity_label", "guard", "mean", "lo", "hi")
        }
    h = fr.pool_h_reading(cells, st, m)
    r["H"] = {
        k: h[k]
        for k in ("label", "capacity_label", "guard", "harm_from", "mean", "lo", "hi", "sd", "mde")
    }
    r["H_guard_breach_gains"] = [(g["seed"], g["gain"]) for g in h["guard_by_gain"] if g["breach"]]
    ok = (
        pre["capacity_label"] == "HARM"
        and r["plant_i"][1.0]["label"] == "HARM"
        and r["plant_ii"][1.0]["capacity_label"] == "HARM"
    )
    r["read_for_H"] = "READ" if ok else "NOT READ"
    c1 = pd("JOIN", "ISOLATED", st=st)
    r["C1"] = fr.pool_c1_reading(c1, margin=m)
    r["C2_join_minus_base"] = fr._bounds(pd("JOIN", "BASE", st=st))
    r["C3_join_minus_born_large"] = fr._bounds(pd("JOIN", "BORN_LARGE", st=st))
    r["born_large_swing"] = fr._bounds(pd("BORN_LARGE", "BASE", st=st))
    streams[st] = r
    if ok:
        sd_h[st], sd_c1[st], margins[st] = h["sd"], float(np.std(c1, ddof=1)), m
out["streams"] = streams
out["sizing"] = (
    fr.pool_sizing(sd_h, sd_c1, margins, 8)
    if sd_h
    else {"rung": "INCONCLUSIVE", "note": "no stream READ"}
)
print(json.dumps(out, indent=1, default=str))
