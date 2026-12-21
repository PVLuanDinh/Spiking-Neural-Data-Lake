"""POSED COLD TEACH (teach as certified) row (DESIGN specs/022-unified-brain-arc/evidence/
posed-cold-teach-DESIGN-1207.md r0 + sec 10 r1; A+B chose (b) 19:32Z and confirmed r0 for
build 19:35Z, relayed): under the bind marker `teach_key: "cold_v1"`, a teach event
(`teach_v: 2`) runs a COLD pass (the read_v 2 context) for every learned term that enters the
cold held read, then a WARM pass that only advances the episode. Reds written before the code
(own commit). Fixtures only; no live path, no claim.

Fixture disclosure: the plain fixture is `_bind(n=3, feed=0.5)` (a sign-unbalanced, non-zero
feed: the default zero feed hides the grown drive from the reader, so warm and cold codes could
not differ). The composite fixture plants one pending arrival on a keyed row before the teach,
because Q's own answer sources carry no row, so Q would otherwise have no warm carry."""

import ast
import inspect
import json

import pytest
from test_g9_posed_actor import _bind, _episode
from test_g10_alpha_route import PARTS, Q, _q_factory
from test_r2_replay_hydration import _private_brain

from snn_data_lake.readout import inseparable_problem as ip
from snn_data_lake.readout import posed_problem
from snn_data_lake.readout.posed_problem import PosedRefused, posed_source, teach_cap_for

RULE = "label_margin_v1"
COLD = "cold_v1"


def _items(pid):
    from snn_data_lake.readout.taught_problems import PROBLEMS

    return [tuple(ep) for ep in next(iter(PROBLEMS[pid].teach_epochs(0, 1)))]


def _rule_extra(f, *, teach_key=COLD, rule=RULE):
    from test_posed_reader_rule import D1

    extra = {
        "reader_teach": rule,
        "m_r": D1,
        "teach_cap": teach_cap_for(f["problem_id"], f["seed"]),
    }
    if teach_key is not None:
        extra["teach_key"] = teach_key
    return extra


def _bind_cold(brain, *, problem_id="ii.xor", teach_key=COLD, rule=RULE, first=0, **kw):
    """`_bind` with the rule marker and (by default) the cold teach key added to its factory."""
    real = brain.bind_part_d_reader

    def marked(f):
        return real({**f, **_rule_extra(f, teach_key=teach_key, rule=rule)})

    brain.bind_part_d_reader = marked
    try:
        _, f, a = _bind(
            brain, problem_id=problem_id, origin="constructed", arm="RSTDP_D", first=first, **kw
        )
    finally:
        del brain.bind_part_d_reader
    return f, brain._g9_actors[problem_id]


def _masks(a):
    return {
        "neuron_mask": [True] * len(a.reader.learner.neurons),
        "return_mask": [True] * len(a.port.rows),
        "return_neutered": False,
    }


def _capture(a):
    """The key seam: one record per `_pose` on this learner (pass, code, ranks, afferents)."""
    rows = []
    a.reader.learner.__dict__["_g9_key_capture"] = rows
    return rows


def _uncapture(a):
    a.reader.learner.__dict__.pop("_g9_key_capture", None)


def _held_code(a, ep, **kw):
    rows = _capture(a)
    try:
        a.read_held([[t.text, t.role, None] for t in ep], **kw)
    finally:
        _uncapture(a)
    (row,) = rows
    return row["code"]


def _teach_codes(brain, pid, items):
    """Teach `items` once each through the door; returns per item the captured rows of its event."""
    out = []
    for ep in items:
        a = brain._g9_actors[pid]
        rows = _capture(a)
        try:
            brain.learn_part_d_episode(pid, ep, **_masks(a))
        finally:
            _uncapture(brain._g9_actors[pid])
        out.append(rows)
    return out


def _warm(brain, pid, items):
    for ep in items:
        a = brain._g9_actors[pid]
        brain.learn_part_d_episode(pid, ep, **_masks(a))


