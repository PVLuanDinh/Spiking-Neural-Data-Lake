"""
Neurogenesis-driven self-improvement engine for the chat daemon (torch tier).

The brain improves itself by GROWING neurons to PREDICT ITS OWN NEXT PERCEPTION -- a
self-supervised forward model over its perceptual substrate. "Growing == improving" is
made literal and measurable: an NG-SNN (growth/ng_snn.py, contribution-grown LIF
neurogenesis) is refit as experience accumulates; each new "granule cell" is admitted only
if it functionally reduces the next-perception prediction residual, and self-improvement is
read off as next-context prediction accuracy rising above chance as the pool grows.

Mechanism (specs/022 audit s8 rank 2, 2026-09-02 -- the stimulus is the BRAIN'S OWN):
  * observe(features, category) is called on every WAKE tick with the brain's own percept --
    the arm loop's attention-gained context vector, the SAME vector its GrowingLearner
    categorized (the unified real vision/audio channels, the arm's real proprioception, the
    SAFE distance -> encode_multimodal -> attention gain -> [0,1]^64) -- and the brain's own
    CATEGORY of it (that learner's prototype id; the brain holds three GrowingLearner
    instances, and this is the arm's, the one whose categories drive action). The engine
    records (percept_{t-1} -> category_t): from the previous percept, predict the brain's next
    perceptual category. The category space is whatever the brain has recruited; it grows with
    experience and NGSNN's readout sizes to it.
  * tick() is the SLEEP step: every `refit_every` sleep ticks a NG-SNN is refit on the buffer.
    It GROWS neurons (contribution criterion) to predict the next category. predict_accuracy
    is measured on a HELD-OUT recent slice never used in the fit, and travels with the two
    floors measured on the SAME slice: the training majority answered every time, and
    persistence ("the same category as the last one"). On the brain's own stream persistence
    is the honest floor -- an accuracy that does not clear it learned nothing the stream's
    inertia did not already supply. Growth is sleep-gated because the refit is.
  * Until rank 2 this module SYNTHESIZED its own stimulus on every tick: K context modes on a
    fixed doubly-stochastic Markov chain (chance 1/K, next mode predictable with prob `peak`).
    That chain measured ~0.7 vs 0.20 -- a real measurement of a bounded task, and an experiment
    ABOUT growth rather than the brain growing on what it perceives (P0's honesty guard). It
    survives ONLY as `SyntheticPerceptStream`, the self-check's stimulus and positive control:
    the live path has exactly one stimulus, the brain's percepts (P2), and the harness drives the
    same observe()/tick() the brain does. Its numbers are the instrument's sensitivity, never the
    organism's.

Safety: PERCEPTION / next-perception self-model ONLY. This engine never constructs a motor
command, never calls So101Arm / serial_arm / reflex, and has no actuator route -- it sits BESIDE
the live brain's gated-arm + E-STOP path and cannot touch it. `distance` is pinned to a SAFE
value (CONTACT * 3.0), well outside any reflex band, purely as a perceptual channel.
(Named `ArmSim` here until 2026-08-04; that class does not exist anywhere in `src/` -- the live
body is `brainstem/so101_arm.So101Arm` and every motion passes its `apply()` gate. CLAUDE.md
carried the same dead name and corrected it the same day; a safety-scope sentence naming a file
that is not there sends a reviewer looking for the wrong gate.)

Runs in the torch tier; deterministic via random.Random(seed) (Markov chain) and torch.Generator(seed)
inside NG-SNN. DEVICE IS MEASURED, NOT ASSUMED (P5a, 2026-08-05): this line read "cuda if available
else cpu", which is exactly what `_refit` used to do -- it sent a ~60,000-element fit to a card whose
measured crossover on this machine is 262,144. The refit now hands its real element count to
`infra/device.select`, and the env named here was `.venv-cu128`, retired the same day.

  PYTHONUTF8=1 PYTHONPATH=src .venv-lake/Scripts/python.exe -m snn_data_lake.growth.neurogenesis_engine
"""

import base64
import random
import re
import struct
import time
import zlib
from collections import Counter

import torch

from snn_data_lake.brainstem.arm_config import CONTACT
from snn_data_lake.growth.ng_snn import NGSNN, REFIT_MIN_HOLDOUT, refit_holdout
from snn_data_lake.infra.device import crossover, decisions, select
from snn_data_lake.sensorimotor.multimodal_encoder import encode_multimodal

#: Read statically by `gates/gradient_claim_gate.py`; never imported by it.
GRADIENT_CLAIM = {
    "NeurogenesisSelfImprove._refit": (
        "NOT_A_RULE",
        "the yield wrapper (grower-refit-estop-yield-DESIGN-1211.md): calls _refit_once and, when "
        "the abort check fires, restores the state snapshot taken before it; it computes no update",
    ),
    "NeurogenesisSelfImprove._refit_once": (
        "DIRECT_SOLVE",
        "grows a fresh NG-SNN on the buffer and measures next-category prediction accuracy. It drives "
        "growth/ng_snn::fit, whose greedy matching pursuit with an analytical beta per block "
        "POLICIES.md adjudicates as a DIRECT SOLVE -- non-local, but propagating no gradient and "
        "transporting no weight. It inherits that disposition rather than LOCAL, because LOCAL would "
        "assert a locality the adjudication explicitly denies",
    ),
    "NeurogenesisSelfImprove._refit_record": (
        "NOT_A_RULE",
        "bookkeeping (GAP4 step 7's per-refit record): appends one dict of counts (added, pruned, "
        "cause, held, pending, zero rows) to a list the flip-rate report reads. It carries the learn "
        "verb 'fit' in its name only; it reads no error signal and moves no weight",
    ),
}

SAFE_DISTANCE = CONTACT * 3.0  # 0.12 m -- perception-only channel, never in a reflex/danger band


def _mode_features(mode_id, k_modes, rng=None, jitter=0.0):
    """SAFE multimodal BAND for a context mode -> [0,1]^64 feature vector. Distinct
    visual/temperature/audio levels per mode; a small seeded within-band jitter turns each mode
    into a CLOUD rather than a point, so separating the next-mode genuinely needs capacity (few
    neurons underfit, more neurons generalize) -- that is what makes GROWING == improving. Distance
    is pinned SAFE (perception only, no motor route). encode_multimodal clamps to [0,1]."""
    base = (mode_id + 0.5) / k_modes  # 0.1,0.3,0.5,0.7,0.9 for K=5

    def j():
        return rng.uniform(-jitter, jitter) if (rng is not None and jitter) else 0.0

    return encode_multimodal(
        visual=base + j(),
        temperature=(1.0 - base) + j(),  # inverted -> richer per-mode signature
        audio=((mode_id * 2) % k_modes + 0.5) / k_modes + j(),  # permuted band
        distance=SAFE_DISTANCE,
    )


def _markov_matrix(k_modes, peak, seed):
    """Seeded DOUBLY-STOCHASTIC KxK transition matrix: from mode i go to a permuted preferred
    next-mode with prob `peak`, else uniform over the rest. A permutation preferred => every
    column also sums to 1 => uniform stationary distribution => chance stays 1/K, while a high
    `peak` makes the next mode predictable well above chance."""
    rng = random.Random(seed)
    perm = list(range(k_modes))
    rng.shuffle(perm)
    rest = (1.0 - peak) / (k_modes - 1)
    matrix = []
    for i in range(k_modes):
        row = [rest] * k_modes
        row[perm[i]] = peak
        matrix.append(row)
    return matrix


# distinct-from: engine/brain.py -- Brain.tick() is the circadian wake/sleep iteration this
#   stream's drive() mimics; it perceives, this synthesizes a harness stimulus. Site read.
# distinct-from: sensorimotor/arm_bridge.py -- recv_outcome() reads the NEXT reward packet off a
#   socket. distinct-from: faculties/forward_model.py -- reset() sets a plant state.
#   distinct-from: growth/dendritic_neuron.py -- step() advances a compartment. distinct-from:
#   faculties/generative_self_model.py -- a forward model of the self-signal. Phrase overlap on
#   'next'/'tick'/'stream' only; none produces a (percept, category) stimulus. All sites read.
class SyntheticPerceptStream:
    """The self-check's STIMULUS, not a live mechanism (P2: the live path has one stimulus, the
    brain's percepts). K context modes on a seeded doubly-stochastic Markov chain; next() yields
    (features of the current mode, the current mode id) -- the same (percept, own-category) pair
    shape the brain feeds observe() with -- and advances the chain. `shuffle_transitions=True` is
    the structure-free control: the next mode is drawn independently of the current one, so a
    grower fed by it can only ever reach chance. drive() runs the engine the way the brain does
    (observe on the percept, one sleep tick after it) so cadence and buffer math match the live
    path exactly. Deterministic in `seed`."""

    def __init__(self, seed=7, k_modes=5, peak=0.75, jitter=0.12, shuffle_transitions=False):
        self.k_modes = int(k_modes)
        self.peak, self.jitter = float(peak), float(jitter)
        self.shuffle_transitions = bool(shuffle_transitions)
        self._chain = random.Random(int(seed))  # mode transitions + jitter RNG
        self._matrix = _markov_matrix(self.k_modes, self.peak, int(seed))
        self.current_mode = self._chain.randrange(self.k_modes)

    @property
    def chance(self):
        return 1.0 / self.k_modes

    def _next_mode(self, cur):
        if self.shuffle_transitions:
            return self._chain.randrange(self.k_modes)
        r = self._chain.random()
        acc = 0.0
        for j, p in enumerate(self._matrix[cur]):
            acc += p
            if r < acc:
                return j
        return self.k_modes - 1

    def next(self):
        """(percept, own category) for the current mode, then advance the chain."""
        mode = self.current_mode
        feats = _mode_features(mode, self.k_modes, self._chain, self.jitter)
        self.current_mode = self._next_mode(mode)
        return feats, mode

    # distinct-from: engine/brain.py -- Brain.tick() is the circadian iteration. distinct-from:
    #   infra/brain_native_selfbuild.py -- a one-time sidecar import. distinct-from:
    #   sensorimotor/arm_bridge.py -- reads a reward packet. distinct-from: brainstem/
    #   autonomous_loop.py -- step() is the arm's tick. distinct-from: sensorimotor/closed_loop.py
    #   -- drives raw signal lines through the stack. Phrase overlap only. All sites read.
    def drive(self, engine, n):
        """Feed `engine` n percepts: observe, then one sleep tick, 1:1. The brain interleaves
        blocks of wake ticks (observe) with blocks of sleep ticks (tick) under its circadian
        clock, so this is the same two calls at a different cadence, not a replica of the live
        path; and the buffer trails the retired in-engine chain by one row (the first percept has
        no predecessor), so its refits are the same pairs, not byte-identical numbers."""
        for _ in range(int(n)):
            engine.observe(*self.next())
            engine.tick()
        return engine


# ---- R2 part P3: the grower's percept-transition record (2.10; main's latch governs the write) ----
#: A `percept` event's `encoder` slot names the width its `x` was written at; `None` for any other
#: spelling (an instrument stream writes `synthetic.stream.k<k>` and is refused upstream).
_PERCEPT_WIDTH = re.compile(r"arm\.percept gained width=(\d+)")


def pack_percept(features):
    """A percept's exact bytes as a lake string: base64 of little-endian float64."""
    values = [float(v) for v in features]
    return base64.b64encode(struct.pack(f"<{len(values)}d", *values)).decode("ascii")


def unpack_percept(text):
    """Inverse of `pack_percept`; None when the string is not whole float64s."""
    try:
        raw = base64.b64decode(text.encode("ascii"), validate=True)
    except (ValueError, AttributeError):
        return None
    if not raw or len(raw) % 8:
        return None
    return list(struct.unpack(f"<{len(raw) // 8}d", raw))


_PERCEPT_SLOTS = (
    "event_id",
    "session",
    "seq",
    "x",
    "category",
    "pseq",
    "provenance",
    "encoder",
    "proto_boot",
    "proto_flushed",
)


def _percept_refusal(event, width, n_units, seen, last):
    """(reason, decoded x, category, proto_boot, proto_flushed) for one `percept` event: reason
    None when it passes every check that needs only the event itself."""
    none = (None, None, None)
    if any(event.get(slot) in (None, "") for slot in _PERCEPT_SLOTS):
        return ("missing_slot", *none)
    if event.get("valid") != "1":
        return ("invalid", *none)
    if event.get("split") != "train":
        return ("heldout", *none)
    if event["provenance"] == "instrument":
        return ("instrument", *none)
    ids = tuple(
        event[k] for k in ("session", "seq", "category", "pseq", "proto_boot", "proto_flushed")
    )
    if not all(str(v).isascii() and str(v).isdigit() for v in ids) or not all(
        type(event[k]) is str for k in ("proto_boot", "proto_flushed")
    ):
        return ("bad_identity", *none)
    if event["event_id"] in seen:
        return ("duplicate_id", *none)
    order = (int(event["session"]), int(event["seq"]))
    if last is not None and order <= last:
        return ("seq_regression", *none)
    x = unpack_percept(event["x"])
    declared = _PERCEPT_WIDTH.fullmatch(str(event["encoder"]))
    declared = None if declared is None else int(declared.group(1))
    want = width if width is not None else declared
    if x is None or want is None or len(x) != want or declared not in (None, want):
        return ("width", *none)
    category = int(event["category"])
    # the cheap first check: a category the restored arm learner does not hold is not hydrated
    if n_units is not None and declared is not None and category >= n_units:
        return ("vocab", *none)
    return None, x, category, (int(event["proto_boot"]), int(event["proto_flushed"]))


#: GAP4 step 11 (D-1 record section 18): the row a boot writes when the count C cannot be read from the
#: journal alone. It lives on the standing problem's ledger, i.e. on GoalStore's _T_GOAL record class,
#: which is IMMORTAL (no new lake tag): later boots count from it. An older build must not be booted
#: on a home that holds one (it would count from the start again): a one-way door, stated.
RESYNC_KIND = "percept_resync"
#: one row per sleep begun with a ledger bound (grower-restart-state-DESIGN-1211.md sec 9.1)
SLEEP_MARK_KIND = "percept_sleep"

# FINDING T4-ORACLE (reviewers A+B, 2026-12-12; record evidence/finding-t4-oracle-1212.md): one-grower
# T4's sign draw (10bd17fc0: each percept unit's placement sign binds the readout) is DORMANT BY
# DEFAULT. Off = the pre-T4 readout (no signs on the model, the unconstrained solve). Switching it on
# is a dated step, only after the owed design row (b) (sign by function, or Dale at the population
# level) passes. P3 DISPOSITION: dormant, owner = PR 23's owner, expires 2026-12-31 unless (b) lands
# or both reviewers re-date it once with the reason recorded.
# PINS THAT MOVE AGAIN IF THIS IS SWITCHED ON (reviewer B, 2026-12-12): memory_diagnostic r1 pool-copy
# leak_predictions (T4 on at cuts 24/32/38 reads [F, T, F], pinned [T, T, T] off; causality record
# sec 9); rb6's grower unseen-order reading; the percept PINS (finding-t4-oracle-1212.md).
T4_SIGN_LIVE = False
_CONFIG = "constructor argument: the restarting process passes the same"
_WIRING = "bound by the caller at boot"
_REPORT = "per-refit report or counter: no refit decision reads it"
_INSTR = "per-process instrument (live scoring), restarts with the process"
_HYDRATE = "journal: restore_transitions"
#: Restart census (grower-restart-state-DESIGN-1211.md sec 8.6, red RS8): EVERY instance attribute of
#: NeurogenesisSelfImprove -> (where a restart gets it from, why). "blob" = growth_state_bytes /
#: restore_growth_state reproduce it; "fold" = rebuilt from the ledger or the percept journal;
#: "process" = not carried, with the reason. A new attribute must be classified here or RS8 fails.
ENGINE_STATE = {
    # blob
    "_model": ("blob", "W, b, beta, d_in, m_out, prior_class"),
    "_n_units": ("blob", "n_units"),
    "_acc": ("blob", "acc of the fit the weights came from"),
    "ticks": ("blob", "max with the blob's ticks; feeds only the refit schedule"),
    "_placement": ("blob", "place_depth/layer/sign; ledger labels override"),
    "trajectory": ("blob", "the growth gate's window (_traj_tail), its only consumer"),
    "_batch_beta": ("blob", "batch_beta (L1c instrument)"),
    "_unit_ids": ("blob", "unit_ids, checked exactly against the ledger"),
    "_next_batch": ("blob", "next_batch, max with the ledger's next batch id"),
    "_n_evicted": ("blob", "arch_n_evicted (full_history archive)"),
    "_arch_dirty": ("blob", "arch_dirty (full_history archive)"),
    "_arch": ("blob", "arch_G/H/u/n/ids/crc (full_history archive)"),
    "floors_tick_refused": ("blob", "the restore's own reading of floors_tick"),
    # fold
    "_appended": ("fold", "F1: the journal's admitted pairs (hydration total)"),
    "_pending": ("fold", "birth rows (birth_sleep, birth_mark) minus committed verdicts"),
    "_sleep_n": ("fold", "percept_sleep markers, sleep_save rows, birth sleeps"),
    "_journal": ("fold", "percept birth/retire rows"),
    "_legacy_ids": ("fold", "migrated legacy rows"),
    "_unit_labels": ("fold", "birth rows' label fields (RS7: equal modulo sequence type)"),
    "_next_uid": ("fold", "_next_unit_id scans the ledger"),
    "_buf_x": ("fold", _HYDRATE),
    "_buf_y": ("fold", _HYDRATE),
    "_categories": ("fold", _HYDRATE),
    "transitions_buffered": ("fold", _HYDRATE + " (C as read)"),
    "transition_origin": ("fold", _HYDRATE),
    "transition_refusals": ("fold", _HYDRATE),
    "_transitions_hydrated": ("fold", _HYDRATE + " (construction-only flag)"),
    # process: configuration and wiring
    "seed": ("process", _CONFIG),
    "device": ("process", _CONFIG),
    "refit_every": ("process", _CONFIG),
    "buffer_cap": ("process", _CONFIG),
    "full_history": ("process", _CONFIG),
    "gram_refit": ("process", _CONFIG),
    "_signed": ("process", _CONFIG),
    "_eps_tol": ("process", _CONFIG),
    "_l_max": ("process", _CONFIG),
    "_T": ("process", _CONFIG),
    "_growth_gate": ("process", _CONFIG),
    "unit_ledger": ("process", _WIRING),
    "transition_sink": ("process", _WIRING),
    "admission": ("process", _WIRING),
    "retention_probe": ("process", _WIRING),
    "online_readout": ("process", _WIRING),
    "archive_reader": ("process", _WIRING),
    "abort_check": ("process", _WIRING),
    # process: the session (a restart is a session boundary, red RS0)
    "_prev": ("process", "session: no pair is formed across a restart (hydration rule)"),
    "_prev_cat": ("process", "session: feeds only live_persist"),
    "_pending_prediction": ("process", "session: the next observe's cached prediction"),
    "_awake": ("fold", "sec 11: journal percepts > the last percept_sleep marker's count"),
    "_percepts": ("fold", "sec 11: the journal's percept events, then each landed observe"),
    "growth_refused": ("process", "this process's restore outcome"),
    "growth_restore_faults": ("process", "this process's restore outcome"),
    "last_restore": ("process", "this process's restore outcome"),
    # process: instruments
    "live_n": ("process", _INSTR),
    "live_correct": ("process", _INSTR),
    "live_persist": ("process", _INSTR),
    "observed": ("process", _INSTR),
    "_readout_charge": ("process", _INSTR),
    "_abstentions": ("process", _INSTR + " (the last decide's count)"),
    "_unanswerable": ("process", _INSTR + " (the last decide's count)"),
    "_decide_tied": ("process", _INSTR + " (the last decide's count)"),
    "_heldout_n": ("process", _INSTR),
    # process: per-refit reports and counters
    "baselines": ("process", _REPORT + " (the blob carries the matched floors only)"),
    "last_admission": ("process", _REPORT),
    "last_commit": ("process", _REPORT),
    "refit_records": ("process", _REPORT),
    "slot_cause": ("process", _REPORT),
    "_commit_pruned": ("process", _REPORT),
    "_pruned": ("process", _REPORT),
    "_zero_rows": ("process", _REPORT),
    "_sign_solve_s": ("process", _REPORT),
    "refit_abandoned": ("process", _REPORT),
    "rescue_refused": ("process", _REPORT),
    "_yield_snap": ("process", _REPORT + " (live only inside a yielding refit)"),
    "arch_rereads": ("process", _REPORT),
    "arch_stale": ("process", _REPORT),
    "transition_write_refusals": ("process", _REPORT),
}


