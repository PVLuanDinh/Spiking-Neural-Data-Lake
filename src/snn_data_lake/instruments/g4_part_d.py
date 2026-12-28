"""G4 Part D / T2 (g4-wiring-prior.md 3.3; DRAFT amendment g4-part-d-amendment-DRAFT-1205.md): the wiring site
and T2's positive control, built on fixtures.

The wiring site (draft D-W, option W1): a grown unit, once admitted, draws k afferents WITHOUT replacement from
the existing units of its map cell, with probability proportional to
`wiring_prior.attach_probabilities(existing, [new], record)` -- existing presynaptic, the new unit postsynaptic.
A grown unit is a relay of its afferents for the learner's port.

T2's positive control (3.3 D5): two planted witness units in a cluster at the growth site, decoys filling a disc
sheet at Part B's tangential density; CORRECT (the record's kernel on the placed positions) against POS-SHUFFLED
(witness and decoy positions permuted together). The endpoint built here is U_reach -- grown units until the
grown units' afferents hold both witnesses, censored at budget + batch -- the learner-free part of T2's chain
(reported beside G3's U, never deciding; draft section 2). The bar is `infra.paired_statistic.contrast` at
S = 8; SEPARATES iff MET, otherwise T2 reads REFUSED (insensitive instrument), never RED.

No width or density lives here: both come from a Part B record (`wiring_prior` refuses any other). No H01 file,
no Brain, no lake. Registered seeds (10400-10499) are refused without the written go.

  PYTHONUTF8=1 PYTHONPATH=src python -m snn_data_lake.instruments.g4_part_d        (self-check)
"""

import math
import random
import zlib

import numpy as np

from snn_data_lake.gates.unit_label_gate import require_admissible
from snn_data_lake.growth.placement import (
    DEPTH_BANDS,
    LAYER_E_FRACTION,
    LAYER_NAMES,
    LAYER_OCCUPANCY,
    place_labeled,
)
from snn_data_lake.growth.wiring_prior import (
    RecordRefused,
    _check,
    attach_probabilities,
    check_lateral_density,
    is_lateral,
    kernel_shape,
    pathway_cell,
    population,
)
from snn_data_lake.infra.paired_statistic import contrast
from snn_data_lake.reservoir.cortical_microcircuit import CONN_PROB

T2_SEEDS = tuple(range(10400, 10408))
POSITIVE_CONTROL_SEEDS = tuple(range(10410, 10418))
REGISTERED = range(10400, 10500)
DEV_SEEDS = tuple(range(10500, 10600))  # G4's generator development and reds (3.4)
PAIRS = 8
SHEET_SIZES = (1000, 2000, 4000)  # Part E's substrate rule (3.4), shared by the draft (section 2)
K_AFFERENTS = 4  # draft section 1, a session choice
BUDGET = 64  # draft section 2, a session choice
BATCH = 1
SITE = (0.5 / 14, 1.5 / 4)  # the cortex cell G3's growth_loop self-check uses
CENTRE_UM = (0.0, 0.0)
SEPARATES, REFUSED = "SEPARATES", "REFUSED (insensitive instrument)"

#: Read statically by `gates/gradient_claim_gate.py`; never imported by it. Declared 2026-12-05 23:45Z by the
#: PR 23 owner (G4 thread closed; file arrived with PR 36 1c1a0ef5).
GRADIENT_CLAIM = {
    "_cone_fit_residual": (
        "NOT_A_RULE",
        "The REPORT-ONLY nulls' residual update in pl_select: per output column, scipy nnls fits the "
        "picked units' signed features to the residual and returns residual minus the fit. It is "
        "used only for the row-shuffled and label-permuted null picks, which have no learner to "
        "teach; it writes no weight, no synapse and no learner state, and its weights are discarded",
    ),
}


class Infeasible(ValueError):
    """A world or a draw the registered numbers cannot build: REFUSED, never repaired."""


class SeedRefused(ValueError):
    """A registered seed without the written go, or not exactly S paired seeds."""


#: Problem B (r4): G3's primary problem c1d, where G3's C16 port control PASSES; (ii) XOR read REFUSED there.
PROBLEM = "c1d"


def _is_problem(problem_id):
    return problem_id == PROBLEM


def witness_layer():
    """r3: the layer an excitatory witness is placed in -- the first LAYER_NAMES layer maximising the expected
    afferent weight sum_L P(L | E) x CONN_PROB[pop(L, E)][pop(witness, E)] over grown E units' layers (H01's
    P(layer | E), the draw place_labeled uses). A rule read off the tables, not a tuned value; it takes the
    layer lottery out of CORRECT's censoring. Layers stay with the unit under POS-SHUFFLED, so both arms
    carry it."""
    occ, ef = LAYER_OCCUPANCY["value"], LAYER_E_FRACTION["value"]
    p = {L: occ[L] * ef[L] for L in LAYER_NAMES if occ[L] * ef[L] > 0}
    score = {w: sum(p[L] * CONN_PROB[population(L, 1)][population(w, 1)] for L in p) for w in p}
    best = max(score.values())
    return next(w for w in LAYER_NAMES if w in score and score[w] == best)


def density(record):
    """Part B's pooled tangential density (somata per mm^2 of sheet); a record without it is refused."""
    rec = _check(record)
    try:
        value = rec["density_per_mm2"]["pooled"]
    except (KeyError, TypeError) as exc:
        raise RecordRefused("the Part B record carries no pooled density_per_mm2") from exc
    return float(value)


def sheet_size(record):
    """N = the smallest of SHEET_SIZES whose disc diameter at the record's density is >= 6 x sigma_um."""
    # clearance (design 1217 section 34): 6 x sigma ignores 92 % of this kernel
    if is_lateral(record):
        raise RecordRefused("T2 has no sheet-size rule for a kernel with an exponential part")
    rho, sigma = density(record), float(_check(record)["sigma_um"])
    for n in SHEET_SIZES:
        if 2000.0 * math.sqrt(n / (rho * math.pi)) >= 6.0 * sigma:
            return n
    raise Infeasible(f"no sheet of {SHEET_SIZES} units covers 6 x {sigma} um at {rho}/mm^2")


