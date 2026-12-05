"""G3 feed-arm latency segments and the registered paired-U superiority rule.

Contract: specs/022-unified-brain-arc/evidence/g3-growth-loop.md 2.10,
2.12 and ruling 9a. These are inputs to the SAME taught label neurons, not
another classifier. No teaching rule, pool growth target, or campaign is
invented here. The G9 consumer must bind these separate latencies to its
label-neuron port; that consumer is absent at base d4c18ce0.

The join seam (G3 grow round 2, lanes/engine-1024/g3-grow-research/RULING.md items 5-7): an admitted
fed unit becomes pool unit N through `join_fed_unit` (its feed column retired, one join row per join
on the ONE grower's Ledger), and `rebuild_joined_pool` replays those rows on a restart, the pool and
its feed handover both (P4b).
"""

import zlib

import numpy as np

from snn_data_lake.growth.growable import grow_rows
from snn_data_lake.growth.grown_code import apply_unit_row, latencies
from snn_data_lake.growth.grown_feed import check_feed, feed_drive, random_feed
from snn_data_lake.infra.paired_statistic import T_BAR, contrast
from snn_data_lake.reservoir.recurrent_pool import KernelLsmPool

#: DATED 2026-12-05, named widening (JOIN-CONTRAST-PREREG-DRAFT-1205.md r2 item 8, reviewer D's
#: blocker): the joined-vs-feed-only contrast's claimed deciding block, its only admitted use
JOIN_CONTRAST_DECIDING = range(772000, 772064)


def _build_seed(seed):
    if type(seed) is not int or not (
        9000 <= seed < 9100 or 9900 <= seed < 10000 or seed in JOIN_CONTRAST_DECIDING
    ):
        raise ValueError(f"REFUSED: build/dev fixture seed required, got {seed!r}")


def pool_first_spikes(pool, observation, feed):
    """Collect actual hosted-kernel FIRST spikes in the counted percept steps.

    No rate-to-rank conversion, reranking of the frozen 52-code, or second pool.
    Settling ticks are excluded, as they are from percept_drive's counted read.
    The existing observer still sees every tick and is restored on any exit.
    A read advances the pool's carriers once, exactly like percept_fed.
    """
    if type(pool) is not KernelLsmPool:
        raise ValueError("REFUSED: G1(c)'s hosted KernelLsmPool required")
    x = np.asarray(observation)
    if (
        pool.w_in is None
        or x.dtype.kind not in "fiu"
        or x.shape != (pool.w_in.shape[1],)
        or not np.isfinite(x).all()
    ):
        raise ValueError("REFUSED: finite real reservoir observation of encoder width required")
    observer, spikes = pool.observer, []

    def collect(current, activity):
        spikes.append(np.asarray(activity).copy())
        if observer is not None:
            observer(current, activity)

    pool.observer = collect
    try:
        pool.percept_fed(observation, feed)
    finally:
        pool.observer = observer
    counted = spikes[-pool.t_in :]
    if len(counted) != pool.t_in:
        raise ValueError("REFUSED: incomplete counted reservoir spike window")
    return tuple(
        next((t for t, activity in enumerate(counted, 1) if activity[i] != 0), None)
        for i in range(pool.n)
    )


def arm_latencies(
    arm, units, ranks, tau, t_post_g, *, seed, pool=None, observation=None, w_feed=None
):
    """Direct grown latencies or fed/random-feed reservoir first-spike latencies.

    Units remain in their immortal unit_id order; a fed unit keeps its identity
    and is not relabeled as a reservoir unit. The pool's N has no ceiling (owner
    growth target, g3-growth-loop.md DATED ADDENDUM 2026-10-29); P4d's budget
    paces growth.
    """
    _build_seed(seed)
    if arm not in ("direct", "fed", "random-feed"):
        raise ValueError(f"REFUSED: unknown feed arm {arm!r}")
    if (
        len(ranks) != 52
        or any(type(t) is not int for t in ranks)
        or sorted(ranks) != list(range(52))
        or not np.isfinite(tau)
        or tau <= 0
    ):
        raise ValueError("REFUSED: frozen 52-rank code and positive finite tau required")
    segment = ()
    for unit in units:
        if len(unit.w_in) != 52:
            raise ValueError(f"REFUSED: unit {unit.unit_id}: frozen input width is not 52")
        segment = apply_unit_row(segment, {"op": "admit", "unit": unit})
    if arm == "direct":
        return tuple(latencies(segment, ranks, tau))
    if type(pool) is not KernelLsmPool:
        raise ValueError("REFUSED: G1(c)'s hosted KernelLsmPool required")
    if not np.isfinite(t_post_g) or t_post_g <= 0:
        raise ValueError("REFUSED: finite positive grown post time required")
    check_feed(w_feed, segment)
    if np.asarray(w_feed).shape[0] != pool.n:
        raise ValueError("REFUSED: feed synapses do not name exactly the pool units")
    weights = random_feed(w_feed, segment, seed) if arm == "random-feed" else w_feed
    external = feed_drive(segment, ranks, tau, t_post_g, weights)
    return pool_first_spikes(pool, observation, external)


