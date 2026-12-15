"""cq.and red 3: the planted-control driver (G10 design g10-composite-answer-label-DESIGN-1215
section 10, r3.4; CONFIRMED by lenses A and B, docs PR 92 36884a8c5). Not a counted run, not src.

Parts are PLANTED (each part's cold held read answers its item's true label). Q is bound by G5's
`_bind_q` with its out born on GREET (role planted NOT_AND) and its reader on `label_1a`, taught by
`teach_q_compose`, and read in four arms by `cq_read`. The out step is scaled by wrapping
`posed_problem.grown_out_deposit` (d x out_step), the seam lens B used, until the posed owner's
composite-only "out_step" factory key lands; every record says which.

Modes. One JSON line per run, appended and fsynced, so a container restart loses at most the run in
flight; a rerun skips every (mode, seed, point, problem) already in the file.
  screen OUT       the learner-free TSHUF screen over 9968-9990 (SEEDS.md line 165)
  pre OUT          every grid point on exposed scratch seeds 9991, 9993, 9994 (cq.and + cq.null)
  tune OUT PRE     the points surviving PRE, on TUNE; prints the pick
  judge OUT TUNE PRE   the picked point once on JUDGE
  read OUT         a summary of a file
"""

import gc
import itertools
import json
import os
import sys

GRID_OUT_STEP = (1.0, 2.0, 4.0)
GRID_BORN = (0.2, 0.3)
GRID_TEACHES = (240, 320)
W0 = 0.35
EPOCH = 8  # teach pairs per epoch
PRE_SEEDS = (9991, 9993, 9994)  # exposed (SEEDS.md line 164); 9992 fails the TSHUF screen
BLOCK = tuple(range(9968, 9991))  # SEEDS.md line 165: TUNE and JUDGE only, never claim seeds
CHECKS = (1, 2, 3, 4, 5, 6, 7, 8)
LABEL = "role planted (NOT_AND), vote learned, out step tuned"
# r3.4 check 1: one erosion deposit at x1 = the two-sided out-lead change of one wrong-answer
# deposit while the unit spikes (GOAL up and GREET down by 0.0134 each; lens B's scratch and the
# driver review's runs). It scales with the out step; each run checks the largest observed lead
# change equals it (EROSION_TOL).
EROSION_X1 = 0.026776
EROSION_TOL = 2e-4


def head():
    import subprocess

    return subprocess.run(
        ["git", "rev-parse", "HEAD"], capture_output=True, text=True, cwd=os.path.dirname(__file__)
    ).stdout.strip()


def grid():
    """The 12 points of r3.4, in picking order (smallest Q_TEACHES, then out step, then born)."""
    return [
        {"teaches": t, "out_step": m, "born": b, "w0": W0}
        for t, m, b in itertools.product(GRID_TEACHES, GRID_OUT_STEP, GRID_BORN)
    ]


def point_key(p):
    return f"T{p['teaches']}-x{p['out_step']:g}-b{p['born']:g}-w{p['w0']:g}"


# ---- the TSHUF screen (learner-free) -------------------------------------------------------------
def tshuf_ok(seed):
    """r2 item 2's NOT READ precondition on `seed`, from labels alone: the AND of the shifted true
    part labels differs from the true cq.and labels on at least one read pair."""
    from snn_data_lake.instruments.g5_part_d2 import cq_and, cq_tshuf_delivery
    from snn_data_lake.readout.taught_problems import PROBLEMS

    problem = PROBLEMS["cq.and"]
    order = list(dict.fromkeys(problem.items_in_order(seed, "future")))
    delivered = [
        tuple(PROBLEMS[p].label(seed, x) for p, x in problem.part_items(it)) for it in order
    ]
    labels = [problem.label(seed, it) for it in order]
    return [cq_and(*d) for d in cq_tshuf_delivery(delivered)] != labels


def screen():
    rows = [{"mode": "screen", "seed": s, "tshuf_ok": tshuf_ok(s)} for s in BLOCK]
    passing = [r["seed"] for r in rows if r["tshuf_ok"]]
    return rows, passing[:8], passing[8:16]


