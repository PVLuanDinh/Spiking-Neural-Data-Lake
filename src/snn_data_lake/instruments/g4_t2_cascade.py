"""G4 T2's positive control on the grown cascade (PC-X; design specs/022-unified-brain-arc/evidence/g4-t2-cascade/
DESIGN-PCX-1214.md).

Why: the W1 control (g4_part_d) handed the learner every planted unit its grown units reached, so the
learner read the two witnesses beside about a hundred decoys and the control was REFUSED (learner dilution,
PC-R FAIL and the dilution sweep, 2026-12-05). With the grown cascade (PR 45, option A) a grown unit READS
its afferents' spikes through frozen links and is ONE feature for the learner. PC-X grows LINK-ONLY units
(every input line masked at zero, `grown_cascade.fit_linked(masked=all)`), so a grown unit can only carry
what its kernel-drawn sources carry; the planted units are sources only (output synapses ineligible, never
deposited), so the learner reads grown units and nothing else.

One arm: the canonical incumbent with its stack OFF on problem B = c1d (C16's PASS problem). The planted
sheet is g4_part_d.planted_world (witnesses 0 and 1 in a cluster at the growth site, decoys filling the
sheet at the record's density). Grown units are placed at the site as g4_part_d.reach_u places them,
admitted one at a time; each draws K link sources without replacement from the planted units (r3:
never from grown units) with p proportional to wiring_prior.attach_probabilities (W1's draw); links start at w0 (one arrival
fires the unit); r4 keeps the draws grown_cascade.keep_linked scores best on the taught labels (K = 2, LINK_RULE
"keep"; r2/r3 kept one frozen relay, K = 1) and freezes them; after each admission the arm is taught one attempt
of E epochs. U = admitted grown units when the attempt solves validation stably; censored at budget + 1.

Cells: CORRECT (the record's kernel on the planted positions), POS-SHUFFLED (positions permuted, witnesses
and decoys together), and the red INCAPABLE (CORRECT positions, the two witnesses replaced by C16's
INCAPABLE pair: same count and norm, one word slot each) which must stay censored.
Reading: d = U(POS-SHUFFLED) - U(CORRECT) per seed; SEPARATES iff `paired_statistic.contrast` is MET at
S = 8 AND the INCAPABLE red holds on every seed; otherwise REFUSED (insensitive instrument), never RED.

The record is a PLANTED kernel record (`planted_record`): the generator's own kernel (T2's positive control
is "the generator's own (correct) kernel vs its position-shuffled twin", g4-wiring-prior.md 3.3), Part
B-shaped so wiring_prior reads it, marked `planted`, carrying `um_per_step` for the delay rule. It is never
a measured placement source: `grown_cascade.MEASURED_PLACEMENT_SOURCES` stays empty and no live admission
reads this module. No Brain, no lake, no H01 file.

  PYTHONUTF8=1 PYTHONPATH=src python -m snn_data_lake.instruments.g4_t2_cascade        (self-check)
"""

import json
import math
import random
import statistics
import sys
import zlib
from dataclasses import replace

import numpy as np

from snn_data_lake.gates.unit_label_gate import require_admissible
from snn_data_lake.growth.grown_cascade import (
    Link,
    cascade_latencies,
    chain_of,
    check_links,
    delay_of,
    depth_of,
    fit_linked,
    keep_linked,
    keep_scores,
    link_distance_um,
)
from snn_data_lake.growth.grown_code import GrownUnit, _psp
from snn_data_lake.growth.placement import place_labeled
from snn_data_lake.infra.paired_statistic import contrast
from snn_data_lake.instruments.g4_part_d import (
    BATCH,
    CENTRE_UM,
    G4_BLOCK,
    PAIRS,
    PROBLEM,
    REFUSED,
    REGISTERED,
    SEPARATES,
    SITE,
    SeedRefused,
    density,
    planted_world,
    shuffle_positions,
)
from snn_data_lake.readout.interaction_learning import text_features

#: T2's positive-control seeds (g4-wiring-prior.md 3.3); a reading on them needs the written go
POSITIVE_CONTROL_SEEDS = tuple(range(10410, 10418))
#: T2's confirmatory seeds: never read by the positive control (lens B fold 1)
T2_SEEDS = tuple(range(10400, 10408))
#: Report-only dev look (2026-12-14): G4's generator-development block, after the dilution sweep's 10572-10579
DEV_SEEDS = tuple(range(10584, 10592))
#: PORT = the port precondition (lens A fold 1): CORRECT positions with the first two grown units FORCED to
#: link one witness each (plus K - 1 kernel-drawn sources) -- the learner must solve B from link units that
#: carry the witnesses among decoys, or nothing PC-X reads means anything. INCAPABLE-SHUFFLED = the red under
#: the shuffled positions (lens A fold 4), report-only.
CELLS = ("PORT", "CORRECT", "POS-SHUFFLED", "INCAPABLE", "INCAPABLE-SHUFFLED")
MIN_LIVE = 4  # fewer uncensored CORRECT seeds than this: REFUSED (uninformative), section 7
PORT_BAR = 7  # PORT must solve validation AND future on at least 7 of the 8 seeds
#: r2: link sources per grown unit (r1's K = 4: an OR of a witness and decoys never let PORT solve; design
#: section 8). r2/r3: one source = a frozen relay read through the cascade; r4 (section 14): best of two.
K = 2  # r4: two kernel draws, KEEP keeps the best (section 11's rule at 9e3 passes K = 1, 2; fails 3, 4)
BUDGET = 64  # grown units per arm before censoring: g4_part_d.BUDGET (U_reach's budget)
EPOCHS = 40  # epochs taught after each admission (one schedule stream across admissions; design section 2)
#: r2: FIT_EPOCHS = 0, links frozen at birth at w0 (the one-arrival weight). r1's 20 epochs of fit_linked drove
#: the witness link to zero or under a decoy's (design section 8); the fit path stays, unused at r2.
FIT_EPOCHS, FIT_ETA = 0, 0.05
#: r4 (2026-12-14): the link rule. "frozen" = r2/r3 (every drawn link kept at w0); "fit" = fit_linked for
#: FIT_EPOCHS (r4: FIT_EPOCHS > 0 alone no longer selects the fit; re-running r1 needs LINK_RULE = "fit" too);
#: "keep" = grown_cascade.keep_linked (the links whose arrival best separates the taught labels
#: stay at w0, the rest drop). design section 14.
#: r5 (section 15): "keep1" = KEEP with ONE tied draw kept, picked label-blind by
#: random.Random(f"g4t2/tie:{seed}:{unit_id}") (CORRECT and its twins share the stream: same seed and unit ids).
LINK_RULE = "keep1"
#: r3: grown relays are never drawn as sources (r2 on 10584: grown units entered the pool at the site and took
#: the draws, CORRECT drew no witness in 64; a relay of a relay adds no feature at K = 1). design section 9.
GROWN_SOURCES = False
#: the builder's threshold (stays 1.0); the 12-step grown window (T_POST_G 13)
THRESHOLD, WINDOW = 1.0, 12
W0_MARGIN = 1e-6  # relative margin over the one-arrival weight (float equality at the threshold)


