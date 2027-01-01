"""Batched structure replay (scale note r0, C+D merged shape 2026-12-05 19:22Z): the replay defers
only the two O(N) steps (compile, fingerprint) inside the same apply code; every per-row refusal
still runs in order; the params fingerprint is checked at the last applied row (the watermark row
when a record's watermark stops the replay); any refusal or mismatch falls back to the row-by-row
path, which names the row. One fingerprint per join/leave: boundary = staged. Written red first."""

import copy
import json

import numpy as np
import pytest

from snn_data_lake.engine import brain as B
from snn_data_lake.growth.neuron_zoo import AUTAPSE, NeuronSpec
from snn_data_lake.reservoir import recurrent_pool as rp

SEED = 0
TAG = "brain.reservoir"
AUT = NeuronSpec(("lif", "autapse"), "mixed_r")


def _join(pool, sign, join_seed, model=None):
    encoder_row = rp.w_in(B.reservoir_recording_seed(SEED), pool.n + 1)[pool.n]
    row = pool.draw_join(sign, join_seed, encoder_row, coin=True)
    if model is not None:
        row = dict(row, model=model, unit_crc=rp.unit_crc(row["sign"], row["encoder_row"], model))
    row = dict(row, unit_id=join_seed, pool=TAG, params=pool.apply_join(row, dry=True))
    pool.apply_join(row)
    return json.loads(json.dumps({"kind": "join", **row}))


def _leave(pool, unit):
    row = pool.plan_leave(unit)
    row = dict(row, unit_id=unit, pool=TAG, params=pool.apply_leave(row, dry=True))
    pool.apply_leave(row)
    return json.loads(json.dumps({"kind": "leave", **row}))


def _state(pool):
    """Every piece of pool state a replay could leave different."""
    out = {
        "fingerprint": pool.fingerprint(),
        "params": pool.params_fingerprint(),
        "boundary": pool.boundary,
        "n": pool.n,
        "pre": pool.pre.tolist(),
        "w": pool.w.tolist(),
        "w_in": None if pool.w_in is None else pool.w_in.tolist(),
        "signs": pool.signs.tolist(),
        "joined": sorted((u, sorted(d.items())) for u, d in pool._joined.items()),
        "left": sorted(pool._left),
        "left_idx": pool._left_idx.tolist(),
        "leave_digest_log": pool.leave_digest_log,
        "model_ids": None if pool._model_ids is None else pool._model_ids.tolist(),
        "self_w": None if pool._self_w is None else pool._self_w.tolist(),
        "tick": pool._kt.tick_index,
        "arrays": {k: v.tolist() for k, v in pool._kt.state.arrays.items()},
    }
    return json.loads(json.dumps(out, default=str))


def _ledger(make):
    live = make()
    rows = [_join(live, +1, 1), _join(live, -1, 2)]
    rows.append(_leave(live, rp.N))
    rows += [_join(live, +1, 3), _join(live, -1, 4)]
    return live, rows


def _both(make, rows, **kw):
    one, many = make(), make()
    rest_one = one.replay_structure(rows, pool_tag=TAG, batch=False, **kw)
    rest_many = many.replay_structure(rows, pool_tag=TAG, batch=True, **kw)
    assert rest_one == rest_many
    assert many.batch_log == [{"route": "batched", "reason": ""}]  # a fresh pool really batches
    return one, many


def test_batched_replay_is_byte_identical_to_row_by_row_with_a_leave_between_joins():
    make = lambda: B.make_reservoir(SEED)  # noqa: E731
    live, rows = _ledger(make)
    one, many = _both(make, rows)
    assert _state(one) == _state(many)
    assert many.params_fingerprint() == live.params_fingerprint()


def test_batched_replay_is_byte_identical_on_an_autapse_pool_with_an_autapse_joiner():
    make = lambda: B.make_reservoir(SEED, neuron_models=AUT)  # noqa: E731
    live = make()
    rows = [_join(live, +1, 1, model=AUTAPSE), _join(live, -1, 2)]
    rows.append(_leave(live, rp.N))
    rows.append(_join(live, +1, 3))
    one, many = _both(make, rows)
    assert _state(one) == _state(many)
    assert many._self_w is not None and many._self_w.shape[0] == live.n


def _chain():
    """09:10Z chain (D): a later join re-points an entry of an earlier joiner's own row, then the
    earlier joiner leaves."""
    live = B.make_reservoir(SEED)
    rows = [_join(live, +1, 1)]
    first = rp.N
    for seed in range(2, 200):
        probe = copy.deepcopy(live)
        row = probe.draw_join(
            +1, seed, rp.w_in(B.reservoir_recording_seed(SEED), probe.n + 1)[probe.n], coin=True
        )
        if any(int(i) == first for i, _c in np.asarray(row["retargeted"]).reshape(-1, 2)):
            rows.append(_join(live, +1, seed))
            break
    else:
        pytest.skip("no draw re-points the first joiner's row")
    rows.append(_leave(live, first))
    return live, rows


def test_batched_replay_matches_on_the_chain_where_a_joiner_whose_row_was_repointed_leaves():
    live, rows = _chain()
    assert len(rows) == 3
    one, many = _both(lambda: B.make_reservoir(SEED), rows)
    assert _state(one) == _state(many)
    assert many.params_fingerprint() == live.params_fingerprint()


