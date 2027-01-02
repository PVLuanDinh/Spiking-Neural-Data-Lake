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

from snn_data_lake.engine.learner_records import chat_snapshot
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


def test_an_op_in_a_trial_or_a_bracket_takes_no_rollback_copy_and_a_failed_one_leaves_no_trace(
    monkeypatch,
):
    """A trial and a bracket work on copies that a raise drops whole, so a taught text copies
    nothing more; the chat learner, which no op moves, is put back from the bracket's one copy."""
    from snn_data_lake.readout.posed_problem import PosedActor

    with _private_brain() as (brain, _):
        _, _, actor = _bind(brain)
        _teach(brain, actor)
        actor = brain._g9_actors["ii.xor"]
        before, taken, real = _committed(brain), [], brain._g9_snapshot
        monkeypatch.setattr(brain, "_g9_snapshot", lambda **kw: taken.append(kw) or real(**kw))
        _open_with_ops(brain, actor)
        assert not taken

        def broken(self, value, *, owner, event_id):
            brain.brain._ixn.neurons[0].w[0] += 1.0
            raise RuntimeError("constructed op failure")

        monkeypatch.setattr(PosedActor, "apply", broken)
        with pytest.raises(RuntimeError, match="constructed op failure"):
            brain._g9_trial_commit(_commit_body())
        after = _committed(brain)
        assert not taken and brain._r2_fault is not None
        assert brain._g9_actors["ii.xor"] is actor and after[:2] == before[:2]


@pytest.mark.parametrize("when", ["before the publish", "after the publish"])
def test_a_failed_live_lesson_puts_the_whole_chat_learner_back(monkeypatch, when):
    """Every saved field of the chat learner, posed carriers too, is as before the lesson."""
    from snn_data_lake.readout.posed_problem import PosedActor

    with _private_brain() as (brain, _):
        _, _, actor = _bind(brain)
        _teach(brain, actor)
        chat = brain.brain._ixn
        before, publish, moved = json.dumps(chat_snapshot(chat)), brain._g9_publish_context, []
        assert '"ii.xor"' in before

        def fail(*a, **kw):
            if when == "after the publish":
                publish(*a, **kw)
                moved.append(json.dumps(chat_snapshot(chat)) != before)
            chat.neurons[0].w[0] += 1.0
            raise RuntimeError("constructed op failure")

        if when == "after the publish":
            monkeypatch.setattr(brain, "_g9_publish_context", fail)
        else:
            monkeypatch.setattr(PosedActor, "apply", fail)
        with pytest.raises(RuntimeError, match="constructed op failure"):
            _teach(brain, brain._g9_actors["ii.xor"])
        assert all(moved) and len(moved) == (when == "after the publish")
        assert json.dumps(chat_snapshot(chat)) == before


def test_a_failed_commit_closes_the_latch_before_it_puts_the_chat_learner_back(monkeypatch):
    """Reviewer D: a mismatch leaves the latch open until the commit closes it. If putting the chat
    learner back fails too, learning is closed all the same and the first error is still named."""
    with _private_brain() as (brain, _):
        _, _, actor = _bind(brain)
        _teach(brain, actor)
        _open_with_ops(brain, brain._g9_actors["ii.xor"])
        real = brain._g9_slice_digest
        monkeypatch.setattr(
            brain,
            "_g9_slice_digest",
            lambda a, p, ids=None: (
                real(a, p, ids) if ids is None or ids[0].startswith("trial:") else "0" * 64
            ),
        )
        chat = brain.brain._ixn
        put_back = type(chat)._restore_snapshot
        with pytest.MonkeyPatch.context() as mp:
            mp.setattr(
                type(chat),
                "_restore_snapshot",
                lambda self, saved: 1 / 0 if self is chat else put_back(self, saved),
            )
            with pytest.raises(ZeroDivisionError) as raised:
                brain._g9_trial_commit(_commit_body())
        assert "G9_TRIAL_MISMATCH" in str(raised.value.__context__)
        assert "G9_TRIAL_MISMATCH" in json.dumps(brain._r2_fault, default=repr)
        assert brain._g9_actors["ii.xor"] is actor


