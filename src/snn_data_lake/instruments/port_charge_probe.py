"""Port charge instruments (specs/022 T021, invention #2's measurement half, contracts/
manifest.md 'Charge measurement'): pinned-payload neuters, cleanup-margin surveillance, and
the replay-twice A/B that ATTRIBUTES a consumer's divergence to one port.

WHY THIS EXISTS: registration is never charge (P3's honesty guard). A port can be declared,
edged and polled while nothing downstream depends on its payload -- presence without
participation. These instruments make the dependence measurable:

  * PINNED-PAYLOAD NEUTER -- wrap a JoinConsumer so every joined payload is replaced by a
    pinned constant while READS ARE RECORDED. The pinned-dict lesson applies at port
    granularity: a MOVING payload can still never matter, and a pinned one that changes
    nothing downstream proves it never did.
  * CLEANUP-MARGIN SURVEILLANCE -- arbitrate joins carry {winner, margin_to_runner_up} per
    decision (signal_ring.JoinConsumer.last_margin); a consumer whose margin NEVER MOVES
    across a varied run is not consuming, and margin_frozen() is that tell as a criterion.
  * REPLAY-TWICE A/B -- the same recorded frame stream driven through the consumer twice,
    once live and once with ONE port pinned; output divergence attributes the charge to that
    port, per item (P8 clause 3).

THE POSITIVE CONTROL IS EXTERNAL AND EXISTS AT LANDING (invention #2's clause 2): a
constructed consumer whose output IS a function of the payload MUST flip under the neuter
(sensitivity), and a constant consumer MUST NOT (specificity) -- both run in --self-check
and in the bare wiring check, so the instrument is never trusted on reds nobody has seen it
fire. Re-proven against the FIRST REAL REGISTRANT when T025 lands (recorded obligation).

PLACEMENT: the task text says tools/port_charge_probe.py; it lands in substrate/ for the
same reason T001's perf_baseline did -- the p4c ratchet refuses +1 ungoverned file in
tools/, and an instrument is part of the brain (P4c). Deviation recorded, not smoothed.
"""

# distinct-from: tools/charge_probe.py -- the MODULE-level neuter A/B (numeric state fields
#   of whole faculties, 47/60 external-control flips); this operates at PORT granularity on
#   manifest-declared payloads. Same philosophy, different unit of attribution -- charge_probe
#   remains the module-level incumbent, cited not merged (different denominators would make a
#   merged census lie in both directions).
# distinct-from: engine/signal_ring.py -- the delivery mechanism these instruments wrap.
# distinct-from: gates/manifest_gate.py -- static contract checks; this is the LIVE half
#   its own docstring defers to. All sites read.

from __future__ import annotations

import sys


class PinnedJoin:
    """A JoinConsumer wrapper: same interface, every joined payload replaced by `pinned`,
    every read counted. The reads counter is the anti-rigging half (P8 clause 6): a neuter
    that nobody read proves nothing about the reader it claims to neuter."""

    def __init__(self, consumer, pinned):
        self._consumer = consumer
        self._pinned = pinned
        self.reads = 0

    @property
    def last_margin(self):
        return self._consumer.last_margin

    def poll_joined(self):
        joined, lost = self._consumer.poll_joined()
        out = []
        for tick, _combined in joined:
            self.reads += 1
            out.append((tick, self._pinned))
        return out, lost


def margin_frozen(margins, tol=0.0) -> bool:
    """True when the arbitrate margin never moved across the run -- the not-consuming tell.
    `tol` is the caller's noise floor (P1: derived from its own margin distribution, never
    picked here; 0.0 = exact freeze, the strictest honest default)."""
    vals = [m["margin_to_runner_up"] for m in margins if m]
    return len(vals) >= 2 and max(vals) - min(vals) <= tol


# consolidates: faculties/evidence_accumulation.py (merge)
# Its T025 record_charge wrote the whole evidence file as a single row (the next registrant
# would have deleted the first's attribution). This read-modify-write per edge supersedes
# that inline writer; evidence_accumulation's record_charge becomes a caller of THIS
# function in the same change (merge disposition -- the module stays, its writer delegates).
def record_attribution(edge, measured, provenance):
    """THE one writer for tools/region_charge_evidence.json: read-modify-write that
    replaces this edge's row or appends it, so one registrant's regeneration can never
    delete another's attribution. Callers must have MEASURED divergence before calling --
    this records, it never certifies."""
    import json
    from pathlib import Path

    path = Path(__file__).resolve().parents[3] / "tools" / "region_charge_evidence.json"
    rows = json.loads(path.read_text()).get("attributions", []) if path.exists() else []
    rows = [r for r in rows if tuple(r.get("edge", ())) != tuple(edge)]
    rows.append(
        {"edge": list(edge), "diverged": True, "measured": measured, "provenance": provenance}
    )
    rows.sort(key=lambda r: r["edge"])
    path.write_text(json.dumps({"attributions": rows}, indent=2) + "\n")
    return path


