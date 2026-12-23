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
    # 2026-12-15: declared for a271c38f4, which added refit_seed and left it UNDETERMINABLE here
    "refit_seed": (
        "NOT_A_RULE",
        "the per-refit candidate seed (oracle FIX ROW step 3): a numpy SeedSequence word over the "
        "engine seed, the batch id and the refit tick. It carries the learn verb 'fit' in its name "
        "only; it reads no data and no error signal and moves no weight",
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


#: CI-IN (D-450 / D-453): the journal's ONE percept codec version. Its tag holds ':' -- outside the
#: base64 alphabet -- so a v0-only reader's `b64decode(validate=True)` raises and never reads v1 as floats.
PERCEPT_CODEC = "v1:"


def pack_percept(features):
    """A percept's exact bytes as a lake string, v1: "v1:" + base64(zlib(little-endian float64)).
    Lossless (bit-exact round trip). Measured on 1,000 real SHD frames: 56.8x smaller than v0
    (tickets/CI-IN-RAW-FRAME-INPUT/CODEC-MEASURE-1201.md)."""
    values = [float(v) for v in features]
    raw = zlib.compress(struct.pack(f"<{len(values)}d", *values), 9)
    return PERCEPT_CODEC + base64.b64encode(raw).decode("ascii")


def unpack_percept(text):
    """Inverse of `pack_percept`, reading v1 and the pre-CI-IN v0 (bare base64 of float64). None
    when the string is not whole float64s, carries an unknown tag, or its v1 payload is corrupt."""
    try:
        if text.startswith(PERCEPT_CODEC):
            raw = zlib.decompress(
                base64.b64decode(text[len(PERCEPT_CODEC) :].encode("ascii"), validate=True)
            )
        else:
            raw = base64.b64decode(text.encode("ascii"), validate=True)
    except (ValueError, AttributeError, zlib.error):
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
    if x is None and ":" in str(event["x"]):  # a tagged payload that no reader here decodes
        return ("codec", *none)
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
# ORACLE ROUTE R3 (A+B 2026-12-16; ORACLE-ROUTE-R3-1216.md): the landing batch's percept oracle loss
# is carried by T5's commit prune AND bf9ca4581's tie order, with the refit seed mattering only in
# combination; all three off reproduce main 697c0961b byte for byte (win32 16/16, cloud 48/48). Until
# each returns as its own row with its own block, the percept engine runs main's path:
#   PERCEPT_MAIN_PARITY: every refit's NGSNN seed = the engine seed and admit_order="legacy" (main's
#     float32 topk). REOPENS on the percept path: O5 tie order, and the redraw of one candidate
#     stream across refits that c2418a746 / a271c38f4 closed (repeats are counted, never a crash).
#   T5_COMMIT_LIVE: False = no admitted percept unit is a T5 candidate (nothing pending, the commit
#     never judges; the refit prune runs with eligible=None, the pre-T5 prune).
# P3 DISPOSITION: dormant, owner = the landing batch (PR 89), expires 2027-03-31 unless the stop-rule
# / T5 rows land or both reviewers re-date it once with the reason recorded.
PERCEPT_MAIN_PARITY = True
T5_COMMIT_LIVE = False
_CONFIG = "constructor argument: the restarting process passes the same"
_WIRING = "bound by the caller at boot"
_REPORT = "per-refit report or counter: no refit decision reads it"
_INSTR = "per-process instrument (live scoring), restarts with the process"
_HYDRATE = "journal: restore_transitions"


def refit_seed(seed, batch, tick):
    """The candidate seed of one refit: numpy SeedSequence over (engine seed as 32 bits, batch id, refit
    tick), first 32-bit word. Every part is durable across a restart (construction; the ledger or the
    blob's next_batch; the blob's ticks), so restart equals live; distinct refits never share a key
    (refits run at distinct ticks), so no two refits replay one candidate stream (oracle FIX ROW step 3,
    ORACLE-BLOCK-RESULT-1212.md, B's candidate with the tick as the durable refit index). Limits: a
    restart before any blob exists resets ticks to 0 and re-draws live's earlier keys (that restart
    differs from live anyway: the refit schedule resets with it); direct back-to-back `_refit()` calls
    at one tick share a key; SeedSequence splits a word of 2**32 or more, so keys collide only past
    2**32 batches or ticks."""
    import numpy as np

    ss = np.random.SeedSequence([int(seed) & 0xFFFFFFFF, int(batch), int(tick)])
    return int(ss.generate_state(1, dtype=np.uint32)[0])


#: Restart census (grower-restart-state-DESIGN-1211.md sec 8.6, red RS8): EVERY instance attribute of
#: NeurogenesisSelfImprove -> (where a restart gets it from, why). "blob" = growth_state_bytes /
#: restore_growth_state reproduce it; "fold" = rebuilt from the ledger or the percept journal;
#: "process" = not carried, with the reason. A new attribute must be classified here or RS8 fails.
ENGINE_STATE = {
    # blob
    "_model": ("blob", "W, b, beta, d_in, m_out, prior_class"),
    "_n_units": ("blob", "n_units"),
    "_acc": ("blob", "acc of the fit the weights came from"),
    "ticks": ("blob", "max with the blob's ticks; the refit schedule and refit_seed's key"),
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
    "_buf_s": ("fold", _HYDRATE + " (CI0: the engine's scope token per hydrated pair)"),
    "_buf_o": ("fold", _HYDRATE + " (CI0 4b: origin 'hydrated' per hydrated pair)"),
    "_final_units": ("fold", "birth rows' `prune` mode (grower._fold_final, guard 1)"),
    # process: CI0 configuration (landing compose 2026-12-14; constructor arguments)
    "_prune": ("process", _CONFIG),
    "_prune_token": ("process", _CONFIG + " (CI1 ControlNoPrune token)"),
    "_prune_seal": ("process", _CONFIG + " (the token's seal, issued at construction)"),
    "_scope": ("process", _CONFIG),
    "_scoped_refit": ("process", _CONFIG),
    "_presize": ("process", _CONFIG),
    "presize_report": ("process", _REPORT),
    "presize_waits": ("process", _REPORT),
    # process: configuration and wiring
    "seed": ("process", _CONFIG),
    "device": ("process", _CONFIG),
    "refit_every": ("process", _CONFIG),
    "buffer_cap": ("process", _CONFIG),
    "full_history": ("process", _CONFIG),
    "gram_refit": ("process", _CONFIG),
    "_signed": ("process", _CONFIG),
    "_main_parity": ("process", _CONFIG),
    "_t5_live": ("process", _CONFIG),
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
    "answer_rungs": ("process", _REPORT),
    "transition_write_refusals": ("process", _REPORT),
}


def hydrate_transitions(
    events,
    *,
    width,
    n_units,
    buffer_cap,
    current_session=None,
    after=None,
    scope=None,
    adopted=None,
):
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
    `refused` counts refused percept EVENTS; a session-level witness conflict shows as its rows.
    Merge 2026-12-10: the step-11 counts are kept in pass 2 of the bounded boot as running counters
    (O(1), no per-row lists). Under a scope (A+B ruling 2026-12-10) a percept event of another scope
    counts only in `"out_of_scope"`, in none of total / since / refused / trailing. `"percepts"`:
    every `percept` event read, refused or out of scope included (2026-12-15: the awake count,
    taken here so the boot walks the lake no extra time)."""
    from collections import deque
    from collections.abc import Iterator

    from snn_data_lake.substrate.learner_events import KIND_SPECS, AcceptedIds, _refusal

    if isinstance(events, Iterator):  # two passes: a one-shot iterator gives pass 2 nothing
        raise TypeError("hydrate_transitions needs a re-iterable event source")
    count_slots = ("proto_boot", "proto_flushed")

    def classify(event, seen, last):
        """One percept against the pass's identity state: (reason, x, category, proto)."""
        reason, x, category, proto = _percept_refusal(event, width, n_units, seen, last)
        if reason is None and "scope" in event:  # CI0 A-section 1: a malformed scope is refused
            from snn_data_lake.substrate.learner_events import canonical_scope

            if not canonical_scope(event["scope"]):
                reason = "bad_scope"
        return reason, x, category, proto

    # BOUNDED BOOT, pass 1 of 2 over the SAME events: the session-level proof only (witness
    # counts, conflicts), in O(sessions). It reproduces the former single pass exactly: witnesses are
    # folded in lake order, the order the former post-loop fold used.
    refusals, seen, last = Counter(), AcceptedIds(), None
    witness_counts, conflicts = {}, {}

    def witness(session, boot, flushed):
        # A11.1: a contradiction invalidates ALL session witnesses; a non-decreasing flush count
        # retains the latest landed proof.
        previous = witness_counts.setdefault(session, (boot, flushed))
        if previous[0] != boot:
            conflicts.setdefault(session, set()).add("session_boot_conflict")
        if flushed < previous[1]:
            conflicts.setdefault(session, set()).add("session_flushed_conflict")
        witness_counts[session] = (previous[0], flushed)

    for event in events:
        malformed = any(
            k in event and not (type(event[k]) is str and event[k].isascii() and event[k].isdigit())
            for k in count_slots
        )
        if event.get("kind") != "percept":
            # These are the SAME eligible records the shared reader gave learner hydration.
            # A chat-only session's boot proves the preceding session, never an older reused id.
            if event.get("kind") in ("teach", "turn"):
                if (
                    _refusal(event, KIND_SPECS[event["kind"]], False) is None
                    and event.get("split") == "train"
                ):
                    session = int(event["session"])
                    if malformed:
                        conflicts.setdefault(session, set()).add("session_witness_malformed")
                    elif all(k in event for k in count_slots):
                        witness(session, *(int(event[k]) for k in count_slots))
            continue
        if malformed:
            # Test the other eligibility checks independently of the broken counts.
            # Row-level rejection must not erase this session-level contradiction.
            without_counts = dict(event, proto_boot="0", proto_flushed="0")
            if _percept_refusal(without_counts, width, n_units, seen, last)[0] is None:
                conflicts.setdefault(int(event["session"]), set()).add("session_witness_malformed")
        reason, _x, _c, proto = classify(event, seen, last)
        if reason is None:
            seen.add(event["event_id"])
            last = (int(event["session"]), int(event["seq"]))
            witness(int(event["session"]), *proto)
    for reasons in conflicts.values():
        refusals.update(sorted(reasons))
    boots = {s: p[0] for s, p in witness_counts.items() if s not in conflicts}
    chat_flushes = {s: p[1] for s, p in witness_counts.items() if s not in conflicts}

    # Pass 2: each percept settled as it streams. The former `later[i]` (the largest flushed count
    # of a later eligible event of the same session) never exceeds `chat_flushes[session]` in a
    # session without conflict (flushed counts are non-decreasing there, and the last witness is
    # the maximum), and a session with a conflict refuses every row, so dropping `later` leaves
    # max(proofs) unchanged. Held: the last `buffer_cap` pairs as PAYLOAD strings (decoded once,
    # at the end) and the eligible categories -- bounded by buffer_cap and the vocabulary.
    seen, last = AcceptedIds(), None
    prev, categories = None, set()
    keep = deque(maxlen=int(buffer_cap)) if buffer_cap > 0 else None
    # GAP4 step 11, streamed: every admitted pair, refused percept events, the last key, the refused
    # events after it, and the pairs/refused after the key `after` (found = that key's row passed)
    total, refused_events, trailing, key, out_of_scope = 0, 0, 0, None, 0
    percepts = 0  # every `percept` event, as read (restore_transitions' awake count, sec 11)
    want = None if after is None else tuple(after)
    found = after is None
    since_pairs, since_refused = 0, 0
    for event in events:
        if event.get("kind") != "percept":
            continue
        percepts += 1
        reason, _x, category, proto = classify(event, seen, last)
        # A+B ruling 2026-12-10: under a scope, every percept event of another (or no) scope is
        # tallied ONLY in `out_of_scope`, never in total / since / refused / trailing, so a scoped
        # fold's refused count is the unscoped count of refused events within the scope.
        other = scope is not None and event.get("scope") != str(scope)
        out_of_scope += other
        if reason in ("duplicate_id", "seq_regression"):
            refusals[reason] += 1  # not a percept: no row, no chain break
            if not other:
                refused_events, trailing = refused_events + 1, trailing + 1
                since_refused += found
            continue
        oos = False
        mark = None
        if reason is None:
            seen.add(event["event_id"])
            last = (int(event["session"]), int(event["seq"]))
            mark = last
            # CI0 commit 4/7: an eligible event of another (or no) task scope is a refused endpoint;
            # refused AFTER the durability (stale_proto) and session checks, so only a TRUSTED
            # out-of-scope event joins the vocabulary (seen-set).
            oos = scope is not None and event.get("scope") != str(scope)
        else:
            refusals[reason] += 1
        session = int(event["session"]) if reason is None else None
        pseq = int(event["pseq"]) if reason is None else None
        if reason is None and session in conflicts:
            reason = "session_witness_conflict"
            refusals[reason] += 1
        if reason is None:
            proofs = [*proto, boots.get(session + 1), chat_flushes.get(session)]
            if current_session == session + 1:
                proofs.append(n_units)
            # prototype journal (c'): a crashed tail a lineage entry or this boot's exact rebuild
            # proves (the Brain decides; the count it proves for that session)
            proofs.append((adopted or {}).get(session))
            proofs = [v for v in proofs if v is not None]
            if not proofs or category >= max(proofs):
                reason = "stale_proto"
                refusals[reason] += 1
        if reason is None and oos:  # CI0 commit 7: refused out_of_scope, but SEEN (the vocabulary)
            refusals["out_of_scope"] += 1
            categories.add(category)
            prev = None
        elif reason is not None:
            prev = None
        else:
            if prev is not None and prev[0] == session and prev[1] + 1 == pseq:
                if keep is not None:
                    keep.append((prev[2], category))
                total += 1
                since_pairs += found
            prev = (session, pseq, event["x"])
            categories.add(category)
        if reason is not None and not other:
            refused_events += 1
            trailing += 1
            since_refused += found
        if mark is not None:  # the row that holds a key: the counts AFTER it start from here
            key, trailing = mark, 0
            if not found and mark == want:
                found = True
    keep = list(keep) if keep is not None else []
    return {
        "total": total,
        "key": list(key) if key is not None else None,
        "trailing": trailing,
        "refused_events": refused_events,
        "out_of_scope": out_of_scope,
        "percepts": percepts,
        "since": {"pairs": since_pairs, "refused": since_refused} if found else None,
        "x": [unpack_percept(p[0]) for p in keep],  # decode the kept tail only
        "y": [p[1] for p in keep],
        "categories": categories,
        "refusals": dict(refusals),
    }


def stream_transition_pairs(events, *, width, n_units, current_session=None):
    """The pairs `hydrate_transitions` admits, in the same order, as (stored `x` text of the earlier
    percept, category), from TWO streamed passes over `events` (a zero-arg callable returning a fresh
    iterable): pass 1 keeps only per-session proof (witness counts, conflicts), pass 2 keeps only the
    previous percept. No decoded x is held beyond one row. The full-history refit's archive read
    (design r1.1; reviewer B's real-scale item). Pinned equal to `hydrate_transitions` by
    tests/test_full_history_refit.py. Still O(events) in one term: the duplicate-id set.
    2026-12-21 (reviewer C, PR 55 x main merge): it takes no `adopted`, so that pin holds only
    without a prototype-journal adoption proof. No src caller yet; wiring it into Brain must pass
    the same `adopted` map (None under a class target) or it admits less than hydration does."""
    from snn_data_lake.substrate.learner_events import KIND_SPECS, _refusal

    slots = ("proto_boot", "proto_flushed")

    def malformed(event):
        return any(
            k in event and not (type(event[k]) is str and event[k].isascii() and event[k].isdigit())
            for k in slots
        )

    # pass 1: the session-level proof, exactly as hydrate_transitions forms it
    seen, last, witnesses, conflicts = set(), None, {}, {}

    def witness(session, boot, flushed):
        previous = witnesses.setdefault(session, (boot, flushed))
        if previous[0] != boot:
            conflicts.setdefault(session, set()).add("session_boot_conflict")
        if flushed < previous[1]:
            conflicts.setdefault(session, set()).add("session_flushed_conflict")
        witnesses[session] = (previous[0], flushed)

    for event in events():
        bad = malformed(event)
        if event.get("kind") != "percept":
            if event.get("kind") in ("teach", "turn"):
                if (
                    _refusal(event, KIND_SPECS[event["kind"]], False) is None
                    and event.get("split") == "train"
                ):
                    session = int(event["session"])
                    if bad:
                        conflicts.setdefault(session, set()).add("session_witness_malformed")
                    elif all(k in event for k in slots):
                        witness(session, *(int(event[k]) for k in slots))
            continue
        if bad:
            without = dict(event, proto_boot="0", proto_flushed="0")
            if _percept_refusal(without, width, n_units, seen, last)[0] is None:
                conflicts.setdefault(int(event["session"]), set()).add("session_witness_malformed")
        reason, _x, _c, proto = _percept_refusal(event, width, n_units, seen, last)
        if reason is None:
            seen.add(event["event_id"])
            last = (int(event["session"]), int(event["seq"]))
            witness(int(event["session"]), *proto)
    # hydrate's proofs for an eligible event of session s reduce to one bound per session: its own
    # boot count (constant, or the session is in conflict), the latest flushed count (non-decreasing,
    # or in conflict; it bounds every later eligible event's), the next session's boot, n_units
    ok = {s: w for s, w in witnesses.items() if s not in conflicts}
    # pass 2: the chain
    seen, last, prev = set(), None, None
    for event in events():
        if event.get("kind") != "percept":
            continue
        reason, _x, category, proto = _percept_refusal(event, width, n_units, seen, last)
        if reason in ("duplicate_id", "seq_regression"):
            continue
        if reason is None:
            seen.add(event["event_id"])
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
            prev = None
            continue
        pseq = int(event["pseq"])
        if prev is not None and prev[0] == session and prev[1] + 1 == pseq:
            yield prev[2], category
        prev = (session, pseq, event["x"])


def journal_archive_reader(path, *, width, n_units, current_session=None):
    """`archive_reader` over a home's journal: callable(n) -> the first n pairs, streamed from the
    BinLog in two passes (`stream_transition_pairs`); a payload that is not an episode is skipped."""
    from itertools import islice

    from snn_data_lake.substrate.home import _T_EPISODE, _log, unpack_episode

    def events():
        # dedup=False: streamed from disk, nothing resident (the shared dedup log keeps the lake)
        for payload in _log(path, dedup=False).replay():
            if payload[:1] == _T_EPISODE:
                yield unpack_episode(payload[1:])

    def read(n):
        return islice(
            stream_transition_pairs(
                events, width=width, n_units=n_units, current_session=current_session
            ),
            n,
        )

    return read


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
        # CI0 commit 3a: the earn-your-place prune switch. True = today's engine; False = no refit
        # drops a unit (CI1 runs every arm with it off, D-437; presized controls need it off).
        prune=True,
        # CI0 commit 4: the task-scope TOKEN (an int, or None = today's unscoped engine). Data, not
        # a mode: ONE predicate (`_in_scope`) decides membership for observe, hydration and refit.
        task_scope=None,
        # CI0 commit 1b: presize the FIRST refit with this many units drawn from the grower's own
        # candidate distribution on a SEPARATE generator. 0 = today's engine (no draw, no state).
        presize=0,
        # CI0 commit 5: with a scope set, the refit solves only the current classes' readout columns;
        # every past class column stays byte-identical on existing units and 0 on new ones.
        # Under scopes units only ACCUMULATE (CI0's frozen design): the admission records
        # `prune: scoped_no_prune` and those units are final -- no later prune may drop them
        # (grower.admit_percept guard 1, A+B ruled 2026-12-10).
        scoped_refit=False,
        # Owner 2026-12-11 ("Readout that forgets by design is not acceptable"); design row
        # docs/handoff/DELTA-REFIT-NO-FORGET-ROW-1211.md r1.1. True: the refit's readout is solved over
        # every pair ever buffered (sufficient statistics of evicted pairs + the window), and prune keeps
        # any unit an archived answer needs. False (default): today's window refit, byte-identical.
        full_history=False,
        # grower-gram-bvls-DESIGN-1211.md r1: the refit's signed solve in Gram form (default off, byte-identical)
        gram_refit=False,
    ):
        if not isinstance(scoped_refit, bool):
            raise ValueError(f"scoped_refit must be a bool, got {scoped_refit!r}")
        if (
            scoped_refit and prune
        ):  # the prune re-solves beta over remapped rows; CI1 never pairs them
            raise ValueError("scoped_refit needs prune=False")
        self._scoped_refit = scoped_refit
        if not isinstance(presize, int) or isinstance(presize, bool) or presize < 0:
            raise ValueError(f"presize must be an int >= 0, got {presize!r}")
        self._presize = presize
        self.presize_report = (
            None  # {L, live, dead} after the presized refit (dead units: reported, never redrawn)
        )
        self.presize_waits = (
            0  # presized refits skipped because the buffer held fewer training rows than L
        )
        # AMENDMENT-CI0v3-CI1v6-1210 A1: an unscoped CI1 control arm declares its no-prune mode with
        # ci1_arms.ControlNoPrune (falsy: prune OFF). The mode is fixed HERE, at construction, by a
        # seal the token issues to this engine; admission reads the seal, never a settable flag.
        self._prune_token, self._prune_seal = None, None
        if getattr(prune, "mode", None) == "control_no_prune" and not isinstance(prune, bool):
            if scoped_refit:
                raise ValueError("control_no_prune is for UNSCOPED arms; scoped_refit has its own")
            self._prune_token = prune
            self._prune_seal = prune.seal(
                task_scope=task_scope, scoped_refit=scoped_refit, presize=presize, l_max=l_max
            )
            prune = False
        if not isinstance(prune, bool):
            raise ValueError(f"prune must be a bool, got {prune!r}")
        self._prune = prune
        if task_scope is not None and (
            not isinstance(task_scope, int) or isinstance(task_scope, bool) or task_scope < 0
        ):
            raise ValueError(f"task_scope must be None or an int >= 0, got {task_scope!r}")
        self._scope = task_scope
        self._buf_s = []  # CI0: the scope token each buffered pair was observed under
        self._buf_o = []  # CI0 4b: each buffered pair's origin: live / hydrated / replay
        self.refit_every = int(refit_every)
        self.full_history = bool(full_history)
        if self.full_history and (task_scope is not None or scoped_refit):
            # compose of PR 23 onto the landing (2026-12-14): full_history solves beta over EVERY
            # evicted pair and every class column, while CI0 trains on in-scope pairs only (R-5) and
            # a scoped refit keeps past class columns byte-identical (commit 5). The two were never
            # designed together, so the combination is refused until A+B rule on it.
            raise ValueError("full_history is not composed with task_scope / scoped_refit")
        self.gram_refit = bool(gram_refit)
        #: grower-refit-estop-yield-DESIGN-1211.md r1: a zero-argument callable (None = never yield) the refit
        #: threads into its solves while they are abortable; true abandons the refit before its next durable
        #: write and the engine keeps what it had (the daemon wires a queued E-STOP here)
        self.abort_check = None
        self.refit_abandoned = 0  # in memory only (not in the blob); one log line per abandon
        self._yield_snap = None  # the rollback point of the half that is running (see _refit)
        #: full_history: callable(n) -> the first n evicted pairs, in eviction order, as
        #: [(pack_percept(x) string, category)], read from the lake (the `percept` slot `x`)
        self.archive_reader = None
        self._n_evicted = 0  # pairs dropped from the buffer (full_history only)
        self._arch = None  # {"G", "H", "u", "n", "ids", "crc"}: float64 statistics of evicted pairs
        self._arch_dirty = False  # an eviction or a restore the statistics could not fold
        self.arch_stale = (
            0  # refits that found an archived unit's W or b changed (re-read, never solved)
        )
        self.arch_rereads = 0
        #: decision 2's answer ladder (2026-12-15): refits adopted at rung a / b, refused at rung c
        self.answer_rungs = {"a": 0, "b": 0, "c": 0}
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
        # guard 1 (A+B 2026-12-10): units admitted by a no-prune scoped_refit are FINAL (never pruned)
        self._final_units = set()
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
        self._main_parity = bool(PERCEPT_MAIN_PARITY)  # R3: read once, as T4_SIGN_LIVE
        self._t5_live = bool(T5_COMMIT_LIVE)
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

    def observe(self, features, category, origin="live"):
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
        if origin not in ("live", "replay"):  # CI0 4b: "hydrated" is hydration's alone
            raise ValueError(f"an observed pair's origin is live or replay, got {origin!r}")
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
            self._buf_s.append(self._scope)
            self._buf_o.append(origin)
            if len(self._buf_x) > self.buffer_cap:
                x0 = self._buf_x.pop(0)
                y0 = self._buf_y.pop(0)
                self._buf_s.pop(0)
                self._buf_o.pop(0)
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
                if self.online_readout is not None:  # L1c: learn from the pair just scored
                    frozen = None
                    if self._scoped_refit and self._scope is not None:  # CI0 commit 6 (R-6e)
                        current = {
                            y
                            for y, s in zip(self._buf_y, self._buf_s, strict=True)
                            if s == self._scope
                        }
                        frozen = sorted(self._categories - current - {cat})
                    if frozen is None:  # today's three-argument call, unchanged on the default path
                        self._readout_charge += self.online_readout.learn(m, S[0], cat)
                    else:
                        self._readout_charge += self.online_readout.learn(
                            m, S[0], cat, frozen=frozen
                        )
        self._prev = feats
        self._pending_prediction = None
        self._prev_cat = cat
        self._categories.add(cat)
        self.observed += 1
        return cat

    def break_chain(self):
        """CI-IN K1 (D-442 item 2): forget the previous percept at a recording boundary, so the next
        `observe` buffers no (last percept of the old recording -> first category of the new) pair.
        Without it a class-incremental task boundary pairs a past-class percept with a current label
        (rehearsal by construction). Clears the live chain only: the buffer, the counters and the
        model are untouched. Called by the CI1 harness at every recording start; CI0's scope reset
        reuses it (one reset, P2).
        distinct-from: the refused-write reset in `observe` above, which clears `_prev` and the
        pending prediction but keeps `_prev_cat` (a write gap is not a recording boundary)."""
        self._prev = None
        self._pending_prediction = None
        self._prev_cat = None

    def _in_scope(self, s):
        """CI0: THE one membership predicate (observe tags, hydration refuses, refit selects by it)."""
        return self._scope is None or s == self._scope

    @property
    def scope_violations(self):
        """CI0 R-2: buffered pairs the predicate rejects (0 on every clean path)."""
        return sum(not self._in_scope(s) for s in self._buf_s)

    def begin_scope(self, token):
        """CI0: start task scope `token`: drop every buffered pair of another scope and break the
        chain (CI-IN's `break_chain`, the ONE reset), so no pair spans the boundary."""
        if not isinstance(token, int) or isinstance(token, bool) or token < 0:
            raise ValueError(f"a scope token is an int >= 0, got {token!r}")
        self._scope = token
        keep = [i for i, s in enumerate(self._buf_s) if self._in_scope(s)]
        self._buf_x = [self._buf_x[i] for i in keep]
        self._buf_y = [self._buf_y[i] for i in keep]
        self._buf_s = [self._buf_s[i] for i in keep]
        self._buf_o = [self._buf_o[i] for i in keep]
        self.break_chain()

    def buffered_pairs(self):
        """CI0 4b: (scope, class, origin) of every buffered pair, oldest first (CI1's R-L2 ledger)."""
        return list(zip(self._buf_s, self._buf_y, self._buf_o, strict=True))

    def restore_transitions(self, events, *, n_units=None, current_session=None, adopted=None):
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
            scope=self._scope,
            adopted=adopted,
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
            "out_of_scope": out["out_of_scope"],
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
        # counted in hydrate_transitions' pass 2, never by a walk of its own: a re-iterable
        # journal source re-reads the lake per iteration (bounded boot: test_bounded_boot_walk_count)
        self._percepts = int(out["percepts"])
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
        self._buf_s = [self._scope] * len(self._buf_x)
        self._buf_o = ["hydrated"] * len(self._buf_x)
        # CI0 commit 7: UNION, never assign (the construction-time set is empty today, so None is
        # unchanged; a scoped reopen keeps the seen-set's past classes)
        self._categories |= set(out["categories"])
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
        if self.full_history and self._n_evicted and self.archive_reader is None:
            self._refit_record("archive_reader", n_tr=0, added=0, pruned=0, replaced=False)
            return  # never solve without the archive (design r1.1 section 2)
        buf_x, buf_y = self._buf_x, self._buf_y
        if (
            self._scope is not None
        ):  # CI0 R-5: train on in-scope pairs only (None: every pair, as today)
            keep = [i for i, s in enumerate(self._buf_s) if self._in_scope(s)]
            buf_x, buf_y = [buf_x[i] for i in keep], [buf_y[i] for i in keep]
        n = len(buf_x)
        holdout = refit_holdout(n)
        # a prediction needs at least two categories to tell apart, and at least as many
        # training rows as there are categories to tell them apart WITH
        n_cat = len(set(buf_y))
        if holdout < REFIT_MIN_HOLDOUT or n_cat < 2 or (n - holdout) < n_cat:
            return
        x = torch.tensor(buf_x, dtype=torch.float32)
        y = torch.tensor(buf_y, dtype=torch.long)
        # L1a (2026-09-05): the measurement slice COVERS THE CATEGORY MARGINAL (recency-mixed), not the
        # most recent third -- growth/ng_snn.marginal_holdout, the ONE window this engine and NGSNN
        # share; the floors are computed against each held-out row's true stream predecessor.
        from snn_data_lake.growth.ng_snn import marginal_holdout

        tr_list, va_list = marginal_holdout(buf_y, holdout)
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
        # CI0 1b, BUILD-PLAN P4(a): a presized first fit needs at least L training rows, else the readout
        # is underdetermined; it WAITS (no fit, counted) rather than fitting fewer rows than units.
        if self._presize and self._model is None and len(tr_list) < self._presize:
            self.presize_waits += 1
            return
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
        # PER-REFIT CANDIDATE SEED (one-grower-t2t3-admission-1205.md section 10, dev seeds): seeding every
        # refit with self.seed replayed one candidate stream, so an adopted row could be drawn and win
        # again (identical units). Oracle FIX ROW step 3 (ORACLE-BLOCK-RESULT-1212.md): the batch id
        # alone still replayed one stream across every refit the slot refused after the fit (no
        # admission, no new batch id), so the refit's tick joins the key: `refit_seed`.
        model = NGSNN(
            l_max=self._l_max,
            eps_tol=self._eps_tol,
            T=self._T,
            device=dev,
            seed=(
                self.seed
                if self._main_parity
                else refit_seed(self.seed, self._batch_cursor(), self.ticks)
            ),
            gram_refit=self.gram_refit,
            admit_order="legacy" if self._main_parity else "lex",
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
        presized = bool(self._presize) and prev is None
        # CI0 commit 5 (variant (a)): with a scope set, the readout is as wide as the vocabulary
        m_vocab = (
            max(self._categories) + 1 if self._scope is not None and self._categories else None
        )
        if (
            presized
        ):  # CI0 1b: the first refit is seeded with L drawn units (the ONE seeded-start path)
            seed_W, seed_b = self._presize_draw(model, int(x_tr.shape[1]))
        model.fit(x_tr, y_tr, init_W=seed_W, init_b=seed_b, m=m_vocab)
        frozen = None  # the columns T4's sign_resolve keeps as constants (A+B 2026-12-10)
        if self._scoped_refit and self._scope is not None:
            frozen = self._freeze_past_columns(model, prev, set(buf_y))
        if presized:
            S = model._rates(
                x_tr.to(model.device).float(), model.W[: self._presize], model.b[: self._presize]
            )
            live = int((S.sum(dim=0) > 0).sum().item())
            self.presize_report = {"L": self._presize, "live": live, "dead": self._presize - live}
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
        ladder = None
        if self.full_history and prev is not None and prev.beta is not None and self._n_evicted:
            # decision 2 (A+B 2026-12-15): the FINAL model (pruned W/b, full-history beta, final signs)
            # keeps every archived answer `prev` gives correctly, judged before admission and any write
            ladder = self._answer_ladder(model, prev, x_tr, y_tr, inherited, n_before, protect)
            if (
                ladder is None
            ):  # rung c: no candidate keeps every correct archived answer; adopt nothing
                model.yield_check = None
                self._pruned = pruned_before
                self._row_for_kept_model(x_te, y_te, va_list)
                self._refit_record(
                    "answer_flip", n_tr=len(tr_list), added=0, pruned=0, replaced=False
                )
                return
            model, self._pruned = ladder["model"], ladder["pruned"]
        elif self._prune:
            self._pruned = model.prune_unearned(x_tr, y_tr, protect=protect)
        else:
            self._pruned = 0
        model.yield_check = None  # the admission, label, admit and T4 deposit below run unarmed
        keep = getattr(model, "last_keep", None) if self._prune else None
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
            self._zero_rows = model.sign_resolve(
                x_tr, y_tr, [int(p[2]) for p in self._placement], frozen=frozen
            )
            self._sign_solve_s = time.perf_counter() - t0
        if self.full_history:
            self._full_history_solve(model, x_tr, y_tr, ladder=ladder)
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

    def _archive_evicted(self, x, y):
        """Fold one evicted pair into the statistics under the current units, or mark them dirty."""
        self._n_evicted += 1
        m, a = self._model, self._arch
        if m is None or a is None or self._arch_dirty or a["ids"] != list(self._unit_ids):
            self._arch_dirty = True
            return
        import numpy as np

        s = m._rates(torch.tensor([x], dtype=torch.float32), m.W, m.b)[0].double().numpy()
        if y >= a["H"].shape[1]:
            a["H"] = np.pad(a["H"], ((0, 0), (0, y + 1 - a["H"].shape[1])))
        a["G"] += np.outer(s, s)
        a["H"][:, y] += s
        a["u"] += s
        a["n"] += 1

    #: rows decoded per chunk of the archive re-read (64 floats x 65536 rows = 16 MiB as float32)
    REREAD_CHUNK = 65536

    def _reread_chunks(self):
        """The evicted pairs from the lake, decoded from their stored bytes (never re-encoded), in
        chunks of REREAD_CHUNK rows: (X float32 tensor, ys list). Memory is one chunk, never the
        archive; each caller streams its own pass. The count is checked when the pass ends. Decoded
        straight to float64 arrays (the same little-endian doubles `unpack_percept` reads, without
        a Python float per value: decode was 78% of a refit at 3e5 pairs)."""
        import numpy as np

        n, xs, ys = 0, [], []

        def chunk():
            return torch.from_numpy(np.stack(xs)).float(), ys

        for text, c in self.archive_reader(self._n_evicted):
            # the codec `unpack_percept` reads: v1 ("v1:" + base64(zlib(...)), CI-IN) or the pre-CI-IN
            # v0 (bare base64); compose of PR 23 onto the landing 2026-12-14 (PR 23 wrote v0 only)
            try:
                if text.startswith(PERCEPT_CODEC):
                    raw = zlib.decompress(
                        base64.b64decode(text[len(PERCEPT_CODEC) :].encode("ascii"), validate=True)
                    )
                else:
                    raw = base64.b64decode(text.encode("ascii"), validate=True)
            except (ValueError, AttributeError, zlib.error):
                raw = b""
            if not raw or len(raw) % 8:
                raise RuntimeError("archive re-read: a stored percept is not whole float64s")
            xs.append(np.frombuffer(raw, dtype="<f8"))
            ys.append(int(c))
            n += 1
            if len(xs) == self.REREAD_CHUNK:
                yield chunk()
                xs, ys = [], []
        if xs:
            yield chunk()
        if n != self._n_evicted:
            raise RuntimeError(f"archive re-read returned {n} of {self._n_evicted} pairs")
        self.arch_rereads += 1

    def _answer_protect(self, prev, inherited):
        """Inherited unit rows whose removal would change any archived pair's predicted class (the
        `decide` rule: argmax of S @ beta; a silent row answers the prior whatever beta is, so it
        never changes). Side-effect free: `decide`'s abstention counters are not touched.

        Since 2026-12-15 the refit does not call it (the answer ladder judges the final model);
        `grower.commit_percept` still does, per unit and under the old beta, then checks jointly."""
        if not self._n_evicted or prev.beta is None:
            return []
        rows, out = range(min(inherited, int(prev.beta.shape[0]))), set()
        for X, _ in self._reread_chunks():
            S = prev._rates(X.to(prev.device), prev.W, prev.b)
            scores = S @ prev.beta
            live = S.abs().sum(dim=1) != 0
            base = scores.argmax(dim=1)[live]
            for j in rows:
                if j in out:
                    continue
                col = S[:, j : j + 1]
                if not bool(col.any()):
                    continue  # a unit silent on these archived pairs cannot change their answers
                alt = (scores - col * prev.beta[j : j + 1]).argmax(dim=1)[live]
                if bool((alt != base).any()):
                    out.add(j)
        return sorted(out)

    def _stats_pass(self, model):
        """One archive pass: float64 G/H/u/n of every evicted pair under ALL of `model`'s rows."""
        import numpy as np

        L = int(model.W.shape[0])
        G, H = np.zeros((L, L)), np.zeros((L, 0))
        u, n = np.zeros(L), 0
        if self._n_evicted:
            for X, ys in self._reread_chunks():
                S = model._rates(X.to(model.device), model.W, model.b).double().cpu().numpy()
                if max(ys) >= H.shape[1]:
                    H = np.pad(H, ((0, 0), (0, max(ys) + 1 - H.shape[1])))
                for c in set(ys):
                    H[:, c] += S[np.array(ys) == c].sum(axis=0)
                G, u, n = G + S.T @ S, u + S.sum(axis=0), n + len(ys)
        return {"G": G, "H": H, "u": u, "n": n}

    def _archive_stats(self, model, inherited):
        """The archive statistics under every FITTED row of `model` (inherited + new, before the
        prune), indexed by row. Writes nothing: `stale` is counted when a ladder candidate is adopted.
        Reuses the folded archive (no pass) when the fit added no row and the archive is clean and
        current; otherwise one pass, the one `_full_history_solve` paid when the unit set changed."""
        L = int(model.W.shape[0])
        crc = [self._unit_crc(model, i) for i in range(L)]
        a, ids = self._arch, list(self._unit_ids[:inherited])
        stale = False
        if a is not None:
            old = dict(zip(a["ids"], a["crc"], strict=True))
            stale = any(u in old and old[u] != c for u, c in zip(ids, crc, strict=False))
        if (
            a is not None
            and not stale
            and not self._arch_dirty
            and L == inherited
            and a["ids"] == list(self._unit_ids)
        ):
            out = {"G": a["G"].copy(), "H": a["H"].copy(), "u": a["u"].copy(), "n": a["n"]}
        else:
            out = self._stats_pass(model)
        out["stale"] = stale
        return out

    def _final_signs(self, n_rows, inherited, n_before):
        """The Dale sign every fitted row will carry once admitted (None unsigned): inherited rows keep
        their placement sign, new rows take `label_percept`'s draw (place_labeled, roles=None, is
        exactly `place` with the same seed). Pure: no batch cursor, no unit id, no engine RNG."""
        if not self._signed:
            return None
        from snn_data_lake.growth.placement import place

        signs = [int(p[2]) for p in self._placement[:inherited]]
        n_new = n_rows - inherited
        if n_new > 0:
            drawn = place(n_new, seed=(self.seed * 1_000_003) + n_before, region="cortex")
            signs += [int(s) for _, _, s in drawn]
        return signs

    def _solve_from_stats(self, stats, keep, model, x_tr, y_tr, signs):
        """The full-history readout (archive rows `keep` + the window's training rows under `model`,
        whose rows ARE `keep`). Pure: no `_arch` write. Returns (float32 beta on device, m_out)."""
        import numpy as np

        from snn_data_lake.growth.ng_snn import (
            bounded_solve_gram,
            check_signed_rows,
            project_to_signs,
        )

        keep = list(keep)
        L = len(keep)
        G = stats["G"][np.ix_(keep, keep)]
        H = stats["H"][keep]
        u = stats["u"][keep]
        S_tr = model._rates(x_tr.to(model.device), model.W, model.b).double().cpu().numpy()
        yt = [int(v) for v in y_tr.tolist()]
        m_tot = max(H.shape[1], int(model.beta.shape[1]), max(yt) + 1)
        Ht = np.zeros((L, m_tot))
        Ht[:, : H.shape[1]] = H
        for c in set(yt):
            Ht[:, c] += S_tr[np.array(yt) == c].sum(axis=0)
        Gt = G + S_tr.T @ S_tr
        mu = (u + S_tr.sum(axis=0)) / (stats["n"] + len(yt))
        gamma = model.c1 * np.exp(-model.k * mu) + model.c0
        beta = torch.tensor(bounded_solve_gram(Gt, Ht, gamma, signs), dtype=torch.float32)
        if signs is not None:
            beta = project_to_signs(beta, signs)
            check_signed_rows(beta, signs)
        return beta.to(model.device), m_tot

    @staticmethod
    def _quiet_decide(model, S, beta):
        """`decide` with the model's abstention counters left as they were."""
        keep = (model.last_abstentions_, model.last_unanswerable_, model.last_tied_)
        try:
            return model.decide(S, beta)
        finally:
            model.last_abstentions_, model.last_unanswerable_, model.last_tied_ = keep

    #: the answer an abstaining row is read as by decision 2: never a class (labels index beta's
    #: columns, so they are >= 0; `_answer_flips` checks it), so an abstention never matches a label
    ABSTAIN = -1

    @classmethod
    def _marked_answers(cls, model, S, beta):
        """`decide` (counters untouched), with every row that carries no answer -- silent, or every
        score tied, the rows `decide` answers from the prior -- read as ABSTAIN. Mirrors `decide`'s
        own silent/tied test (NGSNN.decide), read on the same S and beta."""
        pred = cls._quiet_decide(model, S, beta)
        scores = S @ beta
        none = (S.abs().sum(dim=1) == 0) | (scores == scores[:, :1]).all(dim=1)
        return torch.where(none, torch.full_like(pred, cls.ABSTAIN), pred)

    @staticmethod
    def _decision2_rows(a, y):
        """The archived pairs decision 2 protects: those `prev` answers correctly (A+B 2026-12-15)."""
        return a == y

    def _answer_flips(self, prev, cand, beta):
        """Decision 2 as narrowed (A+B 2026-12-15): True when any archived pair that `prev` (its own
        beta and prior) answers CORRECTLY -- answer == the label `_reread_chunks` yields -- is
        answered any other way under (cand's W/b, `beta`, cand's prior). A change to an abstention
        counts (ABSTAIN is never a label); a wrong or abstaining answer may change. One streamed
        pass, stopped at the first change. `_commit_flips` goes through here too, so the T5
        commit's joint check (grower.commit_percept) narrows the same way."""
        for X, ys in self._reread_chunks():
            y = torch.tensor(ys, dtype=torch.long)
            if bool((y < 0).any()):
                raise RuntimeError("decision 2: an archived label is negative (the ABSTAIN marker)")
            Xd = X.to(prev.device)
            a = self._marked_answers(prev, prev._rates(Xd, prev.W, prev.b), prev.beta).cpu()
            b = self._marked_answers(cand, cand._rates(Xd.to(cand.device), cand.W, cand.b), beta)
            mask = self._decision2_rows(a, y)
            if bool((a[mask] != b.cpu()[mask]).any()):
                return True
        return False

    @staticmethod
    def _candidate(model):
        """A copy of the fitted model for one ladder rung: the prune rebinds W, b, beta, signs and
        last_keep (never in place), so a shallow copy with its own signs list and solve counters
        leaves `model` untouched. No RNG is drawn or copied (the generator is shared, never used by
        the prune)."""
        import copy

        cand = copy.copy(model)
        cand.signs = None if model.signs is None else list(model.signs)
        cand.gram_counts = dict(model.gram_counts)
        return cand

    def _commit_flips(self, m, drop):
        """True when dropping the units `drop` together (the T5 commit's install: kept rows of W, b,
        beta, no re-solve) changes any archived answer `m` gives correctly (`_answer_flips`, decision
        2 as narrowed 2026-12-15). Writes nothing."""
        if not drop or not self._n_evicted or m.beta is None:
            return False
        rows = [i for i, u in enumerate(self._unit_ids) if u not in set(drop)]
        cand = self._candidate(m)
        cand.W, cand.b = m.W[rows], m.b[rows]
        if cand.signs is not None:
            cand.signs = [cand.signs[i] for i in rows]
        return self._answer_flips(m, cand, m.beta[rows])

    def _answer_ladder(self, model, prev, x_tr, y_tr, inherited, n_before, protect):
        """Decision 2 (no CORRECT archived answer may change; narrowed by A+B 2026-12-15, see
        `_answer_flips`), A+B 2026-12-15. Rung a: the prune as today
        (pending protected); rung b: every inherited row protected too; each candidate's final beta is
        solved from ONE statistics pass over all fitted rows and checked against `prev` on every
        archived pair. Returns the first candidate that keeps every correct answer, or None (rung c: the
        refit adopts nothing). Writes nothing (abortable: runs while the yield check is armed)."""
        stats = self._archive_stats(model, inherited)
        L0 = int(model.W.shape[0])
        signs_all = self._final_signs(L0, inherited, n_before)
        rungs = [("a", protect)]
        if self._prune:
            rungs.append(("b", sorted(set(protect) | set(range(inherited)))))
        for rung, prot in rungs:
            cand = self._candidate(model)
            pruned = cand.prune_unearned(x_tr, y_tr, protect=prot) if self._prune else 0
            keep = getattr(cand, "last_keep", None) if self._prune else None
            keep = list(range(L0)) if keep is None else list(keep)
            signs = None if signs_all is None else [signs_all[i] for i in keep]
            beta, m_out = self._solve_from_stats(stats, keep, cand, x_tr, y_tr, signs)
            if not self._answer_flips(prev, cand, beta):
                self.answer_rungs[rung] += 1
                return {
                    "model": cand,
                    "pruned": pruned,
                    "stats": stats,
                    "keep": keep,
                    "signs": signs,
                    "beta": beta,
                    "m": m_out,
                }
        self.answer_rungs["c"] += 1
        return None

    def _full_history_solve(self, model, x_tr, y_tr, ladder=None):
        """Replace the window-solved beta with the solve over (every evicted pair + the window's
        training rows), from float64 statistics. The archive is rebuilt from the lake when the unit
        set changed or an archived unit's W or b moved (stale: never solved on). With `ladder` (the
        answer ladder's adopted candidate) the checked beta and the statistics restricted to the
        survivors are installed under the new ids: no second pass, no second solve."""
        ids = list(self._unit_ids)
        L = int(model.W.shape[0])
        if len(ids) != L:
            raise RuntimeError("full_history: unit ids do not match the model's rows")
        crc = [self._unit_crc(model, i) for i in range(L)]
        signs = list(model.signs) if (self._signed and model.signs is not None) else None
        if ladder is not None:
            if signs != ladder["signs"]:
                raise RuntimeError("full_history: admitted signs differ from the ones checked")
            import numpy as np

            st, keep = ladder["stats"], ladder["keep"]
            if st["stale"]:
                self.arch_stale += 1
            a = {
                "G": st["G"][np.ix_(keep, keep)],
                "H": st["H"][keep],
                "u": st["u"][keep],
                "n": st["n"],
                "ids": ids,
                "crc": crc,
            }
            self._arch, self._arch_dirty = a, False
            model.beta, model.m = ladder["beta"], ladder["m"]
            return
        a = self._arch
        if a is not None:
            old = dict(zip(a["ids"], a["crc"], strict=True))
            if any(u in old and old[u] != c for u, c in zip(ids, crc, strict=True)):
                self.arch_stale += 1
                a = None
        if a is None or self._arch_dirty or a["ids"] != ids:
            a = self._stats_pass(model)
        a["ids"], a["crc"] = ids, crc
        self._arch, self._arch_dirty = a, False
        model.beta, model.m = self._solve_from_stats(a, range(L), model, x_tr, y_tr, signs)

    def backfill_archive(self, n_evicted):
        """Switch-on (design r1.1 section 7): the lake holds `n_evicted` pairs older than the buffer;
        the next refit re-reads all of them through `archive_reader`."""
        if not self.full_history:
            raise ValueError("backfill_archive needs full_history=True")
        self._n_evicted, self._arch, self._arch_dirty = int(n_evicted), None, True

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

    def _freeze_past_columns(self, model, prev, current):
        """CI0 commit 5, R-6b: every column of a class NOT in the current scope's buffer is restored
        to its value before this refit on the inherited unit rows (the leading rows, grow-on-top) and
        is 0 on the rows this refit added. The ridge solve is column-wise independent, so this equals
        solving the current columns only. Requires prune off (no row remap). Returns the frozen
        column indices (T4's sign_resolve keeps them fixed)."""
        beta = model.beta
        frozen = []
        n0 = int(prev.W.shape[0]) if prev is not None and prev.W is not None else 0
        old = prev.beta if prev is not None and prev.beta is not None else None
        for c in sorted(self._categories - current):
            if c >= int(beta.shape[1]):
                continue
            beta[:, c] = 0.0
            if old is not None and c < int(old.shape[1]) and n0:
                beta[:n0, c] = old[:n0, c].to(beta.device)
            frozen.append(c)
        return frozen

    def _presize_draw(self, model, d):
        """CI0 1b: `presize` units from the grower's own candidate distribution (uniform in
        [-Lam, Lam] per scale, `candidate_lifecycle.draw_and_score`), scales cycled in order, on a
        generator of its own (SeedSequence(seed, spawn_key=(0xC10, 1))) so the grower's stream is
        untouched."""
        import numpy as np

        g = torch.Generator().manual_seed(
            int(np.random.SeedSequence(self.seed, spawn_key=(0xC10, 1)).generate_state(1)[0])
        )
        lams = list(model.lambdas)
        W = torch.empty(self._presize, d)
        b = torch.empty(self._presize)
        for i in range(self._presize):
            lam = lams[i % len(lams)]
            W[i] = (torch.rand(d, generator=g) * 2 - 1) * lam
            b[i] = (torch.rand(1, generator=g)[0] * 2 - 1) * lam
        return W, b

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
    # ONE-WAY-DOOR MARKER (A+B DEVIATION ruling 2026-12-10). A blob whose engine holds any no-prune
    # admitted (final) unit is tagged v2-final, and ONLY then: a pruned-only home stays v1, readable by
    # every older build. Why a tag bump and not an additive array: the builds before the compose
    # (3426012c3, measured) read a birth row with no birth_sleep as COMMITTED, so the unit is neither
    # pending nor protected and their prune may drop it and journal a unit_retire for a unit the
    # compose declared final -- a one-way door. Main (6380fd807) carries no unit ids at all and would
    # prune its row silently. Both trees already refuse a tag they do not name (`fmt != v1` returns
    # False): 3426012c3 then closes growth (growth_refused, "guard 2: the growth record is missing or
    # unreadable; the ledger holds active units"), and main starts ungrown, its documented contract
    # for an unreadable record. Neither can name a format it predates; the refusal is the tag itself.
    GROWTH_FORMAT_FINAL = "ngsnn.growth.v2-final"
    GROWTH_FORMATS = (GROWTH_FORMAT, GROWTH_FORMAT_FINAL)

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
            extra["arch_n_evicted"] = np.array(int(self._n_evicted), dtype=np.int64)
            extra["arch_dirty"] = np.array(int(self._arch_dirty), dtype=np.int64)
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
            fmt=np.array(self.GROWTH_FORMAT_FINAL if self._final_units else self.GROWTH_FORMAT),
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
                if str(z["fmt"]) not in self.GROWTH_FORMATS:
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
        if z_arch and not self.full_history:
            return False  # a full-history archive is never dropped by a flag-off restore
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
            self._arch_dirty = bool(int(z_arch["arch_dirty"]))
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
        }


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
