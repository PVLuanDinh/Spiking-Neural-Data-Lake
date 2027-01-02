"""Grown cascade: a grown unit's drive includes EARLIER grown units' spikes (option A, reviewers C+D, 2026-12-05).

Decision record: specs/022-unified-brain-arc/evidence/GROWN-CASCADE-DESIGN-1205.md section 7. A unit's links
(`GrownUnit.pre`, a tuple of `Link`) are written once in its admit / birth row and never rewritten: no link
learning, no planted sources, no op that removes a link (P4b). Links run between nodes (a unit, or a whole
column) and are acyclic because a source must already be admitted, active and kept.

- `Link` -- field names shared with the return port (source, sign, weight, delay) plus the delay rule's receipt;
- `delay_of(distance_um, um_per_step)` -- THE delay rule: floor(distance / um_per_step), never hand-set;
- `links_of(unit)` -- the one accessor the evaluator reads links through;
- `check_links(unit, by_id)` -- admission and restore: known, active, unique sources; sign rule; delay rule;
  stored depth == recomputed; the deepest chain lands inside the window (depth <= window - 1 at delay 0);
- `check_kept(units, kept)` -- admission only: every source was KEPT by its sleep review;
- `reader_counts` / `check_silence` / `silence_report` -- the ABSOLUTE silencing rule (condition 7);
- `cascade_latencies(units, ranks, tau, requested=, columns=)` -- requested units and their ancestors only,
  level by level by stored depth; a level's afferents are lower levels' spikes, so the evaluation is exact;
- `fit_linked` -- trace_train's rule with link weights fitted beside w_in under the sign rule;
- `draw_sources` -- the seeded once-only draw of a candidate's sources from kept ids;
- `measure_cost` -- red 8.

distinct-from: growth/grown_code.py `column_latencies` -- the incumbent in-column cascade, reused here as the
  evaluator of a column node (never a second column evaluator); `GrownReturnPort` -- per-context plastic
  afferents from named external sources (option C, the losing position), not population links.
"""

import math
import random
import time
from dataclasses import dataclass

from snn_data_lake.growth.grown_code import GrownUnit, MemoryCell, column_latencies, latency
from snn_data_lake.growth.neuron_zoo import MEMORY_KINDS, REMOVED_MEMORY_KINDS

GRADIENT_CLAIM = {
    "fit_linked": (
        "LOCAL",
        "trace_train's rule extended to the links: each input synapse and each link weight is updated from its "
        "OWN PSP eligibility at the candidate's crossing step times ONE broadcast scalar L = sum_c B_c (y_c - p_c), "
        "B fixed at birth and never learned; link weights are projected onto their source's sign. No error crosses "
        "a layer and no forward weight is transported; the sources are frozen and receive nothing.",
    ),
}


@dataclass(frozen=True)
class Link:
    source: int  # an earlier, kept, active grown unit id
    sign: int  # == the source's Dale sign
    weight: float  # fitted at admission on the sign's side, then frozen
    delay: int  # == delay_of(distance_um, um_per_step)
    distance_um: float  # the wiring record the delay is derived from
    um_per_step: float


class SilenceRefused(ValueError):
    """Silencing a unit that an active unit reads (condition 7); carries the reader count."""

    def __init__(self, unit_id, readers):
        self.unit_id, self.readers = unit_id, readers
        super().__init__(
            f"unit {unit_id}: silencing refused, {readers} active reader(s) link to it (retire leaf first)"
        )


def delay_of(distance_um, um_per_step):
    """THE delay rule: integer steps = floor(distance_um / um_per_step); both finite, distance >= 0, step > 0."""
    if not (math.isfinite(distance_um) and distance_um >= 0.0):
        raise ValueError(f"distance_um must be finite and >= 0, got {distance_um!r}")
    if not (math.isfinite(um_per_step) and um_per_step > 0.0):
        raise ValueError(f"um_per_step must be finite and > 0, got {um_per_step!r}")
    return int(math.floor(distance_um / um_per_step))


def links_of(unit):
    return unit.pre


def depth_of(unit, by_id):
    """0 for a unit without links, else 1 + its deepest source's STORED depth."""
    return 1 + max(by_id[lk.source].depth for lk in unit.pre) if unit.pre else 0


def stored_chain(unit):
    """The chain value a unit carries: 1 for a root (no links), else the value stored at its admission."""
    return unit.chain if unit.pre else 1


