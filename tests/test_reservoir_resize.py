"""The reservoir past 256 units: a pool born at any size, or grown by joins, restores bit for bit.

256 is the born size Part D tuned at (make_pool's N), not a cap. Before this, `restore_reservoir`
rebuilt every record onto a fresh 256-unit pool, so the record of any other size was refused as
bound to another build (G11's RESTORE_REFUSED at every resized size, PC run 2026-12-14). The
record now carries its born size (only when it is not 256) and its join rows (only when there are
any), so an unjoined 256-unit record is the same record it always was.
"""

import json

import numpy as np
import pytest

SIZES = (256, 257, 512)


def _fed(pool, seed, steps=6):
    for x in np.random.default_rng(seed).uniform(0, 1, (steps, 64)):
        pool.percept(x)
    return pool


def _grown(joins=3, seed=0, born=None):
    from snn_data_lake.engine.brain import make_reservoir

    pool = _fed(make_reservoir(seed, born), 3)
    for j in range(joins):
        row = np.random.default_rng(100 + j).standard_normal(64) / 8
        pool.join(1 if j % 2 == 0 else -1, 9000 + j, row, coin=True)
        _fed(pool, 10 + j, 2)
    return pool


def _roundtrip(rec):
    return json.loads(json.dumps(rec))


@pytest.mark.parametrize("n", SIZES)
def test_a_pool_is_determined_by_seed_and_born_size(n):
    from snn_data_lake.engine.brain import make_reservoir

    a, b = make_reservoir(0, n), make_reservoir(0, n)
    assert a.n == a.n0 == n
    assert a.params_fingerprint() == b.params_fingerprint()
    assert a.fingerprint() == b.fingerprint()
    assert np.array_equal(a.w_in, b.w_in)
    assert _fed(a, 1).fingerprint() == _fed(b, 1).fingerprint()
    # CONTROL: another seed at the same size is another pool
    assert make_reservoir(1, n).params_fingerprint() != a.params_fingerprint()


def test_the_default_pool_is_unchanged_and_its_record_has_no_new_key():
    from snn_data_lake.engine.brain import make_reservoir, reservoir_carrier

    a, b = make_reservoir(0), make_reservoir(0, 256)
    assert a.fingerprint() == b.fingerprint()
    rec = reservoir_carrier(_fed(a, 2), 0, 6)
    assert "born" not in rec and "joins" not in rec


def test_the_encoder_is_prefix_stable_across_born_sizes():
    from snn_data_lake.engine.brain import make_reservoir

    assert np.array_equal(make_reservoir(0, 512).w_in[:256], make_reservoir(0).w_in)


@pytest.mark.parametrize("n", SIZES)
def test_a_pool_born_at_n_restores_and_continues_bit_exact(n):
    from snn_data_lake.engine.brain import make_reservoir, reservoir_carrier, restore_reservoir

    live = _fed(make_reservoir(0, n), 2)
    rec = _roundtrip(reservoir_carrier(live, 0, 6))
    assert rec.get("born", 256) == n
    back, ticks = restore_reservoir(rec, 0)
    assert ticks == 6 and back.n == n and back.fingerprint() == live.fingerprint()
    assert _fed(back, 5).fingerprint() == _fed(live, 5).fingerprint()


@pytest.mark.parametrize("born", (None, 257))
def test_a_pool_grown_by_joins_restores_and_continues_bit_exact(born):
    from snn_data_lake.engine.brain import reservoir_carrier, restore_reservoir

    live = _grown(3, born=born)
    assert live.n == live.n0 + 3
    rec = _roundtrip(reservoir_carrier(live, 0, 12))
    assert len(rec["joins"]) == 3
    back, _ = restore_reservoir(rec, 0)
    assert back.n == live.n and back.n0 == live.n0
    assert back.fingerprint() == live.fingerprint()
    assert np.array_equal(back.signs, live.signs) and np.array_equal(back.w_in, live.w_in)
    assert _fed(back, 5).fingerprint() == _fed(live, 5).fingerprint()


