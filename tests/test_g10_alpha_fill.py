"""G10 alpha route owed line (a): the door fills a composite's parts ON DEMAND from their cold held
reads (DESIGN specs/022-unified-brain-arc/evidence/g10-composition-alpha-route-DESIGN-1206.md
sections 13 + 13a, A+B 22:36Z union; intents committed at c75e7b50 before these reds ran).
Fixtures only; no live path (the "live home" below is PLANTED on the shared guard)."""

import inspect
import json

import pytest
from test_g9_posed_actor import _episode
from test_g10_alpha_route import (
    PARTS,
    Q,
    _captured_sources,
    _masks,
    _older_posed,
    _part_events,
    _part_plant,
    _q_factory,
    _read_episode,
    _three,
)
from test_r2_replay_hydration import _close_for_restart, _private_brain

from snn_data_lake.readout import posed_problem
from snn_data_lake.readout.posed_problem import PosedRefused


def _turns():
    return [[t.text, t.role, None] for t in _episode()]


def _pt():
    """part_turns for the API: one label-free episode per part."""
    return [_read_episode(), _read_episode()]


def _live_home(monkeypatch, brain):
    """PLANTED: this brain answers "on the live home". The guard reading itself is pinned
    separately (test_the_live_home_reading_uses_the_shared_guard_fail_closed): planting the shared
    guard for a whole teach would also refuse the throwaway home's own writes."""
    monkeypatch.setattr(brain, "_g9_on_live_home", lambda: True)


def _teach_q(brain, q, **kw):
    return brain.learn_part_d_episode(Q, _episode(), **kw, **_masks(q))


def test_r_fill_held_delivered_answers_are_each_parts_cold_held_answer(monkeypatch):
    """R-FILL-HELD: planted part held answers ARM / EXPLORE reach `delivered`; the row records
    `part_reads` provenance (part, episode sha, part held digest) and `part_solved`."""
    import hashlib

    with _private_brain() as (brain, _):
        a, b, q = _three(brain)
        a.read_held = lambda turns, **kw: "ARM"
        b.read_held = lambda turns, **kw: "EXPLORE"
        rows = _captured_sources(monkeypatch, brain)
        _teach_q(brain, q, part_turns=_pt())
        row = json.loads(rows[-1])
        assert row["delivered"] == [["ii.xor:ARM", 2], ["ii.twin:EXPLORE", 2]]
        sha = hashlib.sha256(json.dumps(_turns()).encode()).hexdigest()[:16]
        assert row["part_reads"] == [
            ["ii.xor", sha, a.held_digest()[:16]],
            ["ii.twin", sha, b.held_digest()[:16]],
        ]
        assert row["part_solved"] == [False, False] and "part_events" not in row


def test_r_fill_cold_the_parts_are_left_as_found_and_write_nothing():
    """R-FILL-COLD: real cold part reads; each part's held digest and carrier are byte-equal
    before and after; the only posed row is Q's; the only new answer entry is Q's event."""
    with _private_brain() as (brain, _):
        a, b, q = _three(brain)
        before = [(p.held_digest(), json.dumps(p.state_dict(), sort_keys=True)) for p in (a, b)]
        answers = dict(brain.__dict__.get("_g9_answers", {}))
        rows = []
        real = brain._append_learner_event

        def capture(kind, payload):
            if kind == "posed_problem":
                rows.append(json.loads(payload["source"]))
            return real(kind, payload)

        brain._append_learner_event = capture
        _teach_q(brain, q, part_turns=_pt())
        del brain._append_learner_event
        after = [(p.held_digest(), json.dumps(p.state_dict(), sort_keys=True)) for p in (a, b)]
        assert after == before
        assert [r["problem_id"] for r in rows] == [Q]
        new = {k: v for k, v in brain._g9_answers.items() if k not in answers}
        assert list(new.values()) == [(Q, new[q.last_event_id][1])]


def test_r_fill_restart_on_demand_works_where_the_event_form_is_refused():
    """R-FILL-RESTART: a part event taught before a restart is unknown after it (the event form is
    refused), while the on-demand form fills from the restarted parts' held reads."""
    from snn_data_lake.engine.brain import make_brain

    with _private_brain() as (brain, _):
        a, b, q = _three(brain)
        (ea, _), (eb, _) = _part_events(brain, a, b)
        assert brain._flush_interaction_learner()
        _close_for_restart(brain)
        again = make_brain(seed=0, persist=True)
        try:
            assert again._r2_fault is None and Q in again._g9_actors
            q2 = again._g9_actors[Q]
            with pytest.raises(PosedRefused, match="COMPOSITE_PART_MISSING"):
                again.learn_part_d_episode(Q, _episode(), part_events=[ea, eb], **_masks(q2))
            assert again.learn_part_d_episode(Q, _episode(), part_turns=_pt(), **_masks(q2))
        finally:
            again.close()