def test_a_feed_row_of_another_width_is_refused_by_the_read():
    """Reviewer D: the feed sum reads only the units that fired, so it checks the width itself."""
    with _private_brain() as (brain, _):
        _, _, actor = _bind(brain)
        for wrong in (lambda row: row[:-1], lambda row: [*row, 0.0]):
            with pytest.MonkeyPatch.context() as mp:
                mp.setattr(actor, "feed", [wrong(row) for row in actor.feed])
                with pytest.raises(PosedRefused, match="one feed column per unit"):
                    actor._turn_features(
                        actor.reader.drive._pool, _teach_value(actor)["turns"], 8.0, {}
                    )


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
def test_a_same_thread_append_inside_a_bracket_is_refused_and_restart_equals_live():
    """Ruling 5D: while the bracket is open the common writer takes only the bracket's own
    appends. A chat turn planted from inside the span (same thread; across threads it waits on
    `_r2_lock`, next test) is refused by name (G9_BRACKET_APPEND), its effect rolled back, the home
    latched. Nothing of it is journaled, and a restart equals live with no posed slot excluded
    (the chat cursor is left out: the restart's boot appends the abandoned row after it).
    Control: the refusal is what kept the chat learner unchanged (no chat row in the span)."""

    def chat_learner(semantic):
        attrs = dict(semantic["learner"]["state"]["tree"]["attrs"])
        attrs.pop("_cursor")
        return attrs

    with _private_brain() as (brain, private):
        _, _, actor = _bind(brain)
        _teach(brain, actor)
        actor = brain._g9_actors["ii.xor"]
        held = {k: actor.state_dict()[k] for k in ("clock", "event", "reads", "teaches")}
        _open_with_ops(brain, actor)
        before = chat_learner(_semantic(brain))
        _crash_in_bracket(brain, 1, chat=True)
        assert brain._r2_fault is not None
        assert "G9_BRACKET_APPEND" in json.dumps(brain._r2_fault, default=repr)
        live = chat_learner(_semantic(brain))
        assert live == before
        events = _posed_and_chat()
        k = events.index(("posed_problem", "trial_commit_open"))
        assert all(kind == "posed_problem" for kind, _ in events[k:])
        _close_for_restart(brain)
        restarted = _restart(private)
        assert restarted["fault"] is None
        assert chat_learner(restarted["semantic"]) == live
        posed = restarted["semantic"]["posed"]["ii.xor"]
        assert {k: posed[k] for k in held} == held  # the tagged ops were skipped


@pytest.mark.pool
def test_a_second_thread_chat_teach_waits_and_lands_after_the_close():
    """Ruling 5D, across threads: a chat teach started inside the bracket blocks on `_r2_lock`
    and is journaled after the close, in live as in replay; the commit is unaffected."""
    import threading

    with _private_brain() as (brain, _):
        _, _, actor = _bind(brain)
        _teach(brain, actor)
        actor = brain._g9_actors["ii.xor"]
        _open_with_ops(brain, actor)
        real, started, alive = brain._g9_door, [], []

        def door(value, *, ticket=None, mode):
            if mode == "bracket" and not started:
                t = threading.Thread(target=brain.brain.teach, args=("second thread", "GREET"))
                t.start()
                started.append(t)
                t.join(timeout=1.0)
                alive.append(t.is_alive())
            return real(value, ticket=ticket, mode=mode)

        brain._g9_door = door
        try:
            brain._g9_trial_commit(_commit_body())
        finally:
            del brain._g9_door
        started[0].join(timeout=120)
        assert alive == [True] and not started[0].is_alive()
        assert brain._r2_fault is None
        events = _posed_and_chat()
        k = events.index(("posed_problem", "trial_commit_open"))
        c = events.index(("posed_problem", "trial_commit_close"))
        assert all(kind == "posed_problem" for kind, _ in events[k : c + 1])
        assert any(kind != "posed_problem" for kind, _ in events[c + 1 :])