def planted_world(record, *, seed, inside=0, problem=PROBLEM):
    """Label records of the planted sheet: witnesses 0 and 1 (plus `inside` decoys, the dilution series) in a
    disc at the site centre, and decoys filling a disc sheet of sheet_size(record) units at the same
    density. Every planted unit is an excitatory cortex unit (roles "E"); the two witnesses sit in
    witness_layer() at its band's mid depth (r3). Disclosed: the two discs overlap,
    so the density inside the cluster disc is the record's plus the cluster's."""
    rho, n = density(record), sheet_size(record)
    n_in = 2 + int(inside)
    if n_in >= n:
        raise Infeasible(f"{n_in} cluster units do not fit a sheet of {n}")
    ids_in = list(range(n_in))  # 0 and 1 are the witnesses (G7 unit_ids are non-negative ints)
    # region stays a literal at each call so the growth coverage census can attribute the site
    common = dict(site=SITE, problem_id=problem, centre_um=CENTRE_UM, density_per_mm2=rho)
    cluster = place_labeled(
        n_in,
        unit_ids=ids_in,
        batch_id=0,
        seed=seed,
        roles=("E",) * n_in,
        region="cortex",
        **common,
    )
    sheet = place_labeled(
        n - n_in,
        unit_ids=list(range(n_in, n)),
        batch_id=1,
        seed=seed ^ zlib.crc32(b"g4d/sheet"),
        roles=("E",) * (n - n_in),
        region="cortex",
        **common,
    )
    lw = witness_layer()
    lo, hi = DEPTH_BANDS[lw]
    for u in cluster[:2]:
        u["layer"] = lw
        u["position"] = (*u["position"][:4], (lo + hi) / 2.0)
    units = cluster + sheet
    require_admissible(
        units, resolve_problem=problem.__eq__, known_unit=lambda uid: False
    )  # G7 admission
    return {"units": units, "witness": (0, 1)}


def shuffle_positions(units, seed):
    """POS-SHUFFLED: the same units with their positions permuted (witnesses and decoys together); unit id,
    layer, sign and every other label stay with the unit."""
    rng = random.Random(zlib.crc32(b"g4d/shuffle") ^ seed)
    order = list(range(len(units)))
    rng.shuffle(order)
    return [dict(u, position=units[j]["position"]) for u, j in zip(units, order)]


def afferent_weights(new, existing, record, partners=None):
    """p(existing -> new) per existing unit: CONN_PROB[pop(new)][pop(v)] x kernel x (1 + beta m). W1 as
    registered passes no partners, so the shared-partner term is off until Part B2's record (r2 lows)."""
    return attach_probabilities(existing, [new], record, partners)[:, 0]


def draw_afferents(new, existing, record, k, rng):
    """k afferent unit ids drawn without replacement, proportional to afferent_weights."""
    w = afferent_weights(new, existing, record)
    if int(np.count_nonzero(w > 0)) < k:
        raise Infeasible(f"{new['unit_id']}: fewer than {k} positive-probability afferents")
    picks = rng.choice(len(existing), size=k, replace=False, p=w / w.sum())
    return [existing[int(i)]["unit_id"] for i in picks]


def distance_shuffle(afferents, units, seed):
    """Part D's degree- and pathway-preserving distance shuffle (3.3): {post id: [pre ids]} -> the same keys,
    each post unit keeping its in-degree and the multiset of pathway cells of its afferents, partners redrawn
    uniformly (distance ignored) among the units of its map cell with that pathway cell that EXISTED at the post
    unit's admission (`units` is in admission order: planted first, then grown as admitted), without replacement.
    A pathway cell with fewer candidates than it needs is REFUSED (Infeasible)."""
    by_id = {u["unit_id"]: u for u in units}
    order = {u["unit_id"]: i for i, u in enumerate(units)}
    rng = random.Random(zlib.crc32(b"g4d/distance-shuffle") ^ seed)
    out = {}
    for post_id in sorted(afferents):
        post = by_id[post_id]
        need = {}
        for pre_id in afferents[post_id]:
            need.setdefault(pathway_cell(by_id[pre_id], post), []).append(pre_id)
        picks = []
        for cell in sorted(need):
            pool = [
                u["unit_id"]
                for u in units
                if order[u["unit_id"]] < order[post_id]
                and u["position"][:2] == post["position"][:2]
                and pathway_cell(u, post) == cell
            ]
            if len(pool) < len(need[cell]):
                raise Infeasible(f"post {post_id}: pathway cell {cell} has {len(pool)} candidates")
            picks += rng.sample(sorted(pool), len(need[cell]))
        out[post_id] = picks
    return out


def twin_weights(new, existing, record):
    """Part D's layer x sign twin (3.3): p(existing -> new) with the layer target and the target sign removed,
    distance and source sign kept -- the pathway cell's own kernel (as the fitted prior reads it, so a pooled
    record keeps its per-pathway widths) x c(sign of the source), c(s) the mean of CONN_PROB over every target
    population and every source population of sign s (CONN_PROB's even indices are excitatory, the table's
    E/I order; pinned by a test). Drawn with the same k, so degree is matched."""
    rec = _check(record)
    c = {
        s: float(
            np.mean(
                [CONN_PROB[t][p] for t in range(8) for p in range(8) if (p % 2 == 0) == (s > 0)]
            )
        )
        for s in (1, -1)
    }
    ua, ud, ux, uy, _ = new["position"]
    if is_lateral(rec):
        check_lateral_density([*existing, new], rec)
    out = np.zeros(len(existing))
    for j, v in enumerate(existing):
        va, vd, vx, vy, _ = v["position"]
        if (ua, ud) == (va, vd):
            shape = kernel_shape(rec, pathway_cell(v, new))
            out[j] = c[1 if v["sign"] > 0 else -1] * shape(np.hypot(ux - vx, uy - vy))
    return out


def reach_u(units, witness, record, *, seed, k=K_AFFERENTS, budget=BUDGET, batch=BATCH):
    """U_reach: grown units (placed at the site by place_labeled at the record's density, admitted one at a
    time) until the union of their planted afferents holds every witness; censored at budget + batch."""
    grown = place_labeled(
        budget,
        unit_ids=list(range(len(units), len(units) + budget)),
        region="cortex",
        site=SITE,
        problem_id=PROBLEM,
        batch_id=2,
        seed=seed ^ zlib.crc32(b"g4d/grown"),
        centre_um=CENTRE_UM,
        density_per_mm2=density(record),
        roles=("E",) * budget,
    )
    rng = np.random.default_rng(seed)
    planted = {u["unit_id"] for u in units}
    require_admissible(grown, resolve_problem=_is_problem, known_unit=planted.__contains__)
    pool, reached, need = list(units), set(), set(witness)
    for t, g in enumerate(grown):
        reached |= planted & set(draw_afferents(g, pool, record, k, rng))
        if need <= reached:
            return {"u": t + 1, "censored": False}
        pool.append(g)
    return {"u": budget + batch, "censored": True}