def hydrate_transitions(events, *, width, n_units, buffer_cap, current_session=None, after=None):
    """PURE (2.10, 2.11 D2): the training pairs `(x_{t-1}, category_t)` the `percept` events
    describe.

    Pairs follow the ORIGINAL percept adjacency, never the filtered list: a pair is admitted only
    when both endpoints are eligible, share one session and have `pseq_t == pseq_{t-1} + 1`. A
    refused endpoint (heldout, missing, wrong width, out-of-vocabulary, instrument, stale
    prototype, failed write) BREAKS the chain and no bridging pair is formed across it; a repeated
    id or a `(session, seq)` regression is not a percept and cannot bridge either.

    STALE PROTOTYPE (D2): an event `(s, c)` is eligible only if prototype `c` is PROVEN durable,
    i.e. `c < F`: its OWN boot/flushed count, a later same-session flushed count, or the boot
    count of session `s + 1`. Eligible teach/turn records carry these counts too (A9), retaining
    proof across a session with no percept. The restored arm's `n_units` proves only session
    `current_session - 1`. A crashed session's unflushed tail has no such proof (its id may be
    reused by a later recruit) and is refused as `stale_proto`.
    A11.1: boot witnesses must agree and flushed counts must not decrease in sequence
    order. A conflict invalidates the whole session's proof; a landed flush may raise its count.
    A11.3: absent counts supply no proof; present malformed counts invalidate the session.

    Returns `{"x", "y", "categories", "refusals"}`: the last `buffer_cap` pairs, every eligible
    category, and a count per reason; and for GAP4 step 11 `"total"` (every admitted pair, above the
    cap too), `"key"` ([session, seq] of the last percept event that passed its own checks, None with
    none), `"trailing"` (refused percept events after that key), `"refused_events"` (all of them) and `"since"`: over the events AFTER the key `after` (a `"key"` of an earlier fold; None =
    the start of history), `{"pairs", "refused"}`, or None when that key is not in these events. A
    pair belongs to its LATER event, so the pair that straddles the key is counted after it, once.
    `refused` counts refused percept EVENTS; a session-level witness conflict shows as its rows."""
    refusals, seen, last = Counter(), set(), None
    marks, loose, bad, pair_at = [], [], set(), []  # step 11 bookkeeping, by row index
    witness_counts, conflicts, witnesses = {}, {}, []
    rows = []  # every percept event in lake order: [reason, session, pseq, x, category, proto]
    for event in events:
        count_slots = ("proto_boot", "proto_flushed")
        malformed = any(
            k in event and not (type(event[k]) is str and event[k].isascii() and event[k].isdigit())
            for k in count_slots
        )
        if event.get("kind") != "percept":
            # These are the SAME eligible records the shared reader gave learner hydration.
            # A chat-only session's boot proves the preceding session, never an older reused id.
            if event.get("kind") in ("teach", "turn"):
                from snn_data_lake.substrate.learner_events import KIND_SPECS, _refusal

                if (
                    _refusal(event, KIND_SPECS[event["kind"]], False) is None
                    and event.get("split") == "train"
                ):
                    session = int(event["session"])
                    if malformed:
                        conflicts.setdefault(session, set()).add("session_witness_malformed")
                    elif all(k in event for k in count_slots):
                        witnesses.append((session, *(int(event[k]) for k in count_slots)))
            continue
        if malformed:
            # Test the other eligibility checks independently of the broken counts.
            # Row-level rejection must not erase this session-level contradiction.
            without_counts = dict(event, proto_boot="0", proto_flushed="0")
            if _percept_refusal(without_counts, width, n_units, seen, last)[0] is None:
                conflicts.setdefault(int(event["session"]), set()).add("session_witness_malformed")
        reason, x, category, proto = _percept_refusal(event, width, n_units, seen, last)
        if reason in ("duplicate_id", "seq_regression"):
            refusals[reason] += 1  # not a percept: no row, no chain break
            loose.append(len(rows))
            continue
        if reason is None:
            seen.add(event["event_id"])
            last = (int(event["session"]), int(event["seq"]))
            session = int(event["session"])
            witnesses.append((session, *proto))
        else:
            refusals[reason] += 1
        session = int(event["session"]) if str(event.get("session", "")).isdigit() else None
        pseq = int(event["pseq"]) if reason is None else None
        marks.append(last if reason is None else None)
        rows.append([reason, session, pseq, x, category, proto])
    # A11.1: use the shared reader's sequence order. A contradiction invalidates ALL
    # session witnesses; a non-decreasing flush count retains the latest landed proof.
    for session, boot, flushed in witnesses:
        previous = witness_counts.setdefault(session, (boot, flushed))
        if previous[0] != boot:
            conflicts.setdefault(session, set()).add("session_boot_conflict")
        if flushed < previous[1]:
            conflicts.setdefault(session, set()).add("session_flushed_conflict")
        witness_counts[session] = (previous[0], flushed)
    for reasons in conflicts.values():
        refusals.update(sorted(reasons))
    boots = {
        session: proto[0] for session, proto in witness_counts.items() if session not in conflicts
    }
    chat_flushes = {
        session: proto[1] for session, proto in witness_counts.items() if session not in conflicts
    }
    for row in rows:
        if row[0] is None and row[1] in conflicts:
            row[0] = "session_witness_conflict"
            refusals[row[0]] += 1
    # the durability proof of each eligible event, from its eligible neighbours only
    later, run = [None] * len(rows), {}
    for i in reversed(range(len(rows))):
        reason, session, _p, _x, _c, proto = rows[i]
        later[i] = run.get(session)
        if reason is None:
            run[session] = max(run.get(session, -1), proto[1])
    prev, pairs, categories = None, [], set()
    for i, (reason, session, pseq, x, category, proto) in enumerate(rows):
        if reason is None:
            proofs = [*proto, later[i], boots.get(session + 1), chat_flushes.get(session)]
            if current_session == session + 1:
                proofs.append(n_units)
            proofs = [v for v in proofs if v is not None]
            if not proofs or category >= max(proofs):
                reason = "stale_proto"
                refusals[reason] += 1
        if reason is not None:
            bad.add(i)
            prev = None
            continue
        if prev is not None and prev[0] == session and prev[1] + 1 == pseq:
            pairs.append((prev[2], category))
            pair_at.append(i)
        prev = (session, pseq, x)
        categories.add(category)
    keep = pairs[-int(buffer_cap) :] if buffer_cap > 0 else []
    known = [m for m in marks if m is not None]
    at = -1 if after is None else next((i for i, m in enumerate(marks) if m == tuple(after)), None)
    since = (
        None
        if at is None
        else {
            "pairs": sum(i > at for i in pair_at),
            "refused": sum(i > at for i in bad) + sum(p > at for p in loose),
        }
    )
    tail = max((i for i, m in enumerate(marks) if m is not None), default=-1)
    return {
        "total": len(pairs),
        "key": list(known[-1]) if known else None,
        "trailing": sum(i > tail for i in bad) + sum(p > tail for p in loose),
        "refused_events": len(bad) + len(loose),
        "since": since,
        "x": [p[0] for p in keep],
        "y": [p[1] for p in keep],
        "categories": categories,
        "refusals": dict(refusals),
    }


class ArchiveReadRefused(RuntimeError):
    """The full-history archive read refuses this journal (design row r2 section 9.4): it never
    guesses. The refit or stage that asked refuses with this cause; boot never reads through it."""


def _canonical_percept(event):
    """r2 9.4: with every percept id equal to "<session>-<seq>", accepted percepts strictly increase
    in (session, seq), so an accepted id never repeats and a repeat is refused as `seq_regression`
    (where `hydrate_transitions` says `duplicate_id`; both are a skip that forms no row and breaks no
    chain). That is why the stream holds no id set. Any other id is refused, never guessed."""
    eid, session, seq = event.get("event_id"), event.get("session"), event.get("seq")
    if all(type(v) is str and v for v in (eid, session, seq)) and eid != f"{session}-{seq}":
        raise ArchiveReadRefused(
            f"percept event id {eid!r} is not '<session>-<seq>' ({session}-{seq}); the full-history "
            "read needs the brain's canonical ids. A journal written by an older home can carry "
            "others: the read is refused (boot is not), and growth on full history waits for a ruling"
        )


class _ProofFold:
    """Pass 1 of the stream: the session-level proof exactly as `hydrate_transitions` forms it, as a
    LEFT FOLD over the journal (so a prefix's fold is extended by the suffix, never redone: the
    proof cache of r2 9.4). State is O(sessions)."""

    _SLOTS = ("proto_boot", "proto_flushed")

    def __init__(self, width, n_units):
        self.width, self.n_units = width, n_units
        self.last, self.witnesses, self.conflicts = None, {}, {}

    def _malformed(self, event):
        return any(
            k in event and not (type(event[k]) is str and event[k].isascii() and event[k].isdigit())
            for k in self._SLOTS
        )

    def _witness(self, session, boot, flushed):
        previous = self.witnesses.setdefault(session, (boot, flushed))
        if previous[0] != boot:
            self.conflicts.setdefault(session, set()).add("session_boot_conflict")
        if flushed < previous[1]:
            self.conflicts.setdefault(session, set()).add("session_flushed_conflict")
        self.witnesses[session] = (previous[0], flushed)

    def feed(self, event):
        from snn_data_lake.substrate.learner_events import KIND_SPECS, _refusal

        bad = self._malformed(event)
        if event.get("kind") != "percept":
            if event.get("kind") in ("teach", "turn"):
                if (
                    _refusal(event, KIND_SPECS[event["kind"]], False) is None
                    and event.get("split") == "train"
                ):
                    session = int(event["session"])
                    if bad:
                        self.conflicts.setdefault(session, set()).add("session_witness_malformed")
                    elif all(k in event for k in self._SLOTS):
                        self._witness(session, *(int(event[k]) for k in self._SLOTS))
            return
        _canonical_percept(event)
        w, n, last = self.width, self.n_units, self.last
        if bad:
            without = dict(event, proto_boot="0", proto_flushed="0")
            if _percept_refusal(without, w, n, (), last)[0] is None:
                self.conflicts.setdefault(int(event["session"]), set()).add(
                    "session_witness_malformed"
                )
        reason, _x, _c, proto = _percept_refusal(event, w, n, (), last)
        if reason is None:
            self.last = (int(event["session"]), int(event["seq"]))
            self._witness(int(event["session"]), *proto)


def _chain_pairs(events, fold, *, current_session, tally=None, tick_every=0):
    """Pass 2: the pairs, in order, as (stored x text, category); only the previous percept is held.
    hydrate's proofs for an eligible event of session s reduce to one bound per session: its own boot
    count (constant, or the session is in conflict), the latest flushed count (non-decreasing, or in
    conflict; it bounds every later eligible event's), the next session's boot, n_units. `tally`
    counts refusals by reason; `tick_every` > 0 yields None that often (a stage's deadline check)."""
    conflicts = set(fold.conflicts)  # a snapshot: a later read may extend the cached fold
    ok = {s: wt for s, wt in fold.witnesses.items() if s not in conflicts}
    w, n_units = fold.width, fold.n_units
    last, prev = None, None
    for i, event in enumerate(events):
        if tick_every and i % tick_every == 0:
            yield None
        if event.get("kind") != "percept":
            continue
        _canonical_percept(event)
        reason, _x, category, proto = _percept_refusal(event, w, n_units, (), last)
        if reason == "seq_regression":
            if tally is not None:
                tally[reason] += 1
            continue
        if reason is None:
            last = (int(event["session"]), int(event["seq"]))
            session = int(event["session"])
            if session in conflicts:
                reason = "session_witness_conflict"
            else:
                proofs = [*proto, ok[session][1], ok.get(session + 1, (None,))[0]]
                if current_session == session + 1:
                    proofs.append(n_units)
                proofs = [v for v in proofs if v is not None]
                if not proofs or category >= max(proofs):
                    reason = "stale_proto"
        if reason is not None:
            if tally is not None:
                tally[reason] += 1
            prev = None
            continue
        pseq = int(event["pseq"])
        if prev is not None and prev[0] == session and prev[1] + 1 == pseq:
            yield prev[2], category
        prev = (session, pseq, event["x"])


def stream_transition_pairs(events, *, width, n_units, current_session=None, tally=None):
    """The pairs `hydrate_transitions` admits, in the same order, as (stored `x` text of the earlier
    percept, category), from TWO streamed passes over `events` (a zero-arg callable returning a fresh
    iterable). No id set and no decoded x beyond one row is held (r2 9.4): memory is O(sessions).
    Pinned equal to `hydrate_transitions` by tests/test_full_history_refit.py."""
    fold = _ProofFold(width, n_units)
    for event in events():
        fold.feed(event)
    yield from _chain_pairs(events(), fold, current_session=current_session, tally=tally)


def journal_archive_reader(path, *, width, n_units, current_session=None):
    """`archive_reader` over a home's journal: callable() -> every pair in journal order (an open
    iterator; the caller stops at its frontier), with None yielded about every 1,024 events so a
    stage can keep its lock bound. Pass 1 resumes from the cached fold (r2 9.4); pass 2 streams from
    the start. BinLog with dedup=False: streamed from disk, nothing resident. Refusals by reason are
    counted in `read.tally`."""
    from collections import Counter
    from types import SimpleNamespace

    from snn_data_lake.substrate.binlog import _LEN, BinLog
    from snn_data_lake.substrate.home import (
        _T_EPISODE,
        _default_live_home,
        _guard_armed,
        _refuse_if_live,
        _resolve,
        unpack_episode,
    )

    # `n_units` may be a callable (the live wiring): the learner gains units during a session, and a
    # count frozen at boot refuses every later pair as "vocab" (found by the real-Brain chain red,
    # 2026-12-11). The proof fold depends on it, so a changed count starts the fold again.
    count = n_units if callable(n_units) else (lambda: n_units)
    cache = {"off": None, "ino": None, "n": count(), "fold": _ProofFold(width, count())}
    tally = Counter()

    def episodes(log, start=None, sink=None):
        for off, payload in log.replay_located(start=start):
            if sink is not None:
                sink(off + _LEN.size + len(payload))
            if payload[:1] == _T_EPISODE:
                yield unpack_episode(payload[1:])

    def read():
        import os

        # a read-only frame walk (BinLog.replay_located needs only the path). NOT `_log(path)`: a
        # non-writing instance goes stale on every append and its construction is a full counting
        # pass (~1.7 s at 1e6 pairs), which landed inside one stage chunk and broke the lock bound
        # (A+B hold ruling, 2026-12-11). Same live-home refusal as `_log`; nothing is written.
        resolved = _resolve(path)
        if _guard_armed():
            _refuse_if_live(resolved, _resolve(_default_live_home()), what="lake path")
        log = SimpleNamespace(path=resolved)
        log.replay_located = lambda start=None: BinLog.replay_located(log, start)
        st = os.stat(log.path)
        n = count()
        if cache["ino"] != st.st_ino or (cache["off"] or 0) > st.st_size or cache["n"] != n:
            cache.update(off=None, ino=st.st_ino, n=n, fold=_ProofFold(width, n))
        fold, end = cache["fold"], [cache["off"]]
        for i, event in enumerate(episodes(log, cache["off"], lambda o: end.__setitem__(0, o))):
            fold.feed(event)  # a refusal raises before the offset below moves: it repeats
            cache["off"] = end[0]
            if i % 1024 == 0:
                yield None
        yield from _chain_pairs(
            episodes(log), fold, current_session=current_session, tally=tally, tick_every=1024
        )

    read.tally = tally
    return read


class FullHistoryRefused(RuntimeError):
    """A full-history boot refusal that blocks Brain construction, loudly (fail closed)."""


class FullHistoryStatePresent(FullHistoryRefused):
    """A flag-OFF engine was handed a blob that carries full-history state (A+B, 2026-12-11). It is
    never dropped and the engine never boots ungrown beside it: construction refuses, loudly, until a
    reviewed switch-off path exists."""


class CountStoreRefused(RuntimeError):
    """The count store refuses (r2 fold 1): a count that does not fit uint8 is refused, never clipped."""


class CountStore:
    """r2 9.2-9.3 (A+B ruling (b)): the DERIVED sidecar of the full-history refit, under the home. For
    each filled unit, its uint8 spike count on every archived pair in pair order, plus one uint32 key
    per pair (crc32 of the pair's stored x text and category: the alignment check against the lake).
    The lake stays the only source of truth: every byte here is recomputable from the journal and the
    units' frozen W and b. `open` validates everything (version, T, rows, units and their W/b CRCs,
    every file's length and CRC); any mismatch returns None and the caller REBUILDS in one full pass.
    A mismatched store is never read and never patched."""

    VERSION = 1

    def __init__(self, root, meta):
        from pathlib import Path

        self.root, self.meta, self._pend_k, self._pend_c = Path(root), meta, [], []

    @staticmethod
    def _check_T(T):
        if not 0 < int(T) <= 255:
            raise CountStoreRefused(f"T={T}: a spike count up to T does not fit uint8; refused")

    @classmethod
    def create(cls, root, T):
        """A fresh, empty store (the old files are removed first: a rebuild never patches)."""
        from pathlib import Path

        cls._check_T(T)
        root = Path(root)
        root.mkdir(parents=True, exist_ok=True)
        for f in root.glob("*"):
            if f.suffix in (".u8", ".u32", ".json", ".part"):
                f.unlink()
        meta = {"version": cls.VERSION, "T": int(T), "rows": 0, "keys_crc": 0, "units": {}}
        st = cls(root, meta)
        (root / "keys.u32").touch()
        st._write_meta()
        return st

    @classmethod
    def open(cls, root, *, T, rows, units):
        """(store, None) when every check passes, else (None, why). `units`: {unit_id: W/b crc}."""
        import json
        import os
        from pathlib import Path

        cls._check_T(T)
        root = Path(root)
        try:
            meta = json.loads((root / "meta.json").read_text())
        except (OSError, ValueError):
            return None, "missing"
        if meta.get("version") != cls.VERSION or meta.get("T") != int(T):
            return None, "version"
        if meta.get("rows") != int(rows):
            return None, "rows"
        if {int(k): v["unit_crc"] for k, v in meta.get("units", {}).items()} != dict(units):
            return None, "units"

        def crc(path, size):
            if not path.exists() or os.path.getsize(path) != size:
                return None
            c = 0
            with open(path, "rb") as f:
                while chunk := f.read(1 << 22):
                    c = zlib.crc32(chunk, c)
            return c

        if crc(root / "keys.u32", 4 * int(rows)) != meta["keys_crc"]:
            return None, "crc"
        for k, v in meta["units"].items():
            if crc(root / f"u{k}.u8", int(rows)) != v["col_crc"]:
                return None, "crc"
        return cls(root, meta), None

    def _write_meta(self):
        import json
        import os

        tmp = self.root / "meta.json.tmp"
        tmp.write_text(json.dumps(self.meta, sort_keys=True))
        os.replace(tmp, self.root / "meta.json")

    @property
    def rows(self):
        return int(self.meta["rows"]) + len(self._pend_k)

    @property
    def unit_ids(self):
        return [int(k) for k in self.meta["units"]]

    def append(self, key, counts):
        """One evicted pair: its key and its counts for every unit of the store, in `unit_ids` order."""
        import numpy as np

        c = np.asarray(counts)
        if c.size and (c.min() < 0 or c.max() > 255):
            raise CountStoreRefused(f"spike count {int(c.max())} does not fit uint8; never clipped")
        self._pend_k.append(int(key))
        self._pend_c.append(c.astype(np.uint8))
        if len(self._pend_k) >= 4096:
            self.flush()

    def flush(self):
        import numpy as np

        if not self._pend_k:
            return
        k = np.asarray(self._pend_k, dtype="<u4").tobytes()
        self.meta["keys_crc"] = zlib.crc32(k, self.meta["keys_crc"])
        with open(self.root / "keys.u32", "ab") as f:
            f.write(k)
        C = np.stack(self._pend_c) if self._pend_c[0].size else None
        for j, uid in enumerate(self.unit_ids):
            col = np.ascontiguousarray(C[:, j]).tobytes()
            v = self.meta["units"][str(uid)]
            v["col_crc"] = zlib.crc32(col, v["col_crc"])
            with open(self.root / f"u{uid}.u8", "ab") as f:
                f.write(col)
        self.meta["rows"] += len(self._pend_k)
        self._pend_k, self._pend_c = [], []
        self._write_meta()

    def keys(self, i0, i1):
        import numpy as np

        return np.fromfile(self.root / "keys.u32", dtype="<u4", count=i1 - i0, offset=4 * i0)

    def counts(self, uids, i0, i1):
        """(i1 - i0, len(uids)) uint8, read from disk: one chunk, never the store."""
        import numpy as np

        out = np.empty((i1 - i0, len(uids)), dtype=np.uint8)
        for j, u in enumerate(uids):
            out[:, j] = np.fromfile(
                self.root / f"u{u}.u8", dtype=np.uint8, count=i1 - i0, offset=i0
            )
        return out

    def write_part(self, uid, col):
        with open(self.root / f"u{uid}.part", "ab") as f:
            f.write(col)

    def commit_parts(self, units):
        """A finished birth stage's columns join the store: [(unit_id, W/b crc)]. Each part covers
        exactly `rows` pairs (checked), then is renamed into place and listed in the meta."""
        import os

        self.flush()
        for uid, ucrc in units:
            part = self.root / f"u{uid}.part"
            if not part.exists():
                part.touch()
            if os.path.getsize(part) != self.rows:
                raise RuntimeError(f"count store: unit {uid}'s column covers the wrong rows")
            c = 0
            with open(part, "rb") as f:
                while chunk := f.read(1 << 22):
                    c = zlib.crc32(chunk, c)
            os.replace(part, self.root / f"u{uid}.u8")
            self.meta["units"][str(uid)] = {"unit_crc": int(ucrc), "col_crc": c}
        self._write_meta()

    def drop(self, uids):
        """Pruned units' columns leave the store (derived data: the lake still holds every pair)."""
        self.flush()
        for uid in uids:
            if self.meta["units"].pop(str(uid), None) is not None:
                (self.root / f"u{uid}.u8").unlink(missing_ok=True)
        self._write_meta()


