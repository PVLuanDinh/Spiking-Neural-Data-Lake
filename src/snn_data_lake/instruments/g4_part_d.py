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
    rho, sigma = density(record), float(_check(record)["sigma_um"])
    for n in SHEET_SIZES:
        if 2000.0 * math.sqrt(n / (rho * math.pi)) >= 6.0 * sigma:
            return n
    raise Infeasible(f"no sheet of {SHEET_SIZES} units covers 6 x {sigma} um at {rho}/mm^2")


def planted_world(record, *, seed, inside=0):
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
    common = dict(
        region="cortex", site=SITE, problem_id=PROBLEM, centre_um=CENTRE_UM, density_per_mm2=rho
    )
    cluster = place_labeled(
        n_in, unit_ids=ids_in, batch_id=0, seed=seed, roles=("E",) * n_in, **common
    )
    sheet = place_labeled(
        n - n_in,
        unit_ids=list(range(n_in, n)),
        batch_id=1,
        seed=seed ^ zlib.crc32(b"g4d/sheet"),
        roles=("E",) * (n - n_in),
        **common,
    )
    lw = witness_layer()
    lo, hi = DEPTH_BANDS[lw]
    for u in cluster[:2]:
        u["layer"] = lw
        u["position"] = (*u["position"][:4], (lo + hi) / 2.0)
    units = cluster + sheet
    require_admissible(
        units, resolve_problem=_is_problem, known_unit=lambda uid: False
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
    uniformly (distance ignored) among the units of its map cell with that pathway cell, without replacement.
    A pathway cell with fewer candidates than it needs is REFUSED (Infeasible)."""
    by_id = {u["unit_id"]: u for u in units}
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
                if u["unit_id"] != post_id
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
    distance and source sign kept -- kernel x c(sign of the source), c(s) the mean of CONN_PROB over every
    target population and every source population of sign s. Drawn with the same k, so degree is matched."""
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
    out = np.zeros(len(existing))
    for j, v in enumerate(existing):
        va, vd, vx, vy, _ = v["position"]
        if (ua, ud) == (va, vd):
            out[j] = c[1 if v["sign"] > 0 else -1] * kernel_shape(rec)(np.hypot(ux - vx, uy - vy))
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
