"""G10 alpha (a) RETENTION RE-CUT on the port Brain (INTENTS specs/022-unified-brain-arc/evidence/
g10-alpha-retention-INTENTS-1207.md sec 6 r3 + A+B 06:18Z folds; build f73e1910).

Label on every quote: "one part real (twin, label arm), one planted (xor); T5 tested for twin only".

Per seed and arm (P = i.S0C0, P' = i.S0C1 beside): one throwaway multi_problem_port Brain; ii.xor
(planted, units 0-1), ii.twin (REAL, RSTDP_D label arm, units 10-11) and Q = c1d (unit 40, (c)'s
q_factory) in ONE population. Phase 0: twin taught on its own path until the loop's solved predicate
holds (growth_loop.held_items all right), cap 200 epochs (else VOID), then growth_loop.emit_solved;
xor "marked solved by the test (door op), not by its own rule". Phase 1: (c)'s plain S-high run to
epoch 40 with twin's REAL answers; PATH SHOWN enters phase 2; Q "marked solved by the test (door op)
after PATH SHOWN" (S4 freezes unit 40). Phase 2 (Q not taught): P binds ONE unit in the grower's
draw shape (preflight finding: the fixture _bind's generic units fire on Q and are refused; a bind
refusal is a verdict) and is taught 40 epochs;
"forced growth (threat test), not a certificate decision": at epochs 10/20/30/40, if P's held
read is not right x4, ONE candidate in the grower's draw shape is offered through the
door's admit op, the branch K certificate read beside. Then plain teaching attempted on each
part (refusals counted). Then Q's reads, F5 spikes, T1-T6. Read once.

Usage (cloud scratch only, never a live home):
    SNDL_R2_CHILD_DEADLINE_NS=... PYTHONPATH=src:tests python tests/alpha_retention_port.py OUT.json
"""

import copy
import hashlib
import json
import multiprocessing
import pathlib
import random
import sys
import zlib

import alpha_learnability as base
import alpha_learned_vote as v  # installs (c)'s q_factory (label_1a_margin, m_r) on apl
import alpha_path_learnability as apl

SEEDS = tuple(range(50166, 50174))  # INTENTS sec 6 claim (A+B 06:18Z): 8, read once, then spent
ARMS = ("i.S0C0", "i.S0C1")  # P (primary) and P' (beside)
ARM_Q, START = "plain", "S-high"
E0_CAP, E2 = 200, 40
ADMIT_AT = (10, 20, 30, 40)
P_FIRST = 50  # P's units (ids above Q's 40: port append order)
LABEL = "one part real (twin, label arm), one planted (xor); T5 tested for twin only"
GROWTH = "forced growth (threat test), not a certificate decision"


def _h(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True, default=repr).encode()).hexdigest()[:16]


def _masks(brain, pid):
    a = brain._g9_actors[pid]
    return {
        "neuron_mask": [True] * len(a.reader.learner.neurons),
        "return_mask": [True] * len(a.port.rows),
        "return_neutered": False,
    }


def _items(pid):
    from snn_data_lake.readout.taught_problems import PROBLEMS

    return list(next(iter(PROBLEMS[pid].teach_epochs(0, 1))))


def _part_mark(actor):
    """A part's OWN held-read state (why-look 07:10Z: held_digest digests the whole shared
    population, so another actor's join moves it with no answer moved = detector defect): learner
    weights, solved stamp, return-port rows that target the part's own units, its own units, its
    own feed columns and the reservoir fork's post-reset fingerprint."""
    from snn_data_lake.readout.posed_problem import reservoir_fork, unit_rows

    own = set(actor.segment_ids())
    port = getattr(actor.reader, "return_port", None)
    rows = (
        []
        if port is None
        else [port.weights[k] for k, r in enumerate(port.rows) if r["target"] in own]
    )
    pool = reservoir_fork(actor.reader.reservoir_of())
    pool.reset_carriers()
    pool.count = 0
    return _h(
        [
            actor.reader.learner._snapshot(),
            actor.reader.solved,
            rows,
            unit_rows(actor.segment_units()),
            actor.segment_feed(),
            pool.fingerprint(),
        ]
    )