class NeurogenesisSelfImprove:
    """Self-improvement by neurogenesis: grow NG-SNN neurons to predict the brain's own next
    perception. PERCEPTION-ONLY -- no arm, no motor command, no actuator route (see module
    docstring). Feed with observe(percept, category) on wake ticks; tick() is the sleep step.
    Read state via .goal/.ticks/.observed/.grown_units/.predict_accuracy/.n_modes/.state()."""

    def __init__(
        self,
        refit_every=20,
        buffer_cap=1000,
        # None = let NGSNN derive the bound from the training rows (L <= N, past which the readout
        # is underdetermined). This was 120 -- a SECOND artificial ceiling, TIGHTER than NGSNN's own
        # 200, so the brain's neurogenesis was capped below what the learner would have grown.
        # Policy 0: no artificial ceilings on cognitive growth. The honest limit is where a new unit
        # can no longer earn its place, which is a property of the data, not a number chosen ahead
        # of time. Measured before this change: growth stopped at exactly the cap on every task.
        l_max=None,
        eps_tol=0.28,
        T=15,
        seed=7,
        device=None,
        # T047: the growth stopping criterion (growth/growth_stop.py) -- a ONE-ARG callable
        # receiving THIS engine's trajectory (the system under test reaches the criterion
        # through its parameter -- the red_reachability zero-arg red) and returning bool,
        # consulted at each refit. None = ungated (the incumbent fixed schedule, which is
        # exactly the criterion's CONTROL arm). The callable's verdict logic is the gate's
        # own; this engine can consult it, never constrain it.
        growth_gate=None,
        online_readout=None,
        # Owner 2026-12-11 ("Readout that forgets by design is not acceptable"); design row
        # docs/handoff/DELTA-REFIT-NO-FORGET-ROW-1211.md r1.1. True: the refit's readout is solved over
        # every pair ever buffered (sufficient statistics of evicted pairs + the window), and prune keeps
        # any unit an archived answer needs. False (default): today's window refit, byte-identical.
        full_history=False,
        # grower-gram-bvls-DESIGN-1211.md r1: the refit's signed solve in Gram form (default off, byte-identical)
        gram_refit=False,
    ):
        self.refit_every = int(refit_every)
        self.full_history = bool(full_history)
        # switch-off path r0 (row section 10, A+B 2026-12-11): "suspend" = read-only. The model and
        # the archive load exactly; no refit, no stage, no store write, the online readout frozen;
        # every save carries the archive forward. Only the percept grower and its readout freeze.
        self.fh_suspended = full_history == "suspend"
        self.fh_suspended_since = None  # unix time of the first suspended boot (rides in the blob)
        self._catchup_to = None  # resume: the journal's evicted count the archive must reach
        self._catchup = None  # the catch-up's open reader {"it", "i"}
        self._in_catchup = False  # True only while the catch-up folds a journal pair
        self.gram_refit = bool(gram_refit)
        #: grower-refit-estop-yield-DESIGN-1211.md r1: a zero-argument callable (None = never yield) the refit
        #: threads into its solves while they are abortable; true abandons the refit before its next durable
        #: write and the engine keeps what it had (the daemon wires a queued E-STOP here)
        self.abort_check = None
        self.refit_abandoned = 0  # in memory only (not in the blob); one log line per abandon
        self._yield_snap = None  # the rollback point of the half that is running (see _refit)
        #: full_history: callable() -> every pair in journal order as (pack_percept(x) string,
        #: category), or None (a progress tick); `journal_archive_reader` is the lake's. Read only by
        #: a birth or rebuild stage (r2 9.3), never by a refit
        self.archive_reader = None
        #: full_history: the directory of the derived count store (r2 ruling (b): under the home)
        self.count_store_root = None
        self._n_evicted = 0  # pairs dropped from the buffer (full_history only)
        # {"G", "H", "u", "n", "ids", "crc"}: float64 statistics of the evicted pairs over the FILLED
        # units (`ids`), whose count columns cover every evicted pair
        self._arch = None
        self._filling = []  # r2 9.3: units whose columns a stage is writing; in no solve, never pruned
        self._filling_since = {}  # report only (A, 2026-12-11): unit -> the sleep it began filling
        self._stage = None  # the running birth or rebuild stage (in-process; restarts from 0)
        self._store = None  # the validated CountStore, once per process
        self._need_rebuild = (
            False  # backfill at switch-on, or a restore that cannot vouch for the store
        )
        self._drop_later = []  # pruned units' columns, dropped when the running stage ends
        self.arch_stale = (
            0  # refits that found a filled unit's W or b changed (rebuild, never solved)
        )
        self.arch_rereads = 0  # journal passes started (stages only; a refit makes none)
        self.store_rebuilds = []  # why each rebuild started ("missing", "rows", "crc", ...)
        self.archive_refused = None  # the stage's refusal text (ArchiveReadRefused), if any
        self.stage_holds = []  # seconds each stage chunk held the caller's lock (instrument)
        #: per chunk: the hold split into read/decode, LIF, fold, store, commit and GC seconds, and
        #: the slowest batch (A+B on the r2 build; instrument only)
        self.stage_splits = []
        self.stage_restarts = 0  # stages that reached the journal's end short of the frontier
        #: units whose birth the disk guard refused: they stay FILLING (in no solve, never pruned)
        #: and are never staged again in this process; counted and named, growth goes on (A, r2 build)
        self.births_refused = []
        self.birth_refusal = None
        self.rescue_refused = (
            0  # commits whose decision-2 rescue the second retention probe refused
        )
        # L1c (2026-09-06): the online readout rule (readout/online_readout.OnlineReadout) or None
        # (the incumbent: beta solved only at open-gate sleep refits, stale between them). Moves the
        # RETAINED model's beta in place on every wake transition, from the pair the live instrument
        # just scored; an open-gate refit re-initializes beta from the batch solve (consolidation).
        if isinstance(online_readout, str):  # a kind name: the engine owns the construction
            from snn_data_lake.readout.online_readout import OnlineReadout

            online_readout = OnlineReadout(online_readout)
        self.online_readout = online_readout
        self._readout_charge = 0.0  # cumulative |dbeta| (the rule's own charge, on state())
        # THE DECOUPLED INSTRUMENT (L1c Amendment 3): the readout of the last OPEN-gate solve. A
        # closed-gate refit scores the held-out slice with THIS, exactly as the incumbent does, so the
        # growth gate's evidence stays what a batch solve extracts from the current units -- while the
        # retained model's beta (the live prediction) learns online. Measured 2026-09-06: an online
        # readout scored on the gate's slice read LOWER on every closed-gate seed (a recency-shaped
        # readout on a marginal-covering slice), which would let a closed stop weld itself shut.
        self._batch_beta = None
        # the LIVE instrument (specs/022 L1b, 2026-09-05): the retained model's next-category
        # prediction on the wake stream, scored from the PREVIOUS percept before this tick's
        # transition is buffered, beside its own live persistence floor. The per-percept plug point
        # for an online input-weight rule (learn(model, x, gate) -> |dW|, called right after the
        # buffering below) was measured with two candidates and DELETED on their null with its wire
        # (evidence/l1b-synaptic-online.md section 4, P3): a future rule re-adds it WITH its consumer.
        self._prev_cat = None
        self.live_n = 0
        self.live_correct = 0
        self.live_persist = 0
        self.buffer_cap = int(buffer_cap)
        self.seed = int(seed)
        self.device = device or ("cuda" if torch.cuda.is_available() else "cpu")
        self._growth_gate = growth_gate
        self._l_max = None if l_max is None else int(l_max)  # None -> NGSNN derives L <= N
        self._eps_tol, self._T = float(eps_tol), int(T)
        self._buf_x = []  # percept_{t-1}
        self._buf_y = []  # the brain's own category of percept_t
        #: GAP4 step 3b: C, the cumulative count of transitions appended to the buffer (the append
        #: in observe), so one number places every later boundary of the standing family. It is
        #: not len(buffer): the buffer is capped. Kept out of state(), so no telemetry key moves.
        #: restore_transitions sets it to C as read (GAP4 step 11: the last resync row's corrected
        #: count plus the pairs after its key). Read by the standing problem's slot (grower.py).
        #: P3 DISPOSITION: EXEMPT (owner: decision row D-712; date 2026-11-29),
        #: expires 2026-12-31 (decision row D-716; moved from 2026-12-13 by the owner, 2026-12-05), written on the live path at every append,
        #: read by tests only (P3 shape 4), until r11 section 12 step 5 (the standing family's
        #: opening rule in growth_loop.py) reads it. If that step does not read it, it is
        #: deleted, not parked.
        self.transitions_buffered = 0
        #: R2 P3 (2.10): the write-ahead percept-transition record. None = no record at all and a
        #: byte-identical engine; the persisting Brain attaches `(features, category) -> bool`.
        self.transition_sink = None
        #: GAP4: the admission slot, `(stage, n_added) -> bool`. _refit asks "pre" before the fit
        #: (n_added 0) and "post" after the fit and prune (the adopted new units). False refuses the
        #: refit: nothing grows, and a retained model is still measured. None = no slot, today's
        #: refit unchanged. Set after construction, like `transition_sink`.
        #: P3 DISPOSITION: EXEMPT (owner: decision row D-702; date 2026-11-29),
        #: expires 2026-12-31 (decision row D-716; moved from 2026-12-13 by the owner, 2026-12-05), test-reachable only until GAP4 O1O7 verdict
        #: BUILD ORDER step 5 (= r11 section 12 step 6, the grower.py admission body) binds it
        #: and plan step T2 binds a production setter; T2 retires it. If step 6 cannot
        #: show both the UNSOLVED and SOLVED arms, the slot is deleted, not parked.
        #: n_added is pinned by test for the first fit only; the inherited-unit pin is owed
        #: before step 5 or 6 reads it.
        self.admission = None
        #: ONE-GROWER T2 + T3 (growth/grower.py; record one-grower-t2t3-admission-1205.md r3): the
        #: grower's ledger (None = journal nothing; the persisting Brain binds a view over its owner
        #: store), each active row's unit id (aligned with W rows), the live journal {unit_id: row
        #: digest} guard 2 checks against, migrated pre-ledger ids, and the last admission's report.
        #: Only growth/grower.py writes _model / _unit_ids (static rule, unit_label_gate).
        self.unit_ledger = None
        self._unit_ids = []
        self._unit_labels = {}  # {unit_id: label record} for the admitted active units
        self._journal = {}
        self._legacy_ids = set()
        self._next_batch = 0
        self._next_uid = 0
        self.last_admission = None
        self.last_restore = (
            None  # rows restored, ledger units the lagging blob does not hold, legacy
        )
        #: a refused restart (guard 2 or a pre-ledger blob without the owner's migration go): growth
        #: stays CLOSED for this process and the reason is named here; no repair row is written
        self.growth_refused = None
        self.growth_restore_faults = 0
        # one-grower T5 (O-C, record one-grower-d1-standing-renewal-1205.md section 4): candidates are
        # drawn at sleep k and committed or pruned only by a LATER sleep, on transitions buffered after
        # their birth. A sleep begins at the first tick() after an observe(); `_sleep_n` numbers them
        # (never reused across restarts: the restore folds the ledger's `percept_sleep` markers).
        # `_appended` counts every admitted pair (hydration sets the journal's total, observe adds);
        # `_pending` maps a candidate's id to its birth sleep and its `birth_mark` (the `_appended` value
        # at birth; a legacy row without one takes the total at restore, grower-restart-state-DESIGN-1211.md
        # sec 9.2).
        self._awake = False
        self._percepts = 0  # landed percepts, every session (journal count at restore + live)
        self._sleep_n = 0
        self._appended = 0
        self._pending = {}
        self.last_commit = None
        # T5: callable(kept candidate ids) -> bool over the solved problems
        self.retention_probe = None
        self.refit_records = []  # GAP4 step 7/8 per-refit records (instrument; see _refit_record)
        self.slot_cause = None  # the slot's named reason for its last refusal, if it gave one
        self._commit_pruned = 0  # this refit's T5 commit prunes (for the per-refit record)
        self.floors_tick_refused = (
            None  # OD-9 (c): a saved floors tick that named no trajectory row
        )
        self.transition_refusals = {}  # the last hydration's refusal tally, by reason
        #: GAP4 step 11: what the boot fold read of C, for the standing problem's slot alone (kept
        #: out of state()): {"base", "found", "pairs", "refused", "key", "trailing", "total", "refused_events", "resync", "c_read"}; None = no fold ran
        self.transition_origin = None
        self.transition_write_refusals = 0  # observations refused because the sink did not land
        self._transitions_hydrated = False
        self._prev = None  # the last percept observed, paired with the NEXT category
        self._categories = set()  # every category the brain has shown this engine
        self.observed = 0  # wake percepts received (the stimulus count; ticks counts sleep)
        self.ticks = 0
        self._n_units = 0
        self._acc = 0.0  # no measurement until the first fit -- never a chance guess
        self._model = None  # the retained grown NG-SNN; None until the first successful refit
        self._pending_prediction = None
        #: [(tick, majority_acc, persistence_acc)] per refit, on the SAME held-out slice as the
        #: accuracy: what "predict the next category" scores by always answering the training
        #: majority, and by answering "the same as the last one". On a bursty real stream the
        #: persistence baseline is the honest floor -- an accuracy that does not clear it
        #: learned nothing the stream's own inertia did not already give away (P8 clause 4).
        #: Measurement, not substrate: never persisted.
        self.baselines = []
        # `decide`'s fallback counts for the LAST REFIT (never the last tick) -- see _record_decide
        self._abstentions = 0
        self._unanswerable = 0
        self._decide_tied = 0  # T4 (a): of the abstentions, fired rows whose scores all tied
        self._heldout_n = 0
        #: [(depth, layer, sign)] index-aligned with `self._model.W` rows -- every grown unit's
        #: cortical home. Maintained across BOTH growth (new units appended) and PRUNE (survivors
        #: reindexed by the model's `last_keep`), because a placement that stops tracking its unit
        #: is worse than no placement: it looks like structure and describes a different neuron.
        self._placement = []
        # one-grower T4 (record one-grower-t4-sign-1205.md): Dale signs bind the readout when True.
        # DORMANT BY DEFAULT since 2026-12-12 (FINDING T4-ORACLE, A+B): read from T4_SIGN_LIVE
        self._signed = bool(T4_SIGN_LIVE)
        self._zero_rows, self._sign_solve_s = 0, 0.0  # T4: the last adoption's all-zero rows, cost
        self.trajectory = []  # (tick, n_units, acc) per refit

    # ---- the percept stream (WAKE) and the sleep step ----------------------------------------
    # distinct-from: growth/growing_learner.py -- its observe() RECRUITS/refines prototypes
    #   and is the CATEGORY producer this consumes. distinct-from: basal_ganglia/
    #   learning_progress.py -- its observe() feeds error levels into |LP| EMAs.
    #   distinct-from: substrate/signal_calibrator.py, faculties/percept_surprise.py -- observe()
    #   there records a scalar distribution / an Oja residual. This one BUFFERS a (percept ->
    #   next own-category) transition for the sleep refit. All sites read.
    def predict_next(self):
        """Predict the pending category from the last percept, once per event."""
        model = self._model
        if self._prev is None or model is None or model.W is None or model.beta is None:
            return None
        cached = self._pending_prediction
        if cached is not None and cached[0] is model and cached[1] is self._prev:
            return cached[3]
        xp = torch.tensor([self._prev], dtype=torch.float32)
        rates = model._rates(xp, model.W, model.b)
        decision = int(model.decide(rates)[0])
        fallback = bool(model.last_abstentions_)
        self._pending_prediction = (model, self._prev, rates[0], decision, fallback)
        return decision

    def observe(self, features, category):
        """WAKE: one percept the brain just had, with the brain's own category of it. Records the
        transition (previous percept -> this category): the engine's task is to predict, from
        what the brain perceived a tick ago, what it will perceive next -- in the brain's own
        vocabulary. The first percept has no predecessor and is only remembered. Refuses a
        percept of a different width than the buffer holds (NGSNN would otherwise be fit on a
        ragged matrix), and a category that is not a non-negative int.

        The LIVE instrument (L1b, 2026-09-05) scores the retained model's prediction of this
        category from the PREVIOUS percept before the transition is buffered -- the percept it
        predicts from was seen by the model one tick earlier (unsupervised, no label leak, not
        unseen)."""
        cat = int(category)
        if cat < 0:
            raise ValueError(f"a category is a prototype id, never negative (got {cat})")
        feats = [float(v) for v in features]
        if self._buf_x and len(feats) != len(self._buf_x[0]):
            raise ValueError(
                f"percept width {len(feats)} != buffered width {len(self._buf_x[0])}; "
                "a widened percept needs a fresh engine"
            )
        if self.transition_sink is not None:
            # write-ahead (R2 2.10): the percept is a durable event BEFORE it is buffered. A write
            # that did not land refuses this observation whole and BREAKS the chain, exactly as
            # hydration breaks it at the gap the attempt leaves in `pseq`.
            try:
                written = bool(self.transition_sink(feats, cat))
            except Exception:
                written = False
            if not written:
                self.transition_write_refusals += 1
                self._prev = None
                self._pending_prediction = None
                raise RuntimeError("percept transition write refused; observation not buffered")
        # the next tick() begins a new sleep (T5). Only a LANDED percept wakes, and it is counted, so a
        # restart can tell from the journal whether one landed after the last sleep began
        # (grower-restart-state-DESIGN-1211.md sec 11: a refused or malformed observation wakes nothing)
        self._awake = True
        self._percepts += 1
        if self._prev is not None:
            self._buf_x.append(self._prev)
            self._buf_y.append(cat)
            self.transitions_buffered += 1
            self._appended += 1
            if len(self._buf_x) > self.buffer_cap:
                x0 = self._buf_x.pop(0)
                y0 = self._buf_y.pop(0)
                if self.full_history:
                    self._archive_evicted(x0, y0)
            # the LIVE instrument (scored before any learning on this tick)
            if (
                self._model is not None
                and self._model.W is not None
                and self._model.beta is not None
            ):
                m = self._model
                pred = self.predict_next()
                S = self._pending_prediction[2].unsqueeze(0)
                # P2, 2026-09-07 (the arc's own panel found this): this was a THIRD copy of the
                # decision rule -- `int((S @ m.beta).argmax(dim=1)[0])` -- and its comment claimed
                # "== m.predict(xp)", which was true until `predict` began routing through `decide`
                # and false the moment it did. On a tick where no grown unit fires it answered
                # column 0, a class the stream never emits as a target, and that answer went
                # straight into `live_correct`. The consolidation the fix commit CLAIMED (two
                # mechanisms into one) is only true with this line included; it is now.
                self.live_n += 1
                self.live_correct += int(pred == cat)
                self.live_persist += int(self._prev_cat == cat)
                if (
                    self.online_readout is not None and not self.fh_suspended
                ):  # L1c; frozen in suspend
                    self._readout_charge += self.online_readout.learn(m, S[0], cat)
        self._prev = feats
        self._pending_prediction = None
        self._prev_cat = cat
        self._categories.add(cat)
        self.observed += 1
        return cat

    def restore_transitions(self, events, *, n_units=None, current_session=None):
        """CONSTRUCTION ONLY (2.10): refill the transition buffer from the `percept` events of the
        ONE shared read pass. Touches `_buf_x`, `_buf_y`, `_categories`, `transitions_buffered`
        (set once here to C AS READ, GAP4 step 11: the last resync row's corrected count plus the
        pairs folded after its key, or the whole-history fold with no such row; then advanced by
        observe), `transition_origin`, and nothing the live chronology owns (`_prev`,
        `_prev_cat`, `observed`, `live_n`, `live_correct`). A second call, or a call on an engine
        that has already observed, is refused: a second redo would deposit the same pairs twice.
        Returns the pair count."""
        if self._transitions_hydrated or self.observed or self._buf_x:
            raise RuntimeError("transition hydration is construction-only and runs once")
        model = self._model
        width = int(model.d_in) if model is not None and model.d_in else None
        resync = None
        if self.unit_ledger is not None:  # bound before this pass (Brain._make_neuro)
            resync = next(
                (r for r in reversed(self.unit_ledger.rows()) if r.get("kind") == RESYNC_KIND), None
            )
        out = hydrate_transitions(
            events,
            width=width,
            n_units=n_units,
            buffer_cap=self.buffer_cap,
            current_session=current_session,
            after=None if resync is None else resync["key"],
        )
        self._buf_x, self._buf_y = out["x"], out["y"]
        base, since = (0 if resync is None else int(resync["corrected"])), out["since"]
        self.transition_origin = {
            "base": base,
            "found": since is not None,
            "pairs": 0 if since is None else since["pairs"],
            "refused": 0 if since is None else since["refused"],
            "key": out["key"],
            "trailing": out["trailing"],
            "total": out["total"],
            "refused_events": out["refused_events"],
            "resync": resync,  # the last resync row (what it already added is not added again)
        }
        # a key that is not in the journal counts nothing after it: never a count from the start
        self.transition_origin["c_read"] = base + self.transition_origin["pairs"]
        self.transitions_buffered = self.transition_origin["c_read"]
        # F1 (grower-restart-state-DESIGN-1211.md sec 8.2): `_appended` is the GLOBAL pair count,
        # the journal's every admitted pair; a legacy PENDING mark (no birth_mark) is that total
        self._appended = int(out["total"])
        # sec 11: awake iff a percept landed after the last sleep began (its marker's count); with no
        # marker yet, iff any landed (a ledger written before markers is read the same way, disclosed)
        self._percepts = sum(1 for ev in events if ev.get("kind") == "percept")
        if self.unit_ledger is not None:
            mark = next(
                (r for r in reversed(self.unit_ledger.rows()) if r.get("kind") == SLEEP_MARK_KIND),
                None,
            )
            seen = int(mark.get("percepts", self._percepts)) if mark is not None else 0
            self._awake = self._percepts > seen
        restored = self.last_restore if isinstance(self.last_restore, dict) else {}
        for u in restored.get("legacy_pending", ()):
            if u in self._pending:
                self._pending[u]["mark"] = self._appended
        self._categories = set(out["categories"])
        self.transition_refusals = out["refusals"]
        self._transitions_hydrated = True
        return len(self._buf_x)

    def tick(self):
        """SLEEP: one offline step; refit the NG-SNN on the buffered stream when due. Synthesizes
        nothing -- an engine that has been shown no percepts has nothing to grow on, and says so
        through an empty trajectory rather than a fabricated stimulus. Returns the sleep tick."""
        if self._awake and self.unit_ledger is not None and self.growth_refused is None:
            # restart state (grower-restart-state-DESIGN-1211.md sec 9.1): the new sleep is durable
            # BEFORE `_sleep_n` advances, so the fold restores it exactly; a refused write raises
            # here with nothing changed and the sleep is retried on the next tick. A CLOSED process
            # (growth_refused) writes nothing: no refit reads its sleeps, and a refused restart writes
            # no row of any kind
            self.unit_ledger.record_event(
                {
                    "kind": SLEEP_MARK_KIND,
                    "sleep_n": self._sleep_n + 1,
                    "tick": self.ticks + 1,
                    "percepts": self._percepts,
                }
            )
        self.ticks += 1
        if self._awake:  # the first sleep tick after a wake: a new sleep (T5, O-C)
            self._awake = False
            self._sleep_n += 1
        if self.full_history and not self.fh_suspended:  # r2 9.3: one bounded chunk per sleep tick
            self._fh_advance()
        if self.ticks % self.refit_every == 0:
            self._refit()
        return self.ticks

    # ---- neurogenesis / self-improvement -----------------------------------------------------
    # distinct-from: faculties/rose_language.py -- its majority-class CONTROL scores a competence
    #   head on language items. distinct-from: faculties/metacognitive_monitor.py, cortex/
    #   wholistic_loop.py -- held-out accuracy of a prototype/two-mode classifier on fresh
    #   samples. distinct-from: faculties/reasoning_curriculum.py -- the curriculum's nightly
    #   held-out accuracy. distinct-from: sleep/sleep_consolidation.py -- pattern-completion
    #   retention. None computes the persistence floor of a TEMPORAL category stream, which is
    #   the number this exists for; the majority floor is two lines and rides beside it so the
    #   two floors are read off the SAME slice as the accuracy. All sites read.
    @staticmethod
    def _heldout_baselines(y, tr_idx, va_idx):
        """(majority, persistence) accuracy on the held-out rows: the training rows' majority class
        answered every time, and each held-out row answered with the category of the row BEFORE it
        IN THE STREAM (its true predecessor, training row or held-out row alike; a first row with no
        predecessor is a MISS, never a gift). Pure bookkeeping on labels. Since L1a (2026-09-05) the
        held-out rows are scattered over the stream (marginal_holdout), so the predecessor is looked up
        by index, not assumed to be the last training row."""
        ys = y.tolist() if hasattr(y, "tolist") else list(y)
        te = [ys[i] for i in va_idx]
        if not te:
            return 0.0, 0.0
        tr = [ys[i] for i in tr_idx]
        # no training rows -> no majority to answer with (never peek at the held-out rows)
        maj = max(set(tr), key=tr.count) if tr else None
        majority = sum(1 for v in te if v == maj) / len(te)
        persistence = sum(1 for i in va_idx if i >= 1 and ys[i - 1] == ys[i]) / len(te)
        return majority, persistence

    # distinct-from: engine/autonomous_loop.py -- _context_pattern() ENCODES the percept this
    #   consumes. distinct-from: faculties/spiking_jepa.py -- a collapse measurement on a
    #   held-out batch. distinct-from: growth/growth_stop.py -- should_grow() is the VERDICT this
    #   refit consults. distinct-from: faculties/percept_surprise.py -- records an A/B attribution.
    #   distinct-from: readout/growable_readout.py -- re-seeds an optimizer. Phrase overlap
    #   on 'measure'/'held-out'/'fresh' only. All sites read.
    def _next_unit_id(self):
        """One past every unit id this engine issued and every id in its ledger (births and migrated
        legacy rows), so a percept id never collides with a taught unit on the same lake.
        ponytail: a full ledger scan per refit (the Ledger's own known-id check scans the same rows)."""
        hi = max(self._next_uid, max(self._journal, default=-1) + 1)
        if self.unit_ledger is not None:
            ids = [r["unit_id"] for r in self.unit_ledger.rows() if "unit_id" in r]
            hi = max(hi, max(ids, default=-1) + 1)
        return hi

    def _batch_cursor(self):
        """The next admission's batch id: advanced by EVERY admission (zero-birth refits too), and
        never below the ledger's next batch id (taught births share the ledger's batch ids)."""
        if self.unit_ledger is None:
            return self._next_batch
        return max(self._next_batch, self.unit_ledger.next_batch_id())

    def _refit(self):
        """`_refit_once`, abandoned cleanly when the yield check fires (grower-refit-estop-yield r1): two
        abortable halves (the commit's judging; fit + prune after the commit), each rolled back to its own
        start; every write and the tail (admission, label, admit, T4 deposit) run unarmed."""
        if self.abort_check is None:
            return self._refit_once()
        from snn_data_lake.growth.ng_snn import RefitAbandoned

        self._yield_snap = self._yield_state(None)
        try:
            return self._refit_once()
        except RefitAbandoned:
            self._yield_rollback(self._yield_snap)
            return None
        finally:
            if self._model is not None:
                self._model.yield_check = None
            self._yield_snap = None

    def _yield_state(self, slot_pre):
        """The in-memory refit fields a yield restores (`slot_pre`: the slot's state before its pre ask and
        the ledger row count then, or None before the ask)."""
        return {
            "baselines": len(self.baselines),
            "pruned": getattr(self, "_pruned", 0),
            "slot_cause": self.slot_cause,
            "commit_pruned": self._commit_pruned,
            "slot_pre": slot_pre,
        }

    def _slot_owner(self):
        """The standing slot behind `admission` (the only admission whose state a yield restores)."""
        from snn_data_lake.growth.grower import PerceptProblem

        owner = getattr(self.admission, "__self__", None)
        return owner if isinstance(owner, PerceptProblem) else None

    def _ledger_count(self):
        return 0 if self.unit_ledger is None else len(self.unit_ledger.rows())

    def _yield_rollback(self, snap):
        """Restore the running half's start. The slot's pre-ask state comes back only if the ask wrote no
        ledger row (a row it wrote is durable; the slot stays consistent with it, so the next pre writes no
        second one: design section 7, Q2')."""
        del self.baselines[snap["baselines"] :]
        self._pruned = snap["pruned"]
        self.slot_cause = snap["slot_cause"]
        self._commit_pruned = snap["commit_pruned"]
        pre = snap["slot_pre"]
        if pre is not None and self._ledger_count() == pre["rows"]:
            owner = self._slot_owner()
            if owner is not None:
                for k, v in pre["state"].items():
                    setattr(owner, k, v)
        self.refit_abandoned += 1
        print(f"[grower] refit abandoned: yield check true (tick {self.ticks})", flush=True)

    def _refit_once(self):
        """Grow a fresh NG-SNN on the buffer (percept_{t-1} -> category_t) and measure next-category
        prediction accuracy on a HELD-OUT recent slice (never used in the fit), beside the
        slice's own majority and persistence floors."""
        if self.growth_refused is not None:  # a refused restart closes growth (fails safe)
            return
        fh_cause = self._fh_gate() if self.full_history else None
        if fh_cause is not None:  # never solve without the whole archive (r1.1 section 2; r2 9.2)
            self._refit_record(fh_cause, n_tr=0, added=0, pruned=0, replaced=False)
            return
        n = len(self._buf_x)
        holdout = refit_holdout(n)
        # a prediction needs at least two categories to tell apart, and at least as many
        # training rows as there are categories to tell them apart WITH
        n_cat = len(set(self._buf_y))
        if holdout < REFIT_MIN_HOLDOUT or n_cat < 2 or (n - holdout) < n_cat:
            return
        x = torch.tensor(self._buf_x, dtype=torch.float32)
        y = torch.tensor(self._buf_y, dtype=torch.long)
        # L1a (2026-09-05): the measurement slice COVERS THE CATEGORY MARGINAL (recency-mixed), not the
        # most recent third -- growth/ng_snn.marginal_holdout, the ONE window this engine and NGSNN
        # share; the floors are computed against each held-out row's true stream predecessor.
        from snn_data_lake.growth.ng_snn import marginal_holdout

        tr_list, va_list = marginal_holdout(self._buf_y, holdout)
        if len(va_list) < REFIT_MIN_HOLDOUT or len(tr_list) < n_cat:
            return
        # The growth gate is read ONCE per refit, here, and both the T5 commit and the
        # measurement-only branch below act on that one reading (reviewers A+B on f83b6e39; the
        # commit does not change the trajectory the gate reads, so reading it first is safe).
        closed = (
            self._model is not None
            and self._growth_gate is not None
            and not self._growth_gate(self.trajectory)
        )
        # T5 (O-C, record section 4 item 5): earlier sleeps' candidates are judged BEFORE this refit,
        # whose fit and readout solve take in the same post-birth rows that judge them. While the
        # gate is CLOSED the commit is skipped (T047: a closed gate freezes units, measurement
        # continues): due candidates stay PENDING, and every row since their birth is still
        # post-birth when the gate reopens, so the verdict stays valid (D-1 record section 16)
        from snn_data_lake.growth.grower import _refuse, commit_percept

        self._commit_pruned = 0
        from snn_data_lake.growth.ng_snn import RefitAbandoned

        if self._yield_snap is not None and self._model is not None:  # half 1: the commit's judging
            self._model.yield_check = self.abort_check
        try:
            crep = None if closed else commit_percept(self)
            self._commit_pruned = 0 if crep is None else int(crep["pruned"])
        except RefitAbandoned:
            raise  # before the commit's first write (commit_percept disarms there): nothing to refuse
        except Exception as exc:  # a failed commit write closes growth (fails safe; reviewer A C1)
            _refuse(self, exc)
            return
        finally:
            if self._model is not None:
                self._model.yield_check = None
        if self._yield_snap is not None:  # half 2 starts after the commit: its own rollback point
            self._yield_snap = self._yield_state(None)
        x_tr, y_tr = x[tr_list], y[tr_list]
        x_te, y_te = x[va_list], y[va_list]
        self.baselines.append((self.ticks, *self._heldout_baselines(y, tr_list, va_list)))
        # T047: consult the growth gate. CLOSED -> measurement continues, growth does not:
        # score the RETAINED substrate on the fresh held-out slice and record the refit
        # row, because the gate re-opens on its own evidence (a new measured optimum, |LP|
        # motion) and that evidence IS this stream -- a gate that stopped the measurement
        # would weld itself shut. An engine that has never grown ignores a closed gate:
        # the criterion has no evidence about a substrate that does not exist.
        # GAP4 step 8 (r21 1.3, OPEN-1 (b) as ruled): the existing gate consult runs FIRST and unchanged;
        # the slot's pre-fit ask (the standing problem's predicate) is made at EVERY refit that gets here,
        # whatever the gate answered, so the flip count misses no refit; either refusal takes the ONE
        # measurement-only branch; a never-grown refusal returns with one floors row and no trajectory row.
        self.slot_cause = None
        if (
            self._yield_snap is not None and self._slot_owner() is not None
        ):  # the slot before its ask
            import copy

            state = {
                k: copy.deepcopy(v) for k, v in vars(self._slot_owner()).items() if k != "engine"
            }
            self._yield_snap["slot_pre"] = {"state": state, "rows": self._ledger_count()}
        refused = self.admission is not None and not self.admission("pre", 0)
        cause = (self.slot_cause or "slot") if refused else ("gate" if closed else None)
        if self._model is None:
            if refused:  # nothing grown, nothing to measure: the refusal grows nothing
                self._refit_record(cause, n_tr=len(tr_list), added=0, pruned=0, replaced=False)
                return
        elif refused or closed:
            self._row_for_kept_model(x_te, y_te, va_list)
            self._refit_record(cause, n_tr=len(tr_list), added=0, pruned=0, replaced=False)
            return
        # MEASURED ROUTING, not availability routing (P5a, 2026-08-05). `self.device` is
        # "cuda if a card exists" -- decided by `torch.cuda.is_available()` at construction, before
        # anything knows how big the work is. This refit's element count is not a guess: it is
        # exactly `x_tr.numel()` (rows in the buffer x the 64-wide multimodal feature), so it is
        # handed to `infra.device.select`, which routes on the crossover THIS machine measured
        # rather than on the card being plugged in.
        #
        # HONEST ABOUT TODAY'S EFFECT: with buffer_cap=1000 and 64 features the widest refit this
        # engine can ever run is 64,000 elements, and the crossover measured here is 262,144 -- so
        # `select` answers 'cpu', every time, and the visible change is that a refit which used to
        # run on the card now runs on the CPU. That is the correct answer at this width and NOT a
        # speed claim; what is bought is that the answer is measured and flips on its own when the
        # buffer or the feature width grows past the crossover.
        #
        # An engine explicitly pinned to CPU stays pinned -- `explicit` is `select`'s own override
        # slot, so the constructor's `device="cpu"` still wins and there is no second override path.
        # NGSNN moves seeded weights with `init_W.to(self.device)`, so a refit landing on a
        # different device from the retained model is safe rather than merely unlikely.
        pin = self.device if self.device == "cpu" else None
        dev = select("neurogenesis_refit", n=int(x_tr.numel()), explicit=pin)
        # PER-REFIT CANDIDATE SEED (record one-grower-t2t3-admission-1205.md section 10): seeding every
        # refit with self.seed replayed one candidate stream, so an adopted row could be drawn and win
        # again (identical units). The seed now advances with the admission's batch id, which the
        # ledger (or the growth blob's next_batch) carries across restarts.
        import zlib

        batch = self._batch_cursor()
        model = NGSNN(
            l_max=self._l_max,
            eps_tol=self._eps_tol,
            T=self._T,
            device=dev,
            seed=zlib.crc32(f"ngsnn-refit:{self.seed}:{batch}".encode()),
            gram_refit=self.gram_refit,
        )
        if self._yield_snap is not None:  # half 2: fit and prune are abortable
            model.yield_check = self.abort_check
        # GROW-ON-TOP (2026-07-30). Seed from the substrate this engine already earned, so a refit
        # EXTENDS it instead of replacing it. Until now `fit` always started from zero units, which is
        # why retaining and even persisting the model still did not make growth accumulate -- the
        # restored substrate was discarded by the next refit, roughly `refit_every` ticks after a
        # restart. This line is the one that makes "the brain keeps what it grew" true.
        prev = self._model
        seed_W = prev.W if (prev is not None and prev.W is not None) else None
        seed_b = prev.b if (prev is not None and prev.b is not None) else None
        if seed_W is not None and self._signed:  # T4: inherited rows keep their Dale signs in fit
            model.signs = [int(p[2]) for p in self._placement[: int(seed_W.shape[0])]]
        model.fit(x_tr, y_tr, init_W=seed_W, init_b=seed_b)
        # EARN-YOUR-PLACE PRUNE, on the same held-out discipline that admits a unit. Only meaningful
        # now that units are inherited: previously every refit began empty, so there was nothing old
        # to drop. Without it, seeding makes the substrate monotonically grow -- accumulation with no
        # way out is the unbounded-growth failure this project has hit three times, so the prune ships
        # WITH the growth rather than after it.
        # PLACEMENT AND IDENTITY now ride with ADMISSION (one-grower T3, growth/grower.py): the fit's
        # NEW survivors are labelled by `place_labeled` with the incumbent seed (roles=None gives
        # exactly the `place` draw this block used to make), gated, journaled and installed by
        # `admit_percept`, which also FOLLOWS THE SURVIVORS (placement and unit ids re-indexed by the
        # prune's mask). `fit(init_W=...)` keeps the inherited units as the LEADING rows, so the new
        # units are exactly the tail; NGSNN.n_seeded says how many were inherited (0 on a cold start).
        from snn_data_lake.growth.grower import admit_percept, label_percept

        pruned_before = getattr(self, "_pruned", 0)  # a refused post slot restores it too
        n_before = len(self._placement)
        n_after_fit = int(model.n_units)
        inherited = min(int(getattr(model, "n_seeded", 0)), n_before)
        # pending candidates (T5) are not this prune's to judge: it scores them on the rows that fit them
        protect = [i for i, u in enumerate(self._unit_ids[:inherited]) if u in self._pending]
        # r2 9.3: a filling unit cannot be pruned
        protect += [i for i, u in enumerate(self._unit_ids[:inherited]) if u in set(self._filling)]
        if self.full_history and prev is not None:  # decision 2: no archived answer may change
            protect = sorted(set(protect) | set(self._answer_protect(prev, inherited)))
        self._pruned = model.prune_unearned(x_tr, y_tr, protect=protect)
        model.yield_check = None  # the admission, label, admit and T4 deposit below run unarmed
        keep = getattr(model, "last_keep", None)
        survivors = list(keep) if keep is not None else list(range(n_after_fit))
        if self.admission is not None:
            n_added = sum(1 for i in survivors if i >= n_before)
            # n_added counts the fit's NEW survivors only (index >= n_before); an inherited unit the
            # prune drops is not subtracted. Pinned for the first fit only; a test with an inherited
            # unit pruned is owed before step 5 or 6 reads n_added.
            self.slot_cause = None
            if not self.admission("post", n_added):  # refused whole: the fit is not adopted
                self._pruned = pruned_before
                if self._model is not None:
                    self._row_for_kept_model(x_te, y_te, va_list)
                self._refit_record(
                    self.slot_cause or "slot", n_tr=len(tr_list), added=0, pruned=0, replaced=False
                )
                return
        labels, ticket, batch_id = label_percept(
            self,
            n_before=n_before,
            n_after_fit=n_after_fit,
            survivors=survivors,
            inherited=inherited,
        )
        admit_percept(
            self,
            model,
            labels,
            ticket,
            batch_id=batch_id,
            survivors=survivors,
            inherited=inherited,
            placed=list(self._placement),
        )
        if (
            self._signed
        ):  # T4 (design D C3): the DEPOSIT -- every row signed, readout re-solved, checked
            t0 = time.perf_counter()
            self._zero_rows = model.sign_resolve(x_tr, y_tr, [int(p[2]) for p in self._placement])
            self._sign_solve_s = time.perf_counter() - t0
        if self.full_history:
            self._fh_advance()  # a small archive fills the newborn units inside this refit
            self._full_history_solve(model, x_tr, y_tr)
        pred = model.predict(x_te)
        self._record_decide(model, len(va_list))
        acc = (pred == y_te.to(model.device)).float().mean().item()
        self._n_units = model.n_units
        self._acc = acc
        self.trajectory.append((self.ticks, model.n_units, acc))
        rep = self.last_admission or {}
        self._refit_record(
            None,
            n_tr=len(tr_list),
            added=int(rep.get("admitted", 0)),
            pruned=int(rep.get("retired", 0)),
            replaced=True,
        )
        # RETAIN the grown model (owner decision 2026-07-30, P0 amended to match). Until now this
        # method read n_units and acc off `model` and let it fall out of scope, so the substrate was
        # discarded at the end of EVERY refit -- not merely on restart -- and `grown_units` was a
        # counter describing something already collected. Persisting that number would have restored
        # an empty engine, which is why retention lands before the durable record type rather than
        # after it.
        #
        # The prior behaviour was not a bug in isolation: as a MEASUREMENT LOOP (does held-out
        # accuracy rise as units grow?) discarding the fit is coherent. Keeping it is what turns the
        # loop into growth that accumulates, and that is the capability being built.
        #
        # This holds one NGSNN and its tensors for the process lifetime, replaced each refit. It is
        # therefore a BOUNDED hold (one model, not a growing list) but a NEW resident cost, and the
        # per-refit replacement is what keeps it bounded. Do NOT accumulate models here: the
        # accumulation question belongs to the persistence layer, where it can be measured, and P1
        # forbids answering it with a magic cap. (one-grower T3: the model was INSTALLED above by
        # growth/grower.admit_percept, the one writer, before scoring.)
        self._batch_beta = model.beta.detach().clone() if model.beta is not None else None

    # distinct-from: faculties/jepa_world_model.py -- predictor bound on a latent model.
    #   distinct-from: growth/hodgkin_huxley.py -- a membrane model. distinct-from: brainstem/
    #   arm_config.py -- joint limits. distinct-from: growth/neuron_zoo.py -- neuron cell adapters.
    #   distinct-from: reservoir/recurrent_pool.py -- synapse table. This is the closed-gate branch
    #   of _refit moved verbatim so the refused-admission exits share it. All sites read.
    # ---- full_history (design row DELTA-REFIT-NO-FORGET r1.1) ---------------------------------------
    @staticmethod
    def _unit_crc(model, i):
        """CRC32 of one unit's frozen W row and b entry (float32 bytes): the archive's validity key."""
        w = model.W[i].detach().cpu().contiguous().numpy().tobytes()
        b = model.b[i : i + 1].detach().cpu().contiguous().numpy().tobytes()
        return zlib.crc32(w + b)

    # r2 (design row section 9; A+B rulings (a) filling then pending, (b) derived sidecar store)
    #: a stage chunk's time budget, checked between batches (A+B on the r2 build: 0.8 s, so the
    #: hold stays within 1 s plus one 1,024-pair batch; the batch is ~55 ms at 10^6 pairs)
    BIRTH_CHUNK_S = 0.8
    _STAGE_BATCH = 1024
    _CHECK_CHUNK = 65536  # store rows per chunk of the answer check

    @staticmethod
    def _pair_key(text, y):
        """The archive's alignment key for one pair: crc32 of its stored x text and its category."""
        return zlib.crc32(f"{text}|{int(y)}".encode("ascii"))

    def _arch_init(self):
        import numpy as np

        if self._arch is None:
            self._arch = {"G": np.zeros((0, 0)), "H": np.zeros((0, 0)), "u": np.zeros(0), "n": 0}
            self._arch.update(ids=[], crc=[], n=int(self._n_evicted))
        return self._arch

    def _rows(self, ids):
        at = {u: i for i, u in enumerate(self._unit_ids)}
        return [at[u] for u in ids]

    def _counts(self, model, rows, X):
        """uint8 spike counts of the units at `rows` on X: `_rates` with return_state, refused (never
        clipped) past 255. The units are rated as a SUBSET; the byte-reproduction red pins that a
        count / T equals the full model's `_rates` bit for bit."""
        import numpy as np

        if not rows:
            return np.zeros((int(X.shape[0]), 0), dtype=np.uint8)
        _, cnt, _ = model._rates(X, model.W[rows], model.b[rows], return_state=True)
        c = cnt.cpu().numpy()
        if c.size and c.max() > 255:
            raise CountStoreRefused(f"spike count {int(c.max())} does not fit uint8; never clipped")
        return c.astype(np.uint8)

    def _s(self, counts):
        """Counts to the rates `_rates` returns (float32 count / T), as float64 for the statistics."""
        return (torch.from_numpy(counts).float() / self._T).double().numpy()

    def _arch_sync(self):
        """Pruned units leave the statistics (their row and column of G, row of H, entry of u: exact,
        since G = S^T S) and the store. No journal pass."""
        import numpy as np

        a, live = self._arch, set(self._unit_ids)
        self._filling = [u for u in self._filling if u in live]
        if a is None or all(u in live for u in a["ids"]):
            return
        keep = [i for i, u in enumerate(a["ids"]) if u in live]
        gone = [u for u in a["ids"] if u not in live]
        a["G"], a["H"], a["u"] = a["G"][np.ix_(keep, keep)], a["H"][keep], a["u"][keep]
        a["ids"], a["crc"] = [a["ids"][i] for i in keep], [a["crc"][i] for i in keep]
        if self._store is not None:
            self._store.drop(gone)

    def _store_ready(self):
        """True once the count store is open and vouched for. A missing, mismatched or stale store
        (or a backfill) starts a REBUILD stage instead: one full pass, the old files removed first."""
        from pathlib import Path

        if self._store is not None:
            return True
        if self._stage is not None and self._stage["kind"] == "rebuild":
            return False
        root = Path(self.count_store_root)
        a = self._arch_init()
        why = "backfill" if self._need_rebuild else None
        if (
            why is None
            and not self._n_evicted
            and not a["ids"]
            and not (root / "meta.json").exists()
        ):
            self._store = CountStore.create(root, self._T)
            return True
        if why is None:
            st, why = CountStore.open(
                root, T=self._T, rows=self._n_evicted, units=dict(zip(a["ids"], a["crc"]))
            )
            if st is not None:
                self._store = st
                return True
        self._need_rebuild = False
        self.store_rebuilds.append(why)
        self._start_stage("rebuild")
        return False

    def _fh_gate(self):
        """None when a full-history refit may run, else its refusal cause (recorded, never raised)."""
        if self.fh_suspended:  # switch-off r0: read-only, nothing that could change an answer
            return "fh_suspended"
        if self.archive_refused is not None:
            return "archive_refused"
        if self.count_store_root is None:
            return "count_store"
        if self._n_evicted and self.archive_reader is None:
            return "archive_reader"
        if self._catchup_to is not None and not self._catchup_open():
            return "archive_catchup"  # resume: pairs evicted while suspended are not folded yet
        try:
            if not self._store_ready():
                return "count_store_rebuild"
        except CountStoreRefused as exc:
            self.archive_refused = str(exc)
            return "count_store_width"
        self._arch_sync()
        a, m = self._arch, self._model
        if a["ids"] and any(
            self._unit_crc(m, r) != c for r, c in zip(self._rows(a["ids"]), a["crc"], strict=True)
        ):
            self.arch_stale += 1  # a filled unit's W or b moved: never solved on, rebuilt
            self._store = None
            self.store_rebuilds.append("stale")
            try:
                self._start_stage("rebuild")
            except CountStoreRefused as exc:
                self.archive_refused = str(exc)
            return "archive_stale"
        return None

    def _begin_filling(self, uid):
        """r2 9.3 (ruling (a)): a born unit is FILLING until its column covers every archived pair;
        only then does it become a T5 pending candidate. It is in no solve and never pruned."""
        self._filling.append(int(uid))
        self._filling_since[int(uid)] = int(self._sleep_n)
        self._pending.pop(int(uid), None)

    #: owed scale row (A+B, 2026-12-11): a stage that would take the store past this share of the
    #: home disk's free space refuses LOUDLY (growth on full history closes, recorded); nothing is
    #: ever evicted to make room, since dropping counts is forgetting. Pinned before data.
    STORE_MAX_FREE_SHARE = 0.25

    def _disk_guard(self, n_units):
        import shutil
        from pathlib import Path

        Path(self.count_store_root).mkdir(parents=True, exist_ok=True)
        need = (self._n_evicted + 1) * max(1, n_units)
        free = shutil.disk_usage(self.count_store_root).free
        if need > self.STORE_MAX_FREE_SHARE * free:
            raise CountStoreRefused(
                f"count store: {n_units} columns of {self._n_evicted} pairs ({need} bytes) would pass "
                f"{self.STORE_MAX_FREE_SHARE:.0%} of the {free} free bytes; births refused, nothing "
                "evicted (the owed scale row reopens)"
            )

    def _start_stage(self, kind):
        import numpy as np

        if kind == "rebuild":
            self._disk_guard(len(self._unit_ids))
            self._store = None
            store = CountStore.create(self.count_store_root, self._T)  # never patched
            targets, old = list(self._unit_ids), []
        else:
            refused = set(self.births_refused)
            store, old = self._store, list(self._arch_init()["ids"])
            targets = [u for u in self._filling if u not in refused]
        for u in targets:
            (store.root / f"u{u}.part").unlink(missing_ok=True)
        L0, L1 = len(old), len(targets)
        self._stage = {
            "kind": kind,
            "store": store,
            "targets": targets,
            "old": old,
            "prior_filling": set(self._filling),
            "it": None,
            "i": 0,
            "G_on": np.zeros((L0, L1)),
            "G_nn": np.zeros((L1, L1)),
            "H": np.zeros((L1, 0)),
            "u": np.zeros(L1),
        }

    def _fh_advance(self):
        """One bounded stage chunk (starting a birth stage for waiting filling units first). A
        refusal is recorded and closes full-history growth; it never raises out of a tick."""
        for u in self._filling:  # no unit is both filling and pending
            self._pending.pop(u, None)
        if self.archive_refused is not None or self.count_store_root is None:
            return
        try:
            if self._catchup_to is not None and self.archive_reader is not None:
                if not self._catchup_open():
                    self._catchup_step()
                    return
            if self._store is None and self._stage is None:
                self._store_ready()
            waiting = [u for u in self._filling if u not in set(self.births_refused)]
            if self._stage is None and waiting and self._store is not None:
                try:
                    self._disk_guard(len(waiting))
                except CountStoreRefused as exc:  # refused LOUDLY; the rest of growth goes on
                    self.births_refused += waiting
                    self.birth_refusal = str(exc)
                    import sys

                    print(f"[full_history] births refused: {waiting}: {exc}", file=sys.stderr)
                else:
                    self._start_stage("birth")
            if self._stage is not None and (self.archive_reader is not None or not self._n_evicted):
                self._stage_step()
        except (ArchiveReadRefused, CountStoreRefused) as exc:
            self.archive_refused = str(exc)
            self._stage = None

    def _stage_step(self):
        """One chunk of the running stage, holding the lock at most BIRTH_CHUNK_S plus one batch: read
        pairs from the journal (resuming), count the target units on them, fold the cross statistics
        against the filled units' stored counts, write the targets' columns. Commits at the frontier
        (the current number of evicted pairs); restarts if the journal ends short of it."""
        import gc

        import numpy as np

        st, t0 = self._stage, time.perf_counter()
        deadline = t0 + self.BIRTH_CHUNK_S
        m, store = self._model, st["store"]
        rows_t = self._rows(st["targets"])
        xs, ys, ks = [], [], []
        sp = dict.fromkeys(("read", "lif", "fold", "store", "commit", "gc", "batch_max"), 0.0)
        gc_t, bstart = [], {}

        def on_gc(phase, _info):
            gc_t.append(time.perf_counter()) if phase == "start" else None
            if phase == "stop" and gc_t:
                sp["gc"] += time.perf_counter() - gc_t.pop()

        def done():
            gc.callbacks.remove(on_gc)
            sp["hold"] = time.perf_counter() - t0
            self.stage_holds.append(sp["hold"])
            self.stage_splits.append(sp)

        gc.callbacks.append(on_gc)
        if st["it"] is None and self._n_evicted:
            st["it"] = iter(self.archive_reader())
            self.arch_rereads += 1  # a journal pass starts (only stages read the journal)

        def process():
            tb = time.perf_counter()
            i0, i1 = st["i"], st["i"] + len(xs)
            X = torch.from_numpy(np.stack(xs)).float()
            C = self._counts(m, rows_t, X)
            tl = time.perf_counter()
            sp["lif"] += tl - tb
            keys = np.asarray(ks, dtype="<u4")
            if st["kind"] == "birth":
                store.flush()
                if not np.array_equal(store.keys(i0, i1), keys):
                    raise LookupError("keys")
                live = [u for u in st["old"] if u in set(self._arch["ids"])]
                Co = store.counts(live, i0, i1)
            else:
                for k in keys:
                    store.append(int(k), ())
            tf = time.perf_counter()
            sp["store"] += tf - tl
            if st["kind"] == "birth":
                at = {u: j for j, u in enumerate(st["old"])}
                st["G_on"][[at[u] for u in live]] += self._s(Co).T @ self._s(C)
            S_n = self._s(C)
            st["G_nn"] += S_n.T @ S_n
            yv = np.asarray(ys)
            if yv.max() >= st["H"].shape[1]:
                st["H"] = np.pad(st["H"], ((0, 0), (0, int(yv.max()) + 1 - st["H"].shape[1])))
            for c in set(ys):
                st["H"][:, c] += S_n[yv == c].sum(axis=0)
            st["u"] += S_n.sum(axis=0)
            tw = time.perf_counter()
            sp["fold"] += tw - tf
            for j, u in enumerate(st["targets"]):
                store.write_part(u, np.ascontiguousarray(C[:, j]).tobytes())
            st["i"] = i1
            xs.clear(), ys.clear(), ks.clear()
            te = time.perf_counter()
            sp["store"] += te - tw
            # a batch = reading its pairs + this processing: the most a chunk can run past its budget
            sp["batch_max"] = max(sp["batch_max"], te - bstart.get("t", tb))
            bstart.clear()

        try:
            while st["i"] + len(xs) < self._n_evicted:
                tr = time.perf_counter()
                item = next(st["it"], StopIteration)
                sp["read"] += time.perf_counter() - tr
                if item is StopIteration:  # the journal ended short of the frontier: start again
                    self.stage_restarts += 1
                    self._start_stage(st["kind"] if st["kind"] == "rebuild" else "birth")
                    done()
                    return
                if item is None:  # the reader advanced ~1,024 events (pass 1 or refusals)
                    if time.perf_counter() >= deadline:
                        break
                    continue
                text, c = item
                tr = time.perf_counter()
                bstart.setdefault("t", tr)
                try:
                    raw = base64.b64decode(text.encode("ascii"), validate=True)
                except (ValueError, AttributeError):
                    raw = b""
                if not raw or len(raw) % 8:
                    raise ArchiveReadRefused("archive read: a stored percept is not whole float64s")
                xs.append(np.frombuffer(raw, dtype="<f8"))
                ys.append(int(c))
                ks.append(self._pair_key(text, c))
                sp["read"] += time.perf_counter() - tr
                if len(xs) == self._STAGE_BATCH:
                    process()
                    if time.perf_counter() >= deadline:  # the lock bound: one batch past it at most
                        break
            if xs:
                process()
        except (
            LookupError
        ):  # the store's rows do not align with the journal: rebuilt, never patched
            self.store_rebuilds.append("keys")
            self._start_stage("rebuild")
            done()
            return
        except BaseException:
            done()
            raise
        if st["i"] == self._n_evicted:
            tc = time.perf_counter()
            self._stage_commit()
            sp["commit"] = time.perf_counter() - tc
        done()

    def _stage_commit(self):
        import numpy as np

        st, m = self._stage, self._model
        store, targets = st["store"], st["targets"]
        crc_t = [self._unit_crc(m, r) for r in self._rows(targets)]
        store.commit_parts(list(zip(targets, crc_t, strict=True)))
        if st["kind"] == "rebuild":
            self._arch = {"G": st["G_nn"], "H": st["H"], "u": st["u"], "n": st["i"]}
            self._arch.update(ids=list(targets), crc=crc_t)
            self._store = store
        else:
            a = self._arch
            at = {u: j for j, u in enumerate(st["old"])}
            G_on = st["G_on"][[at[u] for u in a["ids"]]]
            n_out = max(a["H"].shape[1], st["H"].shape[1])
            H0 = np.pad(a["H"], ((0, 0), (0, n_out - a["H"].shape[1])))
            H1 = np.pad(st["H"], ((0, 0), (0, n_out - st["H"].shape[1])))
            a["G"] = np.block([[a["G"], G_on], [G_on.T, st["G_nn"]]])
            a["H"], a["u"] = np.vstack([H0, H1]), np.concatenate([a["u"], st["u"]])
            a["ids"], a["crc"] = a["ids"] + targets, a["crc"] + crc_t
        self._filling = [u for u in self._filling if u not in set(targets)]
        newly = (
            targets if st["kind"] == "birth" else [u for u in targets if u in st["prior_filling"]]
        )
        for u in newly:  # ruling (a): filling, THEN pending (judged on rows after it is filled)
            self._pending[u] = {"sleep": int(self._sleep_n), "mark": int(self._appended)}
        self._stage = None

    def _archive_evicted(self, x, y):
        """Fold one evicted pair into the statistics of the filled units and append its counts to the
        store. While a rebuild runs, the rebuild covers it. Suspended: nothing is counted (the journal
        keeps the pair; resume folds it)."""
        if self.fh_suspended:
            return
        if self._catchup_to is not None and not self._in_catchup:
            self._catchup_to += 1  # a live eviction during a catch-up: journaled, folded in order
            return
        if self._store is None and self._stage is None and self.count_store_root is not None:
            try:
                self._store_ready()  # opened before this pair counts, so the row check is exact
            except CountStoreRefused as exc:
                self.archive_refused = str(exc)
        self._n_evicted += 1
        if self._store is None or self.archive_refused is not None:
            return
        self._arch_sync()
        a, m = self._arch_init(), self._model
        if self._store.unit_ids != a["ids"]:
            raise RuntimeError("count store: units out of step with the statistics")
        text = pack_percept(x)
        c = (
            self._counts(m, self._rows(a["ids"]), torch.tensor([x], dtype=torch.float32))[0]
            if a["ids"]
            else ()
        )
        self._store.append(self._pair_key(text, y), c)
        a["n"] += 1
        if not a["ids"]:
            return
        import numpy as np

        s = self._s(np.asarray(c)[None, :])[0]
        if y >= a["H"].shape[1]:
            a["H"] = np.pad(a["H"], ((0, 0), (0, y + 1 - a["H"].shape[1])))
        a["G"] += np.outer(s, s)
        a["H"][:, y] += s
        a["u"] += s

    def _answer_protect(self, prev, inherited):
        """Inherited FILLED unit rows whose removal would change any archived pair's predicted class
        (the `decide` rule: argmax of S @ beta), read from the count store in chunks, never from the
        journal (r2 9.2; the never-forget backstop runs on every refit). Filling rows carry beta 0,
        and a filling unit is never pruned. Side-effect free."""
        if not self._n_evicted or prev.beta is None:
            return []
        self._arch_sync()
        a, st = self._arch, self._store
        st.flush()
        rows = self._rows(a["ids"])
        beta = prev.beta[rows].float()
        cand = [k for k, r in enumerate(rows) if r < inherited]
        out = set()
        for i0 in range(0, st.rows, self._CHECK_CHUNK):
            C = st.counts(a["ids"], i0, min(st.rows, i0 + self._CHECK_CHUNK))
            S = torch.from_numpy(C).float() / self._T
            scores = S @ beta
            live = S.abs().sum(dim=1) != 0
            base = scores.argmax(dim=1)[live]
            for k in cand:
                if k in out:
                    continue
                col = S[:, k : k + 1]
                if not bool(col.any()):
                    continue  # silent on these archived pairs: cannot change their answers
                alt = (scores - col * beta[k : k + 1]).argmax(dim=1)[live]
                if bool((alt != base).any()):
                    out.add(k)
        return sorted(rows[k] for k in out)

    def _full_history_solve(self, model, x_tr, y_tr):
        """beta over (every evicted pair + the window's training rows) from the float64 statistics of
        the FILLED units; filling rows get 0 (in no solve). No journal pass, ever."""
        import numpy as np

        from snn_data_lake.growth.ng_snn import (
            bounded_solve_gram,
            check_signed_rows,
            project_to_signs,
        )

        self._arch_sync()
        a = self._arch_init()
        L = int(model.W.shape[0])
        if len(self._unit_ids) != L:
            raise RuntimeError("full_history: unit ids do not match the model's rows")
        rows = self._rows(a["ids"])
        if any(self._unit_crc(model, r) != c for r, c in zip(rows, a["crc"], strict=True)):
            raise RuntimeError("full_history: a filled unit's W or b moved inside a refit")
        S_tr = self._s(self._counts(model, rows, x_tr.float()))
        yt = [int(v) for v in y_tr.tolist()]
        m_tot = max(a["H"].shape[1], int(model.beta.shape[1]), max(yt) + 1)
        beta = torch.zeros(L, m_tot)
        if rows:
            Ht = np.zeros((len(rows), m_tot))
            Ht[:, : a["H"].shape[1]] = a["H"]
            for c in set(yt):
                Ht[:, c] += S_tr[np.array(yt) == c].sum(axis=0)
            Gt = a["G"] + S_tr.T @ S_tr
            mu = (a["u"] + S_tr.sum(axis=0)) / (a["n"] + len(yt))
            gamma = model.c1 * np.exp(-model.k * mu) + model.c0
            signs = list(model.signs) if (self._signed and model.signs is not None) else None
            sub = None if signs is None else [signs[r] for r in rows]
            beta[rows] = torch.tensor(bounded_solve_gram(Gt, Ht, gamma, sub), dtype=torch.float32)
            if signs is not None:
                beta = project_to_signs(beta, signs)
                check_signed_rows(beta, signs)
        model.beta = beta.to(model.device)
        model.m = m_tot

    def backfill_archive(self, n_evicted):
        """Switch-on (design r1.1 section 7): the lake holds `n_evicted` pairs older than the buffer;
        a rebuild stage reads them all (one pass) into the statistics and the store."""
        if not self.full_history:
            raise ValueError("backfill_archive needs full_history=True")
        self._n_evicted, self._store, self._need_rebuild = int(n_evicted), None, True

    def reconcile_archive(self, total):
        """Boot, after hydration (the Brain's live wiring): the journal holds `total` admitted pairs and
        the buffer the last of them, so `total - len(buffer)` lie before it. More than the blob
        counts (pairs evicted while suspended, or after the last save): a CATCH-UP folds only those
        pairs, if the store vouches for the rows it has; otherwise, or when the blob counts MORE
        than the journal, a rebuild stage backfills everything. Suspended: nothing moves (the
        journal keeps every pair; resume reads it). Returns the journal's count."""
        evicted = int(total) - len(self._buf_x)
        if self.fh_suspended:
            return evicted
        if evicted > self._n_evicted:
            self._catchup_to = evicted
        elif evicted < self._n_evicted:
            self.backfill_archive(evicted)
        return evicted

    def _catchup_open(self):
        """True when no catch-up is pending (or it fell back to a full backfill); False while one runs
        on an open store that vouches for exactly the rows the blob counts."""
        if self._catchup_to is None:
            return True
        if self._store is None:
            from pathlib import Path

            a = self._arch_init()
            st, _why = CountStore.open(
                Path(self.count_store_root),
                T=self._T,
                rows=self._n_evicted,
                units=dict(zip(a["ids"], a["crc"])),
            )
            if st is None:  # the store cannot vouch for the saved rows: one full pass covers all
                self.backfill_archive(self._catchup_to)
                self._catchup_to = self._catchup = None
                return True
            self._store = st
        return False

    def _catchup_step(self):
        """One bounded chunk of the catch-up: skip the archived pairs (read only), then fold each pair
        evicted while suspended exactly as an eviction folds it (`_archive_evicted`, pair by pair, so
        the statistics equal a twin that never suspended). Cost: LIF + fold + store O(pairs evicted
        while suspended); the journal read to reach them is one pass."""
        import time

        t0 = time.perf_counter()
        deadline = t0 + self.BIRTH_CHUNK_S
        st = self._catchup
        if st is None:
            st = self._catchup = {"it": iter(self.archive_reader()), "i": 0}
        try:
            while self._n_evicted < self._catchup_to:
                item = next(st["it"], StopIteration)
                if (
                    item is StopIteration
                ):  # never guessed: the journal is shorter than its own count
                    raise ArchiveReadRefused("catch-up: the journal ended before its boot count")
                if item is None:
                    if time.perf_counter() >= deadline:
                        break
                    continue
                if st["i"] < self._n_evicted:
                    st["i"] += 1
                    continue
                text, c = item
                x = unpack_percept(text)
                if x is None:
                    raise ArchiveReadRefused("catch-up: a stored percept is not whole float64s")
                self._in_catchup = True
                try:
                    self._archive_evicted(x, int(c))
                finally:
                    self._in_catchup = False
                st["i"] += 1
                if time.perf_counter() >= deadline:
                    break
        finally:
            self.stage_holds.append(time.perf_counter() - t0)
        if self._n_evicted >= self._catchup_to:
            self._catchup_to = self._catchup = None

    def _refit_record(self, cause, *, n_tr, added, pruned, replaced):
        """GAP4 step 7's per-refit record (r21 1.4 and r7, built with step 8): units added and units
        pruned (both branches; 0 and 0 on the measurement-only branch), the refusal cause (None, "gate",
        or the slot's: "predicate", "unmatched", "budget", "label"), whether a retained model was
        present, whether the substrate was replaced, the recorded n_tr and the units held after it.
        An instrument (P3 benchmark harness): read by the flip-rate report, never by a rule."""
        self.refit_records.append(
            {
                "tick": int(self.ticks),
                "added": int(added),
                "pruned": int(pruned) + int(self._commit_pruned),  # the T5 commit's prunes too
                "cause": cause,
                "retained": self._model is not None,
                "replaced": bool(replaced),
                "n_tr": int(n_tr),
                "n": len(self._buf_x),  # the recorded n (r21 3.3: the starvation check reads it)
                "held": 0 if self._model is None else int(self._model.W.shape[0]),
                # reviewer A (3): how long candidates wait, in sleeps (a closed gate is one cause);
                # the field the OD-1 per-turnover trace reads once it is built
                # T4 (reviewers A+B): adopted rows all-zero after the signed re-solve, and its cost
                "zero_rows": int(self._zero_rows) if replaced else 0,
                "sign_solve_s": float(self._sign_solve_s) if replaced else 0.0,
                "pending": len(self._pending),
                "pending_max_age": max(
                    (int(self._sleep_n) - int(p["sleep"]) for p in self._pending.values()),
                    default=0,
                ),
            }
        )
        if self.full_history:  # report only (A): units stuck filling, read by no rule
            self.refit_records[-1].update(
                filling=len(self._filling),
                filling_max_age=max(
                    (
                        int(self._sleep_n) - self._filling_since.get(u, int(self._sleep_n))
                        for u in self._filling
                    ),
                    default=0,
                ),
                births_refused=len(self.births_refused),
            )

    def _row_for_kept_model(self, x_te, y_te, va_list):
        m = self._model
        beta_inst = self._batch_beta if self._batch_beta is not None else m.beta
        if int(beta_inst.shape[0]) != int(
            m.W.shape[0]
        ):  # never under a closed gate or a refused slot; guarded
            beta_inst = m.beta
        S_te = m._rates(x_te.to(m.device).float(), m.W, m.b)
        # P2, 2026-09-07: this branch used to carry its OWN inline argmax -- a second copy of
        # the decision rule that `NGSNN.predict` also implements. Both answered column 0 on a
        # row where no unit fired, a class the stream never emits as a target. `NGSNN.decide`
        # is now the ONE rule and both callers use it (record:
        # specs/022-unified-brain-arc/evidence/scoring-path-abstention.md).
        pred = m.decide(S_te, beta_inst)
        self._record_decide(m, len(va_list))
        acc = (pred == y_te.to(m.device)).float().mean().item()
        self._n_units = m.n_units
        self._acc = acc
        self.trajectory.append((self.ticks, m.n_units, acc))

    # ---- read-only state ---------------------------------------------------------------------
    # REUSE, not a second mechanism: both accessors return what `growth/placement.place` produced
    # and this engine maintains. The assignment rule lives there and is imported, never reimplemented.
    #
    # distinct-from: engine/autonomous_loop.py and engine/brain.py -- their "grown units" are the
    #   arm's PROTOTYPE recruits (context->action, a Q-table over them), a different growth mechanism
    #   entirely; these are NG-SNN hidden units. Worth naming: the phrase means two things in this
    #   tree. distinct-from: infra/brain_geometry.py -- places this package's MODULES in 3D.
    #   distinct-from: substrate/home.py -- drops superseded lake records. All sites read.
    @property
    def placement(self):
        """Per-unit (depth, layer, sign), aligned with the substrate rows it describes.

        Empty until a refit grows something. `main()` asserts its length equals `grown_units`: a
        list that drifts out of step with the weights is the failure this tracking prevents, and it
        is invisible from either side alone.
        """
        return list(self._placement)

    def layer_census(self):
        """Counts per cortical layer over what has been grown."""
        out = {}
        for _d, layer, _s in self._placement:
            out[layer] = out.get(layer, 0) + 1
        return out

    @property
    def goal(self):
        return "self-improvement"

    @property
    def grown_units(self):
        return self._n_units

    @property
    def grown_model(self):
        """The retained grown NG-SNN, or None before the first successful refit.

        Exposed as the handle the persistence layer will serialise. Read-only on purpose: a caller
        that could REPLACE the model could restore a substrate the accuracy figure beside it never
        measured, which is the shape of fake capability P0's honesty guard forbids. Writing it back is
        the persistence layer's job, and it must carry the fit's accuracy with it."""
        return self._model

    # ---- durable growth state (P0 scaffolding, step 2) ----------------------------------------
    #
    # WHAT IS ACTUALLY GROWN, and it is only three tensors: NGSNN grows `W` (L, d_in) hidden input
    # weights, `b` (L,) biases and `beta` (L, m) analytical output weights, with `d_in`/`m` needed to
    # interpret them (`growth/ng_snn.py:90-94`). Everything else on that object is construction
    # config or an RNG. So this serialises the substrate, NOT the engine.
    #
    # The ACCURACY TRAVELS WITH THE WEIGHTS, deliberately. A restored model carrying an accuracy
    # measured on a different fit is a fake capability in P0's exact sense -- the number would describe
    # a substrate that is no longer there. Storing them together makes that pairing structural rather
    # than a convention someone has to remember.
    #
    # numpy .npz is the container: self-describing, tolerant of a missing key, and already how this
    # repo stores weights (models/*.npz). The bytes are opaque to the lake, which only needs a tag and
    # a length -- so this stays decoupled from binlog framing and can be carried by the lake's
    # growth records (since specs/022 T010-ii, home.save_growth decomposes the npz into a
    # `_T_GROWTH_DELTA` chain; the opaque-blob contract at THIS boundary is unchanged) without
    # either side knowing the other's format.
    GROWTH_FORMAT = "ngsnn.growth.v1"

    # distinct-from: hjepa_arm_torch.py -- coarse-transition windows, unrelated. Site read.
    # distinct-from: hjepa_torch.py -- same family, unrelated. Site read.
    # distinct-from: method_dormancy_gate.py -- self-check line filter. Site read.
    # distinct-from: replay_gate.py -- snapshot-resume proof; the matcher fired on the
    #   word trajectory over a two-line slice helper. Site read.
    @staticmethod
    def _traj_tail(trajectory):
        """The persisted-trajectory tail: the growth gate's own evidence window sizes it
        (the gate is the one consumer of restored rows; imported, not re-picked)."""
        from snn_data_lake.growth.growth_stop import _WINDOW

        return trajectory[-_WINDOW:]

    def growth_state_bytes(self):
        """The retained substrate as an opaque blob, or None when there is nothing grown to save.

        Returns None rather than an empty blob on purpose: a caller must not be able to persist
        "no substrate" as though it were substrate."""
        if self._model is None:
            return None
        if self.growth_refused is not None:
            # reviewer A F1 on T5: a closed grower writes no new record. A refused restore or a commit
            # that failed after some rows holds a model the ledger no longer matches; saving it would put
            # those rows under a watermark past their retirements and brick every later restart. The last
            # good record stays, and the rows after its watermark are honoured at the next restart.
            return None
        import io

        import numpy as np

        m = self._model
        if m.W is None or m.b is None or m.beta is None:
            return None  # constructed but never fit -- not substrate
        # PLACEMENT rides with the substrate. Added as OPTIONAL arrays rather than by bumping
        # GROWTH_FORMAT: `restore_growth_state` refuses on a tag mismatch, so a bump would discard
        # every _T_GROWTH record already in the lake -- 73,490 of them, 508 MB, at the last census.
        # Old blobs therefore still restore (placement is DERIVED on the way in), and an older build
        # reading a new blob simply ignores arrays it does not name. Additive both directions.
        from snn_data_lake.growth.placement import LAYER_NAMES

        placed = self._placement[: int(self._n_units)]
        # one-grower T3: each row's unit id, OPTIONAL (same additive contract). Every blob an admitted
        # engine writes carries it, which is how a restart tells pre-ledger growth apart; a model
        # installed outside the admission (a test poking _model) has no ids and writes none.
        ids = self._unit_ids if len(self._unit_ids) == int(m.W.shape[0]) else None
        extra = {} if ids is None else {"unit_ids": np.array(ids, dtype=np.int64)}
        # one-grower T2 (record r4 section 9): the ledger row count this save covers (the WATERMARK a
        # restart checks exactly up to), and the next batch id (the refit seed's durable cursor)
        if self.unit_ledger is not None:
            extra["ledger_watermark"] = np.array(len(self.unit_ledger.rows()), dtype=np.int64)
        extra["next_batch"] = np.array(int(self._next_batch), dtype=np.int64)
        # T4: the blob's format (4 = written by T4 or later; absent = pre-T4), and whether this beta
        # was solved under its signs. A format-4 blob without beta_signed on a signed engine is refused
        extra["blob_format"] = np.array(4, dtype=np.int64)
        if getattr(m, "signs", None) is not None:
            extra["beta_signed"] = np.array(1, dtype=np.int64)
        if (
            self.full_history
        ):  # design r1.1: the archive is grower state (P4b), only when the flag is on
            if self._store is not None:  # the store's rows must vouch for the count this save
                self._store.flush()  # records (found by the real-Brain chain red, 2026-12-11)
            extra["arch_n_evicted"] = np.array(int(self._n_evicted), dtype=np.int64)
            # r2: a save during a rebuild (or before a backfill's) cannot vouch for the store
            rebuilding = self._need_rebuild or (
                self._stage is not None and self._stage["kind"] == "rebuild"
            )
            extra["arch_dirty"] = np.array(int(rebuilding), dtype=np.int64)
            extra["arch_filling"] = np.array(self._filling, dtype=np.int64)
            if self.fh_suspended:  # the first suspended boot's time; dropped at resume
                self.fh_suspended_since = self.fh_suspended_since or time.time()
                extra["arch_suspended_since"] = np.array(self.fh_suspended_since, dtype=np.float64)
            if self._arch is not None:
                a = self._arch
                extra["arch_G"], extra["arch_H"], extra["arch_u"] = a["G"], a["H"], a["u"]
                extra["arch_n"] = np.array(int(a["n"]), dtype=np.int64)
                extra["arch_ids"] = np.array(a["ids"], dtype=np.int64)
                extra["arch_crc"] = np.array(a["crc"], dtype=np.int64)
        # OD-9 (d), reviewer B low note: the floors row saved is the one matching trajectory[-1]
        t_last = int(self.trajectory[-1][0]) if self.trajectory else None
        matched = next((b for b in reversed(self.baselines) if b[0] == t_last), None)
        floors = matched or (self.baselines[-1] if self.baselines else None)
        buf = io.BytesIO()
        np.savez(
            buf,
            **extra,
            fmt=np.array(self.GROWTH_FORMAT),
            W=m.W.detach().cpu().numpy(),
            b=m.b.detach().cpu().numpy(),
            beta=m.beta.detach().cpu().numpy(),
            d_in=np.array(int(m.d_in)),
            m_out=np.array(int(m.m)),
            n_units=np.array(int(self._n_units)),
            acc=np.array(float(self._acc)),  # the fit these weights came from, never a later one
            ticks=np.array(int(self.ticks)),
            # float64, not float32: depth is a python float, and storing it narrower makes the
            # round-trip lossy in a way only exact equality catches -- the probe that found this
            # reported 23 placements restored against 23 written and still unequal. Eight bytes a
            # unit is the right price for a restart that returns the SAME brain, not a rounded one.
            place_depth=np.array([p[0] for p in placed], dtype=np.float64),
            place_layer=np.array([LAYER_NAMES.index(p[1]) for p in placed], dtype=np.int16),
            place_sign=np.array([p[2] for p in placed], dtype=np.int8),
            # T047: the trailing refit trajectory rides with the substrate -- OPTIONAL
            # arrays, same additive contract as placement (no format bump). The panel's
            # P4b find: the substrate persisted while the evidence that GOVERNS its
            # growth did not, so every daemon relaunch (~20/session) reset the growth
            # gate to its 9-refit insufficient-history horizon -- restart amnesia for
            # the gate, on a brain whose restarts are routine. Tail length = the gate's
            # own evidence window (its need sizes it; imported, not re-picked).
            traj_ticks=np.array(
                [t for t, _u, _a in self._traj_tail(self.trajectory)], dtype=np.int64
            ),
            traj_units=np.array(
                [u for _t, u, _a in self._traj_tail(self.trajectory)], dtype=np.int64
            ),
            traj_acc=np.array(
                [a for _t, _u, a in self._traj_tail(self.trajectory)], dtype=np.float64
            ),
            # rank 2 (2026-09-02): the floors of the fit these weights came from -- OPTIONAL
            # arrays, same additive contract. An accuracy restored without its floors would
            # read as learning on a stream whose inertia may have supplied all of it.
            # 2026-09-07: `decide`'s no-evidence answer rides with the substrate -- OPTIONAL array,
            # same additive contract. Found by this arc's own panel: `prior_class_` is set only in
            # `fit`, and `restore_growth_state` assigns tensors WITHOUT fitting, so a restored brain
            # carried None and `decide` fell back to the bare argmax -- the exact defect the fix
            # retired, returning on the one path that matters most (brain.py restores on every
            # persisted construction, i.e. every daemon relaunch). -1 encodes "no prior recorded",
            # so an old blob restores as None rather than as class 0.
            prior_class=np.array(
                -1 if m.prior_class_ is None else int(m.prior_class_), dtype=np.int64
            ),
            base_majority=np.array([floors[1]] if floors else [], dtype=np.float64),
            base_persistence=np.array([floors[2]] if floors else [], dtype=np.float64),
            # GAP4 OD-9 (d) (r21 1.5, step 7, required before T2): the tick of the floors row that
            # matches trajectory[-1] (the row percept_reading reads), so a save off a refit tick
            # restores a matched pair (OPTIONAL member, same additive contract; empty when no floors
            # row matches, and an old blob, restore and take OD-9 (b))
            floors_tick=np.array([floors[0]] if matched else [], dtype=np.int64),
            # L1c (2026-09-06): the DECOUPLED INSTRUMENT -- the last open-gate solve's beta -- rides
            # beside the online beta as an OPTIONAL member (same additive contract, no format bump).
            # Without it a relaunch would re-couple the growth gate to the online readout (the
            # panel's find on the first landing).
            batch_beta=(
                self._batch_beta.detach().cpu().numpy()
                if self._batch_beta is not None
                else m.beta.detach().cpu().numpy()
            ),
        )
        return buf.getvalue()

    def restore_growth_state(self, blob, *, position=None, migrate_legacy=False, ledger_start=None):
        """`_restore_growth_state`, failing CLOSED when the ledger holds active percept units.

        Reviewer A C1 on 729333e3: a missing, foreign or malformed blob (or any error in the rebuild)
        returned False and left growth open on an empty model while the ledger still held active
        units; the next refit then journalled births beside them and the next save wrote a blob that
        the following restart's exact check refuses for good. Now a restore that does not install,
        on an engine whose ledger holds any active percept unit, closes growth (growth_refused). An
        engine with no ledger, or a ledger with no active percept unit (a first boot), stays open."""
        try:
            ok = self._restore_growth_state(
                blob, position=position, migrate_legacy=migrate_legacy, ledger_start=ledger_start
            )
        except FullHistoryStatePresent:
            raise  # fails CLOSED at construction (A+B): never a quiet ungrown boot
        except Exception as exc:  # any rebuild error is a refusal, never a silent half-state
            ok, why = False, f"restore error {type(exc).__name__}: {exc}"
        else:
            why = "the growth record is missing or unreadable"
        if not ok and self.unit_ledger is not None and self.growth_refused is None:
            from snn_data_lake.growth.grower import AdmissionRefused, _refuse, fold_percept_journal

            try:
                active = fold_percept_journal(self.unit_ledger)[0]
            except Exception as exc:  # an unreadable ledger cannot vouch for an open grower
                active, why = True, f"ledger unreadable at restore: {type(exc).__name__}: {exc}"
            if active:
                _refuse(self, AdmissionRefused(f"guard 2: {why}; the ledger holds active units"))
        return ok

    def _restore_growth_state(
        self, blob, *, position=None, migrate_legacy=False, ledger_start=None
    ):
        """Rebuild the retained substrate from `growth_state_bytes`. True if restored.

        Refuses rather than half-restores: a wrong format tag, a missing array or a shape that does
        not agree with itself leaves the engine exactly as it was. A persistence path that silently
        produces a partly-populated model is worse than one that does nothing, because the accuracy
        beside it would then describe weights that are not there.

        One-grower T2: the install goes through growth/grower.restore_percept (guard 2 against the
        ledger when one is bound; a refusal fails safe and closes growth). `position` is the growth
        record's lake position (recorded on migrated legacy rows); `migrate_legacy` is the owner's
        explicit go for the one-time pre-ledger migration (HARD STOP: copies only until then)."""
        if not blob:
            return False
        import io

        import numpy as np

        try:
            with np.load(io.BytesIO(blob), allow_pickle=False) as z:
                if str(z["fmt"]) != self.GROWTH_FORMAT:
                    return False
                W, b, beta = z["W"], z["b"], z["beta"]
                d_in, m_out = int(z["d_in"]), int(z["m_out"])
                n_units, acc, ticks = int(z["n_units"]), float(z["acc"]), int(z["ticks"])
                # optional -- absent in every blob written before placement existed
                z_depth = z["place_depth"] if "place_depth" in z else None
                z_layer = z["place_layer"] if "place_layer" in z else None
                z_sign = z["place_sign"] if "place_sign" in z else None
                # optional -- absent in every blob written before T047's gate evidence
                z_tt = z["traj_ticks"] if "traj_ticks" in z else None
                z_tu = z["traj_units"] if "traj_units" in z else None
                z_ta = z["traj_acc"] if "traj_acc" in z else None
                # optional -- absent in every blob written before rank 2's floors
                z_bm = z["base_majority"] if "base_majority" in z else None
                z_bp = z["base_persistence"] if "base_persistence" in z else None
                z_ft = z["floors_tick"] if "floors_tick" in z else None  # OD-9 (d)
                z_bb = z["batch_beta"] if "batch_beta" in z else None  # L1c: OPTIONAL
                # optional -- absent in every blob written before `decide` had a prior to restore
                z_pc = z["prior_class"] if "prior_class" in z else None
                z_ids = z["unit_ids"] if "unit_ids" in z else None  # absent before the T3 cutover
                z_wm = z["ledger_watermark"] if "ledger_watermark" in z else None
                z_nb = z["next_batch"] if "next_batch" in z else None
                z_names = set(z.files)  # T4: which optional members the blob carries
                z_arch = {k: z[k] for k in z.files if k.startswith("arch_")}
        except Exception:
            return False
        if z_arch and not self.full_history:  # never dropped, never booted ungrown beside it
            raise FullHistoryStatePresent(
                "full-history state present; switch-off path not built "
                "(boot with NORD_FULL_HISTORY=1, or wait for the reviewed switch-off path)"
            )
        if W.ndim != 2 or beta.ndim != 2 or b.ndim != 1:
            return False
        if W.shape[0] != b.shape[0] or W.shape[0] != beta.shape[0]:
            return False  # L must agree across all three
        if W.shape[1] != d_in or beta.shape[1] != m_out:
            return False

        model = NGSNN(
            l_max=self._l_max,
            eps_tol=self._eps_tol,
            T=self._T,
            device=self.device,
            seed=self.seed,
            gram_refit=self.gram_refit,
        )
        model.W = torch.tensor(W, dtype=torch.float32, device=model.device)
        model.b = torch.tensor(b, dtype=torch.float32, device=model.device)
        model.beta = torch.tensor(beta, dtype=torch.float32, device=model.device)
        model.d_in, model.m = d_in, m_out
        # `decide`'s no-evidence answer, restored with the substrate (2026-09-07). Without it a
        # restored model has prior_class_ = None and `decide` silently reverts to the bare argmax
        # that answers a class the stream never emits. -1 / absent = no prior was recorded, which
        # stays None rather than becoming class 0 -- absence is a fact, not a default.
        if z_pc is not None and int(z_pc) >= 0:
            model.prior_class_ = int(z_pc)
        blob_ids = None
        if z_ids is not None:
            if len(z_ids) != W.shape[0]:
                return (
                    False  # ids that do not describe the rows: refuse whole, like any shape fault
                )
            blob_ids = [int(u) for u in z_ids]
        # PLACEMENT from the blob (or DERIVED when the blob predates it): the no-ledger and legacy
        # paths keep it; a ledger-bound restore takes each born unit's placement from its birth row.
        from snn_data_lake.growth.placement import LAYER_NAMES, place

        placed = None
        try:
            depth, layer_ix, sign = z_depth, z_layer, z_sign
            if depth is not None and len(depth) == n_units:
                placed = [
                    (float(depth[i]), LAYER_NAMES[int(layer_ix[i])], int(sign[i]))
                    for i in range(n_units)
                ]
        except Exception:
            placed = None  # a malformed placement is DERIVED afresh, never half-applied
        if placed is None:
            placed = place(n_units, seed=self.seed)
        import hashlib

        from snn_data_lake.growth.grower import restore_percept

        # the instrument: the persisted batch beta when the blob carries it (L1c), else the only
        # beta there is (a legacy blob: the online beta becomes the instrument until the next
        # open-gate solve -- disclosed in the record); restore_percept keeps it row-aligned
        if z_bb is not None and tuple(z_bb.shape) == tuple(beta.shape):
            batch_beta = torch.tensor(z_bb, dtype=torch.float32, device=model.device)
        else:
            batch_beta = model.beta.detach().clone()
        if z_nb is not None:
            self._next_batch = max(self._next_batch, int(z_nb))
        if not restore_percept(
            self,
            model,
            blob_ids,
            placed,
            batch_beta,
            watermark=None if z_wm is None else int(z_wm),
            blob_sha256=hashlib.sha256(blob).hexdigest(),
            blob_position=position,
            migrate=migrate_legacy,
            ledger_start=ledger_start,
        ):
            return False
        # T4 (record section 1 item 5): a T4 blob's readout must be on its Dale sides (a violation is
        # REFUSED: the wrapper fails closed); a pre-T4 blob's unconstrained readout is projected once
        if self._signed and self._model is not None:
            from snn_data_lake.growth.ng_snn import check_signed_rows, project_to_signs

            signs = [int(p[2]) for p in self._placement]
            if "beta_signed" in z_names:
                check_signed_rows(self._model.beta, signs)
            elif "blob_format" in z_names:  # written by T4, yet its readout is not marked signed
                raise ValueError("T4: a format-4 growth blob lost its beta_signed member")
            else:  # pre-T4 (no format member): the one-time projection (owner's go on the live lake)
                self._model.beta = project_to_signs(self._model.beta, signs)
                if self._batch_beta is not None:
                    self._batch_beta = project_to_signs(self._batch_beta, signs)
            self._model.signs = signs
        # rows after the ledger watermark may have been dropped or reinstalled (one-grower T2): the
        # count is the installed model's; `acc` is the blob model's until the next refit (disclosed)
        self._n_units = int(self._model.W.shape[0])
        self._acc = acc
        self.ticks = max(self.ticks, ticks)
        # (PLACEMENT came back above, through restore_percept: from the blob, DERIVED when the blob
        # predates it -- a restored brain whose units have weights but no laminar identity is
        # half-restored -- or, ledger-bound, from each born unit's birth row.)
        # T047: the gate's evidence comes back with the substrate it governs (P4b -- a
        # restart is not amnesia). A malformed tail is DROPPED whole, never half-applied;
        # a pre-T047 blob restores with an empty trajectory, exactly today's behaviour.
        try:
            if z_tt is not None and len(z_tt) == len(z_tu) == len(z_ta):
                self.trajectory = [
                    (int(z_tt[i]), int(z_tu[i]), float(z_ta[i])) for i in range(len(z_tt))
                ]
        except Exception:
            pass
        # the restored accuracy's own floors, or None on state() until the first refit measures
        # them (a pre-rank-2 blob carries none, and nothing is fabricated in their place)
        try:
            if z_bm is not None and z_bp is not None and len(z_bm) == len(z_bp) == 1:
                # OD-9 (d): stamp the floors row with its saved own tick when that tick names a
                # restored trajectory row; a member that matches no trajectory tick is REFUSED (the
                # named (c) case: the member is dropped, never trusted) and the save tick is used,
                # which takes OD-9 (b) at the first refit, as an old blob does
                ft = int(ticks)
                if z_ft is not None and len(z_ft) == 1:
                    if self.trajectory and int(z_ft[0]) == int(self.trajectory[-1][0]):
                        ft = int(z_ft[0])
                    else:
                        self.floors_tick_refused = int(z_ft[0])
                self.baselines = [(ft, float(z_bm[0]), float(z_bp[0]))]
        except Exception:
            pass
        if self.full_history and z_arch:
            self._n_evicted = int(z_arch["arch_n_evicted"])
            self._need_rebuild = bool(int(z_arch["arch_dirty"]))
            # r2: a filling stage does not resume across a restart; it starts again from pair 0
            self._filling = [int(v) for v in z_arch.get("arch_filling", [])]
            self._filling_since = dict.fromkeys(self._filling, int(self._sleep_n))  # age from boot
            if self.fh_suspended:
                since = z_arch.get("arch_suspended_since")
                self.fh_suspended_since = float(since) if since is not None else time.time()
            self._store, self._stage = None, None
            self._arch = None
            if "arch_G" in z_arch:
                self._arch = {
                    "G": z_arch["arch_G"].copy(),
                    "H": z_arch["arch_H"].copy(),
                    "u": z_arch["arch_u"].copy(),
                    "n": int(z_arch["arch_n"]),
                    "ids": [int(v) for v in z_arch["arch_ids"]],
                    "crc": [int(v) for v in z_arch["arch_crc"]],
                }
        return True

    def substrate_is_retained(self):
        """True when there is grown substrate to persist, distinct from a nonzero unit COUNT.

        These two came apart for the whole life of this feature: `grown_units` reported 8..120 while
        the model behind it was collected at the end of every refit. Any persistence path must gate on
        THIS, never on `grown_units > 0`, or it will write a counter and restore an empty engine."""
        return self._model is not None

    @property
    def predict_accuracy(self):
        return self._acc

    # distinct-from: reasoning/self_improve.py -- self_map() counts the brain's OWN graph nodes.
    #   distinct-from: growth/growth_stop.py -- observed() is the gate's feed cursor.
    #   distinct-from: infra/brain_native_selfbuild.py -- ledger() counts de-hardcoded
    #   constants. distinct-from: engine/autonomous_loop.py -- _pfc_bias() is a top-down
    #   action bias. distinct-from: brainstem/so101_arm.py -- trajectory_breach() is a droop
    #   check. Phrase overlap on 'how many' only; this counts the categories shown. Sites read.
    @property
    def n_modes(self):
        """How many distinct categories the brain has shown this engine -- its own vocabulary
        size, and the denominator of chance for the accuracy beside it."""
        return len(self._categories)

    # distinct-from: growth/growth_stop.py::regions -- lists the regions that gate has decided
    #   for, a key listing with no counts. distinct-from: engine/signal_ring.py::RingOverrun --
    #   an exception raised when a consumer is lapped. Both read 2026-09-07; the matcher fired on
    #   the generic words "decide"/"state"/"record". Neither captures a scoring fallback's counts.
    def _record_decide(self, model, n_heldout):
        """Capture `decide`'s fallback counts FOR THIS REFIT, on the slice it just scored.

        Per FIT, not per CALL: `NGSNN.last_abstentions_` is overwritten by every later `decide`,
        and the live instrument calls it once per wake tick on a single row -- so reading the model
        attribute straight from `state()` would report the last TICK, not the last FIT. The
        scoring-path record pre-registered a per-fit disclosure; this is it."""
        self._abstentions = int(getattr(model, "last_abstentions_", 0) or 0)
        self._unanswerable = int(getattr(model, "last_unanswerable_", 0) or 0)
        self._decide_tied = int(getattr(model, "last_tied_", 0) or 0)
        self._heldout_n = int(n_heldout)

    def state(self):
        return {
            "goal": self.goal,
            "ticks": self.ticks,
            "observed": self.observed,
            "grown_units": self.grown_units,
            "predict_accuracy": self.predict_accuracy,
            # the floors the accuracy above must clear to mean anything on THIS stream; None
            # until a refit has measured them (a restored accuracy must never sit beside a
            # fabricated 0.0 floor -- the floors ride in the blob with the fit they belong to)
            "baseline_majority": self.baselines[-1][1] if self.baselines else None,
            "baseline_persistence": self.baselines[-1][2] if self.baselines else None,
            "n_modes": self.n_modes,
            # `decide`'s fallback, SURFACED (2026-09-07). The scoring-path record pre-registered
            # this disclosure -- "the fraction of any reported accuracy that came from the fallback
            # is a printed number rather than an assumption" -- and the first form of the fix never
            # built it: the counter had zero consumers outside its own tests, which is P3 dormancy
            # in the instrument that exists to keep a number honest. `unanswerable` is the retired
            # defect's own counter: non-zero means a silent row was answered by tensor layout.
            "decide_prior_class": (None if self._model is None else self._model.prior_class_),
            "decide_abstentions": self._abstentions,
            "decide_unanswerable": self._unanswerable,
            "decide_tied": self._decide_tied,
            "decide_heldout_n": self._heldout_n,
            # L1c: the online readout's own charge
            "online_readout": (
                self.online_readout.state() if self.online_readout is not None else None
            ),
            "readout_charge": round(self._readout_charge, 6),
            # the LIVE instrument (L1b; None until scored)
            "live_accuracy": (self.live_correct / self.live_n) if self.live_n else None,
            "live_persistence": (self.live_persist / self.live_n) if self.live_n else None,
            "live_n": self.live_n,
            # one-grower T3: the last admission's report (admitted, retired, identical rows, candidates
            # drawn, migrated legacy units), and a refused restart's named reason (None = none)
            "admission": self.last_admission,
            "growth_refused": self.growth_refused,
            **({"full_history": self.full_history_status()} if self.full_history else {}),
        }

    def full_history_status(self):
        """The status line (A+B: suspend must be visible at every boot and in the status)."""
        if not self.fh_suspended:
            return "on"
        import datetime

        since = self.fh_suspended_since
        when = (
            "unknown"
            if since is None
            else datetime.datetime.fromtimestamp(since, datetime.UTC).strftime("%Y-%m-%dT%H:%MZ")
        )
        return f"full-history suspended since {when}, readout frozen, not learning"