def test_r_fill_replay_applies_the_recorded_fill_and_never_re_reads_the_parts(monkeypatch):
    """R-FILL-REPLAY (P4b): replay never reads a part; a restored copy re-applying Q's RECORDED
    on-demand row reads identically after the part's held answer is planted to differ."""
    from snn_data_lake.engine.brain import Brain

    src = inspect.getsource(Brain._g9_replay_event)
    assert "_g9_composite_fill" not in src and "read_held" not in src
    with _private_brain() as (brain, _):
        a, b, q = _three(brain, w_target=0.8)
        before = q.state_dict()
        rows = _captured_sources(monkeypatch, brain)
        live = brain.read_part_d_episode(Q, _read_episode(), part_turns=_pt(), **_masks(q))
        value = json.loads(rows[-1])
        other = next(x for x in q.reader.labels if f"ii.xor:{x}" != value["delivered"][0][0])
        a.read_held = lambda turns, **kw: other  # planted: the part would now answer otherwise
        copy_ = posed_problem.PosedActor.restore(
            before, brain._g9_birth_records(), brain._reservoir_of
        )
        assert copy_._effect(value, event_id="replay-check") == live
        assert value["delivered"][0][0] != f"ii.xor:{other}"


@pytest.mark.parametrize(
    "bad, reason",
    [
        ("label", "COMPOSITE_PART_TURNS"),
        ("count", "COMPOSITE_PART_TURNS"),
        ("both", "exactly one"),
        ("filled", "the door fills"),
    ],
)
def test_r_fill_refused_labels_count_both_forms_and_caller_fill(bad, reason):
    """R-FILL-REFUSED: a labelled part episode, a wrong episode count, both forms at once, and a
    caller-supplied fill are refused by name."""
    with _private_brain() as (brain, _):
        a, b, q = _three(brain)
        value = {
            "op": "teach",
            "problem_id": Q,
            "turns": [[t.text, t.role, t.label] for t in _episode()],
            "shifted_label": None,
            **_masks(q),
            "part_turns": [_turns(), _turns()],
        }
        if bad == "label":
            value["part_turns"][0] = [[t.text, t.role, t.label] for t in _episode()]
        elif bad == "count":
            value["part_turns"] = [_turns()]
        elif bad == "both":
            value["part_events"] = ["x", "y"]
        else:
            value["part_solved"] = [True, True]
        with pytest.raises(PosedRefused, match=reason):
            brain._g9_composite_fill(value, "live")


def test_r_fill_refused_a_composite_part_one_level_only():
    """R-FILL-REFUSED (scale line): a composite whose part is itself composite is refused at the
    fill (COMPOSITE_PART_COMPOSITE), whether or not the bind admitted it."""
    with _private_brain() as (brain, _):
        a, b, q = _three(brain)
        a.factory = {**a.factory, "composite": {"parts": ["x", "y"], "offsets": [2, 2]}}  # planted
        value = {
            "op": "read",
            "read_v": 2,
            "problem_id": Q,
            "turns": _turns(),
            "shifted_label": None,
            **_masks(q),
            "part_turns": [_turns(), _turns()],
        }
        with pytest.raises(PosedRefused, match="COMPOSITE_PART_COMPOSITE"):
            brain._g9_composite_fill(value, "live")


def test_r_fill_equals_compose_the_on_demand_read_is_the_composed_held_read():
    """R-FILL-EQUALS-COMPOSE: on the same state, the on-demand judged composite read answers what
    compose_held_read answers (unsolved fixture; the delivery path is the same either way)."""
    with _private_brain() as (brain, _):
        a, b, q = _three(brain, w_target=0.8)
        held = brain.compose_held_read(Q, [_turns(), _turns()], _turns())
        live = brain.read_part_d_episode(Q, _read_episode(), part_turns=_pt(), **_masks(q))
        assert live == held


def test_r_event_form_live_refused_on_the_live_home_accepted_elsewhere(monkeypatch):
    """R-EVENT-FORM-LIVE: the event-id form is for dev drivers only."""
    with _private_brain() as (brain, _):
        a, b, q = _three(brain)
        (ea, _), (eb, _) = _part_events(brain, a, b)
        assert brain.read_part_d_episode(Q, _read_episode(), part_events=[ea, eb], **_masks(q))
        _live_home(monkeypatch, brain)
        with pytest.raises(PosedRefused, match="COMPOSITE_EVENT_FORM_DEV_ONLY"):
            brain.read_part_d_episode(Q, _read_episode(), part_events=[ea, eb], **_masks(q))