def _part_answers(brain, pid):
    """The part's held answer on every taught item (read_held, learning off, rolled back)."""
    a = brain._g9_actors[pid]
    return [a.read_held([[t.text, t.role, None] for t in ep]) for ep in _items(pid)]


def _should_offer(held):
    """A+B 06:59Z item 4: a forced admit is offered only while P's held read is not all right."""
    return not all(held)


def _part_moves(before, after, q_before, q_after):
    """Per-item answer changes of each part, with Q's composite reads before/after beside."""
    moves = []
    for pid in before:
        for k, (x, y) in enumerate(zip(before[pid], after[pid], strict=True)):
            if x != y:
                moves.append({"part": pid, "item": k, "old": x, "new": y})
    return {"moves": moves, "q_compose_before": q_before, "q_compose_after": q_after}


def _verdict(faults, p2, moves, m_r):
    """A+B 06:59Z (B): RETAINED needs Q's held reads >= m_r AND every part's held answers
    unchanged; a moved part reads NOT RETAINED (part moved)."""
    if faults:
        return "INSTRUMENT FAULT"
    if moves:
        return "NOT RETAINED (part moved)"
    if p2["right_x4"] and p2["polytope_inside"] and p2["spikes_right"]:
        return "RETAINED" if p2["min_lead"] >= m_r else "BELOW FLOOR"
    return "NOT RETAINED"


DIGEST_REFUSAL_MARKS = (
    "digest",
    "BEHAVIOUR_CHANGED",
    "changed since its solving",
    "composite held items changed",
)


def _digest_alarms(r):
    """Every refusal text in a run that names a digest-keyed check (A+B 07:13Z); a run with one is
    labelled "src digest false alarm" and is not judged on the outcome it touched."""
    texts = [r.get("p_bind_refused") or ""]
    for c in (r.get("P_growth") or {}).get("checkpoints", []):
        texts.append(c.get("reason") or "")
    for k, v_ in (r.get("part_teach") or {}).items():
        if k.endswith("_reason"):
            texts.append(v_)
    return [t for t in texts if any(m_ in t for m_ in DIGEST_REFUSAL_MARKS)]


def _held(brain, pid):
    from snn_data_lake.growth.growth_loop import held_items
    from snn_data_lake.readout.taught_problems import PROBLEMS

    return list(held_items(brain, PROBLEMS[pid], 0))


def _certificate(brain, pid):
    from snn_data_lake.growth import capacity_certificate as cc

    a = brain._g9_actors[pid]
    eps = _items(pid)
    r = a.posed_keys([[(t.text, t.role, None) for t in ep] for ep in eps])
    d = cc.diagnose_posed(
        a.reader.learner,
        r["keys"],
        r["turns"],
        tuple(ep[-1].label for ep in eps),
        units=tuple(a.units),
        digests=r["digests"],
        arm=a.reader.arm,
        teach_mask=[True] * len(a.reader.learner.neurons),
    )
    return {"kind": d.kind, "why": (d.log or {}).get("why")}


def _draw(brain, ledger, pid, seed, ordinal, uid=None):
    """ONE candidate in the grower's draw shape (growth_loop.GrowthLoop.grown_source):
    trace_train on P's taught items through the chat learner's encode, w0 0.1, theta 1.0,
    window 12, tau 8.0, eta 0.05, 20 epochs, stream key candidate_stream_key(seed, pid, ordinal);
    sign -1; out born 0 (constructed part, labelled: the draw is the grower's, the admission is
    the door's)."""
    from snn_data_lake.growth.grown_code import GrownUnit
    from snn_data_lake.growth.growth_loop import (
        candidate_stream_key,
        label_probabilities,
        trace_train,
    )
    from snn_data_lake.readout.interaction_learning import text_features
    from snn_data_lake.readout.taught_problems import Reader

    learner = brain.brain._ixn
    reader = Reader(learner, history=False)
    items = []
    for ep in _items(pid):
        ranks = tuple(learner.encode(text_features(reader.text(ep), learner.n_in)))
        drives = [learner._drive(n, list(ranks)) for n in learner.neurons]
        onehot = [1.0 if c == ep[-1].label else 0.0 for c in learner.responses]
        items.append((ranks, onehot, label_probabilities(drives)))
    key = candidate_stream_key(seed, pid, ordinal)
    row = trace_train([0.1] * learner.n_in, 1.0, 12, 8.0, items, 0.05, 20, seed=key)
    if uid is None:
        uid = max(ledger.next_unit_id(), max(u.unit_id for u in brain._g9_population.units) + 1)
    return GrownUnit(uid, row, 1.0, 12, -1, (0.0,) * len(learner.responses))