# -------------------------------------------------------------------------------------------------
# CROSS-PROCESS RESTART PROOF (P4b: "it persists" is a claim about a NEW PROCESS)
# -------------------------------------------------------------------------------------------------
# docs/POLICIES.md names this as the open P0 work on the neural-growth avenue: retention is built,
# `growth_state_bytes` / `restore_growth_state` are called on two live paths into the ONE lake under
# `_T_GROWTH` -- and NO CROSS-PROCESS RESTART HAD EVER BEEN DEMONSTRATED. The existing durability
# test round-trips a raw `np.zeros(4).tobytes()` blob to prove three lake tenants do not eat each
# other; it says nothing about a FITTED MODEL. Until now, both call sites lived in `engine/brain.py`
# and neither serialisation method had a single assertion anywhere in the tree.
#
# P4b's honesty guard is explicit about what would settle it: "prove it by reading the lake back from
# disk after the writer is gone, not by inspecting the writer's own state." So the parent fits an
# engine, writes it through `substrate.home.save_growth` into an ISOLATED NORD_HOME, and exits that
# object's scope; a genuinely SEPARATE interpreter then boots, calls `load_growth()` +
# `restore_growth_state()`, and prints the fingerprint of what it restored. The parent compares.
# In-process restore is deliberately NOT the check: it cannot fail for the reason that matters.
_PROBE_FLAG = "--restart-probe"


