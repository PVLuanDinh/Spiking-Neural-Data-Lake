"""G5 / T113 Part D D1's cell runner (evidence/g5-readout-variants.md D.1, D.2, D.4, D.5).

Fills the record shape the committed reader `g5_part_d_reading` consumes:

    records[seed][cell][arm] -> held-out accuracy on the FUTURE split

for every arm of D.2, on the cells of D.4 (G2's (i) 2x2 plus (ii)/A_ii). The separate `cert_for` function
supplies the two facts that decide whether PD-R2 reads. An available fixture CLI entry is not evidence
that a fixture smoke ran. Everything goes through the public surfaces of D.6's port-free split, so
NOTHING here needs G3's port (asks 1, 2, 4, 5), a labeled grown population, or the return path (PD-R4 and
the feed neuter are D2's).

THE FEATURE PATH (D.1), one deterministic function of (recording seed, pool mode, cell):
  * the substrate is `KernelLsmPool` at G1(b)'s tuned g1 LSM (carried_state_campaign.TUNED) through
    `g5_readout_cells.pd_pool` + `pool_features` -- the SAME path the registered clean PD-P1 read used, so
    this runner adds no second encoder;
  * every turn of an episode is driven through the pool and the PROBE turn's vector is the stimulus the
    readout sees (G2's Reader reads `turns[-1].text`, and the S1 cells need the cue turns to have carried
    before the probe);
  * CARRY carries within an episode and resets at the episode boundary (the episode tuple is the boundary
    unit, record 10 row 7); RESET is the reset form.
    MEASURED on this build and pinned in tests/test_g5_part_d_cells.py (fixture seed 261003):
    on the reset form the probe turn's vector is bit-identical to a fresh pool's (stateless per turn), on
    the carried form it is not, and `reset_carriers()` at the boundary restores a fresh pool's probe
    vector. Two independently built pools on the same (seed, mode, text sequence) give identical features
    at every step -- the property the same-rows check rests on.

THE PATH IS COMPUTED ONCE per (seed, cell, mode) and every arm consumes that precomputed path, because the
pool is stateful: walking an episode twice would give two different feature vectors and silently change
the registered stimulus. No arm can perturb another arm's path.

THE ARMS (D.2), each one rule or one control against the incumbent R-STDP of the posed-problem job:
  RSTDP_D              label neurons, `interact(stimulus, label)` -- the teacher's external d
  RSTDP_NOTUNE         the same learners at their seeded weights, no deposit at all
  RSTDP_BRAIN          the same learners tuned by BrainProducer's scalar, `interact(stimulus, m)`
  RSTDP_BRAIN_PRODNEUTER  note (f)'s ablation: r still reaches the nucleus, its output is pinned
  RSTDP_BYPASS         DIAGNOSTIC (PD-R1b's other side): `interact(stimulus, r)`, r = +-1
  RSTDP_BRAIN_SHUF     amendment 2026-10-15 A2: the LITERAL scalar time-shuffle -- every m RSTDP_BRAIN
                       delivered on its TEACH pass, circular_shift-ed by floor(n/2) and handed to an
                       independent same-seed learner on the same CARRY features; no producer re-fit
  RSTDP_BRAIN_LABELSHUF  the producer arm on circularly shifted LABELS (the pre-amendment SHUF), REPORTED
                       beside RSTDP_BRAIN_SHUF and never substituted for it
  RSTDP_D_SHUF         the incumbent taught the circularly shifted LABELS (A2's retained arm), REPORTED
  RSTDP_D@reset / @neuter_carry / @neuter_reset   the incumbent on the other pool modes
  EXPANSION_H          the label neurons fed G2's presized_expansion(problem, 256, seed).features(text)
                       (section 6's reused control, read beside its certified-H solve)
  EXPANSION_H_TEXTS    the texts= non-adapted twin, REPORTED beside EXPANSION_H
  DELTA / PC / SOM     the read-out-only adaptors of `g5_part_d_adaptors`; their controls are DELTA_CTRL
                       (the shuffled twin, built here exactly like RSTDP_BRAIN_SHUF), PC_CTRL (the
                       neutered coupling) and SOM0 (the neighbourhood width at zero)

TWO NAMES FOR ONE ARM, disclosed: the committed reader's ALL_ARMS names SOM's control SOM_CTRL while D.2 /
D.4 register it as SOM0. The runner writes the same value under both keys so the committed read is
satisfied either way; the naming divergence is an item for the lead and is not resolved here.

WHAT THIS RUNNER DOES NOT DO
  * it never runs a registered seed block: 11410-11417 (D1 confirmatory), 11418-11425 (reserve),
    11430-11455 (D2) and 11464-11471 (planted) are all held, and 11500-11507 was spent by the clean
    PD-P1. `main` refuses a non-fixture block without --lead-go; the default is fixture RNG seeds
    (261003-261010: fixture seeds inside the brain factory's range, DRAFT AMD-1; not recording seeds).
  * it never touches a Brain, the live lake, the daemon, the cockpit or the arm. Brain-free, and
    `home.require_isolated_home()` is called before any lake-binding import (record 2.6 PA9).
  * it tunes nothing: PD_EPOCHS and the adaptor hyper-parameters are build-time facts, to be frozen by the
    D1 dev-freeze amendment, and no number produced here is read against a registered set.
"""

