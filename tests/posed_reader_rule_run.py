"""POSED-READER RULE row: learnability + retention run driver (INTENTS specs/022-unified-brain-arc/
evidence/posed-reader-rule-INTENTS-1207.md r0; design posed-reader-rule-DESIGN-1207.md r1 + secs
11-13).

Jobs: L1 (ii.twin, marked, both arms), L2 (ii.xor, marked, both arms), C1 (both parts, unmarked
RSTDP_BRAIN), L3 (composite AND, marked, both starts; the reader-margin driver's one_run with ONLY
its marker check re-pointed at label_margin_v1 and m_r = D1, by an asserted single source
substitution), RR2 (plain + port Brain), RR3 (plain). C1-dev (seed 0, no claimed seed) runs via
--dev first and is compared with the why-look rows. Each job writes OUT.d/<job>.json when it ends,
so a container restart resumes with finished jobs kept (an unfinished job re-runs from its start).

Usage (cloud scratch only, never a live home):
    SNDL_R2_CHILD_DEADLINE_NS=... PYTHONPATH=src:tests python tests/posed_reader_rule_run.py OUT.d
    ... python tests/posed_reader_rule_run.py --dev OUT_DEV.json
"""

import inspect
import json
import multiprocessing
import pathlib
import sys

SEEDS = tuple(range(50182, 50190))  # intents sec 8: CLAIMED (SEEDS.md line 123), read once
ARMS = ("RSTDP_BRAIN", "RSTDP_D")
RULE = "label_margin_v1"
E_JUDGE, E_HELD, E_OTHER, E_RR3 = 200, 40, 40, 10
#: dated pre-data amendment A1 (intents sec 8, A+B 09:47Z, dev-informed): L1 + RR2 P1 cap 400; the
#: epoch-200 reading is reported beside; L2, L3 and C1 stay at their frozen caps
E_L1 = 400
DEPOSIT = 0.06 * sum(__import__("math").exp(-k / 8.0) for k in range(1, 257))  # 0.4506, sec 10.8


def _d1():
    from snn_data_lake.instruments import g5_part_d_cells as cells
    from snn_data_lake.readout.posed_problem import reader_d1

    return reader_d1(cells._learner(["A", "B"], cells.PD_H, 0))


def _bind(brain, pid, seed, arm, rule, first):
    from test_g9_posed_actor import _bind as fixture_bind

    real = brain.bind_part_d_reader

    def marked(f):
        f = {**f, "seed": seed}
        if rule is not None:
            f = {**f, "reader_teach": rule, "m_r": _d1()}
            if rule == RULE:  # item 3 (after the spent run): the cap rides every marked bind
                from snn_data_lake.readout.posed_problem import teach_cap_for

                f["teach_cap"] = teach_cap_for(f["problem_id"], f["seed"])
        return real(f)

    brain.bind_part_d_reader = marked
    try:
        _, _, actor = fixture_bind(
            brain, problem_id=pid, origin="constructed", arm=arm, first=first
        )
    finally:
        del brain.bind_part_d_reader
    return actor


def _masks(a):
    return {
        "neuron_mask": [True] * len(a.reader.learner.neurons),
        "return_mask": [True] * len(a.port.rows),
        "return_neutered": False,
    }


def _hex(x):
    return float.fromhex(x) if isinstance(x, str) else float(x)


def _read(brain, pid, seed):
    """Full read on the held items (held_out.v1 record; the read's drives, out term included)."""
    from snn_data_lake.readout.taught_problems import PROBLEMS

    (epoch,) = PROBLEMS[pid].teach_epochs(seed, 1)
    rec = brain.held_output_record(pid)
    labels = list(brain._g9_actors[pid].reader.labels)
    items = []
    for ep, (ans, drives) in zip(epoch, rec["items"], strict=True):
        want = ep[-1].label
        d = [_hex(v) for v in drives]
        i = labels.index(want)
        items.append(
            {"want": want, "got": ans, "lead": d[i] - max(v for k, v in enumerate(d) if k != i)}
        )
    return rec, items