def positive_control(record, seeds, *, go=False, inside=0, k=K_AFFERENTS, budget=BUDGET):
    """Per seed, U_reach of CORRECT and POS-SHUFFLED on the same world and growth seed; d = U(shuffled) -
    U(correct); SEPARATES iff contrast(...) is MET at S = 8, else REFUSED (insensitive instrument)."""
    seeds = tuple(seeds)
    if len(seeds) != PAIRS:
        raise SeedRefused(f"a reading needs exactly {PAIRS} paired seeds, got {len(seeds)}")
    if not go and any(s in REGISTERED for s in seeds):
        raise SeedRefused("registered seeds 10400-10499 need the written go")
    rows = []
    for s in seeds:
        w = planted_world(record, seed=s, inside=inside)
        c = reach_u(w["units"], w["witness"], record, seed=s, k=k, budget=budget)
        p = reach_u(
            shuffle_positions(w["units"], s), w["witness"], record, seed=s, k=k, budget=budget
        )
        rows.append({"seed": s, "correct": c, "shuffled": p})
    v = contrast("POS-SHUFFLED - CORRECT", [r["shuffled"]["u"] - r["correct"]["u"] for r in rows])
    return {"rows": rows, "contrast": v, "reading": SEPARATES if v.met else REFUSED}


# ---- PC-R (r5): the port control for what a W1 run hands the learner -------------------------------------
PC_R_CELLS = ("WITNESS+D", "MASKED+D", "INCAPABLE+D")
PC_R_REDS = ("MASKED+D", "INCAPABLE+D")  # must stay unsolved; MASKED+D IS the decoys-only red (r7)
DECOY_STREAM = 8  # r6: decoy draws read per needed decoy (about 30 % are expressible on c1d)
PC_R_D = 104  # r5: the median reached-decoy count at k = 4 on the dev diagnostic, rounded up to a multiple of k


def pc_r_units(arm, cell, d=PC_R_D):
    """The planted units one PC-R cell installs: C16's WITNESS / MASKED / INCAPABLE pair on problem B (ids 0, 1)
    plus the first d of G2's decoys at the arm's seed that C16's c16_embed can express (ids 2..d+1). r6: about 70 % of random threshold units have no first-crossing form on the taught texts, so the decoy
    stream is read in order and an inexpressible decoy is SKIPPED (label-free: expressibility reads which taught
    texts fire, never a label); fewer than d expressible in DECOY_STREAM draws refuses the cell."""
    from snn_data_lake.instruments import growth_campaign as gc

    if cell not in PC_R_CELLS:
        raise ValueError(f"unknown PC-R cell {cell!r}")
    pair = gc.c16_units(arm, cell.split("+")[0], PROBLEM)
    if d == 0:
        return tuple(pair)
    return tuple(pair) + random_expressible(arm, d, first_id=2)


def random_expressible(arm, d, *, first_id):
    """The first d of G2's decoys at the arm's seed that c16_embed can express on the arm's own problem, ids
    first_id..first_id+d-1 (r6: an inexpressible decoy is skipped, label-free); fewer than d in DECOY_STREAM * d
    draws -> C16Refused."""
    from snn_data_lake.instruments import delayed_cue as dc
    from snn_data_lake.instruments import growth_campaign as gc

    kept = []
    for u in dc.decoy_units(sorted(set(arm.texts)), DECOY_STREAM * d, arm.seed):
        try:
            kept.append(gc.c16_embed(arm, first_id + len(kept), u.w, u.fires))
        except gc.C16Refused:
            continue
        if len(kept) == d:
            return tuple(kept)
    raise gc.C16Refused(
        f"only {len(kept)} of {DECOY_STREAM * d} decoys are expressible, {d} needed"
    )


CHECK_II_SEEDS = tuple(
    range(10516, 10524)
)  # r7/r8 pre-check (ii): exposed dev seeds, MASKED+D only
G4_BLOCK = (10400, 10600)


def pc_r_cell(seed, cell, *, d=PC_R_D):
    """One PC-R run, as C16's c16_cell: the canonical incumbent with its plasticity stack OFF (the condition the
    C16 verdict is bound to) reads the cell's planted units through the port (thresholds set by c16_embed from
    taught texts only) and is taught one attempt of G3's E; future read only after a validation solve. Seeds:
    G3's C16 fixture seeds 9900-9907 (PC-R, read-only), or CHECK_II_SEEDS for pre-check (ii), MASKED+D only."""
    from snn_data_lake.instruments import growth_campaign as gc
    from snn_data_lake.readout import taught_problems as tp

    if seed in CHECK_II_SEEDS:
        if cell != "MASKED+D":
            raise SeedRefused("pre-check (ii) seeds read the decoys-only cell MASKED+D only")
        block = G4_BLOCK
    elif seed in gc.C16_SEEDS:
        block = gc.BLOCK
    else:
        raise SeedRefused(
            f"PC-R runs on {gc.C16_SEEDS[0]}-{gc.C16_SEEDS[-1]} or pre-check (ii) seeds only"
        )
    learner = tp.canonical_incumbent(seed)
    learner.stack = None
    arm = gc.ArmLearner(learner, tp.PROBLEMS[PROBLEM], seed, allowed_block=block)
    row = {"problem": PROBLEM, "seed": seed, "cell": cell, "d": d}
    try:
        units = pc_r_units(arm, cell, d)
    except gc.C16Refused as refused:
        return {**row, "state": "REFUSED", "why": str(refused)}
    arm._install(units)
    solved = arm.attempt(gc.EPOCHS)
    return {
        **row,
        "state": "SOLVED" if solved else "UNSOLVED",
        "epochs": arm.attempts[-1]["epochs"],
        "future_solved": solved and arm.future_solved(),
    }


def pc_r_verdict(rows):
    """PASS iff WITNESS+D solves validation and future on every C16 seed and every red cell is UNSOLVED on every
    seed; REFUSED iff any cell was refused; INCOMPLETE on a missing cell; else FAIL (-> positive control REFUSED)."""
    from snn_data_lake.instruments.growth_campaign import C16_SEEDS

    got = {(r["seed"], r["cell"]): r for r in rows}
    need = [(s, c) for s in C16_SEEDS for c in ("WITNESS+D", *PC_R_REDS)]
    if any(k not in got for k in need):
        return "INCOMPLETE"
    if any(got[k]["state"] == "REFUSED" for k in need):
        return "REFUSED"
    ok = all(
        got[s, "WITNESS+D"]["state"] == "SOLVED" and got[s, "WITNESS+D"]["future_solved"]
        for s in C16_SEEDS
    )
    ok = ok and all(got[s, c]["state"] == "UNSOLVED" for s in C16_SEEDS for c in PC_R_REDS)
    return "PASS" if ok else "FAIL"


SWEEP_D = (0, 8, 26, 52)  # dated line after PC-R FAIL, item 2
SWEEP_SEEDS = {
    0: tuple(range(10524, 10532)),
    8: tuple(range(10556, 10564)),
    26: tuple(range(10564, 10572)),
    52: tuple(range(10572, 10580)),
}
SWEEP_EPOCHS = 400


