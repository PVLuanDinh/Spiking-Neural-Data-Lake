"""CI0 commit 4, engine half (PREREG-CI0 v3 s6 (4), BUILD-PLAN s1 rows 1-1c, ROW-PROPOSAL s4).

R-0: no token = today's engine (buffer, trajectory, growth blob).
R-1: after `begin_scope(2)` with scope-1 pairs buffered, no buffered pair has scope != 2.
R-2: `scope_violations` counts a planted out-of-scope pair; the clean path reads 0.
R-3: hydration under scope 2 refuses scope-1 events as `out_of_scope` (counted) and no pair
     bridges the boundary; under None the same journal hydrates as today.
R-4: the events handed to hydration are not modified (the lake is append-only, P4b).
R-5: a refit trains on exactly the in-scope rows (a planted out-of-scope pair is excluded).
R-7: an event WITHOUT a `scope` field hydrates under None as today; under a token, `out_of_scope`.
"""

import copy
import random

import pytest

from snn_data_lake.engine.brain import make_brain
from snn_data_lake.growth.neurogenesis_engine import (
    NeurogenesisSelfImprove,
    hydrate_transitions,
    pack_percept,
)

W = 6


def _stream(eng, n, classes, seed):
    rng = random.Random(seed)
    for _ in range(n):
        c = rng.choice(classes)
        eng.observe([float(c == k) + 0.5 * rng.random() for k in range(W)], c)


def _ev(seq, pseq, cat, scope=None, session=1):
    e = {
        "kind": "percept",
        "event_id": f"{session}-{seq}",
        "session": str(session),
        "seq": str(seq),
        "valid": "1",
        "split": "train",
        "provenance": "self",
        "x": pack_percept([0.1 * seq] * W),
        "category": str(cat),
        "n_protos": "10",
        "proto_boot": "10",
        "proto_flushed": "10",
        "pseq": str(pseq),
        "encoder": f"arm.percept gained width={W}",
    }
    if scope is not None:
        e["scope"] = str(scope)
    return e


def _journal():
    ev = [_ev(i, i, i % 2, scope=1) for i in range(1, 11)]
    ev += [_ev(i, i, 2 + i % 2, scope=2) for i in range(11, 21)]
    return ev


def test_r0_no_token_is_todays_engine():
    a = NeurogenesisSelfImprove(refit_every=5, seed=750_040, device="cpu")
    b = NeurogenesisSelfImprove(refit_every=5, seed=750_040, device="cpu", task_scope=None)
    for e in (a, b):
        _stream(e, 120, [0, 1, 2, 3], 750_040)
        for _ in range(5):
            e.tick()
    assert a._buf_x == b._buf_x and a._buf_y == b._buf_y
    assert a.trajectory == b.trajectory and a.growth_state_bytes() == b.growth_state_bytes()


def test_r1_begin_scope_drops_other_scopes():
    eng = NeurogenesisSelfImprove(refit_every=5, seed=750_041, device="cpu", task_scope=1)
    _stream(eng, 50, [0, 1], 750_041)
    assert len(eng._buf_x) == 49
    eng.begin_scope(2)
    assert len(eng._buf_x) == 0 and eng.scope_violations == 0
    _stream(eng, 30, [2, 3], 750_042)
    assert len(eng._buf_x) == 29 and set(eng._buf_y) <= {2, 3}
    assert eng._prev is not None  # the chain restarted at scope 2's first percept


def test_r2_invariant_counts_a_planted_pair():
    eng = NeurogenesisSelfImprove(refit_every=5, seed=750_043, device="cpu", task_scope=2)
    _stream(eng, 20, [2, 3], 750_043)
    assert eng.scope_violations == 0
    eng._buf_x.append([0.0] * W)
    eng._buf_y.append(0)
    eng._buf_s.append(1)  # planted: a scope-1 pair forced into a scope-2 buffer
    assert eng.scope_violations == 1


def test_r3_hydration_refuses_out_of_scope_and_r4_events_untouched():
    ev = _journal()
    before = copy.deepcopy(ev)
    out = hydrate_transitions(ev, width=W, n_units=None, buffer_cap=1000, scope=2)
    assert out["refusals"].get("out_of_scope") == 10
    assert set(out["y"]) <= {2, 3} and len(out["y"]) == 9  # 10 scope-2 events, no bridging pair
    assert ev == before
    plain = hydrate_transitions(ev, width=W, n_units=None, buffer_cap=1000)
    assert "out_of_scope" not in plain["refusals"] and len(plain["y"]) == 19


def test_r3_engine_restore_tags_hydrated_pairs():
    eng = NeurogenesisSelfImprove(refit_every=5, seed=750_044, device="cpu", task_scope=2)
    assert eng.restore_transitions(_journal()) == 9
    assert eng._buf_s == [2] * 9 and eng.transition_refusals.get("out_of_scope") == 10


def test_r5_refit_trains_on_in_scope_rows_only(monkeypatch):
    eng = NeurogenesisSelfImprove(refit_every=5, seed=750_045, device="cpu", task_scope=2)
    _stream(eng, 80, [2, 3], 750_045)
    eng._buf_x.append([9.0] * W)
    eng._buf_y.append(0)
    eng._buf_s.append(1)  # planted out-of-scope pair
    seen = {}
    import snn_data_lake.growth.ng_snn as ng

    real = ng.marginal_holdout

    def spy(y, holdout):  # the refit's full row set (training + held-out)
        seen.setdefault("y", list(y))  # the first call is the refit's own split
        return real(y, holdout)

    monkeypatch.setattr(ng, "marginal_holdout", spy)
    for _ in range(5):
        eng.tick()
    assert seen and 0 not in seen["y"] and len(seen["y"]) == 79


def test_r7_event_without_scope_field():
    ev = [_ev(i, i, i % 2) for i in range(1, 6)]
    assert len(hydrate_transitions(ev, width=W, n_units=None, buffer_cap=1000)["y"]) == 4
    out = hydrate_transitions(ev, width=W, n_units=None, buffer_cap=1000, scope=1)
    assert out["refusals"].get("out_of_scope") == 5 and out["y"] == []


def test_task_scope_key_reaches_the_engine(tmp_path, monkeypatch):
    monkeypatch.setenv("NORD_HOME", str(tmp_path))
    b = make_brain(seed=750_046, device="cpu", grower_kwargs={"task_scope": 3})
    assert b.neuro._scope == 3
    with pytest.raises(ValueError):
        NeurogenesisSelfImprove(task_scope=-1)