def test_a_clean_resized_record_restores():
    from snn_data_lake.engine.brain import reservoir_carrier, restore_reservoir

    rec = _roundtrip(reservoir_carrier(_grown(3, born=257), 0, 12))
    assert restore_reservoir(rec, 0)[0].n == 260


def test_a_record_naming_the_default_born_size_is_refused_as_such():
    from snn_data_lake.engine.brain import make_reservoir, reservoir_carrier, restore_reservoir

    rec = reservoir_carrier(make_reservoir(0), 0, 0)
    rec["born"] = 256
    with pytest.raises(ValueError, match="REFUSED: malformed reservoir born size"):
        restore_reservoir(rec, 0)


def test_a_forged_join_row_with_self_consistent_params_is_refused():
    """The join row is lake data and its params certify only itself: a row whose structure is not
    its seed's draw must not install, even with the params that structure makes (lens A, 12-14)."""
    from snn_data_lake.engine.brain import make_reservoir, reservoir_carrier, restore_reservoir

    pool = make_reservoir(0)
    row = pool.draw_join(1, 9000, list(np.zeros(64) + 0.01), coin=True)
    row["w_row"] = [abs(x) * 0.5 for x in row["w_row"]]
    row["pre_row"] = [0] * len(row["pre_row"])
    row["retargeted"] = []
    # 2026-12-15 merge (H' apply_join, JOIN_SCHEMA v2): the forged row also forges its prior
    # sources, which that apply_join checks against the pool, so it still applies live
    row["prior"] = []
    pool.apply_join(row)  # the forged row applies live (apply_join checks shape and Dale only)
    rec = _roundtrip(reservoir_carrier(pool, 0, 0))
    with pytest.raises(ValueError, match="row N is not its seed.s draw"):
        restore_reservoir(rec, 0)


@pytest.mark.parametrize(
    "plant",
    [
        pytest.param(lambda r: r.update(born=300), id="born-other-size"),
        pytest.param(lambda r: r.update(born=256), id="born-256-written"),
        pytest.param(lambda r: r.update(born=0), id="born-zero"),
        pytest.param(lambda r: r.update(joins=[]), id="joins-empty-written"),
        pytest.param(lambda r: r.update(joins=r["joins"][:-1]), id="join-dropped"),
        pytest.param(lambda r: r["joins"].reverse(), id="joins-reordered"),
        pytest.param(
            lambda r: r["joins"][0].update(params=r["joins"][0]["params"] ^ 1), id="params"
        ),
        # 2026-12-16 (G11 design (c)): the one pass checks the first and the last row's params
        pytest.param(
            lambda r: r["joins"][-1].update(params=r["joins"][-1]["params"] ^ 1), id="params-last"
        ),
        pytest.param(lambda r: r["joins"][0].pop("params"), id="params-missing"),
        # reviewer fold 2026-12-15 (merge d6e4d3e57): PR 96's join-seed / join-sign reds, on the
        # `joins` form this build restores (the row is redrawn from its seed with its own sign)
        pytest.param(lambda r: r["joins"][0].update(seed=1), id="join-seed"),
        pytest.param(lambda r: r["joins"][0].update(sign=-r["joins"][0]["sign"]), id="join-sign"),
        pytest.param(lambda r: r["joins"][0].update(schema="join.v1"), id="join-schema"),
        pytest.param(lambda r: r["joins"][0].pop("schema"), id="join-schema-missing"),
        pytest.param(lambda r: r["joins"][1]["w_row"].__setitem__(0, 0.0), id="w-row"),
        pytest.param(lambda r: r["joins"][2]["encoder_row"].__setitem__(0, 1.0), id="encoder-row"),
        pytest.param(lambda r: r.update(seed=1), id="seed"),
    ],
)
def test_a_tampered_resized_record_is_refused(plant):
    from snn_data_lake.engine.brain import reservoir_carrier, restore_reservoir

    rec = _roundtrip(reservoir_carrier(_grown(3, born=257), 0, 12))
    plant(rec)
    with pytest.raises(ValueError, match="REFUSED"):
        restore_reservoir(rec, 0)