def read_attribution(edge):
    """The committed row for `edge`, or None. The read half of record_attribution."""
    import json
    from pathlib import Path

    path = Path(__file__).resolve().parents[3] / "tools" / "region_charge_evidence.json"
    if not path.exists():
        return None
    rows = json.loads(path.read_text()).get("attributions", [])
    mine = [r for r in rows if tuple(r.get("edge", ())) == tuple(edge)]
    return mine[0] if mine else None


# distinct-from: faculties/evidence_accumulation.py -- its _measure_patience_charge
#   records SEROTONIN frames from the raphe (a route the connectome declares, so the
#   consumer may import its producer directly); this builds the T026 INTEROCEPTIVE frames,
#   which touch two regions whose direct import the connectome does NOT declare -- hence
#   the instrument-layer home. Read.
def interoceptive_challenge_frames(vary, n_ticks=40, spike_at=30):
    """The T026 recorded challenge schedules (moved here from insula at review: a consumer
    importing its producers DIRECTLY put two region pairs on the import graph that the
    connectome declares no route for -- the declared tract relays through thalamus -- and
    the p6 undeclared-pairs ratchet went red exactly as designed. The INSTRUMENT layer is
    where measurement code that touches multiple regions belongs, the T021 precedent).

    Exactly ONE producer follows its challenge schedule; the other is FROZEN at its quiet
    vector -- so any live-arm response attributes to the varying producer's edge (per-edge
    attribution; a whole-join neuter cannot separate two producers). vary in
    {'arousal', 'drives'}. -> (frames, spike_at). Deterministic."""
    from snn_data_lake.faculties.homeostatic_drives import SET_POINT, HomeostaticDrives
    from snn_data_lake.faculties.interoceptive_arousal import InteroceptiveArousal
    from snn_data_lake.faculties.interoceptive_relay import InteroceptiveRelay

    arousal = InteroceptiveArousal(seed=0)
    drives = HomeostaticDrives()
    # T039j: the ascending half now passes through the THALAMIC RELAY, because that is the hop the
    # connectome declares and the manifest edge is `relay_out -> body_in`. Recording frames from
    # the medulla and labelling them as the relay would be measuring a path the tree does not run.
    relay = InteroceptiveRelay()
    quiet_a = arousal.sense(0.0)
    quiet_d = drives.deficit()

    def deficit_vec(deficits):
        return [min(1.0, deficits[k] / SET_POINT) for k in ("energy", "curiosity", "social")]

    service = ("rest", "explore", "socialize")  # round-robin keeps every deficit near zero
    frames = []
    for t in range(1, n_ticks + 1):
        challenged = t >= spike_at
        if vary == "arousal":
            a = arousal.sense(3.0 if challenged else 0.0)
            frames.append((t, "interoceptive_relay", relay.relay([a["stress"], a["caution"]])))
            frames.append((t, "homeostatic_drives", deficit_vec(quiet_d)))
        else:
            # the challenge is TOTAL neglect: servicing stops, every deficit climbs at its
            # drift rate -- a real discontinuity against the near-zero serviced baseline
            drives.tick(None if challenged else service[t % 3])
            frames.append(
                (t, "interoceptive_relay", relay.relay([quiet_a["stress"], quiet_a["caution"]]))
            )
            frames.append((t, "homeostatic_drives", deficit_vec(drives.deficit())))
    return frames, spike_at


def visceral_challenge_frames(n_ticks=40, spike_at=30):
    """The T039j ascending schedule: the medullary pair as the THALAMIC RELAY receives it.

    Deliberately NOT relayed -- `interoceptive_challenge_frames` above records the tract as the
    INSULA receives it (post-relay), and this records it as the relay receives it (pre-relay).
    The two schedules measure two different edges of the same tract and neither can stand in for
    the other: pinning a relayed frame tells you nothing about whether the relay's own input
    matters. Deterministic. -> (frames, spike_at)."""
    from snn_data_lake.faculties.interoceptive_arousal import InteroceptiveArousal

    arousal = InteroceptiveArousal(seed=0)
    frames = []
    for t in range(1, n_ticks + 1):
        a = arousal.sense(3.0 if t >= spike_at else 0.0)
        frames.append((t, "interoceptive_arousal", [a["stress"], a["caution"]]))
    return frames, spike_at


def interoception_challenge_frames(n_ticks=40, spike_at=30):
    """The T039j descending schedule: `interoception_out` as the ignition law receives it.

    A REAL insula terminus is settled on a quiet body and then challenged, so the frames carry the
    salience the tract actually produces rather than a synthetic ramp -- the point of the A/B is
    whether THIS payload moves the threshold, and a made-up payload could not answer that.
    Deterministic. -> (frames, spike_at)."""
    from snn_data_lake.faculties.interoceptive_arousal import InteroceptiveArousal
    from snn_data_lake.faculties.interoceptive_integration import (
        BODY_CHANNELS,
        InteroceptiveIntegration,
    )
    from snn_data_lake.faculties.interoceptive_relay import InteroceptiveRelay

    organ, relay = InteroceptiveArousal(seed=0), InteroceptiveRelay()
    ii = InteroceptiveIntegration(channels=BODY_CHANNELS)
    frames = []
    for t in range(1, n_ticks + 1):
        a = organ.sense(3.0 if t >= spike_at else 0.0)
        s, c = relay.relay([a["stress"], a["caution"]])
        sal = ii.observe(
            energy_deficit=0.0,
            curiosity_deficit=0.0,
            social_deficit=0.0,
            stress=s,
            caution=c,
        )
        frames.append((t, "interoceptive_integration", [sal]))
    return frames, spike_at