def chain_of(unit, by_id):
    """Earliest step at which the deepest chain into `unit` can act: roots 1, else max(chain(src) + delay + 1),
    read from each source's STORED chain: O(k) per admission, never a walk over paths (reviewer C, 2026-12-05)."""
    if not unit.pre:
        return 1
    return max(stored_chain(by_id[lk.source]) + lk.delay + 1 for lk in unit.pre)


def check_links(unit, by_id, *, snapshot=False):
    """Refuses (never drops or clips) a link that breaks a decided condition; `by_id` = the admitted segment.
    `snapshot=True` checks a SAVED STATE instead of an admission: a silenced reader may name silenced sources (a
    chain retired leaf first), but an active reader still needs active sources (the silencing rule's invariant)."""
    uid = unit.unit_id
    for name in ("depth", "chain"):
        v = getattr(unit, name)
        if isinstance(v, bool) or not isinstance(v, int):
            raise ValueError(f"unit {uid}: {name} must be an int, got {v!r}")
    if unit.cell in REMOVED_MEMORY_KINDS:
        raise ValueError(
            f"MEMORY_KIND_REMOVED: unit {uid}: the cell {unit.cell!r} was removed on 2027-01-02; "
            "commit f9fccb6de of main still has it"
        )
    if unit.cell:
        # the cell's own constants decide: another threshold, window, depth or chain would say otherwise
        stored = (len(unit.pre), unit.depth, unit.chain, unit.threshold, unit.window)
        if unit.cell not in MEMORY_KINDS or stored != (1, 1, 1, 1.0, 1):
            raise ValueError(
                f"MEMORY_UNIT: unit {uid}: cell {unit.cell!r} is one of {sorted(MEMORY_KINDS)} and stands "
                f"alone, with depth, chain, threshold and window 1, got {stored}"
            )
        return
    seen = set()
    for lk in unit.pre:
        if not isinstance(lk, Link):
            raise ValueError(f"unit {uid}: a link must be a Link, got {lk!r}")
        src = by_id.get(lk.source)
        if src is None:
            raise ValueError(
                f"unit {uid}: link source {lk.source!r} is unknown (not admitted before it)"
            )
        if src.cell:
            raise ValueError(f"MEMORY_UNIT: unit {uid}: no link reads a memory unit ({lk.source})")
        if lk.source >= uid:
            raise ValueError(
                f"unit {uid}: link source {lk.source} is not an earlier unit (acyclic by id)"
            )
        if lk.source in seen:
            raise ValueError(f"unit {uid}: duplicate link source {lk.source}")
        seen.add(lk.source)
        if not src.active and (unit.active or not snapshot):
            raise ValueError(f"unit {uid}: link source {lk.source} is not active")
        if not math.isfinite(lk.weight) or lk.weight == 0.0:
            raise ValueError(
                f"unit {uid}: link weight from {lk.source} is {lk.weight!r} (non-finite or zero: a zero link "
                "reads nothing but would pin its source; drop it before admission)"
            )
        if (
            lk.sign != src.sign
            or (lk.sign > 0 and lk.weight < 0)
            or (lk.sign < 0 and lk.weight > 0)
        ):
            raise ValueError(
                f"unit {uid}: link from {lk.source} breaks the sign rule (sign {lk.sign!r}, weight "
                f"{lk.weight!r}, source sign {src.sign:+d})"
            )
        if isinstance(lk.delay, bool) or lk.delay != delay_of(lk.distance_um, lk.um_per_step):
            raise ValueError(
                f"unit {uid}: link from {lk.source} has delay {lk.delay!r}, not the rule's"
            )
    depth = depth_of(unit, by_id)
    if unit.depth != depth:
        raise ValueError(f"unit {uid}: stored depth {unit.depth} != recomputed {depth}")
    chain = chain_of(unit, by_id) if unit.pre else 0
    if unit.chain != chain:
        raise ValueError(f"unit {uid}: stored chain {unit.chain} != recomputed {chain}")
    if unit.pre and chain > unit.window:
        raise ValueError(
            f"unit {uid}: the deepest chain acts at step {chain}, outside window {unit.window}"
        )


