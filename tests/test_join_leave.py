"""T117a r3 point 2 (docs/handoff/JOIN-CALLER-DESIGN-1205.md, DECIDED): a joined unit can leave.

The join row journals the prior source of every entry it re-points; a leave row restores them
(following the chain when a later join re-pointed the same entry) and masks the unit's own row and
encoder row. N never shrinks, no ledger row is deleted. Build fixtures only."""

import copy

import numpy as np
import pytest

import snn_data_lake.reservoir.recurrent_pool as rp
from snn_data_lake.growth.feed_readout import join_fed_unit, leave_joined_unit, rebuild_joined_pool
from snn_data_lake.growth.grown_code import GrownUnit
from snn_data_lake.growth.growth_loop import BudgetValues, Ledger, make_admission
from snn_data_lake.reservoir.recurrent_pool import KernelLsmPool

TUNED = {"k": 8, "w": 0.25, "lambda": 0.9, "g": 4, "T_in": 1}
VALUES = BudgetValues(first=52, beta=1.5, k_max=3)
ADMISSION = make_admission(
    site=(0.5 / 14, 1.5 / 4), centre_um=(0.0, 0.0), density_per_mm2=2.7e4, seed=9000
)


def NO_SOLVED(_pool, _left_units):  # noqa: N802 - a read over no solved problem (no readers)
    return {}


def _born():
    _, pre, w = rp._lsm_draw(rp.realization_seed("lsm", rp.DEV_SEED), rp.N, TUNED["k"], TUNED["w"])
    return KernelLsmPool(pre, w, TUNED, w_in=rp.w_in(rp.DEV_SEED), window=0)


def _row(pool):
    return rp.w_in(rp.DEV_SEED, pool.n + 1)[pool.n]


def _admitted(tmp_path, ids=(40, 41, 42)):
    ledger = Ledger(tmp_path / "lake.bin", VALUES)
    batch = tuple(
        GrownUnit(uid, (0.0,) * 52, 1.0, 12, -1 if i == len(ids) - 1 else 1, (0.0,))
        for i, uid in enumerate(ids)
    )
    labels, _ = ADMISSION(batch, "p", 0, resolve_problem=lambda p: True, known_unit=lambda u: False)
    ledger.record_units(batch, labels, "p", 0)
    return ledger, batch


def _feed(rows, batch):
    magnitude = np.abs(np.random.default_rng(5).standard_normal((rows, len(batch))))
    return magnitude * np.array([u.sign for u in sorted(batch, key=lambda u: u.unit_id)])


def _spikes(pool, percepts, feed=None):
    """Every tick's fired mask over `percepts` (the pool's observer sees settling ticks too)."""
    seen, observer = [], pool.observer
    pool.observer = lambda _, activity: seen.append(np.asarray(activity).copy())
    try:
        for x in percepts:
            pool.percept(x) if feed is None else pool.percept_fed(x, feed)
    finally:
        pool.observer = observer
    return np.array(seen)


def _restored_to_born(pool, born):
    """ "Restores the earlier pool" by behaviour (N stays larger, so fingerprints cannot match): the
    born units' spike trains equal a never-joined twin's on the same input, a unit that left never
    fires, and the born rows are back bit for bit."""
    n = born.n
    assert np.array_equal(pool.pre[:n], born.pre) and np.array_equal(pool.w[:n], born.w)
    percepts = rp.random_percepts(9900, 6)
    joined, twin = _spikes(pool, percepts), _spikes(born, percepts)
    np.testing.assert_array_equal(joined[:, :n], twin)
    assert twin.any() and not joined[:, sorted(pool._left)].any()


def test_join_row_journals_prior_sources_and_a_version():
    pool = _born()
    before = pool.pre.copy()
    record = pool.join(1, 9901, _row(pool), coin=True)
    assert record["schema"] == rp.JOIN_SCHEMA
    assert len(record["prior"]) == len(record["retargeted"]) > 0  # non-vacuous
    assert record["prior"] == [int(before[i, c]) for i, c in record["retargeted"]]


def test_join_then_leave_restores_the_earlier_pool():
    born, pool = _born(), _born()
    pool.join(1, 9901, _row(pool), coin=True)
    assert np.any(pool.pre == rp.N)  # the join re-pointed something
    leave = pool.plan_leave(rp.N)
    pool.apply_leave(leave)
    assert pool.n == rp.N + 1  # N never shrinks
    _restored_to_born(pool, born)


def test_leave_follows_the_chain_in_either_order():
    """A later join can re-point an entry the earlier joined unit took; leaving restores the
    original source whichever unit leaves first."""
    seed = next(
        s
        for s in range(9900, 10000)
        if (lambda p: (p.join(1, 9901, _row(p), coin=True), p.join(1, s, _row(p), coin=True))[1])(
            _born()
        )["prior"].count(rp.N)
    )
    for order in ((rp.N, rp.N + 1), (rp.N + 1, rp.N)):
        born, pool = _born(), _born()
        pool.join(1, 9901, _row(pool), coin=True)
        pool.join(1, seed, _row(pool), coin=True)
        for unit in order:
            pool.apply_leave(pool.plan_leave(unit))
        _restored_to_born(pool, born)


def test_leave_refusals_write_nothing():
    pool = _born()
    with pytest.raises(ValueError, match="REFUSED"):  # a born unit never joined
        pool.plan_leave(0)
    pool.join(1, 9901, _row(pool), coin=True)
    leave = pool.plan_leave(rp.N)
    forged = dict(leave, restored=[[0, 0, 1]])
    before = copy.deepcopy(pool.params())
    with pytest.raises(ValueError, match="REFUSED"):  # not the plan the pool's history makes
        pool.apply_leave(forged)
    with pytest.raises(ValueError, match="REFUSED"):  # made for another N
        pool.apply_leave(dict(leave, n=rp.N + 5))
    assert all(np.array_equal(before[k], v) for k, v in pool.params().items())
    pool.apply_leave(leave)
    with pytest.raises(ValueError, match="REFUSED"):  # a unit leaves once
        pool.plan_leave(rp.N)


