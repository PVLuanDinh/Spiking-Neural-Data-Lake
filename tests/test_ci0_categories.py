"""CI0 commit 7 (PREREG-CI0 v3 s6 (7), BUILD-PLAN s9-s11, 0a item 5): vocabulary across a reopen.

R-C3: a journal of classes {0,1} under scope 1 and {2,3} under scope 2, hydrated under scope 2:
`_categories == {0,1,2,3}` (the seen-set: eligible events plus `out_of_scope` events). Planted: a
scoped hydration WITHOUT the seen-set yields {2,3}.
R-S3: with no scope, categories and the refit's `m` equal the parent's (no seen-set is built).
R-S4: an excluded refusal carrying a NEW class id (stale_proto, bad_scope, a session conflict) stays
out of `_categories`, under a scope too.
R-S5: a class seen only in events older than the kept buffer: at no scope `m` is the parent's; with
a scope `m` includes it.
"""

import random

from snn_data_lake.growth.neurogenesis_engine import (
    NeurogenesisSelfImprove,
    hydrate_transitions,
    pack_percept,
)

W = 6


def _ev(seq, cat, scope=None, session=1, pseq=None, flushed="10", **kw):
    rng = random.Random(seq)
    e = {
        "kind": "percept",
        "event_id": f"{session}-{seq}",
        "session": str(session),
        "seq": str(seq),
        "valid": "1",
        "split": "train",
        "provenance": "self",
        "x": pack_percept([float(cat == k) + 0.3 * rng.random() for k in range(W)]),
        "category": str(cat),
        "n_protos": "10",
        "proto_boot": "10",
        "proto_flushed": flushed,
        "pseq": str(pseq if pseq is not None else seq),
        "encoder": f"arm.percept gained width={W}",
    }
    if scope is not None:
        e["scope"] = str(scope)
    e.update(kw)
    return e


def _journal():
    ev = [_ev(i, i % 2, scope=1) for i in range(1, 21)]
    return ev + [_ev(i, 2 + i % 2, scope=2) for i in range(21, 41)]


def test_rc3_vocabulary_survives_scoped_hydration():
    out = hydrate_transitions(_journal(), width=W, n_units=None, buffer_cap=1000, scope=2)
    assert out["categories"] == {0, 1, 2, 3}
    assert set(out["y"]) <= {2, 3}
    eng = NeurogenesisSelfImprove(refit_every=5, seed=750_090, device="cpu", task_scope=2)
    eng.restore_transitions(_journal())
    assert eng._categories == {0, 1, 2, 3}


def test_rs3_no_scope_is_the_parents_vocabulary():
    plain = [_ev(i, i % 4) for i in range(1, 41)]
    out = hydrate_transitions(plain, width=W, n_units=None, buffer_cap=1000)
    assert out["categories"] == {0, 1, 2, 3}


def test_rs4_excluded_refusals_stay_out():
    ev = _journal()
    ev.append(_ev(41, 9, scope=2, pseq=41))  # stale: 9 >= every durability proof (10 is the proof)
    ev[-1]["category"] = "99"
    ev.append(_ev(42, 7, scope="07", pseq=42))  # bad_scope
    for token in (None, 2):
        out = hydrate_transitions(ev, width=W, n_units=None, buffer_cap=1000, scope=token)
        assert 99 not in out["categories"] and 7 not in out["categories"]
        assert out["refusals"].get("stale_proto") == 1 and out["refusals"].get("bad_scope") == 1


def test_rs5_aged_out_class():
    ev = [_ev(1, 5, scope=1)] + [_ev(i, 2 + i % 2, scope=2) for i in range(2, 60)]
    plain = [dict(e) for e in ev]
    for e in plain:
        e.pop("scope")
    none_out = hydrate_transitions(plain, width=W, n_units=None, buffer_cap=20)
    assert 5 in none_out["categories"] and 5 not in none_out["y"]  # today's behaviour, unchanged
    eng = NeurogenesisSelfImprove(
        refit_every=5,
        seed=750_091,
        device="cpu",
        buffer_cap=20,
        task_scope=2,
        scoped_refit=True,
        prune=False,
    )
    eng.restore_transitions(ev)
    assert 5 in eng._categories
    for _ in range(5):
        eng.tick()
    assert int(eng.grown_model.beta.shape[1]) >= 6  # the aged-out past class keeps its column