def sweep_cell(seed, d, *, epochs=SWEEP_EPOCHS):
    """One dilution-sweep cell (dated line, item 2): WITNESS+D on PROBLEM, the canonical incumbent with the stack
    off, taught one schedule epoch at a time like ArmLearner.attempt, with the validation items-right logged at
    every epoch end; stops at the first stable solve. Seeds: SWEEP_SEEDS[d] only."""
    from snn_data_lake.instruments import growth_campaign as gc
    from snn_data_lake.readout import taught_problems as tp

    if seed not in SWEEP_SEEDS.get(d, ()):
        raise SeedRefused(f"sweep seed {seed} is not a board-claimed seed for D = {d}")
    learner = tp.canonical_incumbent(seed)
    learner.stack = None
    arm = gc.ArmLearner(learner, tp.PROBLEMS[PROBLEM], seed, allowed_block=G4_BLOCK)
    row = {"problem": PROBLEM, "seed": seed, "d": d}
    try:
        arm._install(pc_r_units(arm, "WITNESS+D", d))
    except gc.C16Refused as refused:
        return {**row, "state": "REFUSED", "why": str(refused)}
    items, solved = [], []
    for _ in range(epochs):
        for episode in next(arm._schedule):
            arm.reader.teach(episode, episode[-1].label)
        reads = tp.read_split(arm.problem, seed, "validation", arm.reader.route)
        items.append(sum(a == lab for a, lab in reads))
        solved.append(tp.solved(arm.problem, seed, "validation", reads))
        if tp.solves_stably(solved):
            break
    ok = tp.solves_stably(solved)
    return {
        **row,
        "state": "SOLVED" if ok else "UNSOLVED",
        "epochs": len(items),
        "items_right": items,
        "n_items": len(reads),
    }


def still_rising(items, window=50):
    """Horizon rule (item 4): mean items-right over the last `window` epochs exceeds the previous `window` by >= 1."""
    if len(items) < 2 * window:
        return False
    last, prev = items[-window:], items[-2 * window : -window]
    return sum(last) / window - sum(prev) / window >= 1.0


def sweep_reading(rows):
    """{"precondition": D = 0 solves >= 7 of 8, "floor": largest D with >= 7 of 8 solved (None when the
    precondition fails), "rising": [D whose cell missed 7 of 8 with a still-rising unsolved seed]}."""
    by_d = {d: [r for r in rows if r["d"] == d] for d in SWEEP_D}
    ok = {d: sum(r["state"] == "SOLVED" for r in by_d[d]) >= 7 for d in SWEEP_D}
    pre = ok[0] and len(by_d[0]) == 8
    floor = max((d for d in SWEEP_D if ok[d] and len(by_d[d]) == 8), default=None) if pre else None
    rising = [
        d
        for d in SWEEP_D
        if not ok[d]
        and any(r["state"] == "UNSOLVED" and still_rising(r["items_right"]) for r in by_d[d])
    ]
    return {"precondition": pre, "floor": floor, "rising": rising}


# ---- Selection measurement (selective-readout note, step 2; rule in docs/handoff/g4-selective-readout-DRAFT-1205.md)
SEL_D = (26, 52, 104)
SEL_SEEDS = {
    26: tuple(range(10446, 10454)),
    52: tuple(range(10454, 10462)),
    104: tuple(range(10462, 10470)),
}
SEL_LOOP_SEEDS = {  # loop-produced candidates: P0, L, LS (own claim); SEL_SEEDS runs P0, R, RS
    26: tuple(range(10470, 10478)),
    52: tuple(range(10478, 10486)),
    104: tuple(range(10486, 10494)),
}
SEL_M = 9  # G3's batch: the loop admits 9 per batch
SEL_CELLS = ("P0", "R", "RS", "L", "LS")


def loop_candidates(arm, d):
    """d candidates the loop itself produces: G3's targeted_source with k = 1 (each trace-trained against the
    learner's CURRENT residual, nothing selected), drawn on the bare learner before any planted unit is
    installed; renumbered to ids 2..d+1 beside the witnesses."""
    from dataclasses import replace

    from snn_data_lake.instruments import growth_campaign as gc

    units, _ = gc.targeted_source(arm, k=1)(d)
    return tuple(replace(u, unit_id=2 + i) for i, u in enumerate(units))


def select_top(arm, units, m=SEL_M):
    """The loop's own selection rule applied to a candidate set: each unit's Eq. 6 contribution on the
    validation presentations against the learner's current residual (targeted_source's score); the m best
    kept, ties to the lowest unit_id."""
    from snn_data_lake.growth.candidate_lifecycle import contribution
    from snn_data_lake.growth.grown_code import segment_psp

    val = arm.validation_rows()
    residual = [[y - p for y, p in zip(row[1], row[2], strict=True)] for row in val]
    tau = arm.learner.tau
    scored = sorted(
        units,
        key=lambda u: (
            -contribution([segment_psp((u,), r[0], tau, arm.t_post_g)[0] for r in val], residual),
            u.unit_id,
        ),
    )
    return tuple(scored[:m]), [u.unit_id for u in scored]


def selection_cell(seed, d, cell, *, epochs=SWEEP_EPOCHS):
    """One cell of the selection measurement on PROBLEM, the canonical incumbent with the stack off:
    P0 witnesses alone; R witnesses + d random expressible decoys; RS = R's set after select_top; L witnesses
    + d loop-produced candidates; LS = L's set after select_top. One attempt of `epochs`."""
    from snn_data_lake.instruments import growth_campaign as gc
    from snn_data_lake.readout import taught_problems as tp

    block = SEL_LOOP_SEEDS if cell[0] == "L" else SEL_SEEDS
    if cell == "P0":
        block = SEL_LOOP_SEEDS if seed in SEL_LOOP_SEEDS.get(d, ()) else SEL_SEEDS
    if cell not in SEL_CELLS or seed not in block.get(d, ()):
        raise SeedRefused(f"selection cell ({seed}, {d}, {cell!r}) is not board-claimed")
    learner = tp.canonical_incumbent(seed)
    learner.stack = None
    arm = gc.ArmLearner(learner, tp.PROBLEMS[PROBLEM], seed, allowed_block=G4_BLOCK)
    row = {"problem": PROBLEM, "seed": seed, "d": d, "cell": cell}
    try:
        if cell[0] == "L":
            units = gc.c16_units(arm, "WITNESS", PROBLEM) + loop_candidates(arm, d)
        else:
            units = pc_r_units(arm, "WITNESS+D", 0 if cell == "P0" else d)
    except gc.C16Refused as refused:
        return {**row, "state": "REFUSED", "why": str(refused)}
    if cell.endswith("S"):
        units, order = select_top(arm, units)
        row["witness_ranks"] = [order.index(0), order.index(1)]
    arm._install(units)
    solved = arm.attempt(epochs)
    return {
        **row,
        "state": "SOLVED" if solved else "UNSOLVED",
        "epochs": arm.attempts[-1]["epochs"],
    }