def _wstats(a):
    from snn_data_lake.growth.grown_code import label_band

    learner = a.reader.learner
    ws = [list(n.w) for n in learner.neurons]
    return {
        "sum_abs": [sum(abs(v) for v in w) for w in ws],
        "max_abs": [max(abs(v) for v in w) for w in ws],
        "share_at_clip": 0.0 if label_band(learner) is None else None,  # None = INSTRUMENT FAULT
    }


def _teach(brain, a, pid, seed, epochs, start=0):
    """Teach `epochs` epochs of the problem's own stream (epochs start..start+epochs-1); per epoch
    the label steps (interact calls on this reader), the full read and the weight stats."""
    from snn_data_lake.readout import interaction_learning as il
    from snn_data_lake.readout.taught_problems import PROBLEMS

    calls, real = [], il.SpikingInteractionLearner.interact

    def spy(self, stimulus, feedback, *x, **k):
        if self is a.reader.learner:
            calls.append(feedback)
        return real(self, stimulus, feedback, *x, **k)

    il.SpikingInteractionLearner.interact = spy
    rows = []
    try:
        stream = list(PROBLEMS[pid].teach_epochs(seed, start + epochs))[start:]
        for k, ep_items in enumerate(stream, start + 1):
            n = len(calls)
            for ep in ep_items:
                brain.learn_part_d_episode(pid, tuple(ep), **_masks(a))
            _, items = _read(brain, pid, seed)
            rows.append(
                {
                    "epoch": k,
                    "steps": len(calls) - n,
                    "feedback_kinds": sorted({type(c).__name__ for c in calls[n:]}),
                    "right": sum(i["got"] == i["want"] for i in items),
                    "min_lead": min(i["lead"] for i in items),
                    "items": items,
                    **_wstats(a),
                }
            )
    finally:
        il.SpikingInteractionLearner.interact = real
    return rows


def _cone(a, pid, seed):
    from snn_data_lake.growth import capacity_certificate as cc
    from snn_data_lake.readout.taught_problems import PROBLEMS

    (epoch,) = PROBLEMS[pid].teach_epochs(seed, 1)
    eps = [[[t.text, t.role, t.label] for t in ep] for ep in epoch]
    read = a.posed_keys(eps)
    d = cc.diagnose_posed(
        a.reader.learner,
        read["keys"],
        read["turns"],
        [ep[-1].label for ep in epoch],
        units=tuple(a.units),
        digests=read["digests"],
        arm=a.reader.arm,
        teach_mask=[True] * len(a.reader.learner.neurons),
        reader_teach=a.factory.get("reader_teach"),
    )
    learner = a.reader.learner
    phi = [[learner._psp(learner.t_post - t) for t in code] for code in read["keys"]]
    labels = [ep[-1].label for ep in epoch]

    def dist(i, j):
        return sum((x - y) ** 2 for x, y in zip(phi[i], phi[j], strict=True)) ** 0.5

    pairs = [(i, j) for i in range(len(phi)) for j in range(i + 1, len(phi))]
    return {
        "kind": d.kind,
        "why": (d.log or {}).get("why"),
        "rule_digest": (d.log or {}).get("rule_digest"),
        # A1 item 5: epochs-to-floor is reported against the minimum pair distance (PSP space)
        "min_pair_distance": min(dist(i, j) for i, j in pairs),
        "min_cross_label_pair_distance": min(
            (dist(i, j) for i, j in pairs if labels[i] != labels[j]), default=None
        ),
    }


def _home(port=False):
    import contextlib

    @contextlib.contextmanager
    def cm():
        import gc

        from snn_data_lake.engine.brain import make_brain
        from snn_data_lake.substrate import home

        with home.throwaway_home():
            home.require_isolated_home()
            b = make_brain(seed=0, persist=True, **({"multi_problem_port": True} if port else {}))
            try:
                yield b
            finally:
                b.close()
                del b
                gc.collect()

    return cm()


