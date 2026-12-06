"""Posed trial fork, the door half (design r1, PR 23 be815931; A+B confirmed for build).

Reds for: one check body, the trial door, R-TRIAL-UNTOUCHED (door half), R-NO-CHAT, R-EXCLUSIVE,
R-MASK, R-BRACKET (membership by tag, crash, chat survives, untagged posed refused, abandoned row
once, nesting / orphan / tag outside span), no checkpoint mid-bracket, R-CLOSE-BODY (refusal half),
R-READERS (the strict scan and the replay read the new kinds). Constructed fixtures only.
"""

import json

import pytest
from test_g9_posed_actor import _bind, _episode, _read_source, _teach
from test_r2_replay_hydration import _close_for_restart, _private_brain, _restart, _semantic

from snn_data_lake.readout import posed_problem
from snn_data_lake.readout.posed_problem import PosedRefused, bracket_scan


def _teach_value(actor):
    return {
        "op": "teach",
        "problem_id": actor.factory["problem_id"],
        "turns": [[t.text, t.role, t.label] for t in _episode()],
        "shifted_label": None,
        "neuron_mask": [True] * len(actor.reader.learner.neurons),
        "return_mask": [True] * len(actor.port.rows),
        "return_neutered": False,
    }


def _commit_body(pid="ii.xor"):
    return {
        "problem_id": pid,
        "unit_ids": [0, 1],
        "epochs": 1,
        "solved": False,
        "report": {"reads": 1},
        "held_gained": {},
        "held_gained_then_lost": {},
    }


def _posed_events():
    from snn_data_lake.substrate.learner_events import KIND_SPECS, scan_learner_events

    events = scan_learner_events(tuple(KIND_SPECS), strict=True, return_receipt=True)[0]
    return [
        (e["event_id"], json.loads(e["source"])) for e in events if e["kind"] == "posed_problem"
    ]


def _committed(brain):
    actor = brain._g9_actors["ii.xor"]
    return (
        brain._g9_slice_digest({"ii.xor": actor}, brain._g9_population),
        brain._g9_chat_digest(),
        brain._r2_seq,
        json.dumps(brain.brain._ixn._g9_context, sort_keys=True, default=repr),
    )


def _open_with_ops(brain, actor, reads=1):
    brain._g9_trial_open("ii.xor")
    brain._g9_trial_apply(_teach_value(actor))
    brain._g9_trial_apply(_teach_value(actor))
    for _ in range(reads):
        brain._g9_trial_apply(_read_source(actor))


@pytest.mark.pool
def test_a_trial_changes_no_committed_byte_and_publishes_nothing():
    """R-TRIAL-UNTOUCHED (door half) + R-NO-CHAT: open, ops, discard leave the committed slice,
    the chat learner, the journal length and the published context as they were. Control: the
    trial registry DID learn (its teach count moved), so the check is not vacuous."""
    with _private_brain() as (brain, _):
        _, _, actor = _bind(brain)
        _teach(brain, actor)
        actor = brain._g9_actors["ii.xor"]
        before = _committed(brain)
        _open_with_ops(brain, actor)
        trial_actor = brain._g9_trial["actors"]["ii.xor"]
        assert trial_actor is not actor and trial_actor.teaches == actor.teaches + 2
        assert _committed(brain) == before
        assert brain._g9_trial_fault() is None
        brain._g9_trial_discard()
        assert _committed(brain) == before and brain._g9_trial is None


@pytest.mark.pool
def test_one_check_body_serves_both_doors():
    """Change 1 (P2): a planted extra check in the shared body fires on the live door AND on the
    trial door. Control: with the plant removed both doors accept the same read."""
    with _private_brain() as (brain, _):
        _, _, actor = _bind(brain)
        brain._g9_trial_open("ii.xor")
        with pytest.MonkeyPatch.context() as mp:
            mp.setattr(posed_problem, "live_read_ok", lambda value: False)
            with pytest.raises(PosedRefused, match="G9_READ_V"):
                brain._g9_trial_apply(_read_source(actor))
            brain._g9_trial_discard()
            with pytest.raises(PosedRefused, match="G9_READ_V"):
                brain._g9_apply_source(_read_source(actor))
        brain._g9_apply_source(_read_source(actor))
        brain._g9_trial_open("ii.xor")
        brain._g9_trial_apply(_read_source(brain._g9_actors["ii.xor"]))