def _admit(brain, ledger, pid, unit):
    """The door's admit op, as test_g9_posed_actor._admit drives it; `unit` is the candidate."""
    from snn_data_lake.growth.growth_loop import make_admission
    from snn_data_lake.growth.placement import DENSITY_FIXTURE_PER_MM2
    from snn_data_lake.readout.posed_problem import unit_rows

    actor = brain._g9_actors[pid]
    admission = make_admission(
        site=(0.5 / 14, 1.5 / 4),
        centre_um=(0.0, 0.0),
        density_per_mm2=DENSITY_FIXTURE_PER_MM2,
        seed=9000,
    )
    batch = ledger.next_batch_id()
    labels, ticket = admission(
        (unit,), pid, batch, resolve_problem=lambda p: p == pid, known_unit=ledger.known_unit
    )
    ledger.record_units((unit,), labels, pid, batch)
    ledger.record_spend(pid, 1, 1)
    seg = actor.segment_units()
    attachments = copy.deepcopy(actor.factory["attachments"]) + [
        {
            "source": label,
            "target": unit.unit_id,
            "sign": 1,
            "weight": 0.2,
            "delay": 0,
            "receipt": "2" * 64,
        }
        for label in actor.reader.labels
    ]
    brain._g9_apply_source(
        {
            "op": "admit",
            "problem_id": pid,
            "units": unit_rows((*seg, unit)),
            "birth_rows": list(ledger.birth_records().values()),
            "w_feed": [row + [0.0] for row in actor.segment_feed()],
            "attachments": attachments,
        },
        ticket=ticket,
    )
    return ticket.consumed


def _digests(home, q):
    from snn_data_lake.readout.posed_problem import unit_rows

    brain = home.brain
    pool = q.reader.reservoir_of()
    w = q.port.weights
    keyed = [k for k, r in enumerate(q.port.rows) if r["target"] in set(q.segment_ids())]
    return {
        "T1_q_unit": _h(unit_rows(q.segment_units())),
        "T2_q_port": _h([w[k] for k in keyed]),
        "T3_pool": _h(pool.fingerprint()),
        "T3_pool_n": pool.n,
        "T4_q_feed": _h(q.segment_feed()),
        "T5_parts_mark": {p: _part_mark(brain._g9_actors[p]) for p in base.PARTS},
        "T5_part_answers": {p: _part_answers(brain, p) for p in base.PARTS},
        "T5_held_digest_population": [brain._g9_actors[p].held_digest() for p in base.PARTS],
        "T6_q_reader": _h(q.reader.learner._snapshot()),
        "q_held_digest": q.held_digest(),
        "q_compose": {f"{a}+{b}": home.compose(a, b) for a, b in base.COMBOS},
    }


class PortHome(apl.Home):
    """apl.Home on a port Brain: xor planted, twin REAL (RSTDP_D); twin's item for a combo is one
    whose taught label is that answer, read for real (never planted)."""

    def __init__(self, brain, seed, start, arm):
        from test_g9_posed_actor import _bind

        from snn_data_lake.readout.taught_problems import PROBLEMS

        self.brain, self.plant = brain, {}
        _bind(brain, problem_id=base.PARTS[0], first=0, origin="constructed")
        _bind(brain, problem_id=base.PARTS[1], first=10, origin="constructed", arm="RSTDP_D")
        self.labels = tuple(brain.brain._ixn.responses)
        brain.bind_part_d_reader(apl.q_factory(self.labels, seed, base.STARTS[start], arm))
        assert brain._r2_fault is None
        self.q = brain._g9_actors[base.Q]
        self.q_ep = next(iter(PROBLEMS[base.Q].teach_epochs(0, 1)))[0]
        self.part_eps = {pid: next(iter(PROBLEMS[pid].teach_epochs(0, 1)))[0] for pid in base.PARTS}
        self.twin_by = {}
        for ep in _items(base.PARTS[1]):
            self.twin_by.setdefault(ep[-1].label, ep)

    def part_episode(self, pid, label):
        return self.part_eps[pid] if pid == base.PARTS[0] else self.twin_by[label]

    def parts_read(self, a, b):
        from snn_data_lake.readout.taught_problems import Turn

        events = []
        self.plant[base.PARTS[0]] = a  # xor planted; twin never
        for pid, label in zip(base.PARTS, (a, b), strict=True):
            turns = tuple(Turn(t.text, t.role, None) for t in self.part_episode(pid, label))
            self.brain.read_part_d_episode(pid, turns, **self.masks(pid))
            events.append(self.brain._g9_actors[pid].last_event_id)
        return events

    def compose(self, a, b):
        """Q's held read through compose_held_read (xor planted a, twin's real item for b)."""
        self.plant[base.PARTS[0]] = a
        pts = [
            [[t.text, t.role, None] for t in self.part_episode(pid, lab)]
            for pid, lab in zip(base.PARTS, (a, b), strict=True)
        ]
        q_turns = [[t.text, t.role, None] for t in self.q_ep]
        return self.brain.compose_held_read(base.Q, pts, q_turns)


