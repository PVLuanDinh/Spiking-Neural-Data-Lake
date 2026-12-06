"""G10 alpha route learnability check driver (INTENTS specs/022-unified-brain-arc/evidence/
g10-alpha-learnability-INTENTS-1206.md r2, af5247e6; board line 21b078c3). Every value below is the
intents' section 2-5 value, named as there. Read once: refuses if OUT exists.

Usage (cloud scratch only, never a live home):
    SNDL_R2_CHILD_DEADLINE_NS=... PYTHONPATH=src:tests python tests/alpha_learnability.py OUT.json
"""

import json
import pathlib
import random
import sys
import zlib

SEEDS = tuple(range(50110, 50118))  # board line 21b078c3: 8, read once, then spent
STARTS = {"S-high": 0.80, "S-low": 0.40}  # INTENTS section 2
EPOCHS = 40
PARTS = ("ii.xor", "ii.twin")
Q = "c1d"
COMBOS = (("GOAL", "GOAL"), ("GOAL", "GREET"), ("GREET", "GOAL"), ("GREET", "GREET"))
UNIT_ID, THRESHOLD, WINDOW, FEED, T_POST_G = 40, 1.0, 12, 0.5, 15.0


def and_label(a, b):
    return "GOAL" if (a, b) == ("GOAL", "GOAL") else "GREET"


def q_factory(labels, seed, start):
    from snn_data_lake.growth.grown_code import GrownUnit
    from snn_data_lake.readout.posed_problem import (
        COMPOSITE_OFFSETS,
        composite_sources,
        unit_rows,
    )

    unit = GrownUnit(UNIT_ID, (0.0,) * 52, THRESHOLD, WINDOW, 1, (0.0,) * len(labels))
    keyed = composite_sources(PARTS, labels)
    return {
        "problem_id": Q,
        "labels": list(labels),
        "seed": seed,
        "arm": "RSTDP_BRAIN",
        "population_origin": "constructed",
        "units": unit_rows((unit,)),
        "birth_rows": [],
        "w_feed": [[FEED] for _ in range(256)],
        "t_post_g": T_POST_G,
        "source_signs": {s: 1 for s in (*labels, *keyed)},
        "attachments": [
            {
                "source": s,
                "target": UNIT_ID,
                "sign": 1,
                "weight": float(start if s.rpartition(":")[2] in ("GOAL", "GREET") else 0.0),
                "delay": 0,
                "receipt": "5" * 64,
            }
            for s in keyed
        ],
        "out_eligible": [[True] * len(labels)],
        "composite": {"parts": list(PARTS), "offsets": list(COMPOSITE_OFFSETS)},
    }