from snn_data_lake.instruments.g5_readout_cells import PD_POOL_MODES

GRADIENT_CLAIM = {
    "_learner": (
        "NOT_A_RULE",
        "Constructs the existing interaction learner; performs no learning.",
    ),
    "_run_adaptor_arm": (
        "NOT_A_RULE",
        "Experiment runner delegates teaching and inference to existing DELTA/PC/SOM adaptors; "
        "defines no replacement learning arithmetic.",
    ),
}

PD_H = 256  # section 6: the expansion control's H is set to the reservoir's unit count
PD_EPOCHS = 30  # BUILD DEFAULT, not a frozen campaign value -- the D1 dev-freeze amendment sets it

#: cell name -> G2's Problem (taught_problems.PROBLEMS; the (i) cells carry delay_turns = 1)
PD_CELLS = {
    "S0C0": "i.S0C0",
    "S0C1": "i.S0C1",
    "S1C0": "i.S1C0",
    "S1C1": "i.S1C1",
    "AII": "aii",
}

#: arm -> (feature source, family). 'expansion' is G2's frozen front-end; the rest are pd_pool modes.
PD_MODES = {
    "RSTDP_D": "carry",
    "RSTDP_NOTUNE": "carry",
    "RSTDP_BRAIN": "carry",
    "RSTDP_BRAIN_PRODNEUTER": "carry",
    "RSTDP_BYPASS": "carry",
    "RSTDP_BRAIN_SHUF": "carry",
    "RSTDP_D_SHUF": "carry",
    "RSTDP_BRAIN_LABELSHUF": "carry",
    "RSTDP_D@reset": "reset",
    "RSTDP_D@neuter_carry": "neuter_carry",
    "RSTDP_D@neuter_reset": "neuter_reset",
    "EXPANSION_H": "expansion",
    "EXPANSION_H_TEXTS": "expansion_texts",
    "DELTA": "carry",
    "DELTA_CTRL": "carry",
    "PC": "carry",
    "PC_CTRL": "carry",
    "SOM": "carry",
    "SOM0": "carry",
    "SOM_CTRL": "carry",
}

#: the label-neuron arms (SpikingInteractionLearner); everything else in PD_MODES is an adaptor arm
LABEL_ARMS = (
    "RSTDP_D",
    "RSTDP_NOTUNE",
    "RSTDP_BRAIN",
    "RSTDP_BRAIN_PRODNEUTER",
    "RSTDP_BYPASS",
    "RSTDP_BRAIN_SHUF",
    "RSTDP_D_SHUF",
    "RSTDP_BRAIN_LABELSHUF",
    "RSTDP_D@reset",
    "RSTDP_D@neuter_carry",
    "RSTDP_D@neuter_reset",
    "EXPANSION_H",
    "EXPANSION_H_TEXTS",
)
#: the arms taught on the circularly shifted LABELS (label vacuity f applies to these)
LABEL_SHIFT_ARMS = ("RSTDP_D_SHUF", "RSTDP_BRAIN_LABELSHUF", "DELTA_CTRL")