def _instrumented(fn):
    """apl._instrumented on a PORT Brain with Q's own segment (Q's unit) in every record, plus a spy
    on the latency function counting unit 40's crossings while `spy["on"]` (F5)."""
    from test_multi_problem_port_2b import _port_brain

    from snn_data_lake.growth import grown_code
    from snn_data_lake.growth.grown_code import _drive
    from snn_data_lake.readout import posed_problem as pp
    from snn_data_lake.readout.interaction_learning import SpikingInteractionLearner

    log = []
    state = {"q_event": None, "home": None}
    spy = {"on": False, "q_fired": 0, "calls": 0}
    real_respond, real_effect, real_grown = (
        SpikingInteractionLearner.respond,
        pp.PosedActor._effect_read_teach,
        pp.grown_drives,
    )
    real_lat = grown_code.kept_latencies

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
        (u,) = self.segment_units()
        drives = [_drive(u, ranks, tau, t, afferents=afferents) for t in range(1, u.window + 1)]
        t_fire = next((t for t, x in enumerate(drives, 1) if x >= u.threshold), None)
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
        out = real_grown(units, ranks, tau, t_post_g, afferents, n_labels)
        if state["q_event"] is not None:
            state["q_event"]["grown_calls"].append(
                {"out": list(units[0].out), "value": list(out), "tau": tau, "t_post_g": t_post_g}
            )
        return out

    def lat(units, *args, **kwargs):
        out = real_lat(units, *args, **kwargs)
        if spy["on"]:
            spy["calls"] += 1
            spy["q_fired"] += sum(
                1 for u, t in zip(units, out, strict=True) if u.unit_id == 40 and t is not None
            )
        return out

    SpikingInteractionLearner.respond = planted
    pp.PosedActor._effect_read_teach = effect
    pp.grown_drives = grown
    grown_code.kept_latencies = lat
    try:
        with _port_brain() as (brain, _):

            def make(seed, start, arm):
                state["home"] = PortHome(brain, seed, start, arm)
                return state["home"]

            out = fn(make, log, spy)
            assert brain._r2_fault is None
            return out
    finally:
        SpikingInteractionLearner.respond = real_respond
        pp.PosedActor._effect_read_teach = real_effect
        pp.grown_drives = real_grown
        grown_code.kept_latencies = real_lat
        state["home"] = None