def replay_twice(frames, consumer_factory, consume, pinned):
    """The A/B: drive the SAME recorded frames through a fresh consumer twice -- live, then
    with the payload pinned -- and return (live_out, pinned_out, reads). Divergence between
    the two outputs attributes the consumer's behaviour to THIS port's payload, per item.

    `frames` are (tick, producer, vector) triples; `consumer_factory()` builds a fresh ring +
    JoinConsumer pair per arm (state never leaks between arms); `consume(consumer)` runs the
    downstream computation under measurement and returns its output."""
    from snn_data_lake.engine.signal_ring import JoinConsumer

    def framed(tick, producer, vec):  # a str payload is a KEY (GAP5 V1), never numeric
        if isinstance(vec, str):
            return JoinConsumer.key_frame(tick, producer, vec)
        return JoinConsumer.frame(tick, producer, vec)

    ring_a, cons_a = consumer_factory()
    for tick, producer, vec in frames:
        ring_a.publish(framed(tick, producer, vec))
    live_out = consume(cons_a)

    ring_b, cons_b = consumer_factory()
    for tick, producer, vec in frames:
        ring_b.publish(framed(tick, producer, vec))
    neutered = PinnedJoin(cons_b, pinned)
    pinned_out = consume(neutered)
    return live_out, pinned_out, neutered.reads


# ---- GAP5: the owner-drawn engine connections (gap 2.3 item 5, the measured half) ------------
# Lane E5 DECLARED the six connections (specs/022 LANE-REPORT-E5.md). These harnesses MEASURE
# all six: recorded frames from the edge's real producer code, replayed twice through the
# edge's real consumer code (live payload vs pinned), with a direction-of-effect criterion and a
# dead-stream control (every frame equal to the pin must not diverge). The posed problem rides
# the KEY dtype (GAP5 V1 option A): its pin is another valid id.
# The harnesses live here, in the instrument layer, for the T026 reason: they import producers
# and consumers from regions whose direct import the connectome does not declare.
# distinct-from: faculties/percept_surprise.py, plasticity/r_stdp.py and the other T025-T039
#   registrants -- each measures ITS OWN edge inside its own module; these five edges' consumers
#   (recurrent_pool, interaction_learning) would need cross-region producer imports. Read.

ENGINE_EDGES = {
    "posed problem": ("brain", "problem_out", "growth_stop", "problem_in"),
    "feed": ("grown_feed", "feed_drive_out", "recurrent_pool", "feed_in"),
    "transport": ("brain", "carried_encoder_out", "recurrent_pool", "encoder_in"),
    "reservoir": ("recurrent_pool", "activity_out", "interaction_learning", "features_in"),
    "readout": ("dopamine_nuclei", "da_out", "interaction_learning", "reward_in"),
    "return": ("grown_code", "return_out", "interaction_learning", "grown_drive_in"),
    # GAP5 V2 (decided): the teaching deposit's own key port
    "teach": ("brain", "teach_out", "interaction_learning", "teach_in"),
}

#: one fixture seed for every engine harness (fixture RNG only; never a registered seed block)
_ENGINE_SEED = 5


def _f4(values):
    """Values as the ring delivers them (float32), so a pin compares exactly with the wire."""
    import numpy as np

    return np.asarray(values, dtype=np.float32).astype(np.float64)


def _engine_factory(name):
    """Fresh ring + JoinConsumer over the edge's DECLARED IN port, per arm."""
    from snn_data_lake.engine.signal_ring import JoinConsumer, SignalRing
    from snn_data_lake.gates.manifest_gate import rebuild_from_registrants

    _src_f, _src_p, dst_f, dst_p = ENGINE_EDGES[name]
    port = rebuild_from_registrants().ports[(dst_f, dst_p)]

    def build():
        ring = SignalRing(slots=256)
        return ring, JoinConsumer(ring, port)

    return build


def _joined(consumer):
    joined, lost = consumer.poll_joined()
    assert not lost, f"charge measurement lost {lost} frames -- ring overrun, never smooth this"
    return [(t, _f4(v)) for t, v in joined]


def _pool():
    """THE reservoir (owner ruling 2026-12-05): the brain's own factory, one fresh copy per arm."""
    from snn_data_lake.engine.brain import make_reservoir

    return make_reservoir(_ENGINE_SEED)


def _percepts(n, seed):
    """A fixed percept schedule for the pool (held equal across both arms)."""
    import numpy as np

    from snn_data_lake.reservoir.recurrent_pool import N_IN

    return np.random.default_rng(seed).uniform(0.0, 1.0, size=(n, N_IN))


