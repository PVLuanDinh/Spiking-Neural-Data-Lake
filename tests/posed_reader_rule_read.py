"""Summarise a posed_reader_rule_run.py output dir (intents secs 3, 5, 8; reading pins A+B 09:49Z).

Usage: python tests/posed_reader_rule_read.py RUN_DIR OUT.json
"""

import collections
import json
import pathlib
import sys


def main(run_dir, out):
    rows = {p.stem: json.loads(p.read_text()) for p in sorted(pathlib.Path(run_dir).glob("*.json"))}
    by = collections.defaultdict(list)
    for name, r in rows.items():
        by[name.split("-")[0]].append((name, r))
    s = {"n_jobs": len(rows)}
    l1 = []
    for name, r in by["L1"]:
        l1.append(
            {
                "job": name,
                "verdict": r["verdict"],
                "reading_200": r["reading_200"],
                "min_lead_400": r["min_lead_400"],
                "first_all_right": r["first_all_right"],
                "first_floors": r["first_floors"],
                "min_pair_distance": r["cone"]["min_pair_distance"],
                "min_cross_label_pair_distance": r["cone"]["min_cross_label_pair_distance"],
                "cone": r["cone"]["kind"],
                # pin A: RR1 on a SOLVED-THIN seed is "retention of an unsolved state", never a pass
                "rr1": (
                    ("HELD" if r["rr1_held_record_400_eq_440"] else "MOVED")
                    if r["verdict"] == "SOLVED-HELD"
                    else "retention of an unsolved state (not a pass)"
                ),
                "steps_401_440": r["steps_401_440"],
                "faults": r["faults"],
            }
        )
    s["L1"] = l1
    s["L1_tally"] = collections.Counter(x["verdict"] for x in l1)
    s["L1_tally_at_200"] = collections.Counter(x["reading_200"]["tier_at_200"] for x in l1)
    arms_equal = {}
    for x in l1:
        seed = x["job"].split("-")[1]
        arms_equal.setdefault(seed, []).append(json.dumps(rows[x["job"]]["rows"], sort_keys=True))
    s["L1_arms_rows_identical"] = {k: len(set(v)) == 1 for k, v in arms_equal.items()}
    s["L2"] = [
        {
            "job": n,
            "verdict": r["verdict"],
            "bound": r["bound"],
            "max_1_100": r["max_1_100"],
            "max_101_200": r["max_101_200"],
            "excess_over_bound": max(
                h - lo - r["bound"] for h, lo in zip(r["max_101_200"], r["max_1_100"], strict=True)
            ),
            "cone": r["cone"]["kind"],
            "cone_why": r["cone"]["why"],
            "faults": r["faults"],
        }
        for n, r in by["L2"]
    ]
    s["L2_tally"] = collections.Counter(x["verdict"] for x in s["L2"])
    s["C1"] = {n: (r["verdict"], r["answers_200"]) for n, r in by["C1"]}
    s["L3"] = {
        n: {
            "verdict": r["verdict"],
            "min_margin_40": r.get("at_40", {}).get("min_margin"),
            "min_margin_80": r.get("at_80", {}).get("min_margin"),
            "repairs_41_80": r.get("repairs_41_80"),
            "floor_epoch": r.get("gg_first_at_floor_epoch"),
            "faults": r.get("faults"),
        }
        for n, r in by["L3"]
    }
    s["L3_tally"] = collections.Counter(v["verdict"] for v in s["L3"].values())
    rr2 = {n: r for n, r in by["RR2"]}
    s["RR2"] = {
        n: {
            k: r.get(k)
            for k in ("verdict", "p1_solved_at", "p1_right_x4_at", "p1_min_lead", "checks")
        }
        for n, r in rr2.items()
    }
    for brain in ("plain", "port"):
        counted = [r for n, r in rr2.items() if n.endswith(brain) and r["p1_solved_at"] is not None]
        s[f"RR2_{brain}_count"] = {
            "p1_reached_floor": len(counted),
            "of": sum(1 for n in rr2 if n.endswith(brain)),
            "held": sum(1 for r in counted if r["verdict"].startswith("held")),
            "loss": sum(1 for r in counted if r["verdict"].startswith("LOSS")),
        }
    s["RR3"] = {n: r["verdict"] for n, r in by["RR3"]}
    pathlib.Path(out).write_text(json.dumps(s, indent=1, sort_keys=True, default=str) + "\n")
    print(
        json.dumps(
            {
                k: v
                for k, v in s.items()
                if "tally" in k or "count" in k or k in ("C1", "RR3", "L1_arms_rows_identical")
            },
            indent=1,
            default=str,
        )
    )


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