#: adaptor arm -> (kind, neutered coupling, shuffled-teaching control)
ADAPTOR_ARMS = {
    "DELTA": ("delta", False, False),
    "DELTA_CTRL": ("delta", False, True),
    "PC": ("pc", False, False),
    "PC_CTRL": ("pc", True, False),
    "SOM": ("som", False, False),
    "SOM0": ("som", False, False),  # the width at zero: g5_part_d_adaptors.SOM0_WIDTH
    "SOM_CTRL": ("som", False, False),
}
SOM_CTRL_KEYS = ("SOM0", "SOM_CTRL")  # two names, one value (see the module docstring)
#: the arms whose reads decide whether a PROVEN-STATELESS reader solved a plain S1 cell (note (e))
STATELESS_ARMS = ("RSTDP_D@neuter_reset", "EXPANSION_H")


class CellHalt(RuntimeError):
    """The instrument, not the hypothesis, is broken: no record is produced for this cell."""


def _arms_of(cell):
    """Every arm of D.2 this cell reads. The adaptor rules and their controls are read on S0C1 only
    (D.4 PD-R3); EXPANSION_H_TEXTS is reported beside EXPANSION_H."""
    base = [
        "RSTDP_D",
        "RSTDP_NOTUNE",
        "RSTDP_BRAIN",
        "RSTDP_BRAIN_PRODNEUTER",
        "RSTDP_BYPASS",
        "RSTDP_BRAIN_SHUF",
        "RSTDP_D_SHUF",
        "RSTDP_BRAIN_LABELSHUF",
        "RSTDP_D@reset",
        "RSTDP_D@neuter_carry",
        "RSTDP_D@neuter_reset",
        "EXPANSION_H",
        "EXPANSION_H_TEXTS",
    ]
    if cell == "S0C1":
        base += ["DELTA", "DELTA_CTRL", "PC", "PC_CTRL", "SOM", "SOM0", "SOM_CTRL"]
    return tuple(base)


# --------------------------------------------------------------------------------------------------
# The deterministic feature path, walked ONCE per (seed, cell, mode)
# --------------------------------------------------------------------------------------------------
class Turn:
    """One driven turn: the stimulus vector, its text, and whether it is the episode's probe."""

    __slots__ = ("text", "x", "probe", "label")

    def __init__(self, text, x, probe, label):
        self.text, self.x, self.probe, self.label = text, x, probe, label


class _Drive:
    """The stateful pool walk for one (recording seed, mode). `stateless` is G2's frozen front-end, whose
    features never depend on the history -- the S1 controls' other side."""

    def __init__(self, seed, mode, problem):
        self.mode = mode
        if mode not in (*PD_POOL_MODES, "expansion", "expansion_texts"):
            raise CellHalt(f"unknown feature source {mode!r}")
        self._front = None
        self._pool = None
        if mode in ("expansion", "expansion_texts"):
            from snn_data_lake.instruments.taught_campaign import presized_expansion

            texts = None
            if mode == "expansion_texts":
                texts = [ep[-1].text for epoch in problem.teach_epochs(seed, 1) for ep in epoch]
            self._front = presized_expansion(problem, PD_H, seed, texts=texts).features
        else:
            from snn_data_lake.instruments.g5_readout_cells import pd_pool

            self._pool = pd_pool(seed, mode)

    def walk(self, episode):
        """Every turn of one episode in order; the pool resets at the boundary afterwards (D.1)."""
        last_i = len(episode) - 1
        if self._pool is None:
            turns = [
                Turn(t.text, [float(v) for v in self._front(t.text)], i == last_i, None)
                for i, t in enumerate(episode)
            ]
        else:
            from snn_data_lake.instruments.g5_readout_cells import pool_features

            turns = [
                Turn(
                    t.text,
                    [float(v) for v in pool_features(self._pool, t.text)],
                    i == last_i,
                    None,
                )
                for i, t in enumerate(episode)
            ]
            self._pool.reset_carriers()
        if not turns or not turns[-1].probe:
            raise CellHalt("an episode's last turn must be its probe")
        turns[-1].label = episode[
            -1
        ].label  # the label rides on the probe only (record: taught_problems)
        return turns


def _path(seed, mode, problem, teach, held):
    """The precomputed path: one walked list of Turn lists per stream, so no arm re-walks an episode."""
    drive = _Drive(seed, mode, problem)
    return [drive.walk(ep) for ep in teach], [drive.walk(ep) for ep in held]


def _teach_stream(problem, seed, epochs):
    """The registered teaching stream (teaching_sequence's shape): E epochs, each a fresh sample order."""
    return [ep for epoch in problem.teach_epochs(seed, epochs) for ep in epoch]


def _n_in(paths):
    n = len(paths[0][-1].x)
    if n != PD_H:
        raise CellHalt(f"the feature path is {n}-wide, D.1 registers {PD_H}")
    return n