# ---- R1: teach key == held key, plain, every item, on a warm port ----
@pytest.mark.parametrize("pid", ["ii.xor", "i.S1C0"])
def test_r1_the_cold_pass_teach_key_is_byte_equal_to_the_held_read_key_for_every_item(pid):
    with _private_brain() as (brain, _):
        _, a = _bind_cold(brain, problem_id=pid, n=3, feed=0.5)
        items = _items(pid)
        _warm(brain, pid, items)  # carried arrivals exist from here on
        a = brain._g9_actors[pid]
        assert a.port.pending, "the fixture must be warm"
        taught = _teach_codes(brain, pid, items)
        a = brain._g9_actors[pid]
        warm_differs = 0
        for ep, rows in zip(items, taught, strict=True):
            passes = [r["pass"] for r in rows]
            assert passes == ["warm", "cold"], passes  # fix (a): warm first
            held = _held_code(brain._g9_actors[pid], ep)
            assert rows[1]["code"] == held  # byte-equal (tuples of ints)
            warm_differs += rows[0]["code"] != rows[1]["code"]
        assert warm_differs >= 1, "teeth inside the run: the warm pass must see the carry"


# ---- R2: the same, composite (L3-style AND, parts' cold answers delivered) ----
def _q_cold_factory(brain, **kw):
    from snn_data_lake.readout.posed_problem import READER_TEACH

    f = _q_factory(brain, w_target=0.8, **kw)
    f["w_feed"] = [
        [0.5] for _ in range(256)
    ]  # disclosed: a non-zero feed so Q's unit reaches the code
    return {**f, "reader_teach": READER_TEACH, "teach_key": COLD}


def _three_cold(brain):
    _bind_cold(brain, problem_id=PARTS[0], first=0)
    _bind_cold(brain, problem_id=PARTS[1], first=10)
    brain.bind_part_d_reader(_q_cold_factory(brain))
    assert brain._r2_fault is None
    return brain._g9_actors[Q]


def _goal_parts(brain):
    for pid in PARTS:  # planted: both parts' cold held answers are GOAL (the unit fires)
        brain._g9_actors[pid].read_held = lambda turns, **kw: "GOAL"


def _teach_q(brain):
    from test_g10_alpha_route import _read_episode
    from test_g10_unit_answer_path import _goal_turns

    q = brain._g9_actors[Q]
    return brain.learn_part_d_episode(
        Q, _goal_turns(), part_turns=[_read_episode()] * 2, **_masks(q)
    )


def _plant_pending(q):
    k = next(i for i, r in enumerate(q.port.rows) if r["source"].endswith(":GOAL"))
    q.port.pending.append((k, q.clock + 2.0))


def test_r2_composite_cold_pass_teach_key_equals_the_held_read_with_cold_part_answers():
    with _private_brain() as (brain, _):
        q = _three_cold(brain)
        _goal_parts(brain)
        _plant_pending(q)
        rows = _capture(q)
        try:
            _teach_q(brain)
        finally:
            _uncapture(brain._g9_actors[Q])
        q = brain._g9_actors[Q]
        assert [r["pass"] for r in rows] == ["warm", "cold"]  # fix (a): warm first
        held = _held_code(q, _episode(), parts=["GOAL", "GOAL"])
        assert rows[1]["code"] == held
        assert rows[0]["afferents"] != rows[1]["afferents"], (
            "the planted carry must reach the warm pass"
        )


SPAN = 257.0  # one composite teach event's clock span on this fixture (asserted in r2b)