def test_leave_is_journaled_write_ahead_and_rebuilt_on_restart(tmp_path):
    ledger, batch = _admitted(tmp_path)
    live, w = _born(), _feed(rp.N, batch)
    w, rest, _ = join_fed_unit(live, w, batch, 40, _row(live), ledger, pool_tag="t", coin=True)
    w, rest, _ = join_fed_unit(live, w, rest, 42, _row(live), ledger, pool_tag="t", coin=True)
    leave_joined_unit(live, 40, ledger, pool_tag="t", read_held=NO_SOLVED, readers=())
    kinds = [r["kind"] for r in ledger.events() if r["kind"] in ("join", "leave")]
    assert kinds == ["join", "join", "leave"]
    assert any(r["unit_id"] == 40 for r in ledger.units())  # its birth row stays
    pool, feed, _ = rebuild_joined_pool(_born(), _feed(rp.N, batch), batch, ledger, pool_tag="t")
    assert pool.n == live.n == rp.N + 2
    assert pool.params_fingerprint() == live.params_fingerprint()
    assert np.array_equal(pool.w_in, live.w_in) and np.array_equal(feed, w)
    with pytest.raises(ValueError, match="REFUSED"):  # a unit that never joined cannot leave
        leave_joined_unit(live, 41, ledger, pool_tag="t", read_held=NO_SOLVED, readers=())


def test_join_row_stores_a_digest_of_the_retired_feed_column(tmp_path):
    """D round 1 point 3: the immortal ledger keeps a crc32 of the column, not the column."""
    ledger, batch = _admitted(tmp_path)
    pool, w = _born(), _feed(rp.N, batch)
    join_fed_unit(pool, w, batch, 41, _row(pool), ledger, pool_tag="t", coin=True)
    (row,) = [r for r in ledger.events() if r["kind"] == "join"]
    assert "retired_feed" not in row and type(row["retired_feed_crc"]) is int


def test_join_and_leave_rows_carry_a_pool_tag_and_rebuild_reads_only_theirs(tmp_path):
    """PR 34 review point 1: rows are immortal, so each names the pool it grew."""
    ledger, batch = _admitted(tmp_path)
    live, w = _born(), _feed(rp.N, batch)
    w, rest, _ = join_fed_unit(
        live, w, batch, 40, _row(live), ledger, pool_tag="brain.reservoir", coin=True
    )
    leave_joined_unit(live, 40, ledger, pool_tag="brain.reservoir", read_held=NO_SOLVED, readers=())
    rows = [r for r in ledger.events() if r["kind"] in ("join", "leave")]
    assert [r["pool"] for r in rows] == ["brain.reservoir"] * 2
    other, _, _ = rebuild_joined_pool(_born(), _feed(rp.N, batch), batch, ledger, pool_tag="other")
    assert other.n == rp.N  # another pool's rows are not this pool's
    with pytest.raises(TypeError):  # no untagged row can be written
        join_fed_unit(_born(), _feed(rp.N, batch), batch, 41, _row(live), ledger, coin=True)


def test_join_row_digest_covers_the_unit_sign_and_encoder_row(tmp_path):
    """PR 34 review point 2: apply_join's params check covers the wiring only; unit_crc covers
    the joined unit's sign and encoder row, and a rebuild refuses a row that breaks it."""
    ledger, batch = _admitted(tmp_path)
    live, w = _born(), _feed(rp.N, batch)
    join_fed_unit(live, w, batch, 41, _row(live), ledger, pool_tag="t", coin=True)
    (row,) = [r for r in ledger.events() if r["kind"] == "join"]
    assert row["unit_crc"] == rp.unit_crc(row["sign"], row["encoder_row"])
    pool = _born()
    with pytest.raises(ValueError, match="REFUSED"):
        pool.apply_join(dict(row, encoder_row=[x * 2 for x in row["encoder_row"]]))
    assert pool.n == rp.N


CHAIN = {"k": 2, "w": 0.25, "lambda": 0.9, "g": 4, "T_in": 1}
ROW = [0.01] * 64


def _small():
    _, pre, w = rp._lsm_draw(9900, 4, 2, 0.25)
    return KernelLsmPool(pre, w, CHAIN, w_in=np.full((4, 64), 0.01), window=0)


def test_leave_walk_stops_at_a_left_unit_that_holds_the_entry_by_a_drawn_row():
    """Reviewer D's history: A joins; B joins and its own row draws A; A leaves; C joins and
    re-points that drawn entry (prior = A); C leaves. A never took the entry by its own join, so
    the walk ends at A. (Seeds found by a search over 9900-9929, pinned here.)"""
    pool = _small()
    a = pool.n
    pool.join(1, 9900, ROW, coin=True)
    assert a in pool.join(1, 9903, ROW, coin=True)["pre_row"]
    pool.apply_leave(pool.plan_leave(a))
    record = pool.join(1, 9901, ROW, coin=True)
    assert [a + 1, 0] in record["retargeted"]
    pool.apply_leave(pool.plan_leave(a + 2))
    assert pool.pre[a + 1, 0] == a  # back on its drawn source, which no longer fires


def test_leave_walk_stops_in_reviewer_cs_order():
    """Reviewer C's history: T joins; U's own row draws T; V re-points that entry; T leaves; V
    leaves -> V can leave (it used to raise KeyError)."""
    pool = _small()
    t = pool.n
    pool.join(1, 9900, ROW, coin=True)
    assert t in pool.join(1, 9903, ROW, coin=True)["pre_row"]
    pool.join(1, 9900, ROW, coin=True)
    pool.apply_leave(pool.plan_leave(t))
    pool.apply_leave(pool.plan_leave(t + 2))
    assert pool._left == {t, t + 2}


def test_a_left_unit_never_fires_even_when_fed_directly():
    """Reviewer D: the posed path drives the pool through percept_fed; a unit that left takes
    no external drive."""
    pool = _born()
    pool.join(1, 9901, _row(pool), coin=True)
    pool.apply_leave(pool.plan_leave(rp.N))
    feed = np.zeros(pool.n)
    feed[rp.N] = 50.0  # far over threshold
    spikes = _spikes(pool, rp.random_percepts(9900, 4), feed)
    assert not spikes[:, rp.N].any()


def test_rebuild_refuses_an_untagged_row_by_name(tmp_path):
    """Reviewer C: an untagged join or leave row is REFUSED, never skipped."""
    ledger, batch = _admitted(tmp_path)
    live, w = _born(), _feed(rp.N, batch)
    join_fed_unit(live, w, batch, 41, _row(live), ledger, pool_tag="t", coin=True)
    bare = Ledger(tmp_path / "bare.bin", VALUES)
    (row,) = [r for r in ledger.events() if r["kind"] == "join"]
    bare.record_event({k: v for k, v in row.items() if k != "pool"})
    with pytest.raises(ValueError, match="REFUSED: untagged join"):
        rebuild_joined_pool(_born(), _feed(rp.N, batch), batch, bare, pool_tag="t")


def test_unit_digest_reserves_the_model_key_without_moving_lif_rows():
    """Phase B (PR 33): absent and "lif" hash alike, and as before; another name moves it."""
    row = [0.5] * 64
    assert rp.unit_crc(1, row) == rp.unit_crc(1, row, "lif") == rp.unit_crc(1, row, None)
    assert rp.unit_crc(1, row, "izhikevich") != rp.unit_crc(1, row)
    assert rp.unit_crc(1, row) == rp.crc_json({"sign": 1, "encoder_row": row})


