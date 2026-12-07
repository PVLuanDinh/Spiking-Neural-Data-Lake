"""G10 alpha UNIT-TO-ANSWER PATH learnability run driver (INTENTS specs/022-unified-brain-arc/
evidence/g10-alpha-path-learnability-INTENTS-1207.md r1 d548cf2a; seed claim sec 12 a434baf7).
Reuses the row (b) re-run fixture (tests/alpha_learnability.py) with the unit's out born 0 and
the out_v1 markers. Read once: refuses if OUT exists. Runs go to a 4-process pool (spawn); every
run is its own throwaway home.

Usage (cloud scratch only, never a live home):
    SNDL_R2_CHILD_DEADLINE_NS=... PYTHONPATH=src:tests \
        python tests/alpha_path_learnability.py OUT.json
"""

import json
import math
import multiprocessing
import pathlib
import random
import sys
import zlib
from dataclasses import replace

import alpha_learnability as base

SEEDS = tuple(range(50126, 50134))  # intents sec 12: 8, read once, then spent
ARMS = ("plain", "1a", "1b")  # sec 4: plain + band primary; 1a, 1b beside
M_OUT = (
    2 * 0.06 * math.exp(-12 / 8)
)  # sec 3: m_out = 2s, s = lr x a_plus x exp(-(t_post_g - 3)/tau_plus)
E_D = 10  # sec 6 / r1 Q1
PLANT_OUT = 2.0  # r1 (A) fixture red
TIER = ("PATH SHOWN", "UNIT LEARNABLE, PATH NOT SHOWN", "NOT SHOWN")
LABELS = ("parts presented in this process", "Q reader feed path not planted")


def q_factory(labels, seed, start, arm):
    from snn_data_lake.readout.posed_problem import COMPOSITE_ANSWER

    f = base.q_factory(labels, seed, start)
    f["units"][0]["out"] = [0.0] * len(labels)  # sec 2: out born 0, not planted
    return {**f, "answer": COMPOSITE_ANSWER, "m_out": M_OUT, "out_rule": arm}


class Home:
    """One throwaway home: parts + Q bound, the parts' answers planted, Q's events recorded."""

    def __init__(self, brain, seed, start, arm):
        from test_g9_posed_actor import _bind

        from snn_data_lake.readout.taught_problems import PROBLEMS

        self.brain, self.plant = brain, {}
        _bind(brain, problem_id=base.PARTS[0], first=0, origin="constructed")
        _bind(brain, problem_id=base.PARTS[1], first=10, origin="constructed")
        self.labels = tuple(brain.brain._ixn.responses)
        brain.bind_part_d_reader(q_factory(self.labels, seed, base.STARTS[start], arm))
        assert brain._r2_fault is None
        self.q = brain._g9_actors[base.Q]
        self.q_ep = next(iter(PROBLEMS[base.Q].teach_epochs(0, 1)))[0]
        self.part_eps = {pid: next(iter(PROBLEMS[pid].teach_epochs(0, 1)))[0] for pid in base.PARTS}

    def masks(self, pid):
        a = self.brain._g9_actors[pid]
        return {
            "neuron_mask": [True] * len(a.reader.learner.neurons),
            "return_mask": [True] * len(a.port.rows),
            "return_neutered": False,
        }

    def q_turns(self, label):
        from snn_data_lake.readout.taught_problems import Turn

        last = len(self.q_ep) - 1
        return tuple(
            Turn(t.text, t.role, label if i == last else None) for i, t in enumerate(self.q_ep)
        )

    def parts_read(self, a, b):
        from snn_data_lake.readout.taught_problems import Turn

        events = []
        for pid, label in zip(base.PARTS, (a, b), strict=True):
            self.plant[pid] = label
            turns = tuple(Turn(t.text, t.role, None) for t in self.part_eps[pid])
            self.brain.read_part_d_episode(pid, turns, **self.masks(pid))
            events.append(self.brain._g9_actors[pid].last_event_id)
        return events

    def teach(self, a, b):
        events = self.parts_read(a, b)
        self.brain.learn_part_d_episode(
            base.Q, self.q_turns(base.and_label(a, b)), part_events=events, **self.masks(base.Q)
        )

    def read(self, a, b):
        events = self.parts_read(a, b)
        return self.brain.read_part_d_episode(
            base.Q, self.q_turns(None), part_events=events, **self.masks(base.Q)
        )