def w0(tau):
    """A link's starting weight: the smallest at which ONE arrival fires the unit at the next step,
    threshold / psp(1) (r2: at the threshold itself a lone arrival never fires, psp(1) = exp(-1/tau) < 1)."""
    return THRESHOLD * math.exp(1.0 / tau) * (1.0 + W0_MARGIN)


N_CODE = 52  # the frozen code's width: every input line masked (link-only unit)

# Planted kernel record values (DESIGN-PCX-1214.md sections 3, 10, 11): sigma 30 um and lambda 100 um as the Part D
# fixtures (tests/test_g4_part_d.py); density 9e3 per mm^2 (r3 geometry rule, section 11: the fixture's 2.7e4 gives
# rho sigma^2 = 24, where the correct kernel's reach censors on half the seeds); a conduction length per step
# from the intracortical literature (0.3 m/s at 1 ms per step), ASSUMED; every planted distance is under it, so
# every delay is 0 (disclosed).
PLANTED_SIGMA_UM, PLANTED_DENSITY_PER_MM2, PLANTED_UM_PER_STEP = 30.0, 9.0e3, 300.0


def planted_record(
    sigma_um=PLANTED_SIGMA_UM,
    density_per_mm2=PLANTED_DENSITY_PER_MM2,
    um_per_step=PLANTED_UM_PER_STEP,
):
    """The positive control's PLANTED kernel record: Part B-shaped (wiring_prior reads it) and marked
    `planted` with its `um_per_step`; never a measured source and never read by a live admission."""
    return {
        "source": "part_b",
        "frame": "tangential",
        "planted": True,
        "a": 1.0,
        "sigma_um": float(sigma_um),
        "c": 0.0,
        "lambda_um": 100.0,
        "density_per_mm2": {"pooled": float(density_per_mm2)},
        "um_per_step": float(um_per_step),
    }


def um_per_step(record):
    """The record's ONE conduction length per step; a record without a finite positive value is refused."""
    v = record.get("um_per_step")
    if type(v) is not float or not v > 0.0 or v == float("inf"):
        raise ValueError(f"the kernel record carries no finite positive um_per_step: {v!r}")
    return v


class Sources:
    """The planted units as grown-code units, built on first draw (ids 0 and 1 = the witness pair, or
    INCAPABLE's pair; id i >= 2 = the (i - 2)-th decoy of the arm's seed that c16_embed can express; an
    inexpressible draw is skipped label-free, as g4_part_d.random_expressible skips it)."""

    def __init__(self, arm, pair, problem=PROBLEM):
        from snn_data_lake.instruments import delayed_cue as dc
        from snn_data_lake.instruments import growth_campaign as gc

        self.arm, self.gc = arm, gc
        witness = problem if problem == PROBLEM else problem.split(".")[0]  # c1dw.t64 -> c1dw
        self.units = {u.unit_id: u for u in gc.c16_units(arm, pair, witness)}
        self._dc, self._next_id, self._rng = dc, 2, random.Random(arm.seed)
        # r7: c16_embed's own numbers as arrays, only to skip draws it would clearly refuse (c1dw.t64: 90 %)
        texts, tau = sorted(set(arm.texts)), arm.learner.tau
        ranks = [arm.learner.encode(text_features(t, arm.learner.n_in)) for t in texts]
        steps = range(1, int(arm.learner.t_post) + 1)
        self._phis = [dc.code(t) for t in texts]
        self._psp = np.array([[[_psp(t - r, tau) for r in rk] for t in steps] for rk in ranks])

    def _refused(self, w):
        """True only when the draw's firing and silent texts overlap by more than 1e-9: c16_embed refuses it."""
        w = np.array(w)
        drive, peak = np.array(self._phis) @ w, (self._psp @ w).max(1)
        gap = drive - np.median(drive)
        if (np.abs(gap) < 1e-9).any():  # too close to call: left to the exact path
            return False
        return peak[gap > 0].min() < peak[gap < 0].max() - 1e-9

    def get(self, uid):
        dc = self._dc
        while uid not in self.units:
            # dc.decoy_units' stream and rule, one unit at a time (pinned to it by a test)
            w = [self._rng.gauss(0.0, 1.0) for _ in range(dc.N_IN)]
            if self._refused(w):
                continue
            theta = statistics.median(dc.dot(w, phi) for phi in self._phis)
            u = dc.ThresholdUnit(w, theta)
            try:
                self.units[self._next_id] = self.gc.c16_embed(self.arm, self._next_id, u.w, u.fires)
            except self.gc.C16Refused:
                continue
            self._next_id += 1
        return self.units[uid]


def _install(arm, planted, grown, first_grown):
    """The arm's port holds the drawn planted units (sources only: every output synapse ineligible) and
    the grown units (eligible); grown units' learned out weights are carried from the current segment."""
    current = {u.unit_id: u for u in arm.segment}
    units = sorted(planted, key=lambda u: u.unit_id) + [current.get(u.unit_id, u) for u in grown]
    arm._install(units)
    n_labels = len(arm.learner.responses)
    arm.learner._g9_context["out_eligible"] = [
        [u.unit_id >= first_grown] * n_labels for u in sorted(units, key=lambda u: u.unit_id)
    ]


