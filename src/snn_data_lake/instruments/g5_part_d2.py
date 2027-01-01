"""G5 / T113 Part D D2: the return path (PD-R4) instrument, step 1 = PD-P2's planted reds on a real Brain.

Frozen plan: specs/022-unified-brain-arc/evidence/g5-readout-variants.md D.6 (D2 waits on G3's port) and D.5
(PD-P2 planted 11464-11471, NARROWED by amendment D2-PD-P2 to the chat-channel neuter red). Design draft:
specs/022-unified-brain-arc/evidence/g5-d2-DESIGN-DRAFT-1214.md (pre-data; nothing here is a D2 claim).

WHAT THIS BUILDS (G3's port is on the compose tree, PR 89):
  * the arms of the return path on ONE trained posed actor, read through the brain's own chat answer (the
    "next answer"); the posed re-attempt (the "next attempt") is read INTACT vs NEUTER and REPORTED only:
      INTACT   the learned return, as published by `_g9_publish_context`
      NEUTER   `actor.return_neutered = True` and republished (the port drops its pending arrivals)
      ZERO     the same arrivals with zero weight (the untrained return)
      LATE     the same learned arrivals delivered after the unit's window closes (`late_delivery`). Review
               fold (r1): a late arrival adds exactly 0 at every step the unit integrates, so LATE is a
               neuter by timing, counted ONCE with NEUTER, and is NOT the time-shuffled return of D.6
      TSHUF    the time-shuffled return of D.6, built after step 1. Chat channel: `time_shuffle` (packets
               moved to another event's slot, with a materiality rule; reported only). Q's re-attempt, the
               counted read: `cq_read(shift=CQ_SHIFT)`, another item's delivered answers at the same offsets
  * PD-P2, the planted positive control: a CONSTRUCTED population (the construction of
    tests/test_g9_posed_actor.py::test_learned_return_changes_brains_own_next_answer..., one rank coordinate
    whose learned return flips the chat answer to a planted target) on a private throwaway Brain per seed.
    PD-P2 MET on a seed iff INTACT gives the target and NEUTER, ZERO and LATE all give the baseline answer.
    It shows the instrument can see a return; it claims nothing about the brain's own population.
  * `strict_targets`: note (f) item 3's strict problem target at projection build (KeyError = REFUSAL).

WHAT IT DOES NOT BUILD (named in the design draft, each owed before a counted D2 read): the feed-neuter arm
needs a runtime switch the effect schema does not have (bind-time w_feed = 0 is the only lever); the
lineage-inclusive secondary needs G3's reuse record (absent); counted D2 (11430-11455) needs a labeled
population GROWN by G3's loop for the problem, not a constructed one. The posed reader is the incumbent R, so
every D2 record carries AMD-5's instrument limit.

  python -m snn_data_lake.instruments.g5_part_d2                     # self-check (constructed reds, no Brain)
  python -m snn_data_lake.instruments.g5_part_d2 --planted A B --out F [--lead-go --go-ref R --board-ref R]
"""

import copy
import json
import sys

# T131 order code (PR 93), taught by label_margin_v1 + band. ticks2 is NOT RELEASED (50452-50459, SEEDS.md line 162)
# and stays dev only. ticks4, the parts' reader of 2026-12-15, was deleted (TICKS4-OUT-1229.md).
ORDER_CODES = ("event.v2/ticks2",)
VRLS_CODE = "event.v3/vrls160"  # the ridge reader (2026-12-28): arm RSTDP_D, no teach rule, no band
# D2 as signed with it (2026-12-29): 2,048 epochs of 4 texts a part. With fewer, some brains miss the lead of 0.05
D2_READER, D2_EPOCHS = VRLS_CODE, 2048

PD_P2_SEEDS = tuple(range(11464, 11472))  # D.5 as narrowed by D2-PD-P2; HELD until the lead's go
FIXTURE_SEEDS = tuple(range(261100, 261108))  # fixture seeds (factory range), never recording seeds
ARMS = ("INTACT", "NEUTER", "ZERO", "LATE")
QUERY = "hello unseen return receiver"
INSTRUMENT_LIMIT = (
    "AMD-5 (P8): the posed reader is the incumbent rank-coded learner on binary pool features; D2's "
    "contrasts compare one reader with itself, but absolute numbers are this instrument's"
)


class D2Refused(RuntimeError):
    """The D2 instrument may not run or read: no record is produced."""


def late_delivery(context):
    """-> a deep copy of a published chat context whose arrivals are delivered after their unit's window:
    per unit, t' = window + 1 + (t - min t), so the first lands at window + 1 and the spacing is kept. Same
    units, same weights, same arrival count, wrong time. Refuses a context with no arrival at all (a vacuous
    shuffle is never a control)."""
    out = copy.deepcopy(context)
    windows = {u["unit_id"]: int(u["window"]) for u in out["units"]}
    moved = 0
    afferents = []
    for uid, pairs in out["afferents"]:
        first = min((float(t) for t, _ in pairs), default=0.0)
        afferents.append([uid, [[windows[uid] + 1 + float(t) - first, w] for t, w in pairs]])
        moved += len(pairs)
    if moved == 0:
        raise D2Refused("LATE: the context carries no arrival, so the transform would be vacuous")
    out["afferents"] = afferents
    return out


TSHUF_FLOOR = 0.20  # design sec 5 item 1: at least this share of event slots must change content
TIE_TOL = 1e-6  # two packets whose weights agree within this are the same packet
TSHUF_M = 0.10  # r4 (A+B 2026-12-15): effect materiality, max |delta drive| >= max(m * theta, 1e-6)
EFFECT_FLOOR = (
    1e-6  # absolute floor: a 1e-15 drive difference on a 5e-18 threshold unit is not material
)


def _max_drive_change(context, shuffled, tau):
    """-> {unit_id: (max_t |delta drive|, its bar)} over active units whose arrival TIMES the shuffle
    leaves as they were (so only which weights sit at those times moves). The frozen code's base drive is
    the same in both contexts, so only the afferent PSP sum differs."""
    from snn_data_lake.growth.grown_code import _psp

    before = {uid: pairs for uid, pairs in context["afferents"]}
    after = {uid: pairs for uid, pairs in shuffled["afferents"]}
    out = {}
    for u in context["units"]:
        uid = u["unit_id"]
        if not u.get("active", True) or uid not in before:
            continue
        # birth staging is not content (r3 fold): a unit whose arrival times the shuffle changes only
        # because it was born later is skipped; its weights/timing content is not what TSHUF tests
        if sorted(a for a, _ in before[uid]) != sorted(a for a, _ in after[uid]):
            continue
        best = 0.0
        for t in range(1, int(u["window"]) + 1):
            d = sum(w * _psp(t - a, tau) for a, w in after[uid]) - sum(
                w * _psp(t - a, tau) for a, w in before[uid]
            )
            best = max(best, abs(d))
        out[uid] = (best, max(TSHUF_M * float(u["threshold"]), EFFECT_FLOOR))
    return out


def _packets(context):
    """-> (sorted event slots, {slot: {unit_id: sorted weights}}). An event slot is one distinct arrival
    time in the published context: every arrival of one teach event shares its time."""
    packets = {}
    for uid, pairs in context["afferents"]:
        for t, w in pairs:
            packets.setdefault(float(t), {}).setdefault(uid, []).append(float(w))
    for packet in packets.values():
        for ws in packet.values():
            ws.sort()
    return sorted(packets), packets


def _weights_differ(a, b):
    """Two packets differ in CONTENT iff some unit present in both carries different weights (count, or a
    value beyond TIE_TOL). A unit present in one slot only is not counted: on a grown population that is
    which units were born by then, not learned content (r3 review fold)."""
    return any(
        len(a[u]) != len(b[u]) or any(abs(x - y) > TIE_TOL for x, y in zip(a[u], b[u], strict=True))
        for u in set(a) & set(b)
    )


def time_shuffle(context, delays=None, tau=None):
    """-> (context, receipt): a time-shuffled return on the CHAT channel (instrument-side: the published
    context is rearranged at read time; no twin is taught). Each event's packet (the arrivals it left, by
    unit and weight) is moved to the time slot of the event floor(n/2) further on, circularly.

    ASSUMPTION, checked: an event slot is one distinct arrival time, which holds only when every return row
    has the same delay (`delays`, the port rows' delays; more than one value refuses). Refuses with fewer
    than two slots. MATERIALITY (r4, both reviewers): with `tau` given, the shuffle is material iff some
    active unit's drive changes by at least max(TSHUF_M * theta, EFFECT_FLOOR) at some step of its window
    (effect rule; the slot share is reported, not gated, since with slots ~257 steps apart and tau 8 only
    the newest slot can carry an effect). Without `tau` (constructed reds only) the slot share
    `_weights_differ` >= TSHUF_FLOOR gates. The
    receipt re-reads the output: every slot holds exactly its source packet, the set of times and the
    arrival count are unchanged."""
    if delays is not None and len(set(delays)) > 1:
        raise D2Refused(
            f"TSHUF: return rows have {len(set(delays))} delays; a slot is not one event"
        )
    slots, packets = _packets(context)
    n = len(slots)
    if n < 2:
        raise D2Refused(f"TSHUF: {n} event slot(s); a shuffle needs at least two")
    k = n // 2
    moved = {slots[i]: packets[slots[(i + k) % n]] for i in range(n)}
    changed = sum(_weights_differ(moved[t], packets[t]) for t in slots)
    f_material = changed / n
    if tau is None and f_material < TSHUF_FLOOR:
        raise D2Refused(
            f"TSHUF: only {changed} of {n} event slots change content (f_material {f_material:.3f} "
            f"< {TSHUF_FLOOR}); the shuffle is immaterial"
        )
    out = copy.deepcopy(context)
    by_unit = {uid: [] for uid, _ in out["afferents"]}
    for t in slots:
        for uid, ws in moved[t].items():
            by_unit[uid].extend([t, w] for w in ws)
    out["afferents"] = [[uid, sorted(by_unit[uid])] for uid, _ in out["afferents"]]
    got_slots, got = _packets(out)
    count = sum(len(p) for _, p in context["afferents"])
    if (
        got_slots != slots
        or any(got[t] != moved[t] for t in slots)
        or sum(len(p) for _, p in out["afferents"]) != count
    ):
        raise D2Refused("TSHUF: the delivered packets are not the expected shifted packets")
    receipt = {"slots": n, "shift": k, "changed": changed, "f_material": f_material}
    if tau is not None:
        effect = _max_drive_change(context, out, float(tau))
        hit = sorted(uid for uid, (d, bar) in effect.items() if d >= bar)
        receipt.update(tau=float(tau), m=TSHUF_M, units_material=len(hit), units_read=len(effect))
        receipt["max_rel_effect"] = max((d / bar for d, bar in effect.values()), default=0.0)
        if not hit:
            raise D2Refused(
                f"TSHUF: no active unit's drive changes by max({TSHUF_M} x theta, {EFFECT_FLOOR}) "
                f"(largest {receipt['max_rel_effect']:.3g} of its bar); the shuffle is immaterial"
            )
    return out, receipt


def zero_return(context):
    if not any(pairs for _, pairs in context["afferents"]):
        raise D2Refused("ZERO: the context carries no arrival, so the transform would be vacuous")
    out = copy.deepcopy(context)
    out["afferents"] = [[uid, [[t, 0.0] for t, _ in pairs]] for uid, pairs in out["afferents"]]
    return out


def strict_targets(records, problem_id, target_ids, resolve_problem):
    """Note (f) item 3: the projection's targets are labels_by(records, 'problem_id')[P], checked through
    require_labeled_targets at projection build; a KeyError (no unit labelled for P) is a REFUSAL."""
    from snn_data_lake.gates.unit_label_gate import require_labeled_targets
    from snn_data_lake.growth.placement import labels_by

    try:
        want = {int(u) for u in labels_by(records, "problem_id")[problem_id]}
    except KeyError as exc:
        raise D2Refused(f"no unit is labelled for problem {problem_id!r}: REFUSED") from exc
    if any(isinstance(t, bool) or int(t) != t for t in target_ids):
        raise D2Refused(f"projection targets must be integer unit ids: {list(target_ids)}")
    ids = [int(t) for t in target_ids]
    if set(ids) != want:
        raise D2Refused(
            f"projection targets {sorted(ids)} are not P's labelled units {sorted(want)}"
        )
    require_labeled_targets(ids, records, resolve_problem=resolve_problem)
    return ids


def _planted(brain, seed):
    """The constructed population of the return-path software positive, drawn from this seed's episode."""
    from snn_data_lake.growth.grown_code import GrownUnit
    from snn_data_lake.instruments import inseparable_mapping as im
    from snn_data_lake.readout.taught_problems import PROBLEMS

    labels = tuple(brain.brain._ixn.responses)
    baseline = brain.brain._ixn.route_text(QUERY)
    target = next(label for label in labels if label != baseline)
    episode = next(iter(PROBLEMS["ii.xor"].teach_epochs(seed, 1)))[0]
    ranks, future = im.ranks(episode[-1].text), im.ranks(QUERY)
    index = next((i for i, (a, b) in enumerate(zip(ranks, future, strict=True)) if a < b), None)
    if index is None:
        raise D2Refused(f"seed {seed}: no rank coordinate separates the teach text from the query")
    w = tuple(1e-17 if i == index else 0.0 for i in range(52))
    window = ranks[index] + 1
    out = tuple(10000.0 if label == target else 0.0 for label in labels)
    units = (
        GrownUnit(0, w, 5e-18, window, 1, out),
        GrownUnit(1, w, 5e-18, window, -1, (0.0,) * len(out)),
    )
    routing = [
        {"source": label, "target": uid, "sign": 1, "weight": 0.0, "delay": 0, "receipt": "3" * 64}
        for label in labels
        for uid in (0, 1)
    ]
    return baseline, target, episode, units, routing


def _bind_planted(brain, units, routing, seed):
    from snn_data_lake.growth.growth_loop import BudgetValues, Ledger, make_admission
    from snn_data_lake.readout.posed_problem import unit_rows
    from snn_data_lake.readout.taught_problems import PROBLEMS
    from snn_data_lake.substrate import home

    problem = PROBLEMS["ii.xor"]
    labels = tuple(brain.brain._ixn.responses)
    ledger = Ledger(home.knowledge_path(), BudgetValues(52, None))
    ledger.open_problem(problem.id, problem.n_teach_codes(seed))
    admission = make_admission(
        site=(0.5 / 14, 1.5 / 4),
        centre_um=(0.0, 0.0),
        density_per_mm2=_fixture_density(),
        seed=9000,
    )
    rows, ticket = admission(
        units,
        problem.id,
        0,
        resolve_problem=lambda p: p == problem.id,
        known_unit=ledger.known_unit,
    )
    ledger.record_units(units, rows, problem.id, 0)
    ledger.record_spend(problem.id, len(units), 3)
    ticket.consume(rows)
    births = list(ledger.birth_records().values())
    strict_targets(births, problem.id, [r["target"] for r in routing], lambda p: p == problem.id)
    factory = {
        "problem_id": problem.id,
        "labels": list(labels),
        "seed": seed,
        "arm": "RSTDP_BRAIN",
        "population_origin": "born",
        "units": unit_rows(units),
        "birth_rows": births,
        "w_feed": [[0.0 for _ in units] for _ in range(256)],
        "t_post_g": float(max(u.window for u in units) + 3),
        "source_signs": {label: 1 for label in labels},
        "attachments": routing,
        "out_eligible": [[True] * len(labels) for _ in units],
    }
    brain.bind_part_d_reader(factory)
    if brain._r2_fault is not None:
        raise D2Refused(f"seed {seed}: bind left the brain faulted: {brain._r2_fault}")
    return brain._g9_actors[problem.id]


