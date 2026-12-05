# ruff: noqa: E501
"""Retention fixture (reviewers A and B, round 1 on the shared-weights finding, relay 2026-12-05 11:37Z).

PRE-STATED, pushed before any seed below is run. COUNTS ONLY, a dev fixture: no claim, no verdict, no
G3 number. Seeds 9100-9105 (exposed to F32, withdrawn from G3's confirmatory use by amendment (b));
never 9000-9015 (amendment (h)'s setting and check halves). The incumbent learner on the branch is NOT
changed: every switch below is installed on the fixture's own learner instance.

One row per (seed, cell). Protocol, the same in every cell:
  1. `taught_problems.canonical_incumbent(seed)` (or the cell's variant) is taught i.S0C0 with no grown
     unit until 10 stable solved validation reads, at most 400 epochs. Baseline = which of its 8 taught
     items read right, learning off.
  2. (cell b only) rest between the problems.
  3. A c1d arm on the SAME learner: 3 rounds of [9 units from `targeted_source` (registered TRAIN,
     K_CANDIDATES) installed in the port, then 60 teaching epochs of c1d's schedule]. No ledger, no gate,
     no admission ticket: this is a fixture, not an arm run.
  After every epoch of step 3 the 8 held items are read (learning off) and c1d's validation split is read.
Reported per row: S0C0 solved, its epochs, items right at baseline, items right just before c1d teaching,
items LOST at the end, the WORST loss at any epoch end, c1d taught items right of 32 at the end, whether
c1d's validation reads hold a stable-10 run, grown units.

Cells:
  a          as found (the canonical incumbent: plasticity stack ON)
  b          stack on, and between the problems every label neuron rests `benna_fusi.RELAX` (200) steps
             through the stack's own `relax` (consolidation runs during teaching already)
  c          after each c1d teaching episode, one held i.S0C0 episode is taught (its own schedule, in order)
  d          the frozen rows do not learn during c1d: a deposit moves the grown output synapses only
             (the existing `_g9_neuron_mask` cannot do this: a masked neuron skips its grown deposit too)
  e          local updates: a deposit and its stabilizers move only the input lines whose feature is
             nonzero in the taught stimulus; every other line, and its consolidation cascade, is put back
  f.stack    stack off (stack=None)
  f.tail     the deposit alone is kept off the inactive lines; the stabilizers still act on the whole row
  f.<part>   one stack part off, each alone: short_term, homeostatic, intrinsic, metaplastic, ei,
             consolidation

ADJUSTMENTS (reviewers A and B, relay 2026-12-05 11:47Z; pushed before any v2 cell ran; the cells above
were already running and are NOT re-run, only labelled):
  - B's correction: the taught learner's T_POST is 6, so a deposit moves the item's own word lines plus
    the first few empty FILLER lines (zero-feature lines whose rank is below T_POST), not all 52.
  - Label of cell e as run: "e.active" = no deposit on any zero-feature line AND the stabilizers put
    back on every zero-feature line (deposit and stabilizers on the item's own lines only).
  - B's cell (e), "no deposit on the filler lines", is what cell f.tail implements (the deposit is taken
    off the zero-feature lines, of which only the fillers had one; the stabilizers act on the whole row).
  - Label of cell d as run: "d.row" = the whole frozen output rows held, grown outputs only learn.
v2 cells (same protocol; extra column c1d_right_before = c1d taught items right before its teaching):
  b0         rest-only control: i.S0C0 solved, 200 relax steps, read; NO c1d (its columns are null)
  d.syn      frozen PER SYNAPSE: the protected lines are those any held i.S0C0 item's read depends on
             (rank below T_POST in that item's code, fillers included); after every deposit made during
             c1d those lines, and their consolidation cascade, are put back on the deposited neuron
  g          combined: e.active (no filler deposit, stabilizers on the item's own lines only) plus
             d.syn's per-synapse protection taken at the solve
Guard (5): a cell that stops forgetting by stopping learning does not count. No threshold is invented
here: c1d_right_of_32 and c1d_right_before are reported beside cell a's on the same seed.

v3 cell (asked by the stack's owner, relay 2026-12-05 16:45Z; pushed before it ran):
  posed      the "posed-door learner": the class the live posed door builds
             (`g5_part_d_cells._learner`: SpikingInteractionLearner(labels, n_in, seed), class defaults, NO
             stack), here 52 wide on the text code (the door's own is 256 wide over pool features, not run).
             It differs from f.stack only in the class-default t_post.

v4 rows (asked by the coordinator for A and B's round 2, relay 2026-12-05 16:47Z; pushed before they ran):
  items.<cell>   for cells a, d (d.row) and f.consolidation: the SAME run again (the runs are
                 deterministic; the row repeats the first row's counts so a difference would show), with
                 extra learning-off reads: `lost_by_epoch` = positions of the held items read wrong at each
                 epoch end (baseline-right only); `labels` = the 8 held items' labels; `drives_before` /
                 `drives_end` = per held item [GREET drive, GOAL drive, largest other label's drive],
                 frozen + grown, just before c1d's first unit and at the end.
  c1d.alone      control: c1d with NO held problem first, cell a's learner and settings (27 units, 180
                 epochs). c1d.alone.f.stack: the same with the stack off.
Note on the settings: 27 units / 180 epochs (3 x [9 units, 60 epochs]) is THIS FIXTURE'S choice, not the
frozen G3 arm setting (batch 9 through the gated loop with a diagnosis each turn, up to 400 epochs per
attempt with a stable-10 early end, first budget 52). The fixture runs no diagnosis and no gate.

v5 rows (reviewers A and B, round 2, relay 2026-12-05 16:49Z; pushed before they ran). Diagnostic only:
no cell is adopted from this, no non-zero bound, nothing here is a claim about the Brain's posed path.
Each v5 row is one run with learning-off reads added at every epoch end:
  lost_by_epoch    positions of the held items read wrong (baseline-right only); `labels` gives their labels
  share_by_epoch   how many of c1d's 32 taught items are answered [GREET, GOAL, any other label]
  bias_by_epoch    [GREET drive, GOAL drive] (frozen + grown) on the EMPTY text: every line is a filler
  lost_at_admit    held items lost straight after each of the 3 unit installs (the signed "admit" point)
  lost_at_round_end  held items lost after each round's 60 epochs (the signed "grow step" / window close)
  lost_end is the end-of-trial read (the commit-shaped read); lost_worst the worst at any epoch end.
Cells: v5.a, v5.d (d.row), v5.e (e.active), v5.g as defined above, and
  v5.A   e.active, and every c1d unit is CONFINED before its install: its input weights are zeroed on every
         line that is not one of c1d's own word lines, and on every line whose rank is inside the unit's
         window (12) in any held text; a unit that still crosses on any held text is REFUSED (not
         installed; `refused_units` counts them): "silent on every held text" asserted at admission
  v5.B   d.row, and the held problem's reads are taken with c1d's units masked out (the port absent
         for that read only). A worst loss of 0 would confirm the grown route.

v6 rows (the author's follow-up to cell A, 2026-12-05 ~17:10Z; pushed before they ran; same v5 reads):
  v5.Ca  cell A's confined units on the AS-FOUND learner (cell a's deposits; no e.active)
  v5.Fa  the FIRING form alone on the as-found learner: units are NOT confined; a unit that crosses on
         any held text is refused (not installed; `refused_units`), so fewer than 27 may be installed
  v5.Fe  the firing form alone, with e.active's deposits

Disclosures: the mechanics were smoke-run once on exposed seed 8900 at 1 round x 3 epochs (does it run;
no count kept). The finding that started this (record section 18) was seen on dev seed 9000 inside a
test fixture: it read i.S0C0's items and c1d's CAPACITY diagnosis there, never a grown size at solve,
so it does not read amendment (h)'s setting-half quantity; disclosed in (h) all the same.

Usage: python retention_forgetting_fixture_1205.py OUT.jsonl SEED [SEED ...]        (the v1 cells)
       python retention_forgetting_fixture_1205.py OUT.jsonl v2 SEED [SEED ...]     (the v2 cells)
"""