# distinct-from: growth/grown_feed.py::random_feed -- redraws every column's direction for the random
#   arm; this retires one column from the live feed when its unit joins the pool
def _feed_column(pool, w_feed, units, unit_id):
    """(w_feed as float64, the fed units in unit_id order, the column of `unit_id`). REFUSED: a unit
    that is not among the fed `units`, or a feed that does not name the pool's units."""
    fed = sorted(units, key=lambda u: u.unit_id)
    column = [i for i, u in enumerate(fed) if u.unit_id == unit_id]
    if not column:
        raise ValueError(f"REFUSED: unit {unit_id} is not one of the fed units")
    check_feed(w_feed, fed)
    w = np.asarray(w_feed, dtype=np.float64)
    if w.shape[0] != pool.n:
        raise ValueError("REFUSED: feed synapses do not name exactly the pool units")
    return w, fed, column[0]


def _retire_column(pool, w, fed, j):
    """The handover after unit fed[j] became pool unit N: its column leaves the live feed, every
    other column keeps its entries bit for bit and gains a zero row for N (growable.grow_rows)."""
    kept = np.delete(w, j, axis=1)
    grown = np.array(grow_rows(kept.tolist(), pool.n, ncols=kept.shape[1]), dtype=np.float64)
    return grown, tuple(fed[:j] + fed[j + 1 :])


def _column_crc(column):
    """crc32 of a retired feed column's float64 bytes: the join row keeps this digest, not the column,
    so the immortal ledger does not grow with N squared (T117a r3 point 7)."""
    return zlib.crc32(np.ascontiguousarray(column, dtype=np.float64).tobytes())


def inherited_encoder_row(unit, pool):
    """Option (c) of JOIN-CALLER-DESIGN-1205.md (r3 point 5, r4): the encoder row a joined unit
    inherits, its own 52 input weights zero-padded to the encoder's N_IN inputs (the fixed law of
    instruments/g5_readout_cells.pool_features) and scaled to the born encoder rows' mean L2 norm (a
    fixed rule, never tuned; rows of joined units are left out, so joins do not move the target).
    Disclosed: it is a linear approximation of a unit that computed rank latencies, and on the wake
    tick it weights percept dimensions unrelated to the text code. REFUSED: a unit with no input."""
    from snn_data_lake.reservoir.recurrent_pool import N_IN, mean_row_norm, rescale_rows

    padded = np.zeros((1, N_IN))
    padded[0, : len(unit.w_in)] = unit.w_in
    born = [i for i in range(pool.n) if i not in pool._joined]
    return rescale_rows(padded, mean_row_norm(pool.w_in[born]))[0]


JOIN_LAW_FEED = "join_law_feed.v1"


