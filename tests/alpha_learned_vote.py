"""G10 alpha (c) LEARNED VOTE run driver (INTENTS specs/022-unified-brain-arc/evidence/
g10-alpha-learned-vote-INTENTS-1207.md r1 e97d5e02; seed claim sec 7 ed27709f; build 52dbc85e).
Out born 0 (out_v1, B1), Q's reader on label_1a_margin (m_r 0.2029078); arms plain (primary) and
1a. Reuses the path driver's instrumented home. Read once: refuses if OUT exists.

Usage (cloud scratch only, never a live home):
    SNDL_R2_CHILD_DEADLINE_NS=... PYTHONPATH=src:tests \\
        python tests/alpha_learned_vote.py OUT.json
"""

import json
import multiprocessing
import pathlib
import random
import sys
import zlib

import alpha_learnability as base
import alpha_path_learnability as apl

SEEDS = tuple(range(50150, 50158))  # intents sec 7: 8, read once, then spent
ARMS = ("plain", "1a")
M_R = 0.2029078
E_D = 10
TIERS = (
    "PATH SHOWN",
    "PATH SHOWN, FLOOR NOT REACHED",
    "UNIT LEARNABLE, PATH NOT SHOWN",
    "NOT SHOWN",
)
_real_qf = apl.q_factory


def q_factory(labels, seed, start, arm):
    return {**_real_qf(labels, seed, start, arm), "reader_teach": "label_1a_margin", "m_r": M_R}


apl.q_factory = q_factory


def _lead(drives, labels, want):
    i = labels.index(want)
    return drives[i] - max(v for k, v in enumerate(drives) if k != i)


def one_run(args):
    seed, start_name, arm = args
    from snn_data_lake.readout.posed_problem import (
        COMPOSITE_ANSWER,
        COMPOSITE_CREDIT,
        TRACE_PER_EVENT,
        canonical_out_w_max,
        composite_polytope_misses,
        out_role,
    )

    def role_poly(role):
        return {"GOAL": "AND", "GREET": "NOT_AND"}.get(role)

    def body(make, log):
        home = make(seed, start_name, arm)
        f, labels = home.q.factory, list(home.labels)
        checks = {
            "credit": f.get("credit") == COMPOSITE_CREDIT,
            "trace": f.get("trace") == TRACE_PER_EVENT,
            "answer": f.get("answer") == COMPOSITE_ANSWER,
            "m_out": f.get("m_out") == apl.M_OUT,
            "out_rule": f.get("out_rule") == arm,
            "out_w_max": f.get("out_w_max") == canonical_out_w_max(len(labels), seed),
            "reader_teach": f.get("reader_teach") == "label_1a_margin",
            "m_r": f.get("m_r") == M_R,
        }
        if not all(checks.values()):
            return {"fault": "marker", "checks": checks}
        parts0 = [home.brain._g9_actors[p].held_digest() for p in base.PARTS]
        rows = home.q.port.rows
        idx = {r["source"]: k for k, r in enumerate(rows)}
        p0, p1 = base.PARTS
        x_keys = [f"{p0}:GOAL", f"{p1}:GOAL", f"{p0}:GREET", f"{p1}:GREET"]
        other = [k for s, k in idx.items() if s not in x_keys]
        others_moved, traj, gg = False, [], []
        for epoch in range(base.EPOCHS):
            order = random.Random(zlib.crc32(f"{seed}:alpha-order:{epoch}".encode())).sample(
                base.COMBOS, len(base.COMBOS)
            )
            pre_right, steps = [], 0
            for a, b in order:
                home.teach(a, b)
                ev, want = log[-1], base.and_label(a, b)
                grown = ev["grown_calls"][0]["value"] if ev["grown_calls"] else [0.0] * len(labels)
                tot = [r + g for r, g in zip(ev["reader_drives"], grown, strict=True)]
                pre = labels[max(range(len(tot)), key=lambda k: tot[k])]
                pre_right.append(pre == want)
                lead = _lead(ev["reader_drives"], labels, want)
                steps += pre != want or lead < M_R
                if (a, b) == ("GOAL", "GOAL"):
                    gg.append([epoch + 1, lead])
                others_moved |= any(home.q.port.weights[k] != 0.0 for k in other)
            (u,) = home.q.units
            role_i = out_role(u.out, apl.M_OUT)
            role = None if role_i is None else labels[role_i]
            w = home.q.port.weights
            x = [w[idx[s]] for s in x_keys]
            traj.append(
                {
                    "epoch": epoch + 1,
                    "x": x,
                    "out": {k: v for k, v in zip(labels, u.out, strict=True) if v != 0.0},
                    "max_out": max(u.out),
                    "role": role,
                    "separated": role is not None
                    and not composite_polytope_misses(
                        x, m=0.031, exact=True, tol=1e-9, role=role_poly(role)
                    ),
                    "read_all_right_pre": all(pre_right),
                    "label_steps": steps,
                }
            )
        n = len(log)
        reads = [
            {"a": a, "b": b, "want": base.and_label(a, b), "got": home.read(a, b)}
            for a, b in base.COMBOS
        ]
        finals = log[n:]
        return {
            "checks": checks,
            "others_moved": others_moved,
            "traj": traj,
            "gg": gg,
            "reads": reads,
            "finals": finals,
            "log": log,
            "labels": labels,
            "parts_held": [home.brain._g9_actors[p].held_digest() for p in base.PARTS] == parts0,
            "out_end": list(home.q.units[0].out),
        }

    r = apl._instrumented(body)
    if "fault" in r:
        return {"seed": seed, "start": start_name, "arm": arm, "verdict": "INSTRUMENT FAULT", **r}
    labels, traj = r["labels"], r["traj"]
    faults = []
    if r["others_moved"]:
        faults.append("other keyed rows moved")
    if not r["parts_held"]:
        faults.append("a part's held digest changed")
    mism = apl.b_red(r["log"])
    if mism:
        faults.append(f"B red: {mism} grown terms differ")
    deadlock = traj[E_D - 1]["max_out"] <= 0.0
    role_i = out_role(r["out_end"], apl.M_OUT)
    role = None if role_i is None else labels[role_i]
    x_end = traj[-1]["x"]
    read_right = all(x["got"] == x["want"] for x in r["reads"])
    leads = [
        _lead(ev["reader_drives"], labels, x["want"])
        for ev, x in zip(r["finals"], r["reads"], strict=True)
    ]
    judged = {}
    if role_poly(role):
        fire = {("GOAL", "GOAL")} if role == "GOAL" else set(base.COMBOS) - {("GOAL", "GOAL")}
        misses = composite_polytope_misses(
            x_end, m=0.031, exact=True, tol=1e-9, role=role_poly(role)
        )
        spikes = [
            (ev["peak"] >= 1.031 - 1e-9) if (a, b) in fire else (ev["peak"] <= 0.969 + 1e-9)
            for (a, b), ev in zip(base.COMBOS, r["finals"], strict=True)
        ]
        if (not misses) != all(spikes):
            faults.append("polytope and spikes disagree")
        judged = {"polytope": role_poly(role), "inside": not misses, "spikes_right": all(spikes)}
    unit = bool(judged) and judged["inside"] and judged["spikes_right"]
    if start_name == "S-low":
        verdict = "DEADLOCK" if deadlock and role is None else "INSTRUMENT FAULT"
        if verdict != "DEADLOCK":
            faults.append("S-low not DEADLOCK")
    elif deadlock:
        verdict = "DEADLOCK"
    elif not unit:
        verdict = TIERS[3]
    elif not read_right:
        verdict = TIERS[2]
    else:
        verdict = TIERS[0] if all(v >= M_R for v in leads) else TIERS[1]
    if faults:
        verdict = "INSTRUMENT FAULT"
    ri = None if role is None else labels.index(role)
    first = lambda key: next((t["epoch"] for t in traj if t[key]), None)  # noqa: E731
    return {
        "seed": seed,
        "start": start_name,
        "arm": arm,
        "verdict": verdict,
        "faults": faults,
        "role": role,
        "read_without_role": read_right and role is None,
        "out_end": {k: v for k, v in zip(labels, r["out_end"], strict=True) if v != 0.0},
        "first_role_epoch": next((t["epoch"] for t in traj if t["role"]), None),
        "first_separated_epoch": first("separated"),
        "first_read_all_right_epoch": first("read_all_right_pre"),
        "first_positive_epoch": next((t["epoch"] for t in traj if t["max_out"] > 0), None),
        "x_end": x_end,
        "judged": judged,
        "reads": [x["got"] for x in r["reads"]],
        "answer_right_x4": read_right,
        "reader_leads_40": leads,
        "min_lead_40": min(leads),
        "out_term_vs_lead_40": None
        if ri is None
        else [
            {
                "a": a,
                "b": b,
                "out_term_role": ev["grown_calls"][-1]["value"][ri] if ev["grown_calls"] else 0.0,
                "reader_lead": ld,
            }
            for (a, b), ev, ld in zip(base.COMBOS, r["finals"], leads, strict=True)
        ],
        "label_steps_per_epoch": [t["label_steps"] for t in traj],
        "gg_lead_trajectory": r["gg"],
        "trajectory": traj,
        "b_red_terms_checked": sum(len(ev["grown_calls"]) for ev in r["log"]),
        "checks": r["checks"],
    }