@pytest.mark.pool
def test_a_chat_turn_on_the_slice_context_drops_the_trial_and_live_equals_replay():
    """Ruling H1 + 4D: a chat turn whose published context is the trial's problem syncs onto the
    COMMITTED actor live, exactly as replay will; the committed slice moved under a journaled
    append, so the commit discards the trial ("concurrent"): no row, no latch, and live equals a
    crash-and-replay with nothing excluded. Control: the sync did move the committed slice.
    Dated 2026-12-15 (P11b merge, origin/main bd479a81a): the posed door publishes no context to
    unnamed chat any more, so the slice context is installed by hand as a named chat-side read does
    (`Brain._g9_actor_context`); the discard half is unchanged. Live equals replay with one named
    difference: boot drops the hand-installed context (P11b d1 section 3 item 3), so the live
    side's `_g9_context` is set to None before the comparison; every other byte is compared."""
    with _private_brain() as (brain, private):
        _, _, actor = _bind(brain)
        _teach(brain, actor)
        actor = brain._g9_actors["ii.xor"]
        assert brain.brain._ixn._g9_context is None  # P11b: the door published nothing
        brain.brain._ixn._g9_context = brain._g9_actor_context(actor, posed_problem.actor_context)
        assert brain.brain._ixn._g9_context["problem_id"] == "ii.xor"
        _open_with_ops(brain, actor)
        before = brain._g9_slice_digest({"ii.xor": actor}, brain._g9_population)
        brain.brain.teach("chat during the trial", "GREET")
        assert brain._g9_slice_digest({"ii.xor": actor}, brain._g9_population) != before
        assert brain._g9_trial_fault()[0] == "concurrent"
        start = len(_posed_events())
        with pytest.raises(PosedRefused, match=r"G9_TRIAL_DISCARDED \(concurrent\)"):
            brain._g9_trial_commit(_commit_body())
        assert brain._r2_fault is None and brain._g9_trial is None
        assert len(_posed_events()) == start
        live = _semantic(brain)
        attrs = live["learner"]["state"]["tree"]["attrs"]
        assert attrs["_g9_context"] is not None  # the hand-installed named-read context
        # P11b (dated 2026-12-15): boot drops any posed context a checkpoint holds (design d1
        # section 3 item 3), so the restarted brain equals the live one with that context dropped
        attrs["_g9_context"] = None
        _close_for_restart(brain)
        restarted = _restart(private)
        assert restarted["fault"] is None
        assert restarted["semantic"] == live


@pytest.mark.pool
def test_unrelated_chat_keeps_the_trial_and_an_unexplained_committed_move_is_void():
    """Ruling 4D + fold 2026-12-06: a chat turn that touches no slice actor (constructed: no
    published posed context) appends but does not drop the trial, which commits. In ONE trial, an
    unrelated chat turn plus a direct slice write (a broken writer) is VOID, not "concurrent":
    only a journaled effect onto a slice actor explains a committed move."""
    with _private_brain() as (brain, _):
        _, _, actor = _bind(brain)
        _teach(brain, actor)
        actor = brain._g9_actors["ii.xor"]
        _open_with_ops(brain, actor)
        brain.brain._ixn._g9_context = None
        seq = brain._r2_seq
        brain.brain.teach("unrelated chat", "GREET")
        assert brain._r2_seq > seq and brain._g9_trial_fault() is None
        brain._g9_trial_commit(_commit_body())
        assert brain._r2_fault is None
        # the SAME trial now carries both: an unrelated chat turn (an append, no slice effect)
        # and a direct slice write; the append does not explain the move, so it is VOID
        actor = brain._g9_actors["ii.xor"]
        _open_with_ops(brain, actor)
        brain.brain._ixn._g9_context = None  # the commit republished ii.xor; constructed again
        brain.brain.teach("unrelated chat again", "GREET")
        actor.reads += 1
        assert brain._g9_trial_fault() == (
            "committed",
            "the committed slice moved with no journaled slice effect",
        )
        with pytest.raises(PosedRefused, match="G9_TRIAL_VOID"):
            brain._g9_trial_commit(_commit_body())
        assert brain._r2_fault is not None and brain._g9_trial is None