def test_r2b_composite_an_arrival_moves_the_warm_code_and_the_cold_key_still_equals_held():
    """Owed (design posed-cold-teach sec 12.3, A+B): r2 with teeth of its own. Parts' cold held
    answers planted GREET GREET (Q's AND unit does not fire on what is delivered); pending GOAL
    arrivals planted on Q's port, one due in the warm pass and one due in the cold pass. The first
    MOVES the warm pass's code (teeth: warm != held); the cold pass's code equals the held read with
    the parts' answers (the compose fill). Mutants (manual, recorded in the design sec 14): the cold
    pass's pending clear removed, and the door's delivered fill not taken from the parts' held
    reads, each fail this red on its own; r2 passes under both."""
    with _private_brain() as (brain, _):
        q = _three_cold(brain)
        for pid in PARTS:  # planted: both parts' cold held answers are GREET
            brain._g9_actors[pid].read_held = lambda turns, **kw: "GREET"
        # two planted GOAL arrivals: one due inside the warm pass (it moves the warm code), one due
        # just after the warm pass's span, i.e. inside the cold pass, which only the clears stop
        # (dev probe 2026-12-10: an arrival due in the warm span is stale by the cold pass)
        k = next(i for i, r in enumerate(q.port.rows) if r["source"].endswith(":GOAL"))
        c0 = q.clock
        q.port.pending.extend([(k, c0 + 2.0), (k, c0 + SPAN + 2.0)])
        rows = _capture(q)
        try:
            _teach_q(brain)
        finally:
            _uncapture(brain._g9_actors[Q])
        q = brain._g9_actors[Q]
        assert q.clock - c0 == SPAN, "the event span this fixture's timing rests on"
        assert [r["pass"] for r in rows] == ["warm", "cold"]
        held = _held_code(q, _episode(), parts=["GREET", "GREET"])
        assert rows[0]["code"] != held, "teeth: the planted arrival must move the warm code"
        assert rows[1]["code"] == held


def test_r2c_composite_only_the_fill_makes_the_unit_fire_and_the_cold_key_follows_it():
    """B 12-10 (sec 14): the literal 12.3 mutant. Parts' cold held answers planted GOAL GOAL, no
    pending arrival, so only the door's fill (the parts' held reads delivered to Q) makes Q's unit
    fire. The cold pass's code equals the held read with the parts' answers, and that code differs
    from the held read with GREET GREET delivered (the fill's content is what moves it). Mutants
    (manual, sec 14.1): a well-formed fill not from the parts' reads ("GREET") fails this red; the
    literal removal is refused by the composite pose validator."""
    with _private_brain() as (brain, _):
        q = _three_cold(brain)
        _goal_parts(brain)
        assert not q.port.pending
        rows = _capture(q)
        try:
            _teach_q(brain)
        finally:
            _uncapture(brain._g9_actors[Q])
        q = brain._g9_actors[Q]
        assert [r["pass"] for r in rows] == ["warm", "cold"]
        held = _held_code(q, _episode(), parts=["GOAL", "GOAL"])
        assert rows[1]["code"] == held
        # a held read with no parts is refused ("needs the parts' answers"), so the teeth compare a
        # fill that does not fire the unit (disclosed edit after the intents commit)
        quiet = _held_code(q, _episode(), parts=["GREET", "GREET"])
        assert quiet != held, "teeth: the delivered answers must move the code"


# ---- R3: teeth, the same plain fixture without the marker ----
def test_r3_teeth_without_the_marker_a_teach_key_differs_from_its_held_key():
    with _private_brain() as (brain, _):
        _, a = _bind_cold(brain, teach_key=None, n=3, feed=0.5)
        items = _items("ii.xor")
        _warm(brain, "ii.xor", items)
        taught = _teach_codes(brain, "ii.xor", items)
        differ = 0
        for ep, rows in zip(items, taught, strict=True):
            (row,) = rows
            assert row["pass"] is None
            differ += row["code"] != _held_code(brain._g9_actors["ii.xor"], ep)
        assert differ >= 1