def grow_unit(arm, label, sources, by_label, ids, record, stats=None):
    """One link-only grown unit: links to `ids` (kernel-drawn) start at w0. LINK_RULE "frozen" (r2/r3, or "fit"
    with FIT_EPOCHS == 0) keeps them there; "fit" fits them by fit_linked on the taught items with every input
    line masked; "keep" (r4) keeps the links keep_linked scores best on the taught items; "keep1" (r5) keeps
    one of them, picked label-blind (section 15); `stats["tied"]` counts tied units. Zero weights are
    dropped (a zero link is refused). Checked by check_links either way."""
    by_id = {u.unit_id: u for u in sources}
    ups = um_per_step(record)
    links = []
    for i in sorted(ids):
        dist = link_distance_um(by_label[i], label)
        s = by_id[i].sign
        links.append(Link(i, s, s * w0(arm.learner.tau), delay_of(dist, ups), dist, ups))
    tau = arm.learner.tau
    uid = label["unit_id"]
    if LINK_RULE == "frozen" or (LINK_RULE == "fit" and FIT_EPOCHS == 0):  # no taught item is read
        return _checked(arm, uid, tuple(links), by_id)
    items = []
    for ranks, y, p in arm.trace_items():
        t = cascade_latencies(sources, ranks, tau, requested=sorted(ids))
        items.append((ranks, y, p, {i: t[i] for i in ids}))
    if LINK_RULE in ("keep", "keep1"):
        kept_items = [(y, src_t) for _, y, _, src_t in items]
        if stats is not None:  # r5 fold B4: units where more than one draw tied at the top score
            sc = [v for v in keep_scores(links, WINDOW, kept_items) if v is not None]
            stats["tied"] += bool(sc) and sum(v >= max(sc) - 1e-12 for v in sc) > 1
        tie_seed = f"g4t2/tie:{arm.seed}:{uid}" if LINK_RULE == "keep1" else None
        lw = keep_linked(links, WINDOW, kept_items, tie_seed=tie_seed)
        links = tuple(replace(lk, weight=v) for lk, v in zip(links, lw, strict=True) if v != 0.0)
        return _checked(arm, uid, links, by_id)
    if LINK_RULE != "fit":
        raise ValueError(f"unknown link rule {LINK_RULE!r}")
    _, lw = fit_linked(
        [0.0] * N_CODE,
        links,
        THRESHOLD,
        WINDOW,
        tau,
        items,
        FIT_ETA,
        FIT_EPOCHS,
        zlib.crc32(b"g4t2/fit") ^ arm.seed ^ uid,
        masked=range(N_CODE),
    )
    links = tuple(replace(lk, weight=v) for lk, v in zip(links, lw, strict=True) if v != 0.0)
    return _checked(arm, uid, links, by_id)


def _checked(arm, uid, links, by_id):
    zero = (0.0,) * len(arm.learner.responses)
    probe = GrownUnit(uid, (0.0,) * N_CODE, THRESHOLD, WINDOW, 1, zero, pre=links)
    unit = replace(
        probe, depth=depth_of(probe, by_id), chain=chain_of(probe, by_id) if links else 0
    )
    check_links(unit, by_id)
    return unit


def check_seed(seed, go):
    """T2's confirmatory seeds are refused outright; every other registered seed (10400-10499) needs the go."""
    if seed in T2_SEEDS:
        raise SeedRefused(
            f"seed {seed} is T2's confirmatory block: the positive control never reads it"
        )
    if seed in REGISTERED and not go:
        raise SeedRefused(f"registered seed {seed} (10400-10499) needs the written go")


# ---- r6: the selective grown readout arm (SELECTIVE-GROWN-READOUT r2, 2026-12-17) ----
#: Every O2 row carries this label (lens A 8.2, lens B 9.3).
O2_LABEL = "PC-X readout arm (O2 r2 credit gate, stack OFF): positive-control dev look, not O2's measurement"
#: the pinned O2 text (docs/handoff/g4-o2-credit-gate-DRAFT-1205.md at 66d16c293)
O2_TEXT_SHA256 = "a577f8d2a24ac5fcd99061756df32c796259e0f783d1356204bc8f0ce173d241"
READOUTS = (None, "o2", "o2_sham", "o2_permsham")  # None = today's bytes
O2_T = 64  # trace time constant = n_min (O2 5.2)
O2_W = 64  # a probation window = 64 of the unit's spiking taught turns (O2 6.2)
O2_WINDOWS = 3  # first window + at most two extension rounds (O2 7.6)
#: r6 build finding (design "Null result"): ebar starts at 0 on PC-X's fresh learner, and a cold ebar holds a
#: fully informative unit's trace at window close near 0.26 < theta (16/200 earn on the XOR fixture; 192/200
#: once ebar is warm). Label-free warm-up: a spike enters a trace only after the gate has seen this many
#: taught turns (ebar 98 % converged), and again after every review that adopts a unit (an adoption moves
#: pred, so ebar lags: on the fixture 14/200 decoys earned in the extension round without the restart).
#: An extended unit's trace restarts at 0. The null starts ebar cold too, so theta stays conservative.
O2_WARM = 4 * O2_T
#: theta from the committed null (section 12; evidence/g4-t2-cascade/o2-null-1217, N = 400,000 per config)
O2_THETA = 0.2875
#: the sparse-unit epoch cap per window (O2 7.3; fixture measurement, section 10 (e)); counted from the
#: window's first traced turn, so the warm-up is outside it (lens B F-2). Frozen 2026-12-18 before any fixture
#: read by the written rule (section 10): the smallest count at which a unit spiking on 1/4 of c1d's 32 items
#: can reach W: each epoch teaches every item once, so 64 / (32 / 4) = 8 epochs exactly. INERT in PC-X (lens B
#: C2): a window closes only at a review (every EPOCHS epochs) and traces until W, so the cap never binds there
O2_CAP_EPOCHS = 8
#: lens A fold 2 (r6 re-check): PC-X units are fixed functions of the 32 repeated teach items, so a unit that
#: fires on few items has a chance label correlation the i.i.d. null never sees. A window earns only if the
#: unit spiked on at least this many DISTINCT items in it (label-free); from the item-level null
#: (evidence/g4-t2-cascade/o2-null-1217/null_items.py). NOT FROZEN (lens A re-check 2026-12-18): that null left
#: out the e = -1 items, which are not the worst case (m 11, a 12, b 8 earns at ~1e-2), so its m = 11 is
#: under-derived; a null swept over (a, b) and m up to 32 is owed before any counted row (design section 15)
O2_MIN_ITEMS = None

