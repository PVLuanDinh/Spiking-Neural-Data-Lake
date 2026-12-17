"""G10 alpha READER MARGIN + held-after-continued-teaching run driver (INTENTS specs/022-unified-
brain-arc/evidence/g10-alpha-reader-margin-INTENTS-1207.md r0 fc393871; seed claim sec 6 a0748a88;
build 52dbc85e). The feed-path fixture; three reader arms on the same seeds; reads at 40 and 80.
Read once: refuses if OUT exists. 4-process pool (spawn); every run its own throwaway home.

Usage (cloud scratch only, never a live home):
    SNDL_R2_CHILD_DEADLINE_NS=... PYTHONPATH=src:tests \\
        python tests/alpha_reader_margin.py OUT.json
"""

import json
import multiprocessing
import pathlib
import random
import sys
import zlib

import alpha_learnability as base
import alpha_path_learnability as apl

SEEDS = tuple(range(50142, 50150))  # intents sec 6: 8, read once, then spent
ARMS = {"iii": 0.2029078, "ii": 0.016, "1a": None}  # sec 1: m_r per arm (None = label_1a)
E1, E2 = 40, 80
FEW = 4  # sec 2: at most 4 repairs in epochs 41-80
TIERS = (
    "PATH SHOWN-HELD",
    "PATH SHOWN, KEPT BY REPAIR",
    "PATH SHOWN, NOT HELD",
    "PATH SHOWN, FLOOR NOT REACHED",
    "UNIT LEARNABLE, PATH NOT SHOWN",
    "NOT SHOWN",
)


def q_factory(labels, seed, start, arm):
    f = base.q_factory(labels, seed, start)
    f["units"][0]["out"] = [1.0 if k == "GOAL" else 0.0 for k in labels]  # planted should-fire
    if ARMS[arm] is None:
        return {**f, "reader_teach": "label_1a"}
    return {**f, "reader_teach": "label_1a_margin", "m_r": ARMS[arm]}


apl.q_factory = q_factory


def _lead(drives, labels, want):
    i = labels.index(want)
    return drives[i] - max(v for k, v in enumerate(drives) if k != i)


