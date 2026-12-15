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
        pool.join(1 if j % 2 == 0 else -1, 9000 + j, row)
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
    row = pool.draw_join(1, 9000, list(np.zeros(64) + 0.01))
    row["w_row"] = [abs(x) * 0.5 for x in row["w_row"]]
    row["pre_row"] = [0] * len(row["pre_row"])
    row["retargeted"] = []
    # 2026-12-15 merge (H' apply_join, JOIN_SCHEMA v2): the forged row also forges its prior
    # sources, which that apply_join checks against the pool, so it still applies live
    row["prior"] = []
    pool.apply_join(row)  # the forged row applies live (apply_join checks shape and Dale only)
    rec = _roundtrip(reservoir_carrier(pool, 0, 0))
    with pytest.raises(ValueError, match="not the draw of its join seed"):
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


# -- PR 96's one-pass installer (KernelLsmPool.install_grown), a library method no restore calls --


def _grown_structure(pool):
    """PR 96's grown form of a live pool: {seed, sign, encoder_row} per join, the grown pre, w."""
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


def _install(g, born=257):
    from snn_data_lake.engine.brain import make_reservoir

    pool = make_reservoir(0, born)
    pool.install_grown(g["joins"], g["pre"], g["w"])
    return pool


def test_install_grown_makes_the_live_structure():
    live = _grown(3, born=257)
    back = _install(_grown_structure(live))
    assert back.n == live.n
    assert back.params_fingerprint() == live.params_fingerprint()
    assert np.array_equal(back.signs, live.signs) and np.array_equal(back.w_in, live.w_in)
    assert np.array_equal(back._model_ids, live._model_ids)


def _moved_cell(g, n0=257):
    """(flat index, new unit) of a born edge the join coin moved to a joined unit."""
    n = n0 + len(g["joins"])
    pre = np.asarray(g["pre"]).reshape(n, len(g["pre"]) // n)
    rows, cols = np.nonzero(pre[:n0] >= n0)
    assert rows.size, "no moved born edge in the fixture"
    return int(rows[0]) * pre.shape[1] + int(cols[0]), int(pre[rows[0], cols[0]])


def _plant_earlier(g):
    i, _ = _moved_cell(g)
    g["pre"][i] = 0  # back to a born unit that is not its draw


def _plant_wrong_sign(g):
    i, to = _moved_cell(g)
    others = [
        m for m in range(257, 260) if g["joins"][m - 257]["sign"] != g["joins"][to - 257]["sign"]
    ]
    g["pre"][i] = others[0]


def _plant_coin_off(g):
    _, to = _moved_cell(g)
    g["joins"][to - 257]["repoint"] = "OFF"  # the unit an edge moved to claims a coin-off join


@pytest.mark.parametrize(
    "plant",
    [
        pytest.param(lambda g: g.update(joins=[]), id="joins-empty"),
        pytest.param(lambda g: g["joins"].pop(), id="join-dropped"),
        pytest.param(lambda g: g["joins"].reverse(), id="joins-reordered"),
        pytest.param(lambda g: g["joins"][0].update(seed=1), id="join-seed"),
        pytest.param(lambda g: g["joins"][0].update(sign=-g["joins"][0]["sign"]), id="join-sign"),
        pytest.param(lambda g: g["joins"][0].update(unit_id="u"), id="join-extra-key"),
        pytest.param(lambda g: g["w"].__setitem__(-1, 0.0), id="joined-weight"),
        pytest.param(lambda g: g["w"].__setitem__(0, 0.5), id="born-weight"),
        pytest.param(lambda g: g["pre"].__setitem__(-1, 258), id="joined-edge"),
        pytest.param(_plant_earlier, id="moved-edge-undone"),
        pytest.param(_plant_wrong_sign, id="moved-edge-wrong-sign"),
        pytest.param(_plant_coin_off, id="moved-edge-to-coin-off-unit"),
        pytest.param(lambda g: g["pre"].__setitem__(0, 0.5), id="float-edge"),
    ],
)
def test_a_tampered_grown_structure_is_refused(plant):
    g = _grown_structure(_grown(3, born=257))
    plant(g)
    with pytest.raises(ValueError, match="REFUSED"):
        _install(g)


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


@pytest.mark.parametrize(
    "edit, message",
    [
        (_to_earlier_joined, "not moved to a later joined unit"),
        (_to_wrong_sign, "new unit's sign"),
    ],
)
def test_a_forged_edge_is_refused_by_its_own_check(edit, message):
    pool = _grown(3, born=257)
    edit(pool)
    with pytest.raises(ValueError, match=message):
        _install(_grown_structure(pool))


def test_a_grown_structure_installs_only_on_a_freshly_born_pool():
    from snn_data_lake.engine.brain import make_reservoir

    g = _grown_structure(_grown(3, born=257))
    pool = _install(g)
    with pytest.raises(ValueError, match="freshly born"):
        pool.install_grown(g["joins"], g["pre"], g["w"])
    ticked = _fed(make_reservoir(0, 257), 1, 1)
    with pytest.raises(ValueError, match="freshly born"):
        ticked.install_grown(g["joins"], g["pre"], g["w"])


def test_installed_units_cannot_leave():
    pool = _install(_grown_structure(_grown(3, born=257)))
    with pytest.raises(ValueError, match="not a joined unit that can leave"):
        pool.plan_leave(257)


def test_a_born_size_outside_the_factory_is_refused():
    from snn_data_lake.engine.brain import make_reservoir

    for bad in (0, -1, 2.0, True):
        with pytest.raises(ValueError, match="REFUSED"):
            make_reservoir(0, bad)
