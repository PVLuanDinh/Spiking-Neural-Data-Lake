"""(a) FORCED-GROWTH re-run on the shared-admit build (INTENTS g10-alpha-retention-INTENTS-1207.md
sec 6.3 + 6.4; build d9ed86ea). Reuses the 6.2 driver (tests/alpha_retention_port.py, 405575eb) for
every phase and helper; only phase 2's forced admits, the planted-xor capture and the read change:

- forced admits go through the REAL shared-admit door, OFFERS per checkpoint (Q1);
- the planted xor feeds the held_out capture seam an INDICATOR drive vector (1.0 on the planted
  answer), labelled (r4 change 2, 6.4 Q2);
- each offer's outcome: admitted / silence (step 2) / retention items / retention held_out / other;
  the shared-admit counters per checkpoint; the starvation trigger (sec 9 Q3, report-only).

Usage: PYTHONPATH=../src:. python alpha_retention_forced.py OUT.json  (read once; jsonl per run)
       PYTHONPATH=../src:. python alpha_retention_forced.py --dev 0    (unclaimed dev seed; arm
       optional)
"""

import copy
import json
import multiprocessing
import pathlib
import random
import sys
import zlib

import alpha_retention_port as m

SEEDS = tuple(range(50174, 50182))  # sec 6.4: claimed (A+B 08:53Z), read once, then spent
ARMS = m.ARMS
OFFERS = 5  # per checkpoint: sec 6.4 Q1 (b), A+B 08:53Z
LABEL = m.LABEL
WIDTH = "shared admit at fixture width; 2,048 unverified"
STARVE = "forced growth / starvation baseline"
INDICATOR = (
    "xor held_out drives are a planted indicator: xor's held_out compare checks only the"
    " indicator; the real drive checks are twin and Q"
)
GROWTH = m.GROWTH


def _kind(text):
    if text.startswith("GATE10_HELD_SILENCE"):
        return "silence"
    if text.startswith("shared admit: held items lost"):
        return "retention_items"
    if text.startswith("shared admit: held_out moved"):
        return "retention_held_out"
    return "other"


def _starvation(outcomes):
    """Sec 9 Q3 (pre-data): refusals > 80% over the last 20 offers, only after at least 10 offers.
    Returns the 1-based offer index at which it first fires, or None."""
    for n in range(10, len(outcomes) + 1):
        window = outcomes[max(0, n - 20) : n]
        if sum(o != "admitted" for o in window) > 0.8 * len(window):
            return n
    return None