def test_a_record_join_row_of_another_schema_is_refused_by_name():
    """Reviewer fold 2026-12-15: apply_join checks a row's prior sources and unit_crc only on a
    JOIN_SCHEMA row, so the record-only replay refuses any other schema by name, before it
    applies."""
    from snn_data_lake.engine.brain import reservoir_carrier, restore_reservoir

    rec = _roundtrip(reservoir_carrier(_grown(3, born=257), 0, 12))
    rec["joins"][1]["schema"] = "join.v1"
    with pytest.raises(ValueError, match="join row has schema 'join.v1', not 'join.v2'"):
        restore_reservoir(rec, 0)


def test_a_restored_grown_pool_saves_the_same_record():
    """Reviewer fold 2026-12-15 (PR 96's round-trip red, on the `joins` form)."""
    from snn_data_lake.engine.brain import reservoir_carrier, restore_reservoir

    rec = _roundtrip(reservoir_carrier(_grown(3, born=257), 0, 12))
    back, _ = restore_reservoir(rec, 0)
    assert _roundtrip(reservoir_carrier(back, 0, 12)) == rec


def _forged(edit):
    """A live grown pool whose table is edited and recompiled, so its own record (join rows, params
    crc and fingerprint) is self-consistent (lens B, 12-15); restored from its join rows, the pool
    is the seeds' and its params_crc is not the record's."""
    from snn_data_lake.engine.brain import reservoir_carrier

    pool = _grown(3, born=257)
    edit(pool)
    pool._syn = pool._compile()
    pool._start()
    return _roundtrip(reservoir_carrier(pool, 0, 0))


@pytest.mark.parametrize("edit", ["_to_earlier_joined", "_to_wrong_sign"])
def test_a_forged_live_table_with_a_self_consistent_record_is_refused(edit):
    from snn_data_lake.engine.brain import restore_reservoir

    with pytest.raises(
        ValueError, match=r"REFUSED: reservoir record bound to another .*params_crc"
    ):
        restore_reservoir(_forged(globals()[edit]), 0)


def test_a_grown_record_is_refused_by_name():
    """Merge hprime-local x PR 96 (2026-12-15): PR 96's `grown` form is parked here (the coin on
    coin-on rows, no final params check wired, the join seam dormant: T117a): refused by name."""
    from snn_data_lake.engine.brain import reservoir_carrier, restore_reservoir

    live = _grown(3, born=257)
    rec = _roundtrip(reservoir_carrier(live, 0, 12))
    rec.pop("joins")
    rec["grown"] = _grown_structure(live)
    with pytest.raises(ValueError, match="'grown' reservoir record"):
        restore_reservoir(rec, 0)


def _grown_structure(pool):
    """PR 96's (parked) grown form of a live pool: {seed, sign, encoder_row} per join, pre, w."""
    return _roundtrip(
        {
            "joins": [
                {"seed": int(r["seed"]), "sign": int(r["sign"]), "encoder_row": r["encoder_row"]}
                for r in pool.joins
            ],
            "pre": pool.pre.ravel().tolist(),
            "w": pool.w.ravel().tolist(),
        }
    )


# -- the one-pass rebuild (KernelLsmPool.rebuild_joins, G11 design (c), 2026-12-16) --------------


def _coin_off_grown(born=257):
    """A pool grown by coin-off joins (feed_readout's REPOINT_RULE rows) and one coin-on join."""
    from snn_data_lake.engine.brain import make_reservoir

    pool = _fed(make_reservoir(0, born), 3)
    for j, coin in enumerate((False, True, False)):
        row = pool.draw_join(
            1 if j % 2 == 0 else -1, 9100 + j, list(np.zeros(64) + 0.01 * j), coin=coin
        )
        if not coin:
            row["repoint"] = "OFF"
        pool.apply_join(row)
        _fed(pool, 20 + j, 2)
    return pool


def _row_by_row(rows, born=257):
    from snn_data_lake.engine.brain import make_reservoir

    pool = make_reservoir(0, born)
    for row in rows:
        pool.apply_join(row)
    return pool