def one_run(seed, start_name):
    from test_g9_posed_actor import _bind
    from test_r2_replay_hydration import _private_brain

    from snn_data_lake.readout.interaction_learning import SpikingInteractionLearner
    from snn_data_lake.readout.posed_problem import composite_polytope_misses
    from snn_data_lake.readout.taught_problems import PROBLEMS, Turn

    start = STARTS[start_name]
    plant = {}  # problem id -> the label its readout selects (parts only; Q is never planted)
    real = SpikingInteractionLearner.respond

    with _private_brain() as (brain, _):

        def planted(self, features):
            for pid, label in plant.items():
                if self is brain._g9_actors[pid].reader.learner:
                    return label
            return real(self, features)

        SpikingInteractionLearner.respond = planted
        try:
            _bind(brain, problem_id=PARTS[0], first=0, origin="constructed")
            _bind(brain, problem_id=PARTS[1], first=10, origin="constructed")
            labels = tuple(brain.brain._ixn.responses)
            brain.bind_part_d_reader(q_factory(labels, seed, start))
            assert brain._r2_fault is None

            def masks(pid):
                a = brain._g9_actors[pid]
                return {
                    "neuron_mask": [True] * len(a.reader.learner.neurons),
                    "return_mask": [True] * len(a.port.rows),
                    "return_neutered": False,
                }

            def part_turns(pid):
                ep = next(iter(PROBLEMS[pid].teach_epochs(0, 1)))[0]
                return tuple(Turn(t.text, t.role, None) for t in ep)

            q_ep = next(iter(PROBLEMS[Q].teach_epochs(0, 1)))[0]

            def q_turns(label):
                return tuple(
                    Turn(t.text, t.role, label if i == len(q_ep) - 1 else None)
                    for i, t in enumerate(q_ep)
                )

            def parts_read(a, b):
                events = []
                for pid, label in zip(PARTS, (a, b), strict=True):
                    plant[pid] = label
                    brain.read_part_d_episode(pid, part_turns(pid), **masks(pid))
                    events.append(brain._g9_actors[pid].last_event_id)
                return events

            rows = brain._g9_actors[Q].port.rows
            idx = {r["source"]: k for k, r in enumerate(rows)}
            x_keys = [
                f"{PARTS[0]}:GOAL",
                f"{PARTS[1]}:GOAL",
                f"{PARTS[0]}:GREET",
                f"{PARTS[1]}:GREET",
            ]
            other = [k for s, k in idx.items() if s not in x_keys]

            def x_now():
                w = brain._g9_actors[Q].port.weights
                return [w[idx[s]] for s in x_keys], [w[k] for k in other]

            trajectory, others_moved, greet_max = [], False, max(x_now()[0][2:])
            for epoch in range(EPOCHS):
                order = random.Random(zlib.crc32(f"{seed}:alpha-order:{epoch}".encode())).sample(
                    COMBOS, len(COMBOS)
                )
                for a, b in order:
                    events = parts_read(a, b)
                    brain.learn_part_d_episode(
                        Q, q_turns(and_label(a, b)), part_events=events, **masks(Q)
                    )
                    x, rest = x_now()
                    others_moved |= any(v != 0.0 for v in rest)
                    greet_max = max(greet_max, *x[2:])
                x, _ = x_now()
                trajectory.append(
                    {"epoch": epoch + 1, "x": x, "inside": not composite_polytope_misses(x)}
                )
            reads = []
            for a, b in COMBOS:
                events = parts_read(a, b)
                answer = brain.read_part_d_episode(Q, q_turns(None), part_events=events, **masks(Q))
                reads.append({"a": a, "b": b, "want": and_label(a, b), "got": answer})
            assert brain._r2_fault is None
        finally:
            SpikingInteractionLearner.respond = real

    x_end = trajectory[-1]["x"]
    misses = composite_polytope_misses(x_end)
    inside = not misses
    right = all(r["got"] == r["want"] for r in reads)
    first = next((t["epoch"] for t in trajectory if t["inside"]), None)
    verdict = (
        "INSTRUMENT FAULT"
        if others_moved or (inside and not right)
        else "PASS"
        if inside and right
        else "REPORTED, NOT A PASS"
        if right
        else "FAIL"
    )
    return {
        "seed": seed,
        "start": start_name,
        "x_end": x_end,
        "slice": [(x_end[0] + x_end[1]) / 2, (x_end[2] + x_end[3]) / 2],
        "inside_end": inside,
        "misses_end": sorted({m[0] for m in misses}),
        "first_inside_epoch": first,
        "stays_inside_from_first": first is not None
        and all(t["inside"] for t in trajectory[first - 1 :]),
        "reads": reads,
        "greet_rows_max": greet_max,
        "other_14_rows_moved": others_moved,
        "verdict": verdict,
        "trajectory": trajectory,
        "note": "parts presented in this process",
    }


def main(out):
    out = pathlib.Path(out)
    if out.exists():
        sys.exit("REFUSED: read once (OUT exists)")
    runs = []
    for seed in SEEDS:
        for start_name in STARTS:
            run = one_run(seed, start_name)
            runs.append(run)
            print(
                seed,
                start_name,
                run["verdict"],
                run["x_end"],
                run["first_inside_epoch"],
                flush=True,
            )
            if run["verdict"] == "INSTRUMENT FAULT":
                break
        if runs[-1]["verdict"] == "INSTRUMENT FAULT":
            break
    verdicts = [r["verdict"] for r in runs]
    overall = (
        "STOPPED: INSTRUMENT FAULT"
        if "INSTRUMENT FAULT" in verdicts
        else "LEARNABLE"
        if len(runs) == 16 and all(v == "PASS" for v in verdicts)
        else "NOT SHOWN"
    )
    doc = {"intents": "af5247e6", "board": "21b078c3", "overall": overall, "runs": runs}
    out.write_text(json.dumps(doc, indent=1, sort_keys=True) + "\n")
    print(overall)


if __name__ == "__main__":
    main(sys.argv[1])