@pytest.mark.pool
def test_a_trial_op_that_moves_the_chat_learner_is_void():
    """Ruling 4D, R-NO-CHAT per op: the chat digest before and after each trial op; a planted op
    that writes the chat learner closes the latch and drops the trial. Control: the same op
    without the plant is accepted (every other test)."""
    with _private_brain() as (brain, _):
        _, _, actor = _bind(brain)
        brain._g9_trial_open("ii.xor")
        real = brain._g9_door

        def leaky(value, *, ticket=None, mode):
            answer = real(value, ticket=ticket, mode=mode)
            if mode == "trial":
                brain.brain._ixn._redo_count += 1
            return answer

        brain._g9_door = leaky
        try:
            with pytest.raises(PosedRefused, match="G9_TRIAL_VOID"):
                brain._g9_trial_apply(_teach_value(actor))
        finally:
            del brain._g9_door
        assert brain._r2_fault is not None and brain._g9_trial is None


@pytest.mark.pool
def test_the_chat_digest_sees_every_small_change_and_makes_no_text_of_a_saved_problem(monkeypatch):
    """A trial takes this digest twice for every lesson, so it must stay quick with many solved
    problems; it must also still see one changed number, sign of zero or type in any of them."""
    with _private_brain() as (brain, _):
        _bind(brain)
        carrier = brain.brain._ixn._g9_carriers["ii.xor"]
        carrier["probe"] = {"w": [0.5, 0.0], "n": 1}
        before = brain._g9_chat_digest()
        assert brain._g9_chat_digest() == before
        for place, value in ((0, 0.5 + 2.0**-53), (1, -0.0), (1, 0), (1, "0.0")):
            old = carrier["probe"]["w"][place]
            carrier["probe"]["w"][place] = value
            assert brain._g9_chat_digest() != before
            carrier["probe"]["w"][place] = old
            assert brain._g9_chat_digest() == before
        carrier["probe"]["n"] = (
            object()
        )  # marshal refuses it: the text of its repr is taken, as before
        odd = brain._g9_chat_digest()
        carrier["probe"]["n"] = 1
        assert odd != before == brain._g9_chat_digest()
        real, texts = json.dumps, []
        monkeypatch.setattr(json, "dumps", lambda x, **kw: texts.append(x) or real(x, **kw))
        brain._g9_chat_digest()
        assert not any(isinstance(x, dict) and "probe" in x for x in texts)


def _commit_after(ticks, plant=None):
    with _private_brain() as (brain, _):
        _, _, actor = _bind(brain)
        _teach(brain, actor)
        actor = brain._g9_actors["ii.xor"]
        _open_with_ops(brain, actor)
        live = brain.reservoir.fingerprint()
        for _ in range(ticks):
            brain.tick()
        moved = brain.reservoir.fingerprint() != live
        if plant is not None:
            plant(brain)
            with pytest.raises(PosedRefused, match="reservoir structure changed"):
                brain._g9_trial_commit(_commit_body())
            return brain._r2_fault, brain._g9_trial
        start = len(_posed_events())
        brain._g9_trial_commit(_commit_body())
        ids = [eid for eid, _ in _posed_events()[start:]][1:-1]
        now = brain._g9_actors["ii.xor"]
        return moved, brain._g9_slice_digest({"ii.xor": now}, brain._g9_population, ids)


@pytest.mark.pool
def test_wake_ticks_do_not_drop_a_trial_and_a_pool_structure_change_discards_it():
    """Ruling (reservoir, corrected): a posed op reads a reset fork, so the trial records the
    post-reset fork fingerprint (structure only). (i) wake ticks between the ops and the commit
    still commit, equal to the path with no ticks (control: the LIVE pool did move); (ii) a planted
    weight edit on the live pool discards the trial ("concurrent"), never latched."""
    moved0, digest0 = _commit_after(0)
    moved5, digest5 = _commit_after(5)
    assert not moved0 and moved5
    assert digest5 == digest0

    def plant(brain):
        w = brain.reservoir.params()["w"]
        w.flat[0] += 1e-3
        assert brain._g9_pool_structure() != brain._g9_trial["pool"]

    fault, trial = _commit_after(0, plant)
    assert fault is None and trial is None