@pytest.mark.parametrize("grow", (_grown, _coin_off_grown), ids=("coin-on", "coin-off-mix"))
def test_the_one_pass_rebuild_equals_the_row_by_row_replay(grow):
    from snn_data_lake.engine.brain import make_reservoir

    live = grow(born=257) if grow is _coin_off_grown else grow(3, born=257)
    rows = _roundtrip(live.joins)
    one = make_reservoir(0, 257)
    one.rebuild_joins(rows)
    ref = _row_by_row(_roundtrip(live.joins))
    assert one.params_fingerprint() == ref.params_fingerprint() == live.params_fingerprint()
    for name in ("pre", "w", "signs", "w_in", "_model_ids"):
        assert np.array_equal(getattr(one, name), getattr(ref, name)), name
    assert one._joined == ref._joined and one._unit_ids == ref._unit_ids
    assert one.fingerprint() == ref.fingerprint() and one.boundary == ref.boundary
    assert one._kt.tick_index == ref._kt.tick_index
    assert _roundtrip(one.joins) == _roundtrip(ref.joins)
    assert one.structure_root() == ref.structure_root()
    assert one.plan_leave(257) == ref.plan_leave(257)


def _with_leaves(joins=6):
    """`joins` joins with leaves between and after them; a leaver had taken entries of an earlier
    one. With seven, the last structure row is a join."""
    from snn_data_lake.engine.brain import make_reservoir

    pool = _fed(make_reservoir(0, 257), 3)
    for j in range(joins):
        row = pool.draw_join(
            1 if j % 2 == 0 else -1, 9100 + j, list(np.zeros(64) + 0.01 * j), coin=True
        )
        pool.apply_join(dict(row, unit_id=900 + j))
        for unit in {2: (257, 259), 4: (258,), 5: (262,)}.get(j, ()):
            pool.apply_leave(pool.plan_leave(unit))
        _fed(pool, 20 + j, 2)
    return pool


@pytest.mark.parametrize("joins", [6, 7])
def test_one_pass_places_the_leaves_as_the_row_by_row_replay_does(monkeypatch, joins):
    from snn_data_lake.engine.brain import (
        _replay_record_joins,
        make_reservoir,
        reservoir_carrier,
        restore_reservoir,
    )
    from snn_data_lake.reservoir.recurrent_pool import KernelLsmPool

    live = _with_leaves(joins)
    rec = _roundtrip(reservoir_carrier(live, 0, 12))
    ref = make_reservoir(0, 257)
    _replay_record_joins(ref, rec["joins"], rec["leaves"], one_pass=False)

    def no(*a, **k):
        raise AssertionError("a row was replayed")

    with monkeypatch.context() as m:
        for name in ("apply_join", "draw_join", "apply_leave"):
            m.setattr(KernelLsmPool, name, no)
        one = make_reservoir(0, 257)
        _replay_record_joins(one, rec["joins"], rec["leaves"])
        back, _ = restore_reservoir(rec, 0)
    assert one.batch_log[-1] == {"route": "one pass", "reason": ""}
    for name in ("pre", "w", "signs", "w_in", "_model_ids", "_left_idx"):
        assert np.array_equal(getattr(one, name), getattr(ref, name)), name
    assert one._joined == ref._joined and one._left == ref._left == {257, 258, 259, 262}
    assert one.left_unit_ids() == ref.left_unit_ids() == [900, 901, 902, 905]
    assert one.fingerprint() == ref.fingerprint() and one.boundary == ref.boundary
    assert one.structure_root() == ref.structure_root()
    assert _roundtrip(one.joins) == _roundtrip(ref.joins)
    assert _roundtrip(one.leaves) == _roundtrip(ref.leaves)
    assert one.plan_leave(260) == ref.plan_leave(260)
    assert back.fingerprint() == live.fingerprint()
    drawn = [
        p.draw_join(1, 77, [0.0] * 64, coin=True) for p in (one, ref)
    ]  # and they grow on alike
    assert drawn[0] == drawn[1]