# ---- the selection contest (selective-readout note docs/handoff/g4-selective-readout-DRAFT-1205.md sections 7-8;
# A+B DECIDED 10:29Z, section 8 CONFIRMED 10:34Z). Nothing runs until CONTEST_BOARD_LINE names the board claim.
CONTEST_D = (26, 52, 104)
CONTEST_SEEDS = {
    "c1d": {
        26: tuple(range(10704, 10720)),
        52: tuple(range(10720, 10736)),
        104: tuple(range(10736, 10752)),
    },
    "i.S0C1": {
        26: tuple(range(10752, 10768)),
        52: tuple(range(10768, 10784)),
        104: tuple(range(10784, 10800)),
    },
}
CONTEST_BLOCK = (10704, 10800)
CONTEST_BOARD_LINE = (
    66  # SEEDS.md line 66 (2026-12-05 10:36Z, board sha 7bc85bae); Luan's go 17:19Z
)
CONTEST_CELLS = {"c1d": ("P0", "INC", "O1", "CEIL", "FORCED"), "i.S0C1": ("N0", "INC", "O1", "ALL")}
CEIL_D = 7  # CEIL: the witnesses + seven random units, nine in all, no selection
O1_E_RES = 40  # 8.2: epochs the detached copy is taught per pick (stable-10 early end)
O1_MARGIN = 0.0  # 8.3: stop when no remaining candidate has a strictly positive contribution
CONTEST_ALPHA = 0.05
CONTEST_BAR = 14  # of 16, on the future read, at every D (section 7 item 3)
NOT_INFORMATIVE = 2  # 8.1: a D where every S0C1 cell solves <= 2 of 16


def _detached(learner):
    """The reader's detached copy: a deep copy with the event sink removed (8.4 item 3)."""
    import copy

    sink = getattr(learner, "event_sink", None)
    # not None: CPython 3.15's deepcopy reads a None memo value as a miss and copies the sink
    probe = copy.deepcopy(learner, {} if sink is None else {id(sink): object()})
    probe.event_sink = (
        None  # 3.14's deepcopy returns atomic callables (plain functions) before the memo
    )
    return probe


def _residual(arm):
    return [[y - p for y, p in zip(row[1], row[2], strict=True)] for row in arm.validation_rows()]


def _features(arm, units):
    from snn_data_lake.growth.grown_code import segment_psp

    val, tau = arm.validation_rows(), arm.learner.tau
    return {
        u.unit_id: tuple(segment_psp((u,), r[0], tau, arm.t_post_g)[0] for r in val) for u in units
    }


def _ls_pick(features, ids, residual, m):
    """8.2's diagnostic only: the same greedy order on an unconstrained least-squares residual."""
    r0, kept = np.array(residual), []
    res = r0
    for _ in range(m):
        free = [i for i in ids if i not in kept]
        if not free:
            break
        scores = {i: float(np.abs(np.array(features[i]) @ res).sum()) for i in free}
        best = min(free, key=lambda i: (-scores[i], i))
        if scores[best] <= 0.0:
            break
        kept.append(best)
        f = np.array([features[i] for i in kept]).T
        res = r0 - f @ np.linalg.lstsq(f, r0, rcond=None)[0]
    return kept


def o1_select(arm, units, *, block, m=SEL_M, e_res=O1_E_RES, margin=O1_MARGIN):
    """O1 (note 5 + 8.2/8.3): drop units silent on every validation presentation or whose validation PSP vector
    equals a lower unit_id's; then pick greedily, each next unit the one with the largest Eq. 6 contribution
    against the residual of a DETACHED copy of the learner taught `e_res` epochs (its own stream, stable-10 early
    end) with the units kept so far -- the learner's own reach, never least squares. The live learner and its
    stream are not touched. Returns (kept units, report)."""
    from snn_data_lake.growth.candidate_lifecycle import contribution
    from snn_data_lake.instruments import growth_campaign as gc

    feats = _features(arm, units)
    silent = [u.unit_id for u in units if not any(feats[u.unit_id])]
    seen, duplicate, pool = {}, [], []
    for u in sorted(units, key=lambda u: u.unit_id):
        f = feats[u.unit_id]
        if not any(f):
            continue
        twin = next(
            (g for g in seen if max(abs(a - b) for a, b in zip(f, g, strict=True)) <= 1e-9), None
        )
        if twin is not None:
            duplicate.append(u.unit_id)
            continue
        seen[f] = u.unit_id
        pool.append(u)
    residual0 = residual = _residual(arm)
    kept, picks, presentations = [], [], 0
    stop = "m"
    while len(kept) < m:
        free = [u for u in pool if u not in kept]
        if not free:
            stop = "pool"
            break
        score, best = max(
            ((contribution(feats[u.unit_id], residual), u) for u in free),
            key=lambda t: (t[0], -t[1].unit_id),
        )
        if score <= margin:
            stop = "margin"
            break
        kept.append(best)
        copy_arm = gc.ArmLearner(
            _detached(arm.learner),
            arm.problem,
            arm.seed,
            t_post_g=arm.t_post_g,
            allowed_block=block,
        )
        copy_arm._install(kept)
        stable = copy_arm.attempt(e_res)
        epochs = copy_arm.attempts[-1]["epochs"]
        presentations += epochs * len(copy_arm.texts)
        residual = _residual(copy_arm)
        picks.append(
            {"unit_id": best.unit_id, "score": score, "copy_epochs": epochs, "copy_stable": stable}
        )
    ls = _ls_pick(feats, [u.unit_id for u in pool], residual0, m)
    report = {
        "silent": silent,
        "duplicate": duplicate,
        "picks": picks,
        "stop": stop,
        "o1_teach_presentations": presentations,
        "ls_picks": ls,
        "ls_differs": sorted(ls) != sorted(u.unit_id for u in kept),
    }
    return tuple(kept), report


def forced_in(units, order, m=SEL_M, witnesses=(0, 1)):
    """FORCED (section 7 item 1): the incumbent's top m with both witnesses forced in, each replacing the
    lowest-ranked non-witness pick. Returns (units, displaced unit_ids)."""
    top = list(order[:m])
    displaced = []
    for w in witnesses:
        if w not in top:
            victim = next(i for i in reversed(top) if i not in witnesses)
            top[top.index(victim)] = w
            displaced.append(victim)
    by_id = {u.unit_id: u for u in units}
    return tuple(by_id[i] for i in top), displaced


