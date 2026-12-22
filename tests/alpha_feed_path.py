"""G10 alpha FEED-PATH run driver (INTENTS specs/022-unified-brain-arc/evidence/
g10-alpha-feed-path-INTENTS-1207.md r0 4d52bd76; seed claim sec 7 dc2dd308; build d7bb5efc).
The row (b) re-run fixture with the should-fire planted, no out_v1 marker, and Q's reader taught
by error-gated label teaching (`reader_teach: label_1a`). Reuses the path driver's instrumented
home. Read once: refuses if OUT exists. 4-process pool (spawn); every run its own throwaway home.

Usage (cloud scratch only, never a live home):
    SNDL_R2_CHILD_DEADLINE_NS=... PYTHONPATH=src:tests \\
        python tests/alpha_feed_path.py OUT.json
"""

import json
import multiprocessing
import pathlib
import random
import sys
import zlib

import alpha_learnability as base
import alpha_path_learnability as apl

SEEDS = tuple(range(50134, 50142))  # intents sec 7: 8, read once, then spent
TIER = ("PATH SHOWN", "UNIT LEARNABLE, PATH NOT SHOWN", "NOT SHOWN")
LABELS = (
    "WITH error-gated label teaching on Q's reader",
    "should-fire planted (out not on the posed read path)",
    "parts presented in this process",
)


def q_factory(labels, seed, start, _arm):
    from snn_data_lake.readout.posed_problem import READER_TEACH

    f = base.q_factory(labels, seed, start)
    f["units"][0]["out"] = [1.0 if k == "GOAL" else 0.0 for k in labels]  # sec 1: planted
    return {**f, "reader_teach": READER_TEACH}


apl.q_factory = q_factory  # Home binds through the module-level factory


def _margin(drives, labels, want):
    i = labels.index(want)
    return drives[i] - max(v for k, v in enumerate(drives) if k != i)