def _judge(home, log, labels):
    """(c)'s judged read (role, exact (2,2) polytope, the unit's spikes, reads, reader leads) on Q's
    segment, plus Q's held read through compose_held_read on the 4 combos."""
    from snn_data_lake.readout.posed_problem import composite_polytope_misses, out_role

    n = len(log)
    reads = [home.read(a, b) for a, b in base.COMBOS]
    finals = log[n:]
    want = [base.and_label(a, b) for a, b in base.COMBOS]
    leads = [v._lead(ev["reader_drives"], labels, w) for ev, w in zip(finals, want, strict=True)]
    (u,) = home.q.segment_units()
    ri = out_role(u.out, apl.M_OUT)
    role = None if ri is None else labels[ri]
    poly = {"GOAL": "AND", "GREET": "NOT_AND"}.get(role)
    idx = {r["source"]: k for k, r in enumerate(home.q.port.rows)}
    p0, p1 = base.PARTS
    x = [
        home.q.port.weights[idx[s]]
        for s in (f"{p0}:GOAL", f"{p1}:GOAL", f"{p0}:GREET", f"{p1}:GREET")
    ]
    inside = spikes = False
    if poly:
        fire = {("GOAL", "GOAL")} if role == "GOAL" else set(base.COMBOS) - {("GOAL", "GOAL")}
        inside = not composite_polytope_misses(x, m=0.031, exact=True, tol=1e-9, role=poly)
        spikes = all(
            (ev["peak"] >= 1.031 - 1e-9) if c in fire else (ev["peak"] <= 0.969 + 1e-9)
            for c, ev in zip(base.COMBOS, finals, strict=True)
        )
    right = reads == want
    composed = [home.compose(a, b) for a, b in base.COMBOS]
    return {
        "reads": reads,
        "right_x4": right,
        "compose_held": composed,
        "compose_right_x4": composed == want,
        "leads": leads,
        "min_lead": min(leads),
        "role": role,
        "x": x,
        "polytope_inside": inside,
        "spikes_right": spikes,
        "path_shown": right and bool(poly) and inside and spikes and min(leads) >= v.M_R,
    }