def test_inherited_encoder_row_fires_the_pool_unit_exactly_where_the_grown_unit_fires():
    """JOIN-TEST-BRAIN-DESIGN-1228.md r2: the unit's 52 input weights zero-padded to 64 and scaled
    so that the pool's threshold is the unit's; from rest, one tick, both fire alike."""
    from snn_data_lake.growth.feed_readout import inherited_encoder_row
    from snn_data_lake.readout import inseparable_problem as ip

    pool = _born()
    weights = [0.0] * 52
    weights[3], weights[7], weights[51] = 2.0, 1.5, -1.0
    unit = GrownUnit(7, tuple(weights), 2.5, ip.T_POST, 1, (0.0,))  # judged when the code is read
    row = inherited_encoder_row(unit, pool)
    assert row.shape == (64,) and not np.any(row[52:])
    pool.join(1, 7, row, coin=True)
    x = np.random.default_rng(4).uniform(0.0, 1.5, (60, 64))
    want = [float(np.dot(weights, v[:52])) >= 2.5 for v in x]
    assert 10 < sum(want) < 50
    for v, fires in zip(x, want, strict=True):
        fork = copy.deepcopy(pool)
        fork.reset_carriers()
        fork.t_in = 1
        assert bool(fork.percept(v)[rp.N] > 0) == fires
    for bad in (
        GrownUnit(8, (0.0,) * 52, 1.0, 12, 1, (0.0,)),  # no input
        GrownUnit(8, tuple(weights), 0.0, 12, 1, (0.0,)),  # fires on everything
    ):
        with pytest.raises(ValueError, match="REFUSED"):
            inherited_encoder_row(bad, pool)


def test_a_unit_whose_words_come_early_still_fires_in_the_pool():
    """The code is read at T_POST; a unit is judged at its own window, one step after the last of
    its words in rank order. For every pair of the five word places the two fire alike."""
    import itertools

    from snn_data_lake.growth.feed_readout import inherited_encoder_row
    from snn_data_lake.growth.grown_code import latency
    from snn_data_lake.growth.growth_loop import COLUMN_TAU, column_unit
    from snn_data_lake.instruments.g5_readout_cells import pool_features
    from snn_data_lake.readout import inseparable_problem as ip

    texts = ["ace add axe bow den", "act ape arc bet dig"]
    ranks = [ip.ranks(t) for t in texts]
    for pair in itertools.combinations(texts[0].split(), 2):
        unit = column_unit([ip._bucket(w) for w in pair], ranks[0], 7, 1, 1)
        pool = _born()
        pool.join(1, 7, inherited_encoder_row(unit, pool), coin=True)
        fires = []
        for t in texts:
            pool.reset_carriers()
            fires.append(bool(pool_features(pool, t)[rp.N] > 0))
        grown = [latency(unit, r, COLUMN_TAU) is not None for r in ranks]
        assert fires == grown == [True, False], pair


def test_a_join_commits_only_if_no_held_item_is_lost(tmp_path):
    """r3 point 3 + a2: the join is staged on a copy and every reader's held items are read before
    and after; a loss holds the join (one join_hold row, pool untouched); zero loss joins the live
    pool by join_fed_unit; an open (unsolved) reader refuses the join while R2 is held."""
    from snn_data_lake.growth.feed_readout import join_in_transaction

    ledger, batch = _admitted(tmp_path)
    pool, w = _born(), _feed(rp.N, batch)
    before = pool.params_fingerprint()
    seen = []

    def lossy(copy_, left_units):
        seen.append(copy_.n)
        return {"a": (True, copy_.n == rp.N)}

    readers = (_Reader("a", ()),)
    out = join_in_transaction(
        pool, w, batch, 41, _row(pool), ledger, pool_tag="t", read_held=lossy, readers=readers
    )
    assert out["kind"] == "join_hold" and out["lost"] == {"a": [1]} and seen == [rp.N, rp.N + 1]
    assert pool.n == rp.N and pool.params_fingerprint() == before
    assert not [r for r in ledger.events() if r["kind"] == "join"]
    with pytest.raises(ValueError, match="open posed learners"):
        join_in_transaction(
            pool,
            w,
            batch,
            41,
            _row(pool),
            ledger,
            pool_tag="t",
            read_held=lossy,
            readers=(_Reader("a", ()), _Reader("open", (), solved=False)),
        )
    grown, rest, record = join_in_transaction(
        pool,
        w,
        batch,
        41,
        _row(pool),
        ledger,
        pool_tag="t",
        read_held=lambda c, left: {"a": (True, True)},
        readers=(_Reader("a", (), mark=1),),
    )
    twin = _born()  # the live caller re-points nothing (REPOINT_RULE, C+D 2026-12-11)
    twin.apply_join(twin.draw_join(1, 41, _row(twin), coin=False))
    assert pool.n == rp.N + 1 and pool.params_fingerprint() == twin.params_fingerprint()
    assert [r["unit_id"] for r in ledger.events() if r["kind"] == "join"] == [41]
    assert [u.unit_id for u in rest] == [40, 42] and record["unit_id"] == 41
    (row,) = [r for r in ledger.events() if r["kind"] == "join"]
    assert row["judged"] == ["a"] and row["held_read"] == {"a": 2}


def test_an_open_reader_makes_the_join_wait_and_unjudged_rows_are_named_pre_transaction(tmp_path):
    """C+D 18:59Z: the open-reader refusal is JoinWaits (the caller counts it); a join row with no
    judged read (a direct join_fed_unit) is listed as pre-transaction."""
    from snn_data_lake.growth.feed_readout import (
        JoinWaits,
        join_in_transaction,
        pre_transaction_joins,
    )

    ledger, batch = _admitted(tmp_path)
    pool, w = _born(), _feed(rp.N, batch)
    with pytest.raises(JoinWaits):
        join_in_transaction(
            pool,
            w,
            batch,
            41,
            _row(pool),
            ledger,
            pool_tag="t",
            read_held=lambda c, left: {},
            readers=(_Reader("open", (), solved=False),),
        )
    join_fed_unit(pool, w, batch, 40, _row(pool), ledger, pool_tag="t", coin=True)
    assert pre_transaction_joins(ledger, pool_tag="t") == [40]