def _same_rows(paths_by_mode, teach):
    """The 2.3 same-rows check, carried into Part D: every mode's path must carry the same probe text and
    label sequence. A mode that saw different rows would make the arm comparison a comparison of streams."""
    want = [(ep[-1].text, ep[-1].label) for ep in teach]
    for mode, (t_path, _h) in paths_by_mode.items():
        got = [(turn.text, turn.label) for turn in (t[-1] for t in t_path)]
        if got != want:
            raise CellHalt(f"mode {mode} saw different rows than the cell's teach stream")
    return len(want)


# --------------------------------------------------------------------------------------------------
# One arm over a precomputed path
# --------------------------------------------------------------------------------------------------
#: AMD-6 (2026-12-14): the reader of D1's label arms on POOL paths is T131's signed event-code reader E.S1
#: (`EventCodeLearner`, scale "raw", no bias line; readout/event_code.py byte-identical to PR 46, sha256
#: 2e123eeb...). The pool feeds exact 0/1 features at T_in 1 (AMD-5.1), which E.S1 reads as a fired mask.
#: GRADED paths (G2's expansion front end) keep the incumbent rank-coded reader R, which E.S1 refuses by
#: construction; AMD-5's limit line stays on those arms. A zero-spike percept is a wrong read and an
#: unapplied teach, counted per arm (`refused`: read, probe = the scalar arms' pre-deposit read, teach),
#: never skipped silently; AMD-6.2 (review fold) makes any refusal in a seed an instrument failure (CellHalt
#: in pd_cell: the whole seed is replaced from the reserve), so no arm is scored on refused reads.
LABEL_READER = {"pool": "E.S1", "graded": "R"}
GRADED_MODES = ("expansion", "expansion_texts")
EVENT_CODE_SHA256 = "2e123eebb985a04d9d127685a5f1053e7bfb26629837cbfe79aa2499d2975373"


def _learner(labels, n_in, seed, mode=None):
    """mode None = the incumbent R. readout/posed_problem.py (the live posed reader) calls this with no
    mode, so AMD-6 never reaches a live path; only D1's _run_label_arm passes its pool mode."""
    if mode is None or mode in GRADED_MODES:
        from snn_data_lake.readout.interaction_learning import SpikingInteractionLearner

        return SpikingInteractionLearner(list(labels), n_in, seed=seed)
    from snn_data_lake.readout.event_code import EventCodeLearner

    return EventCodeLearner(list(labels), n_in, scale="raw", bias=False, seed=seed)


def _run_label_arm(seed, arm, paths, labels, shifted, scalars=None):
    """One label-neuron arm: the incumbent's label channel, the producer's scalar channel, or none.
    Returns (reads, receipt). The receipt is the ordered scalar stream the learner actually received
    and the answers it gave: RSTDP_BRAIN's is the recording, RSTDP_BRAIN_SHUF's is the replay of that
    recording circularly shifted (amendment 2026-10-15 A2), delivered to an independent same-seed
    learner on the same features with no producer re-fitted."""
    from snn_data_lake.instruments.g5_readout_cells import PD_OUTCOME, BrainProducer, circular_shift
    from snn_data_lake.readout.event_code import ZeroSpikePercept

    t_path, h_path = paths
    learner = _learner(labels, len(t_path[0][-1].x), seed, PD_MODES[arm])
    delivered, answers = [], []
    refused = {"read": 0, "probe": 0, "teach": 0}

    def respond(x, kind="read"):
        try:
            return learner.respond(x)
        except ZeroSpikePercept:
            refused[kind] += 1
            return None

    def deliver(x, feedback):
        delivered.append(feedback)  # offered; a zero-spike teach is counted and not applied
        try:
            answers.append(learner.interact(x, feedback))
        except ZeroSpikePercept:
            refused["teach"] += 1
            answers.append(None)

    brain = None
    if arm in ("RSTDP_BRAIN", "RSTDP_BRAIN_LABELSHUF"):
        brain = BrainProducer(seed, neutered=False)
    elif arm == "RSTDP_BRAIN_PRODNEUTER":
        brain = BrainProducer(seed, neutered=True)
    replay = None
    if arm == "RSTDP_BRAIN_SHUF":
        if scalars is None or len(scalars) != len(t_path):
            raise CellHalt("RSTDP_BRAIN_SHUF needs RSTDP_BRAIN's full recorded scalar stream")
        replay = circular_shift(scalars)
    for epoch, turns in enumerate(t_path):
        probe = turns[-1]
        label = shifted[epoch] if shifted is not None else probe.label
        if arm == "RSTDP_NOTUNE":
            continue
        if replay is not None:
            deliver(probe.x, replay[epoch])
        elif brain is not None:
            r = PD_OUTCOME[0] if respond(probe.x, "probe") == label else PD_OUTCOME[1]
            deliver(probe.x, float(brain.factor(probe.text, r)))
        elif arm == "RSTDP_BYPASS":
            r = PD_OUTCOME[0] if respond(probe.x, "probe") == label else PD_OUTCOME[1]
            deliver(probe.x, float(r))
        else:
            deliver(probe.x, label)
    reads = [(respond(turns[-1].x), turns[-1].label) for turns in h_path]
    receipt = {"reader": type(learner).__name__, "refused": refused}
    if arm in ("RSTDP_BRAIN", "RSTDP_BRAIN_SHUF"):
        receipt.update(delivered=delivered, answers=answers)
    return reads, receipt