@pytest.mark.pool
def test_exclusivity_and_the_door_owned_rules():
    """R-EXCLUSIVE + change 5: with a trial open a live op on the slice is refused by name and
    appends nothing; with a bracket open the live door is locked; a caller cannot send a mark or
    a tag; bind/retire/solved are refused in a trial and in a bracket (the DOOR's rule)."""
    with _private_brain() as (brain, _):
        _, _, actor = _bind(brain)
        brain._g9_trial_open("ii.xor")
        seq = brain._r2_seq
        with pytest.raises(PosedRefused, match="G9_TRIAL_OPEN"):
            _teach(brain, actor)
        assert brain._r2_seq == seq
        solved = {"op": "solved", "problem_id": "ii.xor"}
        with pytest.raises(PosedRefused, match="G9_TRIAL_OP"):
            brain._g9_trial_apply(solved)
        # a TAGGED solve is already refused by posed_source (the tag exists on trial ops only),
        # before the door's own rule is reached
        with pytest.raises(PosedRefused, match="reset/solved fields"):
            brain._g9_door({**solved, "bracket": "1-1"}, mode="bracket")
        with pytest.raises(PosedRefused, match="tag is the door's own"):
            brain._g9_trial_apply({**_teach_value(actor), "bracket": "1-1"})
        abandon = {"op": "trial_commit_abandoned", "problem_id": "ii.xor", "bracket": "1-1"}
        with pytest.raises(PosedRefused, match="trial commit only"):
            brain._g9_apply_source(abandon)
        brain._g9_trial_discard()
        brain._g9_bracket = "1-1"
        try:
            with pytest.raises(PosedRefused, match="G9_BRACKET_LOCKED"):
                _teach(brain, actor)
        finally:
            brain._g9_bracket = None
        assert brain._r2_seq == seq
        _teach(brain, actor)  # control: with neither open the same teach is accepted
        assert brain._r2_seq == seq + 1


@pytest.mark.pool
def test_a_commit_journals_one_tagged_bracket_and_a_restart_reaches_it():
    """Commit (fork r1 3.4): open, the ops re-executed with their tag, the masked equivalence
    holds, close carries the commit body; the trial's state is installed. A real restart replays
    the closed bracket to the same state (R-READERS: the strict scan and the replay read the new
    kinds). R-CLOSE-BODY (door half): the closed body is found; another body is not."""
    with _private_brain() as (brain, private):
        _, _, actor = _bind(brain)
        _teach(brain, actor)
        actor = brain._g9_actors["ii.xor"]
        _open_with_ops(brain, actor)
        trial_actor = brain._g9_trial["actors"]["ii.xor"]
        expected = brain._g9_slice_digest(
            {"ii.xor": trial_actor},
            brain._g9_trial["population"],
            ["trial:0", "trial:1", "trial:2"],
        )
        start = len(_posed_events())
        closed = brain._g9_trial_commit(_commit_body())
        assert brain._r2_fault is None and brain._g9_trial is None
        rows = _posed_events()[start:]
        opened = rows[0][0]
        assert [v["op"] for _, v in rows] == [
            "trial_commit_open",
            "teach",
            "teach",
            "read",
            "trial_commit_close",
        ]
        assert all(v["bracket"] == opened for _, v in rows[1:])
        assert rows[-1][0] == closed and rows[-1][1]["commit"] == _commit_body()
        now = brain._g9_actors["ii.xor"]
        assert now is not actor and now.teaches == actor.teaches + 2
        ids = [eid for eid, _ in rows[1:4]]
        assert brain._g9_slice_digest({"ii.xor": now}, brain._g9_population, ids) == expected
        assert brain._g9_closed_commit("ii.xor", _commit_body())
        assert not brain._g9_closed_commit("ii.xor", {**_commit_body(), "epochs": 2})
        live = _semantic(brain)
        _close_for_restart(brain)
        restarted = _restart(private)
        assert restarted["fault"] is None
        assert restarted["semantic"] == live


@pytest.mark.pool
def test_a_masked_digest_outside_the_closed_list_fails_the_commit_and_changes_nothing():
    """R-MASK + change 6: a planted event-id field OUTSIDE the closed list moves the masked digest,
    so the commit refuses (G9_TRIAL_MISMATCH): the latch closes, the committed registry is
    byte-identical, and the bracket is left unclosed. Control: the same commit without the plant
    succeeds (previous test)."""
    from snn_data_lake.readout.posed_problem import PosedActor

    with _private_brain() as (brain, _):
        _, _, actor = _bind(brain)
        _teach(brain, actor)
        actor = brain._g9_actors["ii.xor"]
        before = _committed(brain)[0]
        real, digest, planting = PosedActor.state_dict, brain._g9_slice_digest, []

        def planted(self, bind=False):  # seen by the digest only (a carrier field restore lacks)
            state = real(self, bind=bind)
            return {**state, "planted": self.last_event_id} if planting[-1:] == [True] else state

        def digest_with_plant(actors, population, ids=None):
            planting.append(ids is not None)  # the masked digests only
            try:
                return digest(actors, population, ids)
            finally:
                planting.pop()

        _open_with_ops(brain, actor)
        with pytest.MonkeyPatch.context() as mp:
            mp.setattr(PosedActor, "state_dict", planted)
            mp.setattr(brain, "_g9_slice_digest", digest_with_plant)
            start = len(_posed_events())
            with pytest.raises(PosedRefused, match="G9_TRIAL_MISMATCH"):
                brain._g9_trial_commit(_commit_body())
        assert brain._r2_fault is not None
        assert brain._g9_actors["ii.xor"] is actor
        assert brain._g9_slice_digest({"ii.xor": actor}, brain._g9_population) == before
        ops = [v["op"] for _, v in _posed_events()[start:]]
        assert ops[0] == "trial_commit_open" and "trial_commit_close" not in ops