def one_run(args):
    seed, start_name = args
    from snn_data_lake.growth.grown_code import label_band
    from snn_data_lake.readout.posed_problem import (
        COMPOSITE_CREDIT,
        READER_TEACH,
        TRACE_PER_EVENT,
        composite_polytope_margin,
        composite_polytope_misses,
    )

    def body(make, log):
        home = make(seed, start_name, None)
        f, labels = home.q.factory, list(home.labels)
        checks = {
            "credit": f.get("credit") == COMPOSITE_CREDIT,
            "trace": f.get("trace") == TRACE_PER_EVENT,
            "reader_teach": f.get("reader_teach") == READER_TEACH,
            "no_answer": "answer" not in f,
        }
        if not all(checks.values()):
            return {"fault": "marker", "checks": checks}
        band = label_band(home.q.reader.learner)
        parts_before = [home.brain._g9_actors[p].held_digest() for p in base.PARTS]
        rows = home.q.port.rows
        idx = {r["source"]: k for k, r in enumerate(rows)}
        p0, p1 = base.PARTS
        x_keys = [f"{p0}:GOAL", f"{p1}:GOAL", f"{p0}:GREET", f"{p1}:GREET"]
        other = [k for s, k in idx.items() if s not in x_keys]

        def x_now():
            w = home.q.port.weights
            return [w[idx[s]] for s in x_keys], [w[k] for k in other]

        trajectory, others_moved, gg = [], False, []
        for epoch in range(base.EPOCHS):
            order = random.Random(zlib.crc32(f"{seed}:alpha-order:{epoch}".encode())).sample(
                base.COMBOS, len(base.COMBOS)
            )
            wrong = 0
            for a, b in order:
                home.teach(a, b)
                ev = log[-1]
                want = base.and_label(a, b)
                rd = ev["reader_drives"]  # pre-teach; no out term on this read (no answer marker)
                wrong += labels[max(range(len(rd)), key=lambda k: rd[k])] != want
                if (a, b) == ("GOAL", "GOAL"):
                    gg.append([epoch + 1, _margin(ev["reader_drives"], labels, "GOAL")])
                others_moved |= any(v != 0.0 for v in x_now()[1])
            x = x_now()[0]
            trajectory.append(
                {
                    "epoch": epoch + 1,
                    "x": x,
                    "inside": not composite_polytope_misses(x, m=0.031, exact=True, tol=1e-9),
                    "reader_deposits": wrong,
                }
            )
        n_teach = len(log)
        reads = [
            {"a": a, "b": b, "want": base.and_label(a, b), "got": home.read(a, b)}
            for a, b in base.COMBOS
        ]
        finals = log[n_teach:]
        parts_after = [home.brain._g9_actors[p].held_digest() for p in base.PARTS]
        return {
            "checks": checks,
            "guard": band,
            "trajectory": trajectory,
            "others_moved": others_moved,
            "parts_held": parts_before == parts_after,
            "gg": gg,
            "reads": reads,
            "end_margins": [
                _margin(ev["reader_drives"], labels, r["want"])
                for ev, r in zip(finals, reads, strict=True)
            ],
            "peaks": [ev["peak"] for ev in finals],
        }

    r = apl._instrumented(body)
    if "fault" in r:
        return {"seed": seed, "start": start_name, "verdict": "INSTRUMENT FAULT", **r}
    x_end = r["trajectory"][-1]["x"]
    misses = composite_polytope_misses(x_end, m=0.031, exact=True, tol=1e-9)
    spikes = []
    for (a, b), peak in zip(base.COMBOS, r["peaks"], strict=True):
        fires = (a, b) == ("GOAL", "GOAL")
        ok = peak >= 1.031 - 1e-9 if fires else peak <= 0.969 + 1e-9
        spikes.append({"a": a, "b": b, "peak": peak, "should_fire": fires, "right": ok})
    inside, right = not misses, all(s["right"] for s in spikes)
    read_right = all(x["got"] == x["want"] for x in r["reads"])
    faults = []
    if inside != right:
        faults.append("polytope and spikes disagree")
    if r["others_moved"]:
        faults.append("other keyed rows moved")
    if not r["parts_held"]:
        faults.append("a part's held digest changed")
    verdict = (
        "INSTRUMENT FAULT"
        if faults
        else (TIER[0] if read_right else TIER[1])
        if inside and right
        else TIER[2]
    )
    first_pos = next((e for e, m in r["gg"] if m > 0.0), None)
    return {
        "seed": seed,
        "start": start_name,
        "verdict": verdict,
        "faults": faults,
        "x_end": x_end,
        "inside_end": inside,
        "achieved_margin_2_2": composite_polytope_margin(x_end, exact=True),
        "unit_spikes": spikes,
        "unit_first_inside_epoch": next((t["epoch"] for t in r["trajectory"] if t["inside"]), None),
        "reads": r["reads"],
        "answer_right_x4": read_right,
        "end_margins_right_minus_top_other": r["end_margins"],
        "gg_margin_trajectory": r["gg"],
        "gg_first_positive_epoch": first_pos,
        "gg_end_margin": r["end_margins"][0],
        "reader_deposits_per_epoch": [t["reader_deposits"] for t in r["trajectory"]],
        "guard": r["guard"],
        "labels": [*LABELS, *(["guard OFF"] if r["guard"] is None else [])],
        "checks": r["checks"],
        "parts_held": r["parts_held"],
        "trajectory": r["trajectory"],
    }


def main(out):
    out = pathlib.Path(out)
    if out.exists():
        sys.exit("REFUSED: read once (OUT exists)")
    jobs = [(s, st) for s in SEEDS for st in base.STARTS]
    runs = []
    with multiprocessing.get_context("spawn").Pool(4) as pool:
        for r in pool.imap(one_run, jobs):
            runs.append(r)
            print(
                r["seed"],
                r["start"],
                r["verdict"],
                r.get("gg_first_positive_epoch"),
                r.get("gg_end_margin"),
                [x["got"] for x in r.get("reads", [])],
                flush=True,
            )
    vs = [r["verdict"] for r in runs]
    overall = "STOPPED: INSTRUMENT FAULT" if "INSTRUMENT FAULT" in vs else max(vs, key=TIER.index)
    doc = {
        "intents": "r0 4d52bd76; seeds sec 7 dc2dd308; build d7bb5efc",
        "overall": overall,
        "labels": list(LABELS),
        "runs": runs,
    }
    out.write_text(json.dumps(doc, indent=1, sort_keys=True) + "\n")
    print(overall)


if __name__ == "__main__":
    main(sys.argv[1])