def test_r_part_unsolved_live_refused_on_the_live_home_recorded_elsewhere(monkeypatch):
    """R-PART-UNSOLVED-LIVE: off the live home an unsolved part may feed a composite teach and the
    row records it; on the planted live home it is refused until every part is solved."""
    with _private_brain() as (brain, _):
        a, b, q = _three(brain)
        rows = _captured_sources(monkeypatch, brain)
        _teach_q(brain, q, part_turns=_pt())
        assert json.loads(rows[-1])["part_solved"] == [False, False]
        _live_home(monkeypatch, brain)
        with pytest.raises(PosedRefused, match=r"PART_UNSOLVED: \['ii.xor', 'ii.twin'\]"):
            _teach_q(brain, q, part_turns=_pt())
        for part in (a, b):
            part.read_held = _part_plant(part)
            brain._g9_apply_source({"op": "solved", "problem_id": part.factory["problem_id"]})
        _teach_q(brain, q, part_turns=_pt())
        assert json.loads(rows[-1])["part_solved"] == [True, True]


def test_r_part_solved_from_state_never_from_a_label(monkeypatch):
    """R-PART-SOLVED-FROM-STATE: a part whose held answer equals its expected label but which is
    unsolved records False; static: the fill reads `reader.solved` and no label field."""
    from snn_data_lake.engine.brain import Brain

    src = inspect.getsource(Brain._g9_composite_fill).split('"""', 2)[-1]
    assert "reader.solved is not None" in src
    assert not any(w in src for w in ('"turns"', "shifted_label", ".label", "[2]"))
    with _private_brain() as (brain, _):
        a, b, q = _three(brain)
        right = _episode()[-1].label
        a.read_held = b.read_held = lambda turns, **kw: right
        rows = _captured_sources(monkeypatch, brain)
        _teach_q(brain, q, part_turns=_pt())
        row = json.loads(rows[-1])
        assert row["delivered"][0][0] == f"ii.xor:{right}" and row["part_solved"] == [False, False]


def test_r_held_never_id_a_held_value_in_the_event_form_is_refused_by_name():
    """R-HELD-NEVER-ID: a `held:` value at the door is refused even when a planted answer-book
    entry would resolve it; static: the refusal comes before the id lookup."""
    from snn_data_lake.engine.brain import Brain

    src = inspect.getsource(Brain._g9_composite_fill)
    assert src.index("COMPOSITE_HELD_IN_EVENT_FORM") < src.index("answers.get")
    with _private_brain() as (brain, _):
        a, b, q = _three(brain)
        (ea, _), (eb, _) = _part_events(brain, a, b)
        brain._g9_answers["held:ii.xor"] = ("ii.xor", "GOAL")  # planted
        with pytest.raises(PosedRefused, match="COMPOSITE_HELD_IN_EVENT_FORM"):
            brain.read_part_d_episode(
                Q, _read_episode(), part_events=["held:ii.xor", eb], **_masks(q)
            )


@pytest.mark.parametrize("field", ["part_reads", "part_solved"])
def test_r_old_build_refuses_the_new_fields_by_exact_field_set(field):
    """R-OLD-BUILD-REFUSES: the build before owed line (a) (5786bdc9) refuses a row carrying
    `part_reads` and a row carrying `part_solved` ("pose fields"), never accepting them silently."""
    old = _older_posed("5786bdc9")
    value = {
        "op": "teach",
        "problem_id": Q,
        "turns": [[t.text, t.role, t.label] for t in _episode()],
        "shifted_label": None,
        "neuron_mask": [True],
        "return_mask": [True],
        "return_neutered": False,
        "delivered": [["ii.xor:GOAL", 2], ["ii.twin:GOAL", 2]],
    }
    if field == "part_reads":
        value["part_reads"] = [["ii.xor", "a" * 16, "b" * 16], ["ii.twin", "a" * 16, "b" * 16]]
        value["part_solved"] = [True, True]
    else:
        value["part_events"] = ["x", "y"]
        value["part_solved"] = [True, True]
    with pytest.raises(old.PosedRefused, match="pose fields"):
        old.posed_source(value)
    assert posed_problem.posed_source(value)  # the current build accepts both forms