def test_a_watermark_between_two_joins_checks_the_watermark_row_and_returns_the_rest():
    _live, rows = _ledger(lambda: B.make_reservoir(SEED))
    one, many = _both(lambda: B.make_reservoir(SEED), rows, until_rows=2)
    assert _state(one) == _state(many)
    assert many.params_fingerprint() == rows[1]["params"]


def test_a_wrong_last_row_falls_back_and_is_refused_as_row_by_row_refuses_it():
    _live, rows = _ledger(lambda: B.make_reservoir(SEED))
    bad = [dict(r) for r in rows]
    bad[-1]["params"] = int(bad[-1]["params"]) ^ 1
    with pytest.raises(ValueError, match="other params than its journaled fingerprint"):
        B.make_reservoir(SEED).replay_structure(bad, pool_tag=TAG, batch=True)
    bad = [dict(r) for r in rows]
    bad[3]["sign"] = -bad[3]["sign"]  # a cheap per-row refusal still fires inside the batch
    with pytest.raises(ValueError, match="REFUSED"):
        B.make_reservoir(SEED).replay_structure(bad, pool_tag=TAG, batch=True)


def test_a_wrong_middle_row_params_pass_the_batch_and_only_the_row_by_row_audit_sees_it():
    """D item 4: the batch checks the last (or watermark) row only, so a middle row whose journaled
    params are wrong but whose edit is right passes it; the row-by-row path (batch=False), which
    the final battery runs as a named audit, refuses it. This red pins that limit."""
    _live, rows = _ledger(lambda: B.make_reservoir(SEED))
    bad = [dict(r) for r in rows]
    bad[1]["params"] = int(bad[1]["params"]) ^ 1
    B.make_reservoir(SEED).replay_structure(bad, pool_tag=TAG, batch=True)
    with pytest.raises(ValueError, match="other params than its journaled fingerprint"):
        B.make_reservoir(SEED).replay_structure(bad, pool_tag=TAG, batch=False)


def test_a_refused_batch_leaves_the_pool_as_the_row_by_row_refusal_leaves_it():
    _live, rows = _ledger(lambda: B.make_reservoir(SEED))
    bad = [dict(r) for r in rows]
    bad[3]["sign"] = -bad[3]["sign"]
    one, many = B.make_reservoir(SEED), B.make_reservoir(SEED)
    for pool, batch in ((one, False), (many, True)):
        with pytest.raises(ValueError):
            pool.replay_structure(bad, pool_tag=TAG, batch=batch)
    assert _state(one) == _state(many)


def test_a_pool_not_at_rest_replays_row_by_row():
    _live, rows = _ledger(lambda: B.make_reservoir(SEED))
    one, many = B.make_reservoir(SEED), B.make_reservoir(SEED)
    for pool in (one, many):
        for x in np.random.default_rng(5).uniform(0, 1, (3, rp.N_IN)):
            pool.percept(x)
    one.replay_structure(rows, pool_tag=TAG, batch=False)
    many.replay_structure(rows, pool_tag=TAG, batch=True)
    assert _state(one) == _state(many)


def test_one_fingerprint_per_join_and_leave_keeps_the_boundary_value():
    pool = B.make_reservoir(SEED)
    assert pool.boundary is not None
    for step in (
        lambda: _join(pool, +1, 1),
        lambda: _join(pool, -1, 2),
        lambda: _leave(pool, rp.N),
    ):
        row = step()
        assert pool.boundary == pool.params_fingerprint() == row["params"]


def test_a_state_array_off_its_fresh_value_goes_row_by_row():
    """C 19:45Z: zero membrane is not enough; a threshold entry off its fresh value must not be
    rebuilt fresh by the batch's _start."""
    _live, rows = _ledger(lambda: B.make_reservoir(SEED))
    one, many = B.make_reservoir(SEED), B.make_reservoir(SEED)
    for pool in (one, many):
        pool._kt.state.arrays["thr"][3] = pool._kt.state.arrays["thr"][3] + 1
    one.replay_structure(rows, pool_tag=TAG, batch=False)
    many.replay_structure(rows, pool_tag=TAG, batch=True)
    assert many.batch_log[-1] == {"route": "row by row", "reason": "not at rest"}
    assert _state(one) == _state(many)


def test_every_route_is_logged_and_a_fallback_names_its_reason():
    _live, rows = _ledger(lambda: B.make_reservoir(SEED))
    good = B.make_reservoir(SEED)
    good.replay_structure(rows, pool_tag=TAG, batch=True)
    assert good.batch_log == [{"route": "batched", "reason": ""}]
    bad = [dict(r) for r in rows]
    bad[-1]["params"] = int(bad[-1]["params"]) ^ 1
    pool = B.make_reservoir(SEED)
    with pytest.raises(ValueError):
        pool.replay_structure(bad, pool_tag=TAG, batch=True)
    assert pool.batch_log[-1]["route"] == "row by row"
    assert "batched replay makes other params" in pool.batch_log[-1]["reason"]


def test_a_host_fault_in_the_batch_is_re_raised_not_retried(monkeypatch):
    _live, rows = _ledger(lambda: B.make_reservoir(SEED))
    pool = B.make_reservoir(SEED)

    def boom(self, expected):
        raise MemoryError("planted")

    monkeypatch.setattr(rp.KernelLsmPool, "_end_deferral", boom)
    with pytest.raises(MemoryError, match="planted"):
        pool.replay_structure(rows, pool_tag=TAG, batch=True)