def job_part(kind, pid, seed, arm, rule):
    d1 = _d1()
    with _home() as b:
        a = _bind(b, pid, seed, arm, rule, first=0 if pid == "ii.xor" else 10)
        judged = _teach(b, a, pid, seed, E_JUDGE)
        rec200, items200 = _read(b, pid, seed)
        out = {"kind": kind, "pid": pid, "seed": seed, "arm": arm, "rule": rule, "d1": d1}

        def tier(items_j, items_h):
            right = all(i["got"] == i["want"] for i in items_j)
            floors = all(i["lead"] >= d1 for i in items_j)
            right_h = items_h is not None and all(i["got"] == i["want"] for i in items_h)
            return (
                "SOLVED-HELD"
                if right and floors and right_h
                else "SOLVED-THIN"
                if right
                else "NOT SOLVED"
            )

        if kind == "L1":
            # A1: judged at 400 (+ 40 held); the epoch-200 reading beside (no held read at 200)
            out["reading_200"] = {
                "tier_at_200": tier(items200, items200),
                "right": sum(i["got"] == i["want"] for i in items200),
                "min_lead": min(i["lead"] for i in items200),
            }
            judged += _teach(b, a, pid, seed, E_L1 - E_JUDGE, start=E_JUDGE)
            rec400, items400 = _read(b, pid, seed)
            held = _teach(b, a, pid, seed, E_HELD, start=E_L1)
            rec440, items440 = _read(b, pid, seed)
            out["verdict"] = tier(items400, items440)
            out["min_lead_400"] = min(i["lead"] for i in items400)
            if out["verdict"] == "SOLVED-THIN":
                out["note"] = "finding about cost (A1 item 3); never relabelled; no runner-up step"
            first_floor = next(
                (
                    r["epoch"]
                    for r in judged
                    if all(i["lead"] >= d1 and i["got"] == i["want"] for i in r["items"])
                ),
                None,
            )
            out.update(
                {
                    "first_all_right": next((r["epoch"] for r in judged if r["right"] == 4), None),
                    "first_floors": first_floor,
                    "rr1_held_record_400_eq_440": rec400["digest"] == rec440["digest"],
                    "steps_401_440": sum(r["steps"] for r in held),
                    "rows": judged + held,
                }
            )
        else:
            right200 = all(i["got"] == i["want"] for i in items200)
            out["right_200"] = sum(i["got"] == i["want"] for i in items200)
            out["answers_200"] = [i["got"] for i in items200]
            if kind == "L2":
                half = E_JUDGE // 2  # 100: epochs 1-100 vs 101-200 (sec 11.1)
                n_lab = len(judged[0]["sum_abs"])
                lo = [max(r["sum_abs"][k] for r in judged[:half]) for k in range(n_lab)]
                hi = [max(r["sum_abs"][k] for r in judged[half:]) for k in range(n_lab)]
                bound = len(items200) * DEPOSIT
                cyc = all(h <= lo_k + bound for h, lo_k in zip(hi, lo, strict=True))
                out["verdict"] = ("SOLVED" if right200 else "NOT SOLVED") + (
                    ", CYCLING" if cyc else ", GROWTH"
                )
                out.update({"bound": bound, "max_1_100": lo, "max_101_200": hi})
            else:  # C1
                out["verdict"] = (
                    "CONSTANT 2/4"
                    if len(set(out["answers_200"])) == 1 and out["right_200"] == 2
                    else "OTHER"
                )
            out["rows"] = judged
        out["cone"] = _cone(a, pid, seed)
        out["faults"] = [
            f"epoch {r['epoch']}: clip share not 0"
            for r in out["rows"]
            if r["share_at_clip"] != 0.0
        ] + (
            [
                f"feedback kinds {r['feedback_kinds']}"
                for r in out["rows"]
                if rule and r["feedback_kinds"] not in ([], ["str"])
            ]
        )
        return out