# ---- one planted-control run ---------------------------------------------------------------------
def run(seed, problem_id, point, *, credit_off=False, seam="key"):
    """One planted-control run -> a record with a per-teach trace summary, the four arms and
    the checks."""
    import snn_data_lake.instruments.g5_part_d2 as d
    from snn_data_lake.engine.brain import make_brain
    from snn_data_lake.growth.grown_code import _drive
    from snn_data_lake.readout import posed_problem as pp
    from snn_data_lake.readout.taught_problems import PROBLEMS, part_episode
    from snn_data_lake.substrate import home

    problem = PROBLEMS[problem_id]
    trace = []
    real_eff = pp.PosedActor._effect_read_teach
    real_god = pp.grown_out_deposit
    m_out = d.Q_M_OUT

    def eff(self, value, event_id, features, ranks, crossing, tau, afferents, delivered):
        mine = self.factory.get("problem_id") == problem_id and value["op"] == "teach"
        if mine:
            (u,) = self.units
            peak = max(
                _drive(u, ranks, tau, t, afferents=afferents) for t in range(1, u.window + 1)
            )
            ans = self.reader.learner.respond(features)
            role0 = pp.out_role(u.out, self.factory["m_out"])
            out0, w_before, kd = list(u.out), list(self.port.weights), d._keyed(self)
            w_keyed_before = [self.port.weights[k] for k, _s, _t in kd]
            if credit_off:
                saved = list(self.port.weights)
        r = real_eff(self, value, event_id, features, ranks, crossing, tau, afferents, delivered)
        if mine:
            if credit_off:
                for k, _s, _t in kd:
                    self.port.weights[k] = saved[k]
            (u2,) = self.units
            labels = self.factory["labels"]
            dout = {
                labels[k]: b - a
                for k, (a, b) in enumerate(zip(out0, u2.out, strict=True))
                if b != a
            }
            trace.append(
                {
                    "label": value["turns"][-1][2],
                    "deliv": [x[0] for x in delivered or []],
                    "ans": ans,
                    "fired": peak >= u.threshold,
                    "role0": None if role0 is None else labels[role0],
                    "lead_change": dout.get(d.CQ_GREET, 0.0) - dout.get(d.CQ_GOAL, 0.0),
                    "steps": [
                        abs(self.port.weights[k] - w)
                        for (k, _s, _t), w in zip(kd, w_keyed_before, strict=True)
                        if self.port.weights[k] != w
                    ],
                    "events": {
                        p: sum(
                            1
                            for k, src, _t in kd
                            if src.startswith(p) and self.port.weights[k] != w_before[k]
                        )
                        for p in d.Q_PARTS
                    },
                }
            )
        return r

    def god(units, li, ranks, tau, t_post_g, afferents, eligible, neuron, reward, band):
        if seam != "wrapper":
            return real_god(
                units, li, ranks, tau, t_post_g, afferents, eligible, neuron, reward, band
            )
        return real_god(
            units,
            li,
            ranks,
            tau,
            t_post_g,
            afferents,
            eligible,
            neuron,
            reward * point["out_step"],
            band,
        )

    rec = {"mode": None, "seed": seed, "problem_id": problem_id, "point": point_key(point)}
    rec.update(point, label=LABEL, head=head())
    rec["out_step_seam"] = (
        "grown_out_deposit wrapper (lens B's seam)"
        if seam == "wrapper"
        else "posed factory key out_step (PR 98 45629e5cd; absent at x1)"
    )
    rec["credit_off"] = credit_off
    pp.PosedActor._effect_read_teach = eff
    pp.grown_out_deposit = god
    try:
        with home.throwaway_home():
            home.require_isolated_home()
            brain = make_brain(seed=seed, persist=True)
            try:
                d._open_composite(brain, seed, problem_id)
                for i, p in enumerate(d.Q_PARTS):
                    d._bind_stub_part(brain, p, seed, 900 + i)
                for (
                    p
                ) in d.Q_PARTS:  # the plant: each part's cold held read answers its item's label
                    table = {
                        tuple(tuple(t) for t in part_episode(p, x)): PROBLEMS[p].label(seed, x)
                        for it in problem.items(seed, "teach") + problem.items(seed, "future")
                        for (q, x) in problem.part_items(it)
                        if q == p
                    }
                    brain._g9_actors[p].read_held = lambda turns, *, _t=table, **kw: _t[
                        tuple(tuple(t) for t in turns)
                    ]
                real_bpr = brain.bind_part_d_reader

                def bpr(f):
                    if (
                        f.get("problem_id") == problem_id
                        and seam == "key"
                        and point["out_step"] != 1
                    ):
                        f = dict(f, out_step=float(point["out_step"]))
                    return real_bpr(f)

                brain.bind_part_d_reader = bpr
                d._bind_q(
                    brain,
                    seed,
                    w0=point["w0"],
                    problem_id=problem_id,
                    born_out=float(point["born"]),
                    reader_teach="label_1a",
                )
                brain.bind_part_d_reader = real_bpr
                q = brain._g9_actors[problem_id]
                assert q.factory.get("reader_teach") == "label_1a"
                rec["bind_out_step"] = q.factory.get("out_step")
                q, _items = d.teach_q_compose(brain, seed, problem, point["teaches"])
                rec["credit_step"] = d.teach_q_compose.last_credit_step
                rec["role"], rec["dw"] = d.cq_role_and_dw(q, m_out)
                reads = {
                    "INTACT": d.cq_read(brain, q, seed, problem),
                    "NEUTER": d.cq_read(brain, q, seed, problem, weights=0.0),
                    "RESET": d.cq_read(brain, q, seed, problem, weights=point["w0"]),
                    "TSHUF": d.cq_read(brain, q, seed, problem, shift=d.CQ_SHIFT),
                }
                intact = reads["INTACT"]
                rec["labels"] = intact["labels"]
                rec["delivered"] = [tuple(x) for x in intact["delivered"]]
                rec["answers"] = {a: r["answers"] for a, r in reads.items()}
                rec["out"] = {q.factory["labels"][k]: v for k, v in enumerate(q.units[0].out) if v}
            finally:
                brain.close()
                del brain
                gc.collect()
    finally:
        pp.PosedActor._effect_read_teach = real_eff
        pp.grown_out_deposit = real_god
    rec["trace"] = summarise(trace, point["born"], m_out)
    rec["erosion_deposit"] = EROSION_X1 * point["out_step"]
    obs = rec["trace"]["largest_lead_change"]
    rec["erosion_matches"] = obs is not None and abs(
        obs - rec["erosion_deposit"]
    ) <= EROSION_TOL * max(1.0, point["out_step"])
    steps = [x for t in trace for x in t["steps"]]
    cs = rec.get("credit_step")
    rec["credit_step_clipped"] = bool(cs) and any(abs(x - cs) > 1e-9 for x in steps)
    if problem_id == "cq.and":
        rec["checks"] = and_checks(rec, trace)
    else:
        rec["null"] = null_read(rec, trace)
    return rec