def contest_cell(problem, seed, d, cell, *, epochs=SWEEP_EPOCHS):
    """One cell of the contest, canonical incumbent with the stack off, one attempt of `epochs`; the bar reads
    the ONE future read (8.4 item 1), the validation read reported beside it."""
    from snn_data_lake.instruments import growth_campaign as gc
    from snn_data_lake.readout import taught_problems as tp

    if CONTEST_BOARD_LINE is None:
        raise SeedRefused("the contest block 10704-10799 has no board line yet")
    if cell not in CONTEST_CELLS.get(problem, ()) or seed not in CONTEST_SEEDS[problem].get(d, ()):
        raise SeedRefused(f"contest cell ({problem}, {seed}, {d}, {cell!r}) is not board-claimed")
    learner = tp.canonical_incumbent(seed)
    learner.stack = None
    arm = gc.ArmLearner(learner, tp.PROBLEMS[problem], seed, allowed_block=CONTEST_BLOCK)
    row = {"problem": problem, "seed": seed, "d": d, "cell": cell}
    try:
        if problem == "c1d":
            pair = gc.c16_units(arm, "WITNESS", "c1d")
            decoys = random_expressible(arm, d, first_id=2)
        else:
            pair, decoys = (), random_expressible(arm, d, first_id=0)
    except gc.C16Refused as refused:
        return {**row, "state": "REFUSED", "why": str(refused)}
    units = pair + decoys
    if cell in ("P0", "N0"):
        units = pair
    elif cell == "CEIL":
        units = pair + decoys[:CEIL_D]
    elif cell in ("INC", "FORCED"):
        top, order = select_top(arm, units)
        if pair:
            row["witness_ranks"] = [order.index(0), order.index(1)]
        if cell == "FORCED":
            top, row["displaced"] = forced_in(units, order)
        units = top
    elif cell == "O1":
        units, report = o1_select(arm, units, block=CONTEST_BLOCK)
        row.update(report)
        row["silent"], row["duplicate"] = len(report["silent"]), len(report["duplicate"])
        if pair:
            row["witnesses_kept"] = sum(u.unit_id in (0, 1) for u in units)
    arm._install(units)
    solved = arm.attempt(epochs)
    return {
        **row,
        "state": "SOLVED" if solved else "UNSOLVED",
        "future": bool(solved and arm.future_solved()),
        "epochs": arm.attempts[-1]["epochs"],
        "size": len(units),
    }


def exact_one_sided(wins, losses):
    """McNemar exact, one-sided: P(X >= wins) for X ~ Bin(wins + losses, 1/2)."""
    from math import comb

    n = wins + losses
    return sum(comb(n, i) for i in range(wins, n + 1)) / 2**n if n else 1.0


def contest_reading(rows):
    """Section 7 items 1-3 and 8.1/8.4 on the future read: per-D counts, O1 vs INC and FORCED vs INC paired
    within each problem (pooled over D), the 14/16 bar, S0C1's NOT INFORMATIVE rule, and the adoption read."""
    by = {}
    for r in rows:
        by.setdefault(r["problem"], {}).setdefault(r["cell"], {})[(r["d"], r["seed"])] = r.get(
            "future", False
        )
    out = {}
    for problem, cells in by.items():
        counts = {
            c: {d: sum(v for (dd, _), v in cells[c].items() if dd == d) for d in CONTEST_D}
            for c in cells
        }

        def paired(a, b, cells=cells):
            keys = cells[a].keys() & cells[b].keys()
            wins = sum(cells[a][k] and not cells[b][k] for k in keys)
            losses = sum(cells[b][k] and not cells[a][k] for k in keys)
            return {"wins": wins, "losses": losses, "p": exact_one_sided(wins, losses)}

        o1 = paired("O1", "INC")
        res = {"counts": counts, "O1_vs_INC": o1}
        if problem == "c1d":
            fi = paired("FORCED", "INC")
            res["FORCED_vs_INC"] = fi
            res["cause"] = "CONFIRMED" if fi["p"] <= CONTEST_ALPHA else "UNCONFIRMED"
            res["pass"] = (
                all(counts["O1"][d] >= CONTEST_BAR for d in CONTEST_D) and o1["p"] <= CONTEST_ALPHA
            )
        else:
            informative = [
                d for d in CONTEST_D if max(counts[c][d] for c in counts) > NOT_INFORMATIVE
            ]
            res["informative_d"] = informative
            res["pass"] = bool(informative) and o1["losses"] <= o1["wins"]
        out[problem] = res
    if "c1d" in out:
        s0 = out.get("i.S0C1", {"pass": False})
        out["adopt_O1"] = out["c1d"]["pass"] and s0["pass"]
    return out


# ---- PL, the pairwise look-ahead pick (docs/handoff/g4-pairwise-lookahead-DRAFT-1205.md, A+B DECIDED 17:52Z) ----
PL_SEEDS = {
    "c1d": {
        26: tuple(range(10800, 10816)),
        52: tuple(range(10816, 10832)),
        104: tuple(range(10832, 10848)),
    },
    "i.S0C1": {
        26: tuple(range(10848, 10864)),
        52: tuple(range(10864, 10880)),
        104: tuple(range(10880, 10896)),
    },
}
PL_BLOCK = (10800, 10896)
PL_BOARD_LINE = 81  # SEEDS.md line 81 (board sha f1bf0119); Luan's "Yes" 2026-12-05 17:57Z
PL_CELLS = {"c1d": ("P0", "INC", "O1", "PL", "CEIL"), "i.S0C1": ("N0", "INC", "PL", "ALL")}
PL_E_STEP = (
    40  # epochs the ONE running copy is taught after each accepted pick (stable-10 early end)
)
PL_STOP = 0.05  # stop when the pick about to be taken gains < 5 % of the starting residual's sum of squares


def cone_gains(feats, signs, residual):
    """Sign-constrained least-squares gains (drop in the residual's sum of squares) of every single unit and every
    pair, per label summed: out weights >= 0 for an E unit, <= 0 for an I unit (PR 43's grown-output bound).
    feats (C, V), signs (C,), residual (V, L). Returns (single (C,), pair (C, C) upper triangle, 0 elsewhere)."""
    g = np.asarray(feats, float) * np.asarray(signs, float)[:, None]  # sign-flipped: weights >= 0
    r = np.asarray(residual, float)
    gram, c = g @ g.T, g @ r  # (C, C), (C, L)
    d = np.diag(gram)
    with np.errstate(divide="ignore", invalid="ignore"):
        one = np.where(d[:, None] > 0, np.maximum(c, 0.0) ** 2 / d[:, None], 0.0)  # (C, L)
    single = one.sum(axis=1)
    n = len(d)
    pair = np.zeros((n, n))
    iu, ju = np.triu_indices(n, 1)
    if len(iu):
        a11, a22, a12 = d[iu, None], d[ju, None], gram[iu, ju][:, None]
        c1, c2 = c[iu], c[ju]
        det = a11 * a22 - a12 * a12
        with np.errstate(divide="ignore", invalid="ignore"):
            wa = (a22 * c1 - a12 * c2) / det
            wb = (a11 * c2 - a12 * c1) / det
            joint = wa * c1 + wb * c2
        ok = (det > 1e-12) & (wa >= 0) & (wb >= 0)
        best = np.maximum(one[iu], one[ju])  # a boundary of the cone: one unit alone (or neither)
        pair[iu, ju] = np.where(ok, np.maximum(joint, best), best).sum(axis=1)
    return single, pair