def _site_keys():
    """Every `.reservoir` or `._reservoir_of` site in src/snn_data_lake, as "path::function"."""
    import ast
    import pathlib

    import snn_data_lake

    root = pathlib.Path(snn_data_lake.__file__).parent
    keys = set()
    for f in sorted(root.rglob("*.py")):
        stack = []

        def walk(node, stack=stack, f=f):
            named = isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))
            if named:
                stack.append(node.name)
            if isinstance(node, ast.Attribute) and node.attr in ("reservoir", "_reservoir_of"):
                keys.add(f"{f.relative_to(root).as_posix()}::{'.'.join(stack) or '<module>'}")
            for child in ast.iter_child_nodes(node):
                walk(child)
            if named:
                stack.pop()

        walk(ast.parse(f.read_text(encoding="utf-8")))
    return keys


def test_every_site_that_touches_the_reservoir_is_registered_with_a_disposition():
    """C+D 18:50Z item 3 (static red): a new read site of the brain's reservoir fails here until
    feed_readout.RESERVOIR_READ_SITES lists it with a disposition; a stale entry fails too."""
    from snn_data_lake.growth.feed_readout import RESERVOIR_READ_SITES

    found = _site_keys()
    assert found == set(RESERVOIR_READ_SITES), (
        f"unregistered: {sorted(found - set(RESERVOIR_READ_SITES))}; "
        f"stale: {sorted(set(RESERVOIR_READ_SITES) - found)}"
    )
    assert all(RESERVOIR_READ_SITES.values())


class _Reader:
    """A posed reader stand-in: a line map by unit id and mark_left, as the steps 6-8 thread
    proposed (18:24Z)."""

    def __init__(self, problem_id, unit_ids, *, solved=True, mark=0):
        self.problem_id = problem_id
        self.line_map = tuple((u, "live") for u in unit_ids)
        self.marked = []
        self.solved = solved
        self.state_mark = mark

    def check_mark_left(
        self, unit_id
    ):  # the reader protocol (lens B, 2026-12-21): nothing to check
        return []

    def mark_left(self, unit_id):
        self.line_map = tuple((u, "left" if u == unit_id else s) for u, s in self.line_map)
        self.marked.append(unit_id)


def _joined_two(tmp_path):
    ledger, batch = _admitted(tmp_path)
    live, w = _born(), _feed(rp.N, batch)
    w, rest, _ = join_fed_unit(live, w, batch, 40, _row(live), ledger, pool_tag="t", coin=True)
    join_fed_unit(live, w, rest, 42, _row(live), ledger, pool_tag="t", coin=True)
    return ledger, live, batch


def _read_by_unit(unit_n, lose_item, *, on_mark=False):
    """Held items of problems "a" and "b": item `lose_item` of "a" is held only while pool unit
    `unit_n` is live (or, with `on_mark`, only while the unit's line is not read as marked left);
    None: nothing is lost."""

    def read(pool, left_units):
        gone = (40 in left_units) if on_mark else (unit_n in pool._left)
        return {"a": (True, True, not gone or lose_item is None), "b": (True, False)}

    return read


def test_r4_a_leave_that_loses_one_held_item_is_not_applied(tmp_path):
    ledger, live, batch = _joined_two(tmp_path)
    reader, other = _Reader("a", (40, 42)), _Reader("b", ())
    before = live.params_fingerprint()
    row = leave_joined_unit(
        live, 40, ledger, pool_tag="t", read_held=_read_by_unit(rp.N, 2), readers=(reader, other)
    )
    assert row["verdict"] == "HOLD+VOID" and row["lost"] == {"a": [2]}
    assert row["judged"] == ["a", "b"]
    assert live.params_fingerprint() == before and rp.N not in live._left
    assert not [r for r in ledger.events() if r["kind"] == "leave"]
    assert [r["kind"] for r in ledger.events()][-2:] == ["leave_hold", "trial_cost"]
    assert reader.marked == [] and (40, "live") in reader.line_map
    with pytest.raises(ValueError, match="no reader changed since its hold"):  # retry rule
        leave_joined_unit(
            live,
            40,
            ledger,
            pool_tag="t",
            read_held=_read_by_unit(rp.N, 2),
            readers=(reader, other),
        )
    assert len([r for r in ledger.events() if r["kind"] == "leave_hold"]) == 1
    reader.state_mark = 1  # the reader was taught further: the attempt reopens
    again = leave_joined_unit(
        live, 40, ledger, pool_tag="t", read_held=_read_by_unit(rp.N, 2), readers=(reader, other)
    )
    assert again["verdict"] == "HOLD+VOID"
    assert len([r for r in ledger.events() if r["kind"] == "leave_hold"]) == 2


def test_r4_the_after_read_sees_the_line_marked_left(tmp_path):
    """C fold item 3: a loss that comes only from marking the line left is judged and held."""
    ledger, live, _ = _joined_two(tmp_path)
    reader = _Reader("a", (40, 42))
    row = leave_joined_unit(
        live,
        40,
        ledger,
        pool_tag="t",
        read_held=_read_by_unit(rp.N, 2, on_mark=True),
        readers=(reader, _Reader("b", ())),
    )
    assert row["verdict"] == "HOLD+VOID" and rp.N not in live._left


def test_r4_a_clean_leave_commits_marks_the_line_left_and_keeps_its_weights(tmp_path):
    ledger, live, batch = _joined_two(tmp_path)
    reader, other = _Reader("a", (40, 42)), _Reader("b", (42,))
    w_row = live.w[rp.N].copy()
    leave_joined_unit(
        live, 40, ledger, pool_tag="t", read_held=_read_by_unit(rp.N, None), readers=(reader, other)
    )
    (row,) = [r for r in ledger.events() if r["kind"] == "leave"]
    assert rp.N in live._left and row["held_read"] == {"a": 3, "b": 2}
    assert row["judged"] == ["a", "b"]
    assert np.allclose(row["left_weights"]["w_row"], w_row) and not live.w[rp.N].any()
    assert len(row["left_weights"]["w_in_row"]) == live.w_in.shape[1]
    assert reader.line_map == ((40, "left"), (42, "live")) and other.marked == []
    pool, _, _ = rebuild_joined_pool(_born(), _feed(rp.N, batch), batch, ledger, pool_tag="t")
    assert pool.params_fingerprint() == live.params_fingerprint()