def main(out):
    out = pathlib.Path(out)
    if out.exists():
        sys.exit("REFUSED: read once (OUT exists)")
    pre = apl.preflight(SEEDS[0])
    print("preflight", pre, flush=True)
    if not pre["ok"] or pre["b_red_mismatches"]:
        doc = {"overall": "STOPPED: INSTRUMENT FAULT (preflight)", "preflight": pre, "runs": []}
        out.write_text(json.dumps(doc, indent=1, sort_keys=True) + "\n")
        sys.exit(1)
    jobs = [(s, st, a) for s in SEEDS for st in base.STARTS for a in ARMS]
    runs = []
    with multiprocessing.get_context("spawn").Pool(4) as pool:
        for r in pool.imap(one_run, jobs):
            runs.append(r)
            print(
                r["seed"],
                r["start"],
                r["arm"],
                r["verdict"],
                r.get("role"),
                r.get("first_role_epoch"),
                r.get("first_separated_epoch"),
                r.get("first_read_all_right_epoch"),
                r.get("min_lead_40"),
                flush=True,
            )
    per_arm = {}
    for arm in ARMS:
        hs = [r for r in runs if r["arm"] == arm and r["start"] == "S-high"]
        per_arm[arm] = {
            "tiers": {v: sum(r["verdict"] == v for r in hs) for v in {r["verdict"] for r in hs}},
            "roles": {str(k): sum(r["role"] == k for r in hs) for k in {r["role"] for r in hs}},
            "read_without_role": sum(r["read_without_role"] for r in hs),
        }
    faults = any(r["verdict"] == "INSTRUMENT FAULT" for r in runs)
    doc = {
        "intents": "r1 e97d5e02; seeds sec 7 ed27709f; build 52dbc85e",
        "overall": "STOPPED: INSTRUMENT FAULT" if faults else "read per run (tiers per arm)",
        "per_arm": per_arm,
        "preflight": pre,
        "runs": runs,
    }
    out.write_text(json.dumps(doc, indent=1, sort_keys=True) + "\n")
    print(json.dumps(per_arm))


if __name__ == "__main__":
    main(sys.argv[1])