# ---- R4: without the marker a teach is byte-identical (no teach_v, one pass, same state) ----
def test_r4_dormant_without_the_marker_teach_rows_carry_no_teach_v_and_state_matches_effect():
    with _private_brain() as (brain, _):
        _, a = _bind_cold(brain, teach_key=None, n=3, feed=0.5)
        seen = []
        real = brain._g9_apply_source

        def spy(value, **kw):
            seen.append(value)
            return real(value, **kw)

        brain._g9_apply_source = spy
        try:
            _warm(brain, "ii.xor", _items("ii.xor"))
        finally:
            del brain._g9_apply_source
        assert seen and all("teach_v" not in v for v in seen)
        # the router sends an unmarked teach to `_effect` unchanged: same answer, same state
        a = brain._g9_actors["ii.xor"]
        ep = _items("ii.xor")[0]
        value = {
            "op": "teach",
            "problem_id": "ii.xor",
            "turns": [[t.text, t.role, t.label] for t in ep],
            "shifted_label": None,
            **_masks(a),
        }
        snap = a.snapshot()
        x = a.effect(value, event_id="r4 routed")
        s1 = json.dumps(a.state_dict(), sort_keys=True, default=repr)
        a.rollback(snap)
        y = a._effect(value, event_id="r4 routed")
        s2 = json.dumps(a.state_dict(), sort_keys=True, default=repr)
        a.rollback(snap)  # off-journal events: the actor ends where its journal is
        assert x == y and s1 == s2


# ---- R5: out term on the cold key (composite out_v1) ----
def test_r5_the_out_deposit_reads_the_held_reads_ranks_and_afferents():
    from snn_data_lake.readout.posed_problem import COMPOSITE_ANSWER

    with _private_brain() as (brain, _):
        _bind_cold(brain, problem_id=PARTS[0], first=0)
        _bind_cold(brain, problem_id=PARTS[1], first=10)
        f = _q_cold_factory(brain)
        brain.bind_part_d_reader({**f, "answer": COMPOSITE_ANSWER, "m_out": 0.05, "out_rule": "1a"})
        q = brain._g9_actors[Q]
        _goal_parts(brain)
        _plant_pending(q)
        got, real = [], posed_problem.PosedActor._out_deposit

        def spy(self, answer, label, ranks, tau, afferents):
            if self._teach_pass != "warm":  # the warm pass returns before depositing (r7)
                got.append((tuple(ranks), json.dumps(afferents, sort_keys=True)))
            return real(self, answer, label, ranks, tau, afferents)

        posed_problem.PosedActor._out_deposit = spy
        try:
            _teach_q(brain)
        finally:
            posed_problem.PosedActor._out_deposit = real
        q = brain._g9_actors[Q]
        rows = _capture(q)
        try:
            q.read_held([[t.text, t.role, None] for t in _episode()], parts=["GOAL", "GOAL"])
        finally:
            _uncapture(q)
        (held,) = rows
        assert got == [(tuple(held["ranks"]), json.dumps(held["afferents"], sort_keys=True))]


# ---- R6: keyed rows learn on cold pre/latencies; non-delivered rows take no step ----
def test_r6_keyed_rows_learn_in_the_cold_pass_only_and_other_rows_are_unchanged():
    with _private_brain() as (brain, _):
        q = _three_cold(brain)
        _goal_parts(brain)
        _plant_pending(q)
        keyed = {i for i, r in enumerate(q.port.rows) if r["source"].endswith(":GOAL")}
        before = list(q.port.weights)
        calls, real = [], type(q.port).apply

        def spy(self, **kw):
            calls.append(
                {
                    "eligible": kw["eligible"],
                    "pending": list(self.pending),
                    "latencies": dict(kw["target_latencies"]),
                }
            )
            return real(self, **kw)

        type(q.port).apply = spy
        try:
            _teach_q(brain)
        finally:
            type(q.port).apply = real
        q = brain._g9_actors[Q]
        assert len(calls) == 2  # warm, then cold (fix (a))
        assert calls[0]["pending"] != []  # the warm pass sees the planted carry
        assert calls[1]["pending"] == []  # the cold pass sees no carried arrival
        after = list(q.port.weights)
        for k, (w0, w1) in enumerate(zip(before, after, strict=True)):
            if k not in keyed:
                assert w0 == w1, f"row {k} (not delivered) moved"


# ---- R7: the episode advances exactly as the warm pass alone would (fix (a): warm first) ----
def _teach_value(a, ep, pid="ii.xor"):
    return {
        "op": "teach",
        "teach_v": 2,
        "problem_id": pid,
        "turns": [[t.text, t.role, t.label] for t in ep],
        "shifted_label": None,
        **_masks(a),
    }