def _no_fault(brain, seed, phase):
    if brain._r2_fault is not None:
        raise D2Refused(f"seed {seed}: {phase} left the brain faulted: {brain._r2_fault}")


def _fixture_density():
    from snn_data_lake.growth.placement import DENSITY_ASSUMED_PER_MM2

    return DENSITY_ASSUMED_PER_MM2


def arm_answers(brain, actor):
    """The brain's own next chat answer under each arm, from ONE trained actor; restores INTACT after."""
    from snn_data_lake.readout.posed_problem import actor_context

    ixn = brain.brain._ixn
    out = {"INTACT": ixn.route_text(QUERY)}
    actor.return_neutered = True
    brain._g9_publish_context(actor)
    out["NEUTER"] = ixn.route_text(QUERY)
    actor.return_neutered = False
    brain._g9_publish_context(actor)
    learned = copy.deepcopy(brain._g9_actor_context(actor, actor_context))  # the published form
    out["_n_arrivals"] = sum(len(p) for _, p in learned["afferents"])
    ixn._g9_context = zero_return(learned)
    out["ZERO"] = ixn.route_text(QUERY)
    ixn._g9_context = late_delivery(learned)
    out["LATE"] = ixn.route_text(QUERY)
    try:  # REPORTED only: never part of PD-P2's frozen MET rule (amendment D2-PD-P2 P2.1)
        shuffled, receipt = time_shuffle(
            learned, [r["delay"] for r in actor.port.rows], tau=ixn.tau
        )
        ixn._g9_context = shuffled
        out["_tshuf"] = {"answer": ixn.route_text(QUERY), **receipt}
    except Exception as exc:  # reported only: a TSHUF failure never touches the seed's MET record
        out["_tshuf"] = {"answer": None, "refused": f"{type(exc).__name__}: {exc}"}
    brain._g9_publish_context(actor)
    if ixn.route_text(QUERY) != out["INTACT"]:
        raise D2Refused("republishing the learned context did not restore the INTACT answer")
    return out


def posed_reattempt(brain, actor, seed, neutered):
    """The posed re-attempt on P's future split, learning OFF, return intact or neutered -> accuracy."""
    from snn_data_lake.readout.taught_problems import PROBLEMS, read_split

    pid = actor.factory["problem_id"]

    def route(turns):
        return brain.read_part_d_episode(
            pid,
            turns,
            neuron_mask=[True] * len(actor.reader.learner.neurons),
            return_mask=[True] * len(actor.port.rows),
            return_neutered=neutered,
        )

    reads = read_split(PROBLEMS[pid], seed, "future", route)
    return sum(a == b for a, b in reads) / len(reads) if reads else None


def planted_seed(seed):
    """One PD-P2 planted seed on a private throwaway Brain -> its record. A seed the construction cannot
    plant is recorded NOT MET with its reason, never dropped and never fatal to the block."""
    import gc

    from snn_data_lake.engine.brain import make_brain
    from snn_data_lake.readout.taught_problems import PROBLEMS
    from snn_data_lake.substrate import home

    rec = {"seed": seed, "met": False, "reason": None}
    with home.throwaway_home():
        home.require_isolated_home()
        brain = make_brain(seed=seed, persist=True)
        try:
            try:
                baseline, target, episode, units, routing = _planted(brain, seed)
                actor = _bind_planted(brain, units, routing, seed)
            except D2Refused as exc:
                rec["reason"] = str(exc)
                return rec
            rec.update(baseline=baseline, target=target)
            before = brain.brain._ixn.route_text(QUERY)
            # teach this seed's first epoch, episode by episode, until a genuine wrong-answer scalar moves a
            # return weight (the test's rule: no reward is assigned); bounded by the epoch
            taught = 0
            for ep in [episode, *next(iter(PROBLEMS["ii.xor"].teach_epochs(seed, 1)))[1:]]:
                brain.learn_part_d_episode(
                    actor.factory["problem_id"],
                    ep,
                    neuron_mask=[True] * len(actor.reader.learner.neurons),
                    return_mask=[True] * len(actor.port.rows),
                    return_neutered=False,
                )
                taught += 1
                _no_fault(brain, seed, "teach")
                if max(actor.port.weights) > 0.0:
                    break
            moved = max(actor.port.weights) > 0.0
            answers = arm_answers(brain, actor) if moved else None
            reattempt = (
                {
                    "INTACT": posed_reattempt(brain, actor, seed, False),
                    "NEUTER": posed_reattempt(brain, actor, seed, True),
                }
                if moved
                else None
            )
            _no_fault(brain, seed, "read")
            rec.update(
                before_teach=before,
                return_learned=moved,
                episodes_taught=taught,
                max_return_weight=max(actor.port.weights),
                n_arrivals=answers.pop("_n_arrivals") if answers else 0,
                tshuf_reported=answers.pop("_tshuf") if answers else None,
                answers=answers,
                posed_reattempt_reported=reattempt,
            )
            rec["met"], rec["reason"] = met_rule(rec)
        except (
            Exception
        ) as exc:  # review fold (code H1): a seed never kills the block or its records
            rec["met"], rec["reason"] = False, f"{type(exc).__name__}: {exc}"
            rec["error"] = True
        finally:
            brain.close()
            del brain
            gc.collect()
    return rec


# G3 ruling 2026-12-15 00:24Z (both lenses; option (b) with c1d): counted D2 reads PD-R4 on c1d inside G3's
# SEED_BLOCK. PROPOSED sub-block, pending the coordinator's board claim and G3's dated naming line; 11430-11455
# are released as never run (design sec 5c). Nothing runs here until the counted D2 amendment is frozen.
D2_PROBLEM = "c1d"
D2_DEV, D2_CONF, D2_RESERVE = (
    tuple(range(9520, 9528)),
    tuple(range(9528, 9536)),
    tuple(range(9536, 9544)),
)
GROW_DEV_SEEDS = (
    9900,
)  # exposed, G3 namespace: G3's fixture brain seed (tests/test_one_grower_t6b.py)


def counted_d2_blockers(problem_id, seeds):
    """-> the reasons G3's taught path cannot grow `problem_id` on `seeds` today (empty = none). Design
    sec 5 item 5: the canonical adapter accepts only CANONICAL_PROBLEMS and, by default, seeds inside
    SEED_BLOCK (the join contrast's block is accepted only from that contrast's own caller), so counted D2 (i.S0C1 on 11430-11455) needs G3's amendment first."""
    from snn_data_lake.growth import growth_loop as gl

    why = []
    if problem_id not in gl.CANONICAL_PROBLEMS:
        why.append(f"{problem_id!r} is not in G3's CANONICAL_PROBLEMS {gl.CANONICAL_PROBLEMS}")
    lo, hi = gl.SEED_BLOCK
    off = [s for s in seeds if not lo <= s < hi]
    if off:
        why.append(f"seeds {off[0]}..{off[-1]} lie outside G3's SEED_BLOCK [{lo}, {hi})")
    return why


def shuffle_schedule_labels(schedule, seed):
    """The shuffled-label control's teaching (release check (c)): every labelled turn's label permuted
    across the WHOLE schedule by a seeded draw; texts, roles and order unchanged."""
    import random

    labels = [t[2] for epoch in schedule for ep in epoch for t in ep if t[2] is not None]
    random.Random(seed ^ 0x5EED).shuffle(labels)
    it = iter(labels)
    return tuple(
        tuple(
            tuple(t if t[2] is None else type(t)(t[0], t[1], next(it)) for t in ep) for ep in epoch
        )
        for epoch in schedule
    )


def _pose_part(
    brain,
    problem_id,
    seed,
    *,
    units=135,
    epochs=1,
    shuffle_labels=False,
    reader_code=None,
    attempts=8,
):
    """Grow `problem_id` through G3's own taught path (Grower.pose_taught -> GrowthLoop ->
    CanonicalGrowthAdapter) on `brain` -> the loop's final state. Shared by grow_dev and composite_dev.
    `shuffle_labels`: teach the shuffled-label control's schedule (release check (c)). `reader_code`: the
    part's posed reader marker (None = the incumbent R; "event.v1/raw" = T131's E.S1, PR 93, dormant on the
    live home). `attempts`: how many attempts of `epochs` the schedule holds."""
    from snn_data_lake.growth import growth_loop as gl
    from snn_data_lake.readout import taught_problems as tp

    labels = list(brain.brain._ixn.responses)
    problem = tp.PROBLEMS[problem_id]
    factory = {
        "problem_id": problem_id,
        "labels": labels,
        "seed": seed,
        "arm": "RSTDP_D" if reader_code == VRLS_CODE else "RSTDP_BRAIN",
        "population_origin": "born",
        "units": [],
        "birth_rows": [],
        "w_feed": [[] for _ in range(256)],
        "t_post_g": 15.0,
        "source_signs": dict.fromkeys(labels, 1),
        "attachments": [],
        "out_eligible": [],
    }
    if reader_code is not None:
        factory["reader_code"] = reader_code
    if reader_code in ORDER_CODES:
        # T131's order code is taught by label_margin_v1 + band (ORDER-CODE-PREDATA-1215.md): m_r = D1 per
        # active line, the registered teach cap, the canonical band. Such parts earn no connection-5 credit.
        from snn_data_lake.readout import posed_problem as pp

        proto = pp._reader_learner(list(labels), seed, reader_code)
        factory.update(
            {
                "reader_teach": pp.READER_TEACH_RULE,
                "m_r": pp.reader_d1(proto),
                "teach_cap": pp.teach_cap_for(problem_id, seed),
                "reader_band": {
                    "form": pp.READER_BAND_FORM,
                    "w_max": pp.canonical_out_w_max(len(labels), seed),
                },
            }
        )
    ret = [{"source": lab, "sign": 1, "weight": 0.2, "delay": 0} for lab in labels]
    projections = {str(i): {"feed": [0.0] * 256, "return": ret} for i in range(units)}
    schedule = tuple(
        tuple(tuple(e) for e in ep) for ep in problem.teach_epochs(seed, attempts * epochs)
    )
    if shuffle_labels:
        shuffle = (
            shuffle_schedule_labels_t131
            if reader_code in (*ORDER_CODES, VRLS_CODE)
            else shuffle_schedule_labels
        )
        schedule = shuffle(schedule, seed)
    brain.grower.pose_taught(
        brain,
        problem,
        factory=factory,
        teach_schedule=schedule,
        projections=projections,
        unit_arm="BATCH9",
        k=8,
        diagnosis=False,
        epochs=epochs,
        admission=gl.make_admission(
            site=(0.5 / 14, 1.5 / 4),
            centre_um=(0.0, 0.0),
            density_per_mm2=_fixture_density(),
            seed=seed,
        ),
    )
    return brain.grower.run(problem_id)


def grow_dev(seed, problem_id="ii.xor", *, units=135, epochs=1):
    """Design sec 5 item 5, DEV ONLY: grow a labelled population for `problem_id` through G3's own taught
    path (Grower.pose_taught -> GrowthLoop -> CanonicalGrowthAdapter) on a private throwaway Brain, then
    read the strict target set and the return arms on it. -> a record with wall times. Reported only:
    no D2 claim; refuses when counted_d2_blockers names a reason."""
    import gc
    import time

    from snn_data_lake.engine.brain import make_brain
    from snn_data_lake.substrate import home

    why = counted_d2_blockers(problem_id, (seed,))
    if why:
        raise D2Refused("; ".join(why))
    rec = {"seed": seed, "problem_id": problem_id, "kind": "grow-dev"}
    t0 = time.monotonic()
    with home.throwaway_home():
        home.require_isolated_home()
        brain = make_brain(seed=seed, persist=True)
        try:
            state = _pose_part(brain, problem_id, seed, units=units, epochs=epochs)
            rec["grow_s"] = round(time.monotonic() - t0, 1)
            g = brain.grower
            actor = brain._g9_actors[problem_id]
            births = [r for r in g.ledger.units() if r["problem_id"] == problem_id]
            rec.update(state=state.state, units=len(actor.units), births=len(births))
            try:
                rec["targets"] = len(
                    strict_targets(
                        births,
                        problem_id,
                        actor.port.factory["targets"],
                        lambda p: p == problem_id,
                    )
                )
            except D2Refused as exc:
                rec["targets_refused"] = str(exc)
            t1 = time.monotonic()
            answers = arm_answers(brain, actor)
            rec["n_arrivals"] = answers.pop("_n_arrivals")
            rec["tshuf"] = answers.pop("_tshuf")
            rec["answers"] = answers
            rec["posed_reattempt"] = {
                "INTACT": posed_reattempt(brain, actor, seed, False),
                "NEUTER": posed_reattempt(brain, actor, seed, True),
            }
            rec["read_s"] = round(time.monotonic() - t1, 1)
        except D2Refused as exc:
            rec["refused"] = str(exc)
        finally:
            brain.close()
            del brain
            gc.collect()
    rec["wall_s"] = round(time.monotonic() - t0, 1)
    return rec


# ---- composite D2 driver (design sec 7 r0 -> 7a r1, both readers; DEV ONLY until the counted amendment) ----
# Q = c1d over the parts ii.xor and ii.twin, both GROWN by G3's taught path; Q's units are BORN through the
# admission door; the cross-actor return = the parts' answers delivered to Q at the pinned offsets. The
# posed re-attempt is the only channel (a composite is never published to chat). Every value below is a
# DEV value: the counted D2 amendment freezes w0, m_out, the parts' epochs and the teach count before 9520.
Q_PARTS = ("ii.xor", "ii.twin")
Q_ARMS = ("INTACT", "NEUTER", "RESET", "TSHUF")
Q_W_IN = 0.0  # Q sees no text (cq.and design r1 item 3, lens B: 0.1 on all 52 lines = the same drive on every text)
Q_W0 = (
    0.3  # reader B's probe: Q learns only from a nonzero start (|dw| 0.053 at 0.3 over 40 teaches)
)
Q_M_OUT = 0.05  # the tests' fixture value; pinned for cq.and Q by G10 red 3
Q_TEACHES = 40
Q_UNITS = 1
GATE_FLOOR = 1e-6  # the gate's weight-move floor (7a)
# cq.and Q pin (G10 red 3 PASSED, lenses A+B; docs PR 92 ef15163f7 g10-cq-red3/PRE-SURVIVORS.md; driver
# PR 99 01081bb4b). compose_dev's defaults. Q_W0/Q_TEACHES above stay c1d's dev values (c1d is HELD).
CQ_W0 = 0.35
CQ_TEACHES = 240  # Q's effort bound (a label_1a Q has no teach_cap, m_r or band)
CQ_BORN_OUT = 0.3  # on GREET: role planted NOT_AND
CQ_OUT_STEP = 2.0  # PR 98 key: x2 the reader neuron's lr x d in Q's out deposit (x1 = key absent)
CQ_READER_TEACH = "label_1a"