def growth_fingerprint(engine):
    """crc32 over the grown tensors + the counters that interpret them (never builtin hash()).

    Covers W / b / beta byte-exactly plus n_units and the accuracy those weights were fit at, so a
    restore that drops a tensor, transposes one, or pairs the weights with a different fit's accuracy
    changes the fingerprint. Returns None when there is no substrate."""
    import zlib

    m = engine.grown_model
    if m is None or m.W is None or m.b is None or m.beta is None:
        return None
    acc = 0
    for t in (m.W, m.b, m.beta):
        acc = zlib.crc32(t.detach().cpu().numpy().tobytes(), acc)
    tail = (
        f"|{int(engine.grown_units)}|{float(engine.predict_accuracy):.9f}|{int(m.d_in)}|{int(m.m)}"
    )
    return zlib.crc32(tail.encode("ascii"), acc)


def _restart_probe(seed, **cfg):
    """Run in a NEW PROCESS: restore the grown substrate from the lake `NORD_HOME` points at and
    print `RESTORED <fingerprint> <n_units> <acc>` (or `RESTORED none ...`). ASCII, one line."""
    from snn_data_lake.substrate.home import load_growth

    eng = NeurogenesisSelfImprove(seed=seed, **cfg)
    ok = eng.restore_growth_state(load_growth())
    fp = growth_fingerprint(eng)
    print(
        f"RESTORED {ok} {fp if fp is not None else 'none'} "
        f"{eng.grown_units} {eng.predict_accuracy:.9f}"
    )