# -- posed problem: brain.problem_out (a KEY) -> growth_stop's problem-keyed verdict ------------
#: the gate's observed problem states, held EQUAL across both arms (co-input, not the payload):
#: problem id -> (solved, spend, budget, batch). Real taught_problems ids; one never observed.
_POSED_STATES = {
    "c1d": (True, 4, 20.0, 4),  # solved: no growth
    "ac1d": (False, 8, 10.0, 4),  # next whole batch crosses the allowance: no growth
    "aii": (False, 2, 20.0, 4),  # unsolved and the batch fits: grows
    "ii.twin": (False, 0, 8.0, 4),  # unsolved and the batch fits: grows
}
_POSED_UNOBSERVED = "ii.xor"  # posed but never observed: an unread budget never grows
#: the pin: another VALID id, held for every tick (the decision's charge definition for a key edge)
_POSED_PIN = "c1d"


def _posed_frames(n_ticks=30):
    """The posed-id stream as growth_loop poses it (one problem per decision), cycling the ids."""
    ids = [*_POSED_STATES, _POSED_UNOBSERVED]
    return [(t, "brain", ids[(t - 1) % len(ids)]) for t in range(1, n_ticks + 1)]


def _consume_posed(consumer):
    """The real GrowthStop: observe each problem's state, then the PROBLEM VERDICT per posed id."""
    from snn_data_lake.growth.growth_stop import GrowthStop

    gate = GrowthStop()
    for pid, (solved, spend, budget, batch) in _POSED_STATES.items():
        gate.observe_problem(pid, solved, spend, budget, batch)
    joined, lost = consumer.poll_joined()
    assert not lost, f"charge measurement lost {lost} frames -- ring overrun, never smooth this"
    return [gate.should_grow_problem(pid) for _t, pid in joined]


def _posed_response(frames, live, pinned):
    """Share of ticks whose verdict matches the POSED problem's own state, live minus pinned. The
    expectation reads the states table with the plan's 2.6 D5 rule (grow while unsolved and the
    whole next batch fits; an unobserved problem never grows) -- an oracle, not the consumer."""

    def expected(pid):
        if pid not in _POSED_STATES:
            return False
        solved, spend, budget, batch = _POSED_STATES[pid]
        return (not solved) and spend + batch <= budget

    truth = [expected(v) for _t, _p, v in frames]
    return (
        sum(a == e for a, e in zip(live, truth)) - sum(b == e for b, e in zip(pinned, truth))
    ) / len(truth)


# -- feed: grown_feed.feed_drive -> recurrent_pool.percept_fed ----------------------------------
def _feed_frames(n_ticks=40):
    """A real grown segment (3 E + 1 I units, Dale-checked w_feed) read through feed_drive."""
    import random

    import numpy as np

    from snn_data_lake.growth.grown_code import GrownUnit
    from snn_data_lake.growth.grown_feed import check_feed, feed_drive
    from snn_data_lake.reservoir.recurrent_pool import N
    from snn_data_lake.sensorimotor.rank_order_coding import rank_code

    rng = random.Random(_ENGINE_SEED)
    n_codes, signs = 8, (1, 1, 1, -1)
    units = tuple(
        GrownUnit(i, tuple(rng.uniform(0.0, 1.0) for _ in range(n_codes)), 1.5, 8, s, (0.0,))
        for i, s in enumerate(signs)
    )
    # scaled to THE reservoir's own mean |W_in| entry, so the feed competes with the encoder drive
    # instead of swamping it (P1: the scale is the pool's, not a picked constant)
    w_in_scale = float(np.abs(_pool().w_in).mean())
    w_feed = np.abs(np.random.default_rng(_ENGINE_SEED).normal(size=(N, len(units))))
    w_feed = w_feed * w_in_scale * np.array(signs)
    check_feed(w_feed, units)
    frames = []
    for t in range(1, n_ticks + 1):
        ranks = rank_code([rng.random() for _ in range(n_codes)])
        frames.append((t, "grown_feed", feed_drive(units, ranks, 8.0, 12, w_feed).tolist()))
    return frames


def _consume_feed(consumer):
    xs = _percepts(64, _ENGINE_SEED)
    pool = _pool()
    return [pool.percept_fed(xs[i % len(xs)], v) for i, (_t, v) in enumerate(_joined(consumer))]


def _feed_response(frames, live, pinned):
    """Units the feed drives up must be MORE active live than pinned, units it drives down less:
    sum over ticks of (live - pinned) * sign(feed)."""
    import numpy as np

    return float(
        sum(np.sum((a - b) * np.sign(_f4(v))) for (_t, _p, v), a, b in zip(frames, live, pinned))
    )


# -- transport: the carried encoder block -> recurrent_pool.replace_encoder ---------------------
_CARRIED_ROWS = 32


def _transport_frames(n_ticks=20):
    """The brain's carried block in the copy form (recurrent_pool.transported_encoder): rows
    0..L-1 aligned with the percept schedule's mean, the rest the pool's own draw."""
    import numpy as np

    from snn_data_lake.reservoir.recurrent_pool import transported_encoder

    w_random = _pool().w_in
    mean_x = _percepts(64, _ENGINE_SEED).mean(axis=0)
    block = np.tile(mean_x - mean_x.mean(), (_CARRIED_ROWS, 1))
    carried = transported_encoder(w_random, block)
    return [(t, "brain", carried.ravel().tolist()) for t in range(1, n_ticks + 1)]