@pytest.mark.pool
def test_the_doors_own_bracket_op_rule_fires_on_ops_posed_source_admits():
    """Point 6: the door's rules, each on an op posed_source ADMITS: a tagged teach on the live
    door; an untagged bind in a trial (G9_TRIAL_OP); an untagged teach and a foreign tag in a
    bracket. (A bracket-mode bind cannot be posed: posed_source refuses a tagged bind first.)"""
    from snn_data_lake.readout.posed_problem import posed_source

    with _private_brain() as (brain, _):
        _, _, actor = _bind(brain)
        teach = _teach_value(actor)
        seq = brain._r2_seq
        posed_source({**teach, "bracket": "1-1"})
        with pytest.raises(PosedRefused, match="tag is the door's own"):
            brain._g9_door({**teach, "bracket": "1-1"}, mode="live")
        brain._g9_trial_open("ii.xor")
        bind = {"op": "bind", "problem_id": "ii.xor", "factory": actor.factory}
        posed_source(bind)
        with pytest.raises(PosedRefused, match="G9_TRIAL_OP: bind"):
            brain._g9_trial_apply(bind)
        brain._g9_trial_discard()
        brain._g9_bracket = "1-1"
        try:
            with pytest.raises(PosedRefused, match="tag is the door's own"):
                brain._g9_door(teach, mode="bracket")
            with pytest.raises(PosedRefused, match="the tag is not the open bracket"):
                brain._g9_door({**teach, "bracket": "9-9"}, mode="bracket")
        finally:
            brain._g9_bracket = None
        assert brain._r2_seq == seq and brain._r2_fault is None


@pytest.mark.pool
def test_a_boot_without_the_home_write_lock_keeps_the_bracket_skipped_and_writes_no_row():
    """Point 3: the abandoned row is written only by the home's persisting writer holding the
    home write lock. A non-persisting Brain writes nothing; a persisting boot that cannot take the
    lock (held here by the test) replays with the open bracket skipped and appends no row; the
    next boot that holds it writes the one row (control)."""
    from snn_data_lake.engine.brain import make_brain
    from snn_data_lake.substrate.binlog import acquire_owner, release_owner

    with _private_brain() as (brain, private):
        _, _, actor = _bind(brain)
        _teach(brain, actor)
        actor = brain._g9_actors["ii.xor"]
        held = {k: actor.state_dict()[k] for k in ("clock", "event", "reads", "teaches")}
        _open_with_ops(brain, actor)
        _crash_in_bracket(brain, 2)
        lock_path = brain._g9_lock_path
        _close_for_restart(brain)
        rows = _posed_events()
        other = make_brain(seed=0, persist=False)
        del other
        assert _posed_events() == rows
        token, why = acquire_owner(lock_path)
        assert token is not None, why
        try:
            readonly = _restart(private)
        finally:
            release_owner(token)
        assert readonly["fault"] is None
        assert _posed_events() == rows
        posed = readonly["semantic"]["posed"]["ii.xor"]
        assert {k: posed[k] for k in held} == held
        writer = _restart(private)
        assert writer["fault"] is None
        assert [v["op"] for _, v in _posed_events()[len(rows) :]] == ["trial_commit_abandoned"]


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


