"""The ONE read of the unit-source re-cut (INTENTS g3-unit-source-recut-INTENTS-1207.md, r1 sec 9 +
9.8-9.14). Run once, after all 24 jobs:

    python tests/unit_source_recut_read.py OUTDIR

1. Resume check (9.6 Q2): every job has its result json; each result's checkpoint certificates,
   draw outcomes and night outcomes equal its fsynced rows; VOID-RESUME / INVALID files are listed.
2. Precondition (9.2): a seed counts only if its first checkpoint licensed CAPACITY (any CAPACITY
   kind, 14/14 re-tests on that side) on every arm; excluded seeds are reported, never replaced;
   the bar is ceil(6/8 x n) with n >= 7, else UNREAD.
3. MET (9.1 + 9.12.2): GROWTH counted solves >= bar; the paired sign rule on counted_solve vs SHAM
   and vs BARE (>= 6 discordant pairs favouring GROWTH and none against). Two outcomes stay distinct
   (A1): fewer than 6 discordant pairs = INCONCLUSIVE; 6 or more with any pair against GROWTH = NOT
   SHOWN for that comparison, never INCONCLUSIVE. SHAM <= 2/8 for the comparative claim counts
   counted_solve, raw SHAM installs reported beside it (A2); the bound is floor(2/8 x n), so at
   n = 7 it is 1 (B1). No fault on any run.
5. Guard label (B2): "fixture plants by live identity" = the solved set's ii.xor answers are planted
   on its live learner (and reach c1d as a part answer), so GUARD_OTHERS proves byte-equality of
   ii.xor's and c1d's held_out against PLANTED answers; ii.twin's is a learned (RSTDP_D) answer.
4. Per arm: counted solves, raw installs, cone-moved installs, learned-only solves, install nights,
   harm (admits - k*, k* = 1), install seconds; A's headline row (seeds solved through a cone-moved
   install); BARE's cone-moved rate beside the GROWTH count when above zero.
"""

import json
import math
import pathlib
import sys

SEEDS = tuple(range(50190, 50198))
ARMS = ("GROWTH", "SHAM", "BARE")
KSTAR = 1
GUARD_LABEL = (
    "fixture plants by live identity: the solved set's ii.xor answers are planted on its live "
    "learner and reach c1d as a part answer, so GUARD_OTHERS proves byte-equality of ii.xor's "
    "and c1d's held_out against planted answers; ii.twin's is a learned answer"
)
CAPACITY = ("CAPACITY_IN_CONE", "CAPACITY_IN_BAND", "CAPACITY_AT_RESOLUTION")


def _rows(out, seed, arm):
    path = out / f"{seed}-{arm}.rows.jsonl"
    return [json.loads(x) for x in path.read_text().splitlines() if x.strip()]


def resume_check(out, seed, arm, r):
    """Problems found comparing the result with its rows ([] = consistent)."""
    rows = {x["step"]: x for x in _rows(out, seed, arm)}
    bad = []
    for cp in r.get("checkpoints", []):
        row = rows.get(f"cert:{cp['epoch']}")
        want = {k: v for k, v in (row or {}).get("result", {}).items() if k != "keys"}
        if row is None or want != cp["certificate"]:
            bad.append(f"cert:{cp['epoch']}")
    for c in [*r.get("checkpoints", []), *r.get("nights", [])]:
        for o in c.get("offers", []):
            row = rows.get(f"draw:{o['ordinal']}")
            if row is None or row["applied"] != o["outcome"]:
                bad.append(f"draw:{o['ordinal']}")
    for n in r.get("nights", []):
        row = rows.get(f"night:{n['night']}")
        if row is None or row["applied"] != n["outcome"]:
            bad.append(f"night:{n['night']}")
    return bad


def first_licensed(r):
    cps = r.get("checkpoints", [])
    if not cps:
        return False
    c = cps[0]["certificate"]
    split = c.get("split") or {}
    return c.get("kind") in CAPACITY and sum(split.values()) == 14 and set(split) <= set(CAPACITY)


def _sign(pairs):
    favour = sum(1 for g, x in pairs if g and not x)
    against = sum(1 for g, x in pairs if x and not g)
    if favour + against < 6:
        return "INCONCLUSIVE", favour, against
    return ("GROWTH BEATS" if favour >= 6 and against == 0 else "NOT SHOWN"), favour, against