import copy
import json
import sys

from snn_data_lake.instruments import growth_campaign as gc
from snn_data_lake.plasticity import benna_fusi
from snn_data_lake.plasticity.plasticity_rule_stack import PlasticityRuleStack
from snn_data_lake.readout import taught_problems as tp
from snn_data_lake.readout.posed_problem import chat_grown_deposit

HELD, GROWN = tp.PROBLEMS["i.S0C0"], tp.PROBLEMS["c1d"]
ROUNDS, BATCH, EPOCHS = 3, 9, 60
PARTS = ("short_term", "homeostatic", "intrinsic", "metaplastic", "ei", "consolidation")
CELLS = ("a", "b", "c", "d", "e", "f.stack", "f.tail", *(f"f.{p}" for p in PARTS))
CELLS_V2 = ("b0", "d.syn", "g")
CELLS_V3 = ("posed",)
CELLS_V5 = ("v5.a", "v5.d", "v5.e", "v5.g", "v5.A", "v5.B")
CELLS_V6 = ("v5.Ca", "v5.Fa", "v5.Fe")
CELLS_V4 = ("items.a", "items.d", "items.f.consolidation", "c1d.alone", "c1d.alone.f.stack")


def build(seed, cell):
    if cell == "posed":
        from snn_data_lake.instruments.g5_part_d_cells import _learner
        from snn_data_lake.readout import _IXN_INTENTS
        from snn_data_lake.readout import inseparable_problem as ip

        return _learner(_IXN_INTENTS, ip.N_IN, seed)
    learner = tp.canonical_incumbent(seed)
    if cell == "f.stack":
        learner.stack = None
    elif cell.startswith("f.") and cell[2:] in PARTS:
        learner.stack = PlasticityRuleStack(
            n_neurons=len(learner.responses), seed=seed, **{cell[2:]: False}
        )
    return learner