def _cross_process_restart(seed, cfg, ticks=140):
    """Fit an engine, persist it into an isolated lake, and read it back FROM A NEW INTERPRETER.

    Returns a dict of the parent-side and child-side fingerprints plus the lake size, so the caller
    can assert they agree AND that the lake was genuinely written."""
    import json
    import os
    import shutil
    import subprocess
    import sys
    import tempfile

    work = tempfile.mkdtemp(prefix="snn_growth_restart_")
    prior = os.environ.get("NORD_HOME")
    try:
        os.environ["NORD_HOME"] = work
        from snn_data_lake.substrate.home import knowledge_path, save_growth

        eng = _run(NeurogenesisSelfImprove(seed=seed, **cfg), ticks, SyntheticPerceptStream(seed))
        retained = eng.substrate_is_retained()
        blob = eng.growth_state_bytes()
        parent_fp = growth_fingerprint(eng)
        parent_units, parent_acc = eng.grown_units, eng.predict_accuracy
        wrote = bool(save_growth(blob))
        lake_bytes = os.path.getsize(knowledge_path()) if os.path.exists(knowledge_path()) else 0
        # WHICH TAG the save landed under, measured off the isolated lake rather than asserted from
        # knowledge of save_growth's internals: since specs/022 T010-ii an npz blob lands as a
        # _T_GROWTH_DELTA chain record (FULL here -- fresh lake), and this count is what keeps the
        # printed claim below from outliving the encoding the way its "_T_GROWTH" wording did.
        from snn_data_lake.substrate.home import _T_GROWTH_DELTA, BinLog

        chain_records = sum(
            1 for p in BinLog(knowledge_path()).replay() if p[:1] == _T_GROWTH_DELTA
        )
        del eng  # the writer is gone before anything reads the lake back

        # A GENUINELY SEPARATE INTERPRETER. Same NORD_HOME, nothing else shared -- no module state,
        # no live object, no warm import. This is the only configuration in which "it persists" is
        # a statement about persistence rather than about the object still being in RAM.
        env = dict(os.environ)
        env["NORD_HOME"] = work
        env["PYTHONUTF8"] = "1"
        # PYTHONPATH is DERIVED, not inherited (fixed 2026-08-05). Inheriting it made this probe
        # depend on how its PARENT happened to be launched: `run_selfchecks.py` sets PYTHONPATH=src
        # for every child, so the probe passed there, while `tests/test_selfchecks.py` runs the same
        # self-check IN PROCESS under pytest -- which puts src on sys.path but NOT in the environment
        # -- so the child died with `ModuleNotFoundError: No module named 'snn_data_lake'`, printed
        # no RESTORED line, and was scored as `child_units = -1`, i.e. "the substrate did not
        # survive a restart". The failure looked like a P4b persistence regression and was actually
        # an unimportable child; the lake round-trip was verified intact throughout.
        #
        # That distinction matters more than the fix: a probe whose NEGATIVE result can be produced
        # by its own harness failing cannot tell "persistence is broken" from "I could not start".
        # The package root is derived from this file (cortex/ -> snn_data_lake/ -> src/) so the child
        # can import regardless of the parent's launcher, and the child now reports a start failure
        # distinctly rather than silently scoring as a persistence failure.
        _src_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        env["PYTHONPATH"] = (
            _src_root + os.pathsep + env["PYTHONPATH"] if env.get("PYTHONPATH") else _src_root
        )
        env["NORD_GROWTH_PROBE_CFG"] = json.dumps({"seed": seed, **cfg})
        proc = subprocess.run(
            [sys.executable, "-m", "snn_data_lake.growth.neurogenesis_engine", _PROBE_FLAG],
            capture_output=True,
            text=True,
            encoding="utf-8",
            env=env,
        )
        line = ""
        for ln in (proc.stdout or "").splitlines():
            if ln.startswith("RESTORED "):
                line = ln.strip()
        parts = line.split()
        # A child that never STARTED is not evidence about persistence. Distinguish the two loudly:
        # without this, an unimportable child prints no RESTORED line, scores child_units = -1, and
        # claim 5 reports "the grown substrate did NOT survive a new process" -- a false negative
        # about the brain caused by a broken harness. That is the inverse of the vacuous-assert
        # defect this project keeps finding, and it is just as misleading.
        if not line and proc.returncode != 0:
            raise AssertionError(
                "the restart PROBE failed to start, which says nothing about persistence: child "
                f"rc={proc.returncode}. This is a harness fault, not a P4b result. stderr tail:\n"
                f"{(proc.stderr or '')[-500:]}"
            )
        return {
            "retained": retained,
            "blob_bytes": len(blob) if blob else 0,
            "wrote": wrote,
            "lake_bytes": lake_bytes,
            "chain_records": chain_records,
            "parent_fp": parent_fp,
            "parent_units": parent_units,
            "parent_acc": parent_acc,
            "child_rc": proc.returncode,
            "child_line": line or (proc.stderr or "")[-300:],
            "child_ok": len(parts) == 5 and parts[1] == "True",
            "child_fp": int(parts[2]) if len(parts) == 5 and parts[2] != "none" else None,
            "child_units": int(parts[3]) if len(parts) == 5 else -1,
            "child_acc": float(parts[4]) if len(parts) == 5 else float("nan"),
        }
    finally:
        if prior is None:
            os.environ.pop("NORD_HOME", None)
        else:
            os.environ["NORD_HOME"] = prior
        shutil.rmtree(work, ignore_errors=True)