def test_r4_every_reader_of_the_pool_must_be_in_the_read(tmp_path):
    """D fold item 1: a reader not holding the unit (a frozen born-line reader) is judged too, and
    an empty read with readers present refuses."""
    ledger, live, _ = _joined_two(tmp_path)
    frozen = _Reader("frozen", ())  # holds no joined line; its born lines can still move
    before = live.params_fingerprint()
    with pytest.raises(ValueError, match="not in the read: \\['frozen'\\]"):
        leave_joined_unit(
            live,
            40,
            ledger,
            pool_tag="t",
            read_held=_read_by_unit(rp.N, None),
            readers=(_Reader("a", (40,)), _Reader("b", ()), frozen),
        )
    with pytest.raises(ValueError, match="REFUSED: readers of pool"):
        leave_joined_unit(live, 40, ledger, pool_tag="t", read_held=NO_SOLVED, readers=(frozen,))
    assert live.params_fingerprint() == before and not [
        r for r in ledger.events() if r["kind"] in ("leave", "leave_hold")
    ]

    def uneven(pool, left_units):
        return {"a": (True,) * (2 if rp.N in pool._left else 3)}

    with pytest.raises(ValueError, match="REFUSED: the before and after reads"):
        leave_joined_unit(live, 40, ledger, pool_tag="t", read_held=uneven, readers=())
    with pytest.raises(TypeError):  # no default registry: readers=() must be said
        leave_joined_unit(live, 40, ledger, pool_tag="t", read_held=NO_SOLVED)


def test_r4_a_crash_between_the_leave_row_and_mark_left_is_repaired_at_restore(tmp_path):
    """Fold item 2: the reader restored from its checkpoint still holds the unit live;
    the restore replays the leave rows into its line map; a reader ahead of the lake refuses."""
    from snn_data_lake.growth.feed_readout import replay_reader_leaves

    ledger, live, _ = _joined_two(tmp_path)

    class Crashing(_Reader):
        def mark_left(self, unit_id):
            raise RuntimeError("crash after the leave row")

    with pytest.raises(RuntimeError, match="crash"):
        leave_joined_unit(
            live,
            40,
            ledger,
            pool_tag="t",
            read_held=_read_by_unit(rp.N, None),
            readers=(Crashing("a", (40, 42)), _Reader("b", ())),
        )
    assert [r["kind"] for r in ledger.events()][-1] == "leave"  # the row was written
    restored = _Reader("a", (40, 42))  # the checkpoint from before the leave
    assert replay_reader_leaves([restored], ledger, pool_tag="t") == [("a", 40)]
    assert restored.line_map == ((40, "left"), (42, "live"))
    assert replay_reader_leaves([restored], ledger, pool_tag="t") == []  # idempotent
    ahead = _Reader("a", (42,))
    ahead.line_map = ((42, "left"),)
    with pytest.raises(ValueError, match="left with no row"):
        replay_reader_leaves([ahead], ledger, pool_tag="t")


def test_r4_reads_a_method_state_mark_and_an_open_readers_none_line_map(tmp_path):
    """C 19:05Z: PR 48's state_mark is a method (called, so a weights change reopens a held
    unit) and an open reader's line_map is None (no lines); born lines are (None, "live")."""
    from snn_data_lake.growth.feed_readout import replay_reader_leaves

    ledger, live, _ = _joined_two(tmp_path)

    class Posed(_Reader):
        def __init__(self, problem_id, lines, weights):
            super().__init__(problem_id, ())
            self.line_map, self.weights = lines, weights
            del self.state_mark  # the method below, not _Reader's value

        def state_mark(self):  # noqa: D102 - a weights digest, as PR 48's
            return hash(self.weights)

    reader = Posed("a", ((None, "live"), (40, "live")), (1, 2))
    open_one = Posed("b", None, ())
    args = dict(pool_tag="t", read_held=_read_by_unit(rp.N, 2), readers=(reader, open_one))
    assert leave_joined_unit(live, 40, ledger, **args)["verdict"] == "HOLD+VOID"
    with pytest.raises(ValueError, match="no reader changed"):
        leave_joined_unit(live, 40, ledger, **args)
    reader.weights = (1, 3)  # taught further: the method's mark moves
    assert leave_joined_unit(live, 40, ledger, **args)["verdict"] == "HOLD+VOID"
    reader.weights, args["read_held"] = (1, 4), _read_by_unit(rp.N, None)  # taught again; now holds
    leave_joined_unit(live, 40, ledger, **args)
    assert reader.line_map == ((None, "live"), (40, "left")) and open_one.line_map is None
    assert replay_reader_leaves([reader, open_one], ledger, pool_tag="t") == []


# ---- (a2) read labels from the recurrence-reach census (C+D, 2026-12-05 20:05Z) ----------------


def test_the_reach_census_pins_the_measured_labels_in_one_place():
    """RESULT-1205.md (measured at 9ae29fd4, bound to reader tree 8d7c3636): the five 1-turn
    problems BLIND, the six 3-turn ones REACHES LINES, none REACHES ANSWERS.
    The label texts live in one constant each."""
    from snn_data_lake.growth import feed_readout as fr

    census = fr.REACH_CENSUS
    assert census["reader"] == "8d7c3636" and census["answers"] == ()
    assert set(census["blind"]) == {"ii.xor", "ii.twin", "aii", "c1d", "ac1d"}
    assert set(census["lines"]) == {"i.S0C0", "i.S1C0", "i.S0C1", "i.S1C1", "U", "U_S"}
    assert fr.read_label("ii.xor") == fr.HELD_BY_STRUCTURE == "HELD BY STRUCTURE / NOT READ"
    assert fr.read_label("U") == fr.LINES_ANSWERS_NOT_READ
    assert fr.read_label("a") == fr.NOT_MEASURED  # no census row: never counted as judged
    assert fr.JUDGED not in {fr.read_label(p) for p in (*census["blind"], *census["lines"], "a")}


def test_join_and_leave_rows_carry_read_labels_and_a_blind_loss_still_holds_and_voids(tmp_path):
    from snn_data_lake.growth.feed_readout import (
        HELD_BY_STRUCTURE,
        NOT_MEASURED,
        join_in_transaction,
    )

    ledger, batch = _admitted(tmp_path)
    pool, w = _born(), _feed(rp.N, batch)
    readers = (_Reader("ii.xor", ()), _Reader("a", ()))

    def lossy(copy_, left_units):  # "should be impossible" on BLIND: a planted loss
        return {"ii.xor": (True, copy_.n == rp.N), "a": (True,)}

    out = join_in_transaction(
        pool, w, batch, 41, _row(pool), ledger, pool_tag="t", read_held=lossy, readers=readers
    )
    assert out["kind"] == "join_hold"  # a loss holds on every label, BLIND included
    assert out["read_labels"] == {"a": NOT_MEASURED, "ii.xor": HELD_BY_STRUCTURE}
    assert out["label_void"] == ["ii.xor"]  # on BLIND a loss also voids the label
    _grown, _rest, _record = join_in_transaction(
        pool,
        w,
        batch,
        41,
        _row(pool),
        ledger,
        pool_tag="t",
        read_held=lambda c, left: {"ii.xor": (True,), "a": (True,)},
        readers=(_Reader("ii.xor", (), mark=1), _Reader("a", ())),
    )
    (row,) = [r for r in ledger.events() if r["kind"] == "join"]
    assert row["read_labels"] == {"a": NOT_MEASURED, "ii.xor": HELD_BY_STRUCTURE}
    assert row["judged_wiring"] == []  # no reader's read judged the wiring