def _transport_pin():
    """The pool's own birth encoder, f4 as the wire would carry it: no weights transported."""
    return _f4(_pool().w_in).ravel()


def _consume_transport(consumer):
    from snn_data_lake.reservoir.recurrent_pool import N_IN, N

    xs = _percepts(64, _ENGINE_SEED)
    pool = _pool()
    out = []
    for i, (_t, v) in enumerate(_joined(consumer)):
        pool.replace_encoder(v.reshape(N, N_IN))
        out.append(pool.percept(xs[i % len(xs)]))
    return out


def _transport_response(frames, live, pinned):
    """The carried rows must be MORE active live than pinned (they now match the percepts)."""
    import numpy as np

    return float(sum(np.sum(a[:_CARRIED_ROWS] - b[:_CARRIED_ROWS]) for a, b in zip(live, pinned)))


# -- reservoir: pool activity -> the readout learner's features ---------------------------------
_RES_LABELS = ("a", "b")


def _reservoir_schedule(n_ticks=48):
    import random

    from snn_data_lake.instruments.g5_readout_cells import PD_CLASS_TEXTS, PD_FILLERS

    rng = random.Random(_ENGINE_SEED)
    return [
        (f"{PD_CLASS_TEXTS[t % 2]} {rng.choice(PD_FILLERS)}", _RES_LABELS[t % 2])
        for t in range(n_ticks)
    ]


def _reservoir_frames():
    """The pool's mean activity per turn through the posed path's own shaping (pool_features)."""
    from snn_data_lake.instruments.g5_readout_cells import pool_features

    pool = _pool()
    return [
        (t, "recurrent_pool", pool_features(pool, text).tolist())
        for t, (text, _label) in enumerate(_reservoir_schedule(), start=1)
    ]


def _consume_reservoir(consumer):
    """Teach the readout learner on each delivered feature vector; return its pre-update answers."""
    from snn_data_lake.readout.interaction_learning import SpikingInteractionLearner
    from snn_data_lake.reservoir.recurrent_pool import N

    labels = [label for _text, label in _reservoir_schedule()]
    learner = SpikingInteractionLearner(list(_RES_LABELS), n_in=N, seed=_ENGINE_SEED)
    return [learner.interact(v.tolist(), labels[i]) for i, (_t, v) in enumerate(_joined(consumer))]


def _reservoir_response(frames, live, pinned):
    """Second-half accuracy, live minus pinned: the features must let the learner separate."""
    labels = [label for _text, label in _reservoir_schedule()]
    half = len(labels) // 2

    def acc(out):
        return sum(g == y for g, y in zip(out[half:], labels[half:])) / (len(labels) - half)

    return acc(live) - acc(pinned)


# -- readout: dopamine_nuclei.da_out -> the readout learner's R-STDP reward ---------------------
def _readout_task():
    import random

    from snn_data_lake.readout.interaction_learning import SpikingInteractionLearner

    rng = random.Random(_ENGINE_SEED)
    stims = [[rng.random() for _ in range(16)] for _ in range(2)]
    fresh = SpikingInteractionLearner(["x", "y"], n_in=16, seed=_ENGINE_SEED)
    # each stimulus's target is the response the UNTRAINED learner does NOT give, so only
    # learning can reach it (an untouched learner scores 0, never chance)
    targets = ["y" if fresh.respond(s) == "x" else "x" for s in stims]
    return stims, targets


def _da_signed(modulator, rate):
    """The off-wire sign (GAP5 V2 option A, decided): the delivered rate through the modulator's
    own LR map (lr_of_level), then THE one conversion, DopamineModulator.signed_factor, whose
    baseline is the live nucleus's tonic. DISCLOSED: on the posed path the modulator reads
    da_level(rpe) from the nucleus directly; the wire (da_out) carries the phasic POPULATION
    RATE, a second readout of the same RPE, so the rate is applied here as the level."""
    return modulator.signed_factor(modulator.lr_of_level(rate))


def _modulator():
    from snn_data_lake.faculties.competence_executive import DopamineModulator
    from snn_data_lake.faculties.dopamine_nuclei import DopamineNuclei

    return DopamineModulator(seed=_ENGINE_SEED, nucleus=DopamineNuclei(seed=_ENGINE_SEED))


def _tonic_rate():
    from snn_data_lake.faculties.dopamine_nuclei import DopamineNuclei

    return float(_f4([DopamineNuclei(seed=_ENGINE_SEED).phasic(0.0)])[0])