def one_run(args):
    seed, start_name, arm = args
    from snn_data_lake.growth.grown_code import label_band
    from snn_data_lake.readout.posed_problem import (
        COMPOSITE_CREDIT,
        TRACE_PER_EVENT,
        composite_polytope_misses,
    )

    m_r = ARMS[arm]

    def body(make, log):
        home = make(seed, start_name, arm)
        f, labels = home.q.factory, list(home.labels)
        checks = {
            "credit": f.get("credit") == COMPOSITE_CREDIT,
            "trace": f.get("trace") == TRACE_PER_EVENT,
            "reader_teach": f.get("reader_teach")
            == ("label_1a" if m_r is None else "label_1a_margin"),
            "m_r": f.get("m_r") == m_r,
            "no_answer": "answer" not in f,
        }
        if not all(checks.values()):
            return {"fault": "marker", "checks": checks}
        parts0 = [home.brain._g9_actors[p].held_digest() for p in base.PARTS]
        rows = home.q.port.rows
        idx = {r["source"]: k for k, r in enumerate(rows)}
        p0, p1 = base.PARTS
        x_keys = [f"{p0}:GOAL", f"{p1}:GOAL", f"{p0}:GREET", f"{p1}:GREET"]
        other = [k for s, k in idx.items() if s not in x_keys]
        others_moved, steps, gg, snaps = False, [], [], {}

        def read_all():
            n = len(log)
            reads = [
                {"a": a, "b": b, "want": base.and_label(a, b), "got": home.read(a, b)}
                for a, b in base.COMBOS
            ]
            evs = log[n:]
            w = home.q.port.weights
            x = [w[idx[s]] for s in x_keys]
            return {
                "reads": reads,
                "margins": [
                    _lead(ev["reader_drives"], labels, r["want"])
                    for ev, r in zip(evs, reads, strict=True)
                ],
                "peaks": [ev["peak"] for ev in evs],
                "x": x,
                "parts": [home.brain._g9_actors[p].held_digest() for p in base.PARTS] == parts0,
            }

        for epoch in range(E2):
            order = random.Random(zlib.crc32(f"{seed}:alpha-order:{epoch}".encode())).sample(
                base.COMBOS, len(base.COMBOS)
            )
            n_steps = 0
            for a, b in order:
                home.teach(a, b)
                ev, want = log[-1], base.and_label(a, b)
                lead = _lead(ev["reader_drives"], labels, want)
                n_steps += lead <= 0.0 or (m_r is not None and lead < m_r)  # the gate's decision
                if (a, b) == ("GOAL", "GOAL"):
                    gg.append([epoch + 1, lead])
                others_moved |= any(home.q.port.weights[k] != 0.0 for k in other)
            steps.append(n_steps)
            if epoch + 1 in (E1, E2):
                snaps[epoch + 1] = read_all()
        return {
            "checks": checks,
            "guard": label_band(home.q.reader.learner),
            "others_moved": others_moved,
            "steps": steps,
            "gg": gg,
            "snaps": snaps,
        }

    r = apl._instrumented(body)
    if "fault" in r:
        return {"seed": seed, "start": start_name, "arm": arm, "verdict": "INSTRUMENT FAULT", **r}
    faults, out = [], {}
    if r["others_moved"]:
        faults.append("other keyed rows moved")
    for e, s in r["snaps"].items():
        misses = composite_polytope_misses(s["x"], m=0.031, exact=True, tol=1e-9)
        spikes = [
            (pk >= 1.031 - 1e-9) if (a, b) == ("GOAL", "GOAL") else (pk <= 0.969 + 1e-9)
            for (a, b), pk in zip(base.COMBOS, s["peaks"], strict=True)
        ]
        unit = not misses
        if unit != all(spikes):
            faults.append(f"polytope and spikes disagree at {e}")
        if not s["parts"]:
            faults.append(f"a part's held digest changed by {e}")
        right = all(x["got"] == x["want"] for x in s["reads"])
        floor = (
            all(m >= m_r for m in s["margins"])
            if m_r is not None
            else all(m > 0.0 for m in s["margins"])
        )
        mn = min(s["margins"])
        out[e] = {
            "unit": unit,
            "right_x4": right,
            "floor": floor,
            "min_margin": mn,
            "min_where": "GG" if s["margins"].index(mn) == 0 else "others",
            "margins": s["margins"],
            "reads": [x["got"] for x in s["reads"]],
            "x": s["x"],
        }
    repairs = sum(r["steps"][E1:])
    a40, a80 = out[E1], out[E2]
    if faults:
        verdict = "INSTRUMENT FAULT"
    elif not a40["unit"]:
        verdict = TIERS[5]
    elif not a40["right_x4"]:
        verdict = TIERS[4]
    elif not a40["floor"]:
        verdict = TIERS[3]
    elif not (a80["unit"] and a80["right_x4"] and a80["floor"]):
        verdict = TIERS[2]
    else:
        verdict = TIERS[0] if repairs <= FEW else TIERS[1]
    floor_epoch = next((e for e, m in r["gg"] if m >= (m_r if m_r is not None else 1e-300)), None)
    return {
        "seed": seed,
        "start": start_name,
        "arm": arm,
        "m_r": m_r,
        "verdict": verdict,
        "faults": faults,
        "at_40": a40,
        "at_80": a80,
        "repairs_41_80": repairs,
        "label_steps_per_epoch": r["steps"],
        "gg_lead_trajectory": r["gg"],
        "gg_first_at_floor_epoch": floor_epoch,
        "guard": r["guard"],
        "checks": r["checks"],
    }


def main(out):
    out = pathlib.Path(out)
    if out.exists():
        sys.exit("REFUSED: read once (OUT exists)")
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
                r.get("repairs_41_80"),
                r.get("at_40", {}).get("min_margin"),
                r.get("at_80", {}).get("min_margin"),
                flush=True,
            )
    per_arm = {}
    for arm in ARMS:
        vs = [r["verdict"] for r in runs if r["arm"] == arm]
        per_arm[arm] = (
            "STOPPED: INSTRUMENT FAULT" if "INSTRUMENT FAULT" in vs else max(vs, key=TIERS.index)
        )
    doc = {
        "intents": "r0 fc393871; seeds sec 6 a0748a88; build 52dbc85e",
        "per_arm": per_arm,
        "primary_arm": "iii",
        "runs": runs,
    }
    out.write_text(json.dumps(doc, indent=1, sort_keys=True) + "\n")
    print(json.dumps(per_arm))


if __name__ == "__main__":
    main(sys.argv[1])