def check_kept(units, kept):
    """Admission only: every link source of every unit is in `kept` (kept by its sleep review)."""
    kept = set(kept)
    for u in units:
        bad = sorted(lk.source for lk in u.pre if lk.source not in kept)
        if bad:
            raise ValueError(f"unit {u.unit_id}: link sources {bad} are not kept by a sleep review")


#: Amendment 2026-12-21 (A+B signed, design 1217 section 18): a static EM connectome measures no conduction, so
#: um_per_step can never come "from the same measurement" as the density. The Dec 5 rule below is amended: the
#: wiring record's um_per_step is either measured, or a CITED ASSUMED value, and its tag says which. check_wiring
#: refuses a linked batch whose um_per_step tag is missing or untagged. The density half of the rule is unchanged.
UM_PER_STEP_TAGS = ("measured: ", "assumed: ")


def check_um_per_step_source(tag):
    """The wiring record's um_per_step tag: "measured: <what>" or "assumed: <citation>", with a non-empty body."""
    if not isinstance(tag, str) or not any(
        tag.startswith(t) and tag[len(t) :].strip() for t in UM_PER_STEP_TAGS
    ):
        raise ValueError(
            f"um_per_step_source must read 'measured: <what>' or 'assumed: <citation>', got {tag!r}"
        )


def wiring_um_per_step(record):
    """(value, tag) read from ONE wiring record, so the two can never come from different records."""
    from snn_data_lake.growth.wiring_prior import _check

    rec = _check(record)
    value, tag = rec.get("um_per_step"), rec.get("um_per_step_source")
    check_um_per_step_source(tag)
    sha = rec.get("edges_sha256")
    if tag.startswith("measured:") and not (sha and sha[:12] in tag):
        raise ValueError(
            f"a 'measured:' um_per_step_source must name its record's edges_sha256: {tag!r}"
        )
    if not isinstance(value, float) or not 0.0 < value < math.inf:
        raise ValueError(f"the wiring record's um_per_step must be a positive float, got {value!r}")
    return value, tag


#: Adding ANY source here is reviewed by both reviewers (and, for a live home, Luan's own yes); it must state its
#: density AND its um_per_step from the same measurement. An ASSUMED density may never enter (A+B, 2026-12-05 23:20Z).
#: Placement sources counted as MEASURED (fail closed: a label or birth row without one of these is refused for a
#: linked unit; reviewer C, 2026-12-05). Empty until G4 Part B records a density; its source is added by amendment.
#: OWED by the commit that adds the FIRST source (reviewer A, 2026-12-23): that same commit must also make the code
#: refuse linked units on the live home, with a red (today only the comment above says so); and it must first recheck
#: that SILENCING_SITES lists every silencing site (reviewer B), because this empty set is then the last block.
MEASURED_PLACEMENT_SOURCES = frozenset()

#: Every site that silences grown units and whether it ENFORCES the absolute rule (condition 7). No linked unit is
#: admitted through the growth loop until every site enforces it (reviewer C, 2026-12-05); each owner flips its row.
#: An owner flipping a row to True MUST land a red for that site in the SAME commit (reviewers C + D, 2026-12-05).
#: Measurement masks follow the signed wording in GROWN-CASCADE-DESIGN-1205.md section 7 (closed subtrees).
SILENCING_SITES = {
    "growth/grown_code.py::apply_unit_row": True,
    # closed sets only, on a copy (reds: test_closed_mask_rule_silence_units_* in test_candidate_lifecycle.py)
    "growth/candidate_lifecycle.py::silence_units": True,
    # every planted unit, through silence_units (red: test_masked_cell_goes_through_the_closed_silencer)
    "instruments/growth_campaign.py::MASKED": True,
    # G9 SC-012b silenced read: `validate_effect` passes the ids through `silence_units` before the append
    # (red: test_an_open_silenced_read_of_linked_units_is_refused_before_the_append in test_g9_arms.py)
    "readout/posed_problem.py::_effect silenced read": True,
    # G6 amendment K: every proposal is projected by `closure`; `_masked` refuses an open mask
    # (reds: test_amendment_k_* in test_joint_mask_search.py)
    "instruments/joint_mask_search.py::_masked": True,
    # G6 harness (PR 24, carried onto PR 89 2026-12-16): the search's apply on copies and the durable save
    # both enforce the closed-mask rule via check_closed (reds: test_closed_mask_rule_* in test_g6_mask_binding.py)
    "instruments/g6_mask_binding.py::apply_mask": True,
    "instruments/g6_mask_binding.py::save_winner": True,
    # percept retire rows: percept units are never link sources (red: test_a_percept_unit_is_never_a_link_source)
    "growth/grower.py::percept unit_retire": True,
    # T6c taught retire rows (PR 23; flipped by one-grower-t6c-unbuilt-DESIGN-1221.md D4, r2): guard 2's rollback, a
    # refused trial and an unfinished trial write no retire row while a retired unit is still in the learner or a
    # unit left there links to one (grower._left_behind; guard 2 also needs the restore to give back the pre-batch
    # segment). Reds: tests/test_one_grower_t6c_unbuilt.py, the closed-mask tests of D4 and r2. The `kept` half: a
    # trial unit can be read only by a later unit of its own trial (retired with it); once it is out, a link to it
    # is refused at admission as unknown, never dropped
    # (red: tests/test_grown_cascade.py::test_red2_unknown_or_later_source_is_refused_never_dropped)
    "growth/grower.py::taught trial unit_retire": True,
    # the Brain's retire op (DESIGN-1221 D5): a unit another unit in the carrier links to is refused with its
    # retire_refused row, leaf first (grower._retire_readers, read strictly; r2). Reds, tests/test_one_grower_t6c_
    # unbuilt.py: test_the_brains_retire_op_refuses_a_unit_another_unit_links_to_with_a_row, its shared-population
    # twin ..._refuses_a_linked_unit_of_the_shared_population_with_a_row, ..._reads_links_through_the_growers_one_helper
    "engine/brain.py::retire_posed_unit": True,
}