def read(out):
    out = pathlib.Path(out)
    res, missing, inconsistent = {}, [], {}
    for s in SEEDS:
        for a in ARMS:
            p = out / f"{s}-{a}.json"
            if not p.exists():
                missing.append(f"{s}-{a}")
                continue
            r = json.loads(p.read_text())
            res[s, a] = r
            bad = resume_check(out, s, a, r)
            if bad:
                inconsistent[f"{s}-{a}"] = bad
    voids = sorted(p.name for p in out.glob("*.VOID-RESUME.json"))
    invalid = sorted(p.name for p in out.glob("*.INVALID.json"))
    report = {
        "missing": missing,
        "inconsistent": inconsistent,
        "void_resume": voids,
        "invalid": invalid,
    }
    if missing or inconsistent:
        report["reading"] = "NOT READ: resume check failed"
        return report
    faults = {f"{s}-{a}": r["faults"] for (s, a), r in res.items() if r.get("faults")}
    voided = sorted(f"{s}-{a}" for (s, a), r in res.items() if r.get("void"))
    excluded = sorted(s for s in SEEDS if not all(first_licensed(res[s, a]) for a in ARMS))
    counted = [s for s in SEEDS if s not in excluded]
    n = len(counted)
    per_arm = {}
    for a in ARMS:
        rs = [res[s, a] for s in counted]
        per_arm[a] = {
            "counted_solve": sum(r["counted_solve"] for r in rs),
            "raw_installs": sum(r["install_night"] != "none" for r in rs),
            "cone_moved_installs": sum(bool(r["cone_moved_by_teaching"]) for r in rs),
            "learned_only": sum(r["provenance"] == "LEARNED" for r in rs),
            "per_seed": {
                s: {
                    "tier": res[s, a]["tier"],
                    "counted": res[s, a]["counted_solve"],
                    "provenance": res[s, a]["provenance"],
                    "install_night": res[s, a]["install_night"],
                    "cone_moved": res[s, a]["cone_moved_by_teaching"],
                    "admits": res[s, a]["loop"]["admitted"],
                    "harm_admits_minus_kstar": res[s, a]["loop"]["admitted"] - KSTAR,
                    "draws": res[s, a]["loop"]["draws"],
                    "night_stop": res[s, a]["night_stop"],
                    "install_seconds": [
                        x.get("seconds") for x in res[s, a]["nights"] if x["outcome"] == "installed"
                    ],
                    "ablation": (res[s, a].get("ablation") or {}).get("kind"),
                }
                for s in counted
            },
        }
    report.update(
        {
            "faults": faults,
            "voided_runs": voided,
            "excluded_seeds": excluded,
            "counted_seeds": n,
            "per_arm": per_arm,
        }
    )
    report["headline_cone_moved_solves"] = {
        a: sum(
            1
            for s in counted
            if res[s, a]["tier"] == "SOLVED-HELD" and res[s, a]["cone_moved_by_teaching"]
        )
        for a in ARMS
    }
    if n < 7:
        report["reading"] = f"UNREAD: {n} seeds met the precondition (needs >= 7)"
        return report
    bar = math.ceil(6 / 8 * n)
    g = {s: res[s, "GROWTH"]["counted_solve"] for s in counted}
    vs = {a: _sign([(g[s], res[s, a]["counted_solve"]) for s in counted]) for a in ("SHAM", "BARE")}
    sham_ok = per_arm["SHAM"]["counted_solve"] <= math.floor(2 / 8 * n)
    met = (
        per_arm["GROWTH"]["counted_solve"] >= bar
        and all(v[0] == "GROWTH BEATS" for v in vs.values())
        and not faults
        and not voided
    )
    report.update(
        {
            "bar": bar,
            "paired": {
                a: {"verdict": v[0], "favour": v[1], "against": v[2]} for a, v in vs.items()
            },
            "sham_bound": math.floor(2 / 8 * n),
            "sham_counted_solves": per_arm["SHAM"]["counted_solve"],
            "sham_raw_installs": per_arm["SHAM"]["raw_installs"],
            "sham_at_most_2_of_8": sham_ok,
            "reading": "MET"
            if met
            else (
                "INCONCLUSIVE"
                if any(v[0] == "INCONCLUSIVE" for v in vs.values())
                and per_arm["GROWTH"]["counted_solve"] >= bar
                and not faults
                else "NOT MET"
            ),
            "comparative_claim": bool(met and sham_ok),
            "bare_cone_moved_rate": per_arm["BARE"]["cone_moved_installs"] / n,
            "guard_label": GUARD_LABEL,
        }
    )
    return report


if __name__ == "__main__":
    print(json.dumps(read(sys.argv[1]), indent=1, default=str))