def _crash_in_bracket(brain, after, *, chat=False, flush=None):
    """Raise inside the bracket after `after` re-executed ops (the journal then holds an open
    bracket and a prefix of its tagged ops, as a process crash would leave it)."""
    real, seen = brain._g9_door, []

    def door(value, *, ticket=None, mode):
        if mode == "bracket":
            if len(seen) == after:
                if chat:  # a chat event lands INSIDE the bracket (same thread, reentrant lock)
                    brain.brain.teach("bracket chat survives", "GREET")
                if flush is not None:
                    flush.append(brain._flush_interaction_learner())
                raise RuntimeError("constructed crash inside the bracket")
            seen.append(value)
        return real(value, ticket=ticket, mode=mode)

    brain._g9_door = door
    try:
        with pytest.raises(RuntimeError, match="constructed crash"):
            brain._g9_trial_commit(_commit_body())
    finally:
        del brain._g9_door


@pytest.mark.pool
def test_a_crash_inside_a_bracket_restarts_to_the_pre_trial_state_with_one_abandoned_row():
    """R-BRACKET: a crash after 2 of 3 ops; the restart skips the tagged ops, equals the pre-trial
    state, and writes `trial_commit_abandoned` as its FIRST posed append; a second boot finds the
    one row and writes none. Change 3: a checkpoint asked for inside the bracket is refused."""
    from snn_data_lake.substrate.home import load_state

    with _private_brain() as (brain, private):
        _, _, actor = _bind(brain)
        _teach(brain, actor)
        assert brain._flush_interaction_learner()
        checkpoint = load_state("interaction_learner.json")
        actor = brain._g9_actors["ii.xor"]
        carriers_before = json.dumps(
            brain._g9_carrier_map(brain._g9_actors), sort_keys=True, default=repr
        )
        _open_with_ops(brain, actor)
        flushed = []
        _crash_in_bracket(brain, 2, flush=flushed)
        assert flushed == [False]
        assert load_state("interaction_learner.json") == checkpoint
        assert brain._r2_fault is not None and brain._g9_actors["ii.xor"] is actor
        rows = _posed_events()
        opened = next(eid for eid, v in rows if v["op"] == "trial_commit_open")
        _close_for_restart(brain)
        first = _restart(private)
        assert first["fault"] is None
        rows = _posed_events()
        k = next(i for i, (eid, _) in enumerate(rows) if eid == opened)
        tail = [v for _, v in rows[k:]]
        assert [v["op"] for v in tail] == ["trial_commit_open", "teach", "teach"] + [
            "trial_commit_abandoned"
        ]
        assert tail[-1]["bracket"] == opened
        second = _restart(private)
        assert second["fault"] is None
        assert sum(v["op"] == "trial_commit_abandoned" for _, v in _posed_events()) == 1
        attrs = second["semantic"]["learner"]["state"]["tree"]["attrs"]
        from snn_data_lake.readout.interaction_learning import _merge_state

        assert (
            json.dumps(_merge_state(None, attrs["_g9_carriers"]), sort_keys=True, default=repr)
            == carriers_before
        )


@pytest.mark.pool
def test_a_chat_event_inside_a_bracket_survives_crash_and_replay():
    """R-BRACKET (A+B HIGH): membership is by tag, so a CHAT event that landed between the open
    and the crash replays; the posed ops tagged with the unclosed bracket do not.

    Disclosed: the chat turn here is planted from inside the span (same thread). Across threads
    it cannot land there (the bracket holds `_r2_lock`). Its posed-context sync landed on the
    STAGED handles live and lands on the committed actor at replay, so the comparison excludes
    the chat learner's posed-carrier slot. Control: without the turn the chat learner differs."""

    def chat_learner(semantic):
        attrs = dict(semantic["learner"]["state"]["tree"]["attrs"])
        for key in ("_cursor", "_g9_carriers"):
            attrs.pop(key)
        return attrs

    with _private_brain() as (brain, private):
        _, _, actor = _bind(brain)
        _teach(brain, actor)
        actor = brain._g9_actors["ii.xor"]
        held = {k: actor.state_dict()[k] for k in ("clock", "event", "reads", "teaches")}
        _open_with_ops(brain, actor)
        before_turn = chat_learner(_semantic(brain))
        _crash_in_bracket(brain, 1, chat=True)
        live = chat_learner(_semantic(brain))
        assert live != before_turn  # control: the turn moved the chat learner
        _close_for_restart(brain)
        restarted = _restart(private)
        assert restarted["fault"] is None
        events = _posed_and_chat()
        k = events.index(("posed_problem", "trial_commit_open"))
        assert any(kind != "posed_problem" for kind, _ in events[k:])  # the turn is in the span
        assert chat_learner(restarted["semantic"]) == live
        posed = restarted["semantic"]["posed"]["ii.xor"]
        assert {k: posed[k] for k in held} == held  # the tagged ops were skipped