def join_law_feed_column(pool, seed, unit_id, sign):
    """A grown unit's posed-path feed column by the pool's join law (JOIN-CONTRAST-PREREG-DRAFT
    amendment A2; the binding law's home is amendment (d) of g3-growth-loop.md, settled by reviewers
    C and D). Every pool ENTRY (row i, slot j) whose weight has the unit's sign (np.sign(w) == sign,
    so a zero weight never matches) tosses the coin KernelLsmPool.draw_join uses (2/(N+1),
    `_retarget_p`); a hit adds |uniform(0, w)| x sign / g to entry i of the column (hits on one row
    add), g the pool's input gain (external drive is multiplied by g before the kernel; recurrent
    weights are delivered directly), so one hit at full PSP delivers one joined unit's synaptic
    event. Entry (i, j) draws coin then weight from numpy's default_rng([seed, unit_id, i, j]) alone.
    The column is fixed at admission (`feed_column_record` journals it): a pool unit added later
    takes a zero entry, never a re-derived one. Returns pool.n floats."""
    sign = 1 if sign > 0 else -1
    chance, bound = pool._retarget_p(), float(pool.config["w"])
    col = np.zeros(pool.n)
    for i, j in zip(*np.nonzero(np.sign(pool.w) == sign), strict=True):
        rng = np.random.default_rng([int(seed), int(unit_id), int(i), int(j)])
        if rng.random() < chance:
            col[i] += sign * float(rng.uniform(0.0, bound)) / float(pool.g)
    return col


def feed_column_digest(column):
    """The column's crc32 (A2 item 1), carried with its kept pairs in `feed_column_record`."""
    return _column_crc(column)


def feed_column_record(column, seed, unit_id, pool):
    """What the admit event journals for a feed column (A2 item 1): the law name, the stream key,
    the kept (target, weight) pairs, the digest, and the structure it was drawn on (the pool's size
    and `params_fingerprint`; `check_feed_record` refuses a column drawn on another structure). The
    pairs, not the digest alone: re-deriving the column after a leave would read zeroed rows."""
    kept = [[int(i), float(column[i])] for i in np.flatnonzero(column)]
    return {
        "law": JOIN_LAW_FEED,
        "key": [int(seed), int(unit_id)],
        "pairs": kept,
        "digest": feed_column_digest(column),
        "pool_n": int(pool.n),
        "pool_params_crc": int(pool.params_fingerprint()),
    }


def check_feed_record(record, pool):
    """Admission's structure check (A2 condition 5, reviewer D): REFUSED unless `record` was drawn
    on this pool's size and parameter fingerprint. The adapter fixes projections at bind time, so a
    pool whose recurrent wiring or weights changed between bind and admission (a join, a leave)
    refuses. The fingerprint covers wiring and weights only: a threshold move is NOT caught."""
    if record["pool_n"] != pool.n or record["pool_params_crc"] != pool.params_fingerprint():
        raise ValueError(
            f"REFUSED: feed column {record['key']} was drawn on pool n={record['pool_n']} "
            f"crc={record['pool_params_crc']}, admission sees n={pool.n} "
            f"crc={pool.params_fingerprint()}"
        )


def expected_out_degree(pool, sign):
    """A2's floor guard: the expected number of feed targets of a unit with `sign` on this pool, the
    measured sign-matched share of its entries x its entry count x 2/(N+1); it must be at least k/2
    and at least 4 before any seed."""
    return int(np.count_nonzero(np.sign(pool.w) == (1 if sign > 0 else -1))) * pool._retarget_p()


def require_out_degree(pool):
    """A2 item 2's pin, enforced: REFUSED unless both signs' expected out-degree is at least k/2
    and at least 4 (k = the pool's entries per row). Returns {sign: expected out-degree}."""
    k = pool.pre.shape[1]
    degrees = {s: expected_out_degree(pool, s) for s in (1, -1)}
    if min(degrees.values()) < max(k / 2, 4):
        raise ValueError(f"REFUSED: A2 floor guard {degrees} < max(k/2, 4), k={k}")
    return degrees


def solved_once(prefix_by_arm):
    """A1 condition 1: "A solved within budget" is read ONCE, from the run shared by every arm up to
    the join point. `prefix_by_arm` maps each arm to (solved_a, digest of its run up to that point).
    REFUSED unless every arm carries the same digest and verdict; returns the one verdict, so a seed
    is in or out for every arm by the same fact."""
    facts = set(prefix_by_arm.values())
    if len(facts) != 1:
        raise ValueError(f"REFUSED: the arms differ before the join point: {prefix_by_arm}")
    return bool(next(iter(facts))[0])


def return_fallback_weight(rule, sign):
    """A2 item 4's fallback start value: the return port's own single-step size (R-STDP lr x a_plus)
    carrying the source's sign."""
    return (1 if sign > 0 else -1) * float(rule["lr"]) * float(rule["a_plus"])