def test_a_leave_row_carries_read_labels(tmp_path):
    from snn_data_lake.growth.feed_readout import LINES_ANSWERS_NOT_READ

    ledger, live, _ = _joined_two(tmp_path)
    leave_joined_unit(
        live,
        40,
        ledger,
        pool_tag="t",
        read_held=lambda p, left: {"U": (True,)},
        readers=(_Reader("U", ()),),
    )
    (row,) = [r for r in ledger.events() if r["kind"] == "leave"]
    assert row["read_labels"] == {"U": LINES_ANSWERS_NOT_READ} and row["judged_wiring"] == []


def test_held_by_structure_is_pinned_to_one_turn_one_tick_reset_reads():
    """C+D 20:14Z: the BLIND label holds only while a posed read of those problems is ONE turn, at
    T_in 1, on a fork reset per event. Any change to read length or carry fails this red, and the
    census must be re-read before the label is used again."""
    import inspect

    from snn_data_lake.engine import brain as B
    from snn_data_lake.growth.feed_readout import REACH_CENSUS
    from snn_data_lake.instruments.g5_readout_cells import PD_POOL_CONFIG
    from snn_data_lake.readout import posed_problem as pp
    from snn_data_lake.readout.taught_problems import PROBLEMS

    assert PD_POOL_CONFIG["T_in"] == 1 and B.make_reservoir(0).t_in == 1
    live = B.make_reservoir(0)  # D: the other half of the cause, every recurrent delay one tick
    assert set(np.unique(live._edges(live.pre, live.w)[3]).tolist()) == {1}
    for pid in REACH_CENSUS["blind"]:
        assert {len(e) for e in next(iter(PROBLEMS[pid].teach_epochs(100, 1)))} == {1}, pid
    for pid in REACH_CENSUS["lines"]:
        assert {len(e) for e in next(iter(PROBLEMS[pid].teach_epochs(100, 1)))} == {3}, pid
    pool = B.make_reservoir(0)
    for x in np.random.default_rng(1).uniform(0, 1, (3, rp.N_IN)):
        pool.percept(x)
    fork = pp.reservoir_fork(pool)
    assert not np.any(fork._kt.state.arrays["v"]) and not np.any(fork._s) and fork.count == 0
    # the H ruling split the teach/read body out of _effect into _pose (called by _effect)
    assert "self._pose(" in inspect.getsource(pp.PosedActor._effect)
    effect = inspect.getsource(pp.PosedActor._pose)
    assert "pool.reset_carriers()" in effect and "pool.count = 0" in effect


def test_the_census_carries_its_measured_conditions_and_they_match_the_posed_config():
    """C+D fold 2(a)(b): REACH_CENSUS names the conditions it was measured under; the posed path
    as built must match them, and read_label goes NOT MEASURED when they differ (D, 2(d))."""
    from snn_data_lake.growth import feed_readout as fr

    assert fr.REACH_CENSUS["conditions"] == {"T_in": 1, "reset_per_event": True}
    assert fr.posed_read_conditions() == fr.REACH_CENSUS["conditions"]
    assert fr.LINES_ANSWERS_NOT_READ == "REACHES LINES, answers NOT READ"


def test_read_label_is_not_measured_when_the_posed_conditions_differ(monkeypatch):
    from snn_data_lake.growth import feed_readout as fr

    monkeypatch.setattr(fr, "posed_read_conditions", lambda: {"T_in": 2, "reset_per_event": True})
    assert fr.read_label("ii.xor") == fr.read_label("U") == fr.NOT_MEASURED


def _posed_lines(pool, turns):
    """One posed event's read lines on a reset fork, as PosedActor._effect drives the pool."""
    from snn_data_lake.instruments import g5_readout_cells as cells
    from snn_data_lake.readout import posed_problem as pp

    fork = pp.reservoir_fork(pool)
    fork.reset_carriers()
    fork.count = 0
    for t in turns:
        f = cells.pool_features(fork, t.text)
    return f


def test_negated_recurrence_moves_no_line_on_a_one_turn_read_and_some_on_a_three_turn_read():
    """C+D fold 2(c), behavioural: the census's finding on the pool as built (fixture seed 0)."""
    from snn_data_lake.engine import brain as B
    from snn_data_lake.readout.taught_problems import PROBLEMS

    base = B.make_reservoir(0)
    neg = copy.deepcopy(base)
    neg.w = -neg.w
    neg._syn = neg._compile(neg.pre, neg.w)
    neg._start()
    assert neg.params_fingerprint() != base.params_fingerprint()  # the plant took
    for pid, moves in (("ii.xor", False), ("U", True)):
        moved = 0
        for ep in next(iter(PROBLEMS[pid].teach_epochs(100, 1))):
            moved += int(np.count_nonzero(_posed_lines(base, ep) != _posed_lines(neg, ep)))
        assert (moved > 0) == moves, (pid, moved)


def test_the_census_reader_is_the_answers_re_read_pinned_tree():
    """C+D (2026-12-05 ~21:30Z): the census reader string and the re-read's READER_SRC (the tree
    the shared driver pins) cannot drift: both name one tree."""
    import re
    from pathlib import Path

    from snn_data_lake.growth import feed_readout as fr

    text = (
        Path(__file__).resolve().parents[1]
        / "docs/handoff/recurrence-reach/ANSWERS-REREAD-PREDATA-DRAFT-1205.md"
    ).read_text(encoding="utf-8")
    pins = set(re.findall(r"READER_SRC = ([0-9a-f]{40})", text))
    assert len(pins) == 1, pins
    assert pins.pop().startswith(fr.REACH_CENSUS["reader"])
    assert len(fr.REACH_CENSUS["reader"]) >= 8


# -- C+D 2026-12-11 rulings on the connection-picking checks (PR 31 c919c183) ----------------------


def _clean(c, left):
    return {"a": (True, True)}