def _readout_frames(n_trials=40):
    """The closed loop, recorded once: the learner answers, the TD critic sees right/wrong, the
    nucleus emits its phasic rate (the declared da_out payload), the learner deposits it."""
    from snn_data_lake.faculties.dopamine_nuclei import DopamineNuclei
    from snn_data_lake.readout.interaction_learning import SpikingInteractionLearner

    stims, targets = _readout_task()
    nucleus = DopamineNuclei(seed=_ENGINE_SEED)
    learner = SpikingInteractionLearner(["x", "y"], n_in=16, seed=_ENGINE_SEED)
    mod = _modulator()
    frames = []
    for t in range(n_trials):
        s = t % 2
        r = 1.0 if learner.respond(stims[s]) == targets[s] else -1.0
        rpe = nucleus.present([("ITI", 0.0), (f"s{s}", 0.0), ("OUT", r)], learn=True)["OUT"]
        rate = float(_f4([nucleus.phasic(rpe)])[0])
        frames.append((t + 1, "dopamine_nuclei", [rate]))
        learner.interact(stims[s], _da_signed(mod, rate))
    return frames


def _consume_readout(consumer):
    from snn_data_lake.readout.interaction_learning import SpikingInteractionLearner

    stims, targets = _readout_task()
    learner = SpikingInteractionLearner(["x", "y"], n_in=16, seed=_ENGINE_SEED)
    mod = _modulator()
    out = []
    for i, (_t, v) in enumerate(_joined(consumer)):
        s = i % 2
        out.append(learner.respond(stims[s]) == targets[s])
        learner.interact(stims[s], _da_signed(mod, v[0]))
    return out


def _readout_response(frames, live, pinned):
    """Last-quarter accuracy on the targets, live minus pinned (pinned d == 0 learns nothing)."""
    q = len(live) // 4
    return sum(live[-q:]) / q - sum(pinned[-q:]) / q


# -- return: grown_code's out synapses -> the learner's response competition ---------------------
_RETURN_FAVOURED = 3


def _return_task():
    import random

    from snn_data_lake.readout import _IXN_INTENTS

    rng = random.Random(_ENGINE_SEED)
    return [[rng.random() for _ in range(16)] for _ in range(30)], list(_IXN_INTENTS)


def _return_frames():
    """Two grown units whose out synapses favour one intent, read as the chat learner's per-intent
    drives: segment_psp weighted by each unit's out row (chat_grown_drives' expression; the real
    function needs a bound, validated G9 context, so its two-line sum is applied here and
    disclosed). The frozen-input code is the learner's own rank code of the turn."""
    import random

    from snn_data_lake.growth.grown_code import GrownUnit, segment_psp
    from snn_data_lake.sensorimotor.rank_order_coding import rank_code

    stims, intents = _return_task()
    rng = random.Random(_ENGINE_SEED + 1)
    out_row = tuple(0.6 if k == _RETURN_FAVOURED else 0.0 for k in range(len(intents)))
    units = tuple(
        GrownUnit(i, tuple(rng.uniform(0.2, 0.6) for _ in range(16)), 1.0, 12, 1, out_row)
        for i in range(2)
    )
    frames = []
    for t, s in enumerate(stims, start=1):
        phi = segment_psp(units, rank_code(s), 8.0, 14)
        drives = [sum(u.out[k] * p for u, p in zip(units, phi)) for k in range(len(intents))]
        frames.append((t, "grown_code", drives))
    return frames


def _consume_return(consumer):
    from snn_data_lake.readout.interaction_learning import SpikingInteractionLearner, grown_argmax

    stims, intents = _return_task()
    learner = SpikingInteractionLearner(intents, n_in=16, seed=_ENGINE_SEED)
    out = []
    for i, (_t, v) in enumerate(_joined(consumer)):
        code = learner.encode(stims[i])
        own = [learner._drive(n, code) for n in learner.neurons]
        out.append(grown_argmax(own, v.tolist()))
    return out


def _return_response(frames, live, pinned):
    """The favoured intent must win MORE often live than pinned."""
    return (live.count(_RETURN_FAVOURED) - pinned.count(_RETURN_FAVOURED)) / len(live)


# -- teach: brain.teach_out (a KEY, the taught label) -> interact's teaching deposit -----------
_TEACH_LABELS = ("c0", "c1", "c2")


def _teach_schedule(n_ticks=48):
    """Turns of three taught text classes (g5's planted classes + fillers), with true labels."""
    import random

    from snn_data_lake.instruments.g5_readout_cells import PD_CLASS_TEXTS, PD_FILLERS

    rng = random.Random(_ENGINE_SEED)
    return [
        (f"{PD_CLASS_TEXTS[t % 3]} {rng.choice(PD_FILLERS)}", _TEACH_LABELS[t % 3])
        for t in range(n_ticks)
    ]


def _teach_frames():
    """The brain's taught-label stream, one label per turn (the KEY payload)."""
    return [(t, "brain", label) for t, (_text, label) in enumerate(_teach_schedule(), start=1)]


def _consume_teach(consumer):
    """interact's TEACHING branch on each delivered label; returns the pre-update answers."""
    from snn_data_lake.readout.interaction_learning import SpikingInteractionLearner, text_features

    texts = [text for text, _label in _teach_schedule()]
    learner = SpikingInteractionLearner(list(_TEACH_LABELS), n_in=32, seed=_ENGINE_SEED)
    joined, lost = consumer.poll_joined()
    assert not lost, f"charge measurement lost {lost} frames -- ring overrun, never smooth this"
    return [
        learner.interact(text_features(texts[i], 32), lab) for i, (_t, lab) in enumerate(joined)
    ]