def _instrumented(fn):
    """Run fn(home_factory, log) with the parts' answers planted and every Q event recorded: the
    unit's pre-event out, peak and first crossing step, the reader's own drives (out term excluded),
    the grown term the read used, and the returned answer."""
    from test_r2_replay_hydration import _private_brain

    from snn_data_lake.growth.grown_code import _drive
    from snn_data_lake.readout import posed_problem as pp
    from snn_data_lake.readout.interaction_learning import SpikingInteractionLearner

    log = []
    state = {"q_event": None, "home": None}
    real_respond, real_effect, real_grown = (
        SpikingInteractionLearner.respond,
        pp.PosedActor._effect_read_teach,
        pp.grown_drives,
    )

    def planted(self, features):
        home = state["home"]
        if home is not None:
            for pid, label in home.plant.items():
                if self is home.brain._g9_actors[pid].reader.learner:
                    return label
        return real_respond(self, features)

    def effect(self, value, event_id, features, ranks, crossing, tau, afferents, delivered):
        if self.factory.get("problem_id") != base.Q:
            return real_effect(
                self, value, event_id, features, ranks, crossing, tau, afferents, delivered
            )
        (u,) = self.units
        drives = [_drive(u, ranks, tau, t, afferents=afferents) for t in range(1, u.window + 1)]
        t_fire = next((t for t, v in enumerate(drives, 1) if v >= u.threshold), None)
        learner = self.reader.learner
        code = learner.encode(features)
        rec = {
            "op": value["op"],
            "out_pre": list(u.out),
            "peak": max(drives),
            "t_fire": t_fire,
            "reader_drives": [learner._drive(n, code) for n in learner.neurons],
            "grown_calls": [],
            "t_post_g": self.factory["t_post_g"],
            "tau": tau,
        }
        state["q_event"] = rec
        try:
            rec["answer"] = real_effect(
                self, value, event_id, features, ranks, crossing, tau, afferents, delivered
            )
        finally:
            state["q_event"] = None
        log.append(rec)
        return rec["answer"]

    def grown(units, ranks, tau, t_post_g, afferents, n_labels):
        v = real_grown(units, ranks, tau, t_post_g, afferents, n_labels)
        if state["q_event"] is not None:
            state["q_event"]["grown_calls"].append(
                {"out": list(units[0].out), "value": list(v), "tau": tau, "t_post_g": t_post_g}
            )
        return v

    SpikingInteractionLearner.respond = planted
    pp.PosedActor._effect_read_teach = effect
    pp.grown_drives = grown
    try:
        with _private_brain() as (brain, _):

            def make(seed, start, arm):
                state["home"] = Home(brain, seed, start, arm)
                return state["home"]

            out = fn(make, log)
            assert brain._r2_fault is None
            return out
    finally:
        SpikingInteractionLearner.respond = real_respond
        pp.PosedActor._effect_read_teach = real_effect
        pp.grown_drives = real_grown
        state["home"] = None


def b_red(log):
    """r1 (B): every grown term a Q read used equals out[k] x PSP(t_post_g - t_fire), recomputed."""
    bad = 0
    for rec in log:
        for call in rec["grown_calls"]:
            phi = (
                math.exp(-(call["t_post_g"] - rec["t_fire"]) / call["tau"])
                if rec["t_fire"] is not None and call["t_post_g"] - rec["t_fire"] > 0
                else 0.0
            )
            want = [o * phi for o in call["out"]]
            bad += any(abs(a - b) > 1e-12 for a, b in zip(call["value"], want, strict=True))
    return bad


def preflight(seed):
    """r1 (A) fixture red, before the first seed's run: a planted out of 2.0 on a label flips Q's
    read on GG (S-high fires there) to that label, both role labels; at least one a real flip."""

    def body(make, log):
        home = make(seed, "S-high", "plain")
        baseline = home.read("GOAL", "GOAL")
        got = {}
        for label in ("GOAL", "GREET"):
            out = [PLANT_OUT if k == label else 0.0 for k in home.labels]
            home.q.units = tuple(replace(u, out=tuple(out)) for u in home.q.units)
            got[label] = home.read("GOAL", "GOAL")
        fires = all(rec["t_fire"] is not None for rec in log)
        ok = fires and all(got[k] == k for k in got) and any(k != baseline for k in got)
        return {
            "baseline": baseline,
            "planted_reads": got,
            "unit_fired": fires,
            "ok": ok,
            "b_red_mismatches": b_red(log),
        }

    return _instrumented(body)