#: r7 (DESIGN-r7, 2026-12-28): the wide problem, posed only under an O2 readout. c1dw.t64 is certified CAPACITY
#: exactly (g10-large-item-kind-DESIGN-1221.md section 10), so an arm with no ADOPTED unit cannot solve it and
#: teaching one is skipped: a unit gets its windows (one epoch each), and only an adoption buys an attempt.
WIDE = "c1dw.t64"
#: power design r2 section 12.3: the floor is W = 64 distinct items, the cap one epoch
WIDE_O2 = {"o2_cap_epochs": 1, "o2_min_items": 64}
#: r7's cells (A + B, 2026-12-28): the five, CORRECT under the sham, and the ungrown learner's one attempt (the
#: certificate says it cannot solve: a solve voids the run)
SHAM, FROZEN = "CORRECT-SHAM", "FROZEN"
WIDE_CELLS = (*CELLS, SHAM, FROZEN)
SHAM_BAR = 7  # the sham must adopt nothing on at least 7 of the 8 seeds, and solve on none
SHAM_LIVE = 6  # ... and must have kept a witness on at least 6, else it had nothing to fail on


class O2Refused(ValueError):
    """The O2 arm met a learner or a setting it must not run on (R-SEL-3, unfrozen values)."""


class O2Gate:
    """O2 r4's earned credit gate on PC-X's grown units, instrument-only (section 10): it acts through PC-X's
    own out_eligible rows and reads (item, target, pred, spikes) from a wrapper on the arm's Reader.teach
    (the reader, not the learner: a learner attribute would enter its checkpoint).
    State is dev state only: never journaled, never in a carrier, never on a lake (R-SEL-6).

    mode "o2": the real trace. "o2_sham" (counted; lens B section 12 (c) as re-folded by lens A fold 1): the
    unchanged error vector of the turn teaching item i paired with each unit's spike on item pi(i), pi a
    fixed per-seed permutation of the sorted item set (r7; a rotation before) (breaks only the true spike-error link; keeps the
    finite-item chance correlation). "o2_permsham" (uncounted, lens A): the target of item pi(i), pred and
    spikes unchanged. The shams buffer an epoch's n taught turns (each item once) and trace at its end.

    Section 13 deviations (dated 2026-12-17, A+B): spikes enter a trace only once the gate has seen O2_WARM
    taught turns, and again after any review that adopts; a window counts its own spikes (n_min, W) and
    starts its trace at 0; in PC-X one unit is on probation at a time, so extension rounds never fire
    (lens B F-1): one window per unit, the null's 3-window bound is conservative."""

    def __init__(
        self, reader, first_grown, mode, seed, *, theta, cap_epochs, min_items, turns_per_epoch
    ):
        learner = reader.unit
        if mode not in READOUTS[1:]:
            raise O2Refused(f"unknown O2 readout {mode!r}")
        if learner.stack is not None or getattr(learner, "naca", None) is not None:
            raise O2Refused("R-SEL-3: the O2 arm runs on a stack-OFF, naca-OFF learner only")
        if not (
            isinstance(theta, float)
            and theta > 0
            and type(cap_epochs) is int
            and cap_epochs > 0
            and type(min_items) is int
            and min_items > 0
        ):
            raise O2Refused("O2: theta, the epoch cap and the item floor must be frozen values")
        self.reader, self.first, self.mode = reader, first_grown, mode
        self.theta, self.cap_epochs, self.min_items = theta, cap_epochs, min_items
        self.n_labels = len(learner.responses)
        self.n_turns = turns_per_epoch
        #: r7 (2026-12-28): the shams' pi is a seeded PERMUTATION of the sorted items. r6's rotation was no
        #: sham: sorted texts sit in (p, q) blocks, so 55 % of rotations on c1d and 60 % on c1dw.t64 carry a
        #: cell unit's spikes onto one other whole cell (purity >= 0.9), and it earned (DESIGN-r7 section 3)
        self.pi = list(range(turns_per_epoch))
        random.Random(f"g4t2/o2pi:{seed}").shuffle(self.pi)
        self.ebar = [0.0] * self.n_labels
        self.seen = 0  # taught turns since the last (re)start of the warm-up
        self.turns = 0  # every taught turn: the gate's clock (epoch = turns // n_turns)
        self.units = {}  # unit_id -> dict(r, n, items, crossed, window, start_turn, state, earned)
        self.buffer = []  # the shams: (item, spikes by unit id, target, pred) of this epoch's taught turns
        self.drift = [0.0] * self.n_labels  # lens A fold 3: sum of e - ebar since the last review
        self.drift_n = 0
        self.reviews = []
        self.mark = 0  # r7: index in the arm's attempts of the first one read with an adopted unit
        self._orig = reader.teach
        reader.teach = self._teach  # this reader's instance attribute: no process-wide switch

    def admit(self, unit_id):
        self.units[unit_id] = {
            "r": [0.0] * self.n_labels,
            "n": 0,  # spikes traced in this window
            "targets": [0] * self.n_labels,  # those spikes by the target they were paired with
            "items": set(),  # distinct items traced in this window
            "crossed": [False] * self.n_labels,
            "window": 1,
            "start_turn": None,  # the window's first traced turn (the cap counts from it)
            "state": "probation",
            "earned": [],
        }

    def mask(self, unit_ids):
        """out_eligible rows in unit_id order: planted rows False, a grown unit True on its earned labels."""
        rows = []
        for uid in unit_ids:
            u = self.units.get(uid)
            ok = set(u["earned"]) if u is not None and u["state"] == "adopted" else set()
            rows.append([k in ok for k in range(self.n_labels)])
        return rows

    def probation(self):
        return [uid for uid, u in self.units.items() if u["state"] == "probation"]

    def adopted(self):
        return [uid for uid, u in self.units.items() if u["state"] == "adopted"]

    def _spikes(self, learner, code):
        from snn_data_lake.growth.grown_code import latencies
        from snn_data_lake.readout.posed_problem import _chat_context

        if (
            learner._g9_context is None
        ):  # no grown context: no grown unit spikes (as chat_grown_drives)
            return {}
        _, units, aff = _chat_context(learner)
        times = latencies(units, code, learner.tau, afferents=aff)
        ids = sorted(u.unit_id for u in units)
        return {uid: t is not None for uid, t in zip(ids, times, strict=True) if uid >= self.first}

    def _teach(self, turns, label):
        """Reader.teach's own path (learn_turn -> interact): the same stimulus, code and pre-deposit pred."""
        learner = self.reader.unit
        text = self.reader.text(turns)
        code = learner.encode(text_features(text, learner.n_in))
        pred = learner._argmax_label(code)
        self.turn(text, self._spikes(learner, code), learner.responses.index(label), pred)
        return self._orig(turns, label)

    def turn(self, item, spikes, target, pred):
        """One taught turn: its item key, spikes by grown unit id, target, the learner's pre-deposit pred."""
        if self.mode == "o2":
            self._trace(item, spikes, target, pred)
            return
        self.buffer.append((item, spikes, target, pred))
        if len(self.buffer) < self.n_turns:
            return
        turns, self.buffer = self.buffer, []
        by_item = {t[0]: t for t in turns}
        if len(by_item) != self.n_turns:
            raise O2Refused("O2 sham: an epoch must teach each item once")
        keys = sorted(by_item)
        pi = {k: keys[j] for k, j in zip(keys, self.pi, strict=True)}
        for item, sp, tg, pr in turns:
            other = by_item[pi[item]]
            if self.mode == "o2_sham":
                self._trace(pi[item], other[1], tg, pr)
            else:
                self._trace(item, sp, other[2], pr)

    def _signal(self, target, pred):
        """O2 5.1: the label error e_k = 1[k = target] - 1[k = pred], and its centred value e_k - ebar_k."""
        e = [(k == target) - (k == pred) for k in range(self.n_labels)]
        return e, [x - b for x, b in zip(e, self.ebar, strict=True)]

    def _trace(self, item, spikes, target, pred):
        e, centred = self._signal(target, pred)
        for uid, u in self.units.items():
            if (
                u["state"] != "probation"
                or self.seen < O2_WARM  # ebar warm-up (O2_WARM)
                or u["n"] >= O2_W  # the window's W spiking turns are in: its trace stops
                or not spikes.get(uid, False)
            ):
                continue
            if u["start_turn"] is None:
                u["start_turn"] = self.turns
            u["n"] += 1
            u["items"].add(item)
            u["targets"][target] += 1
            for k in range(self.n_labels):
                u["r"][k] = (1 - 1 / O2_T) * u["r"][k] + centred[k] / O2_T
                if u["n"] >= O2_T and u["r"][k] >= self.theta:  # E units: sign +1 (O2 6.1)
                    u["crossed"][k] = True
        self.ebar = [(1 - 1 / O2_T) * b + x / O2_T for b, x in zip(self.ebar, e, strict=True)]
        self.drift = [d + c for d, c in zip(self.drift, centred, strict=True)]
        self.drift_n += 1
        self.seen += 1
        self.turns += 1

    def review(self, retry=False):
        """`retry` (r7): an unearned closed window is followed by another, up to O2_WINDOWS in all, whether
        or not this review adopted a unit (P_MAX already pays for O2_WINDOWS windows).
        At an attempt's end (section 10 (a)): a unit whose window closed (W spiking turns, or the epoch
        cap counted from its first traced turn) is ADOPTED on its crossed labels if it spiked on at least
        O2_MIN_ITEMS distinct items, else extended (only if this review adopted a unit, up to O2_WINDOWS)
        or PRUNED. Returns this review's record."""
        if self.buffer:
            raise O2Refused("O2 sham: a review inside an epoch (lens A fold 8)")
        closed = []
        for uid, u in self.units.items():
            if u["state"] != "probation":
                continue
            if u["n"] >= O2_W or (
                u["start_turn"] is not None
                and self.turns - u["start_turn"] >= self.cap_epochs * self.n_turns
            ):
                closed.append(uid)
        adopted = [
            uid
            for uid in closed
            if any(self.units[uid]["crossed"]) and len(self.units[uid]["items"]) >= self.min_items
        ]
        items = {uid: len(self.units[uid]["items"]) for uid in closed}
        purity = {
            uid: round(max(self.units[uid]["targets"]) / max(self.units[uid]["n"], 1), 4)
            for uid in closed
        }
        for uid in adopted:
            u = self.units[uid]
            u["state"], u["earned"] = "adopted", [k for k, c in enumerate(u["crossed"]) if c]
        extended, pruned = [], []
        for uid in closed:
            u = self.units[uid]
            if u["state"] != "probation":
                continue
            if (adopted or retry) and u["window"] < O2_WINDOWS:
                u["window"] += 1
                u.update(  # the new window is judged on its own spikes and items
                    r=[0.0] * self.n_labels,
                    n=0,
                    targets=[0] * self.n_labels,
                    items=set(),
                    crossed=[False] * self.n_labels,
                    start_turn=None,
                )
                extended.append(uid)
            else:
                u["state"] = "pruned"
                pruned.append(uid)
        if (
            adopted
        ):  # an adoption changes pred, so ebar's regime: the warm-up restarts (r6 build finding)
            self.seen = 0
        rec = {
            "epoch": self.turns // self.n_turns,
            "adopted": adopted,
            "extended": extended,
            "pruned": pruned,
            "items": items,  # lens A fold 7: distinct items of each closed unit
            "purity": purity,  # r7: label purity of each closed window as the gate paired it (sham included)
            "drift": [round(d / max(self.drift_n, 1), 4) for d in self.drift],  # lens A fold 3
        }
        self.drift, self.drift_n = [0.0] * self.n_labels, 0
        self.reviews.append(rec)
        return rec

    def prune(self, unit_id):
        """r7: a unit still on probation after every window it could have had (it never spiked)."""
        self.units[unit_id]["state"] = "pruned"

    def summary(self):
        units = self.units.values()
        by_label = [0] * self.n_labels
        for u in units:
            for k in u["earned"]:
                by_label[k] += 1
        return {
            "o2_label": O2_LABEL,
            "o2_text_sha256": O2_TEXT_SHA256,
            "readout": self.mode,
            "theta": self.theta,
            "cap_epochs": self.cap_epochs,
            "min_items": self.min_items,
            "warm": O2_WARM,
            "admitted": len(self.units),
            "adopted": sum(u["state"] == "adopted" for u in units),
            "pruned": sum(u["state"] == "pruned" for u in units),
            "on_probation": sum(u["state"] == "probation" for u in units),
            "earned_by_label": by_label,
            "earned": {uid: u["earned"] for uid, u in self.units.items() if u["earned"]},
            "reviews": self.reviews,
        }