def track_active(learner):
    """Remember which input lines carry a nonzero feature in the stimulus being encoded."""
    encode = learner.encode

    def remembering(stimulus):
        learner._fixture_active = [x != 0 for x in stimulus]
        return encode(stimulus)

    learner.encode = remembering


def grown_only(learner):
    """Cell d: the frozen rows are held; only the grown output synapses take the deposit."""

    def deposit(li, code, d):
        gain = 1.0 if learner.stack is None else learner.stack.pre_gain(li)
        chat_grown_deposit(learner, li, code, float(d) * gain)
        return [0.0] * learner.n_in

    learner._deposit = deposit


def put_back(learner, lines):
    """After the whole deposit (stabilizers included) the lines `lines()` names are put back on the
    deposited neuron, with their consolidation cascade and its reference weight. Cell e: the
    zero-feature lines. Cell d.syn: the protected lines. Cell g: both."""
    deposit, cons = learner._deposit, learner.stack._cons

    def kept(li, code, d):
        neuron, held = learner.neurons[li], lines()
        w = list(neuron.w)
        cas = None if cons._cas[li] is None else copy.deepcopy(cons._cas[li])
        out = deposit(li, code, d)
        for k in held:
            neuron.w[k] = w[k]
            cons._prev[li][k] = w[k]
            if cas is not None:
                cons._cas[li][k] = cas[k]
        return out

    learner._deposit = kept


def protected_lines(learner, arm):
    """The lines any held item's read depends on: rank below T_POST in that item's code."""
    from snn_data_lake.readout.interaction_learning import text_features

    lines = set()
    for text in arm.texts:
        code = learner.encode(text_features(text, learner.n_in))
        lines |= {k for k, t in enumerate(code) if t < learner.t_post}
    return frozenset(lines)


def tail_excluded(learner):
    """Cell f.tail: the reward deposit is taken off the inactive lines before the stabilizers run."""
    deposit, stabilize = learner._deposit, learner.stack.stabilize
    before = {}

    def noting(li, code, d):
        before["w"] = list(learner.neurons[li].w)
        return deposit(li, code, d)

    def trimmed(neuron_id, weights, activity):
        weights = [
            w if on else w0
            for w, w0, on in zip(weights, before["w"], learner._fixture_active, strict=True)
        ]
        return stabilize(neuron_id, weights, activity)

    learner._deposit, learner.stack.stabilize = noting, trimmed


def drives(learner, arm):
    """Per item of `arm`: [GREET drive, GOAL drive, largest other label's drive], frozen + grown."""
    from snn_data_lake.readout.interaction_learning import text_features
    from snn_data_lake.readout.posed_problem import chat_grown_drives

    out = []
    for text in arm.texts:
        code = list(learner.encode(text_features(text, learner.n_in)))
        d = [learner._drive(n, code) for n in learner.neurons]
        d = [x + y for x, y in zip(d, chat_grown_drives(learner, code), strict=True)]
        named = [d[learner.responses.index(lab)] for lab in ("GREET", "GOAL")]
        rest = max(
            x for lab, x in zip(learner.responses, d, strict=True) if lab not in ("GREET", "GOAL")
        )
        out.append([round(x, 4) for x in (*named, rest)])
    return out


