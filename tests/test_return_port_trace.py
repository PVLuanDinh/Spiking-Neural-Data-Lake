"""Eligibility row r1 (DESIGN specs/022-unified-brain-arc/evidence/
return-port-eligibility-DESIGN-1206.md, A+B confirmed 2026-12-06 21:42Z; red intents at 4e244319):
one return-port trace per event, the marker, the marker row, the refusals and the one-way door.
Fixtures only; no live path."""

import inspect
import json
import subprocess

import pytest
from test_g9_posed_actor import _bind, _episode
from test_r2_replay_hydration import _private_brain

from snn_data_lake.growth.grown_code import GrownReturnPort, GrownUnit
from snn_data_lake.readout import posed_problem
from snn_data_lake.readout.posed_problem import PosedRefused, posed_source

RULE = {"lr": 0.1, "a_plus": 1.0, "a_minus": 1.0, "tau_plus": 100.0, "tau_minus": 100.0}
EVENT = 30.0
ROOT = __import__("pathlib").Path(__file__).resolve().parents[1]


def _port(rule_extra=None):
    """One window-12 target, rows from A and B; OWN is the readout's packet source (no row)."""
    unit = GrownUnit(0, (0.0,), 1.0, 12, 1, (0.0,))
    birth = {
        0: {
            "origin": "constructed",
            "unit_id": 0,
            "sign": 1,
            "w_in": [0.0],
            "threshold": 1.0,
            "window": 12,
        }
    }
    rows = [
        {"source": s, "target": 0, "sign": 1, "weight": 0.5, "delay": 0, "receipt": "6" * 64}
        for s in ("A", "B")
    ]
    rule = {**RULE, "tau_e": 1000.0, **(rule_extra or {})}
    signs = {"A": 1, "B": 1, "OWN": 1}
    port = GrownReturnPort((unit,), birth, ("A", "B", "OWN"), signs, rows, rule)
    return port, unit


def _apply(port, unit, k, *, crossing, delivered=(), reward=1.0, learn=True, per_event=True):
    """Event k on an abutting clock (start = k * EVENT = the previous end)."""
    start = k * EVENT
    port.apply(
        event_id=f"e{k}",
        units=(unit,),
        packet=("OWN", start + 15.0),
        target_latencies={0: crossing},
        start=start,
        end=start + EVENT,
        reward=reward,
        learn=learn,
        eligible=(True, True),
        delivered=delivered,
        per_event=per_event,
    )
    return list(port.weights)


@pytest.mark.parametrize("per_event", [True, False])
def test_r_trace_once_a_second_teach_with_no_new_pairing_changes_nothing(per_event):
    port, unit = _port()
    after1 = _apply(port, unit, 0, crossing=5, delivered=[["A", 2]], per_event=per_event)
    assert after1[0] != 0.5  # event 0 paired and learned
    after2 = _apply(port, unit, 1, crossing=None, reward=-1.0, per_event=per_event)
    if per_event:
        assert after2 == after1
    else:  # put-back: the old rule re-applies the carried trace (factor exactly 1.0)
        assert after2 != after1


@pytest.mark.parametrize("per_event", [True, False])
def test_r_trace_own_event_each_teach_consumes_only_its_own_trace(per_event):
    port, unit = _port()
    w1 = _apply(port, unit, 0, crossing=5, delivered=[["A", 2]], per_event=per_event)
    w2 = _apply(port, unit, 1, crossing=5, delivered=[["B", 2]], per_event=per_event)
    assert w2[1] != w1[1]  # B paired in event 1
    assert (w2[0] == w1[0]) is per_event  # A's event-0 trace is not consumed again