def scalar_receipt(m, delivered, answers):
    """Amendment 2026-10-15 A2's scalar receipt for RSTDP_BRAIN_SHUF. HALTS (CellHalt) on a missing,
    non-finite or wrong-length receipt and on any delivered scalar that is not exactly
    circular_shift(m)[i]. Returns the receipt with exact f (diagnostic only) and
    f_material = count(|m_shift[i] - m[i]| > TIE_TOL) / n; `material` is f_material >= VACUITY_FLOOR.
    A stream that replays exactly but moves every value by less than TIE_TOL is NOT material: the
    alignment-dependent reading is then REFUSED, never credited (the reader's caller applies that)."""
    import math

    from snn_data_lake.instruments.g5_readout_cells import (
        TIE_TOL,
        VACUITY_FLOOR,
        circular_shift,
        shift_fraction,
    )

    n = len(m) if m is not None else 0
    if n == 0 or delivered is None or answers is None:
        raise CellHalt("scalar receipt missing: no recorded m, delivered stream or answers")
    if len(delivered) != n or len(answers) != n:
        raise CellHalt(
            f"scalar receipt wrong length: m {n}, delivered {len(delivered)}, answers {len(answers)}"
        )
    if not all(isinstance(v, float) and math.isfinite(v) for v in (*m, *delivered)):
        raise CellHalt("scalar receipt carries a non-finite or non-float value")
    expected = circular_shift(m)
    if list(delivered) != expected:
        raise CellHalt("the delivered replay is not circular_shift(m): wrong scalar replay")
    f_material = sum(1 for a, b in zip(m, expected, strict=True) if abs(b - a) > TIE_TOL) / n
    return {
        "m": list(m),
        "expected": expected,
        "delivered": list(delivered),
        "answers": list(answers),
        "f_exact": shift_fraction(m, expected),
        "f_material": f_material,
        "material": f_material >= VACUITY_FLOOR,
    }


def _check_widths(paths):
    """A2 width preflight: EVERY driven vector of every mode, teach and future, is PD_H wide and finite,
    checked before any learner is built."""
    import math

    for mode, streams in paths.items():
        for stream in streams:
            for episode in stream:
                for turn in episode:
                    if len(turn.x) != PD_H:
                        raise CellHalt(
                            f"mode {mode}: a {len(turn.x)}-wide vector, D.1 registers {PD_H}"
                        )
                    if not all(math.isfinite(v) for v in turn.x):
                        raise CellHalt(f"mode {mode}: a non-finite feature value")


def _digest(rows):
    import hashlib

    return hashlib.sha256(repr(rows).encode()).hexdigest()


def _run_adaptor_arm(seed, arm, paths, labels, shifted):
    """One read-out-only adaptor arm: the same CARRY features and the same labels, one adopted rule."""
    from snn_data_lake.instruments.g5_part_d_adaptors import delta, pc, som

    kind, neutered, is_ctrl = ADAPTOR_ARMS[arm]
    t_path, h_path = paths
    n_in = len(t_path[0][-1].x)
    if kind == "delta":
        unit = delta(labels, n_in)
    elif kind == "pc":
        unit = pc(labels, n_in, seed=seed, neutered=neutered)
    else:
        unit = som(labels, n_in, seed=seed, control=arm in SOM_CTRL_KEYS)
    reads = []
    for epoch, turns in enumerate(t_path):
        probe = turns[-1]
        label = shifted[epoch] if (is_ctrl and shifted is not None) else probe.label
        unit.learn(probe.x, label)
    if kind == "delta" and unit.state()["widened"]:
        raise CellHalt("DELTA widened its vocabulary: the common-vocabulary init did not hold")
    for turns in h_path:
        probe = turns[-1]
        reads.append((unit.respond(probe.x), probe.label))
    return reads