def _child(private, body):
    """A fresh process booting the throwaway home (as `_restart` does), running `body` with `b`
    bound; returns the JSON it prints on its last line."""
    import os
    import subprocess
    import sys
    import time
    from pathlib import Path

    from snn_data_lake.substrate import home

    assert Path(home.require_isolated_home()).resolve() == private.resolve()
    remaining = (int(os.environ["SNDL_R2_CHILD_DEADLINE_NS"]) - time.time_ns()) / 1e9
    assert remaining > 0
    tests = str(Path(__file__).resolve().parent)
    code = (
        "import gc, json, sys\n"
        f"sys.path.insert(0, {tests!r})\n"
        "from snn_data_lake.engine.brain import make_brain\n"
        "b = make_brain(seed=0, persist=True)\n"
        "try:\n" + "".join("    " + line + "\n" for line in body.splitlines()) + "finally:\n"
        "    b.close(); del b; gc.collect()\n"
    )
    result = subprocess.run(
        [sys.executable, "-B", "-X", "gil=0", "-X", "utf8", "-c", code],
        capture_output=True,
        timeout=remaining,
    )
    assert result.returncode == 0, result.stderr.decode(errors="replace")[-2000:]
    return json.loads(result.stdout.decode().strip().splitlines()[-1])


_LOCKLESS_TEACH = """
from test_g9_trial_door import _teach_value
from snn_data_lake.readout.posed_problem import PosedRefused
seq, refusal = b._r2_seq, None
try:
    b._g9_apply_source(_teach_value(b._g9_actors["ii.xor"]))
except PosedRefused as exc:
    refusal = str(exc)
b.brain.teach("chat still learns", "GREET")
print(json.dumps({"unabandoned": sorted(b._g9_unabandoned), "refusal": refusal,
                  "posed_unchanged": b._r2_seq == seq + 1, "fault": b._r2_fault}))
"""

_PROBE_LOCK = """
from snn_data_lake.substrate.binlog import acquire_owner, release_owner
token, why = acquire_owner(b._g9_lock_path)
release_owner(token)
print(json.dumps({"took": token is not None, "why": why}))
"""


@pytest.mark.pool
def test_a_lockless_boot_refuses_every_posed_op_until_the_bracket_is_abandoned():
    """D's HIGH (fold 2026-12-06): a persisting boot that cannot take the home write lock (held
    here by the test, another process) keeps the open bracket unabandoned and refuses a live posed
    teach by name (G9_BRACKET_UNABANDONED), so it can never append an untagged posed event after
    the open bracket; chat still learns. Then (A's LOW) a boot that takes the lock writes the one
    row and RELEASES the lock: another process can take it while that Brain is still open."""
    from snn_data_lake.engine.brain import make_brain
    from snn_data_lake.substrate.binlog import acquire_owner, release_owner

    with _private_brain() as (brain, private):
        _, _, actor = _bind(brain)
        _teach(brain, actor)
        actor = brain._g9_actors["ii.xor"]
        _open_with_ops(brain, actor)
        _crash_in_bracket(brain, 2)
        lock_path = brain._g9_lock_path
        opened = next(eid for eid, v in _posed_events() if v["op"] == "trial_commit_open")
        _close_for_restart(brain)
        token, why = acquire_owner(lock_path)
        assert token is not None, why
        try:
            lockless = _child(private, _LOCKLESS_TEACH)
        finally:
            release_owner(token)
        assert lockless["fault"] is None and lockless["unabandoned"] == [opened]
        assert "G9_BRACKET_UNABANDONED" in lockless["refusal"] and lockless["posed_unchanged"]
        assert sum(v["op"] == "trial_commit_abandoned" for _, v in _posed_events()) == 0
        writer = make_brain(seed=0, persist=True)
        try:
            assert writer._r2_fault is None and writer._g9_unabandoned == {}
            assert writer._g9_lock_token is None  # taken for the rows only, then released
            assert _child(private, _PROBE_LOCK)["took"]
            ops = [v["op"] for _, v in _posed_events()]
            assert ops.count("trial_commit_abandoned") == 1
        finally:
            writer.close()