def job_rr2(seed, port):
    from snn_data_lake.readout.posed_problem import held_out_check

    d1 = _d1()
    with _home(port=port) as b:
        p1 = _bind(b, "ii.twin", seed, "RSTDP_D", RULE, first=10)
        solved_at = None
        min_lead, right_x4_at = None, None
        for e in range(1, E_L1 + 1):  # A1 item 1: cap 400; item 4: solved stays at the D1 floor
            _teach(b, p1, "ii.twin", seed, 1, start=e - 1)
            _, items = _read(b, "ii.twin", seed)
            min_lead = min(i["lead"] for i in items)
            if right_x4_at is None and all(i["got"] == i["want"] for i in items):
                right_x4_at = e  # reported beside (B's losing (c)); never the solved predicate
            if all(i["got"] == i["want"] and i["lead"] >= d1 for i in items):
                solved_at = e
                break
        out = {
            "kind": "RR2",
            "seed": seed,
            "brain": "port" if port else "plain",
            "p1_solved_at": solved_at,
            "p1_right_x4_at": right_x4_at,
            "p1_min_lead": min_lead,
        }
        if solved_at is None:
            return {
                **out,
                "verdict": f"VOID (P1 not at the D1 floor by {E_L1}; P1 min lead {min_lead:.6f})",
            }
        h1 = b.held_output_record("ii.twin")
        checks = []
        # INSTRUMENT FAULT fix (run 1, disclosed): a port Brain appends units in id order, so later
        # problems take ids above P1's (10-11); the plain Brain uses the same ids
        for pid, first in (("ii.xor", 20), ("c1d", 30)):
            a = _bind(b, pid, seed, "RSTDP_D", RULE, first=first)
            _teach(b, a, pid, seed, E_OTHER)
            checks.append({"after": pid, "check": held_out_check(b, "ii.twin", h1)})
        verdicts = [c["check"] for c in checks]
        out["checks"] = checks
        v = "LOSS" if any("MOVED" in str(x) for x in verdicts) else verdicts[-1]
        out["verdict"] = f"{v} (P1 min lead {min_lead:.6f} at solve, D1 {d1:.7f})"
        out["label"] = "retention result" if port else "near-true by construction (F5)"
        return out


def job_rr3(seed):
    from snn_data_lake.readout.posed_problem import held_out_check

    with _home() as b:
        old = _bind(b, "ii.xor", seed, "RSTDP_D", None, first=0)
        _teach(b, old, "ii.xor", seed, E_RR3)
        h0 = b.held_output_record("ii.xor")
        new = _bind(b, "ii.twin", seed, "RSTDP_D", RULE, first=10)
        _teach(b, new, "ii.twin", seed, E_OTHER)
        return {"kind": "RR3", "seed": seed, "verdict": held_out_check(b, "ii.xor", h0)}


def job_l3(seed, start):
    import alpha_path_learnability as apl
    import alpha_reader_margin as arm_mod

    d1 = _d1()
    # INSTRUMENT FAULT fix 2 (disclosed): a worker reused for a second L3 job held the substituted
    # one_run; the substitution always starts from the module's ORIGINAL function, kept on first use
    orig = vars(arm_mod).setdefault("_prr_original_one_run", arm_mod.one_run)
    src = inspect.getsource(orig)
    old = '== ("label_1a" if m_r is None else "label_1a_margin")'
    assert src.count(old) == 1, "reader-margin driver changed: L3 substitution refused"
    ns = vars(arm_mod)
    exec(compile(src.replace(old, f'== "{RULE}"'), "alpha_reader_margin.one_run[L3]", "exec"), ns)
    arm_mod.ARMS = {"d1": d1}

    def q_factory(labels, seed_, start_, arm):
        import alpha_learnability as base

        f = base.q_factory(labels, seed_, start_)
        f["units"][0]["out"] = [1.0 if k == "GOAL" else 0.0 for k in labels]
        from snn_data_lake.readout.posed_problem import teach_cap_for

        cap = teach_cap_for(f["problem_id"], f["seed"])  # item 3, after the run
        return {**f, "reader_teach": RULE, "m_r": d1, "teach_cap": cap}

    arm_mod.q_factory = apl.q_factory = q_factory
    r = ns["one_run"]((seed, start, "d1"))
    return {"kind": "L3", **r}