# --------------------------------------------------------------------------------------------------
# The record for one (seed, cell)
# --------------------------------------------------------------------------------------------------
def pd_cell(seed, cell, epochs=PD_EPOCHS, log=print):
    """One (seed, cell) record: arm -> held-out accuracy over the FUTURE split, plus the receipts the
    campaign persists (`_reads` for every arm, `_receipts`). The pool is walked once per mode and shared
    by every arm (see _same_rows); every vector is width-checked before any learner is built."""
    import hashlib

    from snn_data_lake.instruments import taught_problems as tp
    from snn_data_lake.instruments.g5_readout_cells import (
        PD_POOL_CONFIG,
        VACUITY_FLOOR,
        circular_shift,
        shift_fraction,
    )

    problem = tp.PROBLEMS[PD_CELLS[cell]]
    teach = _teach_stream(problem, seed, epochs)
    held = list(problem.episodes(seed, "future"))
    if not held:
        raise CellHalt(f"{cell} seed {seed}: the future split is empty")
    modes = sorted({PD_MODES[a] for a in _arms_of(cell)})
    paths = {m: _path(seed, m, problem, teach, held) for m in modes}
    _same_rows(paths, teach)
    _check_widths(paths)
    labels = sorted({ep[-1].label for ep in teach})
    late = sorted({ep[-1].label for ep in held} - set(labels))
    if late:
        raise CellHalt(
            f"{cell} seed {seed}: future labels {late} were never taught (late vocabulary)"
        )
    shifted = circular_shift([ep[-1].label for ep in teach])
    f = shift_fraction([ep[-1].label for ep in teach], shifted)
    log(
        f"  {cell} seed {seed}: {len(teach)} teach episodes, {len(held)} held-out, labels {labels}, "
        f"shift f {f:.3f}{'  VACUOUS' if f < VACUITY_FLOOR else ''}"
    )
    out, reads, receipts = {}, {}, {}
    for arm in _arms_of(cell):
        p = paths[PD_MODES[arm]]
        sh = shifted if arm in LABEL_SHIFT_ARMS else None
        if arm in LABEL_ARMS:
            m = receipts["RSTDP_BRAIN"]["delivered"] if arm == "RSTDP_BRAIN_SHUF" else None
            r, receipts[arm] = _run_label_arm(seed, arm, p, labels, sh, scalars=m)
        else:
            r = _run_adaptor_arm(seed, arm, p, labels, sh)
        reads[arm] = r
        out[arm] = sum(a == b for a, b in r) / len(r)
    refused = {a: r["refused"] for a, r in receipts.items() if r and sum(r["refused"].values())}
    if refused:
        raise CellHalt(
            f"{cell} seed {seed}: zero-spike percepts refused by E.S1 (AMD-6.2): {refused}"
        )
    scalar = scalar_receipt(
        receipts["RSTDP_BRAIN"]["delivered"],
        receipts["RSTDP_BRAIN_SHUF"]["delivered"],
        receipts["RSTDP_BRAIN_SHUF"]["answers"],
    )
    scalar["brain_answers"] = receipts["RSTDP_BRAIN"]["answers"]
    # two names, one control: the committed reader reads SOM_CTRL, D.2/D.4 register SOM0
    if "SOM0" in out and out["SOM0"] != out["SOM_CTRL"]:
        raise CellHalt("SOM0 and SOM_CTRL are one control and must carry one value")
    # a second, independent path must reproduce the first bit for bit: the runner is deterministic
    replay = _path(seed, "carry", problem, teach, held)
    for a, b in zip(paths["carry"][1], replay[1], strict=True):
        if a[-1].x != b[-1].x:
            raise CellHalt(f"{cell} seed {seed}: the carry path is not reproducible")
    out["_same_rows"] = hashlib.sha256(
        ",".join(f"{ep[-1].text}|{ep[-1].label}" for ep in teach).encode()
    ).hexdigest()[:16]
    out["_shift_f"] = f
    out["_reads"] = reads
    out["_receipts"] = {
        "label_f": f,
        "label_vacuous": f < VACUITY_FLOOR,
        "scalar": scalar,
        "labels": labels,
        "teach_order": _digest([(ep[-1].text, ep[-1].label) for ep in teach]),
        "future_order": _digest([(ep[-1].text, ep[-1].label) for ep in held]),
        "features": {
            m: _digest([[t.x for t in ep] for stream in paths[m] for ep in stream]) for m in modes
        },
        "memory_span": problem.delay_turns * PD_POOL_CONFIG["T_in"],
        # AMD-6: which reader each label arm read through, and its zero-spike refusals
        "readers": {
            a: {"reader": r["reader"], "refused": r["refused"]}
            for a, r in receipts.items()
            if r is not None
        },
    }
    return out