def _learned(a):
    return (
        json.dumps(a.reader.learner.state_dict(), sort_keys=True, default=repr),
        None if a.port is None else list(a.port.weights),
        json.dumps([list(u.out) for u in a.units]),
        json.dumps(getattr(a, "out_stats", None), sort_keys=True, default=repr),
    )


def test_r7_the_episode_half_and_clock_after_a_cold_teach_equal_the_warm_pass_alone():
    with _private_brain() as (brain, _):
        _, a = _bind_cold(brain, n=3, feed=0.5)
        items = _items("ii.xor")
        _warm(brain, "ii.xor", items)
        a = brain._g9_actors["ii.xor"]
        value = _teach_value(a, items[0])
        snap = a.snapshot()
        teaches = a.teaches
        a.effect(value, event_id="r7 cold teach")
        got = (json.dumps(a.port.episode_state(), sort_keys=True), a.clock, a.last_event_id)
        assert a.teaches == teaches + 1
        a.rollback(snap)
        a._warm_pass_only(value, event_id="r7 cold teach")  # the warm pass alone
        after = (json.dumps(a.port.episode_state(), sort_keys=True), a.clock, a.last_event_id)
        a.rollback(snap)  # off-journal events: the actor ends where its journal is
        assert after == got


# ---- R13 (B MEDIUM, fix (a)): the recorded answer is the PRE-teach warm read ----
def test_r13_the_answer_a_cold_teach_returns_and_records_is_the_pre_teach_warm_read():
    with _private_brain() as (brain, _):
        _, a = _bind_cold(brain, n=3, feed=0.5)
        items = _items("ii.xor")
        _warm(brain, "ii.xor", items)
        for ep in items:
            a = brain._g9_actors["ii.xor"]
            snap = a.snapshot()
            plain = dict(_teach_value(a, ep))
            plain.pop("teach_v")
            a._teach_pass = "warm"  # today's warm event, learning off: the pre-teach warm answer
            try:
                expected = a._effect({**plain, "teach_v": 2}, event_id="r13 pre-teach read")
            finally:
                del a._teach_pass
            a.rollback(snap)
            answer = brain.learn_part_d_episode("ii.xor", ep, **_masks(a))
            assert answer == expected
            recorded = brain._g9_answers[brain._g9_actors["ii.xor"].last_event_id]
            assert recorded[-1] == answer


# ---- R14 (B, owed before signing): the warm pass alone leaves the learned half byte-equal ----
@pytest.mark.parametrize("kind", ["plain", "composite"])
def test_r14_the_warm_pass_alone_leaves_every_learned_term_byte_equal(kind, monkeypatch):
    from snn_data_lake.readout.posed_problem import COMPOSITE_ANSWER

    with _private_brain() as (brain, _):
        if kind == "plain":
            pid = "ii.xor"
            _, a = _bind_cold(brain, n=3, feed=0.5)
            _warm(brain, pid, _items(pid))
            a = brain._g9_actors[pid]
            value = _teach_value(a, _items(pid)[0])
        else:
            from test_g10_alpha_route import _read_episode
            from test_g10_unit_answer_path import _goal_turns

            pid = Q
            _bind_cold(brain, problem_id=PARTS[0], first=0)
            _bind_cold(brain, problem_id=PARTS[1], first=10)
            f = _q_cold_factory(brain)
            brain.bind_part_d_reader(
                {**f, "answer": COMPOSITE_ANSWER, "m_out": 0.05, "out_rule": "1a"}
            )
            _goal_parts(brain)
            seen = []
            real = brain._g9_apply_source

            def spy(v, **kw):
                seen.append(v)
                return real(v, **kw)

            brain._g9_apply_source = spy
            try:
                brain.learn_part_d_episode(
                    Q,
                    _goal_turns(),
                    part_turns=[_read_episode()] * 2,
                    **_masks(brain._g9_actors[Q]),
                )
            finally:
                del brain._g9_apply_source
            a = brain._g9_actors[Q]
            value = brain._g9_composite_fill(dict(seen[-1]), "live")
        snap = a.snapshot()
        before = _learned(a)
        a._warm_pass_only(value, event_id="r14 warm alone")
        assert _learned(a) == before
        a.rollback(snap)
        if (
            kind == "composite"
        ):  # teeth need a wrong pre-teach answer (1a deposits nothing if right)
            from test_g10_unit_answer_path import _answer

            _answer(monkeypatch, a, lambda: "GREET")
        a.effect(value, event_id="r14 whole event")  # teeth: the whole event does learn
        moved = _learned(a) != before
        a.rollback(snap)
        assert moved


