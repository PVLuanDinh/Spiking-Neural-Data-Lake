"""The F5 join law (join_law_ordinal.v1) and the A2 feed-column law it draws with, split out of
`feed_readout` on 2026-12-17 (PR 102, lens A+B gate ruling) so that bind_engine's live check
(`check_feed_law`) does not make `feed_readout` reachable: that module's T117a join seam stays
dormant under its dormancy_gate EXEMPT row. Bodies unchanged; `feed_readout` re-exports every
name. This module imports no `feed_readout` and no instruments module."""

import zlib

import numpy as np


def _feed_p(pool):
    """A2's feed coin: A4's 2/(N+1), N the pool's BORN units, frozen with the on-hold contrast. Not the join coin
    (KernelLsmPool._retarget_p, rescaled 2026-12-11); the contrast cannot run above 256 units
    without its own amendment (the sign-mix drift moves the expected out-degree too)."""
    return 2 / (pool.n0 + 1)


def _first_draws(words):
    """`np.random.default_rng([a, b, c, d]).random()` for many (a, b, c, d) at once, bit for bit:
    numpy's SeedSequence, its PCG64 and the first draw, on arrays. `words`: four uint32 arrays."""
    u32, u64 = np.uint32, np.uint64

    def hashed(v, k, mult):
        v = (v ^ u32(k[0])) * u32(k[0] * mult & 0xFFFFFFFF)
        k[0] = k[0] * mult & 0xFFFFFFFF
        return v ^ (v >> u32(16))

    k = [0x43B0D7E5]
    pool = [hashed(w, k, 0x931E8875) for w in words]
    for a in range(4):
        for b in range(4):
            if a != b:
                r = u32(0xCA01F9DD) * pool[b] - u32(0x4973F715) * hashed(pool[a], k, 0x931E8875)
                pool[b] = r ^ (r >> u32(16))
    k = [0x8B51F9DD]
    half = [hashed(pool[i % 4], k, 0x58F38DED).astype(u64) for i in range(8)]
    s_hi, s_lo, q_hi, q_lo = (half[i] | half[i + 1] << u64(32) for i in (0, 2, 4, 6))
    i_hi, i_lo = q_hi << u64(1) | q_lo >> u64(63), q_lo << u64(1) | u64(1)
    m_hi, m_lo, low = u64(2549297995355413924), u64(4865540595714422341), u64(0xFFFFFFFF)

    def add(a_hi, a_lo, b_hi, b_lo):
        lo = a_lo + b_lo
        return a_hi + b_hi + (lo < a_lo), lo

    def step(hi, lo):  # state x multiplier + increment, mod 2^128
        a0, a1, b0, b1 = lo & low, lo >> u64(32), m_lo & low, m_lo >> u64(32)
        mid = a1 * b0 + (a0 * b0 >> u64(32))
        top = a1 * b1 + (mid >> u64(32)) + ((mid & low) + a0 * b1 >> u64(32))
        return add(top + hi * m_lo + lo * m_hi, lo * m_lo, i_hi, i_lo)

    hi, lo = step(*step(*add(i_hi, i_lo, s_hi, s_lo)))
    x, turn = hi ^ lo, hi >> u64(58)
    x = x >> turn | x << (u64(64) - turn & u64(63))
    return (x >> u64(11)) * 2.0**-53


def join_law_feed_column(pool, seed, unit_id, sign):
    """A grown unit's posed-path feed column by the pool's join law (JOIN-CONTRAST-PREREG-DRAFT
    amendment A2; the binding law's home is amendment (d) of g3-growth-loop.md, settled by reviewers
    C and D). Every pool ENTRY (row i, slot j) whose weight has the unit's sign (np.sign(w) == sign,
    so a zero weight never matches) tosses A4's coin, 2/(N+1), as KernelLsmPool.draw_join did
    before its 2026-12-11 rescale (frozen here); a hit adds |uniform(0, w)| x sign / g to entry i of
    the column (hits on one row add), g the pool's input gain (external drive is multiplied by g before the kernel; recurrent
    weights are delivered directly), so one hit at full PSP delivers one joined unit's synaptic
    event. Entry (i, j) draws coin then weight from numpy's default_rng([seed, unit_id, i, j]) alone.
    The column is fixed at admission: a pool unit added later
    takes a zero entry, never a re-derived one. Drawn on the born rows alone (2026-12-28), so a join
    moves no later unit's column. Returns pool.n0 floats, one per born unit."""
    sign = 1 if sign > 0 else -1
    chance, bound = _feed_p(pool), float(pool.config["w"])
    col = np.zeros(pool.n0)
    row, slot = np.nonzero(np.sign(pool.w[: pool.n0]) == sign)
    if (
        max(int(seed), int(unit_id)) < 2**32
    ):  # one word each: the coins on arrays, then the hits alone
        words = [np.full(len(row), int(x), np.uint32) for x in (seed, unit_id)]
        hit = _first_draws([*words, row.astype(np.uint32), slot.astype(np.uint32)]) < chance
        row, slot = row[hit], slot[hit]
    for i, j in zip(row, slot, strict=True):
        rng = np.random.default_rng([int(seed), int(unit_id), int(i), int(j)])
        if rng.random() < chance:
            col[i] += sign * float(rng.uniform(0.0, bound)) / float(pool.g)
    return col


