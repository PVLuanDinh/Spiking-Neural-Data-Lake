"""The F5 join law (join_law_ordinal.v1) and the A2 feed-column law it draws with, split out of
`feed_readout` on 2026-12-17 (PR 102, lens A+B gate ruling) so that bind_engine's live check
(`check_feed_law`) does not make `feed_readout` reachable: that module's T117a join seam stays
dormant under its dormancy_gate EXEMPT row. Bodies unchanged; `feed_readout` re-exports every
name. This module imports no `feed_readout` and no instruments module."""

import zlib

import numpy as np


def _feed_p(pool):
    """A2's feed coin: A4's 2/(N+1), frozen with the on-hold contrast. Not the join coin
    (KernelLsmPool._retarget_p, rescaled 2026-12-11); the contrast cannot run above 256 units
    without its own amendment (the sign-mix drift moves expected_out_degree too)."""
    return 2 / (pool.n + 1)


def join_law_feed_column(pool, seed, unit_id, sign):
    """A grown unit's posed-path feed column by the pool's join law (JOIN-CONTRAST-PREREG-DRAFT
    amendment A2; the binding law's home is amendment (d) of g3-growth-loop.md, settled by reviewers
    C and D). Every pool ENTRY (row i, slot j) whose weight has the unit's sign (np.sign(w) == sign,
    so a zero weight never matches) tosses A4's coin, 2/(N+1), as KernelLsmPool.draw_join did
    before its 2026-12-11 rescale (frozen here); a hit adds |uniform(0, w)| x sign / g to entry i of
    the column (hits on one row add), g the pool's input gain (external drive is multiplied by g before the kernel; recurrent
    weights are delivered directly), so one hit at full PSP delivers one joined unit's synaptic
    event. Entry (i, j) draws coin then weight from numpy's default_rng([seed, unit_id, i, j]) alone.
    The column is fixed at admission (`feed_column_record` journals it): a pool unit added later
    takes a zero entry, never a re-derived one. Returns pool.n floats."""
    sign = 1 if sign > 0 else -1
    chance, bound = _feed_p(pool), float(pool.config["w"])
    col = np.zeros(pool.n)
    for i, j in zip(*np.nonzero(np.sign(pool.w) == sign), strict=True):
        rng = np.random.default_rng([int(seed), int(unit_id), int(i), int(j)])
        if rng.random() < chance:
            col[i] += sign * float(rng.uniform(0.0, bound)) / float(pool.g)
    return col


JOIN_LAW_ORDINAL = "join_law_ordinal.v1"


_FEED_LAW_KEYS = frozenset({"name", "seed", "problem_id", "batch", "pool_fingerprint"})


def ordinal_unit_key(problem_id, ordinal):
    """F5 lift (route c): the join law's stream key for a problem's birth ordinal (not the
    lake-unique unit id, which depends on other problems' births)."""
    return zlib.crc32(f"feed:{problem_id}:{int(ordinal)}".encode("ascii"))


def ordinal_sign(ordinal, batch):
    """Dale by ordinal, fixed before data: every lifetime batch's LAST unit is inhibitory
    (pilot_unit_sign's rule at the problem's lifetime batch)."""
    return -1 if int(ordinal) % int(batch) == int(batch) - 1 else 1


def ordinal_law_column(pool, seed, problem_id, ordinal, batch):
    """join_law_ordinal.v1: the column the law gives `problem_id`'s birth `ordinal`."""
    col = join_law_feed_column(
        pool, seed, ordinal_unit_key(problem_id, ordinal), ordinal_sign(ordinal, batch)
    )
    return [float(w) for w in col]


def check_feed_law(law, projections, pool, problem_id, seed, *, batch):
    """F5 lift: bind's check. No law block -> every column zero (FEED_LAW_MISSING otherwise). A law
    block -> exactly the law's keys, name, problem, seed (the factory's), the problem's LIFETIME
    `batch` (FEED_LAW_BATCH; a law block with no lifetime batch named is refused too: reviewer D2,
    2026-12-21) and this pool's structure (FEED_LAW_POOL), and EVERY entry recomputed equal
    (FEED_LAW_MISMATCH)."""
    from snn_data_lake.readout.posed_problem import _need

    if law is None:
        _need(
            not any(any(e["feed"]) for e in projections.values()),
            "FEED_LAW_MISSING: a non-zero feed table carries a join_law_ordinal.v1 law block",
        )
        return
    _need(
        type(law) is dict
        and set(law) == _FEED_LAW_KEYS
        and law["name"] == JOIN_LAW_ORDINAL
        and law["problem_id"] == problem_id
        and type(law["seed"]) is int
        and law["seed"] == seed
        and type(law["batch"]) is int
        and law["batch"] > 0,
        f"FEED_LAW_MISMATCH: law block {law!r} (name, problem, seed or batch)",
    )
    _need(
        batch is not None and law["batch"] == batch,
        f"FEED_LAW_BATCH: the law block names batch {law['batch']}; the problem's lifetime "
        f"batch is {batch}",
    )
    _need(
        law["pool_fingerprint"] == [int(pool.n), int(pool.params_fingerprint())],
        f"FEED_LAW_POOL: drawn on pool {law['pool_fingerprint']}, binding on "
        f"{[int(pool.n), int(pool.params_fingerprint())]}",
    )
    for k, entry in sorted(projections.items(), key=lambda kv: int(kv[0])):
        want = ordinal_law_column(pool, seed, problem_id, int(k), law["batch"])
        _need(entry["feed"] == want, f"FEED_LAW_MISMATCH: ordinal {k} is off the law")