def run_cell(
    seed,
    cell,
    record,
    *,
    k=K,
    budget=BUDGET,
    epochs=EPOCHS,
    go=False,
    log=None,
    readout=None,
    o2_theta=None,
    o2_cap_epochs=None,
    o2_min_items=None,
    problem=PROBLEM,
):
    """One PC-X cell on one seed (see the module doc). Returns a JSON-ready row. `log(t, row)` is called
    after each admission (progress only). `readout` (r6, SELECTIVE-GROWN-READOUT r2): None = today's bytes;
    "o2" / "o2_sham" / "o2_permsham" = the O2Gate arm, a per-call parameter (never an env var or a flag).
    `o2_theta` / `o2_cap_epochs` / `o2_min_items` default to the frozen O2_* values (fixtures may pass
    their own). `problem` = WIDE (r7) needs an O2 readout and takes WIDE_O2 and the wide schedule."""
    from snn_data_lake.instruments import growth_campaign as gc
    from snn_data_lake.instruments.g4_part_d import draw_afferents
    from snn_data_lake.readout import taught_problems as tp

    check_seed(seed, go)
    if cell not in CELLS:
        raise ValueError(f"unknown PC-X cell {cell!r}")
    if LINK_RULE not in ("frozen", "fit", "keep", "keep1"):
        raise ValueError(f"unknown link rule {LINK_RULE!r}")
    if readout not in READOUTS:
        raise O2Refused(f"unknown readout {readout!r}")
    if problem not in (PROBLEM, WIDE) or (problem == WIDE and readout is None):
        raise O2Refused(f"problem {problem!r} with readout {readout!r}")
    if problem == WIDE:
        o2_cap_epochs = WIDE_O2["o2_cap_epochs"] if o2_cap_epochs is None else o2_cap_epochs
        o2_min_items = WIDE_O2["o2_min_items"] if o2_min_items is None else o2_min_items
    posed = tp.resolve(problem)
    learner = tp.canonical_incumbent(seed)
    learner.stack = None
    arm = gc.ArmLearner(learner, posed, seed, allowed_block=G4_BLOCK)
    world = planted_world(record, seed=seed, problem=problem)
    labels = world["units"]
    if cell in ("POS-SHUFFLED", "INCAPABLE-SHUFFLED"):
        labels = shuffle_positions(labels, seed)
    first = len(labels)
    grown_labels = place_labeled(
        budget,
        unit_ids=list(range(first, first + budget)),
        region="cortex",
        site=SITE,
        problem_id=problem,
        batch_id=2,
        seed=seed ^ zlib.crc32(b"g4d/grown"),
        centre_um=CENTRE_UM,
        density_per_mm2=density(record),
        roles=("E",) * budget,
    )
    planted_ids = {lab["unit_id"] for lab in labels}
    require_admissible(  # G7 admission, as g4_part_d.reach_u gates the same draw
        grown_labels, resolve_problem=problem.__eq__, known_unit=planted_ids.__contains__
    )
    sources = Sources(arm, "INCAPABLE" if cell.startswith("INCAPABLE") else "WITNESS", problem)
    if world["witness"] != (0, 1) or set(sources.units) != {0, 1}:  # PORT forces ids 0 and 1
        raise ValueError("the witness pair must be unit ids 0 and 1")
    by_label = {lab["unit_id"]: lab for lab in labels}
    rng = np.random.default_rng(seed)
    pool, planted, grown = list(labels), {}, []
    gate = None
    if readout is not None:
        per_epoch = len(next(iter(posed.teach_epochs(seed, 1))))
        gate = O2Gate(
            arm.reader,
            first,
            readout,
            seed,
            theta=O2_THETA if o2_theta is None else o2_theta,
            cap_epochs=O2_CAP_EPOCHS if o2_cap_epochs is None else o2_cap_epochs,
            min_items=O2_MIN_ITEMS if o2_min_items is None else o2_min_items,
            turns_per_epoch=per_epoch,
        )
    row = {
        "seed": seed,
        "cell": cell,
        "k": k,
        "budget": budget,
        "n_sheet": first,
        "link_rule": LINK_RULE,
        **({"problem": problem} if problem != PROBLEM else {}),  # absent = c1d, today's row
    }
    drawn_witness, kept_witness, stats = [], [], {"tied": 0}
    attempts = [0, 0]  # O2 rows: attempts run, attempts run with no admission (a unit on probation)
    reach, reach_any, reach_any_drawn = None, None, None

    def done(**more):
        return {
            **row,
            "u_reach": reach,
            "reach_any": reach_any,  # section 7's reach metric: first unit KEEPING a link to witness 0 OR 1
            "reach_any_drawn": reach_any_drawn,  # first unit DRAWING one (r4 lens A fold 1)
            "witness_draws": drawn_witness,
            "witness_kept": kept_witness,  # per unit, the witness ids its kept links read
            "multi_link_units": sum(len(u.pre) > 1 for u in grown),  # ties kept as an OR (fold A5)
            "tie_broken_units": stats[
                "tied"
            ],  # r5: units whose draws tied (keep1 keeps one of them)
            "links": [len(u.pre) for u in grown],
            "sources": [[lk.source for lk in u.pre] for u in grown],
            **(
                {"o2": gate.summary(), "attempts": attempts[0], "blocked_attempts": attempts[1]}
                if gate
                else {}
            ),
            **more,
        }

    for t, g in enumerate(grown_labels):
        if cell == "PORT" and t < 2:  # forced: witness t plus K - 1 kernel draws from the rest
            rest = [u for u in pool if u["unit_id"] not in (0, 1)]
            ids = [t] + draw_afferents(g, rest, record, k - 1, rng)
        else:
            ids = draw_afferents(g, pool, record, k, rng)
        for i in ids:
            if i < first and i not in planted:
                planted[i] = sources.get(i)
        drawn_witness.append(sorted(i for i in ids if i in (0, 1)))
        if reach_any_drawn is None and drawn_witness[-1]:
            reach_any_drawn = t + 1
        current = {u.unit_id: u for u in arm.segment}
        population = sorted(planted.values(), key=lambda u: u.unit_id) + [
            current.get(u.unit_id, u) for u in grown
        ]
        try:
            grown.append(grow_unit(arm, g, population, by_label, ids, record, stats))
        except ValueError as refused:  # e.g. a chain past the window: a refused row, never a crash
            kept_witness.append(
                None
            )  # the refused unit: drawn, never kept (keeps the lists in step)
            return done(u=None, censored=None, state="REFUSED", why=str(refused))
        kept_witness.append(sorted(lk.source for lk in grown[-1].pre if lk.source in (0, 1)))
        if reach_any is None and kept_witness[-1]:
            reach_any = t + 1
        if reach is None and {0, 1} <= {i for d in kept_witness for i in d}:
            reach = t + 1  # U_reach: the grown units' KEPT links first hold both witnesses
        by_label[g["unit_id"]] = g
        if GROWN_SOURCES:
            pool.append(g)
        _install(arm, planted.values(), grown, first)
        if gate is None:
            solved = arm.attempt(epochs)
        else:
            gate.admit(g["unit_id"])
            if problem == WIDE:
                solved = _wide_attempt(arm, gate, g["unit_id"], epochs, attempts)
                if solved and not gate.adopted():
                    return done(
                        u=None, censored=None, state="VOID", why="solved on the frozen code"
                    )
            else:
                solved = _o2_attempts(arm, gate, epochs, attempts, budget)
        if log is not None:
            log(t, {"seed": seed, "cell": cell, "t": t + 1, "solved": solved, "u_reach": reach})
        if solved:
            return done(u=t + 1, censored=False, future_solved=arm.future_solved(), state="SOLVED")
        if gate is not None and problem != WIDE and attempts[0] >= budget * O2_WINDOWS:
            return done(u=t + 1, censored=True, state="CENSORED")
    return done(u=budget + BATCH, censored=True, state="CENSORED")