def test_r_trace_own_event_the_other_two_reward_deltas_callers_build_a_fresh_trace():
    """Callers 2 and 3 (design sec 3), pinned as already satisfying R-TRACE-OWN-EVENT."""
    from snn_data_lake.readout import interaction_learning

    # 2026-12-06 (path piece 2): the chat deposit's body moved into grown_out_deposit (one body)
    assert "e = [0.0]" in inspect.getsource(posed_problem.grown_out_deposit)
    assert "grown_out_deposit(" in inspect.getsource(posed_problem.chat_grown_deposit)
    assert "n.e = [0.0] * self.n_in" in inspect.getsource(interaction_learning)
    out = subprocess.run(
        ["git", "-C", str(ROOT), "grep", "-n", "reward_deltas(", "--", "src"],
        capture_output=True,
        text=True,
    ).stdout
    callers = sorted(
        line.split(":")[0] for line in out.splitlines() if "def reward_deltas" not in line
    )
    assert callers == [
        "src/snn_data_lake/growth/grown_code.py",
        "src/snn_data_lake/plasticity/r_stdp.py",
        "src/snn_data_lake/readout/posed_problem.py",
    ]


@pytest.mark.parametrize("per_event", [True, False])
def test_r_trace_no_cross_a_pre_in_event_k_never_pairs_with_a_post_in_event_k_plus_1(per_event):
    port, unit = _port()
    w1 = _apply(port, unit, 0, crossing=None, delivered=[["A", 2]], per_event=per_event)
    assert w1 == [0.5, 0.5]
    w2 = _apply(port, unit, 1, crossing=5, per_event=per_event)
    assert (w2 == w1) is per_event  # the old rule pairs the stale pre across the events


def test_r_tau_e_unread_a_marker_port_behaves_the_same_without_tau_e():
    a, ua = _port()
    b, ub = _port()
    del b.factory["rule"]["tau_e"]
    for k, (cross, dl) in enumerate([(5, [["A", 2]]), (None, ()), (5, [["B", 2]])]):
        assert _apply(a, ua, k, crossing=cross, delivered=dl) == _apply(
            b, ub, k, crossing=cross, delivered=dl
        )
    with pytest.raises(KeyError):  # the old rule does read it: the red can see a read
        _apply(b, ub, 3, crossing=5, per_event=False)


@pytest.mark.parametrize("learn", [True, False])
def test_eligibility_is_empty_after_every_marker_apply(learn):
    port, unit = _port()
    for k, (cross, dl) in enumerate([(5, [["A", 2]]), (3, [["A", 2], ["B", 2]]), (None, ())]):
        _apply(port, unit, k, crossing=cross, delivered=dl, learn=learn)
        assert not port.eligibility.items


def _masks(actor):
    return {
        "neuron_mask": [True] * len(actor.reader.learner.neurons),
        "return_mask": [True] * len(actor.port.rows),
        "return_neutered": False,
    }


def _posed_rows(monkeypatch, brain):
    rows = []
    real = brain._append_learner_event

    def capture(kind, payload):
        if kind == "posed_problem":
            rows.append(json.loads(payload["source"]))
        return real(kind, payload)

    monkeypatch.setattr(brain, "_append_learner_event", capture)
    return rows


def _unmarked_bind(monkeypatch, brain):
    from snn_data_lake.engine.brain import Brain

    real = Brain._g9_trace_marker
    monkeypatch.setattr(Brain, "_g9_trace_marker", lambda self, value, mode: value)
    _, _, actor = _bind(brain)
    monkeypatch.setattr(Brain, "_g9_trace_marker", real)
    assert "trace" not in actor.factory and actor.stale_trace_learner()
    return actor


def test_every_live_bind_carries_the_marker():
    with _private_brain() as (brain, _):
        _, factory, actor = _bind(brain)
        assert "trace" not in factory and actor.factory["trace"] == "per_event"
        assert not actor.stale_trace_learner()