def _label_free(ep):
    from snn_data_lake.readout.taught_problems import Turn

    return tuple(Turn(t.text, t.role, None) for t in ep)


def _open_composite(brain, seed, problem_id=D2_PROBLEM):
    """Open c1d's problems together on the seed's ledger BEFORE the first part is posed (G3 composite
    budget, PR 23 53e49181b + 5964ac1ef): every member opens at `first`, never at beta; n_codes from the
    same seed pose_taught uses. -> the ledger's composite row, copied into the record. A member that never
    solves leaves every later open on this ledger refused for its life; a composite ledger is never an
    amendment (h) seed."""
    from snn_data_lake.growth.grower import taught_values
    from snn_data_lake.readout.taught_problems import PROBLEMS

    ledger = brain.grower.ledger
    brain.grower._refuse_live_home()  # pose_taught's guards (code-lens fold 6)
    before = ledger.values
    if before is not None and before != taught_values():
        raise D2Refused(
            "the ledger runs under values other than taught_values(); no composite opens"
        )
    ledger.values = taught_values()  # as pose_taught sets it
    try:
        ledger.open_composite(
            problem_id,
            [(p, PROBLEMS[p].n_teach_codes(seed)) for p in (*Q_PARTS, problem_id)],
        )
    finally:
        ledger.values = before
    return _composite_record(ledger, problem_id)


def _composite_record(ledger, problem_id=D2_PROBLEM):
    """The composite row plus each member's open budget, n_codes, state and spend (G3 condition: every
    budget is `first`, evidenced per member, never beta)."""
    row = ledger.composite(problem_id)
    members = {}
    for p in row["members"]:
        r = ledger.ledger(p)
        members[p] = {
            "budget": r.budget,
            "n_codes": getattr(r, "n_codes", None),
            "state": r.state,
            "spend_units": r.spend_units,
        }
    from snn_data_lake.growth.grower import taught_values

    return {**row, "member_rows": members, "first": taught_values().first}


def _bind_q(
    brain,
    seed,
    *,
    w0=Q_W0,
    n_units=Q_UNITS,
    m_out=Q_M_OUT,
    problem_id=D2_PROBLEM,
    born_out=None,
    reader_teach=None,
    out_step=None,
):
    """Bind the composite actor Q (c1d over Q_PARTS) with `n_units` units BORN through the admission door
    (birth rows in the grower's ledger, ids above every id ever born) and every keyed source `part:label`
    attached to every unit at weight `w0` -> the actor."""
    from snn_data_lake.growth import growth_loop as gl
    from snn_data_lake.growth.grown_code import GrownUnit
    from snn_data_lake.readout import posed_problem as pp
    from snn_data_lake.readout.taught_problems import PROBLEMS

    problem = PROBLEMS[problem_id]
    labels = list(brain.brain._ixn.responses)
    ledger = brain.grower.ledger
    if ledger.composite(problem.id) is None:  # a compose Q opens only through open_composite
        ledger.open_problem(problem.id, problem.n_teach_codes(seed))
    first = 1 + max([r["unit_id"] for r in ledger.units()] or [-1])
    born = _born_out(labels, born_out, pp.canonical_out_w_max(len(labels), seed))
    units = tuple(GrownUnit(first + i, (Q_W_IN,) * 52, 0.5, 12, 1, born) for i in range(n_units))
    admission = gl.make_admission(
        site=(0.5 / 14, 1.5 / 4),
        centre_um=(0.0, 0.0),
        density_per_mm2=_fixture_density(),
        seed=seed,
    )
    rows, ticket = admission(
        units,
        problem.id,
        0,
        resolve_problem=lambda p: p == problem.id,
        known_unit=ledger.known_unit,
    )
    ledger.record_units(units, rows, problem.id, 0)
    ledger.record_spend(
        problem.id, n_units, 3
    )  # evals=3: the fixture value of tests/test_g9_posed_actor
    ticket.consume(rows)
    ids = {u.unit_id for u in units}
    births = [r for r in ledger.units() if r["unit_id"] in ids]
    keyed = pp.composite_sources(list(Q_PARTS), labels)
    factory = {
        "problem_id": problem.id,
        "labels": labels,
        "seed": seed,
        "arm": "RSTDP_BRAIN",
        "population_origin": "born",
        "units": pp.unit_rows(units),
        "birth_rows": births,
        "w_feed": [[0.0] * n_units for _ in range(256)],
        "t_post_g": 15.0,
        "source_signs": dict.fromkeys((*labels, *keyed), 1),
        "attachments": [
            {
                "source": s,
                "target": u.unit_id,
                "sign": 1,
                "weight": float(w0),
                "delay": 0,
                "receipt": "3" * 64,
            }
            for s in keyed
            for u in units
        ],
        "out_eligible": [[True] * len(labels) for _ in units],
        "composite": {"parts": list(Q_PARTS), "offsets": list(pp.COMPOSITE_OFFSETS)},
        "answer": pp.COMPOSITE_ANSWER,
        "m_out": float(m_out),
        "out_rule": "1a",
    }
    if (
        reader_teach is not None
    ):  # G10 r3.2: a compose Q reads by label_1a (composite only, scratch home)
        factory["reader_teach"] = reader_teach
    if (
        out_step is not None
    ):  # G10 r3.4: PR 98's key scales Q's out deposit (base = lr x d); absent = x1 bytes
        factory["out_step"] = float(out_step)
    brain.bind_part_d_reader(factory)
    _no_fault(brain, seed, "bind Q")
    return brain._g9_actors[problem.id]


def _born_out(labels, born_out, w_max):
    """Q's out at birth: zeros, or (G10 r3.1, role planted NOT_AND) `born_out` on GREET only, set in the
    unit row BEFORE `bind_part_d_reader`. A value not above 0 is refused (it plants no role), and so is one
    above the out band `w_max` (a counted birth through the admission door never starts outside the band)."""
    out = [0.0] * len(labels)
    if born_out is not None:
        if not (isinstance(born_out, float) and born_out > 0.0):
            raise D2Refused(f"born_out must be a positive float, got {born_out!r}")
        if born_out > w_max:
            raise D2Refused(f"born_out {born_out!r} is above the out band out_w_max {w_max!r}")
        out[labels.index(CQ_GREET)] = born_out
    return tuple(out)


def _keyed(actor):
    """-> [(row index, source, target)] of Q's keyed (cross-actor) return rows."""
    from snn_data_lake.readout.posed_problem import SOURCE_SEP

    return [
        (k, r["source"], r["target"])
        for k, r in enumerate(actor.port.rows)
        if SOURCE_SEP in r["source"]
    ]


def teach_q(brain, seed, n=Q_TEACHES):
    """Teach Q `n` episodes of c1d's first teach epoch, each with the parts' label-free teach episodes
    paired by index (the door fills `delivered` from the parts' cold held reads)."""
    from snn_data_lake.readout.taught_problems import PROBLEMS

    (qe,) = PROBLEMS[D2_PROBLEM].teach_epochs(seed, 1)
    parts = [next(iter(PROBLEMS[p].teach_epochs(seed, 1))) for p in Q_PARTS]
    for i in range(n):
        q = brain._g9_actors[D2_PROBLEM]
        brain.learn_part_d_episode(
            D2_PROBLEM,
            qe[i % len(qe)],
            neuron_mask=[True] * len(q.reader.learner.neurons),
            return_mask=[True] * len(q.port.rows),
            return_neutered=False,
            part_turns=[_label_free(ep[i % len(ep)]) for ep in parts],
        )
        _no_fault(brain, seed, "teach Q")
    return brain._g9_actors[D2_PROBLEM]


def _part_answers(brain, seed, n_q):
    """-> for each of Q's `n_q` future episodes, the parts' cold held answers on their own future episode
    of the same index (the pinned pairing), and the episode count of each part's future split."""
    from snn_data_lake.readout.taught_problems import PROBLEMS

    futures = [list(PROBLEMS[p].episodes(seed, "future")) for p in Q_PARTS]
    return [
        [
            brain._g9_actors[p].read_held([tuple(t) for t in _label_free(f[j % len(f)])])
            for p, f in zip(Q_PARTS, futures, strict=True)
        ]
        for j in range(n_q)
    ]


def q_reattempt(brain, actor, seed, answers, *, weights=None):
    """Q's posed re-attempt on c1d's future split, learning OFF, by cold held reads (no event, rolled
    back): episode j is read with the parts' answers `answers[j]` delivered. `weights` (NEUTER, RESET)
    overrides Q's keyed return weights on a rolled-back copy for the read. -> (accuracy, answers)."""
    from snn_data_lake.readout.taught_problems import PROBLEMS, Turn

    snap = actor.snapshot()
    try:
        if weights is not None:
            for k, _s, _t in _keyed(actor):
                actor.port.weights[k] = float(weights)
        got = []
        for j, episode in enumerate(PROBLEMS[D2_PROBLEM].episodes(seed, "future")):
            seen = []
            for turn in episode:
                seen.append(Turn(turn.text, turn.role, None))
                if turn.role == "probe":
                    got.append(
                        (actor.read_held([tuple(t) for t in seen], parts=answers[j]), turn.label)
                    )
    finally:
        actor.rollback(snap)
    return (sum(a == b for a, b in got) / len(got) if got else None), [a for a, _ in got]