def test_the_live_home_reading_uses_the_shared_guard_fail_closed(monkeypatch):
    """`_g9_on_live_home`: False on a throwaway home and on a non-persisting brain; True when the
    shared guard refuses (planted only around the reading itself) or raises at all (fail-closed)."""
    from snn_data_lake.substrate import home

    with _private_brain() as (brain, _):
        assert brain._g9_on_live_home() is False
        for exc in (home.LiveHomeRefused("planted live"), OSError("planted unreadable")):

            def refuse(path, live_home=None, exc=exc):
                raise exc

            with monkeypatch.context() as m:
                m.setattr(home, "assert_not_live_home", refuse)
                assert brain._g9_on_live_home() is True
                m.setattr(brain, "_persist", False)
                assert brain._g9_on_live_home() is False


def test_q_factory_is_shared_with_the_route_reds():
    """The fixture is the route reds' own (no second Q factory)."""
    assert _q_factory.__module__ == "test_g10_alpha_route" and PARTS == ["ii.xor", "ii.twin"]


def test_the_live_home_flag_agrees_with_the_shared_guard_on_both_homes(monkeypatch):
    """Fold (B, 22:51Z): the flag is DERIVED from the shared guard. On the throwaway home both say
    "not live"; with the throwaway planted AS the live home (only around the reading), the guard
    refuses it and the flag says live."""
    from snn_data_lake.substrate import home

    def guard_live(path):
        try:
            home.assert_not_live_home(path)
        except home.LiveHomeRefused:
            return True
        return False

    with _private_brain() as (brain, private):
        assert brain._g9_on_live_home() is guard_live(str(private)) is False
        with monkeypatch.context() as m:
            m.setattr(home, "_default_live_home", lambda: str(private))
            assert brain._g9_on_live_home() is guard_live(str(private)) is True
        assert brain._g9_on_live_home() is False


def test_r_fill_os_restart_a_fresh_process_reproduces_delivered_and_part_reads(monkeypatch):
    """Fold (A+B, 22:51Z): an on-demand composite teach and read are journaled; a FRESH process
    boots from the journal and holds Q byte-equal, and its journal scan reads the same
    `delivered` and `part_reads` byte for byte (replay applies the record; it never re-reads)."""
    import hashlib
    import os
    import subprocess
    import sys
    import time

    with _private_brain() as (brain, private):
        a, b, q = _three(brain, w_target=0.8)
        rows = _captured_sources(monkeypatch, brain)
        _teach_q(brain, q, part_turns=_pt())
        brain.read_part_d_episode(Q, _read_episode(), part_turns=_pt(), **_masks(q))
        want_rows = [
            json.dumps([v["delivered"], v["part_reads"]], sort_keys=True)
            for v in map(json.loads, rows)
            if v["problem_id"] == Q
        ]
        want_q = hashlib.sha256(
            json.dumps(q.state_dict(), sort_keys=True, default=repr).encode()
        ).hexdigest()
        assert len(want_rows) == 2 and brain._flush_interaction_learner()
        _close_for_restart(brain)
        child = r"""
import gc, hashlib, json, sys
from snn_data_lake.engine.brain import make_brain
from snn_data_lake.substrate.learner_events import KIND_SPECS, scan_learner_events
b = make_brain(seed=0, persist=True)
try:
    q = b._g9_actors["c1d"]
    ev = scan_learner_events(tuple(KIND_SPECS), strict=True, return_receipt=True)[0]
    rows = [json.loads(e["source"]) for e in ev if e["kind"] == "posed_problem"]
    out = {
        "fault": b._r2_fault,
        "q": hashlib.sha256(
            json.dumps(q.state_dict(), sort_keys=True, default=repr).encode()
        ).hexdigest(),
        "rows": [json.dumps([v["delivered"], v["part_reads"]], sort_keys=True)
                 for v in rows if v["problem_id"] == "c1d" and "part_reads" in v],
    }
    print("FILL RESTART " + json.dumps(out, sort_keys=True), flush=True)
finally:
    b.close(); del b; gc.collect()
"""
        remaining = (int(os.environ["SNDL_R2_CHILD_DEADLINE_NS"]) - time.time_ns()) / 1e9
        assert remaining > 0
        res = subprocess.run(
            [sys.executable, "-B", "-X", "gil=0", "-X", "utf8", "-c", child],
            capture_output=True,
            timeout=remaining,
            env={**os.environ, "NORD_HOME": str(private)},
        )
        assert res.returncode == 0, res.stderr.decode()[-2000:]
        line = next(x for x in res.stdout.decode().splitlines() if x.startswith("FILL RESTART "))
        got = json.loads(line[len("FILL RESTART ") :])
        assert got["fault"] is None
        assert got["rows"] == want_rows
        assert got["q"] == want_q