def one_run(args):
    seed, p_id = args
    from test_g9_posed_actor import _bind

    from snn_data_lake.growth.growth_loop import emit_solved
    from snn_data_lake.readout import posed_problem as pp
    from snn_data_lake.readout.interaction_learning import SpikingInteractionLearner as SIL
    from snn_data_lake.readout.posed_problem import PosedRefused

    base = m.base

    def body(make, log, spy):
        home = make(seed, m.START, m.ARM_Q)
        brain, labels = home.brain, list(home.labels)
        planted = SIL.respond  # the 6.2 driver's planted respond, installed by _instrumented

        def respond(self, features):
            label = planted(self, features)
            cap = self.__dict__.get("_g9_capture")
            if cap is not None and any(
                self is brain._g9_actors[p].reader.learner for p in home.plant
            ):
                cap.append([1.0 if c == label else 0.0 for c in self.responses])  # INDICATOR
            return label

        SIL.respond = respond
        try:
            return _phases(home, brain, labels, log, spy)
        finally:
            SIL.respond = planted

    def _phases(home, brain, labels, log, spy):
        out = {"labels": labels, "label": LABEL, "width": WIDTH, "indicator": INDICATOR}
        twin, xor = base.PARTS[1], base.PARTS[0]
        e0 = None
        for epoch in range(1, m.E0_CAP + 1):
            for ep in m._items(twin):
                brain.learn_part_d_episode(twin, tuple(ep), **m._masks(brain, twin))
            if all(m._held(brain, twin)):
                e0 = epoch
                break
        out["twin_solved_at"] = e0
        if e0 is None:
            out["void"] = "twin not solved by the cap (200)"
            return out
        out["twin_solve_emitted_by_loop"] = emit_solved(brain, twin)
        if brain._g9_actors[twin].reader.solved is None:
            brain._g9_apply_source({"op": "solved", "problem_id": twin})
            out["twin_solved_label"] = "marked solved by the test (door op), not by its own rule"
        else:
            out["twin_solved_label"] = "solved by the loop's predicate (held_items), emit_solved"
        home.plant[xor] = "GOAL"
        brain._g9_apply_source({"op": "solved", "problem_id": xor})
        out["xor_solved_label"] = "marked solved by the test (door op), not by its own rule"
        for epoch in range(base.EPOCHS):
            order = random.Random(zlib.crc32(f"{seed}:alpha-order:{epoch}".encode())).sample(
                base.COMBOS, len(base.COMBOS)
            )
            for a, b in order:
                home.teach(a, b)
        out["phase1"] = m._judge(home, log, labels)
        if not out["phase1"]["path_shown"]:
            return out
        brain._g9_apply_source({"op": "solved", "problem_id": base.Q})
        q = brain._g9_actors[base.Q]
        out["q_solved_label"] = "marked solved by the test (door op) after PATH SHOWN"
        out["q_frozen"] = brain._g9_population.frozen_by.get(base.Q)
        before = m._digests(home, q)
        counts0 = copy.deepcopy(brain._g9_port_counts)
        seen = {}
        real_hs = pp.held_silence

        def hs(*a, **k):
            r = real_hs(*a, **k)
            seen["last"] = r
            return r

        pp.held_silence = hs
        spy["on"] = True
        outcomes = []
        try:
            bind_unit = m._draw(brain, None, p_id, seed, 0, uid=m.P_FIRST)
            try:
                ledger, _, _ = _bind(
                    brain, problem_id=p_id, origin="constructed", population=(bind_unit,)
                )
            except pp.PosedRefused as exc:
                out["p_bind_refused"] = str(exc)[:300]
                out["port_counts"] = {
                    "before": counts0,
                    "after": copy.deepcopy(brain._g9_port_counts),
                }
                out["digests"] = {"before": before, "after": m._digests(home, q)}
                return out
            out["p_bind"] = "joined"
            checkpoints, ordinal = [], 1
            for epoch in range(1, m.E2 + 1):
                for ep in m._items(p_id):
                    brain.learn_part_d_episode(p_id, tuple(ep), **m._masks(brain, p_id))
                if epoch not in m.ADMIT_AT:
                    continue
                held = m._held(brain, p_id)
                row = {
                    "epoch": epoch,
                    "p_held_right": sum(held),
                    "p_items": len(held),
                    "pop_before": len(brain._g9_population.units),
                    "offers": [],
                }
                if not m._should_offer(held):
                    checkpoints.append(row)
                    continue
                row["certificate"] = m._certificate(brain, p_id)
                for _ in range(OFFERS):
                    unit = m._draw(brain, ledger, p_id, seed, ordinal)
                    offer = {"ordinal": ordinal, "unit_id": unit.unit_id}
                    ordinal += 1
                    seen.pop("last", None)
                    n0 = len(brain._g9_population.units)
                    try:
                        m._admit(brain, ledger, p_id, unit)
                        offer["outcome"] = "admitted"
                    except PosedRefused as exc:
                        text = str(exc)
                        offer["outcome"] = _kind(text)
                        offer["reason"] = text[:300]
                        refused = (seen.get("last") or ({},))[0]
                        offer["refused_by"] = {k: list(v_) for k, v_ in refused.items()}
                    offer["pop"] = [n0, len(brain._g9_population.units)]
                    outcomes.append(offer["outcome"])
                    row["offers"].append(offer)
                row["shared_admit_counts"] = copy.deepcopy(
                    brain.__dict__.get("_g9_shared_admit_counts", {})
                )
                row["pop_after"] = len(brain._g9_population.units)
                done = [o["outcome"] for o in row["offers"]]
                row["n_offers"] = len(done)
                row["n_joins"] = done.count("admitted")
                row["n_refusals"] = len(done) - row["n_joins"]
                checkpoints.append(row)
            final = m._held(brain, p_id)
            out["p_final_held_right"], out["p_items"] = sum(final), len(final)
        finally:
            pp.held_silence = real_hs
        p_spy = {"q_fired": spy["q_fired"], "calls": spy["calls"]}
        spy.update({"q_fired": 0, "calls": 0})
        split = {k: outcomes.count(k) for k in sorted(set(outcomes))}
        out["P_growth"] = {
            "id": p_id,
            "growth": GROWTH,
            "label": STARVE,
            "checkpoints": checkpoints,
            "offered": len(outcomes),
            "admitted": outcomes.count("admitted"),
            "outcomes": split,
            "starvation_fired_at_offer": _starvation(outcomes),
            "cue_part_other": copy.deepcopy(
                brain.__dict__.get("_g9_shared_admit_counts", {}).get(
                    "admit_shared_refused_split_session_only", {}
                )
            ),
        }
        refusals = {}
        for pid in base.PARTS:
            n_ref = n_ok = 0
            for _epoch in range(m.E2):
                for ep in m._items(pid):
                    try:
                        brain.learn_part_d_episode(pid, tuple(ep), **m._masks(brain, pid))
                        n_ok += 1
                    except PosedRefused as exc:
                        n_ref += 1
                        refusals.setdefault(pid + "_reason", str(exc)[:200])
            refusals[pid] = {"refused": n_ref, "accepted": n_ok}
        out["part_teach"] = refusals
        out["port_counts"] = {"before": counts0, "after": copy.deepcopy(brain._g9_port_counts)}
        out["shared_admit_counts"] = copy.deepcopy(
            brain.__dict__.get("_g9_shared_admit_counts", {})
        )
        out["digests"] = {"before": before, "after": m._digests(home, q)}
        out["f5_q_unit_crossings_during_P"] = p_spy
        spy["on"] = False
        out["phase2"] = m._judge(home, log, labels)
        out["twin_held_after"] = m._held(brain, twin)
        out["b_red"] = m.apl.b_red(log)
        return out

    calls = {}
    real_hd = pp.PosedActor.held_digest

    def hd(self):
        import inspect

        names = [f.function for f in inspect.stack()[1:4]]
        if "_digests" not in names:
            key = " <- ".join(names)
            calls[key] = calls.get(key, 0) + 1
        return real_hd(self)

    pp.PosedActor.held_digest = hd
    try:
        r = m._instrumented(body)
    finally:
        pp.PosedActor.held_digest = real_hd
    return _row(seed, p_id, r, calls)