def return_start_reading(weights_by_episode, crossings, rule, sign):
    """A2 item 4's red over the first 10 rewarded episodes. `weights_by_episode` lists the return
    weights after each rewarded episode; `crossings` counts the target's threshold crossings in
    them. TARGETS_SILENT: the target never crossed (the red cannot fire). MET: some weight exceeds
    1% of `return_fallback_weight` in magnitude. RED: neither (the zero start is dropped for the
    fallback)."""
    if crossings < 1:
        return "TARGETS_SILENT"
    bar = 0.01 * abs(return_fallback_weight(rule, sign))
    early = [w for ws in weights_by_episode[:10] for w in ws]
    return "MET" if any(abs(w) > bar for w in early) else "RED"


def join_fed_unit(pool, w_feed, units, unit_id, encoder_row, ledger, *, pool_tag):
    """An admitted fed unit becomes pool unit N (RULING items 5-7). The join follows only from
    GrowthLoop's admission: a unit with no birth row on `ledger` (Ledger.known_unit) is REFUSED, as
    is a unit that is not among the fed `units` or a feed that does not name the pool's units. The
    join row is drawn from the declared join stream with join_seed = unit_id (minted once, never
    reused, so no two joins share a stream), checked by a dry apply, journaled write-ahead as ONE
    "join" row through Ledger.record_event (with `pool_tag`, the pool the row grows, a crc32 of the
    retired feed column and the params fingerprint the dry apply staged, the re-boundary a restart
    checks against), then applied. The unit's
    feed column leaves the live network; every other column keeps its entries bit for bit and gains
    a zero row for N (growable.grow_rows). Returns (w_feed, the fed units left, the applied row)."""
    if type(pool) is not KernelLsmPool:
        raise ValueError("REFUSED: G1(c)'s hosted KernelLsmPool required")
    if not ledger.known_unit(unit_id):
        raise ValueError(f"REFUSED: unit {unit_id!r} has no birth row; a join follows admission")
    w, fed, j = _feed_column(pool, w_feed, units, unit_id)
    record = pool.draw_join(fed[j].sign, unit_id, encoder_row)
    params = pool.apply_join(record, dry=True)
    record = dict(
        record, unit_id=unit_id, pool=pool_tag, retired_feed_crc=_column_crc(w[:, j]), params=params
    )
    ledger.record_event({"kind": "join", **record})
    applied = pool.apply_join(record)
    grown, rest = _retire_column(pool, w, fed, j)
    return grown, rest, applied


def join_in_transaction(pool, w_feed, units, unit_id, encoder_row, ledger, *, pool_tag, holds):
    """T117a r3 point 3: the join is applied first on a copy of `pool` (copy.deepcopy; never
    flushed, never journaled) and commits only if `holds(copy)` is true (the caller's solved
    predicate and retention bound, read on the copy with the new unit at readout weight 0 by name).
    On commit the live join is `join_fed_unit` itself: the same draw (join_seed = unit_id at the same
    N), journaled write-ahead, then applied. Returns join_fed_unit's result, or None when the copy
    does not hold (nothing written, `pool` untouched). The refusals are join_fed_unit's, checked
    first so a refused join never reaches `holds`."""
    import copy

    if not ledger.known_unit(unit_id):
        raise ValueError(f"REFUSED: unit {unit_id!r} has no birth row; a join follows admission")
    _, fed, j = _feed_column(pool, w_feed, units, unit_id)
    trial = copy.deepcopy(pool)
    trial.apply_join(trial.draw_join(fed[j].sign, unit_id, encoder_row))
    if not holds(trial):
        return None
    return join_fed_unit(pool, w_feed, units, unit_id, encoder_row, ledger, pool_tag=pool_tag)


def leave_joined_unit(pool, unit_id, ledger, *, pool_tag):
    """T117a r3 point 2: joined unit `unit_id` leaves `pool` (KernelLsmPool.plan_leave/apply_leave: a
    reversible mask, N never shrinks). The leave row is checked by a dry apply, journaled write-ahead
    as ONE "leave" row with `pool_tag` and the staged params, then applied; no ledger row is deleted.
    REFUSED: a unit with no join row for this pool on `ledger`. Returns the applied row."""
    joins = [
        r
        for r in ledger.events()
        if r.get("kind") == "join" and r.get("pool") == pool_tag and r.get("unit_id") == unit_id
    ]
    if not joins:
        raise ValueError(f"REFUSED: unit {unit_id!r} never joined pool {pool_tag!r}")
    plan = pool.plan_leave(joins[0]["n"])
    record = dict(plan, unit_id=unit_id, pool=pool_tag, params=pool.apply_leave(plan, dry=True))
    ledger.record_event({"kind": "leave", **record})
    return pool.apply_leave(record)