def run_alone(seed, cell):
    """Control: c1d with no held problem first."""
    learner = build(seed, cell[len("c1d.alone") + 1 :] or "a")
    arm = gc.ArmLearner(learner, GROWN, seed, allowed_block=(seed, seed + 1))
    before, source, reads = arm.retention_read(), gc.targeted_source(arm), []
    for _ in range(ROUNDS):
        units, _evals = source(BATCH)
        arm._install((*arm.segment, *units))
        for _ in range(EPOCHS):
            for episode in next(arm._schedule):
                arm.reader.teach(episode, episode[-1].label)
            reads.append(arm._validation_solved())
    return {
        "seed": seed,
        "cell": cell,
        "stack": learner.stack is not None,
        "c1d_right_before": before,
        "c1d_right_of_32": arm.retention_read(),
        "c1d_validation_stable": bool(gc._stable_run(reads)),
        "c1d_first_solved_epoch": next((k + 1 for k, ok in enumerate(reads) if ok), None),
        "units": len(arm.segment),
    }


def run_v5(seed, cell):
    from dataclasses import replace

    from snn_data_lake.growth.grown_code import latency
    from snn_data_lake.readout.interaction_learning import text_features

    kind = cell[3:]
    learner = build(seed, {"A": "e", "B": "d", "Ca": "a", "Fa": "a", "Fe": "e"}.get(kind, kind))
    track_active(learner)
    block = (seed, seed + 1)
    first = gc.ArmLearner(learner, HELD, seed, allowed_block=block)
    solved = first.attempt(400)
    base = first.held_read()
    guard = protected_lines(learner, first) if kind == "g" else frozenset()
    arm = gc.ArmLearner(learner, GROWN, seed, allowed_block=block)
    c1d_before = arm.retention_read()

    def code(text):
        return list(learner.encode(text_features(text, learner.n_in)))

    def idle():
        return {k for k, on in enumerate(learner._fixture_active) if not on}

    if kind in ("d", "B"):
        grown_only(learner)
    elif kind in ("e", "A", "Fe"):
        put_back(learner, idle)
    elif kind == "g":
        put_back(learner, lambda: idle() | guard)

    def lost():
        port = learner._g9_context
        if kind == "B":
            learner._g9_context = None
        try:
            now = first.held_read()
        finally:
            learner._g9_context = port
        return [k for k, (was, is_) in enumerate(zip(base, now, strict=True)) if was > is_]

    def share():
        answers = [learner.route_text(text) for text in arm.texts]
        greet, goal = answers.count("GREET"), answers.count("GOAL")
        return [greet, goal, len(answers) - greet - goal]

    def bias():
        from snn_data_lake.readout.posed_problem import chat_grown_drives

        ranks = code("")
        d = [learner._drive(n, ranks) for n in learner.neurons]
        d = [x + y for x, y in zip(d, chat_grown_drives(learner, ranks), strict=True)]
        return [round(d[learner.responses.index(lab)], 4) for lab in ("GREET", "GOAL")]

    held_codes = [code(text) for text in first.texts]
    own = {k for text in arm.texts for k, x in enumerate(text_features(text, learner.n_in)) if x}
    refused = 0

    def confined(units):
        nonlocal refused
        kept = []
        for unit in units:
            near = {k for ranks in held_codes for k, t in enumerate(ranks) if t < unit.window}
            if kind in ("A", "Ca"):
                unit = replace(
                    unit, w_in=tuple(w if k in own - near else 0.0 for k, w in enumerate(unit.w_in))
                )
            if any(latency(unit, ranks, learner.tau) is not None for ranks in held_codes):
                refused += 1
            else:
                kept.append(unit)
        return kept

    source = gc.targeted_source(arm)
    row = {k: [] for k in ("lost_by_epoch", "share_by_epoch", "bias_by_epoch")}
    row.update(lost_at_admit=[], lost_at_round_end=[])
    reads = []
    for _ in range(ROUNDS):
        units, _evals = source(BATCH)
        arm._install(
            (*arm.segment, *(confined(units) if kind in ("A", "Ca", "Fa", "Fe") else units))
        )
        row["lost_at_admit"].append(lost())
        for _ in range(EPOCHS):
            for episode in next(arm._schedule):
                arm.reader.teach(episode, episode[-1].label)
            row["lost_by_epoch"].append(lost())
            row["share_by_epoch"].append(share())
            row["bias_by_epoch"].append(bias())
            reads.append(arm._validation_solved())
        row["lost_at_round_end"].append(row["lost_by_epoch"][-1])
    return {
        **row,
        "seed": seed,
        "cell": cell,
        "labels": list(first.labels),
        "s0c0_solved": bool(solved),
        "base_right": sum(base),
        "lost_end": len(row["lost_by_epoch"][-1]),
        "lost_worst": max(len(x) for x in row["lost_by_epoch"]),
        "c1d_right_before": c1d_before,
        "c1d_right_of_32": arm.retention_read(),
        "c1d_validation_stable": bool(gc._stable_run(reads)),
        "units": len(arm.segment),
        "refused_units": refused,
    }