# -------------------------------------------------------------------------------------------------
# __main__ un-riggable self-check: each claim + a CONTROL that MUST fail.
# -------------------------------------------------------------------------------------------------
# distinct-from: engine/brain.py -- _drive() there ticks a BRAIN with a forced clock phase.
#   distinct-from: growth/heterogeneous_microcircuit.py -- drives a circuit for spike counts.
#   distinct-from: faculties/reasoning_curriculum.py -- runs the curriculum's own night loop.
#   distinct-from: instruments/neuro_chip_stream.py -- an out-of-core AER event loop.
#   distinct-from: gates/replay_gate.py -- an RNG-driven stimulus for the resume proof.
#   Phrase overlap on 'drive for n ticks' only; this hands the harness stream to drive(). Sites read.
def _run(engine, n_ticks, stream):
    """Drive `engine` through n_ticks of the harness stimulus (observe + sleep tick each)."""
    return stream.drive(engine, n_ticks)


def main():
    dev = "cuda" if torch.cuda.is_available() else "cpu"
    cfg = dict(refit_every=20, buffer_cap=1000, l_max=None, eps_tol=0.28, T=15)  # the ENGINE
    scfg = dict(k_modes=5, peak=0.75, jitter=0.12)  # the harness STIMULUS (never the live path's)
    chance = 1.0 / scfg["k_modes"]

    def stream(seed=7, **kw):
        return SyntheticPerceptStream(seed=seed, **scfg, **kw)

    # claim 0: NOTHING GROWS FROM NOTHING. An engine shown no percept refits nothing, grows
    # nothing and reports no accuracy -- the live path's stimulus is the brain's, and an engine
    # that fabricated one when unfed would be the retired chain wearing a fallback's clothes.
    _unfed = NeurogenesisSelfImprove(seed=7, **cfg)
    for _ in range(200):
        _unfed.tick()
    assert _unfed.trajectory == [] and _unfed.grown_units == 0 and _unfed.observed == 0, (
        "an engine fed no percepts must not refit, grow or report accuracy"
    )
    assert _unfed.predict_accuracy == 0.0 and _unfed.n_modes == 0

    # claim 1: SELF-IMPROVEMENT -- held-out next-mode accuracy RISES from ~chance as it grows.
    # early/late are averaged over first-2 / last-3 refits (the held-out slice is small -> noisy).
    eng = _run(NeurogenesisSelfImprove(seed=7, **cfg), 600, stream())
    # P5a: snapshot the routing decision THIS run's last refit made, before claims 2-5 build further
    # engines and overwrite it -- `decisions()` is keyed by workload and is last-write-wins by design.
    # Read live rather than assumed: claim 6 first failed against a width derived from `buffer_cap`,
    # because the entry it read belonged to claim 5's 140-tick restart probe (n=6,016, not 60,160).
    _route, _route_rows = decisions().get("neurogenesis_refit"), len(eng._buf_x)
    traj = eng.trajectory
    accs = [ac for (_, _, ac) in traj]
    # THIRDS of the trajectory, not its first two points. `early` used to be mean(accs[:2]): two
    # samples of a 5-class accuracy taken off a ~20-row buffer, carrying a hard bar of <=0.40. Swept
    # over seeds {7,1,2,3,4,5,6} that bar held for only 3/7, ranging 0.35-0.72, and seed 2 produced a
    # NEGATIVE rise (early 0.724 > late 0.717). The claim was passing because seed=7 is pinned and
    # happened to land on 0.391 -- a thousandth under the line. It was testing the seed, not the
    # engine, and any change anywhere upstream was one coin flip from breaking it.
    #
    # Averaging a third of the trajectory at each end estimates the same quantity with 10x the
    # samples, and then the rise is positive on all seven seeds (+0.13 to +0.24, first-third band
    # 0.47-0.59 against 0.08-0.72 for the two-point version). The "starts weak" content is not lost:
    # it is carried by the rise threshold plus claim 2's shuffled control, which is the clause that
    # actually establishes GROWTH caused the gain rather than the task being easy.
    k = len(accs) // 3
    early_acc = sum(accs[:k]) / k
    late_acc = sum(accs[-k:]) / k
    grown = eng.grown_units
    c1_pass = (late_acc >= 0.5) and (late_acc - early_acc >= 0.10) and (grown > 0)

    # claim 2: CONTROL THAT MUST FAIL -- shuffled (structure-free) transitions stay at chance.
    ctrl = _run(NeurogenesisSelfImprove(seed=7, **cfg), 600, stream(shuffle_transitions=True))
    ctrl_acc = ctrl.trajectory[-1][2]
    ctrl_grew = ctrl.grown_units > 0  # it DID grow, but cannot generalize
    c2_pass = (ctrl_acc < 0.35) and ctrl_grew and (late_acc - ctrl_acc >= 0.20)

    # claim 3: GENUINELY NEUROGENIC -- more distinct experience -> more (but bounded) neurons.
    units_100 = next(u for (t, u, _) in traj if t >= 100)
    units_600 = traj[-1][1]
    # "bounded" now means bounded by the DATA, not by a preset ceiling: with l_max=None the learner
    # may grow at most one unit per training row (L <= N), past which the readout is underdetermined.
    # Asserting against the old fixed cap would have re-imposed the ceiling this change removed --
    # the assertion would have become the limit.
    _rows = len(traj) and max(1, cfg.get("buffer_cap", 1000))
    _bound = cfg["l_max"] if cfg.get("l_max") is not None else _rows
    c3_pass = (units_600 > units_100) and (units_600 <= _bound)

    # claim 4: DETERMINISTIC -- two seed=7 engines give identical grown_units + accuracy trajos.
    a = _run(NeurogenesisSelfImprove(seed=7, **cfg), 600, stream())
    b = _run(NeurogenesisSelfImprove(seed=7, **cfg), 600, stream())
    units_a = [u for (_, u, _) in a.trajectory]
    units_b = [u for (_, u, _) in b.trajectory]
    accs_a = [ac for (_, _, ac) in a.trajectory]
    accs_b = [ac for (_, _, ac) in b.trajectory]
    accs_match = all(abs(x - y) < 1e-6 for x, y in zip(accs_a, accs_b, strict=True))
    c4_pass = (units_a == units_b) and accs_match

    # claim 5: THE GROWN SUBSTRATE SURVIVES A NEW PROCESS (P4b). Fit, persist into an isolated lake,
    # drop the writer, and read it back from a separate interpreter -- the only form in which
    # "it persists" is a claim about persistence.
    rs = _cross_process_restart(seed=7, cfg=cfg, ticks=140)
    c5_pass = (
        rs["retained"]
        and rs["blob_bytes"] > 0
        and rs["wrote"]
        and rs["child_ok"]
        and rs["child_fp"] == rs["parent_fp"]
        and rs["child_units"] == rs["parent_units"]
    )

    # ---- ASCII report ---------------------------------------------------------------------------
    rows = [
        (
            1,
            "held-out next-mode acc RISES as it grows",
            f"early {early_acc:.2f} -> late {late_acc:.2f} ({grown}u)",
            c1_pass,
        ),
        (
            2,
            "shuffled control stays near chance",
            f"ctrl {ctrl_acc:.2f} vs structured {late_acc:.2f}",
            c2_pass,
        ),
        (
            3,
            "neurogenic: more experience -> more units",
            f"t100 {units_100}u -> t600 {units_600}u (<{cfg['l_max']})",
            c3_pass,
        ),
        (
            4,
            "deterministic trajectory (seed=7)",
            f"units {units_a == units_b} + accs match",
            c4_pass,
        ),
        (
            5,
            "grown substrate survives a NEW PROCESS",
            f"{rs['parent_units']}u crc {rs['parent_fp']} -> child {rs['child_units']}u",
            c5_pass,
        ),
    ]
    line = "+" + "-" * 4 + "+" + "-" * 42 + "+" + "-" * 34 + "+" + "-" * 6 + "+"
    print("=" * 90)
    print(
        f"NEUROGENESIS SELF-IMPROVE | dev={dev} harness K={scfg['k_modes']} chance={chance:.2f} "
        "(the stimulus below is the SELF-CHECK's synthetic chain -- the live path's stimulus is "
        "the brain's own percepts; these numbers are the instrument's sensitivity)"
    )
    print(line)
    print(f"| {'#':>2} | {'claim':<40} | {'measured':<32} | {'ok':<4} |")
    print(line)
    for i, claim, meas, ok in rows:
        print(f"| {i:>2} | {claim:<40} | {meas:<32} | {str(ok):<4} |")
    print(line)
    print("trajectory (tick, grown_units, predict_accuracy):")
    print("  " + "  ".join(f"[{t},{u}u,{ac:.2f}]" for (t, u, ac) in traj))
    print(
        "CONTROL (must FAIL): shuffled transitions -> no learnable structure -> stays at chance "
        "even after the same growth."
    )
    print("=" * 90)

    # ---- asserts --------------------------------------------------------------------------------
    assert c1_pass, f"claim1: early {early_acc:.2f} -> late {late_acc:.2f}, grown {grown}"
    assert late_acc >= 0.5, f"late held-out accuracy must clear 0.5 (got {late_acc:.2f})"
    assert grown > 0, "neurogenesis must have grown at least one neuron"
    assert c2_pass, f"claim2: shuffled acc {ctrl_acc:.2f} must stay near chance {chance:.2f}"
    assert ctrl_acc < 0.35, f"CONTROL: no-structure must NOT beat chance (got {ctrl_acc:.2f})"
    assert c3_pass, f"claim3: t100 {units_100}u -> t600 {units_600}u (l_max {cfg['l_max']})"
    assert units_600 > units_100, "more distinct experience must grow more neurons"
    # "bounded" is now EARNED, not preset: with l_max=None the learner grows while held-out error
    # keeps falling and rolls back to the best width, so it self-limits on evidence. Asserting
    # against a fixed number here would have quietly re-imposed the ceiling that was just removed --
    # the test becoming the limit. Measured: earned capacity beats a fixed 200 on held-out accuracy
    # at every difficulty tried, using 2-6x FEWER units.
    assert units_600 <= _bound, f"growth must stay bounded by the data (got {units_600} > {_bound})"
    assert c4_pass, "claim4: two seed=7 engines must give identical grown_units + accuracy"
    # claim 5 -- P4b's honesty guard, executed rather than asserted in prose.
    assert rs["retained"] and rs["blob_bytes"] > 0, (
        f"nothing was grown to persist (retained={rs['retained']}, blob={rs['blob_bytes']} B) -- "
        "the restart proof is vacuous without substrate"
    )
    assert rs["wrote"] and rs["lake_bytes"] > 0, (
        f"the grown substrate must reach the ONE lake on disk (wrote={rs['wrote']}, "
        f"lake={rs['lake_bytes']} B)"
    )
    assert rs["chain_records"] > 0, (
        "the save landed under NO _T_GROWTH_DELTA record -- the T010-ii chain cutover did not "
        "reach this path (a legacy fallback firing here would pass every other assert)"
    )
    assert rs["child_rc"] == 0 and rs["child_ok"], (
        f"a NEW PROCESS must restore the grown substrate from the lake "
        f"(rc={rs['child_rc']}, line={rs['child_line']!r})"
    )
    assert rs["child_fp"] == rs["parent_fp"] and rs["child_units"] == rs["parent_units"], (
        f"the restored substrate must be the SAME substrate: parent crc {rs['parent_fp']} "
        f"({rs['parent_units']}u, acc {rs['parent_acc']:.6f}) vs child crc {rs['child_fp']} "
        f"({rs['child_units']}u, acc {rs['child_acc']:.6f})"
    )
    assert c5_pass, "claim5: the grown substrate must survive a new process"

    # claim 6: THE REFIT IS WIDTH-ROUTED, NOT AVAILABILITY-ROUTED (P5a, 2026-08-05). This reads the
    # decision the refits ABOVE actually made -- it does not re-derive one -- so it fails if `_refit`
    # stops routing, if it routes on a placeholder width, or if the answer stops following the
    # measurement. The expected width is derived from cfg and the feature encoder, never written down.
    _feat = len(_mode_features(0, scfg["k_modes"]))
    _expect_n = (_route_rows - min(60, _route_rows // 3)) * _feat
    _rt = _route
    assert _rt is not None, "the refit must route through infra.device.select(); nothing recorded"
    assert _rt["n"] == _expect_n, (
        f"the routed width must be the fit tensor's own element count {_expect_n}, got {_rt['n']} -- "
        "a router given the wrong n decides the wrong thing while looking perfectly healthy"
    )
    _xo = crossover()
    assert _rt["device"] == ("cuda" if (_xo is not None and _rt["n"] >= _xo) else "cpu"), (
        f"refit at n={_rt['n']} routed to {_rt['device']} against measured crossover {_xo} -- "
        "that is availability routing wearing the router's clothes"
    )
    # That the answer FLIPS above the crossover is asserted where its red lives, in
    # infra/device.py's own self-check; repeating it here would be a second copy of one
    # criterion, and the copy in the module that cannot break it is the one with no reachable red.
    print(
        f"routing: refit n={_rt['n']} -> {_rt['device']} ({_rt['why']}); crossover {_xo}. "
        "NOT a speedup claim -- at this width CPU is the measured answer, and the point is that it "
        "is measured and flips on its own when the buffer or the feature width grows."
    )

    print(
        f"restart proof: {rs['parent_units']} grown units -> {rs['blob_bytes']} B npz -> "
        f"{rs['chain_records']} _T_GROWTH_DELTA chain record(s) in a {rs['lake_bytes']} B lake "
        f"(measured, not assumed -- the lake can be SMALLER than the blob because the chain sheds "
        f"the zip container) -> a SEPARATE interpreter restored crc {rs['child_fp']} "
        f"({rs['child_units']}u, acc {rs['child_acc']:.4f}), byte-equal to the writer's."
    )
    # PLACEMENT ALIGNMENT. Asserted here because it is invisible from either side alone: the weights
    # look fine, the placement list looks fine, and only their correspondence can be wrong. It goes
    # wrong at a PRUNE -- `prune_unearned` drops columns, so without reindexing by the survivor mask
    # every entry after the first prune would describe a DIFFERENT neuron and a Dale sign assigned
    # at birth would silently migrate. Measured over 600 ticks of this same run: 20 growth events,
    # 8 prunes, alignment held at every one.
    _placed = eng.placement
    assert len(_placed) == eng.grown_units, (
        f"placement/substrate MISALIGNED: {eng.grown_units} units but {len(_placed)} placements -- "
        "a placement that stops tracking its unit is worse than none, because it looks like "
        "structure while describing a different neuron"
    )
    _l1_exc = [p for p in _placed if p[1] == "Layer 1" and p[2] == 1]
    assert not _l1_exc, f"Dale broken after growth/prune churn: excitatory in Layer 1 {_l1_exc}"
    _census = " ".join(
        f"{k.replace('Layer ', 'L')}:{v}" for k, v in sorted(eng.layer_census().items())
    )
    print(
        f"placement: {len(_placed)} units carry a cortical depth, layer and immutable Dale sign "
        f"[{_census}] -- aligned through growth AND prune, and round-tripped in the blob above."
    )
    print("self-check OK: the brain self-improves by GROWING NG-SNN neurons to predict its own")
    print("next perception; held-out accuracy rises above chance as it grows (shuffled control")
    print("stays at chance); a genuine neurogenesis-driven self-improvement loop, perception-only")
    print("+ safe. HONEST NOTE: over a FIXED Markov structure the accuracy plateaus once the")
    print("transitions are learned -- open-ended improvement needs a growing/richer world (see")
    print("docs/SELF_IMPROVEMENT_RESEARCH.md).")


if __name__ == "__main__":
    import sys

    if _PROBE_FLAG in sys.argv:
        # The CHILD half of the cross-process restart proof (see _cross_process_restart). Never
        # reached by run_selfchecks, which invokes this module with no arguments.
        import json
        import os

        _cfg = json.loads(os.environ.get("NORD_GROWTH_PROBE_CFG") or "{}")
        _restart_probe(int(_cfg.pop("seed", 7)), **_cfg)
    else:
        main()