#: THE declared distance law (reviewer D, 2026-12-05): tangential distance in microns inside ONE region,
#: hypot(dx_um, dy_um) over the label position's x_um / y_um (fields 2 and 3 of (ap, dv, x_um, y_um, depth)).
#: ap / dv / depth are fractions, not microns, and x / y are region-local, so a cross-region link is REFUSED
#: until a law for it is declared. Laminar depth is not counted (disclosed: no cortical thickness is registered).
DISTANCE_LAW = "tangential hypot(dx_um, dy_um), same region only"


def link_distance_um(src_rec, dst_rec):
    """The declared law applied to two label / birth records; refuses a cross-region pair."""
    if src_rec.get("region") != dst_rec.get("region"):
        raise ValueError(
            f"cross-region link ({src_rec.get('region')!r} -> {dst_rec.get('region')!r}): no distance law declared"
        )
    s, d = src_rec["position"], dst_rec["position"]
    return math.hypot(d[2] - s[2], d[3] - s[3])


def check_wiring(units, labels, birth_records, kept, um_per_step, um_per_step_source=None):
    """The growth loop's admission check for a batch with links (conditions 2 and 6, reviewers C and D):
    every silencing site enforces the rule; a `kept` reader is required and every source is kept; no source is a
    percept unit; the unit and each source carry a placement source registered as MEASURED (fail closed); each
    link uses the wiring record's ONE `um_per_step` and records the distance the declared law gives; that value
    carries its source tag (amendment 2026-12-21)."""
    linked = [u for u in units if u.pre and not u.cell]
    if not linked:
        return
    open_sites = sorted(k for k, on in SILENCING_SITES.items() if not on)
    if open_sites:
        raise ValueError(
            f"no linked unit is admitted until every silencing site enforces the rule: {open_sites}"
        )
    if kept is None:
        raise ValueError(
            "a batch with links needs a `kept` reader (sources must be kept by a sleep review)"
        )
    if um_per_step is None:
        raise ValueError("a batch with links needs the wiring record's um_per_step")
    check_um_per_step_source(um_per_step_source)
    check_kept(linked, kept())
    from snn_data_lake.growth.grower import PLACEMENT_SOURCE, is_percept_ledger_row
    from snn_data_lake.growth.placement import DENSITY_ASSUMED_SOURCE

    # an ASSUMED density (or the provisional percept fixture) never counts as measured (A+B 2026-12-05 23:20Z,
    # g4-partb/RECORD-partb-closing-1205.md): refused even if someone adds it to the measured set
    # keyed on the exact `placement_source` tag (set membership of the two adopted strings), never a word match, so
    # a measured source is never refused for its wording. ACCEPTED limit (A+B 23:25Z): a future assumed source under
    # a NEW string is caught by the pinned-empty measured set (red 1) and the two-reviewer rule, not by this check.
    assumed = frozenset({DENSITY_ASSUMED_SOURCE, PLACEMENT_SOURCE})
    if assumed & MEASURED_PLACEMENT_SOURCES:
        raise ValueError(
            "an assumed or provisional placement source was added to MEASURED_PLACEMENT_SOURCES"
        )

    label_of = {lab["unit_id"]: lab for lab in labels}
    for u in linked:
        lab = label_of[u.unit_id]
        for lk in u.pre:
            src = birth_records.get(lk.source)
            if src is None:
                raise ValueError(f"unit {u.unit_id}: link source {lk.source} has no birth row")
            if is_percept_ledger_row(src):
                raise ValueError(
                    f"unit {u.unit_id}: link source {lk.source} is a percept unit (never a source)"
                )
            for who, rec in ((u.unit_id, lab), (lk.source, src)):
                if rec.get("placement_source") in assumed:
                    raise ValueError(
                        f"unit {u.unit_id}: unit {who} is placed under an assumed density or provisional site; "
                        "links on such positions are a new design row, not this build"
                    )
                if rec.get("placement_source") not in MEASURED_PLACEMENT_SOURCES:
                    raise ValueError(
                        f"unit {u.unit_id}: unit {who}'s placement source {rec.get('placement_source')!r} "
                        "is not a registered measured source (provisional or unnamed)"
                    )
            if lk.um_per_step != um_per_step:
                raise ValueError(
                    f"unit {u.unit_id}: link from {lk.source} uses um_per_step {lk.um_per_step!r}, "
                    f"not the wiring record's {um_per_step!r}"
                )
            dist = link_distance_um(src, lab)
            if lk.distance_um != dist:
                raise ValueError(
                    f"unit {u.unit_id}: link from {lk.source} records distance {lk.distance_um!r}, "
                    f"the law gives {dist!r}"
                )