@pytest.mark.parametrize(
    ("plant", "message"),
    [
        (
            lambda v: v[0].update(n=259),
            "makes|not its draw|matched count|prior|not the plan|joined",
        ),
        (lambda v: v[-1].update(n=300), "no place among its join rows"),
        (lambda v: v[1].update(unit=v[0]["unit"]), "is not a joined unit that can leave"),
        (lambda v: v[0].update(unit=3), "is not a joined unit that can leave"),
        (lambda v: v[0]["restored"].pop(), "not the plan the pool's joins make"),
        (lambda v: v[-1].update(params=v[-1]["params"] + 1), "other params"),
        (lambda v: v[0].pop("params"), "leave row has no journaled params"),
        (lambda v: v.pop(0), "REFUSED"),
    ],
)
def test_a_tampered_leave_row_is_refused_in_one_pass(plant, message):
    from snn_data_lake.engine.brain import _replay_record_joins, make_reservoir

    live = _with_leaves()
    joins, leaves = _roundtrip(live.joins), _roundtrip(live.leaves)
    plant(leaves)
    pool = make_reservoir(0, 257)
    before = pool.params_fingerprint()
    with pytest.raises(ValueError, match=message):
        _replay_record_joins(pool, joins, leaves)
    assert pool.n == 257 and pool.params_fingerprint() == before  # nothing written


def test_restore_takes_the_one_pass_route_and_replays_no_join(monkeypatch):
    from snn_data_lake.engine.brain import reservoir_carrier, restore_reservoir
    from snn_data_lake.reservoir.recurrent_pool import KernelLsmPool

    live = _grown(3, born=257)
    rec = _roundtrip(reservoir_carrier(live, 0, 12))

    def no(*a, **k):
        raise AssertionError("a join was replayed")

    monkeypatch.setattr(KernelLsmPool, "apply_join", no)
    monkeypatch.setattr(KernelLsmPool, "draw_join", no)
    back, _ = restore_reservoir(rec, 0)
    assert {"route": "one pass", "reason": ""} in back.batch_log
    assert back.fingerprint() == live.fingerprint()
    assert _roundtrip(back.joins) == rec["joins"]


def test_an_ineligible_pool_replays_row_by_row_and_says_why():
    from snn_data_lake.engine.brain import _replay_record_joins, make_reservoir

    rows = _roundtrip(_grown(3, born=257).joins)
    ticked = _fed(make_reservoir(0, 257), 1, 1)
    with pytest.raises(ValueError, match="freshly born"):
        ticked.rebuild_joins(rows)
    _replay_record_joins(ticked, rows)
    assert ticked.batch_log[-1] == {"route": "row by row", "reason": "the pool is not freshly born"}
    assert ticked.n == 260


def _to_earlier_joined(pool):
    """A joined row's edge pointed at an EARLIER joined unit of the weight's sign."""
    j = 259
    c = next(c for c in range(pool.pre.shape[1]) if np.sign(pool.w[j, c]) == pool.signs[257])
    pool.pre[j, c] = 257


def _to_wrong_sign(pool):
    """A born edge moved to a joined unit whose sign is not the weight's."""
    r, c = next(
        (r, c)
        for r in range(257)
        for c in range(pool.pre.shape[1])
        if pool.pre[r, c] < 257 and np.sign(pool.w[r, c]) == -pool.signs[257]
    )
    pool.pre[r, c] = 257


def test_a_middle_rows_params_is_checked_only_by_the_audit_route():
    """Disclosed gap (lens A fold, P8): the one pass checks the first and the last row's journaled
    params; a middle row's is refused by the row-by-row audit route (one_pass=False)."""
    from snn_data_lake.engine.brain import _replay_record_joins, make_reservoir

    rows = _roundtrip(_grown(3, born=257).joins)
    rows[1]["params"] ^= 1
    with pytest.raises(ValueError, match="other params than its journaled fingerprint"):
        _replay_record_joins(make_reservoir(0, 257), rows, one_pass=False)


@pytest.mark.xfail(strict=True, reason="disclosed: the one pass does not recheck a middle row")
def test_a_middle_rows_params_is_refused_in_one_pass():
    from snn_data_lake.engine.brain import make_reservoir

    rows = _roundtrip(_grown(3, born=257).joins)
    rows[1]["params"] ^= 1
    with pytest.raises(ValueError, match="REFUSED"):
        make_reservoir(0, 257).rebuild_joins(rows)


