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

import gc
import zlib

import numpy as np

import snn_data_lake.reservoir.recurrent_pool as rp
from snn_data_lake.growth.feed_law import (  # noqa: F401  (re-exported: the F5 join law, 2026-12-17)
    _FEED_LAW_KEYS,
    JOIN_LAW_ORDINAL,
    _feed_p,
    check_feed_law,
    join_law_feed_column,
    law_terms,
    ordinal_law_column,
    ordinal_sign,
    ordinal_unit_key,
)
from snn_data_lake.growth.growable import grow_array
from snn_data_lake.growth.grown_code import apply_unit_row, latencies
from snn_data_lake.growth.grown_feed import check_feed, feed_drive, random_feed
from snn_data_lake.growth.placement import DENSITY_ASSUMED_PER_MM2
from snn_data_lake.infra.paired_statistic import T_BAR, contrast
from snn_data_lake.reservoir.recurrent_pool import KernelLsmPool

#: Read statically by `gates/gradient_claim_gate.py`; never imported by it.
#: 2026-12-15, landing batch PR 89: declared for PR 80 / PR 31, which added these seven and left
#: e1_fit / e1_fit_recent MISSING_DECLARATION and the other five UNDETERMINABLE here.
GRADIENT_CLAIM = {
    "e1_fit": (
        "DIRECT_SOLVE",
        "D3 E1's ridge readout (e1_capacity's training half alone): per (channel, delay) a "
        "closed-form numpy.linalg.solve of the regularised normal equations over a recorded "
        "raster, frozen for e1_score. No error is propagated, nothing is iterated and no pool "
        "weight is touched -- the instrument's readout is solved, not trained (the same "
        "disposition as instruments/prior_drift_harness::fit_readout). Its x_tr.T is the "
        "normal-equation transpose of a data matrix, not a transported weight",
    ),
    "e1_fit_recent": (
        "DIRECT_SOLVE",
        "e1_fit on the last round(f * half) rows of the training half (the replay-coverage "
        "recency baseline); the same closed-form ridge solve over a recorded raster, so the same "
        "disposition as e1_fit. f = 1 is e1_fit exactly",
    ),
    "pool_arm": (
        "NOT_A_RULE",
        "builds one throwaway pool per arm of rung 5a (BASE / JOIN / ISOLATED / BORN_LARGE / "
        "ZERO_REC) by construction, with optional dose plants that zero or scale chosen entries. "
        "The weight writes are a fixed arm construction keyed on a seed, not an update driven by "
        "any error or activity signal; the brain's own pool is never an arm",
    ),
    "refit_voids": (
        "NOT_A_RULE",
        "the refit-recovery void check: compares the NOCOIN arm's refit capacities to the born "
        "cells' and returns the seeds that void. It carries the learn verb 'fit' in its name only; "
        "it reads recorded numbers and moves no weight",
    ),
    "refit_reading": (
        "NOT_A_RULE",
        "the refit-recovery reading: paired COIN - NOCOIN differences labelled by dose_label, the "
        "recovered fractions and the plant checks over already-recorded cells. It carries the "
        "learn verb 'fit' in its name only; it computes a report and moves no weight",
    ),
    "attr_arm_pool": (
        "NOT_A_RULE",
        "the attribution read's diagnostic copy of a snapshot pool per arm (UNSIGNED / "
        "ENC_MATCHED / ROW_MATCHED / BOTH): a fixed re-draw or norm-matched rescale of the "
        "snapshot's arrays into a fresh KernelLsmPool, never through apply_join. A construction "
        "keyed on the arm, not an update driven by any error or activity signal",
    ),
    "force_arm_pool": (
        "NOT_A_RULE",
        "the forcing read's fresh KernelLsmPool over force_arm_arrays' arrays, with the x3 or "
        "shift plant applied by construction; never apply_join. A fixed arm construction, not an "
        "update driven by any error or activity signal",
    ),
}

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
    other column keeps its entries bit for bit and gains a zero row for N (growable.grow_array:
    grow_rows' entries without the list round trip, which cost O(N x columns) in Python per join)."""
    kept = np.delete(w, j, axis=1)
    grown = grow_array(kept.astype(np.float64), pool.n, fill=0.0)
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


FEED_LAW_LABEL = (
    "feed columns non-zero by join_law_ordinal.v1 (pre-data, fixed at bind; scratch/instrument/"
    "exam-copy home; not data-chosen; the unit key crc32('feed:<problem>:<ordinal>') is chosen, "
    "not derived; SUB-THRESHOLD at this amplitude on the fixture: carry NULL, F5-NULL-CARRY)"
)


def feed_law_block(pool, seed, problem_id, batch, name=JOIN_LAW_ORDINAL):
    """The law block a non-zero table carries in the hashed binding."""
    return {
        "name": name,
        "seed": int(seed),
        "problem_id": problem_id,
        "batch": int(batch),
        "pool_fingerprint": [int(pool.n), int(pool.params_fingerprint())],
        **law_terms(pool, name),
    }


def apply_feed_law(pool, seed, problem_id, batch, projections, name=JOIN_LAW_ORDINAL):
    """(projections with every ordinal's feed drawn by the law, the law block). Return rows kept."""
    out = {
        k: {**v, "feed": ordinal_law_column(pool, seed, problem_id, int(k), batch, name)}
        for k, v in projections.items()
    }
    return out, feed_law_block(pool, seed, problem_id, batch, name)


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
    return int(np.count_nonzero(np.sign(pool.w) == (1 if sign > 0 else -1))) * _feed_p(pool)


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


def join_fed_unit(
    pool,
    w_feed,
    units,
    unit_id,
    encoder_row,
    ledger,
    *,
    pool_tag,
    judged=None,
    coin=True,
    order=None,
):
    """An admitted fed unit becomes pool unit N (RULING items 5-7). The join follows only from
    GrowthLoop's admission: a unit with no birth row on `ledger` (Ledger.known_unit) is REFUSED, as
    is a unit that is not among the fed `units` or a feed that does not name the pool's units. The
    join row is drawn from the declared join stream with join_seed = unit_id (minted once, never
    reused, so no two joins share a stream), checked by a dry apply, journaled write-ahead as ONE
    "join" row through Ledger.record_event (with `pool_tag`, the pool the row grows, a crc32 of the
    retired feed column and the params fingerprint the dry apply staged, the re-boundary a restart
    checks against), then applied. The unit's
    feed column leaves the live network; every other column keeps its entries bit for bit and gains
    a zero row for N (growable.grow_array). `judged` (join_in_transaction only): {"judged": readers,
    "held_read": item counts} goes into the row; a row without it is a PRE-TRANSACTION join
    (pre_transaction_joins lists them; a direct call writes one). Returns (w_feed, the fed units
    left, the applied row). `coin=False` (join_in_transaction, the live caller): no old entry is
    re-pointed and the row carries REPOINT_RULE. `order` (join_sleep_batch): the row's place in its
    sleep's join order."""
    if type(pool) is not KernelLsmPool:
        raise ValueError("REFUSED: G1(c)'s hosted KernelLsmPool required")
    if not ledger.known_unit(unit_id):
        raise ValueError(f"REFUSED: unit {unit_id!r} has no birth row; a join follows admission")
    w, fed, j = _feed_column(pool, w_feed, units, unit_id)
    record = pool.draw_join(fed[j].sign, unit_id, encoder_row, coin=coin)
    params = pool.apply_join(record, dry=True)
    record = dict(
        record, unit_id=unit_id, pool=pool_tag, retired_feed_crc=_column_crc(w[:, j]), params=params
    )
    if not coin:
        record["repoint"] = REPOINT_RULE
    if order is not None:
        record["sleep_order"] = order
    if judged is not None:
        labels, wiring = _labels(judged["judged"])
        record.update(
            judged=judged["judged"],
            held_read=judged["held_read"],
            read_labels=labels,
            judged_wiring=wiring,
        )
    ledger.record_event({"kind": "join", **record})
    applied = pool.apply_join(record)
    grown, rest = _retire_column(pool, w, fed, j)
    return grown, rest, applied


#: (a2) read labels (C+D 2026-12-05 20:05Z, 20:14Z). Each text in ONE constant, so the reading's
#: final wording drops in here. A held read judges the wiring only on a REACHES ANSWERS problem;
#: today none is, so a join or leave row's held read judges nothing about the wiring and may not be
#: cited as no-harm evidence (a lost held item still holds). HELD BY STRUCTURE is pinned to
#: one-turn, T_in 1, reset-per-event reads (tests/test_join_leave.py).
JUDGED = "JUDGED"
HELD_BY_STRUCTURE = "HELD BY STRUCTURE / NOT READ"
LINES_ANSWERS_NOT_READ = "REACHES LINES, answers NOT READ"
NOT_MEASURED = "NOT MEASURED (no recurrence-reach row)"

#: The recurrence-reach census (docs/handoff/recurrence-reach/RESULT-1205.md, rows digest
#: 5486d8ec7817), measured on posed code 9ae29fd4 and bound (C+D, 2026-12-05 ~21:45Z) to the posed
#: reader tree 8d7c3636 (READER_SRC of the answers re-read, ANSWERS-REREAD-PREDATA-DRAFT-1205.md):
#: that re-read's one-turn check on the tree carries the labels over; if it reads VOID the one-turn
#: labels go to NOT MEASURED. Re-read after any readout-encoding change (T131) before it is relied on. "answers" = REACHES ANSWERS (none today), "lines" = REACHES
#: LINES with answers NOT READ (no learner solved; answers re-read owed), "blind" = BLIND.
REACH_CENSUS = {
    "reader": "8d7c3636",
    "answers": (),
    "lines": ("i.S0C0", "i.S1C0", "i.S0C1", "i.S1C1", "U", "U_S"),
    "blind": ("ii.xor", "ii.twin", "aii", "c1d", "ac1d"),
    # the conditions the census was measured under (C+D fold, 20:2xZ)
    "conditions": {"T_in": 1, "reset_per_event": True},
}


def posed_read_conditions():
    """The posed read's conditions as built: the pool's read length (PD_POOL_CONFIG T_in) and
    whether PosedActor._effect resets the fork's carriers per event (on the H ruling's tree the
    teach/read body is PosedActor._pose, which _effect calls around its cold-read restore)."""
    import inspect

    from snn_data_lake.instruments.g5_readout_cells import PD_POOL_CONFIG
    from snn_data_lake.readout.posed_problem import PosedActor

    effect = "".join(
        inspect.getsource(getattr(PosedActor, name))
        for name in ("_effect", "_pose")
        if hasattr(PosedActor, name)
    )
    return {
        "T_in": int(PD_POOL_CONFIG["T_in"]),
        "reset_per_event": "pool.reset_carriers()" in effect and "pool.count = 0" in effect,
    }


def read_label(problem_id):
    """The (a2) label of a held read of `problem_id` by REACH_CENSUS; NOT MEASURED for every
    problem when the posed conditions as built differ from the census's (D)."""
    if posed_read_conditions() != REACH_CENSUS["conditions"]:
        return NOT_MEASURED
    if problem_id in REACH_CENSUS["answers"]:
        return JUDGED
    if problem_id in REACH_CENSUS["lines"]:
        return LINES_ANSWERS_NOT_READ
    if problem_id in REACH_CENSUS["blind"]:
        return HELD_BY_STRUCTURE
    return NOT_MEASURED


def _labels(judged):
    """(read_labels, judged_wiring) for a transaction row: every judged reader's label, and the
    readers whose read judged the wiring (REACHES ANSWERS only; the row would then quote that
    problem's join-sized cell, which no problem needs today)."""
    labels = {p: read_label(p) for p in judged}
    return labels, [p for p in judged if labels[p] == JUDGED]


def _mark(reader):
    """A reader's state mark: `state_mark()` when it is a method (the posed reader's sha256 over its
    weights snapshot and solved stamp, PR 48), else the value itself."""
    mark = reader.state_mark
    return mark() if callable(mark) else mark


def _lines(reader):
    """A reader's line map as a tuple (posed_problem.reader_lines: an open reader's None is no lines,
    except the joined lines it holds under R2 live widening)."""
    from snn_data_lake.readout.posed_problem import reader_lines

    return reader_lines(reader)


def _state_digest(before, readers, params):
    """The retry key of a held join or leave (C+D 18:47Z): the before-read, each judged reader's own
    `state_mark` (a caller-supplied mark of the reader's state, such as its teach count or a weights
    digest) and the staged params; any reader change reopens the attempt."""
    import hashlib

    flat = (
        sorted((str(p), tuple(bool(x) for x in v)) for p, v in before.items()),
        sorted((str(r.problem_id), repr(_mark(r))) for r in readers),
        int(params),
    )
    return hashlib.sha256(repr(flat).encode()).hexdigest()[:16]


def _transaction_read(kind, pool, unit_id, ledger, *, pool_tag, read_held, readers, stage, params):
    """The copy-read half shared by the join and the leave (R4 and its mirror a2). Reads every
    reader's held items on a copy of `pool` before and on a copy after `stage(copy)`, and returns
    (before, judged, lost, digest). REFUSED, before any write: a held unit whose retry key is
    unchanged since its last `<kind>_hold` row; a reader missing from either read; reads over
    different problems or item counts."""
    import copy

    judged = sorted({r.problem_id for r in readers}, key=str)
    before = read_held(copy.deepcopy(pool), ())
    digest = _state_digest(before, readers, params)
    holds = [
        r
        for r in ledger.events()
        if r.get("kind") == f"{kind}_hold"
        and r.get("pool") == pool_tag
        and r.get("unit_id") == unit_id
    ]
    if holds and holds[-1].get("state_digest") == digest:
        raise ValueError(f"REFUSED: unit {unit_id!r} is held and no reader changed since its hold")
    trial = copy.deepcopy(pool)
    left_units = stage(trial)
    after = read_held(trial, left_units)
    missing = [p for p in judged if p not in before or p not in after]
    if missing:
        raise ValueError(f"REFUSED: readers of pool {pool_tag!r} not in the read: {missing}")
    if set(before) != set(after) or any(len(before[p]) != len(after[p]) for p in before):
        raise ValueError("REFUSED: the before and after reads cover different items")
    lost = {
        p: [i for i, (b, a) in enumerate(zip(before[p], after[p], strict=True)) if b and not a]
        for p in sorted(before, key=str)
    }
    return before, judged, {p: v for p, v in lost.items() if v}, digest


def _hold(kind, ledger, unit_id, pool_tag, params, judged, digest, lost, n):
    """A loss holds the join or leave on every label, BLIND included; on BLIND (where a loss
    should be impossible) it also voids the label (`label_void`)."""
    labels, _ = _labels(judged)
    row = {
        "kind": f"{kind}_hold",
        "verdict": "HOLD+VOID",
        "unit_id": unit_id,
        "pool": pool_tag,
        "n": int(n),  # the pool's size when held (C+D 2026-12-11: refusals reported per size)
        "params": params,
        "judged": judged,
        "state_digest": digest,
        "lost": lost,
        "read_labels": labels,
        "label_void": [p for p in lost if labels.get(p) == HELD_BY_STRUCTURE],
    }
    ledger.record_event(row)
    return row


#: Decision 2 (PLAN-FINAL "Saved answers are protected", 2026-12-11): every change that could move a
#: saved answer is tried on a copy at sleep first. Kind -> the live site that runs it through the
#: trial, or None = UNWIRED (no live caller passes it through `trial_on_copy` yet). The first live
#: use of any kind needs its row wired (plan "First live uses": the guard wired, not dormant);
#: `guard_unwired()` names the rest. P9e design r1 sections 1.3 and 8 A3.
#: Join and leave are `trial_on_copy`'s zero-scope callers (design J-G3/B2/B4; 2026-12-15 closes the
#: 12-14 fold-A2 deviation): rows and effects byte-identical to the direct build (red G-R3,
#: tests/test_trial_on_copy_join_leave.py golden), plus one `trial_cost` row per trial. Dated line
#: 2026-12-15 (lens A fold 6): on HOLD the cost row follows the hold row; on APPLY the guard writes
#: no verdict row, so the cost row comes first and the caller's join / leave row follows it.
#: `read_s` is wall clock: no digest or lake-equality check may read a trial_cost row.
GUARDED_SITES = {
    "join": "growth.feed_readout.join_in_transaction",
    "leave": "growth.feed_readout.leave_joined_unit",
    "feeding": None,
    "sleep_plasticity": None,
    "prune": None,
    "re_teach": None,
    "rule_step": None,
    "consolidate": None,
    "widen": None,
}


def guard_unwired():
    """The change kinds no live site yet runs through the trial (sorted)."""
    return sorted(k for k, site in GUARDED_SITES.items() if site is None)


def _iter_or_refuse(v):
    try:
        return list(v)
    except TypeError:
        raise ValueError(f"REFUSED: scope value {v!r} is not iterable") from None


def trial_on_copy(
    kind,
    target,
    stage,
    ledger,
    *,
    change_key,
    pool_tag,
    read_held,
    readers,
    params,
    scope,
    n,
    read_held_out=None,
):
    """Decision 2's guard (P9e design r1 section 1 + 8): `_transaction_read` with a DECLARED SCOPE.
    `target` is every carrier the change mutates (a pool, a learner, or a tuple of them; deep-copied
    as one object so shared references stay shared); `stage(copy)` applies the change to the copy
    only and returns the left units (or ()); `read_held(copy, left)` reads every reader's held items.
    `scope` maps problem_id -> item indices the change may move (re-teach: its item; rule step: the
    corrected items; every other kind: {}). A loss = an item right before and wrong after, OUTSIDE the
    scope. Returns ("APPLY", judged, before) -- the caller then applies the live change; `before` is
    the before-read {problem_id: answers}, for the caller's held_read counts -- or the `<kind>_hold`
    row (verdict HOLD+VOID as `_hold` writes it; the retry key is (kind, pool_tag, change_key, digest)).
    Either way a separate `trial_cost` row follows (option (c), the owed measurement: refusals and
    their cost), so the verdict rows stay as join and leave wrote them. The live `target` is never
    touched. `params`: an int (the pool's staged params fingerprint, as join and leave pass it) goes
    into the retry key and the hold row as is; anything else is hashed as canonical JSON (sets
    sorted) to an int first. `read_held_out(copy, left)` (optional; design section 2, J-G1): the
    never-taught probes, read on the same two copies and journaled in the cost row as
    `held_out_moved` (right before, wrong after); never protected, never in the verdict (red G-R4)."""
    import copy
    import hashlib
    import json
    import time

    if kind not in GUARDED_SITES:
        raise ValueError(f"REFUSED: {kind!r} is not a guarded change kind")
    if type(scope) is not dict:
        raise ValueError(
            "REFUSED: scope is a dict problem_id -> item indices (empty for most kinds)"
        )
    for p, v in scope.items():
        if isinstance(v, (str, bytes)) or not all(type(i) is int for i in _iter_or_refuse(v)):
            raise ValueError(f"REFUSED: scope[{p!r}] is not an iterable of int item indices")
    if isinstance(params, int | np.integer) and not isinstance(params, bool):
        pint = int(params)  # a numpy int would not serialise into the hold row
    else:
        canon = json.dumps(params, sort_keys=True, default=sorted)
        pint = int(hashlib.sha256(canon.encode()).hexdigest()[:15], 16)
    t0 = time.perf_counter()
    ho = []

    def read(copy_, left):
        got = read_held(copy_, left)  # the protected read first, on the trial's copy
        if read_held_out is not None:  # held-out on its own copy: it can never move the verdict
            ho.append(read_held_out(copy.deepcopy(copy_), left))
        return got

    before, judged, lost, digest = _transaction_read(
        kind,
        target,
        change_key,
        ledger,
        pool_tag=pool_tag,
        read_held=read,
        readers=readers,
        stage=stage,
        params=pint,
    )
    stray = sorted(str(p) for p in scope if p not in judged)
    if stray:
        raise ValueError(f"REFUSED: scope names problems the read did not judge: {stray}")
    out = {p: [i for i in v if i not in set(scope.get(p, ()))] for p, v in lost.items()}
    out = {p: v for p, v in out.items() if v}
    cost_ho = {}
    if read_held_out is not None:  # checked and computed before any write
        ho_b, ho_a = ho
        if set(ho_b) != set(ho_a) or any(len(ho_b[p]) != len(ho_a[p]) for p in ho_b):
            raise ValueError("REFUSED: the before and after held-out reads cover different items")
        moved = {
            str(p): [i for i, (b, a) in enumerate(zip(v, ho_a[p], strict=True)) if b and not a]
            for p, v in sorted(ho_b.items(), key=lambda kv: str(kv[0]))
        }
        cost_ho = {"held_out_moved": {p: v for p, v in moved.items() if v}}
    result = (
        _hold(kind, ledger, change_key, pool_tag, pint, judged, digest, out, n)
        if out
        else ("APPLY", judged, before)
    )
    ledger.record_event(
        {
            "kind": "trial_cost",
            "of": kind,
            "change_key": change_key,
            "pool": pool_tag,
            "verdict": "APPLY" if not out else "HOLD+VOID",
            "scope": {
                str(p): sorted(v) for p, v in sorted(scope.items(), key=lambda kv: str(kv[0]))
            },
            "in_scope_moved": {
                str(p): [i for i in v if i in set(scope.get(p, ()))]
                for p, v in lost.items()
                if set(v) & set(scope.get(p, ()))
            },
            "read_items": 2 * sum(len(v) for v in before.values()),
            "read_s": round(time.perf_counter() - t0, 6),
            **cost_ho,
        }
    )
    return result


#: C+D 2026-12-11 (connection-picking checks, PR 31 c919c183), item 1: a live join re-points no old
#: entry until a read attributes a gain to re-pointing itself (read (b), the NOCOIN arm). The live
#: caller joins with coin=False, so a joined unit gets its feed's place and row N (its own k drawn
#: inputs) only; no existing unit's entry is re-pointed at it, so no born unit hears it (a later
#: joiner's row may draw it). Every such row carries this text.
REPOINT_RULE = "OFF 2026-12-11 (C+D): no live re-pointing until a read attributes a gain to it"
#: C+D 2026-12-11 (owed gap): mean |J| drift from AMENDMENT 1's sign forcing under COL's 8:1 mix
#: crosses 0.051 between 1,024 and 2,048 units. Live joins hold here until the drift ruling, never a
#: capacity bound (C+D 2026-12-11: a dated safety hold on the live join path only; the ruling changes
#: the sign forcing or accepts it on a measured mean-weight-vs-N read).
JOIN_GROWTH_LIMIT = 1024


#: C+D 2026-12-11 ~02:13Z (round 2, Q1; P8 item 4 binds the measured configurations): the coin with a
#: frozen readout (dose read, HARM 4/4) or with a refit on fewer rows than features (replay-coverage
#: read) is retired permanently. The live path allows the coin only with a full-coverage refit
#: (refit_coverage == 1.0, replay-coverage f* = 1.0); coin=True stays elsewhere only as a dev arm
#: (COIN_DEV_SITES). Deleting it is Luan's call.
COIN_LIVE_RULE = "coin only with a full-coverage refit (refit_coverage 1.0); retired otherwise"
COIN_DEV_SITES = ("pool_arm", "dose_snapshots", "KernelLsmPool.join")


def join_in_transaction(
    pool,
    w_feed,
    units,
    unit_id,
    encoder_row,
    ledger,
    *,
    pool_tag,
    read_held,
    readers,
    order=None,
    coin=False,
    refit_coverage=None,
):
    """T117a r3 point 3 + a2 (C+D 18:50Z, the mirror of R4's leave): the join is staged on a copy of
    `pool` and every reader's held items are read before and after it (`read_held`, `readers` and
    the retry key as in leave_joined_unit; after-read with no line marked). Any held item lost: one
    "join_hold" row, nothing else written, `pool` untouched, the row returned. Zero lost: the live
    join is `join_fed_unit` itself (the same draw, journaled write-ahead, then applied); its result
    is returned.
    REFUSED before any write: a unit with no birth row; join_fed_unit's own refusals; while readout
    widening (R2) is held, ANY open (unsolved) reader bound to the pool, raised as JoinWaits (one
    join would make every open posed learner refuse G9_POOL_WIDTH_CHANGED). So joins WAIT until no
    posed problem is open; nothing is re-posed. The caller counts JoinWaits and reports the count,
    so starvation (a kept unit that never gets its join while problems stay open) is visible. For
    Luan's first-live-join ask: wait (as built, the reversible default, loses nothing) or join and
    re-pose (open learners lose their progress). The committed join row carries the judged
    readers and item counts (join_fed_unit's `judged`). Plus the read refusals of
    _transaction_read. Also REFUSED: a join past JOIN_GROWTH_LIMIT. The join re-points nothing
    (REPOINT_RULE). `coin=True` is REFUSED unless `refit_coverage` is 1.0 (COIN_LIVE_RULE); no live
    full-coverage refit exists today, so the live caller passes neither."""
    if coin and refit_coverage != 1.0:
        raise ValueError(
            f"REFUSED: the coin on the live path needs a full-coverage refit ({COIN_LIVE_RULE}); "
            f"refit_coverage is {refit_coverage!r}"
        )
    if type(pool) is not KernelLsmPool:  # before the trial writes its cost row (lens B fold 5)
        raise ValueError("REFUSED: G1(c)'s hosted KernelLsmPool required")
    if not ledger.known_unit(unit_id):
        raise ValueError(f"REFUSED: unit {unit_id!r} has no birth row; a join follows admission")
    if pool.n + 1 > JOIN_GROWTH_LIMIT:
        raise ValueError(
            f"REFUSED: a join would grow pool {pool_tag!r} past {JOIN_GROWTH_LIMIT} units before the "
            "sign-forcing drift has a ruling (C+D 2026-12-11)"
        )
    from snn_data_lake.readout.posed_problem import R2_LIVE

    open_readers = [r for r in readers if not r.solved]
    if open_readers and not R2_LIVE:
        raise JoinWaits(
            f"REFUSED: open posed learners are bound to pool {pool_tag!r} "
            f"({sorted((r.problem_id for r in open_readers), key=str)}); a join makes them refuse "
            "G9_POOL_WIDTH_CHANGED while readout widening (R2) is held"
        )
    if any(not callable(getattr(r, "widen_for_join", None)) for r in open_readers):
        raise ValueError("REFUSED: an open reader bound to the pool has no widen_for_join (R2)")
    owner = None
    if open_readers:
        # build review A1/B1: nothing may refuse after the commit. The owner is looked up once
        # and every open reader's widen is dry-run here, before any trial or write.
        owner = next((r["problem_id"] for r in ledger.units() if r["unit_id"] == unit_id), None)
        if type(owner) is not str:
            raise ValueError(f"REFUSED: unit {unit_id!r} has no birth row naming its owner (R3)")
        for r in open_readers:
            r.widen_for_join(int(unit_id), owner, dry=True)
    _, fed, j = _feed_column(pool, w_feed, units, unit_id)
    record = pool.draw_join(fed[j].sign, unit_id, encoder_row, coin=coin)
    params = pool.apply_join(record, dry=True)

    def stage(trial):
        trial.apply_join(record)
        return ()

    got = trial_on_copy(
        "join",
        pool,
        stage,
        ledger,
        change_key=unit_id,
        pool_tag=pool_tag,
        read_held=read_held,
        readers=readers,
        params=params,
        scope={},
        n=pool.n,
    )
    if type(got) is dict:
        return got
    _, judged, before = got
    counts = {p: len(v) for p, v in sorted(before.items(), key=lambda kv: str(kv[0]))}
    out = join_fed_unit(
        pool,
        w_feed,
        units,
        unit_id,
        encoder_row,
        ledger,
        pool_tag=pool_tag,
        judged={"judged": judged, "held_read": counts},
        coin=coin,
        order=order,
    )
    # R2 live widening r1 (held while R2_LIVE is False, so open_readers is empty here): each open
    # reader takes one block-form line after the commit; its preconditions passed the dry run
    # above, so this loop only applies. The trial's read_held is the caller's: a posed actor's
    # read_held(pool=copy) reads an open learner UNWIDENED on the wider copy (its staged read).
    # That this equals the widened read rests on W-R5 and the post-widen reds, not on the trial.
    # A held join widens nothing. A crash between the commit and this loop is repaired at
    # restore (W-R2 widens over every journaled join the learner does not hold).
    for r in open_readers:
        r.widen_for_join(int(unit_id), owner)
    return out


def join_sleep_batch(pool, w_feed, units, joins, ledger, *, pool_tag, read_held, readers):
    """The joins one sleep makes (C+D 2026-12-11, R6 (iv)): `joins` maps unit_id to its encoder row;
    the units join in unit id order, ascending, each through join_in_transaction against the pool
    the joins before it left, and each committed row records {"rule": "unit_id ascending",
    "position": i, "of": len(joins)}. A held unit is skipped, its hold row written; the rest go on.
    Returns (w_feed, the fed units left, [each join's applied row or hold row, in order])."""
    ids = sorted(joins)
    out = []
    for i, unit_id in enumerate(ids):
        order = {"rule": "unit_id ascending", "position": i, "of": len(ids)}
        got = join_in_transaction(
            pool,
            w_feed,
            units,
            unit_id,
            joins[unit_id],
            ledger,
            pool_tag=pool_tag,
            read_held=read_held,
            readers=readers,
            order=order,
        )
        if isinstance(got, tuple):
            w_feed, units, got = got
        out.append(got)
    return w_feed, units, out


class JoinWaits(ValueError):
    """join_in_transaction's refusal while an open posed learner is bound (R2 held): the join
    waits; the caller counts these and reports the count (C+D 18:59Z)."""


def pre_transaction_joins(ledger, *, pool_tag):
    """Join rows of `pool_tag` written without a judged read (no "judged" key): rows from before
    a2, or a direct join_fed_unit call. A restart replays them like any join row and reports them
    by unit id as pre-transaction (D, 18:59Z); they are never treated as judged."""
    return [
        r["unit_id"]
        for r in ledger.events()
        if r.get("kind") == "join" and r.get("pool") == pool_tag and "judged" not in r
    ]


def leave_joined_unit(pool, unit_id, ledger, *, pool_tag, read_held, readers):
    """T117a r3 point 2 + R4 (PR 33 c214b1dc docs/handoff/phase-b/R1-R3-R4-HANDOFF-1205.md; C+D folds
    2026-12-05 18:43Z, 18:47Z): joined unit `unit_id` leaves `pool` as ONE copy-read-commit
    transaction.

    `readers` is EVERY reader of this pool (one registry; no default, an empty registry is a claim
    that nothing reads the pool; RESERVOIR_READ_SITES lists the brain's read sites): objects with
    `problem_id`, `solved`, `state_mark` (a repr-able mark of the reader's own state that MUST
    move on every weight change, replay and restore included; a weights digest, not a teach count),
    `line_map` = ((unit_id, "live" | "left"), ...) and `mark_left(unit_id)`. A leave hands
    re-pointed entries back to their old sources, so every reader's born lines can move, frozen
    readers included; all are judged. `read_held(p, left_units) -> {problem_id: (bool, ...)}` reads
    every reader's held items through pool `p` (learning off, no event), with the lines of
    `left_units` read as marked left: before on a copy with none marked, after on the left copy
    with this unit marked, so mark_left's own effect on ranks is inside the judged read.

    - REFUSED before any write: no join row for this pool; the read refusals of _transaction_read
      (a reader missing from either read, an empty read while any reader exists included; reads
      over different items; a held unit whose retry key, the before-read plus every judged
      reader's state_mark plus the staged params, is unchanged since its last hold row. C's
      alternative, no refusal and a caller bound on retries, is the losing form, recorded).
    - An item held before and lost after: HOLD + VOID. One "leave_hold" row; pool and readers
      untouched; returned.
    - Zero lost: ONE "leave" row is journaled write-ahead (pool tag, staged params, judged readers,
      item counts, and `left_weights`: the unit's w row, encoder row and incoming entries AT THE
      LEAVE; the join row stays the source of truth for the row and encoder row as joined, and
      left_weights for the weights the leave moved aside, P4b), applied to the live pool through
      KernelLsmPool.apply_leave, then mark_left(unit_id) on each reader holding the unit live. A
      crash after the row is repaired at restore by replay_reader_leaves.
    Reader contract (lens A + B, 2026-12-21): every reader holding the unit live provides
    check_mark_left(unit_id), called on all of them BEFORE the row is journaled (a refusal there
    leaves no row and no change); a reader holding the unit without it is REFUSED by name.
    While R2 is held no posed line map can hold a joined unit (steps 6-8, 18:48Z), so mark_left and
    replay_reader_leaves have no real target yet; they are built for a widened reader.
    Scale (dated owed row 2026-12-05): two whole-pool copies per leave; a delta read is owed before
    pools of millions of units."""
    joins = [
        r
        for r in ledger.events()
        if r.get("kind") == "join" and r.get("pool") == pool_tag and r.get("unit_id") == unit_id
    ]
    if not joins:
        raise ValueError(f"REFUSED: unit {unit_id!r} never joined pool {pool_tag!r}")
    unit = joins[0]["n"]
    # C (PR 157, 2026-12-22): the ledger can be ahead of a restarted pool, so the index alone may
    # name another unit; an index with no unit id cannot be checked and refuses too
    if unit in pool._joined and pool._unit_ids.get(unit) != unit_id:
        raise ValueError(
            f"REFUSED: pool index {unit} holds unit {pool._unit_ids.get(unit)!r}, not {unit_id!r}"
        )
    plan = pool.plan_leave(unit)
    record = dict(plan, unit_id=unit_id, pool=pool_tag, params=pool.apply_leave(plan, dry=True))

    def stage(trial):
        trial.apply_leave(record)
        return (unit_id,)

    got = trial_on_copy(
        "leave",
        pool,
        stage,
        ledger,
        change_key=unit_id,
        pool_tag=pool_tag,
        read_held=read_held,
        readers=readers,
        params=record["params"],
        scope={},
        n=pool.n,
    )
    if type(got) is dict:
        return got
    _, judged, before = got
    incoming = [[int(i), int(c)] for i, c in zip(*np.nonzero(pool.pre == unit), strict=True)]
    record["judged"] = judged
    record["held_read"] = {p: len(v) for p, v in sorted(before.items(), key=lambda kv: str(kv[0]))}
    record["read_labels"], record["judged_wiring"] = _labels(judged)
    record["left_weights"] = {
        "w_row": [float(v) for v in pool.w[unit]],
        "w_in_row": None if pool.w_in is None else [float(v) for v in pool.w_in[unit]],
        "incoming": [[i, c, float(pool.w[i, c])] for i, c in incoming],
    }
    for r in readers:  # lens B low: every reader's mark is checked before the row is journaled;
        # check_mark_left is part of the reader protocol: a reader holding the unit without it is
        # refused here, before any row (lens B re-read at dba46988)
        if (unit_id, "live") in _lines(r):
            if not callable(getattr(r, "check_mark_left", None)):
                raise ValueError(
                    f"REFUSED: reader {getattr(r, 'problem_id', None)!r} holds unit {unit_id!r} "
                    "and has no check_mark_left (the reader protocol)"
                )
            r.check_mark_left(unit_id)
    ledger.record_event({"kind": "leave", **record})
    applied = pool.apply_leave(record)
    for r in readers:
        if (unit_id, "live") in _lines(r):
            r.mark_left(unit_id)
    return applied


def replay_reader_leaves(readers, ledger, *, pool_tag, left_units=None):
    """R4 fold item 2: at restore, every reader's line map is brought to the ledger's leave rows of
    `pool_tag` (lake order): a unit a leave row removed that a reader restored from an older
    checkpoint still holds live is marked left through the reader's own mark_left (the crash
    between a leave row and its mark_left). A line marked left with no leave row is REFUSED (a
    reader ahead of the lake). Assumes a unit id never rejoins after leaving (true today; an
    un-leave row would need lake-order reading). No real target while R2 is held (no posed line
    map holds a joined unit). Returns [(problem_id, unit_id), ...] marked.
    `left_units` (R2 flip owed, lens B 2026-12-21): the left unit ids from another source in place
    of the ledger's rows. The Brain's boot does not call this: it calls the per-reader step
    (posed_problem.mark_reader_leaves) with THE reservoir's left units as restored from its record,
    which carries its leave rows from 2026-12-21 (lens A + B HIGH; before that no record could)."""
    left = (
        [
            r["unit_id"]
            for r in ledger.events()
            if r.get("kind") == "leave" and r.get("pool") == pool_tag
        ]
        if left_units is None
        else list(left_units)
    )
    from snn_data_lake.readout.posed_problem import mark_reader_leaves

    marked = []
    for reader in readers:
        marked += mark_reader_leaves(reader, left)
    return marked


#: R4 item (c) + C+D 18:50Z item 3: EVERY site that touches the brain's reservoir (attribute
#: `reservoir` or `_reservoir_of`, found by an AST walk of src/snn_data_lake, key "path::function"),
#: each with its disposition for a join or leave. A new site fails the static red until it is
#: listed here (tests/test_join_leave.py). "judged" = its held items are in read_held. Limit (C,
#: 18:59Z): attribute access is found by name, so a pool handed on as an argument is tracked only
#: through the accessor; acceptable while _reservoir_of is the one way in.
RESERVOIR_READ_SITES = {
    "engine/brain.py::Brain.__init__": "owner: builds the pool; reads no line",
    "engine/brain.py::Brain._drive_reservoir": (
        "driver: the wake tick drives the pool; keeps only a continuation fingerprint for state() "
        "(a reading with no consumer); no held items"
    ),
    "engine/brain.py::Brain._flush_reservoir": "persistence: the reservoir record; no held items",
    "engine/brain.py::Brain._restore_reservoir": "persistence: restore; no held items",
    "engine/brain.py::Brain.state": (
        "report: reads only the kernel's fault flag (reservoir_faulted); reads no line; no held items"
    ),
    "engine/brain.py::Brain._reservoir_of": "accessor handed to posed readers (judged below)",
    "engine/brain.py::Brain._reservoir_structure": (
        "persistence: counts THE reservoir's join and leave rows so the posed carriers never reach "
        "the lake ahead of its record; no held items"
    ),
    "engine/brain.py::Brain._reservoir_left_units": (
        "restore: reads the restored pool's left unit ids for the posed leave replay "
        "(posed_problem.mark_reader_leaves); no held items"
    ),
    "engine/brain.py::Brain._g9_door": (
        "posed readers (the one posed check-and-effect body; _g9_apply_source delegates here): "
        "judged via posed_problem.pool_readers"
    ),
    "engine/brain.py::Brain._g9_port_join": (
        "posed readers (multi-problem port bind): hands the accessor to a staged PosedActor; judged "
        "via posed_problem.pool_readers"
    ),
    "engine/brain.py::Brain._g9_population_admit": (
        "posed readers (shared admit): hands the accessor to a staged PosedActor; judged via "
        "posed_problem.pool_readers"
    ),
    "engine/brain.py::Brain._g9_copy_slice": (
        "posed readers (trial fork copies): hands the accessor to restored actor copies; judged via "
        "posed_problem.pool_readers"
    ),
    "engine/brain.py::Brain._g9_pool_structure": (
        "fingerprint of a reset fork's structure (posed open/fault check); reads no line; no held items"
    ),
    "instruments/ci1_driver.py::brain_header": "CI1 experiment driver: header pins; not live",
    "instruments/ci1_driver.py::front_end_provenance": "CI1 experiment driver: W_in crc; not live",
    "instruments/ci1_driver.py::pool_digest": "CI1 experiment driver: end-state digest; not live",
    "instruments/ci1_driver.py::run_task": (
        "CI1 experiment driver on the caller's per-seed home: drives the wake ticks; no held items; "
        "not live"
    ),
    "engine/brain.py::Brain._g9_replay_event": "posed readers: judged via posed_problem.pool_readers",
    "engine/brain.py::Brain._g9_restore_carriers": (
        "posed readers (PR 30 2019e255 restore path): judged via posed_problem.pool_readers"
    ),
    # GD grid reading (PR 108): held grid readers are bound to _grid_binding (the reservoir's
    # binding + n); they are NOT in read_held, so a join or leave does not judge them: a step that
    # changes the reservoir must call Brain.rebind_grid_held(None) (owed: the live G3 join's call)
    "engine/brain.py::Brain.answer_grid_task": (
        "grid answer on a deep copy of the pool (live pool untouched); held readers bound to "
        "_grid_binding, not in read_held: a join/leave owes rebind_grid_held(None)"
    ),
    "engine/brain.py::Brain._grid_binding": "binding of held grid readers: pool binding + n; reads no line",
    "engine/brain.py::Brain.rebind_grid_held": (
        "re-fits held grid readers on a deep copy of the pool after a binding change; the call a "
        "join/leave owes (not wired yet)"
    ),
    "engine/brain.py::Brain._grid_held_pending": "counts owed grid rebinds; reads the pool's size only",
    # main's G9 re-cut run driver (merged 2026-12-15 from origin/main bd479a81a): every site reads
    # the pool's size/params on a throwaway home, or plants one in the self-check; no held items
    "instruments/g11_scale_run.py::worker": (
        "G11 scale-run worker on a scratch home (require_scratch): restores, ticks, times joins and "
        "saves its own pool; not live"
    ),
    "instruments/g6_posed_binding.py::PosedReader.__init__": (
        "G6 posed binding: keeps each actor's reader.reservoir_of factory (F32); reads no line"
    ),
    "instruments/g6_posed_binding.py::PosedReader._stage": (
        "G6 posed binding: a staged deepcopy reader forks that factory (never the live pool); not live"
    ),
    "instruments/growth_confirm.py::pose": (
        "G3 growth confirmation. pose: size, weights and fingerprint, for the feed law; _lines: reset "
        "forks; throwaway homes only"
    ),
    "instruments/g9_screen.py::pose_for.pose": (
        "G9 screen driver on a throwaway run home: reads the pool's size only, for the zero feed of "
        "N0 and N0R; no held items; not live"
    ),
    "instruments/g9_recut_run.py::_Planted.__init__": "self-check stand-in: holds a pool; not live",
    "instruments/g9_recut_run.py::fresh_read": "G9 re-cut driver, fresh process: width row; not live",
    "instruments/g9_recut_run.py::learning_digest": "G9 re-cut driver: size + params; not live",
    "instruments/g9_recut_run.py::pool_binding": "G9 re-cut driver: size + params; not live",
    "instruments/g9_recut_run.py::run_row": "G9 re-cut driver on a throwaway home: width rows; not live",
    # 2026-12-17 PR 102 (F5 lift): bind's law check reads the pool's size + params fingerprint and
    # recomputes each ordinal's column from pool.w (read only); the live home refuses non-zero feed
    "growth/growth_loop.py::CanonicalGrowthAdapter.bind_engine": (
        "F5 bind check (check_feed_law): pool size, params fingerprint and weights read only; no "
        "held items; non-zero feed refused on the live home"
    ),
    "growth/growth_loop.py::CanonicalGrowthAdapter.four_refits": (  # G3 growth fix 4, 2026-12-23
        "the solved check's scratch actors: each reads reset forks of the pool, as the posed actor "
        "does, on taught texts only; writes nothing; not on the live home"
    ),
    # landing batch 4 (2026-12-23): PR 112's pose, the writer of the columns that check recomputes
    "instruments/g10_engine_binder.py::train_pose.pose": (
        "G10 binder on a throwaway run home: apply_feed_law reads pool size, params fingerprint and "
        "weights only, when the feed law is first declared; no held items; not live"
    ),
    "growth/feed_readout.py::_pilot_factory": "experiment driver on a throwaway home; not live",
    "growth/feed_readout.py::run_feed_pilot_seed": "experiment driver on a throwaway home; not live",
    "growth/feed_readout.py::wake_stream": "experiment recorder on a throwaway home; not live",
    "substrate/lake_memory.py::MemoryLake.__init__": "another object: a sample reservoir, not the pool",
    "substrate/lake_memory.py::MemoryLake._save_sidecar": "another object: a sample reservoir",
    "substrate/lake_memory.py::MemoryLake.consolidate": "another object: a sample reservoir",
    "substrate/lake_memory.py::MemoryLake.write": "another object: a sample reservoir",
    "substrate/stream_sketch_panel.py::StreamSketchPanel.__init__": "another object: a sample",
    "substrate/stream_sketch_panel.py::StreamSketchPanel._memory_footprint": "another object",
    "substrate/stream_sketch_panel.py::StreamSketchPanel.observe": "another object: a sample",
    "substrate/stream_sketch_panel.py::StreamSketchPanel.snapshot": "another object: a sample",
    "substrate/stream_sketch_panel.py::main": "another object: a sample",
}
#: Checked, not a reader (C+D 18:50Z item 3): G5 Part D control cells read their own factory pool,
#: g5_readout_cells.pd_pool(seed, mode) (instruments/g5_part_d_cells.py:196-198), never
#: Brain.reservoir; fixtures, frozen at 256.


def rebuild_joined_pool(pool, w_feed, units, ledger, *, pool_tag, batch=True):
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
    Encoder swap rows (`journal_swap`) replay in the same lake order, each block resolved by its
    sha256 from an earlier block row; a swap counts only if its sleep committed.
    Batched (scale note r0, C+D 19:22Z): on a pool at rest the compile and params fingerprint are
    deferred to the end and checked against the last pool row's params; every per-row refusal
    (feed column, sign, apply_join/apply_leave's own, apply_swap's own) still runs in order; any
    refusal or mismatch restores the start and replays row by row (`batch=False` is that path, the
    final battery's named audit). Returns (pool, w_feed, the units left)."""
    snap = pool._begin_deferral() if batch else None
    if snap is not None:
        start = (np.array(w_feed, dtype=np.float64), tuple(units))
        try:
            out, last = _rebuild_rows(pool, w_feed, units, ledger, pool_tag)
            pool._end_deferral(None if last is None else last["params"])
            pool._log_route("batched")
            return out
        except Exception as exc:
            pool._fall_back(snap, exc)  # re-raises a host fault; logs the reason
            w_feed, units = start
    return _rebuild_rows(pool, w_feed, units, ledger, pool_tag)[0]


def _rebuild_rows(pool, w_feed, units, ledger, pool_tag):
    last = None
    blocks, rows = {}, ledger.events()
    commits = rp.committed_sleeps(rows)  # a swap counts only if its sleep committed
    for row in rows:
        if row.get("kind") == rp.BLOCK_ROW:
            blocks[row["sha256"]] = rp.block_from_row(row)
            continue
        if row.get("kind") == rp.SWAP_ROW:
            if str(row.get("sleep_id")) in commits:  # uncommitted: rolled back
                rp.apply_swap(pool, row, blocks)
            continue
        if row.get("kind") not in ("join", "leave"):
            continue
        if "pool" not in row:  # an untagged row can never be told apart from another pool's
            raise ValueError(f"REFUSED: untagged {row['kind']} row for unit {row.get('unit_id')}")
        if row["pool"] != pool_tag:
            continue
        if row.get("params") is None:
            raise ValueError(f"REFUSED: join row for unit {row.get('unit_id')} has no params")
        last = row
        if row["kind"] == "leave":
            pool.apply_leave(row)
            continue
        w_feed, fed, j = _feed_column(pool, w_feed, units, row["unit_id"])
        if _column_crc(w_feed[:, j]) != row["retired_feed_crc"] or fed[j].sign != row["sign"]:
            raise ValueError(f"REFUSED: unit {row['unit_id']}'s born feed is not the one it left")
        pool.apply_join(row)
        w_feed, units = _retire_column(pool, w_feed, fed, j)
    return (pool, np.asarray(w_feed, dtype=np.float64), tuple(units)), last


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


def _refuse_live_home_swap(ledger):
    """THE one guard keyed on the live home (encoder-swap note r2.2, reviewer D's form pending C):
    no control or neuter swap there, ever; a transported swap there only after the journal is built,
    G9 keeps the copy form, and Luan approves the first live run. Today it refuses every swap there."""
    from snn_data_lake.substrate.home import assert_not_live_home

    if getattr(ledger, "_path", None) is None:  # an in-memory view: no lake to journal into
        raise ValueError(
            "REFUSED: an encoder swap journals into a lake-backed ledger; this has none"
        )
    try:
        assert_not_live_home(str(ledger._path))
    except Exception as e:
        raise ValueError(f"REFUSED: no encoder swap on the live home ({e})") from e


def journal_swap(pool, ledger, swap, *, sleep_id, pool_tag, block=None, recording_seed=None):
    """An encoder swap on a brain's reservoir (encoder-swap-joined-rows-DESIGN-DRAFT.md r2): drawn,
    checked by a dry apply, journaled write-ahead on the ONE grower's Ledger (the base block once as
    an IMMORTAL row keyed by sha256, then the swap row citing it), then applied. Joined rows are
    kept. REFUSED: the live home, a swap outside a sleep (`sleep_id` None), a second swap in one
    sleep, an untagged pool. A failed journal write leaves the encoder unswapped."""
    if type(pool) is not KernelLsmPool:
        raise ValueError("REFUSED: G1(c)'s hosted KernelLsmPool required")
    _refuse_live_home_swap(ledger)
    if sleep_id is None:
        raise ValueError("REFUSED: an encoder swap runs inside a sleep")
    if not pool_tag:
        raise ValueError("REFUSED: a swap row carries its pool's tag")
    rows = ledger.events()
    if any(
        r.get("kind") == rp.SWAP_ROW and r.get("pool") == pool_tag and r.get("sleep_id") == sleep_id
        for r in rows
    ):
        raise ValueError(f"REFUSED: sleep {sleep_id!r} already swapped the encoder once")
    row, base = rp.draw_swap(
        pool, swap, block=block, recording_seed=recording_seed, sleep_id=sleep_id
    )
    row["pool"] = pool_tag
    blocks = {row["block_sha256"]: base} if swap == "block" else {}
    rp.apply_swap(pool, row, blocks, dry=True)
    if swap == "block" and not any(
        r.get("kind") == rp.BLOCK_ROW and r.get("sha256") == row["block_sha256"] for r in rows
    ):
        ledger.record_event(rp.encoder_block_row(base))
    ledger.record_event(row)
    return rp.apply_swap(pool, row, blocks)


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


# ---- FEED-only pilot slice of the join contrast (moved from research/ for P4c) -------------------
# FEED-only slice of the join contrast's pilot (JOIN-CONTRAST-PREREG-DRAFT-1205.md, frozen
# sha256 a7c830b1...; amendment A1 proposed). NOT RUN: the grown unit's feed-column law (B2) is in
# debate, so `run_feed_seed` takes it as one injected function, and a missing law is REFUSED.
#
# One seed, one throwaway home, the posed path on F32's reset fork of THE reservoir:
# 1. bind problem A through CanonicalGrowthAdapter.for_brain, every unit id the source can emit
#    carrying its feed column (`feed_column(pool, seed, unit_id, sign)`) and return rows
#    (`return_rows(labels)`);
# 2. grow A with GrowthLoop over the adapter's own grown_source (G3's batch shape) until A is
#    solved or paused;
# 3. if A is solved, bind problem B (no growth) and teach it in the budget grid's steps, reading
#    B's held-out ("future") accuracy after each cumulative step, then A's held-out accuracy (the
#    guard) once at the end.
# A seed whose A is not solved reads `{"solved_a": False, ...}` and nothing else (amendment A1).
#
# Seeds: only the claimed pilot block (9960-9967) or a fixture seed the board marked;
# `run_feed_seed` does not check the board, its caller does.

PILOT_GRID = (25, 50, 100, 200, 400)  # the frozen budget grid (prereg r2 pre-pilot text)
PILOT_BATCH = 9  # G3's batch: 8 E + 1 I (grown_source's shape)
#: attempts the growth loop may make on A: one per admitted batch under the first budget, plus
#: a_max idle attempts; the schedule is frozen at bind and an attempt past its end is refused
PILOT_ATTEMPTS = -(-52 // PILOT_BATCH) + 3
#: unit ids that carry a projection: one whole PILOT_BATCH per attempt (grown_source's counter advances
#: per drawn candidate, admitted or not); a later id is refused by the adapter
#: (G9_PROJECTION_REQUIRED)
PILOT_MAX_UNIT_IDS = PILOT_ATTEMPTS * PILOT_BATCH


def _pilot_accuracy(reads):
    return sum(answer == label for answer, label in reads) / len(reads)


def _pilot_read(owner, problem, seed, split):
    from snn_data_lake.readout import taught_problems as tp

    actor = owner._g9_actors[problem.id]
    return _pilot_accuracy(
        tp.read_split(
            problem,
            seed,
            split,
            lambda episode: owner.read_part_d_episode(
                problem.id,
                episode,
                neuron_mask=[True] * len(actor.reader.learner.neurons),
                return_mask=[True] * (0 if actor.port is None else len(actor.port.rows)),
                return_neutered=False,
            ),
        )
    )


def _pilot_factory(owner, problem, seed):
    labels = list(owner.brain._ixn.responses)
    return {
        "problem_id": problem.id,
        "labels": labels,
        "seed": seed,
        "arm": "RSTDP_BRAIN",
        "population_origin": "born",
        "units": [],
        "birth_rows": [],
        "w_feed": [[] for _ in range(owner.reservoir.n)],
        "t_post_g": 15.0,
        "source_signs": {label: 1 for label in labels},
        "attachments": [],
        "out_eligible": [],
    }


def _pilot_bind(owner, problem, seed, projections, epochs):
    from snn_data_lake.growth.growth_loop import CanonicalGrowthAdapter

    schedule = tuple(
        tuple(tuple(episode) for episode in epoch) for epoch in problem.teach_epochs(seed, epochs)
    )
    return CanonicalGrowthAdapter.for_brain(
        owner,
        problem,
        factory=_pilot_factory(owner, problem, seed),
        teach_schedule=schedule,
        projections=projections,
    )


def pilot_unit_sign(ordinal):
    """The Dale sign grown_source gives the problem's candidate `ordinal` (0 = its first): every
    draw is one whole PILOT_BATCH and its LAST unit is the inhibitory one (growth_loop.grown_source, G3
    3.4)."""
    return -1 if ordinal % PILOT_BATCH == PILOT_BATCH - 1 else 1


def zero_return_rows(labels):
    """A2 item 4: a grown unit's return rows start at zero, one per label, each with its source's
    sign (_pilot_factory's source_signs: +1)."""
    return [{"source": label, "sign": 1, "weight": 0.0, "delay": 0} for label in labels]


def run_feed_pilot_seed(
    seed, *, feed_column, return_rows, problem_a, problem_b, epochs=400, site=None
):
    """DORMANT since the F5 lift (2026-12-15, f5-feed-column-lift-DESIGN-1215.md condition 6): its
    columns are keyed by lake unit id, not by join_law_ordinal.v1, so bind_engine refuses them
    (FEED_LAW_MISSING) on every home; revival = a dated amendment moving it to the ordinal law.
    Readings taken with it before then: "pytest only, before the F5 lift".
    The FEED arm on one seed (module docstring). `feed_column(pool, seed, unit_id, sign)` returns
    that unit's pool.n feed weights (the B2 law, A2: feed_readout.join_law_feed_column);
    `return_rows(labels)` its return rows (A2: zero_return_rows). REFUSED: no law given, or the A2
    floor guard fails on the bound pool."""
    from snn_data_lake.engine.brain import make_brain
    from snn_data_lake.growth.column_batch import K_PRIMARY
    from snn_data_lake.growth.grower import Grower
    from snn_data_lake.growth.growth_loop import BudgetValues, Ledger, make_admission
    from snn_data_lake.readout import taught_problems as tp
    from snn_data_lake.substrate import home

    if not callable(feed_column) or not callable(return_rows):
        raise ValueError("REFUSED: the feed-column law (B2) and the return rows must be given")
    site = site or {
        "site": (0.5 / 14, 1.5 / 4),
        "centre_um": (0.0, 0.0),
        "density_per_mm2": DENSITY_ASSUMED_PER_MM2,
    }
    with home.throwaway_home():
        owner = make_brain(seed=seed, persist=True)
        try:
            if owner._r2_fault is not None:
                raise RuntimeError(f"REFUSED: the brain booted with an R2 fault: {owner._r2_fault}")
            labels = list(owner.brain._ixn.responses)
            pool = owner.reservoir
            degrees = require_out_degree(pool)  # A2 item 2, before any seed reads
            ledger = Ledger(home.knowledge_path(), BudgetValues(first=tp.FIRST_BUDGET, beta=None))
            base = ledger.next_unit_id()  # ids are lake-unique (G9 R-KEY-UNIQUE)
            columns = {
                uid: feed_column(pool, seed, uid, pilot_unit_sign(uid - base))
                for uid in range(base, base + PILOT_MAX_UNIT_IDS)
            }
            records = {
                uid: feed_column_record(col, seed, uid, pool) for uid, col in columns.items()
            }
            projections = {
                str(uid): {"feed": [float(w) for w in col], "return": return_rows(labels)}
                for uid, col in columns.items()
            }
            adapter = _pilot_bind(owner, problem_a, seed, projections, epochs * PILOT_ATTEMPTS)
            # one-grower T6b/T6c: the loop is built by THE grower's one constructor (pose_arm), never
            # here; over_ledger is the percept-less grower G3's arm runners use on a throwaway lake.
            # BATCH9 at K_PRIMARY is PILOT_BATCH (8 E + 1 I)
            loop = Grower.over_ledger(ledger).pose_arm(
                adapter,
                problem_a.id,
                adapter.grown_source(ledger),
                unit_arm="BATCH9",
                k=K_PRIMARY,
                epochs=epochs,
                n_codes=problem_a.n_teach_codes(seed),
                admission=make_admission(seed=seed, **site),
                resolve_problem=lambda pid: pid == problem_a.id,
            )
            record = loop.run()
            # A2 condition 5, folds 1-3: checked here, before any result of the seed is opened; a
            # refusal excludes the seed from EVERY arm, named and counted (no admission follows
            # the join point, so no arm can refuse alone)
            try:
                for uid in (u.unit_id for u in adapter.segment if u.unit_id in records):
                    check_feed_record(records[uid], pool)
            except ValueError as refusal:
                return {"seed": seed, "excluded": "feed_structure", "reason": str(refusal)}
            out = {"seed": seed, "solved_a": record.state == "SOLVED", "state_a": record.state}
            out["units_a"] = len(adapter.segment)
            # disclosure 2026-12-05 (reviewer B): growth past the first admission is licensed by
            # the frozen-only certificate, so each seed records its number of admission batches
            out["admission_batches_a"] = len(
                {r["batch_id"] for r in ledger.units() if r["problem_id"] == problem_a.id}
            )
            # report only (reviewer D): what the certificate reads with the admitted units passed in
            from snn_data_lake.growth import capacity_certificate

            out["certificate_with_units_a"] = capacity_certificate.diagnose(
                adapter.learner, adapter._texts, adapter._labels, units=tuple(adapter.segment)
            ).kind
            out["expected_out_degree"] = degrees
            grown = [u.unit_id for u in adapter.segment if u.unit_id in columns]
            targets = {uid: int(np.count_nonzero(columns[uid])) for uid in grown}
            out["targets_per_unit"] = targets
            out["feed_records"] = {uid: records[uid] for uid in grown}
            # A2: a zero-target unit is counted, never redrawn; its seed leaves every paired FEED
            # comparison and is counted
            out["void_units"] = [uid for uid, t in targets.items() if t == 0]
            out["void_for_feed"] = bool(out["void_units"])
            if not out["solved_a"]:
                return out
            b = _pilot_bind(owner, problem_b, seed, {}, PILOT_GRID[-1])
            taught, curve = 0, {}
            for budget in PILOT_GRID:
                b.attempt(budget - taught)
                taught = budget
                curve[budget] = _pilot_read(owner, problem_b, seed, "future")
            out["b_future_by_budget"] = curve
            out["a_future"] = _pilot_read(owner, problem_a, seed, "future")
            return out
        finally:
            owner.close()
            del owner
            gc.collect()


#: amendment A3 r2 item 3: the screen's fixed candidate order (ii.xor excluded as A)
SCREEN_ORDER = ("c1d", "i.S0C1", "ac1d", "aii")


def screen_candidate(seed, problem):
    """Amendment A3 r2 item 2: the certificate-only screen of one candidate on one seed. A fresh
    throwaway home, the bare canonical learner, ONE direct call of the certificate with the arguments
    CanonicalGrowthAdapter passes at zero units (its taught items: the single epoch of
    teach_epochs(seed, 1) read by Reader(history=False); units=()). Never through the adapter, which
    accepts only ii.xor/ii.twin. No teaching, growth, admission or accuracy read. The adapter's item
    checks run first; a failure or any exception is an INELIGIBLE row with its reason. Returns the
    kind, whether a lift witness exists and its path."""
    from snn_data_lake.engine.brain import make_brain
    from snn_data_lake.growth import capacity_certificate
    from snn_data_lake.readout.taught_problems import Reader
    from snn_data_lake.substrate import home

    row = {"seed": seed, "problem": problem.id, "lift_witness": False, "witness_path": None}
    with home.throwaway_home():
        owner = make_brain(seed=seed, persist=True)
        try:
            learner = owner.brain._ixn
            (epoch,) = problem.teach_epochs(seed, 1)
            reader = Reader(learner, history=False)
            texts = tuple(reader.text(episode) for episode in epoch)
            labels = tuple(episode[-1].label for episode in epoch)
            # the adapter constructor's item checks, first (reviewer D)
            if (
                not texts
                or len(texts) != len(labels)
                or len(texts) != problem.n_teach_codes(seed)
                or len(set(texts)) != len(texts)
                or any(label not in learner.responses for label in labels)
            ):
                return {**row, "kind": "INELIGIBLE", "reason": "the adapter's item checks fail"}
            d = capacity_certificate.diagnose(learner, texts, labels, history_texts=None, units=())
            witness = getattr(d, "witness", None)
            return {
                **row,
                "kind": d.kind,
                "lift_witness": witness is not None,
                "witness_path": None if witness is None else witness.path,
            }
        except Exception as error:  # an ineligible row with its reason, never a missing row
            return {**row, "kind": "INELIGIBLE", "reason": repr(error)}
        finally:
            owner.close()
            del owner
            gc.collect()


#: A3 r2 item 2: the screen runs on exactly the eight pilot seeds
SCREEN_SEEDS = tuple(range(9960, 9968))
#: A3 r2 item 3: these may be A only after a C16-form port control passes on fixture seeds
PORT_CONTROL_OWED = frozenset({"ac1d", "aii"})
#: A3 r2 item 4: B follows A (aii's B is its own amendment)
B_OF = {"c1d": "ac1d", "ac1d": "c1d", "i.S0C1": "i.S0C0"}


def screen_pick(rows_by_candidate):
    """Amendment A3 r2 item 3: the first candidate, in SCREEN_ORDER, that reads CAPACITY or
    STATE+CAPACITY with a lift witness on each of the eight SCREEN_SEEDS (STATE alone does not
    count; DATA on any seed excludes it). REFUSED: a candidate screened on any other seed set.
    Returns (id, port_control_owed) or (None, False) when no candidate is eligible; a pick with
    port_control_owed True may not become A until its C16-form port control passes."""
    for pid in SCREEN_ORDER:
        rows = rows_by_candidate.get(pid)
        if rows is None:
            continue
        if sorted(r["seed"] for r in rows) != list(SCREEN_SEEDS):
            raise ValueError(f"REFUSED: {pid} was not screened on exactly {SCREEN_SEEDS}")
        if all(r["kind"] in ("CAPACITY", "STATE+CAPACITY") and r["lift_witness"] for r in rows):
            return pid, pid in PORT_CONTROL_OWED
    return None, False


def screen_report(rows_by_candidate):
    """Report only (C, A3 r2): every candidate's kinds per seed, plus the reading note that a
    delayed-cue candidate reading DATA on all eight seeds is "not readable without history through
    this reader" (the screen reads with history=False, as the adapter does), not a contradiction in
    the problem. Has no effect on screen_pick."""
    out = {}
    for pid, rows in rows_by_candidate.items():
        kinds = [
            "DATA (history absent)" if r["kind"] == "DATA" else r["kind"]
            for r in sorted(rows, key=lambda r: r["seed"])
        ]
        note = None
        if pid.startswith("i.") and kinds and all(k == "DATA (history absent)" for k in kinds):
            note = "not readable without history through this reader"
        out[pid] = {"kinds": kinds, "note": note}
    return out


# ---- join contrast rung 5a: pool level on continuous streams (JOIN-POOL-CONTRAST-PLAN-DRAFT r2) -----
#: D3's E1 harness (PR 34 docs/handoff/d3/e1_run.py at 57448fdd, file sha256 2674cd2f...ce02850):
#: its capacity function and its rank1/multi stream law are copied by name below
E1_TICKS, E1_DELAYS, E1_RIDGE, E1_CH = 600, 5, 1e-2, 4
POOL_M = 32  # plan r2 section 2: m stands at 32 (P8 axis; a powered null owes m = 320)
POOL_ARMS = ("BASE", "JOIN", "ISOLATED", "BORN_LARGE")


def e1_capacity(raster, ys):
    """D3 E1's memory capacity (copied by name): ridge readout over the raster plus a bias, delays
    1..5, train first half / test second half, summed r^2 over target channels."""
    half = len(ys) // 2
    feats = np.hstack([raster.astype(float), np.ones((len(ys), 1))])
    total = 0.0
    for j in range(ys.shape[1]):
        for d in range(1, E1_DELAYS + 1):
            x_tr, y_tr = feats[d:half], ys[: half - d, j]
            x_te, y_te = feats[half + d :], ys[half : len(ys) - d, j]
            w = np.linalg.solve(x_tr.T @ x_tr + E1_RIDGE * np.eye(x_tr.shape[1]), x_tr.T @ y_tr)
            pred = x_te @ w
            r = np.corrcoef(pred, y_te)[0, 1] if np.std(pred) > 0 else 0.0
            total += float(r * r) if np.isfinite(r) else 0.0
    return total


def _join_rows(seed, m):
    """The m appended units' (sign, join seed, encoder row): G3's batch-shape signs, join seeds keyed
    by (seed, i), encoder rows by the prefix-stable seed law w_in(recording seed, 256 + m)."""
    from snn_data_lake.engine.brain import reservoir_recording_seed
    from snn_data_lake.reservoir import recurrent_pool as rp

    rows = rp.w_in(reservoir_recording_seed(seed), rp.N + m)[rp.N :]
    return [(pilot_unit_sign(i), int(seed) * 1000 + i, rows[i]) for i in range(m)]


POOL_CONTROLS = ("ZERO_REC",)  # amendment A1 item 1: BASE with every recurrent weight zeroed
POOL_GAINS = (0.1, 0.3, 1.0, 3.0, 10.0)  # D3 E1's GAINS; capacities are averaged over them per seed
PLANT_PERMUTE = (0.25, 0.5, 1.0)  # A1 item 2 (i): fraction of born columns permuted in time
PLANT_MECH = (0.125, 0.25, 0.5, 1.0)  # A1 item 2 (ii): fraction of entries into born units zeroed
PLANT_SCALE = (4.0, 16.0, 64.0)  # A1 item 2 (iii): retargeted entries scaled (report-only)


def _recompile(pool):
    pool._syn = pool._compile(pool.pre, pool.w)
    pool._start()


def pool_arm(seed, arm, m=POOL_M, *, plant=None):
    """One throwaway pool of rung 5a (plan r2 section 2); the brain's own pool is never an arm.
    BASE: make_reservoir(seed). JOIN: m joins by the pool's join law. ISOLATED: the same m units
    and rows with no recurrent synapses in or out (no retargeting, their own entries at weight 0).
    BORN_LARGE: a fresh factory draw at n = 256 + m with the same encoder rows. ZERO_REC: BASE with
    every recurrent weight zeroed (amendment A1 item 1). `plant` (JOIN only, A1 item 2):
    ("mech", f) zeroes each recurrent entry into units 0..255 whose keyed coin
    default_rng([seed, 2, 0]) falls below f (nested doses), after the m joins; ("scale", x) scales
    every retargeted entry by x."""
    from snn_data_lake.engine.brain import make_reservoir, reservoir_recording_seed
    from snn_data_lake.instruments.g5_readout_cells import PD_POOL_CONFIG
    from snn_data_lake.reservoir import recurrent_pool as rp

    if arm not in POOL_ARMS + POOL_CONTROLS:
        raise ValueError(f"REFUSED: unknown arm {arm!r}")
    if plant is not None and (arm != "JOIN" or plant[0] not in ("mech", "scale")):
        raise ValueError(f"REFUSED: plant {plant!r} on arm {arm!r}")
    if arm == "BORN_LARGE":
        rec = reservoir_recording_seed(seed)
        config = rp.canonical("lsm", PD_POOL_CONFIG)
        _, pre, weights = rp._lsm_draw(
            rp.realization_seed("lsm", rec), rp.N + m, config["k"], config["w"]
        )
        return rp.POOLS["lsm"](
            pre, weights, config, "carried", rp.w_in(rec, rp.N + m), window=0, s_settle=rp.S_SETTLE
        )
    pool = make_reservoir(seed)
    if arm == "ZERO_REC":
        pool.w[:] = 0.0
        _recompile(pool)
    if arm in ("BASE", "ZERO_REC"):
        return pool
    cells = []
    for sign, join_seed, row in _join_rows(seed, m):
        record = pool.draw_join(sign, join_seed, row)
        if arm == "ISOLATED":
            record = {
                **record,
                "retargeted": [],
                "prior": [],
                "w_row": [0.0] * len(record["w_row"]),
            }
        cells += record["retargeted"]
        pool.apply_join(record)
    if plant is not None:
        kind, dose = plant
        if kind == "mech":
            coin = np.random.default_rng([int(seed), 2, 0]).random((rp.N, pool.w.shape[1]))
            pool.w[: rp.N][coin < dose] = 0.0
        else:
            for i, c in {tuple(cell) for cell in cells}:  # a cell retargeted twice scales once
                pool.w[i, c] *= dose
        _recompile(pool)
    return pool


def pool_stream(seed, name, pool, n=E1_TICKS):
    """D3 E1's rank1/multi law (copied by name) on this arm's own encoder: patterns drawn as 64-dim
    inputs from default_rng(seed * 1000 + 17), drive_t = sum_j y[t, j] drive(w_in_arm, pattern_j).
    The arm's encoder is prefix-stable, so BASE's drive is E1's exactly. Returns (inputs, ys)."""
    from snn_data_lake.reservoir import recurrent_pool as rp

    rng = np.random.default_rng(int(seed) * 1000 + 17)
    nch = 1 if name == "rank1" else E1_CH
    pats = [rp.drive(pool.w_in, rng.random(rp.N_IN)) for _ in range(nch)]
    ys = rng.random((n, nch))
    return [sum(ys[t, j] * pats[j] for j in range(nch)) for t in range(n)], ys


def pool_raster(pool, inputs, kind, gain=1.0):
    """One pool tick per input times the gain (kind "drive": pool.step; "wake": pool.percept), as
    E1's run(); a (ticks, n) raster."""
    out = []
    for x in inputs:
        gx = gain * x
        out.append(np.asarray(pool.percept(gx) if kind == "wake" else pool.step(gx)) > 0)
    return np.array(out)


def permuted_born_columns(raster, seed, fraction):
    """Plant (i): the first round(fraction * 256) born columns of a keyed column order
    (default_rng([seed, 1, 0])), each permuted in time by default_rng([seed, 1, 1 + column])."""
    from snn_data_lake.reservoir import recurrent_pool as rp

    out = raster.copy()
    order = np.random.default_rng([int(seed), 1, 0]).permutation(rp.N)
    for col in order[: round(fraction * rp.N)]:
        out[:, col] = out[
            np.random.default_rng([int(seed), 1, 1 + int(col)]).permutation(len(out)), col
        ]
    return out


def _digest(raster):
    return zlib.crc32(np.packbits(raster).tobytes())


def pool_cell(seed, arm, name, inputs=None, ys=None, *, m=POOL_M, plant=None, permute=False):
    """One (stream, seed, arm) cell of rung 5a at the five gains, a fresh pool per gain as in E1:
    MC over the whole raster and over units 0..255, rate and silent fraction, each per gain and
    averaged over gains ("mc", "mc_born", "rate", "silent"); "digest" is the gain-1.0 raster's.
    rank1/multi build their own stream; wake takes the recorded percepts and targets. `permute`
    (JOIN, no plant) adds plant (i)'s mc_born at each dose."""
    from snn_data_lake.reservoir import recurrent_pool as rp

    per = {k: [] for k in ("mc", "mc_born", "rate", "silent", "digest")}
    perm = {f: [] for f in PLANT_PERMUTE} if permute else None
    for g in POOL_GAINS:
        pool = pool_arm(seed, arm, m, plant=plant)
        if name in ("rank1", "multi"):
            inputs, ys = pool_stream(seed, name, pool)
            kind = "drive"
        else:
            kind = "wake"
        raster = pool_raster(pool, inputs, kind, g)
        per["mc"].append(e1_capacity(raster, ys))
        per["mc_born"].append(e1_capacity(raster[:, : rp.N], ys))
        per["rate"].append(float(raster.mean()))
        per["silent"].append(float(np.mean(~raster.any(axis=0))))
        per["digest"].append(_digest(raster))
        if permute:
            for f in PLANT_PERMUTE:
                perm[f].append(e1_capacity(permuted_born_columns(raster[:, : rp.N], seed, f), ys))
    cell = {
        "seed": seed,
        "arm": arm,
        "stream": name,
        "m": 0 if arm in ("BASE", "ZERO_REC") else m,
        "plant": list(plant) if plant else None,
        "gains": list(POOL_GAINS),
        **{f"{k}_by_gain": v for k, v in per.items()},
        **{k: float(np.mean(per[k])) for k in ("mc", "mc_born", "rate", "silent")},
        "digest": per["digest"][POOL_GAINS.index(1.0)],
    }
    if permute:
        cell["permute_mc_born"] = {str(f): float(np.mean(v)) for f, v in perm.items()}
        cell["permute_mc_born_by_gain"] = {str(f): v for f, v in perm.items()}
    return cell


def raw_input_cell(seed, name, inputs=None, ys=None):
    """A1 item 1: the same capacity readout on the stream's own drive vectors (no pool), at the five
    gains and averaged, printed beside the zeroed-recurrence capacity."""
    if name in ("rank1", "multi"):
        inputs, ys = pool_stream(seed, name, pool_arm(seed, "BASE", 0))
    x = np.asarray(inputs, dtype=float)
    mcs = [e1_capacity(g * x, ys) for g in POOL_GAINS]
    return {
        "seed": seed,
        "arm": "RAW_INPUT",
        "stream": name,
        "mc": float(np.mean(mcs)),
        "mc_by_gain": mcs,
    }


POOL_MARGIN, POOL_ALPHA, POOL_POWER, POOL_CAP = 0.10, 0.025, 0.8, 106  # plan r2 sections 4-5
POOL_FLOOR, POOL_MARGIN_FRACTION, POOL_SD_UPPER = 8, 0.10, 0.80  # amendment A1 items 4-5
WAKE_PERCEPTS = 4800  # plan r2 section 5 (d): wake runs at 4,800 percepts from the start


def wake_stream(seed, n=WAKE_PERCEPTS):
    """D3 E1's wake stream (copied by name from e1_run.wake_percepts / stream("wake")): the brain's
    default wake percepts recorded from a throwaway brain (never replayed into its own pool),
    targets = the first 4 principal components fitted on the training half. Returns (percepts,
    targets, note); fewer than n percepts within the tick cap is WAKE_SHORT (no targets)."""
    from snn_data_lake.engine.brain import make_brain
    from snn_data_lake.substrate import home

    cap = 6000 * n // E1_TICKS  # E1's brain-tick cap, scaled with the length
    with home.throwaway_home():
        b = make_brain(seed=seed, persist=False)
        got, orig = [], b.reservoir.percept

        def percept(x, _o=orig):
            got.append(np.array(x, dtype=np.float64))
            return _o(x)

        b.reservoir.percept = percept
        ticks = 0
        try:
            while len(got) < n and ticks < cap:
                b.clock.phase = 0.25
                b.tick()
                ticks += 1
        finally:
            b.close()
    if len(got) < n:
        return None, None, {"WAKE_SHORT": True, "percepts": len(got), "brain_ticks": ticks}
    xs = np.array(got[:n])
    half = n // 2
    mu = xs[:half].mean(0)
    _, _, vt = np.linalg.svd(xs[:half] - mu, full_matrices=False)
    return xs, (xs - mu) @ vt[:E1_CH].T, {"brain_ticks": ticks}


def _t_bound(diffs, alpha, upper):
    from scipy import stats

    d = np.asarray(diffs, dtype=float)
    se = float(d.std(ddof=1)) / np.sqrt(len(d)) if len(d) > 1 else float("inf")
    q = float(stats.t.ppf(1 - alpha, len(d) - 1)) if len(d) > 1 else float("inf")
    return float(d.mean()) + (q * se if upper else -q * se)


def harm_label(d, margin, *, guard_breach=False, alpha=POOL_ALPHA):
    """Amendment A1 item 3, tested in this order on paired differences d (treated - BASE): guard
    breach = HARM; one-sided upper bound below -margin = HARM; upper bound below 0 with the lower
    bound above -margin = LOSS WITHIN MARGIN (owes an m = 320 read before any live-join ask);
    lower bound above -margin (upper bound not below 0) = NO-HARM; otherwise NOT SHOWN."""
    if len(d) < 2:
        raise ValueError(f"REFUSED: {len(d)} paired seeds")
    if guard_breach:
        return "HARM"
    lo, hi = _t_bound(d, alpha, upper=False), _t_bound(d, alpha, upper=True)
    if hi < -margin:
        return "HARM"
    if hi < 0 and lo > -margin:
        return "LOSS WITHIN MARGIN"
    if lo > -margin:
        return "NO-HARM"
    return "NOT SHOWN"


def _pairs(cells, stream, arm, plant, m=POOL_M):
    by = {}
    for c in cells:
        if c.get("stream") != stream or "mc" not in c:
            continue
        if c["arm"] == "BASE" and not c.get("plant"):
            by.setdefault(c["seed"], {})["BASE"] = c
        elif (
            c["arm"] == arm
            and (c.get("plant") or None) == (list(plant) if plant else None)
            and c.get("m", POOL_M) in (0, m)  # report cells at another m never enter a paired read
        ):
            by.setdefault(c["seed"], {})["T"] = c
    return [v for _, v in sorted(by.items()) if set(v) == {"BASE", "T"}]


def _guard_breach(base, t):
    return bool(
        not 0.5 * base["rate"] <= t["rate"] <= 2.0 * base["rate"]
        or t["silent"] - base["silent"] > 0.10
    )


def _at(cell, key, gain):
    return cell[key] if gain is None else cell[f"{key}_by_gain"][POOL_GAINS.index(gain)]


def pool_h_reading(
    cells,
    stream,
    margin,
    *,
    arm="JOIN",
    plant=None,
    measure="mc_born",
    m=POOL_M,
    gain=None,
    guard_per_gain=False,
):
    """H (or a plant / the precondition) on one stream over paired seeds: d = arm's `measure` -
    BASE's MC. Returns the capacity-only label ("capacity_label", item 3 without the guard; the
    precondition and plant reds are judged on it), the guard result ("guard": breach on the five-gain
    means of rate and silent fraction, JOIN and its plants only; ZERO_REC is read on MC alone), the
    H label with the guard first ("label"), where a HARM came from ("harm_from": "guard", "MC" or
    None), and per seed and gain the rate and silent fraction of both arms with any per-gain breach
    (report-only: a breach at one gain can hide in a mean dominated by gain 10). `m` names the
    treated arm's m; `gain` reads one gain's MC in place of the five-gain mean (m = 320 line item
    2); `guard_per_gain` makes a breach at any gain binding (m = 320 line item 6)."""
    pairs = _pairs(cells, stream, arm, plant, m)
    guarded = arm == "JOIN"
    d = [_at(v["T"], measure, gain) - _at(v["BASE"], "mc", gain) for v in pairs]
    cap = harm_label(d, margin)
    by_gain = []
    for v in pairs:
        b, t = v["BASE"], v["T"]
        for g, br, tr, bs, ts in zip(
            b.get("gains", []),
            b.get("rate_by_gain", []),
            t.get("rate_by_gain", []),
            b.get("silent_by_gain", []),
            t.get("silent_by_gain", []),
            strict=False,
        ):
            by_gain.append(
                {
                    "seed": b["seed"],
                    "gain": g,
                    "rate_base": br,
                    "rate": tr,
                    "silent_base": bs,
                    "silent": ts,
                    "breach": guarded
                    and _guard_breach({"rate": br, "silent": bs}, {"rate": tr, "silent": ts}),
                }
            )
    breach = guarded and any(_guard_breach(v["BASE"], v["T"]) for v in pairs)
    if guard_per_gain:
        breach = breach or any(g["breach"] for g in by_gain)
    harm_from = "guard" if breach else ("MC" if cap == "HARM" else None)
    return {
        "d": d,
        "capacity_label": cap,
        "guard": breach,
        "label": "HARM" if breach else cap,
        "harm_from": harm_from,
        "guard_by_gain": by_gain,
        **_bounds(d),
    }


def pool_h_by_gain(cells, stream, margin, m=POOL_M):
    """Confirmatory pre-data item 7 (report-only): H's d = JOIN mc_born - BASE mc at each gain
    separately, with its bounds and capacity label against the same margin."""
    pairs = _pairs(cells, stream, "JOIN", None, m)
    out = {}
    for i, g in enumerate(POOL_GAINS):
        d = [v["T"]["mc_born_by_gain"][i] - v["BASE"]["mc_by_gain"][i] for v in pairs]
        out[str(g)] = {"label": harm_label(d, margin), **_bounds(d)}
    return out


def _bounds(d, alpha=POOL_ALPHA):
    from scipy import stats

    n = len(d)
    sd = float(np.std(d, ddof=1))
    mde = float((stats.t.ppf(1 - alpha, n - 1) + stats.t.ppf(POOL_POWER, n - 1)) * sd / np.sqrt(n))
    return {
        "mean": float(np.mean(d)),
        "lo": _t_bound(d, alpha, upper=False),
        "hi": _t_bound(d, alpha, upper=True),
        "sd": sd,
        "mde": mde,
        "n": n,
    }


def pool_permute_reading(cells, stream, margin, fraction, m=POOL_M, gain=None):
    """Plant (i): d = JOIN's mc_born with `fraction` of born columns permuted in time - BASE's MC
    (five-gain means, or one gain's values when `gain` is given)."""
    pairs = _pairs(cells, stream, "JOIN", None, m)
    if gain is None:
        d = [v["T"]["permute_mc_born"][str(fraction)] - v["BASE"]["mc"] for v in pairs]
    else:
        i = POOL_GAINS.index(gain)
        d = [
            v["T"]["permute_mc_born_by_gain"][str(fraction)][i] - v["BASE"]["mc_by_gain"][i]
            for v in pairs
        ]
    return {"d": d, "label": harm_label(d, margin), **_bounds(d)}


def pool_margin(base_mcs, stream):
    """A1 item 4: 10% of BASE's five-gain mean MC on the stream (re-run pilot BASE arm only), never
    looser than 0.10 on rank1 and multi. Returns (margin, margin as a fraction of BASE's MC)."""
    mc = float(np.mean(base_mcs))
    margin = POOL_MARGIN_FRACTION * mc
    if stream in ("rank1", "multi"):
        margin = min(margin, POOL_MARGIN)
    return margin, (margin / mc if mc > 0 else float("inf"))


def sd_upper(sd, n_pilot, level=POOL_SD_UPPER):
    """A1 item 5: the one-sided upper `level` confidence bound of an SD from n_pilot seeds,
    sd * sqrt((n - 1) / chi2_(1 - level)(n - 1)); x1.73 at four seeds, x1.35 at eight."""
    from scipy import stats

    return float(sd * np.sqrt((n_pilot - 1) / stats.chi2.ppf(1 - level, n_pilot - 1)))


def _n_for(sd, margin, power, alpha):
    from scipy import stats

    n = 2
    for _ in range(100):
        z = stats.t.ppf(1 - alpha, n - 1) + stats.t.ppf(power, n - 1)
        nxt = max(2, int(np.ceil((z * sd / margin) ** 2)))
        if nxt == n:
            break
        n = nxt
    return n


def pool_c1_reading(diffs, *, margin=POOL_MARGIN, alpha=POOL_ALPHA):
    """Plan r2 C1 (JOIN vs ISOLATED on MC), whose n is set by H's sizing: its minimum detectable
    effect at the final n, (t_(1-alpha) + t_power) * sd / sqrt(n), is printed and compared with the
    margin. Two-sided t at alpha per side: DIFFERENT when the CI excludes 0; otherwise a powered
    NULL only when the detectable effect is at most the margin, else INCONCLUSIVE."""
    d = np.asarray(diffs, dtype=float)
    if len(d) < 2:
        raise ValueError(f"REFUSED: C1 has {len(d)} paired seeds")
    b = _bounds(d, alpha)
    if b["lo"] > 0 or b["hi"] < 0:
        label = "DIFFERENT"
    else:
        label = "NULL (powered)" if b["mde"] <= margin else "INCONCLUSIVE"
    return {"mean": b["mean"], "lo": b["lo"], "hi": b["hi"], "mde": b["mde"], "label": label}


def pool_sizing(sd_h, sd_c1, margins, n_pilot, *, alpha=POOL_ALPHA, cap=POOL_CAP):
    """Plan r2 section 5 with amendment A1 item 5. Per stream: H's paired non-inferiority n at
    one-sided alpha, per-stream power 0.8^(1/S) over the S sized streams, on the upper 80% bound of
    the pilot SD, assuming a true difference of 0 (disclosed); a stream over the cap is REPORT_ONLY
    and leaves S (repeated until stable). n is then raised until C1's detectable effect (also on its
    upper-bound SD) is inside each sized stream's margin; if that passes the cap, C1 is INCONCLUSIVE
    by design and n stays at H's. One n for all streams (same seeds), floor 8. Returns
    {"per_stream": {stream: n or "REPORT_ONLY"}, "n": n or None, "c1": None or "INCONCLUSIVE",
    "rung": None or "INCONCLUSIVE"}."""
    up_h = {k: sd_upper(v, n_pilot) for k, v in sd_h.items()}
    up_c1 = {k: sd_upper(v, n_pilot) for k, v in sd_c1.items()}
    sized = set(up_h)
    while True:
        power = POOL_POWER ** (1 / max(len(sized), 1))
        need = {k: max(POOL_FLOOR, _n_for(up_h[k], margins[k], power, alpha)) for k in sized}
        over = {k for k, n in need.items() if n > cap}
        if not over:
            break
        sized -= over
    per = {k: (need[k] if k in sized else "REPORT_ONLY") for k in sd_h}
    if not sized:
        return {"per_stream": per, "n": None, "c1": None, "rung": "INCONCLUSIVE"}
    n = max(need.values())
    n_c1 = max(_n_for(up_c1[k], margins[k], POOL_POWER, alpha) for k in sized)
    if n_c1 > cap:
        return {"per_stream": per, "n": n, "c1": "INCONCLUSIVE", "rung": None}
    return {"per_stream": per, "n": max(n, n_c1), "c1": None, "rung": None}


def pool_host():
    """A1 item 6: the host line written first in every record (as E1's host())."""
    import os
    import platform
    import sys
    import sysconfig

    return {
        "host": {
            "python": sys.version.split()[0],
            "gil_disabled": sysconfig.get_config_var("Py_GIL_DISABLED"),
            "machine": platform.machine(),
            "processor": platform.processor() or platform.platform(),
            "numpy": np.__version__,
            "blas_threads": {
                k: os.environ.get(k)
                for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS")
            },
            "gains": list(POOL_GAINS),
        }
    }


POOL_REPORT_M = 320  # confirmatory item 6: JOIN and ISOLATED at m = 320, report-only spread


def pool_seed_cells(
    seed, *, m=POOL_M, streams=("rank1", "multi", "wake"), report_m=(), plants=True
):
    """Every rung 5a cell of one seed (amendment A1): per stream BASE, JOIN (with plant (i) doses),
    ISOLATED, BORN_LARGE, ZERO_REC, the raw-input readout, plant (ii) at each dose and plant (iii)
    at each scale, all at the five gains; `report_m` adds JOIN and ISOLATED at those m
    (report-only; paired reads skip them); plants=False drops plants (ii)/(iii). Wake is recorded once (4,800 percepts) and shared by every
    arm; a WAKE_SHORT seed returns its note in place of the wake cells. Runs only on seeds the
    caller took from the board."""
    cells = []
    for name in streams:
        xs = ys = None
        if name == "wake":
            xs, ys, note = wake_stream(seed)
            if xs is None:
                cells.append({"seed": seed, "stream": "wake", **note})
                continue
            xs = list(xs)
        for arm in POOL_ARMS + POOL_CONTROLS:
            cells.append(pool_cell(seed, arm, name, xs, ys, m=m, permute=arm == "JOIN"))
        cells.append(raw_input_cell(seed, name, xs, ys))
        for plant in [("mech", f) for f in PLANT_MECH] + [("scale", x) for x in PLANT_SCALE]:
            if plants:
                cells.append(pool_cell(seed, "JOIN", name, xs, ys, m=m, plant=plant))
        for big in report_m:
            for arm in ("JOIN", "ISOLATED"):
                cells.append(pool_cell(seed, arm, name, xs, ys, m=big))
    return cells


# Retention dose read (docs/handoff/join-dose/DOSE-READ-PREDATA-DRAFT-1211.md r1, signed by C+D)
DOSE_MARKS = (256, 320, 384, 512, 768, 1024)  # section 2: 256 = pre-join; 1,024 = JOIN_GROWTH_LIMIT
DOSE_CELLS = (512, 1024)  # section 4: co-primary marks
DOSE_STREAMS = ("rank1", "multi")
DOSE_HARM_ALPHA = POOL_ALPHA / 4  # section 4, C+D fold b: Bonferroni over the four cells
DOSE_COL_E = 8  # section 2: COL's 8:1 sign mix (grown_code.column_latencies)
DOSE_NAMED_GAIN = 1.0  # erratum 2026-12-11 (C+D item 2): input gain 1.0, report-only; not "g = 4"
DOSE_RATE_QUANTILES = (0.0, 0.1, 0.5, 0.9, 1.0)  # C+D item 4: joiner firing-rate distribution


def dose_sign(j):
    """Section 2: unit j's sign under COL's batch, k = 8 E units to one I unit, from unit 256."""
    from snn_data_lake.reservoir import recurrent_pool as rp

    return -1 if (j - rp.N) % (DOSE_COL_E + 1) == DOSE_COL_E else 1


def e1_fit(raster, ys):
    """e1_capacity's training half alone: the ridge weights per (channel, delay), to be frozen."""
    half = len(ys) // 2
    feats = np.hstack([raster.astype(float), np.ones((len(ys), 1))])
    fit = {}
    for j in range(ys.shape[1]):
        for d in range(1, E1_DELAYS + 1):
            x_tr, y_tr = feats[d:half], ys[: half - d, j]
            fit[j, d] = np.linalg.solve(
                x_tr.T @ x_tr + E1_RIDGE * np.eye(x_tr.shape[1]), x_tr.T @ y_tr
            )
    return fit


def e1_score(raster, ys, fit):
    """e1_capacity's test half with frozen weights: summed r^2 (e1_score(r, y, e1_fit(r, y)) is
    e1_capacity(r, y), a red pins it)."""
    half = len(ys) // 2
    feats = np.hstack([raster.astype(float), np.ones((len(ys), 1))])
    total = 0.0
    for (j, d), w in fit.items():
        pred = feats[half + d :] @ w
        y_te = ys[half : len(ys) - d, j]
        r = np.corrcoef(pred, y_te)[0, 1] if np.std(pred) > 0 else 0.0
        total += float(r * r) if np.isfinite(r) else 0.0
    return total


def dose_snapshots(seed, *, coin, wrap=None, marks=DOSE_MARKS):
    """Section 2: the born pool make_reservoir(seed) grown by seed-law joins (join seed
    seed * 10^4 + j, encoder row w_in(recording seed, j + 1)[j], prefix-stable, COL sign) to the
    last mark; an unstepped copy at each mark (a fresh pool per gain is a copy of it). `coin` False
    is NOCOIN; `wrap(pool)` is the tests' plant hook. Returns ({mark: pool}, join meta); a join with
    law_met false is counted by name (section 3 voids the seed)."""
    import copy

    from snn_data_lake.engine.brain import make_reservoir, reservoir_recording_seed
    from snn_data_lake.reservoir import recurrent_pool as rp

    pool = make_reservoir(seed)
    if wrap is not None:
        pool = wrap(pool)
    rows = rp.w_in(reservoir_recording_seed(seed), max(marks))
    snaps, meta = {}, {"law_not_met": [], "retargeted_by_mark": {}}
    total = 0
    for j in range(rp.N, max(marks) + 1):
        if j in marks:
            snaps[j] = copy.deepcopy(pool)
            meta["retargeted_by_mark"][str(j)] = total
        if j == max(marks):
            break
        record = pool.draw_join(dose_sign(j), int(seed) * 10**4 + j, rows[j], coin=coin)
        if not record["law_met"]:
            meta["law_not_met"].append(j)
        total += len(record["retargeted"])
        pool.apply_join(record)
    return snaps, meta


def dose_born(seed, streams=DOSE_STREAMS):
    """Section 2: Z's readout fitted ONCE per (stream, gain) on the born pool's raster over units
    0..255, training half; MC_Z(born) on the held-out half. Returns (born cells, fits, rasters)."""
    from snn_data_lake.engine.brain import make_reservoir
    from snn_data_lake.reservoir import recurrent_pool as rp

    cells, fits, rasters = [], {}, {}
    for name in streams:
        mcs, digests = [], []
        for g in POOL_GAINS:
            pool = make_reservoir(seed)
            inputs, ys = pool_stream(seed, name, pool)
            born = pool_raster(pool, inputs, "drive", g)[:, : rp.N]
            fits[name, g], rasters[name, g] = e1_fit(born, ys), born
            mcs.append(e1_score(born, ys, fits[name, g]))
            digests.append(_digest(born))
        cells.append(
            {
                "seed": seed,
                "arm": "BORN",
                "stream": name,
                "gains": list(POOL_GAINS),
                "mc_by_gain": mcs,
                "mc": float(np.mean(mcs)),
                "digest_by_gain": digests,
            }
        )
    return cells, fits, rasters


def dose_arm(seed, arm, snaps, meta, fits, rasters, streams=DOSE_STREAMS, raster_plant=None):
    """One arm's cells: at each mark and gain, a copy of the mark's pool runs the stream (built from
    that pool's encoder; born rows are prefix-stable), and the frozen born readout reads units
    0..255 on the held-out half; spike differences against the born raster are counted, and the
    joiners' firing rates are reported as quantiles DOSE_RATE_QUANTILES (C+D item 4, report).
    Refit-recovery read r1 (REFIT-RECOVERY-PREDATA-DRAFT-1211.md): the same raster also gives the
    refit cells, E1's capacity refit on units 0..255 ("mc_refit") and on every unit
    ("mc_refit_all", report). `raster_plant(raster, seed)` (the tests' raster-level plants) edits
    the whole raster before every read."""
    import copy

    from snn_data_lake.reservoir import recurrent_pool as rp

    cells = []
    for name in streams:
        for mark, snap in sorted(snaps.items()):
            mcs, diffs, rates, refit, refit_all = [], [], [], [], []
            for g in POOL_GAINS:
                pool = copy.deepcopy(snap)
                inputs, ys = pool_stream(seed, name, pool)
                full = pool_raster(pool, inputs, "drive", g)
                if raster_plant is not None:
                    full = raster_plant(full, seed)
                born = full[:, : rp.N]
                mcs.append(e1_score(born, ys, fits[name, g]))
                refit.append(e1_capacity(born, ys))
                refit_all.append(e1_capacity(full, ys))
                diffs.append(int(np.count_nonzero(born != rasters[name, g])))
                joiner = full[:, rp.N :].mean(axis=0)
                rates.append(
                    None
                    if joiner.size == 0
                    else [float(q) for q in np.quantile(joiner, DOSE_RATE_QUANTILES)]
                )
            cells.append(
                {
                    "seed": seed,
                    "arm": arm,
                    "stream": name,
                    "n": mark,
                    "gains": list(POOL_GAINS),
                    "mc_by_gain": mcs,
                    "mc": float(np.mean(mcs)),
                    "spike_diff_by_gain": diffs,
                    "joiner_rate_quantiles_by_gain": rates,
                    "mc_refit_by_gain": refit,
                    "mc_refit": float(np.mean(refit)),
                    "mc_refit_all_by_gain": refit_all,
                    "mc_refit_all": float(np.mean(refit_all)),
                    "retargeted": meta["retargeted_by_mark"][str(mark)],
                    "law_not_met": meta["law_not_met"],
                }
            )
    return cells


def dose_seed(seed, arms=(("COIN", True, None), ("NOCOIN", False, None))):
    """Every cell of one seed: (born cells, arm cells). `arms` = (name, coin, wrap) triples, or
    (name, coin, wrap, raster_plant); the pilots add the tests' plants. Runs only on seeds the
    caller took from the board."""
    born, fits, rasters = dose_born(seed)
    cells = []
    for name, coin, wrap, *plant in arms:
        snaps, meta = dose_snapshots(seed, coin=coin, wrap=wrap)
        cells += dose_arm(seed, name, snaps, meta, fits, rasters, raster_plant=(plant or [None])[0])
    return born, cells


def dose_margin(born_cells):
    """Section 4: per stream, min(0.10, 10% of the born pool's five-gain MC), from BORN cells only
    (committed with its own sha before any COIN or NOCOIN value is opened)."""
    return {
        s: pool_margin([c["mc"] for c in born_cells if c["stream"] == s], s)[0]
        for s in sorted({c["stream"] for c in born_cells})
    }


def dose_label(d, margin):
    """Section 4 with the pre-confirmatory line (2026-12-11, C+D item 3): HARM when the one-sided
    1 - 0.025/4 upper bound is below -margin; NO-HARM when the 97.5% lower bound is above -margin;
    then by the mean: below -margin = LOSS BEYOND MARGIN, NOT SHOWN; in [-margin, 0) = LOSS WITHIN
    MARGIN; otherwise NOT SHOWN (never a null)."""
    if len(d) < 2:
        raise ValueError(f"REFUSED: {len(d)} paired seeds")
    if _t_bound(d, DOSE_HARM_ALPHA, upper=True) < -margin:
        return "HARM"
    if _t_bound(d, POOL_ALPHA, upper=False) > -margin:
        return "NO-HARM"
    mean = float(np.mean(d))
    if mean < -margin:
        return "LOSS BEYOND MARGIN, NOT SHOWN"
    return "LOSS WITHIN MARGIN" if mean < 0 else "NOT SHOWN"


def dose_voids(born_cells, cells):
    """Section 3 per seed, by name: NOCOIN not exactly the born read (any spike difference or MC
    change at any mark), the coin not moving COIN's born raster at 512 (no gain differs), or any
    join with law_met false. Returns {seed: [reasons]} for void seeds only."""
    born = {(c["seed"], c["stream"]): c for c in born_cells}
    voids = {}
    for c in cells:
        why = []
        if c["arm"] == "NOCOIN" and (
            any(c["spike_diff_by_gain"])
            or c["mc_by_gain"] != born[c["seed"], c["stream"]]["mc_by_gain"]
        ):
            why.append(f"NOCOIN_NOT_EXACT {c['stream']} n={c['n']}")
        if c["arm"] == "COIN" and c["n"] == 512 and not any(c["spike_diff_by_gain"]):
            why.append(f"COIN_BLIND {c['stream']}")
        if c["law_not_met"]:
            why.append(f"LAW_NOT_MET {c['arm']}")
        if why:
            voids.setdefault(c["seed"], set()).update(why)
    return {s: sorted(v) for s, v in voids.items()}


def dose_diffs(cells, arm, base, stream, mark, gain=None, skip=(), key="mc"):
    """Paired per-seed differences arm - base at (stream, mark): five-gain mean, or one gain;
    `key` "mc" (frozen), "mc_refit" or "mc_refit_all"."""
    by = {}
    for c in cells:
        if c["stream"] == stream and c["n"] == mark and c["seed"] not in skip:
            v = c[key] if gain is None else c[f"{key}_by_gain"][c["gains"].index(gain)]
            by.setdefault(c["seed"], {})[c["arm"]] = v
    return [v[arm] - v[base] for _, v in sorted(by.items()) if arm in v and base in v]


def dose_reading(born_cells, cells, margins, *, plant=None):
    """Section 4: COIN - NOCOIN labels at the two co-primary marks per stream (void seeds out),
    every mark's mean and the named-gain cell beside, and, on the pilot, `plant` (PLANT-FLIP) vs
    NOCOIN at 512, which must read HARM on both streams or the read is not run."""
    voids = dose_voids(born_cells, cells)
    out = {"voids": voids, "margins": margins, "cells": {}, "marks": {}}
    for s in DOSE_STREAMS:
        for mark in DOSE_MARKS:
            d = dose_diffs(cells, "COIN", "NOCOIN", s, mark, skip=voids)
            g = dose_diffs(cells, "COIN", "NOCOIN", s, mark, DOSE_NAMED_GAIN, skip=voids)
            out["marks"][f"{s}@{mark}"] = {
                "n_seeds": len(d),
                "mean": float(np.mean(d)) if d else None,
                f"mean_gain_{DOSE_NAMED_GAIN}": float(np.mean(g)) if g else None,
                "sd": float(np.std(d, ddof=1)) if len(d) > 1 else None,
            }
            if mark in DOSE_CELLS and len(d) > 1:
                out["cells"][f"{s}@{mark}"] = dose_label(d, margins[s])
        if plant is not None:
            d = dose_diffs(cells, plant, "NOCOIN", s, 512, skip=voids)
            out.setdefault("plant", {})[s] = dose_label(d, margins[s]) if len(d) > 1 else None
    if plant is not None:
        out["plant_fires"] = all(v == "HARM" for v in out["plant"].values())
    out["no_harm_to_1024"] = len(out["cells"]) == 4 and all(
        v == "NO-HARM" for v in out["cells"].values()
    )
    return out


def dose_sizing(cells, margins, voids, *, cap=POOL_CAP):
    """Section 5 with the pre-confirmatory line (2026-12-11, C+D item 1): per stream at 1,024, n for
    power 0.8 for NO-HARM at a true difference of 0 (one-sided 0.025) on the upper 80% bound of the
    pilot SD of COIN - NOCOIN (a 4-seed SD is unstable, and HARM is tested at 0.025/4 while the
    text sizes at 0.025); the larger n wins, floor 8. The plain-SD n is printed beside (report)."""
    per = {}
    for s in DOSE_STREAMS:
        d = dose_diffs(cells, "COIN", "NOCOIN", s, 1024, skip=voids)
        sd = float(np.std(d, ddof=1))
        per[s] = {
            "sd": sd,
            "n": max(POOL_FLOOR, _n_for(sd_upper(sd, len(d)), margins[s], POOL_POWER, POOL_ALPHA)),
            "n_plain_sd_report": max(POOL_FLOOR, _n_for(sd, margins[s], POOL_POWER, POOL_ALPHA)),
        }
    n = max(v["n"] for v in per.values())
    return {"per_stream": per, "n": n, "over_cap": n > cap, "cap": cap}


def refit_voids(born_cells, cells):
    """Refit-recovery r1 section 4, beside dose_voids: NOCOIN-REFIT must equal the born MC exactly
    at every mark and gain (the born raster, the born fit's data, E1's law)."""
    born = {(c["seed"], c["stream"]): c for c in born_cells}
    voids = {}
    for c in cells:
        if (
            c["arm"] == "NOCOIN"
            and c["mc_refit_by_gain"] != born[c["seed"], c["stream"]]["mc_by_gain"]
        ):
            voids.setdefault(c["seed"], []).append(
                f"NOCOIN_REFIT_NOT_EXACT {c['stream']} n={c['n']}"
            )
    return voids


def _per_seed(cells, arm, stream, mark, key, skip):
    return {
        c["seed"]: c[key]
        for c in cells
        if c["arm"] == arm and c["stream"] == stream and c["n"] == mark and c["seed"] not in skip
    }


def refit_reading(born_cells, cells, margins, *, permute=None, halfperm=None):
    """Refit-recovery r1 section 3: COIN-REFIT - NOCOIN-REFIT (born lines) labelled at 512 and
    1,024 by dose_label; "recovers" = NO-HARM in all four. Report: the recovered fraction at 512 and
    1,024 (seeds whose frozen loss is below the margin listed and excluded), refit gain, the
    all-lines contrast, every mark's means and the gain 1.0 cell. On the pilot, the plants: the
    `permute` arm's frozen read must read HARM against COIN's frozen read at 512 and its refit
    must equal COIN's within 1e-9; the `halfperm` arm's refit (amendment 1: half the born columns time-permuted) must read HARM against NOCOIN-REFIT
    at 512 on both streams."""
    voids = dose_voids(born_cells, [c for c in cells if c["arm"] in ("COIN", "NOCOIN")])
    for s, why in refit_voids(born_cells, cells).items():
        voids[s] = sorted(set(voids.get(s, [])) | set(why))
    out = {"voids": voids, "margins": margins, "cells": {}, "marks": {}, "recovered": {}}
    for s in DOSE_STREAMS:
        for mark in DOSE_MARKS:
            row = {}
            for key in ("mc", "mc_refit", "mc_refit_all"):
                d = dose_diffs(cells, "COIN", "NOCOIN", s, mark, skip=voids, key=key)
                g = dose_diffs(cells, "COIN", "NOCOIN", s, mark, DOSE_NAMED_GAIN, voids, key)
                row[key] = {
                    "n_seeds": len(d),
                    "mean": float(np.mean(d)) if d else None,
                    f"mean_gain_{DOSE_NAMED_GAIN}": float(np.mean(g)) if g else None,
                    "sd": float(np.std(d, ddof=1)) if len(d) > 1 else None,
                }
            out["marks"][f"{s}@{mark}"] = row
            if mark not in DOSE_CELLS:
                continue
            d = dose_diffs(cells, "COIN", "NOCOIN", s, mark, skip=voids, key="mc_refit")
            if len(d) > 1:
                out["cells"][f"{s}@{mark}"] = dose_label(d, margins[s])
            out.setdefault("refit_gain", {})[f"{s}@{mark}"] = [x for x in d if x > 0]
            cf = _per_seed(cells, "COIN", s, mark, "mc", voids)
            nf = _per_seed(cells, "NOCOIN", s, mark, "mc", voids)
            cr = _per_seed(cells, "COIN", s, mark, "mc_refit", voids)
            nr = _per_seed(cells, "NOCOIN", s, mark, "mc_refit", voids)
            excluded = sorted(k for k in cf if k in nf and nf[k] - cf[k] < margins[s])
            fr_ = [
                (cr[k] - cf[k]) / (nr[k] - cf[k])
                for k in sorted(cf)
                if k in nf and k in cr and k in nr and k not in excluded
            ]
            out["recovered"][f"{s}@{mark}"] = {
                "excluded_seeds": excluded,
                "excluded": len(excluded),
                "n": len(fr_),
                "median": float(np.median(fr_)) if fr_ else None,
                "quartiles": [float(q) for q in np.quantile(fr_, (0.25, 0.75))] if fr_ else None,
                "min": float(min(fr_)) if fr_ else None,
                "below_half": sum(x < 0.5 for x in fr_),
            }
    out["recovers_to_1024"] = len(out["cells"]) == 4 and all(
        v == "NO-HARM" for v in out["cells"].values()
    )
    out["any_harm"] = any(v == "HARM" for v in out["cells"].values())
    if permute is not None:
        ok = {}
        for s in DOSE_STREAMS:
            d = dose_diffs(cells, permute, "COIN", s, 512, skip=voids)
            same = all(
                abs(a - b) <= 1e-9
                for p in cells
                if p["arm"] == permute and p["stream"] == s and p["seed"] not in voids
                for c in cells
                if c["arm"] == "COIN"
                and c["stream"] == s
                and c["seed"] == p["seed"]
                and c["n"] == p["n"]
                for a, b in zip(p["mc_refit_by_gain"], c["mc_refit_by_gain"], strict=True)
            )
            ok[s] = {
                "frozen": dose_label(d, margins[s]) if len(d) > 1 else None,
                "refit_equal": same,
            }
        out["plant_permute"] = ok
    if halfperm is not None:
        out["plant_halfperm"] = {
            s: dose_label(d, margins[s]) if len(d) > 1 else None
            for s in DOSE_STREAMS
            for d in [dose_diffs(cells, halfperm, "NOCOIN", s, 512, skip=voids, key="mc_refit")]
        }
    if permute is not None and halfperm is not None:
        out["plants_fire"] = all(
            v["frozen"] == "HARM" and v["refit_equal"] for v in out["plant_permute"].values()
        ) and all(v == "HARM" for v in out["plant_halfperm"].values())
        if not out[
            "plants_fire"
        ]:  # confirmatory line 2026-12-11: the whole read is VOID, unlabelled
            out["read_void"] = "PLANTS_DID_NOT_FIRE"
            out["cells"] = {}
            out["recovers_to_1024"] = out["any_harm"] = None
    return out


# Replay-coverage read (docs/handoff/join-dose/REPLAY-COVERAGE-PREDATA-DRAFT-1211.md r1, signed by C+D)
COV_F = (1.0, 0.9, 0.5, 0.25, 0.1)  # section 3, fold 1
COV_MARK = 1024
COV_PRIMARY_F = (1.0, 0.9)  # r2 item 1: labelled cells; 0.5/0.25/0.1 report-only (feature count)
COV_HARM_ALPHA = POOL_ALPHA / (2 * len(COV_PRIMARY_F))  # r2 item 1: Bonferroni over 4 cells


def e1_fit_recent(raster, ys, f):
    """e1_fit on the LAST round(f * half) rows of the training half (R2's recency baseline): rows
    t >= half - round(f * half) (and t >= delay). f = 1 is e1_fit exactly. REFUSED: f outside (0, 1]
    (a held-out row would enter the fit)."""
    half = len(ys) // 2
    if not 0 < f <= 1:
        raise ValueError(f"REFUSED: coverage f = {f} is not in (0, 1]; held-out rows never fit")
    start = half - round(f * half)
    feats = np.hstack([raster.astype(float), np.ones((len(ys), 1))])
    fit = {}
    for j in range(ys.shape[1]):
        for d in range(1, E1_DELAYS + 1):
            lo = max(d, start)
            x_tr, y_tr = feats[lo:half], ys[lo - d : half - d, j]
            fit[j, d] = np.linalg.solve(
                x_tr.T @ x_tr + E1_RIDGE * np.eye(x_tr.shape[1]), x_tr.T @ y_tr
            )
    return fit


def cov_arm(seed, arm, snap, fits, streams=DOSE_STREAMS, raster_plant=None):
    """One arm at the 1,024 mark: per stream and gain, the frozen born read ("mc") and the born-line
    refit at each coverage f ("mc_cov" {f: [by gain]}); "mc_refit" (e1_capacity) is kept to check
    that f = 1 reproduces the refit read exactly."""
    import copy

    from snn_data_lake.reservoir import recurrent_pool as rp

    cells = []
    for name in streams:
        mcs, refit, cov = [], [], {str(f): [] for f in COV_F}
        for g in POOL_GAINS:
            pool = copy.deepcopy(snap)
            inputs, ys = pool_stream(seed, name, pool)
            full = pool_raster(pool, inputs, "drive", g)
            if raster_plant is not None:
                full = raster_plant(full, seed)
            born = full[:, : rp.N]
            mcs.append(e1_score(born, ys, fits[name, g]))
            refit.append(e1_capacity(born, ys))
            for f in COV_F:
                cov[str(f)].append(e1_score(born, ys, e1_fit_recent(born, ys, f)))
        cells.append(
            {
                "seed": seed,
                "arm": arm,
                "stream": name,
                "n": snap.n,
                "gains": list(POOL_GAINS),
                "mc_by_gain": mcs,
                "mc": float(np.mean(mcs)),
                "mc_refit_by_gain": refit,
                "mc_cov_by_gain": cov,
                "mc_cov": {k: float(np.mean(v)) for k, v in cov.items()},
            }
        )
    return cells


def cov_seed(seed, arms):
    """Every coverage cell of one seed at the 1,024 mark: (born cells, arm cells). `arms` =
    (name, coin, wrap, raster_plant) as dose_seed. Runs only on seeds taken from the board."""
    from snn_data_lake.reservoir import recurrent_pool as rp

    born, fits, _ = dose_born(seed)
    cells = []
    for name, coin, wrap, *plant in arms:
        snaps, meta = dose_snapshots(seed, coin=coin, wrap=wrap, marks=(rp.N, COV_MARK))
        for c in cov_arm(seed, name, snaps[COV_MARK], fits, raster_plant=(plant or [None])[0]):
            c["law_not_met"] = meta["law_not_met"]
            cells.append(c)
    return born, cells


def cov_label(d, margin):
    """The pre-confirmatory line item 3 rule with HARM at one-sided 0.025/4 (r2 item 1)."""
    if len(d) < 2:
        raise ValueError(f"REFUSED: {len(d)} paired seeds")
    if _t_bound(d, COV_HARM_ALPHA, upper=True) < -margin:
        return "HARM"
    if _t_bound(d, POOL_ALPHA, upper=False) > -margin:
        return "NO-HARM"
    mean = float(np.mean(d))
    if mean < -margin:
        return "LOSS BEYOND MARGIN, NOT SHOWN"
    return "LOSS WITHIN MARGIN" if mean < 0 else "NOT SHOWN"


def _cov_vals(cells, arm, stream, key, skip, gain=None):
    out = {}
    for c in cells:
        if c["arm"] == arm and c["stream"] == stream and c["seed"] not in skip:
            if key == "mc":
                v = c["mc"] if gain is None else c["mc_by_gain"][c["gains"].index(gain)]
            else:
                v = (
                    c["mc_cov"][key]
                    if gain is None
                    else (c["mc_cov_by_gain"][key][c["gains"].index(gain)])
                )
            out[c["seed"]] = v
    return out


def _pair(a, b):
    return [a[k] - b[k] for k in sorted(a) if k in b]


def cov_reading(born_cells, cells, margins, *, halfperm=None):
    """r2 sections 3-4: per stream, COIN-REFIT(f) - NOCOIN-FROZEN labelled at f 1.0 and 0.9 only (4
    cells; the other f report-only); f* = the smallest labelled f such that every labelled f at or
    above it reads NO-HARM on both streams. Report: NOCOIN-REFIT(f) - NOCOIN-FROZEN, COIN-REFIT(f) - NOCOIN-REFIT(f) (fold 4), the
    recovered fraction (exclusions by name, minimum, count below 0.5), the gain 1.0 cell. Checks:
    NOCOIN frozen = born exactly, f = 1 = the refit read's COIN-REFIT and NOCOIN-REFIT exactly,
    NOCOIN-REFIT(1) = born exactly, law_met; `halfperm` at f = 1 must read HARM against NOCOIN-FROZEN
    on both streams or the read is VOID."""
    born = {(c["seed"], c["stream"]): c for c in born_cells}
    voids = {}
    for c in cells:
        why = []
        if c["mc_cov_by_gain"]["1.0"] != c["mc_refit_by_gain"]:
            why.append(f"F1_NOT_REFIT {c['arm']} {c['stream']}")
        if c["arm"] == "NOCOIN":
            b = born[c["seed"], c["stream"]]["mc_by_gain"]
            if c["mc_by_gain"] != b or c["mc_cov_by_gain"]["1.0"] != b:
                why.append(f"NOCOIN_NOT_EXACT {c['stream']}")
        if c["law_not_met"]:
            why.append(f"LAW_NOT_MET {c['arm']}")
        if why:
            voids.setdefault(c["seed"], set()).update(why)
    voids = {s: sorted(v) for s, v in voids.items()}
    out = {"voids": voids, "margins": margins, "cells": {}, "report": {}, "recovered": {}}
    for s in DOSE_STREAMS:
        nf = _cov_vals(cells, "NOCOIN", s, "mc", voids)
        cf = _cov_vals(cells, "COIN", s, "mc", voids)
        for f in COV_F:
            k = str(f)
            cr = _cov_vals(cells, "COIN", s, k, voids)
            nr = _cov_vals(cells, "NOCOIN", s, k, voids)
            d = _pair(cr, nf)
            if len(d) > 1 and f in COV_PRIMARY_F:
                out["cells"][f"{s}@f{k}"] = cov_label(d, margins[s])
            g = _pair(
                _cov_vals(cells, "COIN", s, k, voids, DOSE_NAMED_GAIN),
                _cov_vals(cells, "NOCOIN", s, "mc", voids, DOSE_NAMED_GAIN),
            )
            out["report"][f"{s}@f{k}"] = {
                "n_seeds": len(d),
                "coin_refit_minus_nocoin_frozen": float(np.mean(d)) if d else None,
                "sd": float(np.std(d, ddof=1)) if len(d) > 1 else None,
                "nocoin_refit_minus_nocoin_frozen": float(np.mean(_pair(nr, nf))) if nr else None,
                "coin_refit_minus_nocoin_refit": float(np.mean(_pair(cr, nr))) if nr else None,
                f"gain_{DOSE_NAMED_GAIN}": float(np.mean(g)) if g else None,
            }
            excluded = sorted(x for x in cf if x in nf and nf[x] - cf[x] < margins[s])
            frac = [
                (cr[x] - cf[x]) / (nf[x] - cf[x])
                for x in sorted(cf)
                if x in nf and x in cr and x not in excluded
            ]
            out["recovered"][f"{s}@f{k}"] = {
                "excluded_seeds": excluded,
                "excluded": len(excluded),
                "n": len(frac),
                "median": float(np.median(frac)) if frac else None,
                "min": float(min(frac)) if frac else None,
                "below_half": sum(x < 0.5 for x in frac),
            }
    f_star = None
    for f in sorted(COV_PRIMARY_F):  # r2 item 1: f* from the labelled 1.0 and 0.9 only
        if all(
            out["cells"].get(f"{s}@f{h}") == "NO-HARM"
            for s in DOSE_STREAMS
            for h in COV_PRIMARY_F
            if h >= f
        ):
            f_star = f
            break
    out["f_star"] = f_star if f_star is not None else "no tested coverage recovers"
    if halfperm is not None:
        out["plant_halfperm"] = {}
        for s in DOSE_STREAMS:
            d = _pair(
                _cov_vals(cells, halfperm, s, "1.0", voids),
                _cov_vals(cells, "NOCOIN", s, "mc", voids),
            )
            out["plant_halfperm"][s] = cov_label(d, margins[s]) if len(d) > 1 else None
        out["plants_fire"] = all(v == "HARM" for v in out["plant_halfperm"].values())
        if not out["plants_fire"]:
            out["read_void"] = "PLANTS_DID_NOT_FIRE"
            out["cells"], out["f_star"] = {}, None
    return out


# Drift ruling past 1,024 (docs/handoff/join-scale/DRIFT-READ-LINE-1211.md, C+D 2026-12-11 ~06:03Z)
DRIFT_MARKS = (1024, 2048, 4096)
DRIFT_BANDS = ((0, 0), (1, 1), (2, 3), (4, 7), (8, None))  # joiner-to-joiner chain depth bands
DRIFT_MIN_BAND = 20  # C+D r1: a band with fewer joiners merges into the band below it (item 3)
DRIFT_SLACK = 0.05  # line item 4: the one allowance, absolute, fixed before the read
DRIFT_GATE_GAIN = 1.0


def joiner_depths(pool):
    """Per joiner (unit 256..N-1): chain depth = 0 when no input comes from another joiner (self
    excluded), else 1 + the deepest joiner it hears; and its reach label: BORN_FED (hears a born
    unit), JOINER_FED (hears only joiners, some path reaches a born unit), UNREACHED (no path from
    any born unit). Coin off, joiner j hears only units 0..j, so one pass in order is exact."""
    from snn_data_lake.reservoir import recurrent_pool as rp

    depth, reached, label = {}, {}, {}
    for j in range(rp.N, pool.n):
        pres = {int(p) for p in pool.pre[j]} - {j}
        joiners = [p for p in pres if p >= rp.N]
        depth[j] = 1 + max(depth[p] for p in joiners) if joiners else 0
        born = any(p < rp.N for p in pres)
        reached[j] = born or any(reached[p] for p in joiners)
        label[j] = "BORN_FED" if born else ("JOINER_FED" if reached[j] else "UNREACHED")
    return depth, label


def drift_bands(depth):
    """Line item 3: joiners grouped by DRIFT_BANDS; any band under DRIFT_MIN_BAND joiners merges into
    the next lower band (the deepest thin band first, repeated; the shallowest merges upward), so
    every gated band holds DRIFT_MIN_BAND joiners unless only one is left. Returns (groups, deepest):
    `deepest` = the deepest unmerged band's (name, units), reported beside."""
    groups = []
    for lo, hi in DRIFT_BANDS:
        units = [j for j, d in depth.items() if d >= lo and (hi is None or d <= hi)]
        if units:
            groups.append([f"{lo}-{'' if hi is None else hi}", units])
    deepest = tuple(groups[-1]) if groups else None
    while len(groups) > 1:
        thin = [i for i, (_, u) in enumerate(groups) if len(u) < DRIFT_MIN_BAND]
        if not thin:
            break
        i = max(thin)
        a, b = (i - 1, i) if i > 0 else (0, 1)
        groups[a] = [
            f"{groups[a][0].split('-')[0]}-{groups[b][0].split('-')[1]}",
            groups[a][1] + groups[b][1],
        ]
        del groups[b]
    return groups, deepest


def _rate_quantiles(rate):
    def q(units):
        return [float(x) for x in np.quantile(rate[units], DOSE_RATE_QUANTILES)]

    return q


def drift_seed(seed, marks=DRIFT_MARKS, streams=DOSE_STREAMS, wrap=None):
    """One seed of the drift read: coin-off seed-law joins (dose law) to each mark; per mark,
    stream and gain, the born units' and the joiners' firing-rate quantiles, overall and per depth
    band, the longest chain and the reach-label counts; report-only beside them: the deepest
    unmerged band's own quantiles, the max joiner rate and the count of joiners above born p99.
    `wrap` is the tests' plant hook (dose_snapshots)."""
    import copy

    from snn_data_lake.reservoir import recurrent_pool as rp

    snaps, meta = dose_snapshots(seed, coin=False, wrap=wrap, marks=(rp.N, *marks))
    cells = []
    for mark in marks:
        snap = snaps[mark]
        depth, label = joiner_depths(snap)
        bands, deepest = drift_bands(depth)
        counts = {
            k: sum(v == k for v in label.values()) for k in ("BORN_FED", "JOINER_FED", "UNREACHED")
        }
        for name in streams:
            for g in POOL_GAINS:
                pool = copy.deepcopy(snap)
                inputs, _ = pool_stream(seed, name, pool)
                rate = pool_raster(pool, inputs, "drive", g).mean(axis=0)
                q = _rate_quantiles(rate)
                cells.append(
                    {
                        "seed": seed,
                        "n": mark,
                        "stream": name,
                        "gain": g,
                        "born": q(list(range(rp.N))),
                        "joiners": q(list(range(rp.N, mark))),
                        "bands": {b: {"n": len(u), "q": q(u)} for b, u in bands},
                        "longest_chain": max(depth.values()),
                        "reach": counts,
                        "deepest_unmerged": {
                            "band": deepest[0],
                            "n": len(deepest[1]),
                            "q": q(deepest[1]),
                        },
                        "joiner_max": float(rate[rp.N : mark].max()),
                        "joiners_above_born_p99": int(
                            np.sum(rate[rp.N : mark] > np.quantile(rate[: rp.N], 0.99))
                        ),
                        "unreached": sorted(j for j, v in label.items() if v == "UNREACHED"),
                        "law_not_met": meta["law_not_met"],
                    }
                )
    return cells


def drift_reading(cells):
    """Line item 4: at input gain 1.0, every (seed, mark, stream) cell must hold joiner p90 <= born
    p90 + DRIFT_SLACK overall and in every band (the deepest included). Per mark PASS only if every
    cell at that mark holds and every join met the law; any breach is FAIL with the cells named.
    Item 6 (C+D r1): the limit lifts to the largest mark M such that every mark up to M passes
    (`lift_to`, None if 1,024 fails). Other gains are reported beside, not gated."""
    p90 = DOSE_RATE_QUANTILES.index(0.9)
    breaches, gated = [], {}
    for c in cells:
        if c["gain"] != DRIFT_GATE_GAIN:
            continue
        bar = c["born"][p90] + DRIFT_SLACK
        for part, q in [("all", c["joiners"]), *[(b, v["q"]) for b, v in c["bands"].items()]]:
            gated[c["n"]] = gated.get(c["n"], 0) + 1
            if q[p90] > bar:
                breaches.append((c["seed"], c["n"], c["stream"], part, q[p90], c["born"][p90]))
    law = sorted({c["seed"] for c in cells if c["law_not_met"]})
    by_mark = {
        m: "PASS" if gated.get(m) and not law and not any(b[1] == m for b in breaches) else "FAIL"
        for m in sorted({c["n"] for c in cells})
    }
    lift_to = None
    for m in sorted(by_mark):
        if by_mark[m] != "PASS":
            break
        lift_to = m
    verdict = "PASS" if by_mark and all(v == "PASS" for v in by_mark.values()) else "FAIL"
    return {
        "verdict": verdict,
        "by_mark": by_mark,
        "lift_to": lift_to,
        "gated_cells": sum(gated.values()),
        "breaches": breaches,
        "law_not_met": law,
    }


# ---- drift attribution diagnostic (DRIFT-ATTRIBUTION-PREDATA-1211.md r1; report-only) -------------

ATTR_ARMS = ("BASE", "UNSIGNED", "ENC_MATCHED", "ROW_MATCHED", "BOTH")
ATTR_NULL_DRAWS = 2000
ATTR_MULTI_CEIL = 0.95  # 3(c): multi is read only where born p90 < this on every seed


def attr_raw_u(snap, seed):
    """UNSIGNED's weights: each joiner's k (pre, u) pairs re-drawn from its own join stream (seed-law
    join seed seed * 10^4 + j, the stream of the join that made unit j), u kept as drawn. The pres
    must equal the pool's (else REFUSED: not the same stream)."""
    from snn_data_lake.reservoir import recurrent_pool as rp

    w = snap.w.astype(np.float64).copy()
    bound, k = float(snap.config["w"]), snap.pre.shape[1]
    for j in range(rp.N, snap.n):
        rng = rp.join_stream(int(seed) * 10**4 + j, j)
        pairs = [(rng.randrange(j + 1), rng.uniform(-bound, bound)) for _ in range(k)]
        if [p for p, _ in pairs] != [int(p) for p in snap.pre[j]]:
            raise ValueError(f"REFUSED: joiner {j}'s re-drawn pres differ from the pool's")
        w[j] = [u for _, u in pairs]
    return w


def attr_arm_pool(snap, seed, arm):
    """The arm's pool: BASE is the snapshot itself (the anchor); every other arm is a fresh
    KernelLsmPool over the snapshot's pre with the arm's weights / encoder (a diagnostic copy, never
    through apply_join: UNSIGNED breaks the Dale law). Returns (pool, weights, w_in, entries past w)."""
    import copy

    from snn_data_lake.reservoir import recurrent_pool as rp

    if arm not in ATTR_ARMS:
        raise ValueError(f"REFUSED: arm {arm!r}")
    w = snap.w.astype(np.float64).copy()
    w_in = np.asarray(snap.w_in, dtype=np.float64).copy()
    past = 0
    if arm in ("UNSIGNED", "BOTH"):
        w = attr_raw_u(snap, seed)
    if arm in ("ENC_MATCHED", "BOTH"):
        target = np.median(np.linalg.norm(w_in[: rp.N], axis=1))
        norms = np.linalg.norm(w_in[rp.N :], axis=1, keepdims=True)
        w_in[rp.N :] = w_in[rp.N :] * (target / norms)
    if arm == "ROW_MATCHED":
        born = np.median(np.abs(w[: rp.N]).sum(axis=1))
        factor = born / np.median(np.abs(w[rp.N :]).sum(axis=1))
        w[rp.N :] *= factor
        past = int(np.count_nonzero(np.abs(w[rp.N :]) > float(snap.config["w"])))
    if arm == "BASE":
        return copy.deepcopy(snap), w, w_in, past
    pool = rp.KernelLsmPool(
        snap.pre.copy(), w, snap.config, snap.form, w_in, window=0, s_settle=snap.s_settle
    )
    return pool, w, w_in, past


def dale_met(pool, w):
    """Every entry whose pre is a signed unit carries that sign (a zero weight passes)."""
    signs = np.asarray(pool.signs, dtype=np.int64)
    s = signs[np.asarray(pool.pre, dtype=np.int64)]
    return bool(np.all((s == 0) | (w == 0) | (np.sign(w) == s)))


def _desc(values):
    values = np.asarray(values, dtype=np.float64)
    return [float(x) for x in np.quantile(values, (0.1, 0.5, 0.9))] if len(values) else None


def attr_rows(snap, w, w_in, depth):
    """3(a): born vs joiner rows (all, and per unmerged depth band): net signed weight, sum |w|,
    positive share, signed-pre entries, encoder L2 norm (10th/50th/90th); model ids; self-weight."""
    from snn_data_lake.reservoir import recurrent_pool as rp

    signs = np.asarray(snap.signs, dtype=np.int64)
    pre = np.asarray(snap.pre, dtype=np.int64)
    measures = {
        "net_w": w.sum(axis=1),
        "sum_abs_w": np.abs(w).sum(axis=1),
        "pos_share": (w > 0).mean(axis=1),
        "signed_pre": (signs[pre] != 0).sum(axis=1),
        "enc_norm": np.linalg.norm(w_in, axis=1),
    }
    groups = {"born": list(range(rp.N)), "joiners": list(range(rp.N, snap.n))}
    for lo, hi in DRIFT_BANDS:
        name = f"{lo}-{'' if hi is None else hi}"
        groups[name] = [j for j, d in depth.items() if d >= lo and (hi is None or d <= hi)]
    ids = snap._model_ids
    out = {
        g: {m: _desc(v[u]) for m, v in measures.items()} | {"n": len(u)} for g, u in groups.items()
    }
    out["model_ids"] = {
        "born": None if ids is None else np.bincount(ids[: rp.N]).tolist(),
        "joiners": None if ids is None else np.bincount(ids[rp.N : snap.n]).tolist(),
    }
    out["self_w"] = None if snap._self_w is None else _desc(np.ravel(snap._self_w))
    return out, measures


def _spearman(a, b):
    ra = np.argsort(np.argsort(a)).astype(float)
    rb = np.argsort(np.argsort(b)).astype(float)
    if ra.std() == 0 or rb.std() == 0:
        return None
    return float(np.corrcoef(ra, rb)[0, 1])


def attr_seed(seed, marks=DRIFT_MARKS, streams=DOSE_STREAMS, arms=ATTR_ARMS, wrap=None):
    """One dev seed of the attribution diagnostic. Per mark: the BASE row description (3a), per arm
    the law (law_met from the joins, dale_met on the arm's weights), and per (arm, stream, gain) the
    born / joiner p90 and the gap, overall, per merged band, per unmerged depth band, and each thin
    band alone (3e). At gain 1.0 rank1 BASE: the small-band null (3d) and the Spearman of joiner rate
    with each row measure."""
    from snn_data_lake.reservoir import recurrent_pool as rp

    snaps, meta = dose_snapshots(seed, coin=False, wrap=wrap, marks=(rp.N, *marks))
    null_rng = np.random.default_rng(int(seed) * 10 + 7)
    rows = []
    for mark in marks:
        snap = snaps[mark]
        depth, _ = joiner_depths(snap)
        merged, _ = drift_bands(depth)
        unmerged = {}
        for lo, hi in DRIFT_BANDS:
            u = [j for j, d in depth.items() if d >= lo and (hi is None or d <= hi)]
            if u:
                unmerged[f"{lo}-{'' if hi is None else hi}"] = u
        merged_names = {b for b, _ in merged}
        thin = {b: u for b, u in unmerged.items() if b not in merged_names}
        desc, measures = attr_rows(snap, snap.w.astype(np.float64), snap.w_in, depth)
        mark_row = {"seed": seed, "n": mark, "rows": desc, "arms": {}}
        for arm in arms:
            pool0, w, w_in, past = attr_arm_pool(snap, seed, arm)
            arm_row = {
                "law_met": not meta["law_not_met"],
                "dale_met": dale_met(snap, w),
                "entries_past_w": past,
                "cells": [],
            }
            for name in streams:
                for g in POOL_GAINS:
                    pool = copy_pool(pool0)
                    inputs, _ = pool_stream(seed, name, pool)
                    rate = pool_raster(pool, inputs, "drive", g).mean(axis=0)
                    p90 = lambda u, rate=rate: float(np.quantile(rate[u], 0.9))  # noqa: E731
                    born = p90(list(range(rp.N)))
                    cell = {
                        "stream": name,
                        "gain": g,
                        "born_p90": born,
                        "gap": p90(list(range(rp.N, mark))) - born,
                        "bands": {b: {"n": len(u), "gap": p90(u) - born} for b, u in merged},
                        "depth": {
                            b: {"n": len(u), "gap": p90(u) - born} for b, u in unmerged.items()
                        },
                        "thin_alone": {
                            b: {"n": len(u), "gap": p90(u) - born} for b, u in thin.items()
                        },
                    }
                    if arm == "BASE" and name == "rank1" and g == DRIFT_GATE_GAIN:
                        cell["null"] = _attr_null(rate, merged, unmerged, born, null_rng)
                        jr = rate[rp.N : mark]
                        cell["spearman"] = {
                            m: _spearman(jr, v[rp.N : mark]) for m, v in measures.items()
                        }
                    arm_row["cells"].append(cell)
            mark_row["arms"][arm] = arm_row
        rows.append(mark_row)
    return rows


def copy_pool(pool):
    import copy

    return copy.deepcopy(pool)


def _attr_null(rate, merged, unmerged, born, rng):
    """3(d): per band (merged, then unmerged depth bands), ATTR_NULL_DRAWS random subsets of n born
    units: the band's gap percentile in that null and whether it sits above the null's 97.5th."""
    from snn_data_lake.reservoir import recurrent_pool as rp

    out = {}
    for kind, bands in (("merged", merged), ("depth", list(unmerged.items()))):
        for b, u in bands:
            n = len(u)
            gap = float(np.quantile(rate[u], 0.9)) - born
            draws = np.array(
                [
                    np.quantile(rate[rng.choice(rp.N, size=min(n, rp.N), replace=False)], 0.9)
                    - born
                    for _ in range(ATTR_NULL_DRAWS)
                ]
            )
            out[f"{kind}:{b}"] = {
                "n": n,
                "pct": float(np.mean(draws < gap)),
                "above_975": bool(gap > np.quantile(draws, 0.975)),
            }
    return out


def attr_reading(rows):
    """Section 5, per mark: G(arm) = the seed-median overall gap at gain 1.0 rank1; share removed =
    1 - G(arm) / G(BASE); single-cause bars 2/3 (the others <= 1/3), mixed, unexplained (BOTH keeps
    > 1/3). Beside it: the depth-0 noise call, the depth table (3f) and multi where readable (3c)."""
    marks = sorted({r["n"] for r in rows})
    single = {"UNSIGNED": "forcing", "ENC_MATCHED": "encoder row", "ROW_MATCHED": "row scale"}
    by_mark = {}
    for m in marks:
        mr = [r for r in rows if r["n"] == m]

        def g(arm, stream="rank1", gain=DRIFT_GATE_GAIN, mr=mr):
            vals = [
                c["gap"]
                for r in mr
                if arm in r["arms"]
                for c in r["arms"][arm]["cells"]
                if c["stream"] == stream and c["gain"] == gain
            ]
            return float(np.median(vals)) if vals else None

        base = g("BASE")
        share = {a: (None if g(a) is None or not base else 1 - g(a) / base) for a in ATTR_ARMS[1:]}
        strong = [a for a in single if share.get(a) is not None and share[a] >= 2 / 3]
        weak = [a for a in single if share.get(a) is not None and share[a] >= 1 / 3]
        if len(strong) == 1 and all(share[a] <= 1 / 3 for a in single if a != strong[0]):
            label = single[strong[0]]
        elif share.get("BOTH") is not None and share["BOTH"] < 2 / 3:
            label = "unexplained"
        elif len(weak) >= 2:
            label = "mixed: " + ", ".join(single[a] for a in weak)
        else:
            label = "unexplained"
        depth0 = [
            c["null"][k]["above_975"]
            for r in mr
            for c in r["arms"]["BASE"]["cells"]
            if "null" in c
            for k in c["null"]
            if k == "depth:0-0"
        ]
        depth_table = {
            arm: {b: float(np.median(v)) for b, v in _collect_depth(mr, arm).items()}
            for arm in ATTR_ARMS
        }
        multi = {}
        for gain in POOL_GAINS:
            born = [
                c["born_p90"]
                for r in mr
                for c in r["arms"]["BASE"]["cells"]
                if c["stream"] == "multi" and c["gain"] == gain
            ]
            if born and max(born) < ATTR_MULTI_CEIL:
                multi[gain] = {a: g(a, "multi", gain) for a in ATTR_ARMS}
        kinds = [r["rows"]["model_ids"]["born"] for r in mr if "rows" in r]
        if any(k is not None and np.count_nonzero(k) > 1 for k in kinds):
            label = "VOID: born kinds mix; the same-kind split (3a) is not built"
        by_mark[m] = {
            "G": {a: g(a) for a in ATTR_ARMS},
            "share_removed": share,
            "reading": label,
            "depth0_noise_compatible": (sum(depth0) < len(depth0) / 10) if depth0 else None,
            "depth_table": depth_table,
            "multi_readable": multi,
        }
    return by_mark


def _collect_depth(mr, arm):
    out = {}
    for r in mr:
        for c in r["arms"][arm]["cells"]:
            if c["stream"] == "rank1" and c["gain"] == DRIFT_GATE_GAIN:
                for b, v in c["depth"].items():
                    out.setdefault(b, []).append(v["gap"])
    return out


# ---- forcing-rule stage 1 (FORCING-RULE-PREDATA-1211.md r1; report-only) -----------------------

FORCE_ARMS = ("BASE", "MAG", "MAG_RMS", "PRES")
FORCE_LAWS = {"BASE": 0, "MAG": 2, "MAG_RMS": 2, "PRES": 1}  # r1 law count per arm (D)


def force_factors(p_e, p_i, arm):
    """(c_E, c_I) for a signed-pre entry: MAG keeps E|w| (1/(2p)), MAG_RMS keeps E[w^2] (sqrt of the
    share ratio); both give mean zero. None when p_I = 0 (no balance possible: counted by name)."""
    if p_i == 0 or p_e == 0:
        return None
    if arm == "MAG":
        return 1 / (2 * p_e), 1 / (2 * p_i)
    if arm == "MAG_RMS":
        return float(np.sqrt(p_i / p_e)), float(np.sqrt(p_e / p_i))
    raise ValueError(f"REFUSED: arm {arm!r} has no factors")


MAG_RMS_C_I_MAX = 4.0  # FORCING-RULE-AMENDMENTS-CONDITIONAL A2: max c_I under COL's 8:1 batching


def mag_rms_factor_max(n_max=10**6):
    """Section 2's bound by enumeration: the largest c_I and c_E over the first n signed units,
    n <= n_max, with m = n // 9 I units among them (COL's 8 E then 1 I, checked against dose_sign);
    n with no I unit (no factor) is skipped."""
    from snn_data_lake.reservoir import recurrent_pool as rp

    n = np.arange(1, n_max + 1)
    m = n // 9
    check = min(n_max, 900)
    counted = np.cumsum([dose_sign(rp.N + i) < 0 for i in range(check)])
    if not np.array_equal(counted, m[:check]):
        raise ValueError("REFUSED: dose_sign is not COL's 8 E then 1 I batching")
    ok = m > 0
    c_i = np.sqrt((n[ok] - m[ok]) / m[ok])
    c_e = np.sqrt(m[ok] / (n[ok] - m[ok]))
    return float(c_i.max()), float(c_e.max())


def force_arm_arrays(snap, seed, arm):
    """The arm's (pre, w, unbalanced join count) from the BASE snapshot. MAG / MAG_RMS: pres and |u|
    as BASE, each signed-pre entry s_pre * c_s * |u| with c_s from the signed shares among units
    256..j at join j (self included). PRES: the same k (pre, u) draws as BASE, then, per entry whose
    pre is signed, two more draws from the same stream: a fair coin for the class (E or I) and a
    uniform unit of that class among 256..j; |u| and the forcing kept. A class with no unit keeps
    BASE's pre (counted)."""
    from snn_data_lake.reservoir import recurrent_pool as rp

    pre = np.asarray(snap.pre, dtype=np.int64).copy()
    w = snap.w.astype(np.float64).copy()
    signs = np.asarray(snap.signs, dtype=np.int64)
    if arm == "BASE":
        return pre, w, 0
    bound, k = float(snap.config["w"]), pre.shape[1]
    unbalanced = 0
    for j in range(rp.N, snap.n):
        rng = rp.join_stream(int(seed) * 10**4 + j, j)
        pairs = [(rng.randrange(j + 1), rng.uniform(-bound, bound)) for _ in range(k)]
        if [p for p, _ in pairs] != pre[j].tolist():
            raise ValueError(f"REFUSED: joiner {j}'s re-drawn pres differ from the pool's")
        own = signs[rp.N : j + 1]
        n_e, n_i = int(np.sum(own > 0)), int(np.sum(own < 0))
        if arm in ("MAG", "MAG_RMS"):
            c = force_factors(n_e / len(own), n_i / len(own), arm)
            if c is None:
                unbalanced += 1
                continue
            for slot, (p, u) in enumerate(pairs):
                if signs[p] != 0:
                    w[j, slot] = signs[p] * (c[0] if signs[p] > 0 else c[1]) * abs(u)
                    cap = (MAG_RMS_C_I_MAX if signs[p] < 0 else 1.0) * bound
                    if arm == "MAG_RMS" and abs(w[j, slot]) > cap:  # A2, C's fold: loud, by name
                        raise ValueError(
                            f"REFUSED: MAG_RMS bound: join {j} entry {slot} |w| {abs(w[j, slot]):.4f}"
                            f" > {cap:.4f} (A2 holds only under COL's 8:1 batching)"
                        )
        elif arm == "PRES":
            classes = {1: np.flatnonzero(own > 0) + rp.N, -1: np.flatnonzero(own < 0) + rp.N}
            for slot, (p, u) in enumerate(pairs):
                if signs[p] == 0:
                    continue
                cls = 1 if rng.random() < 0.5 else -1
                members = classes[cls]
                pick = members[rng.randrange(len(members))] if len(members) else None
                if pick is None:
                    unbalanced += 1
                    continue
                pre[j, slot] = int(pick)
                w[j, slot] = cls * abs(u)
        else:
            raise ValueError(f"REFUSED: arm {arm!r}")
    return pre, w, unbalanced


def force_arm_pool(snap, seed, arm, plant=False):
    """A fresh KernelLsmPool over the arm's arrays (BASE: the snapshot itself); never apply_join.
    `plant`: True = stage 2's x3 plant, the arm's joiner rows x3 within sign (a fresh pool, BASE
    too); a float = gate 4's shift delta (plant_shift)."""
    from snn_data_lake.reservoir import recurrent_pool as rp

    pre, w, unbalanced = force_arm_arrays(snap, seed, arm)
    if plant is True:
        w[rp.N :] *= 3.0
    elif plant:  # gate 4: a float is the bar-sized shift delta
        w, _ = plant_shift(pre, w, snap.signs, arm, float(plant), float(snap.config["w"]))
    if arm == "BASE" and not plant:
        return copy_pool(snap), pre, w, unbalanced
    pool = rp.KernelLsmPool(
        pre,
        w,
        snap.config,
        snap.form,
        np.asarray(snap.w_in).copy(),
        window=0,
        s_settle=snap.s_settle,
    )
    return pool, pre, w, unbalanced


def fixed_point_check(pool, w):
    """D's red: every weight (above the bound w included) round-trips through the compiled table,
    i.e. the table's quantised weights are exactly rint(w * 2^frac_bits) as a multiset, and the
    worst-case accumulator sum per post stays far inside int64."""
    from snn_data_lake.reservoir.kernel_tick import _quantise

    pool.reset_carriers()
    table = np.sort(np.concatenate([np.asarray(q) for _, q in pool._syn.bundles.values()]))
    want = np.sort(_quantise(np.asarray(w).ravel(), pool.frac_bits))
    worst = float(np.abs(want).sum())
    return bool(np.array_equal(table, want)) and worst < 2.0**62, float(np.abs(w).max())


def _degree_cost(pre, signs, mark):
    """PRES cost (D): out-degree quantiles by sign over joiner pres, max I out-degree, and the share
    of joiner input entries that come from the top 1% of I joiners by out-degree."""
    from snn_data_lake.reservoir import recurrent_pool as rp

    rows = pre[rp.N : mark].ravel()
    deg = np.bincount(rows, minlength=mark)[rp.N : mark]
    s = signs[rp.N : mark]
    i_deg = np.sort(deg[s < 0])[::-1]
    top = i_deg[: max(1, int(np.ceil(0.01 * len(i_deg))))] if len(i_deg) else i_deg
    return {
        "E": _desc(deg[s > 0]),
        "I": _desc(deg[s < 0]),
        "max_I": int(i_deg[0]) if len(i_deg) else None,
        "top1pct_I_share": float(top.sum() / len(rows)) if len(rows) else None,
    }


def _moments(w, signs, pre, units):
    rows = w[units]
    signed = signs[pre[units]] != 0
    return {
        "E_w2": float(np.mean(rows**2)),
        "E_w2_signed_pre": float(np.mean(rows[signed] ** 2)) if signed.any() else None,
        "row_var": _desc(rows.var(axis=1)),
    }


def force_seed(seed, marks=DRIFT_MARKS, streams=DOSE_STREAMS, arms=FORCE_ARMS, plant=False):
    """Stage 1, one dev seed: per mark and arm, gaps as attr_seed (overall, merged and unmerged depth
    bands, thin bands alone) with each arm's own depths; row description + E[w^2] and row variance,
    born vs joiner; law_met / dale_met; MAG arms: unbalanced joins, entries past w, max |w|, the
    fixed-point check; PRES: unbalanced draws and the degree cost; rates of I joiners (gain 1 rank1)."""
    from snn_data_lake.engine.brain import make_reservoir
    from snn_data_lake.reservoir import recurrent_pool as rp

    born0 = make_reservoir(seed)  # stage 2: born rows byte-equal to the factory's, every arm
    snaps, meta = dose_snapshots(seed, coin=False, marks=(rp.N, *marks))
    rows = []
    for mark in marks:
        snap = snaps[mark]
        signs = np.asarray(snap.signs, dtype=np.int64)
        mark_row = {"seed": seed, "n": mark, "arms": {}}
        for arm in arms:
            pool0, pre, w, unbalanced = force_arm_pool(snap, seed, arm, plant=plant)
            depth, _ = joiner_depths(pool0)
            merged, _ = drift_bands(depth)
            unmerged = {}
            for lo, hi in DRIFT_BANDS:
                u = [j for j, d in depth.items() if d >= lo and (hi is None or d <= hi)]
                if u:
                    unmerged[f"{lo}-{'' if hi is None else hi}"] = u
            names = {b for b, _ in merged}
            fp_ok, wmax = fixed_point_check(copy_pool(pool0), w)
            check = type("S", (), {"signs": signs, "pre": pre})()
            arm_row = {
                "laws_changed": FORCE_LAWS[arm],
                "law_met": not meta["law_not_met"],
                "dale_met": dale_met(check, w),
                "unbalanced": unbalanced,
                "entries_past_w": int(np.count_nonzero(np.abs(w) > float(snap.config["w"]))),
                "max_abs_w": wmax,
                "fixed_point_ok": fp_ok,
                "born_rows_equal": bool(
                    np.array_equal(pre[: rp.N], born0.pre) and np.array_equal(w[: rp.N], born0.w)
                ),
                "moments": {
                    "born": _moments(w, signs, pre, slice(0, rp.N)),
                    "joiners": _moments(w, signs, pre, slice(rp.N, mark)),
                },
                "net_w": {
                    "born": _desc(w[: rp.N].sum(axis=1)),
                    "joiners": _desc(w[rp.N : mark].sum(axis=1)),
                },
                "degree": _degree_cost(pre, signs, mark),
                "autapses": int(np.sum(pre[rp.N : mark] == np.arange(rp.N, mark)[:, None])),
                "cells": [],
            }
            for name in streams:
                for g in POOL_GAINS:
                    pool = copy_pool(pool0)
                    inputs, _ = pool_stream(seed, name, pool)
                    rate = pool_raster(pool, inputs, "drive", g).mean(axis=0)
                    p90 = lambda u, rate=rate: float(np.quantile(rate[u], 0.9))  # noqa: E731
                    born = p90(list(range(rp.N)))
                    cell = {
                        "stream": name,
                        "gain": g,
                        "born_p90": born,
                        "born_rate_sum": float(rate[: rp.N].sum()),
                        "gap": p90(list(range(rp.N, mark))) - born,
                        "bands": {b: {"n": len(u), "gap": p90(u) - born} for b, u in merged},
                        "depth": {
                            b: {"n": len(u), "gap": p90(u) - born} for b, u in unmerged.items()
                        },
                        "thin_alone": {
                            b: {"n": len(u), "gap": p90(u) - born}
                            for b, u in unmerged.items()
                            if b not in names
                        },
                    }
                    if name == "rank1" and g == DRIFT_GATE_GAIN:
                        i_units = [j for j in range(rp.N, mark) if signs[j] < 0]
                        cell["I_rate"] = _desc(rate[i_units]) if i_units else None
                    arm_row["cells"].append(cell)
            mark_row["arms"][arm] = arm_row
        rows.append(mark_row)
    return rows


def force_reading(rows):
    """Stage 1's choice rule: eligible = removes >= 2/3 of G(BASE) at every mark with dale_met and
    law_met true (and, for MAG arms, the fixed-point check) on every seed and mark; take the largest
    share at the last mark; within 0.05 of it: keeps E[w^2] (joiner signed-pre within 10% of born
    E[w^2]), then fewer laws, then MAG_RMS. Returns per-mark G and shares, eligibility, the choice."""
    marks = sorted({r["n"] for r in rows})
    cand = [a for a in FORCE_ARMS if a != "BASE" and all(a in r["arms"] for r in rows)]

    def g(arm, m, stream="rank1", gain=DRIFT_GATE_GAIN):
        v = [
            c["gap"]
            for r in rows
            if r["n"] == m
            for c in r["arms"][arm]["cells"]
            if c["stream"] == stream and c["gain"] == gain
        ]
        return float(np.median(v))

    G = {m: {a: g(a, m) for a in ("BASE", *cand)} for m in marks}
    share = {m: {a: 1 - G[m][a] / G[m]["BASE"] for a in cand} for m in marks}
    ok = {}
    for a in cand:
        checks = [r["arms"][a] for r in rows]
        ok[a] = all(share[m][a] >= 2 / 3 for m in marks) and all(
            x["dale_met"] and x["law_met"] and x["fixed_point_ok"] for x in checks
        )
    eligible = [a for a in cand if ok[a]]
    choice = None
    if eligible:
        last = marks[-1]
        best = max(share[last][a] for a in eligible)
        near = [a for a in eligible if share[last][a] >= best - 0.05]

        def keeps_w2(a):
            vals = []
            for r in rows:
                mo = r["arms"][a]["moments"]
                js, b = mo["joiners"]["E_w2_signed_pre"], mo["born"]["E_w2"]
                vals.append(js is None or abs(js / b - 1) <= 0.10)
            return all(vals)

        near.sort(key=lambda a: (not keeps_w2(a), FORCE_LAWS[a], a != "MAG_RMS"))
        choice = near[0]
    multi = {}
    for gain in POOL_GAINS:
        for m in marks:
            born = [
                c["born_p90"]
                for r in rows
                if r["n"] == m
                for c in r["arms"]["BASE"]["cells"]
                if c["stream"] == "multi" and c["gain"] == gain
            ]
            if born and max(born) < ATTR_MULTI_CEIL:
                multi[f"{gain}:{m}"] = {a: g(a, m, "multi", gain) for a in ("BASE", *cand)}
    return {"G": G, "share_removed": share, "eligible": eligible, "choice": choice, "multi": multi}


STAGE2_CELLS = {("rank1", 1.0): DRIFT_SLACK, ("multi", 0.1): 0.025}  # r1 section 4 (+ D's fold)
STAGE2_CANDIDATES = ("MAG_RMS", "PRES")


def stage2_reading(rows, planted, pres_signed):
    """Stage 2 (FORCING-RULE-AMENDMENTS-CONDITIONAL C): per arm and mark, each gated cell passes if
    joiner p90 <= born p90 + slack overall and in every merged band; a multi gain-0.1 mark is gated
    only if born p90 < 0.95 on every seed (else unreadable). BASE must fail >= 1 mark on each gated
    stream (else VOID); each candidate's x3 plant must fail at 1,024 on both streams (else that
    candidate is VOID); lift_to = largest mark with every mark up to it passing; the choice rule; the
    report-only overshoot side and PRES/BASE max I out-degree ratio per mark."""
    marks = sorted({r["n"] for r in rows})

    def cells(rs, arm, stream, gain, m):
        return [
            (r["seed"], c)
            for r in rs
            if r["n"] == m
            for c in r["arms"][arm]["cells"]
            if c["stream"] == stream and c["gain"] == gain
        ]

    readable = {}
    for (stream, gain), _ in STAGE2_CELLS.items():
        for m in marks:
            born = [c["born_p90"] for _, c in cells(rows, "BASE", stream, gain, m)]
            readable[stream, gain, m] = stream == "rank1" or (
                bool(born) and max(born) < ATTR_MULTI_CEIL
            )

    def mark_pass(rs, arm, m, only=None):
        breaches = []
        for (stream, gain), slack in STAGE2_CELLS.items():
            if only and stream != only or not readable.get((stream, gain, m), True):
                continue
            for seed, c in cells(rs, arm, stream, gain, m):
                parts = [("all", c["gap"])] + [(b, v["gap"]) for b, v in c["bands"].items()]
                breaches += [[seed, m, stream, b, g] for b, g in parts if g > slack]
        return not breaches, breaches

    base_fails = {
        s: any(not mark_pass(rows, "BASE", m, only=s)[0] for m in marks) for s in ("rank1", "multi")
    }
    void = not base_fails["rank1"]  # C+D 06:49Z: rank1 is the VOID check; multi's is reported
    out = {"base_fails": base_fails, "void": void, "readable_multi": {}, "arms": {}}
    for m in marks:
        out["readable_multi"][m] = readable[("multi", 0.1, m)]
    passed = []
    for arm in STAGE2_CANDIDATES:
        by_mark, breaches = {}, []
        for m in marks:
            ok, b = mark_pass(rows, arm, m)
            by_mark[m], breaches = ok, breaches + b
        lift_to = None
        for m in marks:
            if not by_mark[m]:
                break
            lift_to = m
        plant = {
            s: not mark_pass([p for p in planted if p["n"] == marks[0]], arm, marks[0], only=s)[0]
            for s in ("rank1", "multi")
            if readable[(s, 1.0 if s == "rank1" else 0.1, marks[0])]
        }
        arm_void = not plant or not all(plant.values())
        ok_all = all(by_mark.values()) and not arm_void
        checks = [r["arms"][arm] for r in rows]
        sound = all(x["dale_met"] and x["law_met"] and x["born_rows_equal"] for x in checks)
        if ok_all and sound and not void:
            passed.append(arm)
        g4 = float(np.median([c["gap"] for _, c in cells(rows, arm, "rank1", 1.0, marks[-1])]))
        out["arms"][arm] = {
            "by_mark": by_mark,
            "lift_to": lift_to if not arm_void else None,
            "plant_fires": plant,
            "void": arm_void,
            "sound": sound,
            "breaches": breaches,
            "G_last": g4,
            "overshoot": {
                m: [
                    [seed, s, c["gap"] + DRIFT_SLACK]
                    for s, gain in STAGE2_CELLS
                    for seed, c in cells(rows, arm, s, gain, m)
                ]
                for m in marks
            },
        }
    if len(passed) == 2:
        if pres_signed:
            passed.sort(key=lambda a: (FORCE_LAWS[a], abs(out["arms"][a]["G_last"])))
            choice = passed[0]
        else:
            choice = "MAG_RMS"
    else:
        choice = passed[0] if passed else None
    ratio = {}
    for m in marks:
        rs = [r for r in rows if r["n"] == m]
        pres = [r["arms"]["PRES"]["degree"]["max_I"] for r in rs]
        base = [r["arms"]["BASE"]["degree"]["max_I"] for r in rs]
        ratio[m] = float(np.median([p / b for p, b in zip(pres, base, strict=True) if b]))
    out.update(passed=passed, choice=None if void else choice, pres_base_max_I_ratio=ratio)
    return out


# ---- forcing gate 2 (FORCING-GATE2-PREDATA-1211.md r1, frozen bf89c3fa) -------------------------

GATE2_CELLS = (("rank1", 1.0, DRIFT_SLACK), ("multi", 0.1, 0.025))
GATE2_NULL_DRAWS = 2000
GATE2_ARMS = ("BASE", *STAGE2_CANDIDATES)


def binom_bound(m, p=0.025, q=0.975):
    """c(M): the smallest c with P(X <= c) >= q for X ~ Binomial(m, p), exact (2a)."""
    from scipy.stats import binom

    if m == 0:
        return 0
    c = int(binom.ppf(q, m, p))
    if not (binom.cdf(c, m, p) >= q and (c == 0 or binom.cdf(c - 1, m, p) < q)):
        raise ValueError("REFUSED: binom.ppf disagrees with binom.cdf")
    return c


def gate2_null(born_rate, n, seed, stream_idx, draws=GATE2_NULL_DRAWS):
    """Section 2: the 97.5th percentile over `draws` of p90(sample) - p90(born), a sample being n born
    rates drawn with replacement; numpy.quantile default ("linear") for both p90s (2d)."""
    rng = np.random.default_rng([int(seed), 2, int(n), int(stream_idx)])
    born = float(np.quantile(born_rate, 0.9))
    idx = rng.integers(0, len(born_rate), size=(draws, int(n)))
    return float(np.quantile(np.quantile(born_rate[idx], 0.9, axis=1) - born, 0.975))


def _cell_id(stream, units):
    import hashlib

    return hashlib.sha256(f"{stream}|{','.join(map(str, sorted(units)))}".encode()).hexdigest()[:16]


def gate2_structure(seed, marks=DRIFT_MARKS, arms=GATE2_ARMS, plant=False):
    """Phase 1/2 shared: per mark and arm, the arm's pool (not yet run) and its merged bands. Returns
    ({mark: {arm: (pool, pre, w, bands)}}, snaps)."""
    from snn_data_lake.reservoir import recurrent_pool as rp

    snaps, _ = dose_snapshots(seed, coin=False, marks=(rp.N, *marks))
    out = {}
    for mark in marks:
        out[mark] = {}
        for arm in arms:
            pool, pre, w, _ = force_arm_pool(
                snaps[mark], seed, arm, plant=plant if arm != "BASE" else False
            )
            merged, _ = drift_bands(joiner_depths(pool)[0])
            out[mark][arm] = (pool, pre, w, merged)
    return out, snaps


def _cells_by_mark(struct, marks, arms):
    """2b/2e: per arm, the deduplicated band cells (stream, unit set) and the first mark each exists."""
    cells = {a: {} for a in arms}
    for mark in marks:
        for arm in arms:
            for stream, _, _ in GATE2_CELLS:
                for name, units in struct[mark][arm][3]:
                    cid = _cell_id(stream, units)
                    cells[arm].setdefault(
                        cid, {"stream": stream, "n": len(units), "first": mark, "band": name}
                    )
    return cells


def gate2_null_seed(seed, marks=DRIFT_MARKS, arms=GATE2_ARMS, plant=False):
    """Phase 1, one seed: structures, BASE's born rasters (gated stream/gain), the null per band size,
    and each arm's deduplicated cells with their first mark. No candidate raster is run."""
    from snn_data_lake.reservoir import recurrent_pool as rp

    struct, snaps = gate2_structure(seed, marks, arms, plant)
    born, born_p90 = {}, {}
    for stream, gain, _ in GATE2_CELLS:
        pool = copy_pool(snaps[marks[0]])
        inputs, _ = pool_stream(seed, stream, pool)
        rate = pool_raster(pool, inputs, "drive", gain).mean(axis=0)[: rp.N]
        born[stream], born_p90[stream] = rate, float(np.quantile(rate, 0.9))
    cells = _cells_by_mark(struct, marks, arms)
    sizes = {(c["stream"], c["n"]) for a in cells for c in cells[a].values()}
    null = {
        f"{s}:{n}": gate2_null(born[s], n, seed, [x[0] for x in GATE2_CELLS].index(s))
        for s, n in sorted(sizes)
    }
    return {
        "seed": seed,
        "plant": plant,
        "born_p90": born_p90,
        "null": null,
        "cells": cells,
        "born_rate_sha": {
            s: __import__("hashlib").sha256(born[s].tobytes()).hexdigest()[:16] for s in born
        },
    }


def gate2_summary(nulls, marks=DRIFT_MARKS):
    """2e: per arm and mark, M_m (cells assigned to marks <= m over all seeds and gated streams; multi
    only if born p90 < 0.95 on every seed) and c(M_m)."""
    multi_ok = all(n["born_p90"]["multi"] < ATTR_MULTI_CEIL for n in nulls)
    arms = list(nulls[0]["cells"])
    out = {"multi_gated": multi_ok, "M": {}, "c": {}}
    for arm in arms:
        out["M"][arm], out["c"][arm] = {}, {}
        for m in marks:
            count = sum(
                1
                for n in nulls
                for c in n["cells"][arm].values()
                if c["first"] <= m and (c["stream"] == "rank1" or multi_ok)
            )
            out["M"][arm][m], out["c"][arm][m] = count, binom_bound(count)
    return out


def gate2_seed(seed, null_row, marks=DRIFT_MARKS, arms=GATE2_ARMS, plant=False):
    """Phase 2, one seed: rebuilds the structures, refuses if any cell differs from phase 1's, checks
    born rates byte-equal to phase 1's in every arm and mark, then runs every arm's gated rasters.
    Per arm and mark: overall gaps per stream; per cell id: gap (cells assigned to a mark are judged
    from that mark's raster); report-only depth-0 gap, max I out-degree, autapses."""
    import hashlib

    from snn_data_lake.reservoir import recurrent_pool as rp

    struct, snaps = gate2_structure(seed, marks, arms, plant)
    cells = _cells_by_mark(struct, marks, arms)
    if json_digest(cells) != json_digest(null_row["cells"]):
        raise ValueError(f"REFUSED: seed {seed}'s cells differ from phase 1's")
    rows = {a: {} for a in arms}
    for mark in marks:
        for arm in arms:
            pool0, pre, w, merged = struct[mark][arm]
            entry = {"overall": {}, "cells": {}, "born_equal": True}
            for stream, gain, _ in GATE2_CELLS:
                pool = copy_pool(pool0)
                inputs, _ = pool_stream(seed, stream, pool)
                rate = pool_raster(pool, inputs, "drive", gain).mean(axis=0)
                b = rate[: rp.N]
                if (
                    hashlib.sha256(b.tobytes()).hexdigest()[:16]
                    != null_row["born_rate_sha"][stream]
                ):
                    entry["born_equal"] = False
                born = float(np.quantile(b, 0.9))
                entry["overall"][stream] = float(np.quantile(rate[rp.N : mark], 0.9)) - born
                for _name, units in merged:
                    cid = _cell_id(stream, units)
                    entry["cells"][cid] = float(np.quantile(rate[units], 0.9)) - born
            signs = np.asarray(snaps[mark].signs, dtype=np.int64)
            entry["max_I"] = _degree_cost(pre, signs, mark)["max_I"]
            entry["autapses"] = int(np.sum(pre[rp.N : mark] == np.arange(rp.N, mark)[:, None]))
            rows[arm][mark] = entry
    return {"seed": seed, "plant": plant, "arms": rows}


def int_keys(obj):
    """JSON round trip: digit-string keys back to int (marks)."""
    if isinstance(obj, dict):
        return {
            (int(k) if isinstance(k, str) and k.isdigit() else k): int_keys(v)
            for k, v in obj.items()
        }
    if isinstance(obj, list):
        return [int_keys(v) for v in obj]
    return obj


def json_digest(obj):
    import hashlib
    import json

    return hashlib.sha256(json.dumps(obj, sort_keys=True, default=str).encode()).hexdigest()


def _gate2_marks(arm, seeds_rows, nulls, summary, marks, streams=("rank1", "multi")):
    """Per mark: (passes, overall breaches, B_m, M_m, c_m) for one arm over the given streams."""
    by_null = {n["seed"]: n for n in nulls}
    res = {}
    for m in marks:
        overall, breaches, count = [], 0, 0
        for r in seeds_rows:
            nrow = by_null[r["seed"]]
            for stream, _, slack in GATE2_CELLS:
                if stream not in streams or (stream == "multi" and not summary["multi_gated"]):
                    continue
                g = r["arms"][arm][m]["overall"][stream]
                if g > slack:
                    overall.append([r["seed"], stream, g])
            for cid, c in nrow["cells"][arm].items():
                if c["first"] > m or c["stream"] not in streams:
                    continue
                if c["stream"] == "multi" and not summary["multi_gated"]:
                    continue
                count += 1
                slack = max(
                    dict((s, x) for s, _, x in GATE2_CELLS)[c["stream"]],
                    nrow["null"][f"{c['stream']}:{c['n']}"],
                )
                if r["arms"][arm][c["first"]]["cells"][cid] > slack:
                    breaches += 1
        cm = binom_bound(count)
        res[m] = {
            "pass": not overall and breaches <= cm,
            "overall_breaches": overall,
            "B": breaches,
            "M": count,
            "c": cm,
        }
    return res


def gate2_reading(
    rows,
    nulls,
    summary,
    plant_rows,
    plant_nulls,
    plant_summary,
    pres_signed,
    marks_fn=None,
    plant_streams=("rank1", "multi"),
):
    """Gate 2's reading: VOID unless BASE fails rank1 at a mark; per candidate the marks, lift_to,
    plant (x3 must fail at the first mark on each gated stream), soundness (born equal), the choice
    rule as stage 2; report-only ratio, autapses, depth-free overall gaps. `marks_fn` (gate 3 only):
    the per-mark judge, default gate 2's own. `plant_streams` (gate 4 r1 only): the streams the
    plant must fail on."""
    _gate2_marks = marks_fn or globals()["_gate2_marks"]
    rows, nulls, summary = int_keys(rows), int_keys(nulls), int_keys(summary)
    plant_rows, plant_nulls = int_keys(plant_rows), int_keys(plant_nulls)
    plant_summary = int_keys(plant_summary)
    marks = sorted({int(m) for r in rows for m in r["arms"]["BASE"]})
    base = _gate2_marks("BASE", rows, nulls, summary, marks, streams=("rank1",))
    void = all(v["pass"] for v in base.values())
    out = {"void": void, "base_rank1": base, "arms": {}, "summary": summary}
    passed = []
    for arm in STAGE2_CANDIDATES:
        by = _gate2_marks(arm, rows, nulls, summary, marks)
        lift = None
        for m in marks:
            if not by[m]["pass"]:
                break
            lift = m
        first = min(int(m) for m in plant_rows[0]["arms"][arm])
        plant = {
            s: not _gate2_marks(arm, plant_rows, plant_nulls, plant_summary, [first], (s,))[first][
                "pass"
            ]
            for s in plant_streams
            if s == "rank1" or plant_summary["multi_gated"]
        }
        sound = all(r["arms"][arm][m]["born_equal"] for r in rows for m in marks)
        arm_void = not plant or not all(plant.values())
        if all(v["pass"] for v in by.values()) and sound and not arm_void and not void:
            passed.append(arm)
        g_last = float(np.median([r["arms"][arm][marks[-1]]["overall"]["rank1"] for r in rows]))
        out["arms"][arm] = {
            "by_mark": by,
            "lift_to": None if arm_void else lift,
            "plant_fires": plant,
            "void": arm_void,
            "sound": sound,
            "G_last": g_last,
        }
    if len(passed) == 2 and pres_signed:
        passed.sort(key=lambda a: (FORCE_LAWS[a], abs(out["arms"][a]["G_last"])))
        choice = passed[0]
    elif len(passed) == 2:
        choice = "MAG_RMS"
    else:
        choice = passed[0] if passed else None
    out["passed"], out["choice"] = passed, None if void else choice
    out["pres_base_max_I_ratio"] = {
        m: float(
            np.median([r["arms"]["PRES"][m]["max_I"] / r["arms"]["BASE"][m]["max_I"] for r in rows])
        )
        for m in marks
    }
    return out


# ---- forcing gate 3: shadow-born reference (FORCING-GATE3-SHADOW-PREDATA-1211.md r0, frozen) ----

GATE3_SHADOWS = 3840  # n_max: the joiner count at 4,096


def born_law_row(rng, k, w, n_born):
    """One row by the born draw's call order (_lsm_draw): k pairs (randrange(n_born), uniform(-w, w))."""
    row = [(rng.randrange(n_born), rng.uniform(-w, w)) for _ in range(k)]
    return [p for p, _ in row], [x for _, x in row]


def _shadow_key(seed, i):
    return int(np.random.SeedSequence([int(seed), 3, 1, int(i)]).generate_state(1, np.uint64)[0])


def shadow_rows(seed, k, w, n=GATE3_SHADOWS):
    """Section 2: n shadow rows by pure born law (pres from born units only, uniform(-w, w)), shadow
    i on its own keyed random.Random; encoder rows N(0, 1)/8 from default_rng([seed, 3, 0])."""
    import random

    from snn_data_lake.reservoir import recurrent_pool as rp

    rows = [born_law_row(random.Random(_shadow_key(seed, i)), k, w, rp.N) for i in range(n)]
    pre = np.array([r[0] for r in rows], dtype=np.int64)
    ws = np.array([r[1] for r in rows], dtype=np.float64)
    enc = np.random.default_rng([int(seed), 3, 0]).standard_normal((n, rp.N_IN)) / 8
    return pre, ws, enc


def born_law_reproduces(seed):
    """Red (iii): born_law_row, fed the born draw's own generator after its n consumed draws,
    reproduces make_reservoir(seed)'s born rows byte-equal."""
    import random

    from snn_data_lake.engine.brain import make_reservoir, reservoir_recording_seed
    from snn_data_lake.reservoir import recurrent_pool as rp

    pool = make_reservoir(seed)
    rng = random.Random(rp.realization_seed("lsm", reservoir_recording_seed(seed)))
    for _ in range(rp.N):
        rng.uniform(-1, 1)
    rows = [born_law_row(rng, pool.config["k"], pool.config["w"], rp.N) for _ in range(rp.N)]
    pre = np.array([r[0] for r in rows], dtype=np.int64)
    ws = np.array([r[1] for r in rows], dtype=np.float64)
    return bool(
        np.array_equal(pre, np.asarray(pool.pre)[: rp.N])
        and np.array_equal(ws, np.asarray(pool.w, dtype=np.float64)[: rp.N])
    )


def shadow_pool(born, seed, n=GATE3_SHADOWS):
    """The reference pool: the born pool's rows plus n shadow rows appended; no row names a shadow."""
    from snn_data_lake.reservoir import recurrent_pool as rp

    spre, sw, senc = shadow_rows(seed, born.config["k"], born.config["w"], n)
    pre = np.vstack([np.asarray(born.pre)[: rp.N], spre])
    w = np.vstack([np.asarray(born.w, dtype=np.float64)[: rp.N], sw])
    w_in = np.vstack([np.asarray(born.w_in, dtype=np.float64)[: rp.N], senc])
    pool = rp.KernelLsmPool(pre, w, born.config, born.form, w_in, window=0, s_settle=born.s_settle)
    return pool, spre, senc


def gate3_null(shadow_rate, n, seed, stream_idx, draws=GATE2_NULL_DRAWS):
    """Section 3: the 97.5th percentile over `draws` of p90(n draws) - p90(n draws), both drawn with
    replacement from the first n shadow rates; numpy.quantile "linear"."""
    rng = np.random.default_rng([int(seed), 3, 2, int(n), int(stream_idx)])
    pool = np.asarray(shadow_rate[: int(n)])
    diffs = np.empty(draws)
    for d in range(draws):  # one draw at a time: n up to 3,840 x 2,000 draws would be 120 MB
        a = pool[rng.integers(0, n, size=int(n))]
        b = pool[rng.integers(0, n, size=int(n))]
        diffs[d] = np.quantile(a, 0.9) - np.quantile(b, 0.9)
    return float(np.quantile(diffs, 0.975))


def _sha16(a):
    import hashlib

    return hashlib.sha256(np.asarray(a).tobytes()).hexdigest()[:16]


def gate3_null_seed(seed, marks=DRIFT_MARKS, arms=GATE2_ARMS, plant=False):
    """Phase 1, one seed: structures, BASE's born rasters, the shadow rasters (reference, not
    candidate), reds (i), (ii), (iv), (v), and every overall and band bar from the shadow rates."""
    from snn_data_lake.engine.brain import reservoir_recording_seed
    from snn_data_lake.reservoir import recurrent_pool as rp

    struct, snaps = gate2_structure(seed, marks, arms, plant)
    born_snap = snaps[rp.N]
    born, born_p90, shadow, before = {}, {}, {}, {}
    for stream, gain, _ in GATE2_CELLS:
        pool = copy_pool(snaps[marks[0]])
        inputs, _ = pool_stream(seed, stream, pool)
        raster = pool_raster(pool, inputs, "drive", gain)
        before[stream] = _sha16(raster)
        born[stream] = raster.mean(axis=0)[: rp.N]
        born_p90[stream] = float(np.quantile(born[stream], 0.9))
    reds = {"i_born_equal": True, "ii_joiners_unchanged": True}
    reds["iii_born_law"] = born_law_reproduces(seed)
    spool, spre, senc = shadow_pool(born_snap, seed)
    for stream, gain, _ in GATE2_CELLS:
        pool = copy_pool(spool)
        inputs, _ = pool_stream(seed, stream, pool)
        raster = pool_raster(pool, inputs, "drive", gain)
        ref = copy_pool(snaps[marks[0]])
        ref_raster = pool_raster(ref, pool_stream(seed, stream, ref)[0], "drive", gain)
        reds["i_born_equal"] &= bool(np.array_equal(raster[:, : rp.N], ref_raster[:, : rp.N]))
        reds["ii_joiners_unchanged"] &= _sha16(ref_raster) == before[stream]
        shadow[stream] = raster.mean(axis=0)[rp.N :]
    joiner_rows = rp.w_in(reservoir_recording_seed(seed), marks[-1])[rp.N :]
    reds["iv_pres_born"] = bool(spre.min() >= 0 and spre.max() < rp.N)
    reds["v_encoder_fresh"] = not bool(
        {r.tobytes() for r in senc} & {r.tobytes() for r in joiner_rows}
    )
    cells = _cells_by_mark(struct, marks, arms)
    sizes = {(c["stream"], c["n"]) for a in cells for c in cells[a].values()}
    sizes |= {(s, m - rp.N) for s, _, _ in GATE2_CELLS for m in marks}
    idx = {s: i for i, (s, _, _) in enumerate(GATE2_CELLS)}
    null = {f"{s}:{n}": gate3_null(shadow[s], n, seed, idx[s]) for s, n in sorted(sizes)}
    shadow_p90 = {f"{s}:{n}": float(np.quantile(shadow[s][:n], 0.9)) for s, n in sorted(sizes)}
    return {
        "seed": seed,
        "plant": plant,
        "born_p90": born_p90,
        "shadow_p90": shadow_p90,
        "null": null,
        "cells": cells,
        "reds": reds,
        "born_rate_sha": {s: _sha16(born[s]) for s in born},
        "shadow_rate_sha": {s: _sha16(shadow[s]) for s in shadow},
        "shadow_rate": {s: shadow[s].tolist() for s in shadow},
        "encoder_rowsum_mean": {
            "born": float(np.asarray(born_snap.w_in)[: rp.N].sum(axis=1).mean()),
            "joiners": float(joiner_rows.sum(axis=1).mean()),
            "shadows": float(senc.sum(axis=1).mean()),
        },
    }


def gate3_seed(seed, null_row, marks=DRIFT_MARKS, arms=GATE2_ARMS, plant=False):
    """Phase 2, one seed: refuses unless cells and shadow rates match phase 1, then gate 2's rasters
    with every gap read against the shadow p90 at the cell's n; born-reference gaps beside."""
    from snn_data_lake.reservoir import recurrent_pool as rp

    struct, snaps = gate2_structure(seed, marks, arms, plant)
    if json_digest(_cells_by_mark(struct, marks, arms)) != json_digest(null_row["cells"]):
        raise ValueError(f"REFUSED: seed {seed}'s cells differ from phase 1's")
    spool, _, _ = shadow_pool(snaps[rp.N], seed)
    for stream, gain, _ in GATE2_CELLS:
        pool = copy_pool(spool)
        rate = pool_raster(pool, pool_stream(seed, stream, pool)[0], "drive", gain).mean(axis=0)
        if _sha16(rate[rp.N :]) != null_row["shadow_rate_sha"][stream]:
            raise ValueError(f"REFUSED: seed {seed}'s shadow rates differ from phase 1's")
    sp90 = null_row["shadow_p90"]
    rows = {a: {} for a in arms}
    for mark in marks:
        for arm in arms:
            pool0, pre, w, merged = struct[mark][arm]
            entry = {"overall": {}, "cells": {}, "born_ref": {}, "born_equal": True}
            for stream, gain, _ in GATE2_CELLS:
                pool = copy_pool(pool0)
                rate = pool_raster(pool, pool_stream(seed, stream, pool)[0], "drive", gain).mean(
                    axis=0
                )
                if _sha16(rate[: rp.N]) != null_row["born_rate_sha"][stream]:
                    entry["born_equal"] = False
                j90 = float(np.quantile(rate[rp.N : mark], 0.9))
                entry["overall"][stream] = j90 - sp90[f"{stream}:{mark - rp.N}"]
                entry["born_ref"][stream] = j90 - float(np.quantile(rate[: rp.N], 0.9))
                for _name, units in merged:
                    entry["cells"][_cell_id(stream, units)] = (
                        float(np.quantile(rate[units], 0.9)) - sp90[f"{stream}:{len(units)}"]
                    )
            signs = np.asarray(snaps[mark].signs, dtype=np.int64)
            entry["max_I"] = _degree_cost(pre, signs, mark)["max_I"]
            entry["autapses"] = int(np.sum(pre[rp.N : mark] == np.arange(rp.N, mark)[:, None]))
            rows[arm][mark] = entry
    return {"seed": seed, "plant": plant, "arms": rows}


def _gate3_marks(arm, seeds_rows, nulls, summary, marks, streams=("rank1", "multi")):
    """As _gate2_marks, with every slack max(fixed, two-sample shadow null at the cell's n): overall
    cells at n = joiner count, band cells at the band's size."""
    from snn_data_lake.reservoir import recurrent_pool as rp

    by_null = {n["seed"]: n for n in nulls}
    fixed = {s: x for s, _, x in GATE2_CELLS}
    res = {}
    for m in marks:
        overall, breaches, count = [], 0, 0
        for r in seeds_rows:
            nrow = by_null[r["seed"]]
            for stream, _, _ in GATE2_CELLS:
                if stream not in streams or (stream == "multi" and not summary["multi_gated"]):
                    continue
                g = r["arms"][arm][m]["overall"][stream]
                if g > max(fixed[stream], nrow["null"][f"{stream}:{m - rp.N}"]):
                    overall.append([r["seed"], stream, g])
            for cid, c in nrow["cells"][arm].items():
                if c["first"] > m or c["stream"] not in streams:
                    continue
                if c["stream"] == "multi" and not summary["multi_gated"]:
                    continue
                count += 1
                slack = max(fixed[c["stream"]], nrow["null"][f"{c['stream']}:{c['n']}"])
                if r["arms"][arm][c["first"]]["cells"][cid] > slack:
                    breaches += 1
        cm = binom_bound(count)
        res[m] = {
            "pass": not overall and breaches <= cm,
            "overall_breaches": overall,
            "B": breaches,
            "M": count,
            "c": cm,
        }
    return res


def gate3_reading(
    rows,
    nulls,
    summary,
    plant_rows,
    plant_nulls,
    plant_summary,
    pres_signed,
    plant_streams=("rank1", "multi"),
):
    """Gate 2's reading with gate 3's judge; any phase-1 red false on any seed VOIDs the read.
    Gate 4 r1: `plant_streams` = ("rank1",) when delta* was sized on rank1 alone."""
    out = gate2_reading(
        rows,
        nulls,
        summary,
        plant_rows,
        plant_nulls,
        plant_summary,
        pres_signed,
        _gate3_marks,
        plant_streams,
    )
    reds = {n["seed"]: n["reds"] for n in [*nulls, *plant_nulls]}
    out["reds"] = reds
    if not all(all(v.values()) for v in reds.values()):
        out.update(void=True, choice=None)
    return out


# ---- forcing gate 4: bar-sized plant (FORCING-GATE4-PLANT-PREDATA-1211.md) -----------------------

GATE4_GRID = (0.05, 0.10, 0.15, 0.20, 0.30, 0.40, 0.60, 0.80, 1.00)


def plant_shift(pre, w, signs, arm, delta, bound):
    """Gate 4's plant: every joiner entry whose pre is signed (a joiner, self included) moves by
    +delta * bound, clipped into its Dale interval inside the arm's bound (E [0, bound]; I
    [-c_I * bound, 0], c_I = 4 under MAG_RMS (A2), 1 otherwise). Born pres and born rows untouched.
    Returns (weights, {"mean_shift", "clip_share"})."""
    from snn_data_lake.reservoir import recurrent_pool as rp

    signs = np.asarray(signs, dtype=np.int64)
    out = np.asarray(w, dtype=np.float64).copy()
    rows, p = out[rp.N :], np.asarray(pre)[rp.N :]
    mask = p >= rp.N
    s = signs[p[mask]]
    c_i = MAG_RMS_C_I_MAX if arm == "MAG_RMS" else 1.0
    lo = np.where(s > 0, 0.0, -c_i * bound)
    hi = np.where(s > 0, bound, 0.0)
    raw = rows[mask] + delta * bound
    new = np.clip(raw, lo, hi)
    info = {
        "mean_shift": float((new - rows[mask]).mean()) if mask.any() else 0.0,
        "clip_share": float(np.mean(new != raw)) if mask.any() else 0.0,
    }
    rows[mask] = new
    return out, info


def gate4_sizing_seed(seed, grid=GATE4_GRID, arms=STAGE2_CANDIDATES):
    """Section 2, one dev seed at 1,024: the shadow bars (gate 3 phase 1), then per delta and arm the
    planted overall gaps vs the shadows on both streams, with the realised shift and clip share."""
    import json as _json

    mark = (1024,)
    null_row = int_keys(_json.loads(_json.dumps(gate3_null_seed(seed, marks=mark, arms=arms))))
    struct, snaps = gate2_structure(seed, mark, arms)
    out = {"seed": seed, "reds": null_row["reds"], "delta": {}}
    for d in grid:
        row = gate3_seed(seed, null_row, marks=mark, arms=arms, plant=d)
        cell = {}
        for arm in arms:
            pre, w = struct[1024][arm][1], struct[1024][arm][2]
            _, info = plant_shift(pre, w, snaps[1024].signs, arm, d, float(snaps[1024].config["w"]))
            cell[arm] = {**row["arms"][arm][1024]["overall"], **info}
        out["delta"][d] = cell
    return out


def gate4_realised(seed, delta, marks=DRIFT_MARKS, arms=STAGE2_CANDIDATES):
    """r1 change 2: per arm and mark, the plant's mean change in signed-pre entries and clip share
    (structure only; no raster)."""
    struct, snaps = gate2_structure(seed, marks, arms)
    return {
        arm: {
            m: plant_shift(
                struct[m][arm][1],
                struct[m][arm][2],
                snaps[m].signs,
                arm,
                delta,
                float(snaps[m].config["w"]),
            )[1]
            for m in marks
        }
        for arm in arms
    }


def gate4_delta(rows, grid=GATE4_GRID, arms=STAGE2_CANDIDATES):
    """Section 2 (r1): multi is sensitive iff some grid delta moves the multi gap >= 2x its fixed slack
    on every sizing seed for both candidates. Sensitive: delta* = the smallest delta meeting 2x on
    both streams (basis "both"); insensitive: the smallest meeting rank1 (basis "rank1"); else None."""
    fixed = {s: x for s, _, x in GATE2_CELLS}

    def met(d, streams):
        return all(r["delta"][d][a][s] >= 2 * fixed[s] for r in rows for a in arms for s in streams)

    sensitive = any(met(d, ("multi",)) for d in grid)
    streams = ("rank1", "multi") if sensitive else ("rank1",)
    for d in grid:
        if met(d, streams):
            return {
                "delta": d,
                "basis": "both" if sensitive else "rank1",
                "multi_sensitive": sensitive,
            }
    return {"delta": None, "basis": None, "multi_sensitive": sensitive}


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