def reader_counts(units):
    """{unit_id: number of ACTIVE units whose links name it}."""
    counts = {u.unit_id: 0 for u in units}
    for u in units:
        if u.active and not u.cell:
            for lk in u.pre:
                counts[lk.source] = counts.get(lk.source, 0) + 1
    return counts


def check_silence(units, unit_id):
    readers = reader_counts(units).get(unit_id, 0)
    if readers:
        raise SilenceRefused(unit_id, readers)


def silence_report(units, refused):
    active = [u for u in units if u.active]
    counts = reader_counts(units)
    with_reader = sum(1 for u in active if counts[u.unit_id])
    return {
        "active_units": len(active),
        "with_reader": with_reader,
        "share_with_reader": with_reader / len(active) if active else 0.0,
        "silencings_refused": int(refused),
    }


def _node_latency(unit, ranks, tau, afferents):
    return latency(unit, ranks, tau, afferents=afferents, _cascade=True) if unit.active else None


def cascade_latencies(units, ranks, tau, *, requested=None, columns=(), afferents=None):
    """{unit_id: latency or None} for `requested` (default: every unit) and their ancestors, level by level from
    the STORED depth. `columns` = [(member ids, gamma)]: each column is one node, evaluated by
    `column_latencies`; its members share one depth. `afferents` are external arrivals (the return port's),
    merged with the links' arrivals t_src + delay. A memory unit is refused: its spike depends on the turns
    before, so it has no one-turn latency."""
    by_id = {u.unit_id: u for u in units}
    if held := [uid for uid, u in by_id.items() if u.cell]:
        raise ValueError(f"MEMORY_UNIT: units {held} have no one-turn latency")
    col_of = {}
    for members, gamma in columns:
        depths = {by_id[m].depth for m in members}
        if len(depths) != 1:
            raise ValueError(
                f"column {tuple(members)} members have depths {sorted(depths)}; a column is one node"
            )
        for m in members:
            col_of[m] = (tuple(members), gamma)
    # a column is evaluated whole, so every member's ancestors are needed too (not only the requested member's)
    need, stack = set(), list(by_id if requested is None else requested)
    while stack:
        uid = stack.pop()
        if uid not in need:
            need.add(uid)
            stack.extend(lk.source for lk in by_id[uid].pre)
            if uid in col_of:
                stack.extend(col_of[uid][0])
    spiked = {}
    for d in sorted({by_id[u].depth for u in need}):
        level = sorted(u for u in need if by_id[u].depth == d)
        arrivals = {k: list(v) for k, v in (afferents or {}).items()}
        for uid in level:
            for lk in by_id[uid].pre:
                if spiked.get(lk.source) is not None:
                    arrivals.setdefault(uid, []).append((spiked[lk.source] + lk.delay, lk.weight))
        done = set()
        for uid in level:
            if uid in done:
                continue
            if uid in col_of:
                members, gamma = col_of[uid]
                spiked.update(
                    column_latencies(
                        [_unlinked(by_id[m]) for m in members],
                        ranks,
                        tau,
                        gamma,
                        afferents=arrivals,
                    )
                )
                done.update(members)
            else:
                spiked[uid] = _node_latency(by_id[uid], ranks, tau, arrivals)
                done.add(uid)
    return {u: spiked[u] for u in sorted(need)}