def _o2_mask(arm, gate):
    ids = sorted(u.unit_id for u in arm.segment)
    arm.learner._g9_context["out_eligible"] = gate.mask(ids)


def _o2_attempts(arm, gate, epochs, attempts, budget):
    """One admission's attempts under O2 (section 10 (b)): attempt, review at its end; while a unit stays on
    probation the next attempt runs with NO admission. Returns whether an attempt solved."""
    while True:
        _o2_mask(arm, gate)
        solved = arm.attempt(epochs)
        attempts[0] += 1
        gate.review()
        _o2_mask(arm, gate)
        if solved or not gate.probation() or attempts[0] >= budget * O2_WINDOWS:
            return solved
        attempts[1] += 1


def _wide_attempt(arm, gate, uid, epochs, attempts):
    """One admission on WIDE (r7): the new unit's windows, one taught epoch and one review each (one more epoch
    when the warm-up is running), its outputs masked; then, only if it was adopted, one attempt of `epochs`.
    Every epoch teaches each item once and every window opens at an epoch's start, so a window holds 64
    distinct items when the unit fires on 64 or more. attempts = [attempts bought by an adoption, probation
    epochs]. Returns whether the arm solves stably, probation epochs included: after an adoption the reader is
    no longer the frozen code (lens B); before one, a solve contradicts the certificate (run_cell: VOID)."""
    from snn_data_lake.instruments.growth_campaign import _stable_run

    before = bool(gate.adopted())
    _o2_mask(arm, gate)
    for _ in range(O2_WINDOWS + (gate.seen < O2_WARM)):
        arm.attempt(1)
        attempts[1] += 1
        if _stable_run([ok for a in arm.attempts[gate.mark :] for ok in a["reads"]]):
            return True
        gate.review(retry=True)
        if not gate.probation():
            break
    else:
        gate.prune(uid)
    if gate.units[uid]["state"] != "adopted":
        return False
    if not before:
        gate.mark = len(arm.attempts)
    _o2_mask(arm, gate)
    attempts[0] += 1
    return arm.attempt(epochs)