def test_every_common_writer_caller_holds_the_r2_lock():
    """Fold 2026-12-06 (B, C): `_g9_bracket_own` is a plain instance flag, safe only while every
    caller of `_append_learner_event` holds `_r2_lock`. A static census: the callers are exactly
    these, and each takes the lock itself except `_g9_mark_append` and `_g9_core_bracket`, whose
    callers hold it."""
    import ast
    from pathlib import Path

    import snn_data_lake.engine.brain as module

    tree = ast.parse(Path(module.__file__).read_text(encoding="utf-8"))
    found = {}
    for f in ast.walk(tree):
        if not isinstance(f, ast.FunctionDef):
            continue
        calls = [
            n
            for n in ast.walk(f)
            if isinstance(n, ast.Call)
            and isinstance(n.func, ast.Attribute)
            and n.func.attr == "_append_learner_event"
        ]
        if calls:
            withs = [i for n in ast.walk(f) if isinstance(n, ast.With) for i in n.items]
            found[f.name] = any("lock" in ast.unparse(i.context_expr) for i in withs)
    assert found == {
        "_g9_core_bracket": False,  # STEP-3: called by `_g9_trial_commit` alone, under the lock
        "_g9_door": True,
        "_g9_live_core": True,  # STEP-2-r2: the rows of an attempt the training core taught
        "_g9_mark_append": False,
        "_journal_recruit": True,  # PR 55: the vision/audio write-ahead recruit row
        "_record_percept": True,
        "_record_learner_event": True,
        "_r2_run_bout": True,
        "_r2_sleep_learning": True,
    }


@pytest.mark.pool
def test_with_a_shared_population_the_slice_is_every_shared_actor_and_its_sync_is_concurrent():
    """Fold 3 (A): the slice digest includes the population, so every actor sharing it must be
    in the slice or a legitimate sync would VOID the home. With two problems on one population a
    trial on ii.xor slices both; a chat turn whose context is ii.twin is counted as a slice effect,
    so a population move in that span reads "concurrent" (discarded) and the latch stays open.
    Disclosed: that sync itself moves no slice byte here; the move is planted."""
    from test_multi_problem_port_2b import _port_brain
    from test_multi_problem_port_2di import _two

    with _port_brain() as (brain, _):
        _two(brain, solve=False)
        assert brain._g9_population is not None
        # Dated 2026-12-15 (P11b merge, origin/main bd479a81a): the door publishes no context to
        # unnamed chat; ii.twin's is installed by hand as a named chat-side read does
        assert brain.brain._ixn._g9_context is None
        twin = brain._g9_actors["ii.twin"]
        brain.brain._ixn._g9_context = brain._g9_actor_context(twin, posed_problem.actor_context)
        assert brain.brain._ixn._g9_context["problem_id"] == "ii.twin"
        shared = tuple(sorted(p for p, a in brain._g9_actors.items() if a.shared))
        assert brain._g9_slice_pids("ii.xor") == shared == ("ii.twin", "ii.xor")
        brain._g9_trial_open("ii.xor")
        brain.brain.teach("chat on the other problem", "GREET")
        assert brain._g9_trial["slice_touched"] == 1
        # measured on this fixture: the sync onto ii.twin moves no slice byte, so nothing faults
        assert brain._g9_trial_fault() is None
        # the rule itself, on a planted population move after that counted sync: "concurrent"
        # (discarded, latch open), never VOID
        brain._g9_population.feed[0][0] += 1e-3
        assert brain._g9_trial_fault()[0] == "concurrent"
        with pytest.raises(PosedRefused, match="concurrent"):
            brain._g9_trial_commit(_commit_body())
        assert brain._r2_fault is None


def test_the_sleep_bout_and_percept_writers_touch_no_posed_actor():
    """Fold 3 (A): only `_g9_sync_context` bumps `slice_touched`, so no other journaled writer may
    move a slice actor or the population. Static, one level: the three other writers reference no
    posed registry, population or sync name."""
    import ast
    from pathlib import Path

    import snn_data_lake.engine.brain as module

    tree = ast.parse(Path(module.__file__).read_text(encoding="utf-8"))
    seen = {}
    for f in ast.walk(tree):
        if isinstance(f, ast.FunctionDef) and f.name in (
            "_record_percept",
            "_r2_run_bout",
            "_r2_sleep_learning",
        ):
            seen[f.name] = sorted(
                n.attr
                for n in ast.walk(f)
                if isinstance(n, ast.Attribute) and ("_g9" in n.attr or "posed" in n.attr)
            )
    assert seen == {"_record_percept": [], "_r2_run_bout": [], "_r2_sleep_learning": []}