def test_the_live_join_re_points_nothing_and_says_so_in_its_row(tmp_path):
    """Item 1: join_in_transaction joins with the coin off: no old entry moves, unit N takes no
    incoming recurrent entry, row N is the coin's own row N, and the row carries REPOINT_RULE. The
    red: the coin as built re-points entries on the same draw."""
    from snn_data_lake.growth.feed_readout import REPOINT_RULE, join_in_transaction

    ledger, batch = _admitted(tmp_path)
    pool, w = _born(), _feed(rp.N, batch)
    old_pre = pool.pre.copy()
    _, _, record = join_in_transaction(
        pool,
        w,
        batch,
        41,
        _row(pool),
        ledger,
        pool_tag="t",
        read_held=_clean,
        readers=(_Reader("a", ()),),
    )
    assert record["retargeted"] == [] and record["repoint"] == REPOINT_RULE
    assert np.array_equal(pool.pre[: rp.N], old_pre) and not np.any(pool.pre[: rp.N] == rp.N)
    coin = _born().draw_join(1, 41, _row(pool), coin=True)
    assert coin["retargeted"] and coin["pre_row"] == record["pre_row"]  # the red; row N is the same
    (row,) = [r for r in ledger.events() if r["kind"] == "join"]
    assert row["repoint"] == REPOINT_RULE


def test_a_join_hold_row_reports_the_pool_size(tmp_path):
    """Item 6: join_hold (and leave_hold) rows carry n, the pool's size when held."""
    from snn_data_lake.growth.feed_readout import join_in_transaction

    ledger, batch = _admitted(tmp_path)
    pool, w = _born(), _feed(rp.N, batch)
    out = join_in_transaction(
        pool,
        w,
        batch,
        41,
        _row(pool),
        ledger,
        pool_tag="t",
        read_held=lambda c, left: {"a": (True, c.n == rp.N)},
        readers=(_Reader("a", ()),),
    )
    assert out["kind"] == "join_hold" and out["n"] == rp.N
    (row,) = [r for r in ledger.events() if r["kind"] == "join_hold"]
    assert row["n"] == rp.N


def test_live_joins_stop_at_the_growth_limit_until_the_drift_has_a_ruling(tmp_path, monkeypatch):
    """The owed gap: a join that would grow the pool past JOIN_GROWTH_LIMIT is refused before any
    read or write; one below it goes ahead."""
    import snn_data_lake.growth.feed_readout as fr

    assert fr.JOIN_GROWTH_LIMIT == 1024
    ledger, batch = _admitted(tmp_path)
    pool, w = _born(), _feed(rp.N, batch)
    monkeypatch.setattr(fr, "JOIN_GROWTH_LIMIT", rp.N)  # this pool sits at the limit
    reads = []
    with pytest.raises(ValueError, match="past 256 units"):
        fr.join_in_transaction(
            pool,
            w,
            batch,
            41,
            _row(pool),
            ledger,
            pool_tag="t",
            read_held=lambda c, left: reads.append(1) or {"a": (True, True)},
            readers=(_Reader("a", ()),),
        )
    assert not reads and pool.n == rp.N and not [r for r in ledger.events() if r["kind"] == "join"]
    monkeypatch.setattr(fr, "JOIN_GROWTH_LIMIT", rp.N + 1)
    fr.join_in_transaction(
        pool,
        w,
        batch,
        41,
        _row(pool),
        ledger,
        pool_tag="t",
        read_held=_clean,
        readers=(_Reader("a", ()),),
    )
    assert pool.n == rp.N + 1


def test_one_sleeps_joins_go_in_unit_id_order_and_each_row_says_so(tmp_path):
    """R6 (iv), D: the units of one sleep join in unit id order, ascending, whatever order they are
    given in, each read against the pool the joins before it left; each row records its place. A
    held unit is skipped (its hold row written) and the rest go on."""
    from snn_data_lake.growth.feed_readout import join_sleep_batch

    ledger, batch = _admitted(tmp_path)
    pool, w = _born(), _feed(rp.N, batch)
    joins = {42: rp.w_in(rp.DEV_SEED, rp.N + 2)[rp.N + 1], 40: _row(pool)}
    # the read loses an item only on the second join of the sleep (the pool at N + 1)
    w2, rest, out = join_sleep_batch(
        pool,
        w,
        batch,
        joins,
        ledger,
        pool_tag="t",
        read_held=lambda c, left: {"a": (True, c.n != rp.N + 2)},
        readers=(_Reader("a", ()),),
    )
    assert [r["unit_id"] for r in out] == [40, 42]
    assert out[0]["sleep_order"] == {"rule": "unit_id ascending", "position": 0, "of": 2}
    assert out[1]["kind"] == "join_hold" and out[1]["n"] == rp.N + 1
    assert pool.n == rp.N + 1 and [u.unit_id for u in rest] == [41, 42]
    (row,) = [r for r in ledger.events() if r["kind"] == "join"]
    assert row["unit_id"] == 40 and row["sleep_order"]["position"] == 0


def test_join_growth_limit_is_read_only_on_the_live_join_path():
    """C+D 2026-12-11 (register item i): JOIN_GROWTH_LIMIT is a dated safety hold on the live join
    path, never a capacity bound. Static red: under src/, the name is read only inside
    feed_readout.join_in_transaction (beside its one definition)."""
    import ast
    import pathlib

    import snn_data_lake.growth.feed_readout as fr

    root = pathlib.Path(fr.__file__).resolve().parents[1]
    reads = []
    for path in sorted(root.rglob("*.py")):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for fn in [None, *[n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef)]]:
            body = tree if fn is None else fn
            for node in ast.walk(body):
                if (
                    isinstance(node, ast.Name)
                    and node.id == "JOIN_GROWTH_LIMIT"
                    and isinstance(node.ctx, ast.Load)
                ) or (isinstance(node, ast.Attribute) and node.attr == "JOIN_GROWTH_LIMIT"):
                    reads.append((path.name, None if fn is None else fn.name))
    inside = [r for r in reads if r[1] is not None]
    assert set(inside) == {("feed_readout.py", "join_in_transaction")}, sorted(set(inside))
    assert len(inside) == len(reads) - len(inside)  # no read outside a function (module level)


def test_the_live_join_refuses_the_coin_without_a_full_coverage_refit():
    """C+D 2026-12-11 ~02:13Z (round 2, Q1): the coin with a frozen readout or a refit on fewer rows
    than features is retired; the live path allows it only with refit_coverage 1.0."""
    import snn_data_lake.growth.feed_readout as fr

    for coverage in (None, 0.9, 0.5, 0.0):
        with pytest.raises(ValueError, match="REFUSED: the coin on the live path"):
            fr.join_in_transaction(
                None,
                None,
                None,
                "u",
                None,
                None,
                pool_tag="t",
                read_held=None,
                readers=(),
                coin=True,
                refit_coverage=coverage,
            )