def rebuild_joined_pool(pool, w_feed, units, ledger, *, pool_tag):
    """P4b: `pool` and its born feed (`w_feed` over the born fed `units`) rebuilt from every
    journaled "join" and "leave" row of `pool_tag` in lake order (a leave through
    KernelLsmPool.apply_leave; the feed is unchanged by it), the pool through KernelLsmPool.apply_join (the one apply
    path; a row for another N is REFUSED there) and the feed by the same handover the live join
    made (RULING items 5-6, enforcer #7299 MAJOR-1). REFUSED, before that row's apply: a row with no
    journaled params (unverifiable), a joined unit that is not a fed unit, a column that is not the
    one the row retired, or a sign that is not the unit's; apply_join refuses a rebuild whose staged
    params differ from the journaled ones (#7299 MINOR-1). That check covers LsmPool.params()
    ({pre, w}) and the compiled table only, NOT w_in or the unit signs: a restart over a born encoder
    drawn from another seed passes it (enforcer #7333 NIT).
    Returns (pool, w_feed, the units left)."""
    for row in ledger.events():
        if row.get("kind") not in ("join", "leave"):
            continue
        if "pool" not in row:  # an untagged row can never be told apart from another pool's
            raise ValueError(f"REFUSED: untagged {row['kind']} row for unit {row.get('unit_id')}")
        if row["pool"] != pool_tag:
            continue
        if row.get("params") is None:
            raise ValueError(f"REFUSED: join row for unit {row.get('unit_id')} has no params")
        if row["kind"] == "leave":
            pool.apply_leave(row)
            continue
        w_feed, fed, j = _feed_column(pool, w_feed, units, row["unit_id"])
        if _column_crc(w_feed[:, j]) != row["retired_feed_crc"] or fed[j].sign != row["sign"]:
            raise ValueError(f"REFUSED: unit {row['unit_id']}'s born feed is not the one it left")
        pool.apply_join(row)
        w_feed, units = _retire_column(pool, w_feed, fed, j)
    return pool, np.asarray(w_feed, dtype=np.float64), tuple(units)


#: the joined-vs-feed-only contrast's arms (JOIN-CONTRAST-PREREG-DRAFT-1205.md r2 item 1)
ARMS = ("FEED", "JOIN", "JOIN_RAND", "JOIN_PERM")


def permuted_row(row, seed):
    """JOIN_PERM's encoder row: an option (c) row with its 52 live inputs permuted by
    random.Random(seed) (same support, same size); inputs 52.. stay as they are (zero)."""
    import random

    row = np.asarray(row, dtype=np.float64)
    order = list(range(52))
    random.Random(seed).shuffle(order)
    out = row.copy()
    out[:52] = row[order]
    return out