def summarise(trace, born, m_out):
    lead, lowest = born, born
    for t in trace:
        lead += t["lead_change"]
        lowest = min(lowest, lead)
    epochs = [trace[e : e + EPOCH] for e in range(0, len(trace), EPOCH)]
    right = [sum(t["ans"] == t["label"] for t in ep) for ep in epochs]
    first8 = next((e for e, v in enumerate(right) if v == EPOCH), None)  # the first epoch at 8/8
    deposits = [abs(t["lead_change"]) for t in trace if t["lead_change"]]
    return {
        "lowest_lead_minus_m_out": lowest - m_out,
        "largest_lead_change": max(deposits) if deposits else None,
        "right_per_epoch": right,
        "fires_per_epoch": [sum(t["fired"] for t in ep) for ep in epochs],
        "first_8of8_epoch": first8,
        "roles": sorted({str(t["role0"]) for t in trace}),
        "events_epochs01": {
            p: sum(t["events"][p] for t in trace[: 2 * EPOCH]) for p in trace[0]["events"]
        }
        if trace
        else {},
        "fired_epochs01": sum(t["fired"] for t in trace[: 2 * EPOCH]),
    }


def and_checks(rec, trace):
    """r3.4's eight checks on one cq.and seed -> {check: bool}."""
    from snn_data_lake.instruments.g5_part_d2 import CQ_GOAL, CQ_GREET, cq_and, cq_tshuf_delivery

    s = rec["trace"]
    a = rec["answers"]
    step = rec["credit_step"] or 0.0
    first8 = s["first_8of8_epoch"]
    c = {}
    c[1] = (
        all(t["role0"] == CQ_GREET for t in trace)
        and rec["role"] == "NOT_AND"
        and rec["erosion_matches"]
        and s["lowest_lead_minus_m_out"] >= 2 * rec["erosion_deposit"]
    )
    late = trace[2 * EPOCH :]
    from_first8 = trace[first8 * EPOCH :] if first8 is not None else []
    c[2] = (
        all(t["ans"] in (CQ_GOAL, CQ_GREET) for t in late)
        and first8 is not None
        and all(t["ans"] == CQ_GOAL for t in from_first8 if not t["fired"])
        and all(
            ans == CQ_GOAL
            for ans, dv in zip(a["INTACT"], rec["delivered"], strict=True)
            if dv == (CQ_GOAL, CQ_GOAL)
        )
    )
    c[3] = min(s["fires_per_epoch"]) >= 1
    c[4] = list(a["INTACT"]) == list(rec["labels"]) and s["right_per_epoch"][-2:] == [EPOCH, EPOCH]
    c[5] = (
        step > 0
        and not rec["credit_step_clipped"]
        and all(v < 0 and abs(v) >= 2 * step for v in rec["dw"].values())
    )
    shifted = [cq_and(*x) for x in cq_tshuf_delivery(rec["delivered"])]
    c[6] = shifted != list(rec["labels"]) and list(a["TSHUF"]) == shifted
    c[7] = a["NEUTER"] != a["INTACT"] and a["RESET"] != a["INTACT"]
    c[8] = all(
        ans == CQ_GREET
        for ans, dv in zip(a["INTACT"], rec["delivered"], strict=True)
        if dv != (CQ_GOAL, CQ_GOAL)
    )
    return {str(k): bool(v) for k, v in c.items()}