def _teach_response(frames, live, pinned):
    """Second-half accuracy against the TRUE labels, live minus pinned to one valid label."""
    truth = [label for _text, label in _teach_schedule()]
    half = len(truth) // 2

    def acc(out):
        return sum(g == y for g, y in zip(out[half:], truth[half:])) / (len(truth) - half)

    return acc(live) - acc(pinned)


_ENGINE_HARNESS = {
    # name: (frames(), pin() -> f4 vector or key, consume(consumer), response(frames, live, pinned))
    "posed problem": (_posed_frames, lambda: _POSED_PIN, _consume_posed, _posed_response),
    "feed": (_feed_frames, lambda: _f4([0.0] * 256), _consume_feed, _feed_response),
    "transport": (_transport_frames, _transport_pin, _consume_transport, _transport_response),
    "reservoir": (
        _reservoir_frames,
        lambda: _f4([0.0] * 256),
        _consume_reservoir,
        _reservoir_response,
    ),
    "readout": (_readout_frames, lambda: _f4([_tonic_rate()]), _consume_readout, _readout_response),
    "return": (_return_frames, lambda: _f4([0.0] * 9), _consume_return, _return_response),
    "teach": (_teach_frames, lambda: _TEACH_LABELS[0], _consume_teach, _teach_response),
}


def _same(a, b):
    import numpy as np

    return len(a) == len(b) and all(np.array_equal(x, y) for x, y in zip(a, b))


def measure_engine_charge(name, dead=False):
    """The replay-twice A/B for one engine edge. `dead=True` is the specificity control: every
    recorded frame replaced by the pin, which must NOT diverge and must NOT respond.
    -> {"diverged", "responded", "reads", "measured"}; KeyError for an unmeasurable edge."""
    frames_fn, pin_fn, consume, response = _ENGINE_HARNESS[name]
    pin = pin_fn()
    frames = frames_fn()
    if dead:
        frames = [(t, p, pin if isinstance(pin, str) else pin.tolist()) for t, p, _v in frames]
    live, pinned_out, reads = replay_twice(frames, _engine_factory(name), consume, pin)
    stat = round(response(frames, live, pinned_out), 6)
    return {
        "diverged": not _same(live, pinned_out),
        "responded": stat > 0.0,
        "reads": reads,
        "measured": {"reads": reads, "n_frames": len(live), "response": stat},
    }


_ENGINE_PROVENANCE = {
    "teach": "the brain's taught-label KEY stream (three planted text classes) into the learner's "
    "interact teaching branch (+1 taught neuron, -1 wrong answer) vs every turn pinned to one "
    "valid label (c0); second-half accuracy against the true labels, live - pinned",
    "posed problem": "a posed-id KEY stream (real taught_problems ids, as growth_loop poses them) "
    "into the real GrowthStop's problem verdict over fixed observed states vs every tick pinned to "
    "another valid id (c1d, solved); share of verdicts matching the posed problem's own state, "
    "live - pinned (GAP5 V1 option A's charge definition: swap in another valid key)",
    "feed": "a real grown segment's feed_drive (3 E + 1 I units, Dale-checked w_feed) into THE "
    "reservoir's percept_fed (brain.make_reservoir) vs a pinned zero feed; units the feed drives "
    "up fire more live, units it drives down less (response = sum (live - pinned) * sign(feed))",
    "transport": "the carried encoder in recurrent_pool.transported_encoder's copy form (32 rows "
    "aligned with the percepts) installed by replace_encoder vs the pool's own birth encoder; "
    "the carried rows fire more live (response = carried-row activity, live - pinned)",
    "reservoir": "THE reservoir's per-turn activity (pool_features over two text classes) as the "
    "readout learner's taught features vs pinned zeros; second-half accuracy, live - pinned",
    "readout": "the recorded closed loop: DopamineNuclei's phasic rate (da_out) for right/wrong "
    "answers, signed off-wire by the modulator's lr_of_level + THE conversion "
    "DopamineModulator.signed_factor (baseline = the live nucleus's tonic), deposited by the learner's scalar R-STDP branch vs a pinned tonic rate; last-quarter "
    "accuracy on targets the untrained learner misses, live - pinned",
    "return": "two grown units' returned per-intent drives (segment_psp x out row, "
    "chat_grown_drives' expression) added in the learner's response competition "
    "(interaction_learning.grown_argmax) vs pinned zeros; share of turns the favoured intent "
    "wins, live - pinned",
}