def join_contrast_reading(scores, *, margin, bar):
    """The contrast's reading over paired seeds (prereg r2 items 2-3; a constructed red until the
    freeze): `scores[arm]` is one (B held-out accuracy, A held-out accuracy, stopped by the
    same-process re-read) per seed, every arm of ARMS on the same seeds. Primary: JOIN minus each
    other arm on B, superiority (a degenerate sample reads NOT MET, G3 ruling 9). Guard: JOIN minus
    FEED on A plus `margin`, non-inferiority (zero spread reads by its common value, ruling 9a); any
    stopped seed fails the guard, and its primary is still read. `bar` is the frozen t bar after
    the multiplicity correction. Verdicts: BUILD (beats all three, guard holds); NOT_MET "more units,
    not these units" (beats FEED, not JOIN_RAND); ATTRIBUTION (beats FEED and JOIN_RAND, not
    JOIN_PERM, in a run powered for 0.05 against JOIN_PERM: "pool growth with code-aligned rows
    helps; inheritance not shown"); INCONCLUSIVE (that miss unpowered); NOT_MET otherwise. Powered
    means the one-sided .05 / power .8 minimum detectable effect of JOIN - JOIN_PERM is <= 0.05.
    The P8 branch of a NOT_MET (powered null, INCONCLUSIVE, harm) is read with the P1 section."""
    from scipy.stats import t as student

    if set(scores) != set(ARMS):
        raise ValueError(f"REFUSED: the contrast needs exactly the arms {ARMS}")
    lengths = {len(scores[arm]) for arm in ARMS}
    if len(lengths) != 1 or lengths == {0} or lengths == {1}:
        raise ValueError("REFUSED: every arm needs the same two or more paired seeds")
    for arm in ARMS:
        for b, a, stopped in scores[arm]:
            if not (0.0 <= b <= 1.0 and 0.0 <= a <= 1.0) or type(stopped) is not bool:
                raise ValueError(f"REFUSED: {arm}: accuracies in [0, 1] and a bool stop flag")
    join = scores["JOIN"]
    reading = {}
    for other in ARMS[0], ARMS[2], ARMS[3]:
        diffs = [j[0] - o[0] for j, o in zip(join, scores[other], strict=True)]
        row = contrast(f"JOIN - {other} on B", diffs, bar)
        reading[f"vs_{other}"] = row._replace(met=row.met and not row.degenerate)
    n = len(join)
    perm = reading["vs_JOIN_PERM"].diffs
    sd = float(np.std(perm, ddof=1))
    reading["mde_vs_JOIN_PERM"] = (bar + float(student.ppf(0.8, n - 1))) * sd / n**0.5
    guard = [j[1] - f[1] + margin for j, f in zip(join, scores["FEED"], strict=True)]
    reading["stopped"] = sum(j[2] for j in join)
    row = contrast("JOIN - FEED on A + margin", guard, bar)
    reading["guard"] = row._replace(met=row.met and reading["stopped"] == 0)
    beats = [reading[f"vs_{o}"].met for o in ("FEED", "JOIN_RAND", "JOIN_PERM")]
    if not reading["guard"].met or not beats[0]:
        verdict, reason = "NOT_MET", "guard failed" if not reading["guard"].met else "no reuse"
    elif not beats[1]:
        verdict, reason = "NOT_MET", "more units, not these units"
    elif beats[2]:
        verdict, reason = "BUILD", "inheritance shown"
    elif reading["mde_vs_JOIN_PERM"] <= 0.05:
        verdict, reason = (
            "ATTRIBUTION",
            "pool growth with code-aligned rows helps; inheritance not shown",
        )
    else:
        verdict, reason = "INCONCLUSIVE", "JOIN_PERM miss unpowered for 0.05"
    reading["verdict"], reading["reason"] = verdict, reason
    return reading


def feed_u_contrasts(fed, direct, random):
    """The two U contrasts, S=8, t>1.895; superiority degeneracy is NOT MET.

    Each caller-supplied U is an observed matched-budget score; this function
    does not generate solve sizes or license a campaign result from fixtures.
    """
    arms = {"fed": tuple(fed), "direct": tuple(direct), "random-feed": tuple(random)}
    for name, values in arms.items():
        if len(values) != 8 or any(type(v) is not int or v < 0 for v in values):
            raise ValueError(f"REFUSED: {name} requires eight non-negative integer U scores")
    rows = {}
    for name in ("direct", "random-feed"):
        diffs = [u - f for u, f in zip(arms[name], arms["fed"], strict=True)]
        row = contrast(f"{name} U - fed U", diffs, T_BAR)
        rows[name] = row._replace(met=not row.degenerate and row.t > T_BAR)
    return rows


def main():
    """Constructed rule red/control only; no trained arm or deciding seed."""
    fed = [9] * 8
    positive = feed_u_contrasts(
        fed, [18, 19, 18, 20, 19, 18, 20, 19], [22, 21, 23, 22, 21, 23, 22, 21]
    )
    assert all(row.met for row in positive.values())
    tied = feed_u_contrasts(fed, fed, fed)
    assert not any(row.met for row in tied.values())
    uniform = feed_u_contrasts(fed, [18] * 8, [18] * 8)
    assert not any(row.met for row in uniform.values()), "ruling 9a: uniform superiority is NOT MET"
    print("feed_readout: paired-U null/degenerate reds fire; synthetic variable-win control passes")


if __name__ == "__main__":
    main()