def keep_holds(rows):
    """r4 lens A fold 3, the KEEP claim's own red (separate from the PORT bar): every PORT row under KEEP kept the
    forced witness ALONE on each forced unit it grew (unit t reads witness t only). Returns {"holds": None when no
    row ran KEEP, False when a KEEP PORT row grew no unit, "units": forced units checked}. When PORT solves at
    U = 1 only witness 0's unit exists, so the red then covers witness 0 alone (section 7). r5 ("keep1") adds
    "one_link": every keep1 row's units hold at most one link (None when no row ran keep1); a forced witness
    that ties a decoy and is not picked fails `holds` -- the claim failing, not a bug (section 15)."""
    keep = [r for r in rows if r.get("link_rule") in ("keep", "keep1")]
    port = [r for r in keep if r["cell"] == "PORT"]
    one = [r for r in keep if r["link_rule"] == "keep1"]
    one_link = all(n <= 1 for r in one for n in r["links"]) if one else None
    if not port:
        return {"holds": None, "units": 0, "one_link": one_link}
    forced = [(t, srcs) for r in port for t, srcs in enumerate(r["sources"][:2])]
    ok = all(r["sources"] for r in port) and all(srcs == [t] for t, srcs in forced)
    return {"holds": ok, "units": len(forced), "one_link": one_link}


def reading(rows):
    """SEPARATES iff the paired contrast POS-SHUFFLED - CORRECT is MET at S = 8 and INCAPABLE is censored on
    every seed; INCOMPLETE on a missing cell; else REFUSED (insensitive instrument). Every non-INCOMPLETE
    reading also carries `keep_holds` (see keep_holds)."""
    got = {(r["seed"], r["cell"]): r for r in rows}
    seeds = sorted({r["seed"] for r in rows})
    if (
        len(got)
        != len(rows)  # a repeated (seed, cell) row is never silently replaced (lens B fold 7)
        or len(seeds) != PAIRS
        or any((s, c) not in got for s in seeds for c in CELLS)
    ):
        return {"reading": "INCOMPLETE"}
    kept = keep_holds(rows)
    if any(r.get("state") == "REFUSED" for r in rows):
        return {"keep_holds": kept, "reading": REFUSED, "why": "a cell was refused"}
    port = sum(
        1 for s in seeds if got[s, "PORT"]["censored"] is False and got[s, "PORT"]["future_solved"]
    )
    if port < PORT_BAR:
        return {
            "keep_holds": kept,
            "port_solved": port,
            "reading": REFUSED,
            "why": f"PORT solved {port}/8 < {PORT_BAR}",
        }
    live = sum(1 for s in seeds if got[s, "CORRECT"]["censored"] is False)
    if live < MIN_LIVE:  # section 7: too few uncensored CORRECT seeds to read anything
        return {
            "keep_holds": kept,
            "port_solved": port,
            "reading": REFUSED,
            "why": f"uninformative: {live}/8 CORRECT",
        }
    v = contrast(
        "POS-SHUFFLED - CORRECT",
        [got[s, "POS-SHUFFLED"]["u"] - got[s, "CORRECT"]["u"] for s in seeds],
    )
    red_holds = all(got[s, "INCAPABLE"]["censored"] for s in seeds)
    return {
        "keep_holds": kept,
        "port_solved": port,
        "incapable_shuffled_censored": sum(
            bool(got[s, "INCAPABLE-SHUFFLED"]["censored"]) for s in seeds
        ),
        "contrast": {"met": bool(v.met), "repr": repr(v)},
        "incapable_red_holds": red_holds,
        "reading": SEPARATES if (v.met and red_holds) else REFUSED,
    }