def shuffled_delivery(answers):
    """TSHUF on a composite, "answer-shuffled delivery" (7a): the parts' answers circularly shifted by
    floor(n/2) across Q's events. It permutes WHICH answer is delivered at the fixed pinned offsets; a
    composite refuses other offsets, so D.6's time-shuffle has no timing form here."""
    n = len(answers)
    return [answers[(j + n // 2) % n] for j in range(n)]


def delivery_effect(actor, intact, shuffled, tau):
    """Effect materiality of a shuffled delivery, the r4 rule as `_max_drive_change` builds it (code-lens
    fold): per event and ACTIVE unit, max over t in 1..window of |sum_parts (w[part:a] - w[part:a']) *
    psp(t - offset_part, tau)|, each unit against its OWN bar max(TSHUF_M * theta_u, EFFECT_FLOOR);
    material iff some unit reaches its bar. Reads the keyed weights as they stand (call it before the
    arms). The share of events whose delivered pair changes is reported."""
    from snn_data_lake.growth.grown_code import _psp
    from snn_data_lake.readout.posed_problem import COMPOSITE_OFFSETS, SOURCE_SEP

    w = {(s, t): actor.port.weights[k] for k, s, t in _keyed(actor)}
    worst, units_material = 0.0, 0
    for u in actor.units:
        if not getattr(u, "active", True):
            continue
        best = 0.0
        for a, b in zip(intact, shuffled, strict=True):
            dw = [
                w[(f"{p}{SOURCE_SEP}{x}", u.unit_id)] - w[(f"{p}{SOURCE_SEP}{y}", u.unit_id)]
                for p, x, y in zip(Q_PARTS, a, b, strict=True)
            ]
            for t in range(1, int(u.window) + 1):
                d = sum(x * _psp(t - o, tau) for x, o in zip(dw, COMPOSITE_OFFSETS, strict=True))
                best = max(best, abs(d))
        worst = max(worst, best)
        units_material += best >= max(TSHUF_M * float(u.threshold), EFFECT_FLOOR)
    share = (
        sum(a != b for a, b in zip(intact, shuffled, strict=True)) / len(intact) if intact else 0.0
    )
    return {
        "max_drive_change": worst,
        "units_material": units_material,
        "material": units_material > 0,
        "slot_share": share,
    }


RELEASE_N = 16  # held events per part (T131 posed-reader ruling r1, 2026-12-15)
RELEASE_ABOVE = 0.25  # accuracy >= chance + 0.25 (12/16 at chance 0.5, exact binomial p 0.038)
RELEASE_SHUF = 0.125  # the shuffled-label twin's accuracy <= chance + 0.125
RELEASE_MARGIN = 0.05  # median top-two drive margin over the held events


def part_release(answers, labels, margins, shuffled_acc):
    """The stricter release check (T131 posed-reader ruling r1, both lenses, 2026-12-15), one part over its
    held events: -> {clause: bool, ..., "passed": bool, "accuracy", "chance", "median_margin"}. Fails
    closed: a missing measure (None) fails its clause."""
    import statistics

    n = len(labels)
    chance = 1.0 / len(set(labels)) if labels else 1.0
    acc = sum(a == y for a, y in zip(answers, labels, strict=True)) / n if n else 0.0
    med = statistics.median(margins) if margins else None
    out = {
        "n_events": n >= RELEASE_N,
        "distinct": len(set(answers)) >= 2,
        "accuracy": acc >= chance + RELEASE_ABOVE,
        "shuffled_control": shuffled_acc is not None and shuffled_acc <= chance + RELEASE_SHUF,
        "margin": med is not None and med >= RELEASE_MARGIN,
    }
    # (c) per seed is REPORTED, not barred: T131's counted bar pools it over 8 seeds x 2 parts
    # (`pooled_shuffled`, ORDER-CODE-PREDATA-1215.md); an unmeasured control still fails the part.
    barred = {k: v for k, v in out.items() if k != "shuffled_control"}
    return {
        **out,
        "passed": all(barred.values()) and shuffled_acc is not None,
        "n": n,
        "acc": acc,
        "chance": chance,
        "shuffled_acc": shuffled_acc,
        "median_margin": med,
    }


POOLED_SHUF_BELOW = (
    0.625  # T131's pooled (c): shuffled reads over 8 seeds x 2 parts, strictly below
)
POOLED_SHUF_CELLS = 16


def pooled_shuffled(records):
    """T131's pooled release clause (c) over a block's records: -> {"pooled", "cells", "passed"}. Each
    record's two parts' shuffled-label twin accuracies (scored against the true labels, equal event counts)
    are pooled; passed iff all 16 cells are present, each has exactly RELEASE_N events and no answer
    outside the task's labels, and the mean is < 0.625. A missing cell fails. The caller names the 8
    read records."""
    cells = [r.get("part_release", {}).get(p, {}) for r in records for p in Q_PARTS]
    accs = [c.get("shuffled_acc") for c in cells]
    ok = (
        len(cells) == POOLED_SHUF_CELLS
        and all(a is not None for a in accs)
        and all(
            c.get("n") == RELEASE_N for c in cells
        )  # equal events: the cell mean is the event pool
        # a twin answering outside the task's labels scores 0 and would help the pool pass: barred
        and all(c.get("shuffled_outside_share") == 0.0 for c in cells)
    )
    pooled = sum(accs) / len(accs) if ok else None
    return {"pooled": pooled, "cells": len(cells), "passed": ok and pooled < POOLED_SHUF_BELOW}


def _part_held(brain, seed, problem_id):
    """One part's cold held reads over its own future split's probes (label-free prefixes) -> (answers,
    labels, top-two drive margins). Drives come from the learner's capture seam, set per read (the
    reader's rollback clears it). `last_signed_margins`: the same margins over every label, as signed on
    2026-12-15; they differ for vrls160 only (A+B 2026-12-28: reported beside the lead, never judged)."""
    from snn_data_lake.readout.taught_problems import PROBLEMS, Turn

    part = brain._g9_actors[problem_id]
    answers, labels, margins = [], [], []
    signed = _part_held.last_signed_margins = []
    for ep in PROBLEMS[problem_id].episodes(seed, "future"):
        seen = []
        for t in ep:
            seen.append(Turn(t.text, t.role, None))
            if t.role != "probe":
                continue
            cap = []
            part.reader.learner.__dict__["_g9_capture"] = cap
            try:
                answers.append(part.read_held([tuple(x) for x in seen]))
            finally:
                part.reader.learner.__dict__.pop("_g9_capture", None)
            labels.append(t.label)
            if not cap:  # review fold: a read without drives fails closed, never a shorter median
                raise D2Refused(f"seed {seed}: {problem_id} held read left no drive capture")
            drives = cap[-1]
            learner = part.reader.learner
            if learner.responses[learner._pick(drives)] != answers[-1]:
                raise D2Refused(f"seed {seed}: {problem_id} captured drives do not give the answer")
            top = sorted(drives)
            signed.append(top[-1] - top[-2])
            if part.reader.code == VRLS_CODE:  # an untaught label is never picked
                drives = [d for d, c in zip(drives, learner._vrls["taught"], strict=True) if c]
            top = sorted(drives)
            margins.append(top[-1] - top[-2])
    return answers, labels, margins


T131_SHUF_LABELS = ("GREET", "GOAL")


def shuffle_schedule_labels_t131(schedule, seed):
    """T131's shuffled-label teaching (ORDER-CODE-PREDATA-1215.md, rule-shuf; lens C fold 4): every
    teach episode's LAST turn gets a fresh `Random(seed + 7001).choice(["GREET", "GOAL"])`, drawn in
    schedule order; texts, roles, order and all other turns unchanged. Refuses a schedule whose labels
    are not GREET/GOAL (the null was sized for that pair)."""
    import random

    rs = random.Random(seed + 7001)
    out = []
    for epoch in schedule:
        eps = []
        for ep in epoch:
            last = ep[-1]
            if last[2] not in T131_SHUF_LABELS:
                raise D2Refused(f"T131's shuffle needs GREET/GOAL labels, got {last[2]!r}")
            eps.append(
                tuple(ep[:-1]) + (type(last)(last[0], last[1], rs.choice(list(T131_SHUF_LABELS))),)
            )
        out.append(tuple(eps))
    return tuple(out)


def shuffled_twin_accuracy(seed, problem_id, *, units=135, epochs=1, reader_code=None):
    """Release check (c): the same part grown on its own throwaway Brain from the shuffled-label schedule,
    read on the TRUE future labels -> (accuracy, share of answers outside the task's labels).
    vrls160: one attempt only. The loop stops a twin once it is right on the true labels, so with more
    attempts a lucky twin is kept and the pooled chance level rises from 0.50 to about 0.57."""
    import gc

    from snn_data_lake.engine.brain import make_brain
    from snn_data_lake.growth.growth_loop import LedgerError
    from snn_data_lake.substrate import home

    with home.throwaway_home():
        home.require_isolated_home()
        brain = make_brain(seed=seed, persist=True)
        try:
            try:
                _pose_part(
                    brain,
                    problem_id,
                    seed,
                    units=units,
                    epochs=epochs,
                    shuffle_labels=True,
                    reader_code=reader_code,
                    attempts=1 if reader_code == VRLS_CODE else 8,
                )
            except LedgerError as exc:  # the one attempt was not right: the loop asks for a second
                if reader_code != VRLS_CODE or "attempt would redraw" not in str(exc):
                    raise
            answers, labels, _m = _part_held(brain, seed, problem_id)
        finally:
            brain.close()
            del brain
            gc.collect()
    if not labels:
        return None, None
    acc = sum(a == y for a, y in zip(answers, labels, strict=True)) / len(labels)
    # REPORTED (review fold): a twin answering outside the task's labels scores 0 and passes (c) trivially
    outside = sum(a not in set(labels) for a in answers) / len(labels)
    return acc, outside


def q_gate(rec):
    """7a's dev gate (+ the plan lens's parts_informative clause, 7c, and T131's stricter per-part release
    check `part_release`, r1 2026-12-15): -> (passed, [failed clause names]).
    Each part gives at least two distinct answers over Q's read events and passes part_release on its own
    held events, Q's keyed weights moved past GATE_FLOOR from
    w0, some unit's out is above 0, TSHUF is material by the effect rule, and on the posed re-attempt the
    INTACT answers differ from NEUTER's and from RESET's."""
    ans = rec["answers"]
    clauses = {
        "parts_informative": all(n >= 2 for n in rec["part_answers_distinct"].values()),
        "parts_release": set(rec.get("part_release", {})) == set(Q_PARTS)
        and all(r["passed"] for r in rec["part_release"].values()),
        "weights_moved": rec["max_dw"] > GATE_FLOOR,
        "out_positive": rec["max_out"] > 0.0,
        # an identity shift (no delivered pair changes) is never material (code-lens fold 1)
        "tshuf_material": rec["tshuf_effect"]["material"]
        and rec["tshuf_effect"].get("slot_share") != 0,
        "intact_ne_neuter": ans["INTACT"] != ans["NEUTER"],
        "intact_ne_reset": ans["INTACT"] != ans["RESET"],
    }
    failed = [k for k, ok in clauses.items() if not ok]
    return not failed, failed


def composite_dev(
    seed, *, units=135, epochs=1, w0=Q_W0, teaches=Q_TEACHES, n_units=Q_UNITS, reader_code=None
):
    """DEV ONLY (7a r1): grow the parts through G3's taught path, bind Q with born units at w0, teach Q
    through `part_turns`, then read the four arms on the posed re-attempt -> a record with the gate's
    verdict and wall times. Refuses when G3's adapter refuses the seed. No D2 claim. `reader_code` marks
    the PARTS' posed reader (and their shuffled twins'); Q keeps the incumbent (a composite refuses it)."""
    import gc
    import time

    from snn_data_lake.engine.brain import make_brain
    from snn_data_lake.growth.growth_loop import LedgerError
    from snn_data_lake.readout.taught_problems import PROBLEMS
    from snn_data_lake.substrate import home

    why = [w for p in Q_PARTS for w in counted_d2_blockers(p, (seed,))]
    if why:
        raise D2Refused("; ".join(why))
    rec = {
        "seed": seed,
        "problem_id": D2_PROBLEM,
        "kind": "composite-dev",
        "w0": w0,
        "teaches": teaches,
        "q_units": n_units,
        "part_epochs": epochs,
        "part_reader_code": reader_code,
    }
    t0 = time.monotonic()
    # release check (c): each part's shuffled-label twin on its OWN throwaway Brain, run before this
    # seed's own home opens (throwaway homes are never nested)
    twins = {
        p: shuffled_twin_accuracy(seed, p, units=units, epochs=epochs, reader_code=reader_code)
        for p in Q_PARTS
    }
    with home.throwaway_home():
        home.require_isolated_home()
        brain = make_brain(seed=seed, persist=True)
        try:
            rec["composite_budget"] = _open_composite(brain, seed)
            rec["parts"] = {}
            for p in Q_PARTS:
                state = _pose_part(
                    brain, p, seed, units=units, epochs=epochs, reader_code=reader_code
                )
                a = brain._g9_actors[p]
                rec["parts"][p] = {
                    "state": state.state,
                    "units": len(a.units),
                    "solved": a.reader.solved is not None,
                }
            rec["part_release"] = {}
            for p in Q_PARTS:
                answers, labels, margins = _part_held(brain, seed, p)
                rec["part_release"][p] = part_release(answers, labels, margins, twins[p][0])
                rec["part_release"][p]["shuffled_outside_share"] = twins[p][1]
            rec["grow_s"] = round(time.monotonic() - t0, 1)
            q = _bind_q(brain, seed, w0=w0, n_units=n_units)
            w_bind = [q.port.weights[k] for k, _s, _t in _keyed(q)]
            q = teach_q(brain, seed, teaches)
            rec["teach_s"] = round(time.monotonic() - t0 - rec["grow_s"], 1)
            rec["max_dw"] = max(
                abs(q.port.weights[k] - w) for (k, _s, _t), w in zip(_keyed(q), w_bind)
            )
            rec["max_out"] = max(max(u.out) for u in q.units)
            n_q = len(list(PROBLEMS[D2_PROBLEM].episodes(seed, "future")))
            intact = _part_answers(brain, seed, n_q)
            shuffled = shuffled_delivery(intact)
            rec["part_answers_distinct"] = {
                p: len({a[i] for a in intact}) for i, p in enumerate(Q_PARTS)
            }
            rec["tshuf_effect"] = delivery_effect(q, intact, shuffled, q.reader.learner.tau)
            taught = [q.port.weights[k] for k, _s, _t in _keyed(q)]
            acc, ans = {}, {}
            arms = (
                ("INTACT", intact, None),
                ("NEUTER", intact, 0.0),
                ("RESET", intact, w0),
                ("TSHUF", shuffled, None),
            )
            rec["arm_weights"] = {arm: weights for arm, _a, weights in arms}
            for arm, answers, weights in arms:
                acc[arm], ans[arm] = q_reattempt(brain, q, seed, answers, weights=weights)
            _no_fault(brain, seed, "read Q")
            rec["restored"] = [q.port.weights[k] for k, _s, _t in _keyed(q)] == taught
            rec["q_birth_origins"] = sorted(
                {r["origin"] for r in brain.grower.ledger.units() if r["problem_id"] == D2_PROBLEM}
            )
            rec["accuracy"], rec["answers"] = acc, ans
            rec["gate"], rec["gate_failed"] = q_gate(rec)
            rec["composite_budget_end"] = _composite_record(brain.grower.ledger)
        except D2Refused as exc:
            rec["refused"] = str(exc)
        except LedgerError as exc:  # COMPOSITE_BUDGET_MISMATCH / a refused open: the seed is VOID
            rec["void"] = str(exc)
        finally:
            brain.close()
            del brain
            gc.collect()
    rec["wall_s"] = round(time.monotonic() - t0, 1)
    return rec


# ---- the compose driver (cq.and / cq.null; G2 2.19, G10 design r2): items paired by `items_in_order` -------
CQ_PROBLEMS = ("cq.and", "cq.null", "cq.projx", "cq.projt", "cq.nand", "hx.draw")
#: held-out exam X1 (G10 design PR 106 sec 12-13, B3a): hx.draw's own labelling raises; its label exists only
#: under a rule the scorer passes in, never looked up by id here
CQ_RULED = ("hx.draw",)


def _check_rule(rule):
    if rule is not None and not (
        isinstance(rule, tuple)
        and len(rule) == 2
        and isinstance(rule[0], str)
        and callable(rule[1])
    ):
        raise D2Refused(f"a rule is (name, fn), got {rule!r}")


def _ruled(problem, rule):
    """The scorer-side view of a compose problem under `rule` = (name, fn over the parts' LABELS): a copy
    whose labelling is fn(label_x, label_t); same id, items, splits and streams. The registered problem is
    not touched."""
    import copy

    from snn_data_lake.readout.taught_problems import PROBLEMS

    _name, fn = rule
    out = copy.copy(problem)
    out.labelling = lambda seed, item: fn(
        *(PROBLEMS[p].label(seed, x) for p, x in problem.part_items(item))
    )
    return out


def cq_parts_exact(brain, seed, problem):
    """G10 r1 item 2 / 2.19.8 item 3: each part's cold held read equals its LABEL on every one of its
    items (in the 8 teach pairs of `seed`) -> {part: [(item, answer, label)], "exact": bool}."""
    from snn_data_lake.readout.taught_problems import PROBLEMS, part_episode

    out, ok = {}, True
    items = {
        part: sorted(
            {
                x
                for item in problem.items(seed, "teach")
                for (q, x) in problem.part_items(item)
                if q == part
            }
        )
        for part in problem.parts
    }
    for part, xs in items.items():
        rows = []
        for x in xs:
            ans = brain._g9_actors[part].read_held([tuple(t) for t in part_episode(part, x)])
            rows.append((list(x), ans, PROBLEMS[part].label(seed, x)))
            ok = ok and ans == rows[-1][2]
        out[part] = rows
    out["exact"] = ok
    return out


def teach_q_compose(brain, seed, problem, n=Q_TEACHES, on_epoch=None):
    """Teach Q `n` episodes of its own teach stream; each Q episode is paired with the parts' label-free
    episodes of ITS item (`items_in_order`, 2.19.1), never by index modulo length. -> (actor, items).
    `on_epoch(actor)` (exam B0's stable-read regime) is called after each completed teach epoch."""
    import math

    from snn_data_lake.growth.grown_code import _drive
    from snn_data_lake.readout import posed_problem as pp
    from snn_data_lake.readout.taught_problems import part_episode

    # 7m fold: G10 r3.4's per-teach trace (as its red-3 driver records it, PR 99 01081bb4b): did Q's unit
    # reach threshold on the teach, and how many keyed rows of each part did the teach change
    trace = []
    real_eff = pp.PosedActor._effect_read_teach

    def eff(self, value, event_id, features, ranks, crossing, tau, afferents, delivered):
        mine = self.factory.get("problem_id") == problem.id and value["op"] == "teach"
        if mine:
            (u,) = self.units
            peak = max(
                _drive(u, ranks, tau, t, afferents=afferents) for t in range(1, u.window + 1)
            )
            w_before = list(self.port.weights)
            ans = self.reader.learner.respond(features)
        r = real_eff(self, value, event_id, features, ranks, crossing, tau, afferents, delivered)
        if mine:
            kd = _keyed(self)
            trace.append(
                {
                    "fired": peak >= u.threshold,
                    "right": ans == value["turns"][-1][2],
                    "events": {
                        p: sum(
                            1
                            for k, src, _t in kd
                            if src.startswith(p) and self.port.weights[k] != w_before[k]
                        )
                        for p in Q_PARTS
                    },
                }
            )
        return r

    epochs = math.ceil(n / len(problem.items(seed, "teach")))
    q_eps = [ep for epoch in problem.teach_epochs(seed, epochs) for ep in epoch]
    items = problem.items_in_order(seed, "teach", epochs=epochs)
    if len(q_eps) != len(items):
        raise D2Refused("items_in_order and teach_epochs disagree in length")
    steps = []
    pp.PosedActor._effect_read_teach = eff
    try:
        for i in range(n):
            q = brain._g9_actors[problem.id]
            before = [q.port.weights[k] for k, _s, _t in _keyed(q)]
            brain.learn_part_d_episode(
                problem.id,
                q_eps[i],
                neuron_mask=[True] * len(q.reader.learner.neurons),
                return_mask=[True] * len(q.port.rows),
                return_neutered=False,
                part_turns=[part_episode(part, x) for part, x in problem.part_items(items[i])],
            )
            _no_fault(brain, seed, "teach Q")
            q = brain._g9_actors[problem.id]
            if on_epoch is not None and (i + 1) % len(problem.items(seed, "teach")) == 0:
                on_epoch(q)
            steps += [
                abs(q.port.weights[k] - w)
                for (k, _s, _t), w in zip(_keyed(q), before, strict=True)
                if q.port.weights[k] != w
            ]
    finally:
        pp.PosedActor._effect_read_teach = real_eff
    per = len(problem.items(seed, "teach"))
    first2 = trace[: 2 * per]  # epochs 0-1
    right = [sum(t["right"] for t in trace[e : e + per]) for e in range(0, len(trace), per)]
    teach_q_compose.last_trace = {
        "right_per_epoch": right,
        "first_all_right_epoch": next((e for e, v in enumerate(right) if v == per), None),
        "fired_epochs01": sum(t["fired"] for t in first2),
        "events_epochs01": {p: sum(t["events"][p] for t in first2) for p in Q_PARTS},
        "teaches_traced": len(trace),
    }
    # the credit step (G10 r3.5's unit): the smallest per-row keyed change a teach made (None if none)
    teach_q_compose.last_credit_step = min(steps) if steps else None
    return brain._g9_actors[problem.id], items[:n]


def cq_read(brain, actor, seed, problem, *, weights=None, shift=None, split="future"):
    """Q's posed re-attempt on the future split, learning OFF, cold held reads (rolled back), with the
    parts' cold answers delivered PER ITEM. `shift` (TSHUF): pair j of the distinct pairs in first-pass
    read order is delivered pair (j + shift)'s answers, the same pairing on every pass (r2 item 2).
    -> {"pairs", "labels", "delivered", "answers" (one per distinct pair), "consistent", "events"}."""
    from snn_data_lake.readout.taught_problems import Turn, part_episode

    episodes = list(problem.episodes(seed, split))
    items = problem.items_in_order(seed, split)
    if len(episodes) != len(items):
        raise D2Refused(f"items_in_order and the {split} episodes disagree in length")
    order = list(dict.fromkeys(items))  # the distinct pairs, first-pass read order
    delivered = {
        it: tuple(
            brain._g9_actors[part].read_held([tuple(t) for t in part_episode(part, x)])
            for part, x in problem.part_items(it)
        )
        for it in order
    }
    sent = dict(delivered)
    if shift is not None:
        sent = {it: delivered[order[(j + shift) % len(order)]] for j, it in enumerate(order)}
    snap = actor.snapshot()
    got = {it: [] for it in order}
    labels = {}
    try:
        if weights is not None:
            for k, _s, _t in _keyed(actor):
                actor.port.weights[k] = float(weights)
        for it, ep in zip(items, episodes, strict=True):
            seen = [Turn(t.text, t.role, None) for t in ep]
            got[it].append(actor.read_held([tuple(t) for t in seen], parts=list(sent[it])))
            labels[it] = ep[-1].label
    finally:
        actor.rollback(snap)
    return {
        "pairs": [[list(x), list(t)] for x, t in order],
        "labels": [labels[it] for it in order],
        "delivered": [list(delivered[it]) for it in order],
        "sent": [list(sent[it]) for it in order],
        "answers": [got[it][0] for it in order],
        "consistent": all(len(set(v)) == 1 for v in got.values()),
        "events": sum(len(v) for v in got.values()),
    }


def cq_role_and_dw(actor, m_out=Q_M_OUT):
    """Q's single unit's out role (AND = votes GOAL, NOT_AND = votes GREET, None) and, per part,
    w[part:GOAL] - w[part:GREET] on that unit."""
    from snn_data_lake.readout.posed_problem import SOURCE_SEP, out_role

    labels = list(actor.factory["labels"])
    (u,) = actor.units
    k = out_role(u.out, m_out)
    role = None if k is None else {"GOAL": "AND", "GREET": "NOT_AND"}.get(labels[k])
    w = {(s, t): actor.port.weights[i] for i, s, t in _keyed(actor)}
    dw = {
        part: w[(f"{part}{SOURCE_SEP}GOAL", u.unit_id)] - w[(f"{part}{SOURCE_SEP}GREET", u.unit_id)]
        for part in Q_PARTS
    }
    return role, dw


def cq_label(out_step):
    """The cq.and result label (G10 r3, 7l); the out step multiplier is printed in it."""
    step = "absent (x1)" if out_step is None else f"x{float(out_step):g}"
    return f"role planted (NOT_AND), vote learned, out step tuned ({step}); label_1a, out term included, no margin floor; unclipped reader"


def compose_dev(
    seed,
    problem_id="cq.and",
    *,
    units=135,
    epochs=D2_EPOCHS,
    w0=CQ_W0,
    teaches=CQ_TEACHES,
    n_units=Q_UNITS,
    reader_code=D2_READER,
    born_out=CQ_BORN_OUT,
    q_reader_teach=CQ_READER_TEACH,
    out_step=CQ_OUT_STEP,
    planted=False,
    rule=None,
):
    """`rule` (B3a, exam X1): (name, fn) from the scorer; required for, and only for, a CQ_RULED problem,
    and only with `planted` until B3b. SCORER / B0 SIDE ONLY: the exam's examinee adapter never passes `rule`
    nor reads rec["rule"] or a rule-keyed verdict (C-5/C-6; B3b adds the static red with the adapter).
    `role_is_planted` (NOT_AND, out born on GREET) is judged for every rule: the plant does not depend on it.
    B3b hazard: the non-planted path reaches lookups by id that call teach_epochs (brain._g9_composite_probe,
    PosedActor.fires_on_taught / may_fire_on_taught, the actor rebuild), which would call hx's raising
    labelling; the planted-only refusal keeps them out of reach until B3b handles them. `planted` (D2-PC', the cq.and positive control): the parts are constructed stubs whose cold held
    reads are PLANTED to answer each item's own label (G10's red-3 plant); no growth and no part release.
    DEV ONLY until the counted D2 amendment: `compose_preflight` first, the parts grown by G3 under
    `reader_code` on Q's own composite ledger, the release preconditions (parts exact on every item
    before Q's teach and at Q's read; T131's (a), (b), (d) per part), Q (cq.and or cq.null) bound with
    born units, taught by item, and read in four arms by item -> a record with `cq_seed_met` (cq.and) or
    the null's signatures + LEAK (cq.null)."""
    import gc
    import statistics
    import time

    from snn_data_lake.engine.brain import make_brain
    from snn_data_lake.growth.growth_loop import LedgerError
    from snn_data_lake.readout.taught_problems import (
        PROBLEMS,
        compose_preflight,
        cq_cell,
        solves_stably,
    )
    from snn_data_lake.substrate import home

    if problem_id not in CQ_PROBLEMS or n_units != 1:
        raise D2Refused(
            f"compose_dev reads {CQ_PROBLEMS} with one Q unit, got {problem_id!r}, {n_units}"
        )
    _check_rule(rule)
    if (rule is not None) != (problem_id in CQ_RULED) or (rule is not None and not planted):
        raise D2Refused(f"{problem_id!r}: a rule is passed for {CQ_RULED} only, planted only (B3a)")
    rec = {
        "seed": seed,
        "problem_id": problem_id,
        "kind": "compose-dev",
        "preflight": sorted(compose_preflight()),
        "w0": w0,
        "w_in": Q_W_IN,
        "teaches": teaches,
        "part_epochs": epochs,
        "part_reader_code": reader_code,
        "born_out": born_out,
        "q_reader_teach": q_reader_teach,
        "out_step": out_step,
        "label": cq_label(out_step),
        "planted": planted,
    }
    if rule is not None:
        rec["rule"] = rule[0]
    why = [] if planted else [w for p in Q_PARTS for w in counted_d2_blockers(p, (seed,))]
    if why:
        raise D2Refused("; ".join(why))
    problem = PROBLEMS[problem_id] if rule is None else _ruled(PROBLEMS[problem_id], rule)
    t0 = time.monotonic()
    twins = (
        {}
        if planted
        else {
            p: shuffled_twin_accuracy(seed, p, units=units, epochs=epochs, reader_code=reader_code)
            for p in Q_PARTS
        }
    )
    with home.throwaway_home():
        home.require_isolated_home()
        brain = make_brain(seed=seed, persist=True)
        try:
            rec["composite_budget"] = _open_composite(brain, seed, problem_id)
            rec["parts"] = {}
            rec["part_release"] = {}
            if planted:
                _plant_parts(brain, seed, problem)
            for p in [] if planted else Q_PARTS:
                state = _pose_part(
                    brain, p, seed, units=units, epochs=epochs, reader_code=reader_code
                )
                actor = brain._g9_actors[p]
                rec["parts"][p] = {
                    "state": state.state,
                    "units": len(actor.units),
                    "lessons": actor.teaches,
                }
            for p in [] if planted else Q_PARTS:
                answers, labels, margins = _part_held(brain, seed, p)
                rec["part_release"][p] = part_release(answers, labels, margins, twins[p][0])
                rec["part_release"][p]["signed_form_lead"] = statistics.median(
                    _part_held.last_signed_margins
                )
                rec["part_release"][p]["shuffled_outside_share"] = twins[p][1]
            rec["parts_exact_before"] = cq_parts_exact(brain, seed, problem)
            q = _bind_q(
                brain,
                seed,
                w0=w0,
                n_units=n_units,
                problem_id=problem_id,
                born_out=born_out,
                reader_teach=q_reader_teach,
                out_step=out_step,
            )
            w_bind = [q.port.weights[k] for k, _s, _t in _keyed(q)]
            demo = []

            def demo_read(a, _brain=brain):
                r = cq_read(_brain, a, seed, problem, split="validation")
                demo.append(list(r["answers"]) == list(r["labels"]))

            on_epoch = None if rule is None else demo_read
            q, taught_items = teach_q_compose(brain, seed, problem, teaches, on_epoch=on_epoch)
            if rule is not None:  # B-M3: a label-free demo read after every teach epoch
                rec["demo_solved_per_epoch"] = demo
                rec["demo_stable"] = solves_stably(demo)
            rec["credit_step"] = teach_q_compose.last_credit_step
            rec["teach_trace"] = teach_q_compose.last_trace
            rec["taught_cells"] = sorted({cq_cell(it) for it in taught_items})
            rec["max_dw"] = max(
                abs(q.port.weights[k] - w) for (k, _s, _t), w in zip(_keyed(q), w_bind)
            )
            rec["max_out"] = max(max(u.out) for u in q.units)
            rec["role"], rec["dw"] = cq_role_and_dw(q)
            taught = [q.port.weights[k] for k, _s, _t in _keyed(q)]
            reads = {
                "INTACT": cq_read(brain, q, seed, problem),
                "NEUTER": cq_read(brain, q, seed, problem, weights=0.0),
                "RESET": cq_read(brain, q, seed, problem, weights=w0),
                "TSHUF": cq_read(brain, q, seed, problem, shift=CQ_SHIFT),
            }
            _no_fault(brain, seed, "read Q")
            rec["restored"] = [q.port.weights[k] for k, _s, _t in _keyed(q)] == taught
            rec["parts_exact_at_read"] = cq_parts_exact(brain, seed, problem)
            intact = reads["INTACT"]
            rec.update(
                pairs=intact["pairs"],
                labels=intact["labels"],
                delivered=[tuple(d) for d in intact["delivered"]],
                answers={arm: r["answers"] for arm, r in reads.items()},
                consistent={arm: r["consistent"] for arm, r in reads.items()},
                accuracy={
                    arm: sum(a == y for a, y in zip(r["answers"], intact["labels"], strict=True))
                    / len(r["answers"])
                    for arm, r in reads.items()
                },
            )
            seq = [tuple(d) for d in intact["delivered"]]
            rec["tshuf_effect"] = delivery_effect(
                q, seq, cq_tshuf_delivery(seq), q.reader.learner.tau
            )
            rec["preconditions"] = {
                "parts_release": planted or all(r["passed"] for r in rec["part_release"].values()),
                "weights_moved": rec["max_dw"] > GATE_FLOOR,
                "out_positive": rec["max_out"] > 0.0,
                "tshuf_material": rec["tshuf_effect"]["material"],
                "restored": rec["restored"],
                "consistent": all(rec["consistent"].values()),
            }
            rec["parts_exact"] = (
                rec["parts_exact_before"]["exact"] and rec["parts_exact_at_read"]["exact"]
            )
            if (
                rule is not None
            ):  # B0 measures the signatures; the sign clause is reported, not judged
                rec["verdict"], rec["verdict_reasons"] = cq_seed_met(
                    rec, problem_id=problem_id, fn=rule[1], signature=None
                )
                rec["verdict_reasons"] = [
                    r.replace("delivery's AND", f"delivery's {rule[0]}")
                    for r in rec["verdict_reasons"]
                ]
            elif problem_id in CQ_MAPS:
                rec["verdict"], rec["verdict_reasons"] = cq_seed_met(rec, problem_id=problem_id)
                if problem_id != "cq.and":  # 7p: a "not AND" mechanism check, reported, never a bar
                    rec["null_signatures"] = (
                        cq_null_signatures(rec) if rec["credit_step"] is not None else None
                    )
            else:
                rec["null_signatures"] = (
                    cq_null_signatures(rec) if rec["credit_step"] is not None else None
                )
                # 2.19.7 item 6 / 2.19.8 item 2: Q's reads are cold and learning-off (stateless), so a
                # cq.null INTACT accuracy above 4/8 is a LEAK red (text or state reaching Q), never a result
                rec["leak"] = rec["accuracy"]["INTACT"] > 0.5
            rec["composite_budget_end"] = _composite_record(brain.grower.ledger, problem_id)
        except D2Refused as exc:
            rec["refused"] = str(exc)
        except LedgerError as exc:
            rec["void"] = str(exc)
        finally:
            brain.close()
            del brain
            gc.collect()
    rec["wall_s"] = round(time.monotonic() - t0, 1)
    return rec


def _plant_parts(brain, seed, problem):
    """D2-PC': each part is a constructed stub whose cold held read answers its item's own label (the plant
    of G10's red-3 driver, PR 99 01081bb4b `run`), over the teach and future items of `problem`."""
    from snn_data_lake.readout.taught_problems import PROBLEMS, part_episode

    for i, p in enumerate(Q_PARTS):
        _bind_stub_part(brain, p, seed, 900 + i)
    for p in Q_PARTS:
        table = {
            tuple(tuple(t) for t in part_episode(p, x)): PROBLEMS[p].label(seed, x)
            for it in problem.items(seed, "teach") + problem.items(seed, "future")
            for (q, x) in problem.part_items(it)
            if q == p
        }
        brain._g9_actors[p].read_held = lambda turns, *, _t=table, **kw: _t[
            tuple(tuple(t) for t in turns)
        ]


# ---- counted D2 on cq.and (design 7l-7m; SEEDS.md lines 159/166 and 167) ------------------------------
# D2-PC' block: SEEDS.md line 168, 9544-9554 (CQ.11; inside G3's SEED_BLOCK). Line 167 (50468-50479) was
# TOUCHED by a run refused at Q's birth (outside SEED_BLOCK): no outcome data, never reused.
CQ_PC_SEEDS = tuple(range(9544, 9555))
CQ_FIXTURE = (9901, 9902, 9903)  # exposed dev seeds inside G3's SEED_BLOCK, never counted
CQ_READ_N = 8
# 7m fold (plan HIGH 2): the learner-free label screen, computed from labels only and committed pre-data;
# a red recomputes it. Screened seeds are skipped (never run) and reported.
CQ_SCREENED = frozenset({9534, 9539})


def _stamp(rec):
    rec["code_sha256"] = _file_sha()
    return rec


def cq_pc_seed(seed):
    """One D2-PC' seed: cq.and at the pin with PLANTED parts -> its record (verdict by cq_seed_met)."""
    return _stamp(compose_dev(seed, "cq.and", planted=True))


def _one_sha(records):
    shas = {r.get("code_sha256") for r in records}
    if len(shas) != 1 or None in shas:
        raise D2Refused(
            f"records come from more than one code sha (or none): {sorted(map(str, shas))}"
        )
    return shas.pop()


def read_cq_pc(records, expect_sha=None):
    """D2-PC' MET iff every screen-passing seed of the block ran and is MET (at least CQ_READ_N), each planted cq.and
    from one code sha (`expect_sha` when given). A positive control has no majority rule and no reserve."""
    if not records:
        raise D2Refused("no D2-PC' record to read")
    ran = [r for r in records if not r.get("screened")]
    sha = _one_sha(ran)
    if expect_sha is not None and sha != expect_sha:
        raise D2Refused(f"D2-PC' records are from {sha[:8]}, not {expect_sha[:8]}")
    bad_shape = [
        r["seed"] for r in ran if r.get("planted") is not True or r.get("problem_id") != "cq.and"
    ]
    rows = {r["seed"]: r.get("verdict") for r in ran}
    return {
        "CQ-CONTROL": not bad_shape
        and sorted(r["seed"] for r in ran) == [s for s in CQ_PC_SEEDS if s not in CQ_SCREENED]
        and len(ran) >= CQ_READ_N
        and all(v == "MET" for v in rows.values()),
        "per_seed": rows,
        "screened": sorted(r["seed"] for r in records if r.get("screened")),
        "not_planted_cq_and": bad_shape,
        "reasons": {
            r["seed"]: r.get("verdict_reasons")
            or r.get("refused")
            or r.get("void")
            or r.get("reason")
            for r in ran
            if r.get("verdict") != "MET"
        },
        "code_sha256": sha,
        "label": cq_label(CQ_OUT_STEP),
        "note": "planted part answers; a positive control of the instrument, credits nothing to PD-R4",
    }


def cq_counted_seed(seed):
    """One counted seed: cq.and and its null cq.null, each on its own throwaway Brain. Each half is kept
    even when the other raises (code HIGH 2): an error in a half is recorded in that half."""
    out = {"seed": seed}
    for key, pid in (("and", "cq.and"), ("null", "cq.null")):
        try:
            out[key] = compose_dev(seed, pid)
        except Exception as exc:
            out[key] = {"seed": seed, "problem_id": pid, "error": f"{type(exc).__name__}: {exc}"}
    return _stamp(out)


def cq_seed_read(rec):
    """A counted seed is READ iff its cq.and verdict is MET or NOT MET (not NOT READ, refused, VOID,
    errored or screened)."""
    return rec.get("and", {}).get("verdict") in ("MET", "NOT MET")


def cq_null_exercised(null):
    """G10 r3.4's test (red-3 `null_read`): Q's unit reached threshold on a teach in epochs 0-1 and each
    part had at least 2 gross credit events there; plus parts exact and a credit step (signatures need
    it). A null missing any of these is NOT exercised."""
    tr = null.get("teach_trace") or {}
    ev = tr.get("events_epochs01") or {}
    return (
        bool(null.get("parts_exact"))
        and isinstance(null.get("credit_step"), float)
        and null.get("null_signatures") is not None
        and tr.get("fired_epochs01", 0) >= 1
        and set(ev) == set(Q_PARTS)
        and all(v >= 2 for v in ev.values())
    )


def _null_leak(null):
    """LEAK is judged only where the null's parts are exact (delivery = truth); else reported, never LEAK."""
    return bool(null.get("parts_exact")) and bool(null.get("leak"))


def read_cq_counted(records, expect_sha=None):
    """Block read (design 7m r1): the first CQ_READ_N READ seeds in run order (confirmatory, then reserve
    ascending; screened seeds never run). Pooled (c) = pooled_shuffled over those seeds' cq.and part
    cells (16). PD-R4: VOID on any null LEAK on any run seed, or on a READ seed whose null errored, refused
    or VOIDed; NOT READ with fewer than 8 READ or pooled (c) failing; MET iff all 8 MET; else NOT MET.
    Answer-specific iff MET, all 8 read seeds' nulls EXERCISED with neither signature, and the nulls'
    own pooled (c) (16 cells) passes. One code sha across records (`expect_sha` when given)."""
    ran = [r for r in records if not r.get("screened")]
    sha = _one_sha(ran)
    if expect_sha is not None and sha != expect_sha:
        raise D2Refused(f"counted records are from {sha[:8]}, not {expect_sha[:8]}")
    read = [r for r in ran if cq_seed_read(r)][:CQ_READ_N]
    pooled = pooled_shuffled([r["and"] for r in read])
    nulls = {r["seed"]: r.get("null", {}) for r in read}
    out = {
        "read_seeds": [r["seed"] for r in read],
        "spent_seeds": [r["seed"] for r in ran],
        "screened": sorted(r["seed"] for r in records if r.get("screened")),
        "not_read": {
            r["seed"]: r.get("and", {}).get("verdict_reasons")
            or r.get("and", {}).get("refused")
            or r.get("and", {}).get("void")
            or r.get("and", {}).get("error")
            or r.get("reason")
            for r in ran
            if not cq_seed_read(r)
        },
        "per_seed": {r["seed"]: r["and"]["verdict"] for r in read},
        "met_reasons": {r["seed"]: r["and"].get("verdict_reasons") for r in read},
        "accuracy": {r["seed"]: r["and"].get("accuracy") for r in read},
        "nulls": {
            s: {
                "exercised": cq_null_exercised(n),
                "signatures": n.get("null_signatures"),
                "leak": _null_leak(n),
                "broken": any(k in n for k in ("error", "refused", "void")) or "accuracy" not in n,
            }
            for s, n in nulls.items()
        },
        "leaks": sorted(r["seed"] for r in ran if _null_leak(r.get("null", {}))),
        "pooled_shuffled": pooled,
        "null_pooled_shuffled": pooled_shuffled([n for n in nulls.values()]),
        "code_sha256": sha,
        "label": cq_label(CQ_OUT_STEP),
    }
    if out["leaks"] or any(n["broken"] for n in out["nulls"].values()):
        out["PD-R4"] = "VOID"
    elif len(read) < CQ_READ_N or not pooled.get("passed"):
        out["PD-R4"] = "NOT READ"
    else:
        out["PD-R4"] = "MET" if all(v == "MET" for v in out["per_seed"].values()) else "NOT MET"
    out["answer_specific"] = (
        out["PD-R4"] == "MET"
        and len(out["nulls"]) == CQ_READ_N
        and all(n["exercised"] and n["signatures"] == [] for n in out["nulls"].values())
        and out["null_pooled_shuffled"]["passed"]
    )
    return out


# ---- 7p (B+): the four-arm control block (SEEDS.md line 169) -------------------------------------------
CQ_CTL_SEEDS = tuple(range(9555, 9567))
# the committed per-arm label screen over the block (a seed runs only if every arm passes; a red recomputes it)
CQ_CTL_SCREENED = frozenset({9555, 9558, 9560})


def cq_ctl_seed(seed):
    """One control seed: each arm of CQ_CTL_ARMS on its own throwaway Brain at the 7l pin; an arm that
    raises is kept as an error record in its slot."""
    out = {"seed": seed}
    for pid in CQ_CTL_ARMS:
        try:
            out[pid] = compose_dev(seed, pid)
        except Exception as exc:
            out[pid] = {"seed": seed, "problem_id": pid, "error": f"{type(exc).__name__}: {exc}"}
    return _stamp(out)


def _arm_broken(arm):
    """An arm that errored, refused or VOIDed, or holds no verdict (missing) -> True."""
    return any(k in arm for k in ("error", "refused", "void")) or "verdict" not in arm


def cq_ctl_seed_read(rec):
    """A control seed is READ iff every arm is READ (MET or NOT MET); NOT READ causes are Q-independent."""
    return all(rec.get(a, {}).get("verdict") in ("MET", "NOT MET") for a in CQ_CTL_ARMS)


def _cross_acc(answers, labels):
    return sum(a == y for a, y in zip(answers, labels, strict=True)) / len(labels)


def read_cq_ctl(records, expect_sha=None):
    """7p block read: the first CQ_READ_N READ seeds in run order (screened seeds never run). VOID if any
    arm on a run seed errored, refused or VOIDed (an instrument red). NOT READ with fewer than 8 READ seeds
    or pooled (c) over the 8 seeds' cq.and part cells failing. CONTROL-MET iff every arm is MET on all 8.
    Selectivity per seed and arm = own-label INTACT accuracy minus the mean INTACT accuracy against the
    other arms' labels on the same pairs (reported, never barred)."""
    ran = [r for r in records if not r.get("screened")]
    sha = _one_sha(ran)
    if expect_sha is not None and sha != expect_sha:
        raise D2Refused(f"control records are from {sha[:8]}, not {expect_sha[:8]}")
    # 7r fold (both readers): ANY arm that errored, refused, VOIDed or is missing on ANY run seed VOIDs
    # the block, NOT READ or not (an arm's own refusal or crash is an instrument red, never a reserve draw)
    broken = {
        r["seed"]: [a for a in CQ_CTL_ARMS if _arm_broken(r.get(a, {}))]
        for r in ran
        if any(_arm_broken(r.get(a, {})) for a in CQ_CTL_ARMS)
    }
    read = [r for r in ran if cq_ctl_seed_read(r)][:CQ_READ_N]
    pooled = pooled_shuffled([r["cq.and"] for r in read])
    sel = {}
    for r in read:
        sel[r["seed"]] = {}
        for a in CQ_CTL_ARMS:
            mine = r[a]["answers"]["INTACT"]
            others = [_cross_acc(mine, r[b]["labels"]) for b in CQ_CTL_ARMS if b != a]
            sel[r["seed"]][a] = _cross_acc(mine, r[a]["labels"]) - sum(others) / len(others)
    out = {
        "read_seeds": [r["seed"] for r in read],
        "spent_seeds": [r["seed"] for r in ran],
        "screened": sorted(r["seed"] for r in records if r.get("screened")),
        "not_read": {
            r["seed"]: {
                a: r.get(a, {}).get("verdict_reasons")
                or r.get(a, {}).get("refused")
                or r.get(a, {}).get("void")
                or r.get(a, {}).get("error")
                for a in CQ_CTL_ARMS
            }
            for r in ran
            if not cq_ctl_seed_read(r)
        },
        "broken": broken,
        "per_seed": {r["seed"]: {a: r[a]["verdict"] for a in CQ_CTL_ARMS} for r in read},
        "met_reasons": {r["seed"]: {a: r[a]["verdict_reasons"] for a in CQ_CTL_ARMS} for r in read},
        "accuracy": {r["seed"]: {a: r[a].get("accuracy") for a in CQ_CTL_ARMS} for r in read},
        "dw": {r["seed"]: {a: r[a].get("dw") for a in CQ_CTL_ARMS} for r in read},
        "not_and_signatures": {
            r["seed"]: {a: r[a].get("null_signatures") for a in CQ_CTL_ARMS[1:]} for r in read
        },
        "selectivity": sel,
        "pooled_shuffled": pooled,
        "code_sha256": sha,
        "label": cq_label(CQ_OUT_STEP),
    }
    if broken:
        out["CONTROL"] = "VOID"
    elif len(read) < CQ_READ_N or not pooled.get("passed"):
        out["CONTROL"] = "NOT READ"
    else:
        ok = all(v == "MET" for row in out["per_seed"].values() for v in row.values())
        out["CONTROL"] = "MET" if ok else "NOT MET"
    return out


# ---- posed-channel positive control (design 7e, settled in 7d; block 11526-11533, SEEDS.md line 158) ----
# A CONSTRUCTED population end to end: plain constructed parts (bound only so the composite has parts; their own
# answers are never read) and a constructed Q with one unit per label, out one-hot on that label, every keyed
# source part:label attached to its label's unit. The parts' answers are PLANTED: each Q read event is delivered
# its own probe label from both parts (the oracle). It shows only that this instrument sees a cross-actor return
# on Q's posed re-attempt (P2.4's reach for PD-P2); it credits nothing to D.6, PD-R4 or connection 6. No teaching.
PC_SEEDS = tuple(range(11526, 11534))
PC_OUT = 4.0  # planted out of each label unit on its own label: the canonical out band (out_w_max 4.0); 1.0 failed fixture 261102 (reader margin)
PC_W = 1.0  # planted keyed weight (two packets at offset 2 cross the 0.5 threshold)
PC_ARMS = ("INTACT", "NEUTER", "TSHUF")
# D2-PC's pin (b41d7088): the block runs only from a file that hashes to this; any later head refuses it
D2_PC_PIN = "89735ee0f54b7f8bf44b51a99357060737bad4ac7f9f0deb80302dbf8dfc524f"


def _bind_stub_part(brain, problem_id, seed, unit_id):
    """A plain CONSTRUCTED part with one silent unit: it exists so Q may bind. Its own (unplanted) answer
    is read only as the exam's CONST arm (hx_examinee, B3b): a constant delivery."""
    from snn_data_lake.growth.grown_code import GrownUnit
    from snn_data_lake.readout.posed_problem import unit_rows

    labels = list(brain.brain._ixn.responses)
    unit = GrownUnit(unit_id, (0.0,) * 52, 0.5, 12, 1, (0.0,) * len(labels))
    factory = {
        "problem_id": problem_id,
        "labels": labels,
        "seed": seed,
        "arm": "RSTDP_BRAIN",
        "population_origin": "constructed",
        "units": unit_rows((unit,)),
        "birth_rows": [],
        "w_feed": [[0.0] for _ in range(256)],
        "t_post_g": 15.0,
        "source_signs": dict.fromkeys(labels, 1),
        "attachments": [
            {
                "source": lab,
                "target": unit_id,
                "sign": 1,
                "weight": 0.0,
                "delay": 0,
                "receipt": "3" * 64,
            }
            for lab in labels
        ],
        "out_eligible": [[True] * len(labels)],
    }
    brain.bind_part_d_reader(factory)
    _no_fault(brain, seed, f"bind stub part {problem_id}")


def _bind_planted_q(brain, seed, *, out=PC_OUT, w=PC_W):
    """Q (c1d) with one constructed unit per label: out one-hot `out` on its label, keyed source part:label
    attached to it at `w` -> the actor."""
    from snn_data_lake.growth.grown_code import GrownUnit
    from snn_data_lake.readout import posed_problem as pp

    labels = list(brain.brain._ixn.responses)
    first = 1000
    units = tuple(
        GrownUnit(
            first + i,
            (0.0,) * 52,
            0.5,
            12,
            1,
            tuple(out if k == i else 0.0 for k in range(len(labels))),
        )
        for i in range(len(labels))
    )
    factory = {
        "problem_id": D2_PROBLEM,
        "labels": labels,
        "seed": seed,
        "arm": "RSTDP_BRAIN",
        "population_origin": "constructed",
        "units": pp.unit_rows(units),
        "birth_rows": [],
        "w_feed": [[0.0] * len(units) for _ in range(256)],
        "t_post_g": 15.0,
        "source_signs": dict.fromkeys((*labels, *pp.composite_sources(list(Q_PARTS), labels)), 1),
        "attachments": [
            {
                "source": f"{p}{pp.SOURCE_SEP}{lab}",
                "target": first + i,
                "sign": 1,
                "weight": float(w),
                "delay": 0,
                "receipt": "3" * 64,
            }
            for p in Q_PARTS
            for i, lab in enumerate(labels)
        ],
        "out_eligible": [[True] * len(labels) for _ in units],
        "composite": {"parts": list(Q_PARTS), "offsets": list(pp.COMPOSITE_OFFSETS)},
        "answer": pp.COMPOSITE_ANSWER,
        "m_out": Q_M_OUT,
        "out_rule": "1a",
    }
    brain.bind_part_d_reader(factory)
    _no_fault(brain, seed, "bind planted Q")
    return brain._g9_actors[D2_PROBLEM]


# ---- counted D2 on cq.and (G10 design r2, PR 92 ddb04a37; pure rules, the driver binds them) ----------
CQ_GOAL, CQ_GREET = "GOAL", "GREET"
CQ_SHIFT = 4  # TSHUF over the 8 DISTINCT pairs in read order, by 4, the same pairing on every pass (r2 item 2)
CQ_ROLES = {
    "AND": 1,
    "NOT_AND": -1,
}  # role-signed direction of w[part:GOAL] - w[part:GREET] (r2 item 3)


def cq_and(a_xor, a_twin):
    """cq.and's function of the delivered (or true) part answers: GOAL iff both are GOAL."""
    return CQ_GOAL if a_xor == CQ_GOAL and a_twin == CQ_GOAL else CQ_GREET


# 7p (B+): the taught cell maps over the parts' (xor, twin) answers; RR is never taught or read. Each arm's
# per-part net dw signature at >= 2 credit steps: -1 = the NOT_AND sign, +1 = the opposite, 0 = below 2 steps
# (measured on exposed fixture 9901, planted path: and -3/-3 steps, projx -3/+1, projt 0/-4, nand +4/+4).
CQ_MAPS = {
    "cq.and": lambda x, t: cq_and(x, t),
    "cq.projx": lambda x, t: x,
    "cq.projt": lambda x, t: t,
    "cq.nand": lambda x, t: CQ_GREET if (x, t) == (CQ_GOAL, CQ_GOAL) else CQ_GOAL,
}
CQ_SIGNATURES = {
    "cq.and": {"ii.xor": -1, "ii.twin": -1},
    "cq.projx": {"ii.xor": -1, "ii.twin": 0},
    "cq.projt": {"ii.xor": 0, "ii.twin": -1},
    "cq.nand": {"ii.xor": 1, "ii.twin": 1},
}
CQ_CTL_ARMS = ("cq.and", "cq.projx", "cq.projt", "cq.nand")


def cq_signature_ok(dw, step, want):
    """Per-part dw against a signature: +-1 = that sign with |dw| >= 2 steps; 0 = |dw| < 2 steps."""
    if not (isinstance(step, float) and step > 0.0):
        return False
    for p, w in want.items():
        big = abs(dw[p]) >= 2 * step
        if w == 0 and big:
            return False
        if w != 0 and not (big and (dw[p] > 0) - (dw[p] < 0) == w):
            return False
    return True


def cq_tshuf_delivery(delivered, shift=CQ_SHIFT):
    """-> the answer-shuffled delivery over the distinct pairs in read order: pair j receives pair
    (j + shift) % n's delivered answers. Refuses an empty list."""
    n = len(delivered)
    if not n:
        raise D2Refused("TSHUF over no pairs")
    return [delivered[(j + shift) % n] for j in range(n)]


CQ_Q_INDEPENDENT = ("parts_release", "restored", "consistent")  # 7m fold: NOT READ causes free of Q
CQ_Q_DEPENDENT = (
    "weights_moved",
    "out_positive",
    "tshuf_material",
)  # failing = NOT MET, never NOT READ


def cq_seed_met(rec, planted_role="NOT_AND", problem_id="cq.and", fn=None, signature=...):
    """One cq.and seed under MET r3 (7m, folding both readers) -> (verdict, reasons). NOT READ only for
    causes that do not depend on Q: parts not exact on every item (before teach and at read), part release
    (a)/(b)/(d), restored or consistent false, or the learner-free label screen (the shifted delivery's
    AND equals the labels). Every other failure, including Q's own preconditions (weights moved, out
    positive, TSHUF material) and a lost role, is NOT MET with its reason. MET iff: INTACT is the truth;
    TSHUF follows the shift; INTACT differs from NEUTER, RESET and TSHUF; Q's role is the PLANTED role;
    each part's net dw has the planted role's sign with |net dw| >= 2 credit steps (red-3 check 5).
    `problem_id` (7p): any arm of CQ_MAPS; its map replaces AND in the screen and TSHUF clause, and its
    CQ_SIGNATURES entry replaces sign_by_role (cq.and's entry is exactly the clause above). B3a: a ruled
    run passes its rule's `fn`, and `signature=None` drops the sign clause (B0 measures it)."""
    fn = CQ_MAPS[problem_id] if fn is None else fn
    signature = CQ_SIGNATURES[problem_id] if signature is ... else signature
    why = []
    pre = rec.get("preconditions") or {}
    if not rec.get("parts_exact"):
        why.append("parts not exact on every item")
    for k in CQ_Q_INDEPENDENT:
        if not pre.get(k):
            why.append(f"precondition {k} failed")
    labels, delivered, ans = rec["labels"], rec["delivered"], rec["answers"]
    tshuf_truth = [fn(*d) for d in cq_tshuf_delivery(delivered)]
    if tshuf_truth == list(labels):
        why.append("the shifted delivery's AND equals the true labels on every pair")
    if why:
        return "NOT READ", why
    intact = ans["INTACT"]
    step = rec.get("credit_step")
    clauses = {k: bool(pre.get(k)) for k in CQ_Q_DEPENDENT}
    clauses.update(
        {
            "role_is_planted": rec.get("role") == planted_role,
            "intact_is_truth": list(intact) == list(labels),
            "tshuf_follows_shift": list(ans["TSHUF"]) == tshuf_truth,
            "intact_ne_neuter": list(intact) != list(ans["NEUTER"]),
            "intact_ne_reset": list(intact) != list(ans["RESET"]),
            "intact_ne_tshuf": list(intact) != list(ans["TSHUF"]),
        }
    )
    if signature is not None:
        clauses["sign_by_role"] = cq_signature_ok(rec["dw"], step, signature)
    failed = [k for k, ok in clauses.items() if not ok]
    return ("MET" if not failed else "NOT MET"), failed


def cq_tshuf_screen(seed, problem_id="cq.and", rule=None):
    """7m fold (plan HIGH 2): the learner-free label screen (G10 `tshuf_ok`) -> True iff the arm's map of
    the shifted TRUE part labels differs from its map of the true part labels on at least one read pair
    (7p: per arm; cq.and's labels are its map of the part labels, so the cq.and screen is unchanged).
    B3a: a CQ_RULED problem needs the scorer's `rule` and reads its OWN future split (hx's held-out pairs)."""
    from snn_data_lake.readout.taught_problems import PROBLEMS

    _check_rule(rule)
    if (rule is not None) != (problem_id in CQ_RULED):
        raise D2Refused(f"{problem_id!r}: a rule is passed for {CQ_RULED} only")
    # cq.*: the pairs and the future stream are the same for every arm
    problem = PROBLEMS["cq.and" if rule is None else problem_id]
    fn = CQ_MAPS[problem_id] if rule is None else rule[1]
    order = list(dict.fromkeys(problem.items_in_order(seed, "future")))
    delivered = [
        tuple(PROBLEMS[p].label(seed, x) for p, x in problem.part_items(it)) for it in order
    ]
    labels = [fn(*d) for d in delivered]
    return [fn(*d) for d in cq_tshuf_delivery(delivered)] != labels


# ---- exam X1 B0 (G10 design sec 11 A4, 12 A-4 / B-6): the planted 6-rule pre-estimate on exposed fixtures ----
HX_B0_SEEDS = (9901, 9902, 9903, 9991)  # exposed fixtures inside G3's SEED_BLOCK; in no block


def hx_b0_read(records):
    """records: {rule: [compose_dev planted records, one per fixture seed]} -> per rule: seeds that miss the
    stable demo solve or any held-out item, FAIL iff more than 1 of its seeds miss; and the MEASURED
    per-part dw signature per seed (+-1 at >= 2 credit steps, else 0). Any FAIL returns the design to the
    lenses (post-data); no per-rule retuning."""
    out = {}
    for rule, recs in records.items():
        miss = [
            r["seed"]
            for r in recs
            if not r.get("demo_stable") or list(r["answers"]["INTACT"]) != list(r["labels"])
        ]
        sig = []
        for r in recs:
            step = r.get("credit_step") or 0.0
            sig.append(
                {
                    p: (0 if not step or abs(d) < 2 * step else (1 if d > 0 else -1))
                    for p, d in r["dw"].items()
                }
            )
        out[rule] = {
            "seeds": [r["seed"] for r in recs],
            "missed": miss,
            "fail": len(miss) > 1,
            "signatures": sig,
            "verdicts": [r.get("verdict") for r in recs],
        }
    return out


CQ_PLANTED_ROLE = "NOT_AND"  # G10 r3.1: Q's out is born on GREET, so the role is planted NOT_AND


def cq_null_signatures(rec, planted_role=CQ_PLANTED_ROLE):
    """cq.null judged on mechanism against the PLANTED role (G10 r3.5, amends r2 item 4) -> the signatures
    its Q shows: "and_pattern" (INTACT's answers at the read equal cq_and of the delivered answers on all 8
    distinct read pairs) and "role_sign" (net dw = w[part:GOAL] - w[part:GREET] has the planted role's
    sign on BOTH parts with |net dw| >= 2 credit steps on each; `rec["credit_step"]` is required).
    Answer-specific is claimed only if cq.and is MET and an exercised null shows neither."""
    step = rec.get("credit_step")
    if not (isinstance(step, float) and step > 0.0):
        raise D2Refused("cq_null_signatures needs the credit step (a positive float)")
    out = []
    if list(rec["answers"]["INTACT"]) == [cq_and(*d) for d in rec["delivered"]]:
        out.append("and_pattern")
    want = CQ_ROLES[planted_role]
    if all(
        (rec["dw"][p] > 0) - (rec["dw"][p] < 0) == want and abs(rec["dw"][p]) >= 2 * step
        for p in Q_PARTS
    ):
        out.append("role_sign")
    return out


def pc_met_rule(rec):
    """The posed-channel control's MET rule (pre-data, design 7e, amendment D2-PC; frozen by its amendment before any block
    seed): -> (met, [failed clause names]). INTACT answers the delivered label on every event, TSHUF answers
    the SHIFTED delivered label on every event (the answer follows the delivery), TSHUF differs from INTACT,
    and NEUTER differs from INTACT (without the return the answers are the reader's own)."""
    ans, delivered = rec["answers"], rec["delivered"]
    shifted = [a[0] for a in shuffled_delivery([[x] for x in delivered])]
    clauses = {
        "intact_follows_delivery": ans["INTACT"] == delivered,
        "tshuf_follows_delivery": ans["TSHUF"] == shifted,
        "tshuf_ne_intact": ans["TSHUF"] != ans["INTACT"],
        "neuter_ne_intact": ans["NEUTER"] != ans["INTACT"],
    }
    failed = [k for k, ok in clauses.items() if not ok]
    return not failed, failed


def posed_control_seed(seed):
    """One posed-channel control seed on a private throwaway Brain -> its record. A seed that cannot be
    built is recorded NOT MET with its reason, never dropped."""
    import gc

    from snn_data_lake.engine.brain import make_brain
    from snn_data_lake.readout.taught_problems import PROBLEMS
    from snn_data_lake.substrate import home

    rec = {
        "seed": seed,
        "kind": "posed-channel-control",
        "met": False,
        "failed": None,
        "out": PC_OUT,
        "w": PC_W,
    }
    with home.throwaway_home():
        home.require_isolated_home()
        brain = make_brain(seed=seed, persist=True)
        try:
            for i, p in enumerate(Q_PARTS):
                _bind_stub_part(brain, p, seed, 900 + i)
            q = _bind_planted_q(brain, seed)
            labels = [
                t.label
                for ep in PROBLEMS[D2_PROBLEM].episodes(seed, "future")
                for t in ep
                if t.role == "probe"
            ]
            oracle = [[y] * len(Q_PARTS) for y in labels]
            rec["delivered"] = labels
            acc, ans = {}, {}
            for arm, answers, weights in (
                ("INTACT", oracle, None),
                ("NEUTER", oracle, 0.0),
                ("TSHUF", shuffled_delivery(oracle), None),
            ):
                acc[arm], ans[arm] = q_reattempt(brain, q, seed, answers, weights=weights)
            _no_fault(brain, seed, "read")
            rec["accuracy"], rec["answers"] = acc, ans
            rec["neuter_flipped_events"] = sum(
                a != b for a, b in zip(ans["NEUTER"], ans["INTACT"], strict=True)
            )
            shifted = [a[0] for a in shuffled_delivery(oracle)]
            rec["shift_share"] = sum(a != b for a, b in zip(shifted, labels, strict=True)) / len(
                labels
            )
            rec["met"], rec["failed"] = pc_met_rule(rec)
        except Exception as exc:  # a seed never kills the block or its records
            rec["met"], rec["failed"] = False, [f"{type(exc).__name__}: {exc}"]
            rec["error"] = True
        finally:
            try:
                brain.close()
            except (
                Exception
            ) as exc:  # code-lens fold: a close fault never replaces the built record
                rec["close_error"] = f"{type(exc).__name__}: {exc}"
            del brain
            gc.collect()
    return rec


def met_rule(rec):
    """PD-P2's frozen MET rule for one seed (D2-PD-P2 amendment 2026-12-14): -> (met, reason or None).
    baseline = the chat answer to QUERY before bind; target = the first response label that differs from
    it. MET iff the return learned, the answer before teaching is the baseline, INTACT gives the target and
    NEUTER, ZERO and LATE all give the baseline."""
    if not rec.get("return_learned"):
        return False, "return did not learn"
    if rec["before_teach"] != rec["baseline"]:
        return False, "the answer before teaching was not the baseline"
    a = rec["answers"]
    if a["INTACT"] != rec["target"]:
        return False, "INTACT did not give the planted target"
    off = [arm for arm in ("NEUTER", "ZERO", "LATE") if a[arm] != rec["baseline"]]
    if off:
        return False, f"{', '.join(off)} did not give the baseline"
    return True, None


def read_pd_p2(records):
    """PD-P2 MET iff every seed is MET (a positive control has no majority rule); a seed whose return did
    not learn is NOT MET with its reason, never dropped."""
    if not records:
        raise D2Refused("no PD-P2 record to read")
    rows = {r["seed"]: r["met"] for r in records}
    return {
        "PD-P2": all(rows.values()),
        "per_seed": rows,
        "reasons": {r["seed"]: r.get("reason") for r in records if not r["met"]},
        "instrument_limit": INSTRUMENT_LIMIT,
        "note": "the chat channel only; the posed re-attempt is reported, it has no positive control yet",
    }


def read_pc(records):
    """The posed-channel control MET iff every seed is MET (a positive control has no majority rule)."""
    if not records:
        raise D2Refused("no posed-channel control record to read")
    rows = {r["seed"]: r["met"] for r in records}
    return {
        "POSED-CONTROL": all(rows.values()),
        "per_seed": rows,
        "failed": {r["seed"]: r.get("failed") for r in records if not r["met"]},
        "instrument_limit": INSTRUMENT_LIMIT,
        "note": "a constructed population with planted part answers; it credits nothing to D.6, PD-R4 "
        "or connection 6 (design 7d)",
    }


def admit(seeds, lead_go=False, block=PD_P2_SEEDS, kind="planted", fixture=FIXTURE_SEEDS):
    """`block`/`kind`: the registered block this mode may spend (PD-P2 or the posed-channel control)."""
    seeds = tuple(seeds)
    if not seeds:
        raise D2Refused("an empty seed range runs nothing")
    if set(seeds) <= set(fixture):
        return "fixture"
    name = {"planted": "PD-P2 planted"}.get(kind, kind)
    if seeds != block:
        raise D2Refused(
            f"only fixture seeds or the WHOLE {name} block {block[0]}-{block[-1]} run here"
        )
    if not lead_go:
        raise D2Refused(f"the {name} block needs the lead's written go")
    return kind


def self_check():
    """Constructed reds, no Brain: the shuffle moves every arrival past its window and keeps the rest; an
    empty context refuses; the zero return keeps times; a strict target with no labelled unit refuses."""
    ctx = {
        "units": [{"unit_id": 0, "window": 3}, {"unit_id": 1, "window": 5}],
        "afferents": [[0, [[-1.0, 0.5]]], [1, [[-2.0, 0.25], [0.0, 0.1]]]],
    }
    sh = late_delivery(ctx)
    assert sh["afferents"] == [[0, [[4.0, 0.5]]], [1, [[6.0, 0.25], [8.0, 0.1]]]]
    try:
        zero_return({"units": ctx["units"], "afferents": [[0, []]]})
        raise AssertionError("an empty context must refuse ZERO too")
    except D2Refused:
        pass
    assert ctx["afferents"][0][1][0][0] == -1.0  # the input is not mutated
    assert zero_return(ctx)["afferents"] == [[0, [[-1.0, 0.0]]], [1, [[-2.0, 0.0], [0.0, 0.0]]]]
    try:
        late_delivery({"units": ctx["units"], "afferents": [[0, []], [1, []]]})
        raise AssertionError("an empty context must refuse")
    except D2Refused:
        pass
    try:
        strict_targets([], "ii.xor", [0], lambda p: True)
        raise AssertionError("no labelled unit must refuse")
    except D2Refused:
        pass
    assert read_pd_p2([{"seed": 1, "met": True}, {"seed": 2, "met": False}])["PD-P2"] is False
    good = {
        "return_learned": True,
        "baseline": "b",
        "target": "t",
        "before_teach": "b",
        "answers": {"INTACT": "t", "NEUTER": "b", "ZERO": "b", "LATE": "b"},
    }
    assert met_rule(good) == (True, None)
    try:
        admit(PD_P2_SEEDS)
        raise AssertionError("the planted block needs the lead's go")
    except D2Refused:
        pass
    print(
        "g5_part_d2 self-check OK: LATE delivers every arrival after its window and refuses an empty context; "
        "ZERO keeps times; a strict target with no labelled unit refuses; PD-P2 has no majority rule; the "
        "planted block needs the lead's go"
    )
    return 0


def _arg(argv, flag):
    return argv[argv.index(flag) + 1] if flag in argv else None


def _snap_digest(snap):
    import hashlib

    return hashlib.sha256(json.dumps(sorted(snap.items()), default=list).encode()).hexdigest()


def _git_state():
    """-> (HEAD sha, clean) of the tree this module runs from; (None, False) when git cannot say."""
    import os
    import subprocess

    root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # src/
    try:
        head = subprocess.run(
            ["git", "-C", root, "rev-parse", "HEAD"], capture_output=True, text=True, check=True
        ).stdout.strip()
        dirty = subprocess.run(
            ["git", "-C", root, "status", "--porcelain", "--", "."],  # untracked files count
            capture_output=True,
            text=True,
            check=True,
        ).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return None, False
    return head, not dirty


def _file_sha():
    import hashlib

    with open(__file__, "rb") as f:
        return hashlib.sha256(f.read().replace(b"\r\n", b"\n")).hexdigest()


def _cq_in_g3_block(seeds):
    """D2-CQ dated line 2026-12-15 (CQ.11): Q is BORN through G3's admission, which refuses any seed outside
    G3's SEED_BLOCK (`growth_loop.make_admission`). A cq block with a seed outside it refuses before any
    seed runs (50468-50479 hit that guard on every run seed, before Q's birth)."""
    from snn_data_lake.growth import growth_loop as gl

    lo, hi = gl.SEED_BLOCK
    off = [s for s in seeds if not lo <= s < hi]
    if off:
        raise D2Refused(f"cq seeds {off[0]}..{off[-1]} lie outside G3's SEED_BLOCK [{lo}, {hi})")


def _cq_gate(kind, expect_sha, pc_records):
    """7m: a cq block runs only from the file sha the amendment names (`--expect-sha`), and the counted
    block only after a whole D2-PC' block, run from that same file sha at a clean head with its refs and
    an untouched live lake, reads CQ-CONTROL true -> the D2-PC' records file's sha256 (None for D2-PC')."""
    import hashlib

    here = _file_sha()
    if expect_sha != here:
        raise D2Refused(f"--expect-sha must name this file's sha256 {here[:8]}, got {expect_sha!r}")
    if kind != "cq-counted":
        return None
    if not pc_records:
        raise D2Refused("the counted block needs --pc-records F (D2-PC' runs first)")
    with open(pc_records, "rb") as f:
        raw = f.read()
    pc = json.loads(raw)
    if pc.get("mode") != "cq-pc" or pc.get("kind") != "cq-pc" or pc.get("code_sha256") != here:
        raise D2Refused("--pc-records is not a D2-PC' block run from this file sha")
    if tuple(pc.get("seeds", ())) != CQ_PC_SEEDS or not pc.get("live_lake_untouched"):
        raise D2Refused("--pc-records is not the whole D2-PC' block with an untouched live lake")
    if [r.get("seed") for r in pc.get("records", [])] != list(CQ_PC_SEEDS):
        raise D2Refused("--pc-records does not hold one record per D2-PC' seed in order")
    if not (
        pc.get("git_clean") and pc.get("git_head") and pc.get("go_ref") and pc.get("board_ref")
    ):
        raise D2Refused("--pc-records lacks a clean head or its go/board refs")
    if not read_cq_pc(pc["records"], here)["CQ-CONTROL"]:
        raise D2Refused("D2-PC' did not read MET: the counted block does not run")
    return hashlib.sha256(raw).hexdigest()


def _reserve(path):
    """Review fold (code H2): the out file and its per-seed log are created BEFORE any seed runs; an
    existing file or an unwritable directory refuses while nothing is spent."""
    try:
        return open(path, "x", encoding="utf-8")
    except OSError as exc:
        raise D2Refused(f"cannot reserve {path}: {exc}") from exc


def main(argv=None):
    import datetime
    import hashlib
    import os

    argv = sys.argv[1:] if argv is None else argv
    modes = {  # flag -> (registered block, kind, one seed, the block's read)
        "--planted": (PD_P2_SEEDS, "planted", planted_seed, read_pd_p2),
        "--posed-control": (PC_SEEDS, "posed-control", posed_control_seed, read_pc),
        "--cq-pc": (CQ_PC_SEEDS, "cq-pc", cq_pc_seed, read_cq_pc),
        "--cq-counted": (D2_CONF + D2_RESERVE, "cq-counted", cq_counted_seed, read_cq_counted),
        "--cq-ctl": (CQ_CTL_SEEDS, "cq-ctl", cq_ctl_seed, read_cq_ctl),
    }
    flags = [a for a in argv[:1] if a in modes]  # the mode is the FIRST argument, never a value
    if any(m in argv[1:] for m in modes):
        print("REFUSED: one mode per run, given first")
        return 2
    if not flags:
        return self_check()
    block, block_kind, run_seed, read = modes[flags[0]]
    i = argv.index(flags[0])
    seeds = tuple(range(int(argv[i + 1]), int(argv[i + 2]) + 1))
    out = _arg(argv, "--out")
    go_ref, board_ref = _arg(argv, "--go-ref"), _arg(argv, "--board-ref")
    head, clean = _git_state()
    try:
        cq = block_kind.startswith("cq-")
        kind = admit(
            seeds, "--lead-go" in argv, block, block_kind, CQ_FIXTURE if cq else FIXTURE_SEEDS
        )
        if out is None:
            raise D2Refused("--out F is required: every run persists its records before the read")
        if kind == "posed-control":
            with open(__file__, "rb") as f:
                here = hashlib.sha256(f.read().replace(b"\r\n", b"\n")).hexdigest()
            if here != D2_PC_PIN:
                raise D2Refused(
                    f"the posed-control block runs only from b41d7088 (file sha {D2_PC_PIN[:8]}); "
                    f"this file hashes to {here[:8]}"
                )
        if cq:
            _cq_in_g3_block(seeds)
        pc_sha = None
        if cq and kind != "fixture":
            pc_sha = _cq_gate(kind, _arg(argv, "--expect-sha"), _arg(argv, "--pc-records"))
        if kind != "fixture":
            if not (go_ref and board_ref):
                raise D2Refused(f"the {kind} block needs --go-ref and --board-ref in its record")
            if head is None or not clean:
                raise D2Refused(f"the {kind} block runs only from a clean git tree at a known HEAD")
        log_f = _reserve(out + ".seeds.jsonl")
        try:
            out_f = _reserve(out)
        except D2Refused:
            log_f.close()
            os.remove(out + ".seeds.jsonl")
            raise
    except D2Refused as exc:
        print(f"REFUSED: {exc}")
        return 2
    from snn_data_lake.substrate import home

    live = home._default_live_home()
    before = home.lake_snapshot(live)
    with open(__file__, "rb") as f:
        code = hashlib.sha256(f.read().replace(b"\r\n", b"\n")).hexdigest()
    started = datetime.datetime.now(datetime.UTC).isoformat()
    header = {
        "header": True,
        "mode": block_kind,
        "argv": list(argv),
        "code_sha256": code,
        "git_head": head,
        "git_clean": clean,
        "go_ref": go_ref,
        "board_ref": board_ref,
        "module_path": os.path.abspath(__file__),
        "started_utc": started,
        "pc_records_sha256": pc_sha,
    }
    records = []
    with log_f:
        log_f.write(json.dumps(header, sort_keys=True) + "\n")
        for s in seeds:
            stop_read = {"cq-counted": cq_seed_read, "cq-ctl": cq_ctl_seed_read}.get(block_kind)
            if stop_read and sum(map(stop_read, records)) >= CQ_READ_N:
                break  # 7m: the reserve is spent only until 8 seeds are READ
            if cq and s in CQ_SCREENED | CQ_CTL_SCREENED:  # 7m: the committed screen; never run
                records.append({"seed": s, "screened": True})
                log_f.write(json.dumps(records[-1], sort_keys=True) + "\n")
                continue
            try:
                rec = run_seed(s)
            except Exception as exc:  # make_brain itself failed: still a record, never a lost block
                rec = {
                    "seed": s,
                    "met": False,
                    "reason": f"{type(exc).__name__}: {exc}",
                    "error": True,
                }
            records.append(rec)
            log_f.write(json.dumps(rec, sort_keys=True) + "\n")
            log_f.flush()
            os.fsync(log_f.fileno())
    ok, changed = home.live_lake_untouched(live, before)
    payload = {
        "kind": kind,
        "mode": block_kind,
        "seeds": list(seeds),
        "argv": list(argv),
        "records": records,
        "spent_seeds": [r["seed"] for r in records if not r.get("screened")],
        "pc_records_sha256": pc_sha,
        "code_sha256": code,
        "git_head": head,
        "git_clean": clean,
        "go_ref": go_ref,
        "board_ref": board_ref,
        "started_utc": started,
        "finished_utc": datetime.datetime.now(datetime.UTC).isoformat(),
        "module_path": os.path.abspath(__file__),
        "live_home": os.path.abspath(live),
        "live_lake_before_sha256": _snap_digest(before),
        # a separate snapshot taken right after the check (the check snapshots internally)
        "live_lake_after_sha256": _snap_digest(home.lake_snapshot(live)),
        "live_lake_untouched": ok,
        "live_lake_changed": changed[:20],
    }
    blob = json.dumps(payload, indent=1, sort_keys=True)
    with out_f:
        out_f.write(blob)
    with open(out, encoding="utf-8") as f:
        back = json.loads(f.read())
    if back != json.loads(blob):
        raise D2Refused("the persisted records do not re-read as written")
    print(f"records {out} sha256 {hashlib.sha256(blob.encode()).hexdigest()}")
    if not ok:  # review fold (code M1): records are kept, the READ is refused
        print(f"REFUSED READ: the live home changed during the run: {changed[:3]}")
        return 3
    print(json.dumps(read(back["records"]), sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
