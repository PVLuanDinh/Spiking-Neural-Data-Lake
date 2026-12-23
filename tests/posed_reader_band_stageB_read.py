"""POSED-READER BAND stage B reading (design sec 12 INTENTS d2d287e9 + 12.2; seeds 50198-50205).
One read. Order: FAULT list first (any fault = no reading, back to A+B), then the outcomes.

Usage: python tests/posed_reader_band_stageB_read.py OUT_DIR > summary.json
"""

import json
import pathlib
import sys

SEEDS = tuple(range(50198, 50206))
ARMS = ("RSTDP_BRAIN", "RSTDP_D")
BAND = 4.0


def _maxw(rows):
    return max(max(r["max_abs"]) for r in rows)


def faults(j):
    f = []
    for k, r in sorted(j.items()):
        if r.get("verdict") == "INSTRUMENT FAULT":
            f.append(f"{k}: {r.get('error')}")
            continue
        f += [f"{k}: {x}" for x in r.get("faults") or []]
        if k.startswith("L2"):
            t = r["tail"]
            if _maxw(r["rows"]) > BAND or _maxw(t["tail_rows"]) > BAND:
                f.append(f"{k}: max |w| above the band")
            if not (t["tail_rows"][-1].get("clipped") or 0) > 0:
                f.append(f"{k}: no clipping")
            if not t["cap_named"] or t["teaches_at_cap"] != 1600:
                f.append(f"{k}: cap refusal {t['refusal']!r} at {t['teaches_at_cap']}")
            if t["unsolved_at_teach_cap"] != {"teaches": 1600, "teach_cap": 1600}:
                f.append(f"{k}: report row {t['unsolved_at_teach_cap']}")
            ro = t["reopen"]
            if ro["returncode"] or not ro["boot_lines"] or (ro["reopen"] or {}).get("fault"):
                f.append(f"{k}: reopen {ro}")
            elif (ro["reopen"] or {}).get("at_cap", {}).get("ii.xor") != {
                "teaches": 1600,
                "teach_cap": 1600,
            }:
                f.append(f"{k}: reopen report row {ro['reopen']}")
        if k.startswith("L1"):
            t = r["tail"]
            if t["teaches_at_400"] != 1600:
                f.append(f"{k}: teaches at 400 = {t['teaches_at_400']}")
            if t["solved_branch"]:
                if not t["freeze_named"]:
                    f.append(f"{k}: freeze refusal {t['refusal']!r}")
                if not t["held_out_identical"] or t["held_out_check"] != "held":
                    f.append(f"{k}: held_out moved across the freeze tail")
            elif not t["cap_named"] or not t["unsolved_at_teach_cap"]:
                f.append(f"{k}: unsolved L1 cap refusal/report {t}")
    return f


def main(out):
    j = {p.stem: json.loads(p.read_text()) for p in sorted(pathlib.Path(out).glob("*.json"))}
    res = {"jobs": len(j), "expected": 88, "faults": faults(j)}
    if res["faults"] or len(j) != 88:
        res["verdict"] = "NO READING (fault or incomplete; back to A+B)"
        return res
    L1 = {k: r for k, r in j.items() if k.startswith("L1")}
    L2 = {k: r for k, r in j.items() if k.startswith("L2")}
    res["L1"] = {
        "label_counts": _count(r["label"] for r in L1.values()),
        "rstdp_d_solved_held_by_360": sum(
            j[f"L1-{s}-RSTDP_D"]["label"] == "SOLVED-HELD by 360" for s in SEEDS
        ),
        "first_floors": {k: r["first_floors"] for k, r in sorted(L1.items())},
        "max_abs": {k: _maxw(r["rows"]) for k, r in sorted(L1.items())},
        "clipped_end": {k: r["rows"][-1]["clipped"] for k, r in sorted(L1.items())},
        "arms_identical": all(
            json.dumps(j[f"L1-{s}-RSTDP_BRAIN"]["rows"]) == json.dumps(j[f"L1-{s}-RSTDP_D"]["rows"])
            for s in SEEDS
        ),
        "freeze_tails_clean": sum(r["tail"]["solved_branch"] for r in L1.values()),
    }
    res["L2"] = {
        "verdict_counts_at_200": _count(r["verdict"] for r in L2.values()),
        "growth_old_name_true": sum(r["growth_old_name"] for r in L2.values()),
        "max_abs_200": sorted({r["max_abs_200"] for r in L2.values()}),
        "max_sum_abs_200": max(max(r["rows"][-1]["sum_abs"]) for r in L2.values()),
        "ceiling_sum_abs": 1024.0,
        "saturated_share_200": {k: r["tail"]["saturated_share_200"] for k, r in sorted(L2.items())},
        "tail": {
            "saturated_share_400": {
                k: r["tail"]["saturated_share_400"] for k, r in sorted(L2.items())
            },
            "max_sum_abs_400": max(max(r["tail"]["tail_rows"][-1]["sum_abs"]) for r in L2.values()),
            "floors_in_tail": {
                k: r["tail"]["tail_floors_at"] for k, r in L2.items() if r["tail"]["tail_floors_at"]
            },
            "cap_tails_clean": len(L2),
        },
        "arms_identical": all(
            json.dumps(j[f"L2-{s}-RSTDP_BRAIN"]["rows"]) == json.dumps(j[f"L2-{s}-RSTDP_D"]["rows"])
            for s in SEEDS
        ),
    }
    res["L3"] = {
        "verdicts": _count(j[k]["verdict"] for k in j if k.startswith("L3")),
        "max_abs": max(
            max(x["max_abs"] for x in j[k]["band_rows"]) for k in j if k.startswith("L3")
        ),
        "clipped": max(j[k]["band_rows"][-1]["clipped"] for k in j if k.startswith("L3")),
    }
    for kind in ("C1", "RR2", "RR3"):
        res[kind] = _count(j[k]["verdict"].split(" (")[0] for k in j if k.startswith(kind))
    return res


def _count(xs):
    d = {}
    for x in xs:
        d[x] = d.get(x, 0) + 1
    return d


if __name__ == "__main__":
    print(json.dumps(main(sys.argv[1]), indent=1, default=str))