def _pick_step(ids, feats, signs, residual, room):
    """One PL step on candidates `ids`: the best single, or the best pair when its gain per unit beats it and it
    fits in `room`. Returns (picked ids tuple, total gain, best pair (i, j, gain))."""
    single, pair = cone_gains([feats[i] for i in ids], [signs[i] for i in ids], residual)
    si = min(range(len(ids)), key=lambda k: (-single[k], ids[k]))
    best_pair = None
    if len(ids) > 1:
        flat = [(pair[a, b], a, b) for a in range(len(ids)) for b in range(a + 1, len(ids))]
        g2, a, b = min(flat, key=lambda t: (-t[0], ids[t[1]], ids[t[2]]))
        best_pair = (ids[a], ids[b], float(g2))
    if best_pair and room >= 2 and best_pair[2] / 2 > single[si]:
        return (best_pair[0], best_pair[1]), best_pair[2], best_pair
    return (ids[si],), float(single[si]), best_pair


def _rss(residual):
    return float(np.square(np.asarray(residual, float)).sum())


def _all_right(arm):
    reads = tp_read_split(arm, "validation")
    return all(a == b for a, b in reads)


def tp_read_split(arm, split):
    episodes = arm.problem.episodes(arm.seed, split)
    return [(arm.reader.route(e), e[-1].label) for e in episodes]


def _cone_fit_residual(ids, feats, signs, residual):
    """The residual after a sign-constrained fit of `ids` (null picks only: they have no learner to teach)."""
    g = np.array([feats[i] for i in ids], float) * np.array([signs[i] for i in ids], float)[:, None]
    r = np.asarray(residual, float).copy()
    for k in range(r.shape[1]):
        from scipy.optimize import nnls

        w, _ = nnls(g.T, r[:, k])
        r[:, k] -= g.T @ w
    return r


def pl_select(arm, units, *, block, m=SEL_M, e_step=PL_E_STEP, stop=PL_STOP, null_seed=0):
    """PL (note sections 2 and 6): after O1's silent/duplicate drops, pick singles or pairs by cone-bounded gain
    against the learner's OWN residual, read from ONE running detached copy taught `e_step` more epochs after each
    accepted pick (own stream); stop when the copy reads every validation presentation right, when the pick about
    to be taken gains < `stop` x the starting residual's sum of squares, or at m. Report-only nulls: per step the
    best pair gain on a row-shuffled residual; per seed the whole pick on a label-permuted residual (cone-fit
    residual updates). The live learner, its stream and its sink are untouched."""
    import random

    from snn_data_lake.instruments import growth_campaign as gc

    feats = _features(arm, units)
    by_id = {u.unit_id: u for u in units}
    signs = {u.unit_id: u.sign for u in units}
    silent = [u.unit_id for u in units if not any(feats[u.unit_id])]
    seen, duplicate, pool = set(), [], []
    for u in sorted(units, key=lambda u: u.unit_id):
        f = feats[u.unit_id]
        if not any(f):
            continue
        if any(max(abs(a - b) for a, b in zip(f, g, strict=True)) <= 1e-9 for g in seen):
            duplicate.append(u.unit_id)
            continue
        seen.add(f)
        pool.append(u.unit_id)
    residual0 = residual = _residual(arm)
    floor = stop * _rss(residual0)
    rng = random.Random(f"pl-null:{arm.seed}:{null_seed}")
    copy_arm = gc.ArmLearner(
        _detached(arm.learner), arm.problem, arm.seed, t_post_g=arm.t_post_g, allowed_block=block
    )
    kept, steps, presentations, reason = [], [], 0, "m"
    while len(kept) < m:
        free = [i for i in pool if i not in kept]
        if not free:
            reason = "pool"
            break
        if kept and _all_right(copy_arm):
            reason = "right"
            break
        picked, gain, best_pair = _pick_step(free, feats, signs, residual, m - len(kept))
        if gain < floor or gain <= 0.0:
            reason = "gain"
            break
        shuffled = [list(row) for row in residual]
        rng.shuffle(shuffled)
        null_pair = _pick_step(free, feats, signs, shuffled, m - len(kept))[2]
        kept += list(picked)
        copy_arm._install(tuple(copy_arm.segment) + tuple(by_id[i] for i in picked))
        stable = copy_arm.attempt(e_step)
        epochs = copy_arm.attempts[-1]["epochs"]
        presentations += epochs * len(copy_arm.texts)
        residual = _residual(copy_arm)
        steps.append(
            {
                "picked": list(picked),
                "gain": gain,
                "witness_pair": sorted(picked) == [0, 1],
                "shuffled_best_pair_gain": None if null_pair is None else null_pair[2],
                "copy_epochs": epochs,
                "copy_stable": stable,
            }
        )
    # per-seed null: the whole pick on a label-permuted residual, cone-fit residual updates, no learner
    val = arm.validation_rows()
    ys = [row[1] for row in val]
    rng.shuffle(ys)
    res = [
        [y - p for y, p in zip(yy, row[2], strict=True)] for yy, row in zip(ys, val, strict=True)
    ]
    null_kept, null_pairs, null_floor = [], [], stop * _rss(res)
    while len(null_kept) < m:
        free = [i for i in pool if i not in null_kept]
        if not free:
            break
        picked, gain, _ = _pick_step(free, feats, signs, res, m - len(null_kept))
        if gain < null_floor or gain <= 0.0:
            break
        if len(picked) == 2:
            null_pairs.append(gain)
        null_kept += list(picked)
        res = _cone_fit_residual(
            null_kept,
            feats,
            signs,
            [
                [y - p for y, p in zip(yy, row[2], strict=True)]
                for yy, row in zip(ys, val, strict=True)
            ],
        )
    kept_units = tuple(by_id[i] for i in kept)
    report = {
        "silent": len(silent),
        "duplicate": len(duplicate),
        "steps": steps,
        "stop": reason,
        "pl_teach_presentations": presentations,
        "kept_e": sum(u.sign > 0 for u in kept_units),
        "kept_i": sum(u.sign < 0 for u in kept_units),
        "null_label_pairs": len(null_pairs),
        "null_label_pair_gains": null_pairs,
        "pair_search": len(pool) * (len(pool) - 1) // 2,
    }
    return kept_units, report