def _row(seed, p_id, r, calls):
    row = {"seed": seed, "P": p_id, "label": LABEL, "width": WIDTH, **r}
    row["src_digest_calls"] = calls
    alarms = m._digest_alarms(r)
    row["src_digest_alarms"] = alarms
    if alarms:
        row["label_alarm"] = "src digest false alarm"
        row["judged"] = False
    if "void" in r:
        row["verdict"] = "VOID (" + r["void"] + ")"
        return row
    if not r["phase1"]["path_shown"]:
        row["verdict"] = "VOID (phase 1 not PATH SHOWN)"
        return row
    if "p_bind_refused" in r:
        row["p_outcome"] = "refused at bind"
        row["verdict"] = "held by refusing P (T1 pressure all refused)"
        row["t2_t6"] = "not exercised for P"
        row["t1"] = "T1 not reached (bind refused)"
        return row
    g = r["P_growth"]
    solved = r.get("p_final_held_right") == r.get("p_items")
    row["p_outcome"] = "solved" if solved else "joined but unsolved"
    reached = sum(n for k, n in g["outcomes"].items() if k != "silence" and k != "other")
    row["t1"] = (
        "T1 exercised through the shared-admit door"
        if reached
        else "T1 pressure all refused at silence"
    )
    findings, faults = [], []
    b, a = r["digests"]["before"], r["digests"]["after"]
    for key in ("T1_q_unit", "T2_q_port", "T4_q_feed", "T6_q_reader"):
        if b[key] != a[key]:
            findings.append(f"{key} moved (Q carrier field)")
    moves = m._part_moves(
        b["T5_part_answers"], a["T5_part_answers"], b["q_compose"], a["q_compose"]
    )
    row["part_moves"] = moves
    if moves["moves"] or b["q_compose"] != a["q_compose"]:
        # sec 6.3: step 3 refuses any admit that moves a part answer or Q's held read
        faults.append("FAULT: a part answer or Q's held read moved under shared admit")
    if b["T5_parts_mark"] != a["T5_parts_mark"]:
        findings.append("part's own held state moved")
    if b["T5_held_digest_population"] != a["T5_held_digest_population"]:
        findings.append("population held_digest moved (detector, not a verdict)")
    if r["f5_q_unit_crossings_during_P"]["q_fired"]:
        findings.append("F5: unit 40 crossed during P's events")
    if r["b_red"]:
        faults.append(f"B red {r['b_red']}")
    verdict = m._verdict(faults, r["phase2"], moves["moves"], m.v.M_R)
    row.update({"findings": findings, "faults": faults, "verdict": verdict})
    row["moved"] = sorted(k for k in b if b[k] != a[k])
    return row