def pd_records(seeds, cells=None, epochs=PD_EPOCHS, log=print, stamp=False):
    """records[seed][cell][arm]. One arm per subprocess is the caller's split; this is the serial
    reference available to the explicit fixture entry; defining the entry does not record a run.

    D.1: `home.require_isolated_home()` runs before any lake-binding import (record 2.6 PA9, the shared
    guard R1 built -- one mechanism, P2, never a second one here). `stamp=True` adds the live-lake
    `lake_snapshot` before/after the stage; it costs about 13 s against the live home (the 3.3 GB lake
    takes ~6.4 s per stamp, measured by G6 at 80d9387c), so it is the campaign's choice, not the fixture
    smoke's."""
    cells = tuple(PD_CELLS) if cells is None else tuple(cells)
    from snn_data_lake.substrate import home

    home.require_isolated_home()
    before = home.lake_snapshot(home.home()) if stamp else None
    rec = {}
    for s in seeds:
        rec[s] = {cell: pd_cell(s, cell, epochs=epochs, log=log) for cell in cells}
    if stamp and not home.live_lake_untouched(home.home(), before):
        raise CellHalt("the live lake moved during the stage")
    return rec


# --------------------------------------------------------------------------------------------------
# `cert`: the two facts that decide whether PD-R2 reads
# --------------------------------------------------------------------------------------------------
def expansion_solves(problem, seed, h, epochs=PD_EPOCHS):
    """Does G2's expansion solve this cell at h, read on the FUTURE split through G2's own reader and
    G2's own solved() predicate? Part D cites this only for the certified H (note (c))."""
    from snn_data_lake.instruments import taught_problems as tp
    from snn_data_lake.instruments.taught_campaign import presized_expansion

    reader = presized_expansion(problem, h, seed)
    for ep in _teach_stream(problem, seed, epochs):
        reader.learn_turn(ep[-1].text, None, feedback=ep[-1].label)
    held = list(problem.episodes(seed, "future"))
    reads = [(reader.route_text(ep[-1].text), ep[-1].label) for ep in held]
    return tp.solved(problem, seed, "future", reads)


def cert_for(cell, seed, epochs=PD_EPOCHS, reads=None):
    """`cert` for read_d1: the expansion's certified-H solve (S0C1 only), and whether a PROVEN-STATELESS
    reader solved a plain S1 cell. Note (e): neuter_reset is stateless per turn at T_in = 1 (it equals the
    reset form), so the HALT clause applies to that arm and to EXPANSION_H, and to nothing else."""
    from snn_data_lake.instruments import taught_problems as tp

    problem = tp.PROBLEMS[PD_CELLS[cell]]
    stateless_solved_s1 = False
    expansion_ok = None
    if cell == "S0C1":
        expansion_ok = expansion_solves(problem, seed, 64, epochs=epochs)
    if cell in ("S1C0", "S1C1") and reads is not None:
        for arm in STATELESS_ARMS:
            if tp.solved(problem, seed, "future", reads.get(arm, [])):
                stateless_solved_s1 = True
    return {"expansion_solves_s0c1_at_64": expansion_ok, "stateless_solved_s1": stateless_solved_s1}


# --------------------------------------------------------------------------------------------------
# SELF-CHECK: the runner's constructed reds (brain-free, fixture RNG seeds only, cheap)
# --------------------------------------------------------------------------------------------------
FIXTURE_SEEDS = range(
    261003, 261011
)  # DRAFT AMD-1: fixture seeds the brain factory accepts (not recording seeds)