def pl_cell(problem, seed, d, cell, *, epochs=SWEEP_EPOCHS):
    """One cell of the PL contest (note section 3 + 6), canonical incumbent stack off, one attempt of `epochs`;
    bars on the ONE future read; every cell's total presentations reported (6 item 1)."""
    from snn_data_lake.instruments import growth_campaign as gc
    from snn_data_lake.readout import taught_problems as tp

    if PL_BOARD_LINE is None:
        raise SeedRefused("the PL block 10800-10895 has no board line yet")
    if cell not in PL_CELLS.get(problem, ()) or seed not in PL_SEEDS[problem].get(d, ()):
        raise SeedRefused(f"PL cell ({problem}, {seed}, {d}, {cell!r}) is not board-claimed")
    learner = tp.canonical_incumbent(seed)
    learner.stack = None
    arm = gc.ArmLearner(learner, tp.PROBLEMS[problem], seed, allowed_block=PL_BLOCK)
    row = {"problem": problem, "seed": seed, "d": d, "cell": cell}
    try:
        if problem == "c1d":
            pair = gc.c16_units(arm, "WITNESS", "c1d")
            decoys = random_expressible(arm, d, first_id=2)
        else:
            pair, decoys = (), random_expressible(arm, d, first_id=0)
    except gc.C16Refused as refused:
        return {**row, "state": "REFUSED", "why": str(refused)}
    units, extra = pair + decoys, 0
    if cell in ("P0", "N0"):
        units = pair
    elif cell == "CEIL":
        units = pair + decoys[:CEIL_D]
    elif cell == "INC":
        units, order = select_top(arm, units)
        if pair:
            row["witness_ranks"] = [order.index(0), order.index(1)]
    elif cell == "O1":
        units, report = o1_select(arm, units, block=PL_BLOCK)
        extra = report["o1_teach_presentations"]
        row["witnesses_kept"] = sum(u.unit_id in (0, 1) for u in units)
    elif cell == "PL":
        units, report = pl_select(arm, units, block=PL_BLOCK)
        row.update(report)
        extra = report["pl_teach_presentations"]
        if pair:
            row["witnesses_kept"] = sum(u.unit_id in (0, 1) for u in units)
    arm._install(units)
    solved = arm.attempt(epochs)
    taught = arm.attempts[-1]["epochs"]
    return {
        **row,
        "state": "SOLVED" if solved else "UNSOLVED",
        "future": bool(solved and arm.future_solved()),
        "epochs": taught,
        "size": len(units),
        "presentations": taught * len(arm.texts) + extra,
    }


def pl_reading(rows):
    """Note section 6 items 2-3 on the future read: CEIL as positive control (a D under 14 is not informative;
    fewer than two informative -> UNREAD); PASS / IMPROVES, BELOW THE BAR / FAIL; PL vs O1 reported; S0C1 'no loss'
    with its NOT INFORMATIVE rule. A PASS reads 'candidate' only."""
    by = {}
    for r in rows:
        by.setdefault(r["problem"], {}).setdefault(r["cell"], {})[(r["d"], r["seed"])] = r.get(
            "future", False
        )

    def paired(cells, a, b, ds=CONTEST_D):
        keys = {k for k in cells[a].keys() & cells[b].keys() if k[0] in ds}
        wins = sum(cells[a][k] and not cells[b][k] for k in keys)
        losses = sum(cells[b][k] and not cells[a][k] for k in keys)
        return {"wins": wins, "losses": losses, "p": exact_one_sided(wins, losses)}

    out = {}
    for problem, cells in by.items():
        counts = {
            c: {d: sum(v for (dd, _), v in cells[c].items() if dd == d) for d in CONTEST_D}
            for c in cells
        }
        res = {"counts": counts, "PL_vs_INC": paired(cells, "PL", "INC")}
        if problem == "c1d":
            informative = [d for d in CONTEST_D if counts["CEIL"][d] >= CONTEST_BAR]
            res["informative_d"] = informative
            # 3d8900ca line (2): the paired tests pool the informative sizes only
            res["PL_vs_INC"] = paired(cells, "PL", "INC", informative)
            res["PL_vs_O1"] = paired(cells, "PL", "O1", informative)
            beats = res["PL_vs_INC"]["p"] <= CONTEST_ALPHA
            if len(informative) < 2:
                res["outcome"] = "UNREAD"
            elif beats and all(counts["PL"][d] >= CONTEST_BAR for d in informative):
                res["outcome"] = "PASS"
            elif beats:
                res["outcome"] = "IMPROVES, BELOW THE BAR"
            elif all(counts["PL"][d] >= CONTEST_BAR for d in informative):
                res["outcome"] = (
                    "AT THE BAR, NOT BEATING INC"  # 3d8900ca line (1): not a pass, not adopted
                )
            else:
                res["outcome"] = "FAIL"
        else:
            informative = [
                d for d in CONTEST_D if max(counts[c][d] for c in counts) > NOT_INFORMATIVE
            ]
            res["informative_d"] = informative
            res["no_loss"] = (
                bool(informative) and res["PL_vs_INC"]["losses"] <= res["PL_vs_INC"]["wins"]
            )
        out[problem] = res
    if "c1d" in out:
        out["candidate"] = out["c1d"]["outcome"] == "PASS" and out.get("i.S0C1", {}).get(
            "no_loss", False
        )
    return out


def check_ii(rows):
    """Pre-check (ii), r8: decoys-only (MASKED+D) must solve on 0 of the 8 dev seeds; any solve -> the design
    switches to certified-incapable filler before PC-R. Returns "CLEAR", "SWITCH" or "INCOMPLETE"."""
    got = {r["seed"]: r for r in rows if r["cell"] == "MASKED+D"}
    if set(got) != set(CHECK_II_SEEDS) or any(r["state"] == "REFUSED" for r in got.values()):
        return "INCOMPLETE"
    return "SWITCH" if any(r["state"] == "SOLVED" for r in got.values()) else "CLEAR"


def main():
    """Self-check on a synthetic Part B-shaped record and dev seeds: a narrow kernel separates, a flat one
    reads REFUSED, a registered seed is refused."""
    rec = {"source": "part_b", "frame": "tangential", "a": 1.0, "sigma_um": 30.0, "c": 0.0,
           "lambda_um": 100.0, "density_per_mm2": {"pooled": 2.7e4}}  # fmt: skip
    dev = DEV_SEEDS[:PAIRS]
    narrow = positive_control(rec, dev)
    assert narrow["reading"] == SEPARATES, narrow["contrast"]
    flat = positive_control(dict(rec, a=0.0, c=1.0, lambda_um=1e9), dev)  # same sheet, flat kernel
    assert flat["reading"] == REFUSED, flat["contrast"]
    try:
        positive_control(rec, POSITIVE_CONTROL_SEEDS)
        raise AssertionError("a registered seed ran without the written go")
    except SeedRefused:
        pass
    print(
        f"g4_part_d self-check OK: narrow kernel SEPARATES (t {narrow['contrast'].t:.2f}), flat kernel "
        f"REFUSED (t {flat['contrast'].t:.2f}), registered seeds refused. Synthetic record, dev seeds."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
