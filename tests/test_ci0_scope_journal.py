"""CI0 commit 4, Brain half (A-section 1 to PREREG-CI0 v3, bound 536826611f52): journaled scope.

R-7w (i) a scoped brain's percept events carry `scope` and round-trip through `load_episodes`;
(ii) an unknown extra key is refused by the ONE writer; (iii) a malformed scope value is refused
("", "abc", "-1", "1.5", "007"); (iv) `scope` on a `teach` event is refused; (v) a journal
event with a malformed scope hydrates as `bad_scope` (outside buffer and categories);
(vi) an unscoped brain's percept events carry no `scope` key (R-0 for the journal).
"""

from contextlib import contextmanager

import pytest

from snn_data_lake.growth.neurogenesis_engine import hydrate_transitions, pack_percept

BAD = ("", "abc", "-1", "1.5", "007")


@contextmanager
def _brain(**kw):
    from snn_data_lake.engine.brain import make_brain
    from snn_data_lake.substrate import home

    with home.throwaway_home():
        home.require_isolated_home()
        brain = make_brain(seed=750_050, persist=True, device="cpu", **kw)
        try:
            yield brain
        finally:
            brain.close()


def _percepts():
    from snn_data_lake.substrate import home

    return [e for e in home.load_episodes(all_kinds=True) if e.get("kind") == "percept"]


def _slots(scope=None, extra=None):
    s = {
        "x": pack_percept([0.5] * 64),
        "category": "1",
        "n_protos": "2",
        "pseq": "1",
        "provenance": "self",
        "proto_boot": "0",
        "proto_flushed": "0",
    }
    if scope is not None:
        s["scope"] = scope
    s.update(extra or {})
    return s


def test_scoped_brain_journals_scope_and_unscoped_does_not():
    with _brain(grower_kwargs={"task_scope": 4}) as b:
        for _ in range(8):
            b.tick()
        ev = _percepts()
        assert ev and {e.get("scope") for e in ev} == {"4"}
    with _brain() as b:
        for _ in range(8):
            b.tick()
        ev = _percepts()
        assert ev and all("scope" not in e for e in ev)


def test_writer_refuses_unknown_key_bad_scope_and_scope_on_teach():
    with _brain(grower_kwargs={"task_scope": 4}) as b:
        assert b._append_learner_event("percept", _slots(scope="4")) is not None
        with pytest.raises(ValueError):
            b._append_learner_event("percept", _slots(extra={"scopee": "1"}))
        assert len([e for e in _percepts() if e.get("scope") == "4"]) >= 1
        for v in BAD:
            with pytest.raises(ValueError):
                b._append_learner_event("percept", _slots(scope=v))
        from snn_data_lake.substrate.learner_events import KIND_SPECS

        reserved = {"kind", "event_id", "stream", "session", "seq", "schema", "valid", "split"}
        teach = {k: "1" for k in KIND_SPECS["teach"]["slots"] if k not in reserved | {"encoder"}}
        teach["scope"] = "4"
        with pytest.raises(ValueError, match="writer slot"):  # the slot check, not a later one
            b._append_learner_event("teach", teach)


def _ev(seq, scope):
    e = {
        "kind": "percept",
        "event_id": f"1-{seq}",
        "session": "1",
        "seq": str(seq),
        "valid": "1",
        "split": "train",
        "provenance": "self",
        "x": pack_percept([0.1] * 6),
        "category": str(seq % 2),
        "n_protos": "10",
        "proto_boot": "10",
        "proto_flushed": "10",
        "pseq": str(seq),
        "encoder": "arm.percept gained width=6",
        "scope": scope,
    }
    return e


@pytest.mark.parametrize("bad", BAD)
def test_malformed_scope_in_journal_is_bad_scope(bad):
    ev = [_ev(1, "1"), _ev(2, bad), _ev(3, "1")]
    for token in (None, 1):
        out = hydrate_transitions(ev, width=6, n_units=None, buffer_cap=100, scope=token)
        assert out["refusals"].get("bad_scope") == 1
        assert out["y"] == [] and 0 not in out["categories"]  # the bad endpoint breaks both pairs