# ---- R8: doors ----
def test_r8_teach_key_is_a_bind_field_with_one_value():
    with _private_brain() as (brain, _):
        f, a = _bind_cold(brain)
        assert a.factory["teach_key"] == COLD
    base = {"op": "bind", "problem_id": "ii.xor", "factory": {**f, "teach_key": "cold_v2"}}
    with pytest.raises(PosedRefused, match="teach_key"):
        posed_source(base)


def test_r15_a_cold_key_bind_outside_the_per_event_pairing_mode_is_refused():
    """A + B 12-10 (sec 14.1): the pre/post clears have no reachable effect on per_event posed
    actors, so cold_v1 binds only in that mode. A bind whose factory carries teach_key cold_v1 and
    no `trace` (the decay pairing mode of a pre-marker port actor; the live door adds the marker,
    trials and replays of a factory as written do not) is refused by name, TEACH_KEY_PER_EVENT; the
    same factory with trace per_event passes."""
    from snn_data_lake.readout.posed_problem import TRACE_PER_EVENT

    with _private_brain() as (brain, _):
        _, a = _bind_cold(brain)
        assert a.factory.get("trace") == TRACE_PER_EVENT and a.factory["teach_key"] == COLD
        # the actor's factory, as bound (`_bind`'s own factory lacks the marker the hook adds)
        bare = {k: v for k, v in a.factory.items() if k != "trace"}
    with pytest.raises(PosedRefused, match="TEACH_KEY_PER_EVENT"):
        posed_source({"op": "bind", "problem_id": "ii.xor", "factory": bare})
    posed_source(
        {"op": "bind", "problem_id": "ii.xor", "factory": {**bare, "trace": TRACE_PER_EVENT}}
    )


def test_r8_a_non_gated_reader_refuses_the_marker():
    with _private_brain() as (brain, _):
        real = brain.bind_part_d_reader

        def marked(f):
            return real({**f, "teach_key": COLD})

        brain.bind_part_d_reader = marked
        try:
            with pytest.raises(PosedRefused, match="TEACH_KEY_GATED"):
                _bind(brain, problem_id="ii.xor", origin="constructed", arm="RSTDP_D")
        finally:
            del brain.bind_part_d_reader


def test_r8_teach_v_without_the_marker_is_refused_and_a_marker_actor_gets_no_warm_teach():
    with _private_brain() as (brain, _):
        _, a = _bind_cold(brain, teach_key=None)
        ep = _items("ii.xor")[0]
        value = {
            "op": "teach",
            "teach_v": 2,
            "problem_id": "ii.xor",
            "turns": [[t.text, t.role, t.label] for t in ep],
            "shifted_label": None,
            **_masks(a),
        }
        with pytest.raises(PosedRefused, match="TEACH_V"):
            brain._g9_apply_source(value)
    with _private_brain() as (brain, _):
        _, a = _bind_cold(brain)
        warm = {k: v for k, v in value.items() if k != "teach_v"}
        with pytest.raises(PosedRefused, match="TEACH_V"):
            brain._g9_apply_source(warm)
        assert a.teaches == 0


def test_r8_teach_v_reaching_effect_directly_is_refused():
    with _private_brain() as (brain, _):
        _, a = _bind_cold(brain)
        ep = _items("ii.xor")[0]
        value = {
            "op": "teach",
            "teach_v": 2,
            "problem_id": "ii.xor",
            "turns": [[t.text, t.role, t.label] for t in ep],
            "shifted_label": None,
            **_masks(a),
        }
        with pytest.raises(PosedRefused, match="TEACH_V"):
            a._effect(value, event_id="r8 direct")