def one_run(args):
    seed, p_id = args
    from test_g9_posed_actor import _bind

    from snn_data_lake.growth.growth_loop import emit_solved
    from snn_data_lake.readout import posed_problem as pp
    from snn_data_lake.readout.posed_problem import PosedRefused

    def body(make, log, spy):
        home = make(seed, START, ARM_Q)
        brain, labels = home.brain, list(home.labels)
        out = {"labels": labels, "label": LABEL}
        twin, xor = base.PARTS[1], base.PARTS[0]
        # phase 0: twin real, the loop's solved predicate, cap 200
        e0 = None
        for epoch in range(1, E0_CAP + 1):
            for ep in _items(twin):
                brain.learn_part_d_episode(twin, tuple(ep), **_masks(brain, twin))
            if all(_held(brain, twin)):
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
        # phase 1 = (c)'s loop
        for epoch in range(base.EPOCHS):
            order = random.Random(zlib.crc32(f"{seed}:alpha-order:{epoch}".encode())).sample(
                base.COMBOS, len(base.COMBOS)
            )
            for a, b in order:
                home.teach(a, b)
        out["phase1"] = _judge(home, log, labels)
        if not out["phase1"]["path_shown"]:
            return out
        brain._g9_apply_source({"op": "solved", "problem_id": base.Q})
        q = brain._g9_actors[base.Q]
        out["q_solved_label"] = "marked solved by the test (door op) after PATH SHOWN"
        out["q_frozen"] = brain._g9_population.frozen_by.get(base.Q)
        before = _digests(home, q)
        counts0 = copy.deepcopy(brain._g9_port_counts)
        # phase 2 (i): P joins and is taught; forced threat admits
        seen = {}
        real_hs = pp.held_silence

        def hs(*a, **k):
            r = real_hs(*a, **k)
            seen["last"] = r
            return r

        pp.held_silence = hs
        spy["on"] = True
        try:
            # Preflight finding (dev seed 0, disclosed): the fixture _bind's generic units
            # (w_in 0.1 on all 52 lines, theta 0.5) fire on Q's held items and the composite
            # silence judge refuses the bind. P therefore binds ONE unit in the grower's draw
            # shape (ordinal 0; the forced admits continue at 1); a refusal here is reported.
            bind_unit = _draw(brain, None, p_id, seed, 0, uid=P_FIRST)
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
                out["digests"] = {"before": before, "after": _digests(home, q)}
                return out
            out["p_bind"] = "joined"
            checkpoints, ordinal = [], 1
            for epoch in range(1, E2 + 1):
                for ep in _items(p_id):
                    brain.learn_part_d_episode(p_id, tuple(ep), **_masks(brain, p_id))
                if epoch not in ADMIT_AT:
                    continue
                held = _held(brain, p_id)
                row = {
                    "epoch": epoch,
                    "p_held_right": sum(held),
                    "p_items": len(held),
                    "pop_before": None,
                }
                row["pop_before"] = len(brain._g9_population.units)
                if not _should_offer(held):
                    row.update({"offered": 0, "joined": 0, "refused": 0})
                    checkpoints.append(row)
                    continue
                row["certificate"] = _certificate(brain, p_id)
                unit = _draw(brain, ledger, p_id, seed, ordinal)
                ordinal += 1
                seen.pop("last", None)
                comp0 = dict(brain._g9_port_counts["composite_refused_not_silent_session_only"])
                try:
                    _admit(brain, ledger, p_id, unit)
                    row.update({"offered": 1, "joined": 1, "refused": 0, "refused_by": {}})
                except PosedRefused as exc:
                    refused = (seen.get("last") or ({},))[0]
                    row.update(
                        {
                            "offered": 1,
                            "joined": 0,
                            "refused": 1,
                            "refused_by": {k: list(v_) for k, v_ in refused.items()},
                            "reason": str(exc)[:300],
                        }
                    )
                comp1 = brain._g9_port_counts["composite_refused_not_silent_session_only"]
                row["composite_refusals_delta"] = {
                    k: comp1.get(k, 0) - comp0.get(k, 0) for k in comp1
                }
                row["pop_after"] = len(brain._g9_population.units)
                checkpoints.append(row)
            final = _held(brain, p_id)
            out["p_final_held_right"], out["p_items"] = sum(final), len(final)
        finally:
            pp.held_silence = real_hs
        p_spy = {"q_fired": spy["q_fired"], "calls": spy["calls"]}
        assert p_spy["calls"] > 0  # the spy sat on the reads
        spy.update({"q_fired": 0, "calls": 0})
        joined = sum(r.get("joined", 0) for r in checkpoints)
        offered = sum(r.get("offered", 0) for r in checkpoints)
        out["P_growth"] = {
            "id": p_id,
            "growth": GROWTH,
            "checkpoints": checkpoints,
            "offered": offered,
            "joined": joined,
            "refused_for_q": sum(1 for r in checkpoints if base.Q in r.get("refused_by", {})),
            "pressure": "T1 pressure all refused" if offered and not joined else None,
        }
        # phase 2 (ii): plain teaching attempted on each solved part; refusals counted
        refusals = {}
        for pid in base.PARTS:
            n_ref = n_ok = 0
            for _epoch in range(E2):
                for ep in _items(pid):
                    try:
                        brain.learn_part_d_episode(pid, tuple(ep), **_masks(brain, pid))
                        n_ok += 1
                    except PosedRefused as exc:
                        n_ref += 1
                        refusals.setdefault(pid + "_reason", str(exc)[:200])
            refusals[pid] = {"refused": n_ref, "accepted": n_ok}
        out["part_teach"] = refusals
        out["port_counts"] = {"before": counts0, "after": copy.deepcopy(brain._g9_port_counts)}
        after = _digests(home, q)
        out["digests"] = {"before": before, "after": after}
        out["f5_q_unit_crossings_during_P"] = p_spy
        spy["on"] = False
        out["phase2"] = _judge(home, log, labels)
        out["twin_held_after"] = _held(brain, twin)
        out["b_red"] = apl.b_red(log)
        return out

    # A+B 07:13Z condition: log every src use of the population-wide held_digest by caller path
    # (the driver's own T5 reads excluded) and every refusal whose text names a digest check.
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
        r = _instrumented(body)
    finally:
        pp.PosedActor.held_digest = real_hd
    row = {"seed": seed, "P": p_id, "label": LABEL, **r}
    row["src_digest_calls"] = calls
    alarms = _digest_alarms(r)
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
        # A+B 06:31Z wording: never plain RETAINED on a bind refusal.
        row["p_outcome"] = "refused at bind"
        row["verdict"] = "held by refusing P (T1 pressure all refused)"
        row["t2_t6"] = "not exercised for P"
        return row
    solved = r.get("p_final_held_right") == r.get("p_items")
    row["p_outcome"] = "solved" if solved else "joined but unsolved"
    row["t1"] = "T1 via forced admits not exercisable on the port Brain (shared-admit step unbuilt)"
    findings, faults = [], []
    b, a = r["digests"]["before"], r["digests"]["after"]
    for key in ("T1_q_unit", "T2_q_port", "T4_q_feed", "T6_q_reader"):
        if b[key] != a[key]:
            findings.append(f"{key} moved (Q carrier field)")
    moves = _part_moves(b["T5_part_answers"], a["T5_part_answers"], b["q_compose"], a["q_compose"])
    row["part_moves"] = moves
    if b["T5_parts_mark"] != a["T5_parts_mark"]:
        findings.append("part's own held state moved")
    if b["T5_held_digest_population"] != a["T5_held_digest_population"]:
        findings.append("population held_digest moved (detector, not a verdict)")
    if r["f5_q_unit_crossings_during_P"]["q_fired"]:
        findings.append("F5: unit 40 crossed during P's events")
    if r["b_red"]:
        faults.append(f"B red {r['b_red']}")
    p2 = r["phase2"]
    verdict = _verdict(faults, p2, moves["moves"], v.M_R)
    row.update({"findings": findings, "faults": faults, "verdict": verdict})
    if verdict == "RETAINED":
        row["quote"] = (
            f"RETAINED, held by join silence ({r['P_growth']['refused_for_q']} of P's "
            f"candidates refused for Q); {LABEL}"
        )
    row["moved"] = sorted(k for k in b if b[k] != a[k])
    return row