def test_coin_true_is_reachable_only_from_the_guarded_live_join_and_named_dev_arms():
    """Static red (C+D 2026-12-11, round 2 Q1): under src/, a call of draw_join / join_fed_unit /
    pool.join whose coin is not the literal False sits only in join_fed_unit (which
    forwards its own coin), join_in_transaction (guarded by COIN_LIVE_RULE) or a COIN_DEV_SITES
    function; and no src caller passes coin to join_in_transaction."""
    import ast
    import pathlib

    import snn_data_lake.growth.feed_readout as fr

    root = pathlib.Path(fr.__file__).resolve().parents[1]
    allowed = {"join_fed_unit", "join_in_transaction", *fr.COIN_DEV_SITES}
    # 2026-12-15, merging origin/main bd479a81a (PR 79), dated and named, not added to the
    # COIN_DEV_SITES ruling: G11's cost instrument times one join on its own built pool
    # (measure_size and its nested `join`; no live path), and the reservoir restore REDRAWS each
    # record join row with the row's own coin to check it is its seed's draw
    # (_replay_record_joins; it applies the journaled row, never a fresh coin). Owed: a reviewer
    # ruling on both. Lens A fold (2026-12-15): a nested function is named by its qualified name
    # (outer.inner), so the nested `join` is allowed as measure_size.join only, never as any
    # function called `join` anywhere under src/.
    allowed |= {"measure_size", "measure_size.join", "_replay_record_joins"}
    # 2026-12-21, combined engine landing (PR 118), dated and named like the line above, not in
    # COIN_DEV_SITES: G11's scale run times draw_join + apply_join on its own worker process's pool
    # under a scratch NORD_HOME (g11_scale_run.worker calls require_scratch first; no live path).
    allowed |= {"worker"}
    found, live_coin = set(), []
    for path in sorted(root.rglob("*.py")):
        tree = ast.parse(path.read_text(encoding="utf-8"))
        owner = {}
        for cls in (n for n in ast.walk(tree) if isinstance(n, ast.ClassDef)):
            for item in cls.body:
                owner[item] = cls.name
        for outer in (n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef)):
            for inner in ast.walk(outer):
                # breadth-first: the innermost enclosing function is the last one to set it
                if inner is not outer and isinstance(inner, ast.FunctionDef):
                    if not isinstance(owner.get(inner), str):
                        owner[inner] = outer
        qualified = {}

        def qualname(fn, qualified=qualified, owner=owner):
            if fn not in qualified:
                up = owner.get(fn)
                prefix = up if isinstance(up, str) else qualname(up) if up is not None else None
                qualified[fn] = fn.name if prefix is None else f"{prefix}.{fn.name}"
            return qualified[fn]

        for fn in (n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef)):
            name = qualname(fn)
            for call in (n for n in ast.walk(fn) if isinstance(n, ast.Call)):
                callee = getattr(call.func, "attr", getattr(call.func, "id", None))
                coin = next((k.value for k in call.keywords if k.arg == "coin"), None)
                literal_false = isinstance(coin, ast.Constant) and coin.value is False
                # a `join` that names a coin is the pool's: str.join and the like never do
                pool_join = callee == "join" and coin is not None
                if (callee in ("draw_join", "join_fed_unit") or pool_join) and not literal_false:
                    found.add(name)
                if callee == "join_in_transaction" and coin is not None:
                    live_coin.append((path.name, name))
    assert found <= allowed, sorted(found - allowed)
    assert live_coin == [], live_coin


def test_no_join_tosses_the_coin_unless_its_caller_says_so():
    """Owed since 2026-12-14 (PLAN-FINAL, section 5 item 8): the three joins defaulted to the coin,
    which the live path refuses. Each now has to be told; a call that isn't stops at once."""
    import inspect

    from snn_data_lake.growth import feed_readout as fr

    for join in (rp.KernelLsmPool.draw_join, rp.KernelLsmPool.join, fr.join_fed_unit):
        coin = inspect.signature(join).parameters["coin"]
        assert coin.default is inspect.Parameter.empty, join.__qualname__
        assert coin.kind is inspect.Parameter.KEYWORD_ONLY
    pool = _born()
    for call in (pool.draw_join, pool.join):
        with pytest.raises(TypeError, match="coin"):
            call(1, 41, _row(pool))
    assert pool.n == rp.N


def test_a_faulted_pool_takes_no_join_and_no_leave_and_journals_neither(tmp_path):
    """C+D on PR 157 (2026-12-22): fault first, then join. The rebuilt kernel dropped the fault
    flag, so the torn state passed the save guard. Both refuse, dry too, before any ledger row."""
    ledger, batch = _admitted(tmp_path)
    live, w = _born(), _feed(256, batch)
    w, batch, _ = join_fed_unit(live, w, batch, 40, _row(live), ledger, pool_tag="t", coin=True)
    live._kt.faulted = True  # the plant: the latch a raising tick sets
    rows, n, kt = len(list(ledger.events())), live.n, live._kt
    join = live.draw_join(1, 41, _row(live), coin=True)
    for dry in (True, False):
        with pytest.raises(ValueError, match="a join on a faulted pool"):
            live.apply_join(join, dry=dry)
        with pytest.raises(ValueError, match="a leave on a faulted pool"):
            live.apply_leave(live.plan_leave(256), dry=dry)
    with pytest.raises(ValueError, match="a join on a faulted pool"):
        join_fed_unit(live, w, batch, 41, _row(live), ledger, pool_tag="t", coin=True)
    with pytest.raises(ValueError, match="a leave on a faulted pool"):
        leave_joined_unit(live, 40, ledger, pool_tag="t", read_held=NO_SOLVED, readers=())
    assert len(list(ledger.events())) == rows
    assert live.n == n and live._kt is kt and kt.faulted and not live._left


def test_a_leave_refuses_when_another_unit_sits_at_the_journaled_index(tmp_path):
    """C on PR 157 (2026-12-22): unit 40's join is journaled, the pool is not saved, and after the
    restart unit 41 joins at the same index. A leave of 40 must not remove 41."""
    ledger, batch = _admitted(tmp_path)
    lost, w = _born(), _feed(256, batch)
    join_fed_unit(lost, w, batch, 40, _row(lost), ledger, pool_tag="t", coin=True)
    back = _born()  # the pool as last saved
    join_fed_unit(back, w, batch, 41, _row(back), ledger, pool_tag="t", coin=True)
    rows = len(list(ledger.events()))
    with pytest.raises(ValueError, match="pool index 256 holds unit 41, not 40"):
        leave_joined_unit(back, 40, ledger, pool_tag="t", read_held=NO_SOLVED, readers=())
    assert len(list(ledger.events())) == rows and not back._left
    leave_joined_unit(back, 41, ledger, pool_tag="t", read_held=NO_SOLVED, readers=())
    assert back.left_unit_ids() == [41]
