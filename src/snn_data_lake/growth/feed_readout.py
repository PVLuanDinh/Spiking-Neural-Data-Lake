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

import copy
import zlib

import numpy as np

import snn_data_lake.reservoir.recurrent_pool as rp
from snn_data_lake.growth.growable import grow_rows
from snn_data_lake.growth.grown_code import apply_unit_row, latencies
from snn_data_lake.growth.grown_feed import check_feed, feed_drive, random_feed
from snn_data_lake.infra.paired_statistic import T_BAR, contrast
from snn_data_lake.reservoir.recurrent_pool import KernelLsmPool


def _build_seed(seed):
    if type(seed) is not int or not (9000 <= seed < 9100 or 9900 <= seed < 10000):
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
    swaps = {}
    for row in ledger.events():
        if rp.replay_swap_rows(pool, row, swaps, pool_tag):
            continue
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
    """Stage an encoder swap on a brain's reservoir (encoder-swap note r2.9, reviewers C/D): drawn,
    tried on a COPY of the pool, journaled write-ahead on the ONE grower's Ledger (the base block
    once as an IMMORTAL row keyed by sha256, then the swap row citing it). The running pool is NOT
    changed: the caller judges retention on the returned copy and then calls commit_swap, or drops
    it (nothing to roll back; replay never applies a swap without its own commit row). REFUSED: the
    live home, an in-memory ledger, a swap outside a sleep, a second swap row of this pool in one
    sleep (sleep ids are unique across restarts: the caller passes the lake-restored sleep counter,
    and a reused id fails closed here), an untagged pool. Returns (staged, trial copy)."""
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
    trial = copy.deepcopy(pool)
    rp.apply_swap(trial, row, blocks)
    if swap == "block" and not any(
        r.get("kind") == rp.BLOCK_ROW and r.get("sha256") == row["block_sha256"] for r in rows
    ):
        ledger.record_event(rp.encoder_block_row(base))
    ledger.record_event(row)
    return {"row": row, "blocks": blocks}, trial


def commit_swap(pool, ledger, staged, *, sleep_id):
    """Commit a staged swap after retention was judged: checked by a dry apply on the running pool,
    then its OWN commit row (rp.swap_commit_row: pool tag, sleep id, swap digest, resulting crc) is
    written, then the running pool is swapped. REFUSED: the live home, a swap whose row is not in
    this lake, one already committed, one staged in another sleep than `sleep_id` (the current
    one), or a running pool that is no longer the one the swap was drawn on. A failed commit write
    leaves the encoder unswapped."""
    _refuse_live_home_swap(ledger)
    row, digest = staged["row"], rp.swap_digest(staged["row"])
    if row.get("sleep_id") != sleep_id:
        raise ValueError(
            f"REFUSED: this swap was staged in sleep {row.get('sleep_id')!r}, not {sleep_id!r}"
        )
    rows = ledger.events()
    if not any(r.get("kind") == rp.SWAP_ROW and rp.swap_digest(r) == digest for r in rows):
        raise ValueError("REFUSED: this swap was never journaled in this lake")
    if any(r.get("kind") == rp.SWAP_COMMIT_ROW and r.get("swap_digest") == digest for r in rows):
        raise ValueError("REFUSED: this swap is already committed")
    rp.apply_swap(pool, row, staged["blocks"], dry=True)
    ledger.record_event(rp.swap_commit_row(row))
    return rp.apply_swap(pool, row, staged["blocks"])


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