def _unlinked(unit):
    """The column evaluator sees a member's links only as afferents already merged in."""
    if not unit.pre:
        return unit
    return GrownUnit(
        unit.unit_id, unit.w_in, unit.threshold, unit.window, unit.sign, unit.out, unit.active
    )


def check_snapshot(units):
    """A saved segment's links, checked against the whole saved state in one pass (restore from a snapshot, not a
    replay): every link by `check_links(snapshot=True)`; ids distinct."""
    by_id = {u.unit_id: u for u in units}
    if len(by_id) != len(units):
        raise ValueError("snapshot unit ids are not distinct")
    for u in units:
        if u.pre or u.depth or u.chain:
            check_links(u, by_id, snapshot=True)


#: A saved link's keys, exactly (birth rows and posed unit rows share them)
LINK_KEYS = frozenset({"source", "sign", "weight", "delay", "distance_um", "um_per_step"})


def links_from_rows(rows):
    """Saved link dicts -> a Link tuple. Refuses a missing or extra key or a wrong type; never coerces.
    A memory unit's one entry is {"cell": its kind}."""
    if type(rows) is not list:
        raise ValueError(f"saved links must be a list, got {type(rows).__name__}")
    if len(rows) == 1 and type(rows[0]) is dict and set(rows[0]) == {"cell"}:
        return (MemoryCell(rows[0]["cell"]),)
    out = []
    for p in rows:
        if type(p) is not dict or set(p) != LINK_KEYS:
            raise ValueError(f"a saved link must carry exactly {sorted(LINK_KEYS)}, got {p!r}")
        if any(type(p[k]) is not int for k in ("source", "sign", "delay")) or any(
            type(p[k]) is not float for k in ("weight", "distance_um", "um_per_step")
        ):
            raise ValueError(f"saved link field types are wrong: {p!r}")
        out.append(Link(**p))
    return tuple(out)


def unit_from_birth_row(row):
    """A birth row -> GrownUnit, links included (restore reads them; nothing is redrawn)."""
    pre = links_from_rows(row["pre"]) if "pre" in row else ()
    return GrownUnit(
        row["unit_id"],
        tuple(row["w_in"]),
        row["threshold"],
        row["window"],
        row["sign"],
        tuple(row["out"]),
        pre=pre,
        depth=int(row.get("depth", 0)),
        chain=int(row.get("chain", 0)),
    )


def link_rows(unit):
    """The birth row's "pre" field (only written when non-empty)."""
    if unit.cell:
        return [{"cell": unit.cell}]
    return [
        {
            "source": int(lk.source),
            "sign": int(lk.sign),
            "weight": float(lk.weight),
            "delay": int(lk.delay),
            "distance_um": float(lk.distance_um),
            "um_per_step": float(lk.um_per_step),
        }
        for lk in unit.pre
    ]


def draw_sources(kept_ids, k, stream_key):
    """W1's once-only seeded draw: k distinct sources from the kept ids, returned sorted."""
    pool = sorted(set(kept_ids))
    if isinstance(k, bool) or not isinstance(k, int) or not 0 < k <= len(pool):
        raise ValueError(f"cannot draw {k!r} sources from {len(pool)} kept units")
    return sorted(random.Random(stream_key).sample(pool, k))