def campaign(seeds, *, go=False, record=None, out=None):
    """Every cell on every seed, then the reading. Registered seeds need the written go."""
    seeds = tuple(seeds)
    if len(seeds) != PAIRS:
        raise SeedRefused(f"a reading needs exactly {PAIRS} paired seeds, got {len(seeds)}")
    for s in seeds:
        check_seed(s, go)
    record = planted_record() if record is None else record
    rows = []
    for s in seeds:
        for c in CELLS:
            rows.append(run_cell(s, c, record, go=go))
            if out:
                with open(out, "a", encoding="utf-8") as f:
                    f.write(json.dumps(rows[-1], sort_keys=True) + "\n")
    return {"rows": rows, **reading(rows)}


def frozen_attempt(seed, *, go=False):
    """r7: the ungrown learner's one attempt on WIDE. It is the same learner in every cell of the seed."""
    from snn_data_lake.instruments import growth_campaign as gc
    from snn_data_lake.readout import taught_problems as tp

    check_seed(seed, go)
    learner = tp.canonical_incumbent(seed)
    learner.stack = None
    solved = gc.ArmLearner(learner, tp.resolve(WIDE), seed, allowed_block=G4_BLOCK).attempt(EPOCHS)
    state = "VOID" if solved else "CENSORED"
    return {"seed": seed, "cell": FROZEN, "problem": WIDE, "state": state, "censored": not solved}


def wide_row(seed, cell, *, go=False):
    if cell == FROZEN:
        return frozen_attempt(seed, go=go)
    base, mode = ("CORRECT", "o2_sham") if cell == SHAM else (cell, "o2")
    row = run_cell(seed, base, planted_record(), go=go, readout=mode, problem=WIDE)
    return {**row, "cell": cell}


def reading_wide(rows):
    """r7's reading: VOID on any frozen-code solve; then the five cells by `reading`; then the sham."""
    if any(r["state"] == "VOID" for r in rows):
        return {"reading": "VOID", "why": "the frozen code solved: the certificate is contradicted"}
    got = {(r["seed"], r["cell"]) for r in rows}
    seeds = {r["seed"] for r in rows}
    if len(got) != len(rows) or got != {(s, c) for s in seeds for c in WIDE_CELLS}:
        return {"reading": "INCOMPLETE"}
    out = reading([r for r in rows if r["cell"] in CELLS])
    sham = [r for r in rows if r["cell"] == SHAM]
    out["sham"] = {
        "no_adoption": sum(r["state"] != "REFUSED" and r["o2"]["adopted"] == 0 for r in sham),
        "witness_kept": sum(any(r["witness_kept"]) for r in sham),
        "solved": sum(r["state"] == "SOLVED" for r in sham),
    }
    n = out["sham"]
    if out["reading"] == SEPARATES and (
        n["no_adoption"] < SHAM_BAR or n["witness_kept"] < SHAM_LIVE or n["solved"]
    ):
        out.update(reading=REFUSED, why=f"sham {n}")
    return out


def _wide_job(job):
    seed, cell, go, path, code = job
    if path.exists():
        row = json.loads(path.read_text(encoding="utf-8"))
        if row["code"] != code:
            raise ValueError(f"{path} was written by other code: use a fresh folder")
        return row
    # a JSON round trip, so a fresh row reads as a resumed one
    row = json.loads(json.dumps({**wide_row(seed, cell, go=go), "code": code}, sort_keys=True))
    part = path.with_suffix(".part")
    part.write_text(json.dumps(row, sort_keys=True), encoding="utf-8")
    part.replace(path)
    print(f"{seed} {cell} {row['state']} {row.get('u')}\n", end="", flush=True)
    return row


def wide_campaign(seeds, folder, *, go=False, workers=4):
    """Every WIDE cell on every seed, one file a row in `folder` (a second call resumes), then the reading."""
    from concurrent.futures import ProcessPoolExecutor
    from hashlib import sha256
    from pathlib import Path

    seeds = tuple(seeds)
    if len(set(seeds)) != PAIRS:
        raise SeedRefused(f"a reading needs exactly {PAIRS} paired seeds, got {seeds}")
    for s in seeds:
        check_seed(s, go)
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    code = sha256(Path(__file__).read_bytes()).hexdigest()
    jobs = [(s, c, go, folder / f"{s}-{c}.json", code) for s in seeds for c in WIDE_CELLS]
    with ProcessPoolExecutor(workers) as pool:
        rows = list(pool.map(_wide_job, jobs))
    return {"rows": rows, **reading_wide(rows)}


def main(argv=None):
    """Self-check: the planted record's refusals and the delay rule on its numbers (no learner run).
    `wide FOLDER FIRST_SEED [go]` runs r7 on eight seeds (`go` = the written go for registered seeds)."""
    if argv and argv[0] == "wide":
        first = int(argv[2])
        out = wide_campaign(range(first, first + PAIRS), argv[1], go=argv[3:] == ["go"])
        print(json.dumps({k: v for k, v in out.items() if k != "rows"}, sort_keys=True))
        return 0
    rec = planted_record()
    assert um_per_step(rec) == PLANTED_UM_PER_STEP
    for bad in (None, 0.0, -1.0, float("inf"), 300):
        try:
            um_per_step(dict(rec, um_per_step=bad))
        except ValueError:
            continue
        raise AssertionError(f"um_per_step {bad!r} was accepted")
    assert delay_of(299.9, PLANTED_UM_PER_STEP) == 0 and delay_of(300.0, PLANTED_UM_PER_STEP) == 1
    print("g4_t2_cascade self-check OK")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