def record_engine_charge():
    """Measure every engine edge and record each attribution via THE one writer. REFUSES an edge
    that does not diverge, does not respond, or whose dead-stream control diverges."""
    status = 0
    for name, edge in ENGINE_EDGES.items():
        m, d = measure_engine_charge(name), measure_engine_charge(name, dead=True)
        if not (m["diverged"] and m["responded"]) or d["diverged"] or d["responded"]:
            print(f"record_engine_charge REFUSED for {edge}: {m} / dead {d}")
            status = 1
            continue
        record_attribution(
            edge,
            m["measured"],
            "replay_twice (GAP5), MEASURED IN THE PROBE, NOT ON THE BRAIN'S TICK PATH (the "
            "default tick reaches none of the engine edges, DESIGN-E5.md section 5); it shows the "
            "EXISTENCE of charge, not its size (recorded at one fixture seed, seeds 0-9 swept "
            "before recording, 10/10): "
            + _ENGINE_PROVENANCE[name]
            + "; the dead-stream control (every frame = the pin) held; port_charge_probe's "
            "self-check re-measures and requires `measured` to reproduce",
        )
        print(f"recorded {edge}: {m['measured']}")
    return status


def main() -> int:
    import numpy as np

    from snn_data_lake.engine.signal_ring import JoinConsumer, SignalRing
    from snn_data_lake.engine.wiring_manifest import Port

    def factory(policy="sum"):
        def build():
            ring = SignalRing(slots=64)
            port = Port(
                name="probe_in",
                region="thalamus",
                shape=(4,),
                dtype="f4",
                unit="rate_hz",
                encoding="VEC_DENSE",
                kind="IN",
                declaring_module="global_workspace",
                join_policy=policy,
            )
            return ring, JoinConsumer(ring, port)

        return build

    frames = [(t, "alpha", [float(t), 2.0, 3.0, 4.0]) for t in range(1, 6)]
    pinned = np.zeros(4, dtype=np.float32)

    # POSITIVE CONTROL (sensitivity): a consumer whose output depends on the payload MUST flip.
    def dependent(consumer):
        joined, _ = consumer.poll_joined()
        return round(sum(float(np.sum(v)) for _t, v in joined), 6)

    live, neut, reads = replay_twice(frames, factory(), dependent, pinned)
    if live == neut or reads != 5:
        print(
            f"port_charge_probe self-check FAILED: sensitivity control did not flip "
            f"(live={live}, pinned={neut}, reads={reads})"
        )
        return 1

    # GREEN CONTROL (specificity): a constant consumer MUST NOT flip -- an instrument that
    # fires on everything attributes nothing.
    def constant(consumer):
        consumer.poll_joined()
        return 42.0

    live_c, neut_c, _ = replay_twice(frames, factory(), constant, pinned)
    if live_c != neut_c:
        print("port_charge_probe self-check FAILED: specificity control flipped on a constant")
        return 1

    # MARGIN SURVEILLANCE: varied arbitrate input moves the margin; identical input freezes it.
    ring, cons = factory("arbitrate")()
    margins = []
    for t in range(1, 5):
        ring.publish(JoinConsumer.frame(t, "alpha", [float(t) * 2, 0.0, 0.0, 0.0]))
        ring.publish(JoinConsumer.frame(t, "beta", [1.0, 1.0, 1.0, 1.0]))
        cons.poll_joined()
        margins.append(dict(cons.last_margin))
    if margin_frozen(margins):
        print(f"port_charge_probe self-check FAILED: varied input read as frozen ({margins})")
        return 1
    ring2, cons2 = factory("arbitrate")()
    frozen = []
    for t in range(1, 5):
        ring2.publish(JoinConsumer.frame(t, "alpha", [3.0, 0.0, 0.0, 0.0]))
        ring2.publish(JoinConsumer.frame(t, "beta", [1.0, 1.0, 1.0, 1.0]))
        cons2.poll_joined()
        frozen.append(dict(cons2.last_margin))
    if not margin_frozen(frozen):
        print(f"port_charge_probe self-check FAILED: identical input not read as frozen ({frozen})")
        return 1

    # GAP5: the five measurable engine edges stay charged, their dead-stream controls hold, and
    # the committed attributions reproduce (regenerate with --record-engine in the same commit).
    for name, edge in ENGINE_EDGES.items():
        m, d = measure_engine_charge(name), measure_engine_charge(name, dead=True)
        if not (m["diverged"] and m["responded"]) or d["diverged"] or d["responded"]:
            print(f"port_charge_probe self-check FAILED: engine edge {edge}: {m} / dead {d}")
            return 1
        rec = read_attribution(edge)
        if rec is None or rec.get("measured") != m["measured"]:
            print(
                f"port_charge_probe self-check FAILED: engine edge {edge} attribution does not "
                f"reproduce ({None if rec is None else rec.get('measured')} vs {m['measured']})"
            )
            return 1

    print(
        "port_charge_probe self-check OK: sensitivity control flipped under the pinned "
        f"payload ({live} -> {neut}, 5 reads counted), specificity control held, margin "
        "surveillance separated varied from frozen. RE-PROOF DISCHARGED at T025: "
        "evidence_accumulation's self-check runs both controls against the first real "
        "registrant (the serotonin patience wire) every battery. GAP5: "
        f"{len(ENGINE_EDGES)} engine edges charged, dead-stream controls held, attributions "
        "reproduce."
    )
    return 0


if __name__ == "__main__":
    sys.exit(record_engine_charge() if "--record-engine" in sys.argv[1:] else main())