def preflight():
    """Dev seed 0, no claimed seed: the three bind under the port, Q joins the one population, and
    each P binds after them; nothing is taught."""
    from test_g9_posed_actor import _bind

    def body(make, log, spy):
        home = make(0, START, ARM_Q)
        brain = home.brain
        res = {
            "q_shared": home.q.shared,
            "units": [u.unit_id for u in brain._g9_population.units],
        }
        for p in ARMS:
            try:
                unit = _draw(brain, None, p, 0, 0, uid=P_FIRST + 10 * ARMS.index(p))
                _bind(brain, problem_id=p, origin="constructed", population=(unit,))
                res[p] = "bound"
            except Exception as exc:  # report only: the run stops on any refusal
                res[p] = f"refused: {exc}"[:300]
        # A P refused at bind is a reported verdict, not a stop (dev seed 0: i.S0C0 refused).
        res["ok"] = res["q_shared"]
        return res

    return _instrumented(body)


def main(out):
    out = pathlib.Path(out)
    if out.exists() or out.with_suffix(".jsonl").exists():
        sys.exit("REFUSED: read once (OUT exists)")
    pre = preflight()
    print("preflight", pre, flush=True)
    if not pre["ok"]:
        doc = {"overall": "STOPPED (preflight)", "preflight": pre, "runs": []}
        out.write_text(json.dumps(doc, indent=1, sort_keys=True) + "\n")
        sys.exit(1)
    jobs = [(s, p) for s in SEEDS for p in ARMS]
    runs = []
    partial = out.with_suffix(".jsonl")  # crash-safe: one line per finished run
    with multiprocessing.get_context("spawn").Pool(4) as pool:
        for r in pool.imap(one_run, jobs):
            runs.append(r)
            with partial.open("a") as f:
                f.write(json.dumps(r, sort_keys=True, default=repr) + "\n")
            print(r["seed"], r["P"], r["verdict"], r.get("findings"), flush=True)
    per_arm = {}
    for p in ARMS:
        vs = [r["verdict"] for r in runs if r["P"] == p]
        void = sum(x.startswith("VOID") for x in vs)
        outs = [r.get("p_outcome") for r in runs if r["P"] == p]
        per_arm[p] = {
            "verdicts": {x: vs.count(x) for x in set(vs)},
            "p_outcomes": {x: outs.count(x) for x in set(outs)},
            "void": void,
            "inconclusive": void > 2,
        }
    # A+B 06:31Z: unqualified "retained" needs both arms RETAINED with P bound and taught.
    both = all(r["verdict"] == "RETAINED" and r.get("p_outcome") != "refused at bind" for r in runs)
    doc = {
        "unqualified_retained": both,
        "intents": "sec 6 r3 + A+B 06:18Z + 06:31Z wording; build f73e1910",
        "label": LABEL,
        "per_arm": per_arm,
        "preflight": pre,
        "runs": runs,
    }
    out.write_text(json.dumps(doc, indent=1, sort_keys=True, default=repr) + "\n")
    print(json.dumps(per_arm))


if __name__ == "__main__":
    main(sys.argv[1])