def one_run(args):
    seed, start_name, arm = args
    from snn_data_lake.readout.posed_problem import (
        COMPOSITE_CREDIT,
        TRACE_PER_EVENT,
        canonical_out_w_max,
        composite_polytope_margin,
        composite_polytope_misses,
        out_role,
    )

    start = base.STARTS[start_name]

    def body(make, log):
        home = make(seed, start_name, arm)
        f, labels = home.q.factory, home.labels
        checks = {
            "credit": f.get("credit") == COMPOSITE_CREDIT,
            "trace": f.get("trace") == TRACE_PER_EVENT,
            "m_out": f.get("m_out") == M_OUT,
            "out_rule": f.get("out_rule") == arm,
            "out_w_max": f.get("out_w_max") == canonical_out_w_max(len(labels), seed),
        }
        if not all(checks.values()):
            return {"fault": "marker", "checks": checks}
        rows = home.q.port.rows
        idx = {r["source"]: k for k, r in enumerate(rows)}
        p0, p1 = base.PARTS
        x_keys = [f"{p0}:GOAL", f"{p1}:GOAL", f"{p0}:GREET", f"{p1}:GREET"]
        other = [k for s, k in idx.items() if s not in x_keys]

        def x_now():
            w = home.q.port.weights
            return [w[idx[s]] for s in x_keys], [w[k] for k in other]

        trajectory, others_moved = [], False
        for epoch in range(base.EPOCHS):
            order = random.Random(zlib.crc32(f"{seed}:alpha-order:{epoch}".encode())).sample(
                base.COMBOS, len(base.COMBOS)
            )
            for a, b in order:
                home.teach(a, b)
                others_moved |= any(v != 0.0 for v in x_now()[1])
            (u,) = home.q.units
            role = out_role(u.out, M_OUT)
            trajectory.append(
                {
                    "epoch": epoch + 1,
                    "x": x_now()[0],
                    "out": {k: v for k, v in zip(labels, u.out, strict=True) if v != 0.0},
                    "max_out": max(u.out),
                    "role": None if role is None else labels[role],
                }
            )
        n_teach = len(log)
        reads = [
            {"a": a, "b": b, "want": base.and_label(a, b), "got": home.read(a, b)}
            for a, b in base.COMBOS
        ]
        (u,) = home.q.units
        return {
            "checks": checks,
            "trajectory": trajectory,
            "others_moved": others_moved,
            "reads": reads,
            "final_events": log[n_teach:],
            "log": log,
            "out_end": list(u.out),
            "out_w_max": f["out_w_max"],
            "labels": list(labels),
        }

    r = _instrumented(body)
    if "fault" in r:
        return {"seed": seed, "start": start_name, "arm": arm, "verdict": "INSTRUMENT FAULT", **r}
    labels, traj, log = r["labels"], r["trajectory"], r["log"]
    out_end = r["out_end"]
    deadlock = traj[E_D - 1]["max_out"] <= 0.0
    role_i = out_role(out_end, M_OUT)
    role = None if role_i is None else labels[role_i]
    x_end = traj[-1]["x"]
    poly_role = {"GOAL": "AND", "GREET": "NOT_AND"}.get(role)
    faults = []
    if r["others_moved"]:
        faults.append("other keyed rows moved")
    mism = b_red(log)
    if mism:
        faults.append(f"B red: {mism} grown terms differ from out x PSP")
    judged = {}
    if poly_role is not None:
        fire_set = (
            {("GOAL", "GOAL")} if poly_role == "AND" else set(base.COMBOS) - {("GOAL", "GOAL")}
        )
        misses = composite_polytope_misses(x_end, m=0.031, exact=True, tol=1e-9, role=poly_role)
        spikes = []
        for (a, b), ev in zip(base.COMBOS, r["final_events"], strict=True):
            fires = (a, b) in fire_set
            ok = ev["peak"] >= 1.0 + 0.031 - 1e-9 if fires else ev["peak"] <= 1.0 - 0.031 + 1e-9
            spikes.append({"a": a, "b": b, "peak": ev["peak"], "should_fire": fires, "right": ok})
        inside, right = not misses, all(s["right"] for s in spikes)
        if inside != right:
            faults.append("polytope and spikes disagree")
        judged = {
            "polytope_role": poly_role,
            "inside": inside,
            "misses": sorted({m[0] for m in misses}),
            "achieved_margin_2_2": composite_polytope_margin(x_end, exact=True, role=poly_role),
            "nine_shift_beside_inside": not composite_polytope_misses(x_end, role=poly_role),
            "unit_spikes": spikes,
        }
    read_right = all(x["got"] == x["want"] for x in r["reads"])
    if start_name == "S-low":
        verdict = "DEADLOCK" if deadlock and role is None else "INSTRUMENT FAULT"
        if verdict != "DEADLOCK":
            faults.append("S-low not DEADLOCK")
    elif deadlock:
        verdict = "DEADLOCK"
    elif poly_role is None or not (
        judged["inside"] and all(s["right"] for s in judged["unit_spikes"])
    ):
        verdict = "NOT SHOWN"
    else:
        verdict = TIER[0] if read_right else TIER[1]
    if faults:
        verdict = "INSTRUMENT FAULT"
    firing = [ev for ev in log if ev["t_fire"] is not None]
    steer = None
    if role is not None:
        ri = labels.index(role)
        steer = {
            "firing_trials": len(firing),
            "answered_role": sum(ev["answer"] == role for ev in firing),
            "per_combo_end": [
                {
                    "a": a,
                    "b": b,
                    "out_term_role": (
                        ev["grown_calls"][-1]["value"][ri] if ev["grown_calls"] else 0.0
                    ),
                    "reader_margin": max(ev["reader_drives"]) - ev["reader_drives"][ri],
                }
                for (a, b), ev in zip(base.COMBOS, r["final_events"], strict=True)
            ],
        }
    first_pos = next((t["epoch"] for t in traj if t["max_out"] > 0.0), None)
    roles = [t["role"] for t in traj]
    return {
        "seed": seed,
        "start": start_name,
        "arm": arm,
        "verdict": verdict,
        "faults": faults,
        "role": role,
        "out_end": {k: v for k, v in zip(labels, out_end, strict=True) if v != 0.0},
        "first_positive_epoch": first_pos,
        "max_out_at_E_D": traj[E_D - 1]["max_out"],
        "role_changes": sum(1 for p, q in zip(roles, roles[1:], strict=False) if p != q),
        "x_end": x_end,
        "judged": judged,
        "reads": r["reads"],
        "answer_right_x4": read_right,
        "out_steers_the_read": steer,
        "out_w_max": r["out_w_max"],
        "checks": r["checks"],
        "trajectory": traj,
        "b_red_terms_checked": sum(len(ev["grown_calls"]) for ev in log),
        "start_value": start,
    }