def test_r8_replay_routes_through_the_router_and_a_restart_holds_the_cold_taught_weights():
    from snn_data_lake.engine import brain as brain_mod

    src = inspect.getsource(brain_mod.Brain._g9_replay_event)
    assert "actor.effect(value" in src and "actor._effect(value" not in src
    assert "self.effect(value" in inspect.getsource(posed_problem.PosedActor.apply)


def test_r8_a_v1_teach_row_without_teach_v_still_validates():
    ep = _items("ii.xor")[0]
    value = {
        "op": "teach",
        "problem_id": "ii.xor",
        "turns": [[t.text, t.role, t.label] for t in ep],
        "shifted_label": None,
        "neuron_mask": [True] * 9,
        "return_mask": [True] * 18,
        "return_neutered": False,
    }
    assert posed_source(value)
    assert posed_source({**value, "teach_v": 2})
    with pytest.raises(PosedRefused):
        posed_source({**value, "teach_v": 1})


def test_r8_the_live_home_refuses_a_cold_teach_bind(monkeypatch):
    with _private_brain() as (brain, _):
        monkeypatch.setattr(type(brain), "_g9_on_live_home", lambda self: True)
        with pytest.raises(PosedRefused, match="COLD_TEACH_LIVE"):
            _bind_cold(brain)


def test_r8_a_cold_composite_over_a_warm_part_is_refused():
    with _private_brain() as (brain, _):
        _bind_cold(brain, problem_id=PARTS[0], first=0)
        _bind_cold(brain, problem_id=PARTS[1], first=10, teach_key=None)
        with pytest.raises(PosedRefused, match="TEACH_KEY_MISMATCH"):
            brain.bind_part_d_reader(_q_cold_factory(brain))


# ---- R9: Q4, the held read defines the key; a disagreement refuses (KEY_MISMATCH) ----
def test_r9_posed_keys_refuses_a_planted_disagreement_with_key_mismatch(monkeypatch):
    with _private_brain() as (brain, _):
        _, a = _bind_cold(brain, n=3, feed=0.5)
        eps = [[[t.text, t.role, None] for t in ep] for ep in _items("ii.xor")]
        a = brain._g9_actors["ii.xor"]
        assert a.posed_keys(eps)["keys"]  # agree: passes
        real = type(a).read_held

        def planted(self, turns, **kw):
            out = real(self, turns, **kw)
            cap = self.reader.learner.__dict__.get("_g9_key_capture")
            if cap:
                cap[-1] = {**cap[-1], "code": tuple(c + 1 for c in cap[-1]["code"])}
            return out

        monkeypatch.setattr(type(a), "read_held", planted)
        with pytest.raises(PosedRefused, match="KEY_MISMATCH"):
            a.posed_keys(eps)


# ---- R10: gated_v1's training key is the held read's unit input ----
def test_r10_every_held_read_turn_drives_units_with_ip_ranks_and_empty_afferents():
    from snn_data_lake.growth.grown_code import latency

    with _private_brain() as (brain, _):
        _, a = _bind_cold(brain, problem_id="i.S1C0", n=3, feed=0.5)
        items = _items("i.S1C0")
        _warm(brain, "i.S1C0", items)
        a = brain._g9_actors["i.S1C0"]
        seen, real = [], posed_problem.PosedActor._turn_features

        def spy(self, pool, turns, tau, afferents):
            out = real(self, pool, turns, tau, afferents)
            seen.append((turns, afferents, out[2]))
            return out

        posed_problem.PosedActor._turn_features = spy
        try:
            for ep in items:
                a.read_held([[t.text, t.role, None] for t in ep])
        finally:
            posed_problem.PosedActor._turn_features = real
        assert len(seen) == len(items)
        for turns, afferents, crossing in seen:
            assert not any(afferents.values())
            ranks = tuple(ip.ranks(turns[-1][0]))
            for u in a.units:
                assert crossing[u.unit_id] == latency(u, ranks, a.reader.learner.tau)