def fit_linked(w, links, threshold, window, tau, items, eta, epochs, seed, *, masked=()):
    """trace_train's rule (growth_loop.trace_train: fixed random feedback B, dW = -eta * L * e) with the links'
    weights fitted beside w_in. `items` = [(ranks, y_onehot, p, src_times {source: t or None})], the sources'
    spike times on the KEPT, frozen population (taught data only). The crossing step t_ref is computed on the
    drive WITH the links' arrivals; a link's eligibility is PSP(t_ref - (t_src + delay)). After each step a
    link weight is projected onto its sign's side (the sign rule). Returns (w_in tuple, link weights tuple).
    `masked` = input lines held at ZERO from the first step and never updated (trace_train's cell (a) form);
    every line masked is the LINK-ONLY unit G4's T2 positive control grows (g4_t2_cascade, 2026-12-14)."""
    rng = random.Random(seed)
    n_labels = len(items[0][1])
    feedback = [
        rng.gauss(0.0, 1.0) for _ in range(n_labels)
    ]  # drawn exactly as trace_train draws it
    masked = frozenset(masked)
    if not masked <= set(range(len(w))):
        raise ValueError(f"masked lines {sorted(masked - set(range(len(w))))} are not input lines")
    w, lw = [0.0 if i in masked else x for i, x in enumerate(w)], [float(lk.weight) for lk in links]
    for _ in range(int(epochs)):
        for ranks, y, p, src_t in items:
            arr = [
                (src_t[lk.source] + lk.delay, v) if src_t.get(lk.source) is not None else None
                for lk, v in zip(links, lw, strict=True)
            ]
            unit = GrownUnit(0, tuple(w), threshold, window, 1, ())
            t = latency(unit, ranks, tau, afferents={0: [a for a in arr if a is not None]})
            t_ref = window if t is None else t
            e = [math.exp(-(t_ref - r) / tau) if t_ref > r else 0.0 for r in ranks]
            L = sum(b * (yc - pc) for b, yc, pc in zip(feedback, y, p))
            for i in range(len(w)):
                if i not in masked:
                    w[i] += -eta * L * e[i]
            for j, (lk, a) in enumerate(zip(links, arr, strict=True)):
                if a is not None and t_ref > a[0]:
                    lw[j] += -eta * L * math.exp(-(t_ref - a[0]) / tau)
                lw[j] = max(lw[j], 0.0) if lk.sign > 0 else min(lw[j], 0.0)
    return tuple(w), tuple(lw)


def keep_linked(links, window, items, *, tie_seed=None):
    """The KEEP link rule (G4 T2's positive control, 2026-12-14): keep the EXCITATORY links whose arrival best
    separates the taught labels, drop the rest (weight 0); a kept link keeps its start weight. `items` =
    [(y_onehot, {source: t or None})], the sources' spike times on the KEPT, frozen population (taught data
    only). A link ARRIVES on an item when its source fires and t + delay < window (at the one-arrival weight the
    unit then fires at t + delay + 1 <= window). Its score = max over labels c of |P(arrive | y = c) -
    P(arrive | y != c)| (labels with an empty side skipped; 0.0 if none). Every excitatory link tied at the top
    score is kept (an OR of equally informative sources); an inhibitory link is always dropped (alone it never
    fires the unit, beside an excitatory one it cancels it). All zeros when no link is excitatory. Unlike
    fit_linked's random feedback, no link is moved toward a label the unit was not asked to carry (scores on
    c1d: DESIGN-PCX-1214.md section 14). `tie_seed` (r5, section 15): None keeps every tie (r4); otherwise
    exactly one tied excitatory link is kept, picked label-blind by random.Random(tie_seed).randrange over the
    tied links sorted by source id (independent of the order `links` come in)."""
    scores = keep_scores(links, window, items)
    live = [s for s in scores if s is not None]
    top = max(live) if live else None
    tied = [j for j, s in enumerate(scores) if s is not None and s >= top - 1e-12]
    if tie_seed is not None and len(tied) > 1:
        tied.sort(key=lambda j: links[j].source)
        tied = [tied[random.Random(tie_seed).randrange(len(tied))]]
    return tuple(float(lk.weight) if j in tied else 0.0 for j, lk in enumerate(links))


