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
from snn_data_lake.growth.grown_code import GrownUnit
from snn_data_lake.growth.placement import place_labeled
from snn_data_lake.infra.paired_statistic import contrast
from snn_data_lake.instruments.g4_part_d import (
    BATCH,
    CENTRE_UM,
    DECOY_STREAM,
    G4_BLOCK,
    PAIRS,
    PROBLEM,
    REFUSED,
    REGISTERED,
    SEPARATES,
    SITE,
    SeedRefused,
    _is_problem,
    density,
    planted_world,
    shuffle_positions,
)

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

    def __init__(self, arm, pair):
        from snn_data_lake.instruments import delayed_cue as dc
        from snn_data_lake.instruments import growth_campaign as gc

        self.arm, self.gc = arm, gc
        self.units = {u.unit_id: u for u in gc.c16_units(arm, pair, PROBLEM)}
        self._dc, self._read, self._next_id, self._stream = dc, 0, 2, []

    def get(self, uid):
        while uid not in self.units:
            if self._read == len(self._stream):
                # decoy_units is prefix-stable (one seeded stream, unit by unit): a longer draw repeats the
                # shorter one's units first, so the stream grows in chunks and is read in order
                n = max(256, 2 * len(self._stream))
                if n > DECOY_STREAM * 4096:
                    raise self.gc.C16Refused(f"decoy stream exhausted before id {uid}")
                self._stream = self._dc.decoy_units(sorted(set(self.arm.texts)), n, self.arm.seed)
            u = self._stream[self._read]
            self._read += 1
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


def run_cell(seed, cell, record, *, k=K, budget=BUDGET, epochs=EPOCHS, go=False, log=None):
    """One PC-X cell on one seed (see the module doc). Returns a JSON-ready row. `log(t, row)` is called
    after each admission (progress only)."""
    from snn_data_lake.instruments import growth_campaign as gc
    from snn_data_lake.instruments.g4_part_d import draw_afferents
    from snn_data_lake.readout import taught_problems as tp

    check_seed(seed, go)
    if cell not in CELLS:
        raise ValueError(f"unknown PC-X cell {cell!r}")
    if LINK_RULE not in ("frozen", "fit", "keep", "keep1"):
        raise ValueError(f"unknown link rule {LINK_RULE!r}")
    learner = tp.canonical_incumbent(seed)
    learner.stack = None
    arm = gc.ArmLearner(learner, tp.PROBLEMS[PROBLEM], seed, allowed_block=G4_BLOCK)
    world = planted_world(record, seed=seed)
    labels = world["units"]
    if cell in ("POS-SHUFFLED", "INCAPABLE-SHUFFLED"):
        labels = shuffle_positions(labels, seed)
    first = len(labels)
    grown_labels = place_labeled(
        budget,
        unit_ids=list(range(first, first + budget)),
        region="cortex",
        site=SITE,
        problem_id=PROBLEM,
        batch_id=2,
        seed=seed ^ zlib.crc32(b"g4d/grown"),
        centre_um=CENTRE_UM,
        density_per_mm2=density(record),
        roles=("E",) * budget,
    )
    planted_ids = {lab["unit_id"] for lab in labels}
    require_admissible(  # G7 admission, as g4_part_d.reach_u gates the same draw
        grown_labels, resolve_problem=_is_problem, known_unit=planted_ids.__contains__
    )
    sources = Sources(arm, "INCAPABLE" if cell.startswith("INCAPABLE") else "WITNESS")
    if world["witness"] != (0, 1) or set(sources.units) != {0, 1}:  # PORT forces ids 0 and 1
        raise ValueError("the witness pair must be unit ids 0 and 1")
    by_label = {lab["unit_id"]: lab for lab in labels}
    rng = np.random.default_rng(seed)
    pool, planted, grown = list(labels), {}, []
    row = {
        "seed": seed,
        "cell": cell,
        "k": k,
        "budget": budget,
        "n_sheet": first,
        "link_rule": LINK_RULE,
    }
    drawn_witness, kept_witness, stats = [], [], {"tied": 0}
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
        solved = arm.attempt(epochs)
        if log is not None:
            log(t, {"seed": seed, "cell": cell, "t": t + 1, "solved": solved, "u_reach": reach})
        if solved:
            return done(u=t + 1, censored=False, future_solved=arm.future_solved(), state="SOLVED")
    return done(u=budget + BATCH, censored=True, state="CENSORED")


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


def main(argv=None):
    """Self-check: the planted record's refusals and the delay rule on its numbers (no learner run)."""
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