def main(out):
    out = pathlib.Path(out)
    if out.exists():
        sys.exit("REFUSED: read once (OUT exists)")
    pre = preflight(SEEDS[0])
    print("preflight", pre, flush=True)
    if not pre["ok"] or pre["b_red_mismatches"]:
        doc = {"overall": "STOPPED: INSTRUMENT FAULT (preflight)", "preflight": pre, "runs": []}
        out.write_text(json.dumps(doc, indent=1, sort_keys=True) + "\n")
        sys.exit(1)
    jobs = [(s, st, a) for s in SEEDS for st in base.STARTS for a in ARMS]
    with multiprocessing.get_context("spawn").Pool(4) as pool:
        runs = []
        for r in pool.imap(one_run, jobs):
            runs.append(r)
            print(
                r["seed"],
                r["start"],
                r["arm"],
                r["verdict"],
                r.get("role"),
                r.get("first_positive_epoch"),
                r.get("answer_right_x4"),
                flush=True,
            )
    per_arm = {}
    for arm in ARMS:
        vs = [r["verdict"] for r in runs if r["arm"] == arm and r["start"] == "S-high"]
        if "DEADLOCK" in vs:
            label = (
                "DEADLOCK" if all(v == "DEADLOCK" for v in vs) else "NOT SHOWN (DEADLOCK on some)"
            )
        else:
            label = max(vs, key=TIER.index) if all(v in TIER for v in vs) else "NOT SHOWN"
        roles = sorted({str(r["role"]) for r in runs if r["arm"] == arm and r["start"] == "S-high"})
        per_arm[arm] = {"label": label, "roles": roles}
    faults = [r for r in runs if r["verdict"] == "INSTRUMENT FAULT"]
    doc = {
        "intents": "r1 d548cf2a; seeds sec 12 a434baf7",
        "overall": "STOPPED: INSTRUMENT FAULT" if faults else per_arm["plain"]["label"],
        "primary_arm": "plain",
        "per_arm": per_arm,
        "m_out": M_OUT,
        "E_D": E_D,
        "labels": list(LABELS),
        "preflight": pre,
        "runs": runs,
    }
    out.write_text(json.dumps(doc, indent=1, sort_keys=True) + "\n")
    print(json.dumps({k: doc[k] for k in ("overall", "per_arm")}))


if __name__ == "__main__":
    main(sys.argv[1])