def _posed_and_chat():
    from snn_data_lake.substrate.learner_events import KIND_SPECS, scan_learner_events

    events = scan_learner_events(tuple(KIND_SPECS), strict=True, return_receipt=True)[0]
    return [
        (e["kind"], json.loads(e["source"])["op"] if e["kind"] == "posed_problem" else None)
        for e in events
    ]


@pytest.mark.pool
def test_an_untagged_posed_event_after_an_open_bracket_makes_boot_refuse():
    """R-BRACKET (A+B 12 point 1): an untagged POSED event after an open bracket with no close or
    abandon can only come from a writer that broke the lock; boot refuses (fail closed)."""
    with _private_brain() as (brain, private):
        _, _, actor = _bind(brain)
        brain._g9_mark_append(
            {"op": "trial_commit_open", "problem_id": "ii.xor", "n_ops": 1}
            | {"trial_digest_masked": "0" * 64}
        )
        _teach(brain, actor)  # the live door does not see the planted open: a broken writer
        _close_for_restart(brain)
        restarted = _restart(private)
        assert restarted["fault"] is not None
        assert "BRACKET_INCONSISTENT" in json.dumps(restarted["fault"])


def _ev(eid, value):
    return {"kind": "posed_problem", "event_id": eid, "source": json.dumps(value)}


def test_bracket_scan_rules():
    """The pre-scan's refusals and its answer (pure): nesting, orphan close, a tag outside its
    span; an open bracket is skipped and reported, a closed one applies, an abandoned one skips."""
    o = {"op": "trial_commit_open", "problem_id": "p", "n_ops": 1, "trial_digest_masked": "0" * 64}
    t = {"op": "teach", "problem_id": "p", "bracket": "1-1"}
    close = {"op": "trial_commit_close", "problem_id": "p", "bracket": "1-1", "commit": {"x": 1}}
    ab = {"op": "trial_commit_abandoned", "problem_id": "p", "bracket": "1-1"}
    chat = {"kind": "teach", "event_id": "1-3"}
    assert bracket_scan([_ev("1-1", o), _ev("1-2", t), chat]) == ({"1-1"}, {"1-1": "p"}, {})
    assert bracket_scan([_ev("1-1", o), _ev("1-2", t), _ev("1-4", close)]) == (
        set(),
        {},
        {"1-1": {"x": 1}},
    )
    assert bracket_scan([_ev("1-1", o), _ev("1-2", t), _ev("2-1", ab)]) == ({"1-1"}, {}, {})
    with pytest.raises(PosedRefused, match="BRACKET_NESTED"):
        bracket_scan([_ev("1-1", o), _ev("1-2", o)])
    with pytest.raises(PosedRefused, match="BRACKET_ORPHAN"):
        bracket_scan([_ev("1-4", close)])
    with pytest.raises(PosedRefused, match="BRACKET_TAG"):
        bracket_scan([_ev("1-1", o), _ev("1-4", close), _ev("1-5", t)])
    with pytest.raises(PosedRefused, match="BRACKET_INCONSISTENT"):
        bracket_scan([_ev("1-1", o), _ev("1-2", {"op": "teach", "problem_id": "p"})])


def test_posed_source_holds_the_marks_and_the_tag_to_exact_field_sets():
    """R-READERS (older build): the tag and the marks are exact-set shapes, so an extra field is
    refused and a build without them refuses every one of these rows (a stated one-way door)."""
    from snn_data_lake.readout.posed_problem import posed_source

    close = {
        "op": "trial_commit_close",
        "problem_id": "ii.xor",
        "bracket": "1-1",
        "n_ops": 3,
        "commit": _commit_body(),
    }
    posed_source(close)
    with pytest.raises(PosedRefused):
        posed_source({**close, "extra": 1})
    with pytest.raises(PosedRefused):
        posed_source({**close, "commit": {**_commit_body(), "problem_id": "other"}})
    with pytest.raises(PosedRefused):
        posed_source({"op": "trial_commit_abandoned", "problem_id": "ii.xor", "bracket": ""})
    with pytest.raises(PosedRefused):
        posed_source({"op": "solved", "problem_id": "ii.xor", "bracket": "1-1"})