def test_r_marker_row_is_journaled_before_the_first_teach_and_replays(monkeypatch):
    with _private_brain() as (brain, _):
        actor = _unmarked_bind(monkeypatch, brain)
        before = actor.state_dict()
        rows = _posed_rows(monkeypatch, brain)
        brain.learn_part_d_episode("ii.xor", _episode(), **_masks(actor))
        assert [r["op"] for r in rows] == ["trace", "teach"]
        live = brain._g9_actors["ii.xor"]
        assert live.factory["trace"] == "per_event" and not live.port.eligibility.items
        copy_ = posed_problem.PosedActor.restore(
            before, brain._g9_birth_records(), brain._reservoir_of
        )
        for i, value in enumerate(rows):
            copy_._effect(value, event_id=f"replay-{i}")
        from trace_compare import leaf_diff

        a = json.loads(json.dumps(copy_.state_dict(), sort_keys=True, default=repr))
        b = json.loads(json.dumps(live.state_dict(), sort_keys=True, default=repr))
        # only the event ids differ (replay ids stand in for the journal's)
        assert [d for d in leaf_diff(a, b) if not str(d[1]).startswith("replay-")] == []


def test_g9_return_trace_prefix_refuses_history_on_teach_and_on_restore(monkeypatch):
    with _private_brain() as (brain, _):
        actor = _unmarked_bind(monkeypatch, brain)
        real = posed_problem.PosedActor.stale_trace_learner
        monkeypatch.setattr(posed_problem.PosedActor, "stale_trace_learner", lambda self: False)
        brain.learn_part_d_episode("ii.xor", _episode(), **_masks(actor))  # a pre-fix teach
        monkeypatch.setattr(posed_problem.PosedActor, "stale_trace_learner", real)
        actor = brain._g9_actors["ii.xor"]
        assert actor.teaches == 1 and "trace" not in actor.factory
        with pytest.raises(PosedRefused, match="G9_RETURN_TRACE_PREFIX"):
            brain.learn_part_d_episode("ii.xor", _episode(), **_masks(actor))
        with pytest.raises(PosedRefused, match="G9_RETURN_TRACE_PREFIX"):
            posed_problem.PosedActor.restore(
                actor.state_dict(), brain._g9_birth_records(), brain._reservoir_of
            )
        with pytest.raises(PosedRefused, match="trace row"):
            actor.validate_effect({"op": "trace", "problem_id": "ii.xor", "trace": "per_event"})


def test_a_marker_field_and_row_are_typed():
    with pytest.raises(PosedRefused):
        posed_source({"op": "trace", "problem_id": "p", "trace": "decay"})
    with pytest.raises(PosedRefused):
        posed_source({"op": "trace", "problem_id": "p", "trace": "per_event", "x": 1})


def _older_posed(sha="d78f568d"):
    import importlib.util
    import pathlib
    import sys
    import tempfile

    src = subprocess.run(
        ["git", "-C", str(ROOT), "show", f"{sha}:src/snn_data_lake/readout/posed_problem.py"],
        capture_output=True,
        text=True,
        check=True,
    ).stdout
    path = pathlib.Path(tempfile.mkdtemp()) / "_posed_before_trace.py"
    path.write_text(src)
    spec = importlib.util.spec_from_file_location("_posed_before_trace", path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules["_posed_before_trace"] = mod
    spec.loader.exec_module(mod)
    return mod


def test_r_trace_door_an_older_build_refuses_the_marker_field_and_the_marker_row():
    old = _older_posed()
    with _private_brain() as (brain, _):
        _, _, actor = _bind(brain)
        with pytest.raises(old.PosedRefused, match="factory fields"):
            old.posed_source({"op": "bind", "problem_id": "ii.xor", "factory": actor.factory})
        bare = {k: v for k, v in actor.factory.items() if k != "trace"}
        old.posed_source({"op": "bind", "problem_id": "ii.xor", "factory": bare})
    with pytest.raises(old.PosedRefused, match="unknown typed posed operation"):
        old.posed_source({"op": "trace", "problem_id": "ii.xor", "trace": "per_event"})