# ---- R11: static, the cold pass's clears are the read_v 2 block's; features via _pose only ----
def _clears(fn):
    tree = ast.parse(inspect.getsource(fn).lstrip().replace("\n    ", "\n"))
    return [
        ast.unparse(n)
        for n in ast.walk(tree)
        if isinstance(n, ast.Call) and ast.unparse(n.func).endswith(".clear")
    ]


def test_r11_static_the_cold_pass_clears_equal_the_read_v2_block_and_features_come_from_pose():
    effect = _clears(posed_problem.PosedActor._effect)
    cold = _clears(posed_problem.PosedActor._cold_pass_only)
    assert (
        cold
        == effect
        == ["self.port.pending.clear()", "self.port.pre.clear()", "self.port.post.clear()"]
    )
    for name in ("_cold_teach", "_cold_pass_only", "_warm_pass_only"):  # fix (a) order kept
        src = inspect.getsource(getattr(posed_problem.PosedActor, name))
        assert "_turn_features" not in src and "encode(" not in src


# ---- R12: one teach counted per cold teach event ----
def test_r12_a_cold_teach_event_counts_one_teach():
    with _private_brain() as (brain, _):
        _bind_cold(brain, n=3, feed=0.5)
        items = _items("ii.xor")
        _warm(brain, "ii.xor", items)
        assert brain._g9_actors["ii.xor"].teaches == len(items)


def test_r8_a_cold_composite_over_a_reward_path_part_is_allowed_and_the_part_stays_warm():
    """sec 13: a part on a reward-path arm cannot carry teach_key (TEACH_KEY_GATED), so it is exempt
    from TEACH_KEY_MISMATCH; it keeps warm teaching (labelled in any result)."""
    with _private_brain() as (brain, _):
        _bind(brain, problem_id=PARTS[0], first=0, origin="constructed")
        _bind(brain, problem_id=PARTS[1], first=10, origin="constructed")
        brain.bind_part_d_reader(_q_cold_factory(brain))
        assert brain._g9_actors[Q].factory["teach_key"] == COLD
        assert "teach_key" not in brain._g9_actors[PARTS[0]].factory


def test_held_check_off_has_one_caller_witness_column_and_is_on_by_default():
    """2026-12-08 counted-run finding: `posed_keys(held_check=False)` exists only for staged-unit
    probes on a cold port whose staged unit has no return rows. DATED 2026-12-11 (A+B 16:11Z,
    lane compose): the exact set of enclosing functions is {witness_column, staged_pair_dphi}
    (20d639a9e, G3 filtered births, same cold-port/snapshot/rollback pattern). Any other caller
    fails. KEY_MISMATCH stays on by default."""
    import ast
    import inspect
    import pathlib

    from snn_data_lake.readout import posed_problem as pp

    src = pathlib.Path(pp.__file__).parents[1]
    hits = []

    def visit(node, path, fn):
        for child in ast.iter_child_nodes(node):
            is_def = isinstance(child, (ast.FunctionDef, ast.AsyncFunctionDef))
            inner = (f"{fn}.{child.name}" if fn else child.name) if is_def else fn
            if (
                isinstance(child, ast.Call)
                and getattr(child.func, "attr", None) == "posed_keys"
                and any(
                    k.arg == "held_check"
                    and isinstance(k.value, ast.Constant)
                    and k.value.value is False
                    for k in child.keywords
                )
            ):
                hits.append((path, fn))
            visit(child, path, inner)

    for p in src.rglob("*.py"):
        visit(ast.parse(p.read_text(encoding="utf-8")), p.relative_to(src).as_posix(), None)
    # each call site is named by its full chain of enclosing defs
    assert sorted(hits) == [
        ("growth/growth_loop.py", "staged_pair_dphi"),
        ("growth/growth_loop.py", "witness_column.system"),
    ], hits
    assert inspect.signature(pp.PosedActor.posed_keys).parameters["held_check"].default is True