def _run(job):
    name, fn, args = job
    return name, fn(*args)


def jobs(seeds):
    import alpha_learnability as base

    out = []
    for s in seeds:
        for arm in ARMS:
            out.append((f"L1-{s}-{arm}", job_part, ("L1", "ii.twin", s, arm, RULE)))
            out.append((f"L2-{s}-{arm}", job_part, ("L2", "ii.xor", s, arm, RULE)))
        for pid in ("ii.twin", "ii.xor"):
            out.append((f"C1-{s}-{pid}", job_part, ("C1", pid, s, "RSTDP_BRAIN", None)))
        for st in base.STARTS:
            out.append((f"L3-{s}-{st}", job_l3, (s, st)))
        out.append((f"RR2-{s}-plain", job_rr2, (s, False)))
        out.append((f"RR2-{s}-port", job_rr2, (s, True)))
        out.append((f"RR3-{s}", job_rr3, (s,)))
    return out


def dev(out):
    """C1-dev: the why-look protocol (seed 0, item order, 200 epochs, feed 0.0) on this build,
    RSTDP_BRAIN unmarked, compared with the recorded why-look rows (answers, first_all_right,
    |w| norms)."""
    import alpha_parts_whylook as why

    root = pathlib.Path(__file__).resolve().parents[1]
    rows = json.loads(
        (
            root / "specs/022-unified-brain-arc/evidence/g10-alpha-parts-whylook/rows.json"
        ).read_text()
    )
    res = []
    for pid in ("ii.xor", "ii.twin"):
        got = why.run(pid, "RSTDP_BRAIN", 0.0)
        (want,) = [
            r for r in rows if r["pid"] == pid and r["arm"] == "RSTDP_BRAIN" and r["feed"] == 0.0
        ]
        res.append({"pid": pid, "equal": got == want})
    pathlib.Path(out).write_text(json.dumps(res, indent=1) + "\n")
    print(json.dumps(res))


def main(outdir):
    outdir = pathlib.Path(outdir)
    outdir.mkdir(exist_ok=True)
    todo = [j for j in jobs(SEEDS) if not (outdir / f"{j[0]}.json").exists()]
    with multiprocessing.get_context("spawn").Pool(4) as pool:
        for name, r in pool.imap_unordered(_run, todo):
            (outdir / f"{name}.json").write_text(
                json.dumps(r, indent=1, sort_keys=True, default=str) + "\n"
            )
            print(name, r.get("verdict"), flush=True)


def smoke(outdir):
    """Instrument smoke on dev seed 0 (spent by the why-look; no claimed seed), 3/2/2/2 epochs:
    every job kind runs end to end. Nothing here is a result."""
    global E_JUDGE, E_HELD, E_OTHER, E_RR3, E_L1
    E_JUDGE, E_HELD, E_OTHER, E_RR3, E_L1 = 3, 2, 2, 2, 4
    outdir = pathlib.Path(outdir)
    outdir.mkdir(exist_ok=True)
    for name, fn, args in jobs((0,)):
        if name.startswith("L3"):
            continue  # L3 = the spent reader-margin driver's body, proven by its own run
        r = fn(*args)
        (outdir / f"{name}.json").write_text(
            json.dumps(r, indent=1, sort_keys=True, default=str) + "\n"
        )
        print(name, r.get("verdict"), r.get("faults"), flush=True)


if __name__ == "__main__":
    if sys.argv[1] == "--dev":
        dev(sys.argv[2])
    elif sys.argv[1] == "--smoke":
        smoke(sys.argv[2])
    else:
        main(sys.argv[1])