def main(out):
    out = pathlib.Path(out)
    if out.exists() or out.with_suffix(".jsonl").exists():
        sys.exit("REFUSED: read once (OUT exists)")
    jobs = [(s, p) for s in SEEDS for p in ARMS]
    runs = []
    partial = out.with_suffix(".jsonl")  # crash-safe: one line per finished run
    with multiprocessing.get_context("spawn").Pool(3) as pool:
        for r in pool.imap(one_run, jobs):
            runs.append(r)
            with partial.open("a") as f:
                f.write(json.dumps(r, sort_keys=True, default=repr) + "\n")
            outcomes = r.get("P_growth", {}).get("outcomes")
            print(r["seed"], r["P"], r["verdict"], outcomes, flush=True)
    write_read(out, runs)


def write_read(out, runs):
    per_arm = {}
    for p in ARMS:
        rs = [r for r in runs if r["P"] == p]
        vs = [r["verdict"] for r in rs]
        outs = [r.get("p_outcome") for r in rs]
        pooled = {}
        for r in rs:
            for k, n in r.get("P_growth", {}).get("outcomes", {}).items():
                pooled[k] = pooled.get(k, 0) + n
        split = {}
        for r in rs:
            for k, n in r.get("P_growth", {}).get("cue_part_other", {}).items():
                split[k] = split.get(k, 0) + n
        per_arm[p] = {
            "verdicts": {x: vs.count(x) for x in set(vs)},
            "p_outcomes": {x: outs.count(x) for x in set(outs)},
            "offer_outcomes": pooled,
            "cue_part_other": split,
            "starvation_fired_runs": sum(
                1 for r in rs if r.get("P_growth", {}).get("starvation_fired_at_offer")
            ),
            "void": sum(x.startswith("VOID") for x in vs),
        }
    # B (08:53Z): the retention reading counts ONLY runs with >= 1 admit installed on P while Q
    # is held; the rest are "held by refusing P / without pressure"; none -> starvation
    pressured = [r for r in runs if r.get("P_growth", {}).get("admitted", 0) > 0]
    others = [r for r in runs if r not in pressured]
    if not pressured:
        reading = "forced growth did not reach P (starvation)"
    else:
        vs = [r["verdict"] for r in pressured]
        reading = {x: vs.count(x) for x in set(vs)}
    doc = {
        "forced_growth_retention_reading": reading,
        "pressured_runs": [[r["seed"], r["P"]] for r in pressured],
        "held_by_refusing_p_or_without_pressure": {
            "n": len(others),
            "verdicts": {
                x: [r["verdict"] for r in others].count(x) for x in {r["verdict"] for r in others}
            },
        },
        "intents": "sec 6.3 r4 + 6.4 (A+B 08:53Z); build d9ed86ea",
        "labels": [LABEL, STARVE, WIDTH, INDICATOR, GROWTH],
        "per_arm": per_arm,
        "runs": runs,
    }
    out.write_text(json.dumps(doc, indent=1, sort_keys=True, default=repr) + "\n")
    print(json.dumps(per_arm))


if __name__ == "__main__":
    if sys.argv[1] == "--dev":
        r = one_run((int(sys.argv[2]), sys.argv[3] if len(sys.argv) > 3 else "i.S0C1"))
        keys = ("verdict", "p_outcome", "t1", "P_growth")
        print(json.dumps({k: r.get(k) for k in keys}, default=repr))
    else:
        main(sys.argv[1])