def keep_scores(links, window, items):
    """KEEP's per-link scores (see keep_linked): None for an inhibitory link, else the best label separation of
    its arrival on the taught items."""
    if not links:
        raise ValueError("keep_linked needs at least one link")
    for y, _ in items:
        if sorted(y) != [0.0] * (len(y) - 1) + [1.0]:
            raise ValueError(f"keep_linked reads one-hot targets only, got {y!r}")
    ys = [list(y).index(1.0) for y, _ in items]
    scores = []
    for lk in links:
        if lk.weight <= 0:
            scores.append(None)
            continue
        a = [
            src_t.get(lk.source) is not None and src_t[lk.source] + lk.delay < window
            for _, src_t in items
        ]
        best = 0.0
        for c in sorted(set(ys)):
            on = [x for x, y in zip(a, ys, strict=True) if y == c]
            off = [x for x, y in zip(a, ys, strict=True) if y != c]
            if on and off:
                best = max(best, abs(sum(on) / len(on) - sum(off) / len(off)))
        scores.append(best)
    return scores


def _cost_population(n, k, seed):
    """A fixture population of n units over 52 synapses; unit i >= k links to k earlier units (delay 0)."""
    rng = random.Random(seed)
    units = []
    for i in range(n):
        pre = ()
        if k and i >= k:
            srcs = sorted(rng.sample(range(i), k))
            by = {u.unit_id: u for u in units}
            pre = tuple(Link(s, by[s].sign, 0.05 * by[s].sign, 0, 0.0, 1.0) for s in srcs)
        depth = 1 + max(units[lk.source].depth for lk in pre) if pre else 0
        if depth > 11:
            pre, depth = (), 0
        w_in = tuple(rng.uniform(0.0, 0.08) for _ in range(52))
        units.append(
            GrownUnit(
                i,
                w_in,
                1.0,
                12,
                1 if rng.random() < 0.8 else -1,
                (0.0,),
                pre=pre,
                depth=depth,
                chain=depth + 1 if pre else 0,  # delay 0: the chain is depth + 1
            )
        )
    return units


def measure_cost(ns=(1000, 10000), ks=(0, 4, 8), seed=9001, repeats=3):
    """Red 8: per-stimulus wall time of the full-segment cascade at each (N, k) beside k = 0, and the
    requested path's touched-unit count against its reach bound. A ratio above 1 + 2k/52 is flagged
    `regression` (to explain), not hidden."""
    rng = random.Random(seed)
    ranks = tuple(rng.randrange(0, 12) for _ in range(52))
    rows = []
    for n in ns:
        base = None
        for k in ks:
            units = _cost_population(n, k, seed)
            best = math.inf
            for _ in range(repeats):
                t0 = time.perf_counter()
                cascade_latencies(units, ranks, 8.0)
                best = min(best, time.perf_counter() - t0)
            base = best if k == 0 else base
            deepest = max(units, key=lambda u: (u.depth, u.unit_id))
            touched = len(cascade_latencies(units, ranks, 8.0, requested={deepest.unit_id}))
            d = deepest.depth
            reach = (d + 1) if k <= 1 else (k ** (d + 1) - 1) // (k - 1)
            ratio = best / base if base else 1.0
            rows.append(
                {
                    "n": n,
                    "k": k,
                    "seconds_per_stimulus": best,
                    "ratio_to_k0": ratio,
                    "bound": 1 + 2 * k / 52,
                    "regression": ratio > 1 + 2 * k / 52,
                    "requested_depth": d,
                    "requested_touched": touched,
                    "reach_bound": reach,
                }
            )
    return {"seed": seed, "repeats": repeats, "rows": rows}


def main():
    a = GrownUnit(0, (2.0, 0.0), 1.0, 12, 1, (0.1,))
    b = GrownUnit(
        1, (0.0, 0.5), 1.0, 12, 1, (0.1,), pre=(Link(0, 1, 0.8, 0, 5.0, 10.0),), depth=1, chain=2
    )
    check_links(b, {0: a})
    assert cascade_latencies((a, b), (1, 3), 8.0) == {0: 2, 1: 4}
    neutered = GrownUnit(
        1, (0.0, 0.5), 1.0, 12, 1, (0.1,), pre=(Link(0, 1, 0.0, 0, 5.0, 10.0),), depth=1, chain=2
    )
    assert (
        cascade_latencies((a, neutered), (1, 3), 8.0)[1] is None
    )  # the red arm: no link, no spike
    try:
        check_silence((a, b), 0)
    except SilenceRefused:
        pass
    else:
        raise AssertionError("silencing a read unit must be refused")
    print("grown_cascade self-check OK")


if __name__ == "__main__":
    main()