JOIN_LAW_ORDINAL = "join_law_ordinal.v1"
#: G3 growth fix (reviewers A and B, 2026-12-23): v1's columns times `ordinal_gain`, and every unit
#: that fired delivers the same strength whatever its step (its birth row names this law, and
#: PosedActor reads the pulse per unit). The two go together: the block states both.
JOIN_LAW_ORDINAL_V3 = "join_law_ordinal.v3"
EQUAL_PULSE = "equal"


_FEED_LAW_KEYS = frozenset({"name", "seed", "problem_id", "batch", "pool_fingerprint"})


def ordinal_unit_key(problem_id, ordinal):
    """F5 lift (route c): the join law's stream key for a problem's birth ordinal (not the
    lake-unique unit id, which depends on other problems' births)."""
    return zlib.crc32(f"feed:{problem_id}:{int(ordinal)}".encode("ascii"))


def ordinal_sign(ordinal, batch):
    """Dale by ordinal, fixed before data: every lifetime batch's LAST unit is inhibitory
    (pilot_unit_sign's rule at the problem's lifetime batch)."""
    return -1 if int(ordinal) % int(batch) == int(batch) - 1 else 1


def ordinal_gain(pool):
    """v3's gain, from the pool it binds on: twice the drive that takes a pool unit to threshold over
    the largest recurrent weight (8.0 on the plain 256-unit pool). A plain KernelLsmPool only: no slow
    units and no other neuron kinds, whose drive to threshold is not `THR`."""
    from snn_data_lake.growth.neuron_zoo import PURE_LIF
    from snn_data_lake.reservoir.recurrent_pool import KernelLsmPool

    plain = type(pool) is KernelLsmPool and pool._slow is None and pool._spec == PURE_LIF
    if not plain:
        raise ValueError("REFUSED: join_law_ordinal.v3 binds on a plain KernelLsmPool")
    return 2.0 * float(pool.THR) / float(pool.config["w"])


def law_terms(pool, name):
    """The fields a law's block adds to v1's."""
    if name != JOIN_LAW_ORDINAL_V3:
        return {}
    return {"gain": ordinal_gain(pool), "pulse": EQUAL_PULSE}


def ordinal_law_column(pool, seed, problem_id, ordinal, batch, name=JOIN_LAW_ORDINAL):
    """The column the law `name` gives `problem_id`'s birth `ordinal` (v1's draw; v3 scales it)."""
    col = join_law_feed_column(
        pool, seed, ordinal_unit_key(problem_id, ordinal), ordinal_sign(ordinal, batch)
    )
    gain = law_terms(pool, name).get("gain", 1.0)
    return [float(w) * gain for w in col]


def check_law_pool(law, pool):
    """FEED_LAW_POOL: the pool is the one the law's columns were drawn on. At the bind and, since
    2026-12-28, at every admission (owed since 2026-12-05)."""
    from snn_data_lake.readout.posed_problem import _need

    now = [int(pool.n), int(pool.params_fingerprint())]
    _need(
        law["pool_fingerprint"] == now,
        f"FEED_LAW_POOL: drawn on pool {law['pool_fingerprint']}, now {now}",
    )


def check_feed_law(law, projections, pool, problem_id, seed, *, batch):
    """F5 lift: bind's check. No law block -> every column zero (FEED_LAW_MISSING otherwise). A law
    block -> exactly the law's keys, name, problem, seed (the factory's), the problem's LIFETIME
    `batch` (FEED_LAW_BATCH; a law block with no lifetime batch named is refused too: reviewer D2,
    2026-12-21) and this pool's structure (FEED_LAW_POOL), and EVERY entry recomputed equal
    (FEED_LAW_MISMATCH)."""
    from snn_data_lake.readout.posed_problem import _need

    v3 = type(law) is dict and law.get("name") == JOIN_LAW_ORDINAL_V3
    if law is None:
        _need(
            not any(any(e["feed"]) for e in projections.values()),
            "FEED_LAW_MISSING: a non-zero feed table carries a join_law_ordinal.v1 law block",
        )
        return
    _need(
        type(law) is dict
        and set(law) == _FEED_LAW_KEYS | ({"gain", "pulse"} if v3 else set())
        and (v3 or law["name"] == JOIN_LAW_ORDINAL)
        and (not v3 or law["pulse"] == EQUAL_PULSE and law["gain"] == ordinal_gain(pool))
        and law["problem_id"] == problem_id
        and type(law["seed"]) is int
        and law["seed"] == seed
        and type(law["batch"]) is int
        and law["batch"] > 0,
        f"FEED_LAW_MISMATCH: law block {law!r} (name, problem, seed, batch, gain or pulse)",
    )
    _need(
        batch is not None and law["batch"] == batch,
        f"FEED_LAW_BATCH: the law block names batch {law['batch']}; the problem's lifetime "
        f"batch is {batch}",
    )
    check_law_pool(law, pool)
    for k, entry in sorted(projections.items(), key=lambda kv: int(kv[0])):
        want = ordinal_law_column(pool, seed, problem_id, int(k), law["batch"], law["name"])
        _need(entry["feed"] == want, f"FEED_LAW_MISMATCH: ordinal {k} is off the law")