def run(seed, cell):
    if cell.startswith("v5."):
        return run_v5(seed, cell)
    if cell.startswith("c1d.alone"):
        return run_alone(seed, cell)
    detail = cell.startswith("items.")
    name, cell = cell, cell[len("items.") :] if detail else cell
    learner = build(seed, cell)
    track_active(learner)
    block = (seed, seed + 1)
    first = gc.ArmLearner(learner, HELD, seed, allowed_block=block)
    solved = first.attempt(400)
    base = first.held_read()
    extra = {}
    if cell in ("b", "b0"):
        for li, neuron in enumerate(learner.neurons):
            settled = learner.stack.relax(li, benna_fusi.RELAX)
            if settled is not None:
                neuron.w = list(settled)
    before = first.held_read()
    if cell == "b0":
        return {
            "seed": seed,
            "cell": cell,
            "stack": True,
            "s0c0_solved": bool(solved),
            "s0c0_epochs": first.attempts[-1]["epochs"],
            "base_right": sum(base),
            "right_before_c1d": sum(before),
            "lost_end": sum(was > is_ for was, is_ in zip(base, before, strict=True)),
        }
    guard = protected_lines(learner, first) if cell in ("d.syn", "g") else frozenset()
    arm = gc.ArmLearner(learner, GROWN, seed, allowed_block=block)
    c1d_before = arm.retention_read()
    if detail:
        extra.update(
            labels=list(first.labels), drives_before=drives(learner, first), lost_by_epoch=[]
        )

    def idle():
        return {k for k, on in enumerate(learner._fixture_active) if not on}

    if cell == "d":
        grown_only(learner)
    elif cell == "e":
        put_back(learner, idle)
    elif cell == "d.syn":
        put_back(learner, lambda: guard)
    elif cell == "g":
        put_back(learner, lambda: idle() | guard)
    elif cell == "f.tail":
        tail_excluded(learner)
    source = gc.targeted_source(arm)
    replay = (e for epoch in HELD.teach_epochs(seed, sys.maxsize) for e in epoch)
    worst, reads = 0, []
    for _ in range(ROUNDS):
        units, _evals = source(BATCH)
        arm._install((*arm.segment, *units))
        for _ in range(EPOCHS):
            for episode in next(arm._schedule):
                arm.reader.teach(episode, episode[-1].label)
                if cell == "c":
                    held = next(replay)
                    first.reader.teach(held, held[-1].label)
            now = first.held_read()
            worst = max(worst, sum(was > is_ for was, is_ in zip(base, now, strict=True)))
            if detail:
                extra["lost_by_epoch"].append(
                    [k for k, (was, is_) in enumerate(zip(base, now, strict=True)) if was > is_]
                )
            reads.append(arm._validation_solved())
    now = first.held_read()
    if detail:
        extra["drives_end"] = drives(learner, first)
    return {
        **extra,
        "seed": seed,
        "cell": name,
        "stack": learner.stack is not None,
        "s0c0_solved": bool(solved),
        "s0c0_epochs": first.attempts[-1]["epochs"],
        "base_right": sum(base),
        "right_before_c1d": sum(before),
        "lost_end": sum(was > is_ for was, is_ in zip(base, now, strict=True)),
        "lost_worst": worst,
        "c1d_right_before": c1d_before,
        "c1d_right_of_32": arm.retention_read(),
        "protected_lines": len(guard),
        "c1d_validation_stable": bool(gc._stable_run(reads)),
        "units": len(arm.segment),
    }


if __name__ == "__main__":
    out, rest = sys.argv[1], sys.argv[2:]
    sets = {"v2": CELLS_V2, "v3": CELLS_V3, "v4": CELLS_V4, "v5": CELLS_V5, "v6": CELLS_V6}
    cells = sets.get(rest[0], CELLS)
    seeds = [int(s) for s in rest if s not in sets]
    with open(out, "a", encoding="utf-8") as sink:
        for seed in seeds:
            for cell in cells:
                row = run(seed, cell)
                sink.write(json.dumps(row, sort_keys=True) + "\n")
                sink.flush()
                print(row, flush=True)