def self_check():
    """The runner's reds at gate cost: a wrong-width path halts, the same-rows check halts a perturbed
    stream, a cell is deterministic, PRODNEUTER IS NOTUNE through the real cell path (note (f)), and a
    non-fixture seed block is refused without the lead's go. The fuller pin (the S1 halt clause, SOM0
    vs SOM, the incumbent's teaching, the shuffle's reach, the reader integration) is
    tests/test_g5_part_d_cells.py. Returns True; raises on the first failure."""
    from snn_data_lake.instruments import taught_problems as tp

    try:
        _n_in([[Turn("t", [0.0] * 8, True, "GREET")]])
    except CellHalt:
        pass
    else:
        raise AssertionError("a wrong-width feature path did not halt")
    problem = tp.PROBLEMS["i.S0C1"]
    teach = _teach_stream(problem, FIXTURE_SEEDS[0], 1)
    paths = {"carry": _path(FIXTURE_SEEDS[0], "carry", problem, teach, [])}
    if _same_rows(paths, teach) != len(teach):
        raise AssertionError("the same-rows check counted the wrong stream")
    try:
        _same_rows(paths, teach[:-1])
    except CellHalt:
        pass
    else:
        raise AssertionError("a perturbed teach stream did not halt the same-rows check")
    rec = pd_cell(FIXTURE_SEEDS[0], "S0C1", epochs=2, log=lambda *_: None)
    body = {k: v for k, v in rec.items() if not k.startswith("_")}
    if body != {
        k: v
        for k, v in pd_cell(FIXTURE_SEEDS[0], "S0C1", epochs=2, log=lambda *_: None).items()
        if not k.startswith("_")
    }:
        raise AssertionError("a cell is not deterministic across two walks")
    if set(body) != set(_arms_of("S0C1")):
        raise AssertionError("the cell does not carry every registered arm")
    sanity = pd_cell(FIXTURE_SEEDS[0], "S0C0", epochs=4, log=lambda *_: None)
    if sanity["RSTDP_BRAIN_PRODNEUTER"] != sanity["RSTDP_NOTUNE"]:
        raise AssertionError("PRODNEUTER != NOTUNE: a deposit with d = 0 moved a weight (note f)")
    if main(["--seeds", "11410", "11417", "--cells", "S0C0", "--epochs", "1"]) != 2:
        raise AssertionError("a non-fixture seed block was not refused")
    print(
        "g5_part_d_cells self-check OK: a wrong-width path and a perturbed stream halt; an S0C1 cell "
        "is deterministic across two walks and carries every registered arm; PRODNEUTER == NOTUNE "
        "through the real cell path; a non-fixture seed block is refused without the lead's go"
    )
    return True


# --------------------------------------------------------------------------------------------------
# CLI: fixtures only. A registered seed block needs the lead's written go.
# --------------------------------------------------------------------------------------------------
def main(argv=None):
    import sys

    from snn_data_lake.instruments.g5_part_d_adaptors import code_hash

    argv = sys.argv[1:] if argv is None else argv
    if not argv:
        self_check()  # carried_state_driver's pattern: no arguments runs the self-check
        return 0
    seeds = FIXTURE_SEEDS
    if "--seeds" in argv:
        i = argv.index("--seeds")
        seeds = range(int(argv[i + 1]), int(argv[i + 2]) + 1)
        if not all(FIXTURE_SEEDS.start <= s < FIXTURE_SEEDS.stop for s in seeds) and (
            "--lead-go" not in argv
        ):
            print("REFUSED: a non-fixture seed block needs the lead's written go")
            return 2
    cells = tuple(argv[argv.index("--cells") + 1].split(",")) if "--cells" in argv else ("S0C1",)
    epochs = int(argv[argv.index("--epochs") + 1]) if "--epochs" in argv else PD_EPOCHS
    lo, hi = seeds[0], seeds[-1]
    print(f"g5_part_d_cells: fixtures {lo}..{hi}, cells {cells}, epochs {epochs}")
    print(f"adaptor code hash {code_hash()}")
    rec = pd_records(seeds, cells, epochs=epochs)
    for cell in cells:
        for arm in _arms_of(cell):
            vals = [rec[s][cell][arm] for s in seeds]
            print(f"  {cell} {arm:<22} " + " ".join(f"{v:.3f}" for v in vals))
    return 0


if __name__ == "__main__":
    import sys

    sys.exit(main())