def test_a_fractional_or_string_value_is_refused_not_coerced():
    from snn_data_lake.engine.brain import make_reservoir

    for plant in (
        lambda r: _first_cell(r)["retargeted"][0].__setitem__(
            1, 0.5 + _first_cell(r)["retargeted"][0][1]
        ),
        lambda r: r[-1].update(params=str(r[-1]["params"])),
        lambda r: r[0].update(matched=float(r[0]["matched"])),
    ):
        rows = _roundtrip(_grown(3, born=257).joins)
        plant(rows)
        with pytest.raises(ValueError, match="REFUSED"):
            make_reservoir(0, 257).rebuild_joins(rows)


def test_a_pool_not_at_rest_is_not_eligible():
    from snn_data_lake.engine.brain import make_reservoir

    rows = _roundtrip(_grown(3, born=257).joins)
    pool = make_reservoir(0, 257)
    pool._s[0] = True
    assert pool.rebuild_ineligible(rows) == "the pool is not at rest"


def _first_cell(rows):
    return next(r for r in rows if r["retargeted"])


@pytest.mark.parametrize(
    "plant, message",
    [
        (lambda r: r[0].update(seed=r[0]["seed"] + 1), "row N is not its seed's draw"),
        (lambda r: r[0].update(sign=-r[0]["sign"]), "row N is not its seed's draw|matched count"),
        (lambda r: r[1]["w_row"].__setitem__(0, 0.0), "row N is not its seed's draw"),
        (lambda r: r[1]["pre_row"].__setitem__(0, 0), "row N is not its seed's draw"),
        (lambda r: r[0].update(n=r[0]["n"] + 1), "makes unit"),
        (lambda r: r[1].update(matched=r[1]["matched"] + 1), "matched count"),
        (lambda r: _first_cell(r)["retargeted"].pop(), "re-pointed entries are not its draw"),
        (lambda r: _first_cell(r)["prior"].__setitem__(0, -1), "prior sources"),
        (lambda r: _first_cell(r).update(repoint="OFF"), "re-pointed entries are not its draw"),
        (lambda r: r[0].update(unit_crc=r[0]["unit_crc"] + 1), "unit digest"),
        (lambda r: r[0]["encoder_row"].__setitem__(0, 9.0), "unit digest"),
        (lambda r: r[0].update(rows_touched=[0]), "rows_touched"),
        (lambda r: r[-1].update(params=r[-1]["params"] + 1), "other params"),
        (lambda r: r[0].update(params=r[0]["params"] + 1), "first join row makes other params"),
        (lambda r: r.reverse(), "makes unit"),
        (lambda r: r[0].update(model="izh"), "LIF row"),
        (lambda r: r[0].update(schema="join.v1"), "v2 row"),
    ],
)
def test_a_tampered_join_row_is_refused_in_one_pass(plant, message):
    from snn_data_lake.engine.brain import make_reservoir

    rows = _roundtrip(_grown(3, born=257).joins)
    plant(rows)
    pool = make_reservoir(0, 257)
    before = pool.params_fingerprint()
    with pytest.raises(ValueError, match=message):
        pool.rebuild_joins(rows)
    assert pool.n == 257 and pool.params_fingerprint() == before  # nothing written


def test_a_coin_off_row_claiming_moved_entries_is_refused():
    from snn_data_lake.engine.brain import make_reservoir

    live = _grown(3, born=257)
    rows = _roundtrip(live.joins)
    _first_cell(rows)["repoint"] = "OFF"  # a coin-on row relabelled coin-off keeps its moved cells
    with pytest.raises(ValueError, match="re-pointed entries are not its draw"):
        make_reservoir(0, 257).rebuild_joins(rows)
    rows = _roundtrip(_coin_off_grown().joins)
    off = next(r for r in rows if r.get("repoint"))
    off["retargeted"], off["prior"] = [[0, 0]], [0]  # a coin-off row may move nothing
    with pytest.raises(ValueError, match="re-pointed entries are not its draw"):
        make_reservoir(0, 257).rebuild_joins(rows)


def test_a_born_size_outside_the_factory_is_refused():
    from snn_data_lake.engine.brain import make_reservoir

    for bad in (0, -1, 2.0, True):
        with pytest.raises(ValueError, match="REFUSED"):
            make_reservoir(0, bad)