def null_read(rec, trace):
    """r3.4's null arm: EXERCISED (fires in epochs 0-1 and >= 2 gross credit events per part there),
    then G5's `cq_null_signatures` against the planted NOT_AND role. Passes iff exercised and
    neither signature."""
    from snn_data_lake.instruments.g5_part_d2 import cq_null_signatures

    s = rec["trace"]
    exercised = s["fired_epochs01"] >= 1 and all(v >= 2 for v in s["events_epochs01"].values())
    sigs = cq_null_signatures(rec) if rec.get("credit_step") else None
    return {
        "exercised": exercised,
        "signatures": sigs,
        "passes": bool(exercised and sigs == []),
    }


def passes(and_rec, null_rec):
    return all(and_rec["checks"].values()) and null_rec["null"]["passes"]


# ---- files and modes -----------------------------------------------------------------------------
def _load(path):
    if not os.path.exists(path):
        return []
    with open(path) as fh:
        return [json.loads(line) for line in fh if line.strip()]


def _append(path, rec):
    with open(path, "a") as fh:
        fh.write(json.dumps(rec, default=list) + "\n")
        fh.flush()
        os.fsync(fh.fileno())


def run_all(mode, out, seeds, points):
    h = head()
    done = {
        (r["mode"], r["seed"], r["point"], r["problem_id"])
        for r in _load(out)
        if r.get("head") == h
    }
    for p in points:
        for seed in seeds:
            for pid in ("cq.and", "cq.null"):
                if (mode, seed, point_key(p), pid) in done:
                    continue
                rec = run(seed, pid, p)
                rec["mode"] = mode
                _append(out, rec)
                print(
                    mode, seed, point_key(p), pid, rec.get("checks") or rec.get("null"), flush=True
                )


def complete(path, mode, seeds, points):
    """Refuse a PRE or TUNE file that does not hold every (point, seed, problem) record."""
    have = {(r["point"], r["seed"], r["problem_id"]) for r in _load(path) if r["mode"] == mode}
    want = {(point_key(p), s, pid) for p in points for s in seeds for pid in ("cq.and", "cq.null")}
    if not want <= have:
        sys.exit(f"{path}: {mode} incomplete ({len(want - have)} records missing); finish it first")


def survivors(path, mode, seeds):
    """Points that pass every check and the null arm on every seed of `seeds` in `path`."""
    by = {}
    for r in _load(path):
        if r["mode"] == mode:
            by[(r["point"], r["seed"], r["problem_id"])] = r
    keep = []
    for p in grid():
        k = point_key(p)
        if all(
            (k, s, "cq.and") in by
            and (k, s, "cq.null") in by
            and passes(by[(k, s, "cq.and")], by[(k, s, "cq.null")])
            for s in seeds
        ):
            keep.append(p)
    return keep


def main(argv):
    mode, out = argv[0], argv[1]
    if mode == "screen":
        rows, tune, judge = screen()
        for r in rows:
            _append(out, r)
        print(json.dumps({"tune": tune, "judge": judge}))
    elif mode == "pre":
        run_all("pre", out, PRE_SEEDS, grid())
        print(json.dumps({"survivors": [point_key(p) for p in survivors(out, "pre", PRE_SEEDS)]}))
    elif mode == "tune":
        _rows, tune, _judge = screen()
        complete(argv[2], "pre", PRE_SEEDS, grid())
        pts = survivors(argv[2], "pre", PRE_SEEDS)
        if not pts:
            sys.exit("no point survived the pre-estimate: the design returns to r3 (I or F)")
        run_all("tune", out, tune, pts)
        keep = survivors(out, "tune", tune)
        print(json.dumps({"pick": point_key(keep[0]) if keep else None}))
    elif mode == "judge":
        _rows, tune, judge = screen()
        complete(argv[2], "tune", tune, survivors(argv[3], "pre", PRE_SEEDS))
        keep = survivors(argv[2], "tune", tune)
        if not keep:
            sys.exit("no point passed TUNE: the design returns to r3 (I or F)")
        run_all("judge", out, judge, keep[:1])
        complete(out, "judge", judge, keep[:1])
        ok = [point_key(p) for p in survivors(out, "judge", judge)]
        print(json.dumps({"judge": point_key(keep[0]), "passed": point_key(keep[0]) in ok}))
    elif mode == "read":
        rows = [r for r in _load(out) if r["mode"] != "screen"]
        for r in rows:
            print(
                r["mode"],
                r["seed"],
                r["point"],
                r["problem_id"],
                r.get("checks") or r.get("null"),
                r["trace"]["first_8of8_epoch"],
                round(r["trace"]["lowest_lead_minus_m_out"], 4),
            )
    else:
        sys.exit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
