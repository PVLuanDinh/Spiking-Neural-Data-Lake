"""Readout widening law R1: a solved posed learner keeps the line set it was solved at."""

import copy

import pytest
from test_g9_posed_actor import _admit, _bind, _episode, _teach
from test_gate10_held_silence import _admit as _admit_silent
from test_gate10_held_silence import _new
from test_r2_replay_hydration import _close_for_restart, _private_brain


def _solve(brain, pid="ii.xor"):
    return brain._g9_apply_source({"op": "solved", "problem_id": pid})


def _read(brain, actor, episode=None):
    return brain._g9_apply_source(
        {
            "op": "read",
            "read_v": 2,
            "problem_id": actor.factory["problem_id"],
            "turns": [[t.text, t.role, None] for t in (episode or _episode())],
            "shifted_label": None,
            "neuron_mask": [True] * len(actor.reader.learner.neurons),
            "return_mask": [True] * len(actor.port.rows),
            "return_neutered": False,
        }
    )


def _join_one(brain, seed=7):
    """One unit joins THE reservoir (the pool's own draw and apply; no caller is wired yet)."""
    pool = brain.reservoir
    return pool.apply_join(pool.draw_join(1, seed, pool.w_in[0].copy(), coin=True))


def _reset(brain, pid="ii.xor"):
    brain._g9_apply_source({"op": "reset", "problem_id": pid})


def test_solved_fixes_the_line_set_and_a_teach_is_refused_before_the_writer():
    from snn_data_lake.readout.posed_problem import LINE_SET_OPS, RANK_RULE, PosedRefused

    assert LINE_SET_OPS == ("solved",)
    with _private_brain() as (brain, _):
        _, _, actor = _bind(brain)
        _teach(brain, actor)
        assert actor.reader.solved is None and actor.reader.line_map is None
        _solve(brain)
        assert actor.reader.line_map == ((None, "live"),) * 256
        stamp = actor.reader.solved
        assert (stamp["born"], stamp["joined"], stamp["t_post"], stamp["rule"]) == (
            256,
            [],
            256.0,
            RANK_RULE,
        )
        before = brain._r2_seq
        _solve(brain)  # told again: the same set, and no second event in the journal
        assert actor.reader.solved == stamp and brain._r2_seq == before
        weights = actor.reader.learner._snapshot()
        before = brain._r2_seq
        with pytest.raises(PosedRefused, match="G9_SOLVED_FROZEN"):
            _teach(brain, actor)
        assert brain._r2_seq == before and brain._r2_fault is None
        assert actor.reader.learner._snapshot() == weights
        assert _read(brain, actor) in actor.reader.labels  # a read is still served


def test_a_failed_apply_rolls_the_solved_mark_back():
    with _private_brain() as (brain, _):
        _, _, actor = _bind(brain)
        snap = actor.snapshot()
        _solve(brain)
        assert actor.reader.solved is not None
        actor.rollback(snap)
        assert actor.reader.solved is None


def test_after_a_join_an_open_learner_is_refused_and_a_solved_one_reads_its_own_lines(monkeypatch):
    from snn_data_lake.readout.posed_problem import PosedRefused

    with _private_brain() as (brain, _):
        _, _, actor = _bind(brain)
        _teach(brain, actor)
        _join_one(brain)
        assert brain.reservoir.n == 257
        _reset(brain)  # the episode boundary takes a fresh fork of the wider pool
        before = brain._r2_seq
        with pytest.raises(PosedRefused, match="G9_POOL_WIDTH_CHANGED"):
            _teach(brain, actor)
        with pytest.raises(PosedRefused, match="G9_POOL_WIDTH_CHANGED"):
            _read(brain, actor)
        assert brain._r2_seq == before and brain._r2_fault is None

    with _private_brain() as (brain, _):
        _, _, actor = _bind(brain)
        _teach(brain, actor)
        _solve(brain)
        stamp = copy.deepcopy(actor.reader.solved)
        _join_one(brain)
        _reset(brain)
        seen, kind = [], type(actor.reader.learner)
        encode = kind.encode
        monkeypatch.setattr(
            kind, "encode", lambda self, f: seen.append((self.n_in, len(f))) or encode(self, f)
        )
        assert _read(brain, actor) in actor.reader.labels
        assert (256, 256) in seen and not [
            w for w in seen if w[0] != w[1]
        ]  # ranked over the solved set, never the 257 lines
        assert actor.reader.solved == stamp
        _solve(brain)  # told again on the wider pool: still the same set
        assert actor.reader.solved == stamp


def test_a_solved_carrier_restores_on_a_wider_pool_and_refuses_another_line_set_by_name():
    from snn_data_lake.readout.posed_problem import PosedActor, PosedRefused, _stamp_digest

    with _private_brain() as (brain, _):
        _, _, actor = _bind(brain)
        _teach(brain, actor)
        open_saved = actor.state_dict()
        _solve(brain)
        saved = actor.state_dict()
        born = brain._g9_birth_records()
        _join_one(brain)
        kept = PosedActor.restore(saved, born, brain._reservoir_of)
        assert kept.reader.solved == saved["reader"]["solved"]
        assert kept.reader.reread_owed is not None  # the wiring changed under it: still owed
        assert kept.state_dict()["reader"]["solved"] == saved["reader"]["solved"]
        with pytest.raises(PosedRefused, match="G9_POOL_WIDTH_CHANGED"):
            PosedActor.restore(open_saved, born, brain._reservoir_of)  # the control: open

        def tampered(key, value, redigest):
            bad = copy.deepcopy(saved)
            s = bad["reader"]["solved"]
            s[key] = value
            if redigest:
                s["digest"] = _stamp_digest({k: s[k] for k in s if k != "digest"})
            return bad

        for key, value in (
            ("born", 255),
            ("born", 257),
            ("joined", [[3, "live"]]),
            ("t_post", 6.0),
            ("rule", "rank_code v2"),
        ):
            for redigest in (False, True):
                with pytest.raises(PosedRefused, match="READOUT_LINE_MAP_MISMATCH"):
                    PosedActor.restore(tampered(key, value, redigest), born, brain._reservoir_of)
        with pytest.raises(PosedRefused, match="READOUT_LINE_MAP_MISMATCH"):
            PosedActor.restore(tampered("digest", "0" * 64, False), born, brain._reservoir_of)


def test_line_owner_names_the_problem_that_grew_a_unit():
    from snn_data_lake.readout.posed_problem import line_owner

    with _private_brain() as (brain, _):
        _, _, actor = _bind(brain)
        assert line_owner(brain, actor.units[0].unit_id) == "ii.xor"
        assert line_owner(brain, 10**6) is None


@pytest.mark.parametrize("flushed", [True, False])
def test_the_solved_line_set_survives_a_boot_from_the_carrier_and_from_the_journal(flushed):
    from snn_data_lake.engine.brain import make_brain

    with _private_brain() as (brain, _):
        _, _, actor = _bind(brain)
        _teach(brain, actor)
        assert brain._flush_interaction_learner()
        _solve(brain)  # after the checkpoint: a boot replays it from the journal
        stamp, mark = copy.deepcopy(actor.reader.solved), actor.reader.state_mark()
        if flushed:
            assert brain._flush_interaction_learner()
        _close_for_restart(brain)
        again = make_brain(seed=0, persist=True)
        try:
            assert again._r2_fault is None and not again._g9_refused
            assert again._g9_actors["ii.xor"].reader.solved == stamp
            assert again._g9_actors["ii.xor"].reader.state_mark() == mark  # survives the restart
        finally:
            again.close()


def _state(actor):
    r = actor.reader
    fixed = [[float((7 * i + k) % 11) for i in range(256)] for k in range(3)]
    return (
        copy.deepcopy(r.solved),
        r.learner._snapshot(),
        r.learner.t_post,
        [r.learner.respond(v) for v in fixed],  # answers that do not pass through the pool
        r.state_mark(),
    )


def test_a_join_and_an_admit_leave_every_posed_readers_state_and_line_set_unchanged():
    """R1 red (a1) and C's R3 red: across a join the reader is byte-identical (line set, weights,
    read time, answers on fixed vectors). Answers through the pool are the join transaction's."""
    from snn_data_lake.readout.posed_problem import pool_readers

    with _private_brain() as (brain, _):
        ledger, _, actor = _bind(brain)
        _teach(brain, actor)
        _solve(brain)
        before = _state(actor)
        _join_one(brain)
        _reset(brain)
        _read(brain, actor)
        assert _state(actor) == before
        # gate 10 held silence (A, 2026-12-06): a unit that fires on the SOLVED owner's taught
        # texts is now refused at admission, so this red admits a silent one (the claim, reader
        # state and line set unchanged across an admit, is the same)
        _admit_silent(brain, ledger, actor, _new(actor, silent=True))
        after = brain._g9_actors["ii.xor"]
        assert after.reader.solved == before[0] and after.reader.line_map == ((None, "live"),) * 256
        assert pool_readers(brain) == [after.reader]


def test_the_state_mark_moves_on_a_teach_and_on_a_return_port_change():
    with _private_brain() as (brain, _):
        ledger, _, actor = _bind(brain)
        first = actor.reader.state_mark()
        _teach(brain, actor)
        taught = actor.reader.state_mark()
        assert taught != first
        _admit(brain, ledger, actor)
        after = brain._g9_actors["ii.xor"]
        mark = after.reader.state_mark()
        after.port.weights[0] += 1.0
        assert after.reader.state_mark() != mark  # a port weight alone moves it
        # reviewer D: the reader holds its own reference to the port; a rollback must not leave
        # it digesting a stale one
        after.rollback(after.snapshot())
        assert after.reader.return_port is after.port
        mark = after.reader.state_mark()
        after.port.weights[0] += 1.0
        assert after.reader.state_mark() != mark


def test_a_held_read_on_a_pool_copy_changes_nothing_and_appends_nothing(monkeypatch):
    with _private_brain() as (brain, _):
        _, _, actor = _bind(brain)
        _teach(brain, actor)
        _solve(brain)
        turns = [[t.text, t.role, None] for t in _episode()]
        seq, before, snap = brain._r2_seq, _state(actor), actor.state_dict()
        live = brain.reservoir.params_fingerprint()
        here = actor.read_held(turns)
        assert actor.state_dict() == snap  # no residue, the return port's context included
        assert actor.read_held(turns, return_neutered=True) in actor.reader.labels
        assert actor.state_dict() == snap
        assert here == _read(brain, actor)  # the control: the journaled read answers the same
        seq = brain._r2_seq
        copy_pool = copy.deepcopy(brain.reservoir)
        copy_pool.apply_join(copy_pool.draw_join(1, 7, copy_pool.w_in[0].copy(), coin=True))
        assert actor.read_held(turns, pool=copy_pool) in actor.reader.labels
        assert actor.read_held(turns, pool=copy_pool, left_units=(5,)) in actor.reader.labels
        assert brain._r2_seq == seq and brain.reservoir.params_fingerprint() == live
        assert brain.reservoir.n == 256 and _state(actor) == before
        assert actor.reader.drive._pool.n == 256  # the actor's own fork came back
        assert actor.reader.mark_left(5) is False and _state(actor) == before
        actor.reader.solved["joined"].append([5, "live"])  # a planted joined line
        planted, marks = actor.state_dict(), []
        mark_left = type(actor.reader).mark_left
        monkeypatch.setattr(
            type(actor.reader), "mark_left", lambda r, u: marks.append(u) or mark_left(r, u)
        )
        # named: read as if already left, and the mark is rolled back with everything else
        assert actor.read_held(turns, left_units=(5,)) in actor.reader.labels
        assert marks == [5] and actor.state_dict() == planted
        assert actor.reader.line_map[-1] == (5, "live")
        assert actor.reader.mark_left(5) is True
        assert actor.reader.line_map[-1] == (5, "left")


def test_an_open_actor_refuses_a_held_read_on_a_wider_copy():
    from snn_data_lake.readout.posed_problem import PosedRefused

    with _private_brain() as (brain, _):
        _, _, actor = _bind(brain)
        _teach(brain, actor)
        turns = [[t.text, t.role, None] for t in _episode()]
        wider = copy.deepcopy(brain.reservoir)
        wider.apply_join(wider.draw_join(1, 7, wider.w_in[0].copy(), coin=True))
        with pytest.raises(PosedRefused, match="G9_POOL_WIDTH_CHANGED"):
            actor.read_held(turns, pool=wider)
        assert actor.reader.drive._pool.n == 256


def _publish(brain):
    """What a named chat-side read does: put the actor's context in chat, through its one home.
    Unnamed chat has held no posed context since P11b (2026-12-14)."""
    from snn_data_lake.readout.posed_problem import actor_context

    context = brain._g9_actor_context(brain._g9_actors["ii.xor"], actor_context)
    brain.brain._ixn._g9_context = context
    return context


def _chat(brain, times=4):
    for _ in range(times):
        brain.brain.teach("hello private r2", "GREET")


@pytest.mark.pool
@pytest.mark.parametrize("named", [False, True])
def test_chat_teaching_after_a_solve_leaves_the_solved_actor_byte_identical(named):
    """SOLVED-SYNC-GATE (form B, A+B 2026-12-06). Until 2026-12-23 this was an expected failure, and
    since P11b it failed on its own setup line, not on the hazard. Unnamed: chat holds no posed
    context. Named: a read installed one; every grown row is masked, so nothing is deposited."""
    from snn_data_lake.readout.taught_problems import PROBLEMS

    with _private_brain() as (brain, _):
        _, _, actor = _bind(brain)
        _teach(brain, actor)
        _solve(brain)
        actor = brain._g9_actors["ii.xor"]
        episodes = [
            [[t.text, t.role, None] for t in e] for e, *_ in PROBLEMS["ii.xor"].teach_epochs(0, 1)
        ][:4]
        held, state = [actor.read_held(e) for e in episodes], actor.state_dict()
        assert any(any(row) for row in actor.factory["out_eligible"])
        published = copy.deepcopy(_publish(brain)) if named else None
        _chat(brain)
        actor = brain._g9_actors["ii.xor"]
        assert brain.brain._ixn._g9_context == published
        assert actor.state_dict() == state  # its own mask included: only the copy is masked
        assert [actor.read_held(e) for e in episodes] == held


@pytest.mark.pool
def test_chat_teaching_still_moves_an_open_actor_a_read_named():
    """Control: the same teaches move an unsolved actor, so the gate is about the solve."""
    with _private_brain() as (brain, _):
        _, _, actor = _bind(brain)
        _teach(brain, actor)
        assert brain._g9_actors["ii.xor"].reader.solved is None
        _publish(brain)
        out = [list(u.out) for u in brain._g9_actors["ii.xor"].units]
        _chat(brain)
        assert [list(u.out) for u in brain._g9_actors["ii.xor"].units] != out


@pytest.mark.pool
def test_the_solved_mask_changes_no_chat_drive():
    """Condition 4: the solved actor's units still drive chat exactly as with its own mask."""
    from snn_data_lake.readout.interaction_learning import text_features
    from snn_data_lake.readout.posed_problem import chat_grown_drives

    with _private_brain() as (brain, _):
        _, _, actor = _bind(brain)
        _teach(brain, actor)
        _publish(brain)
        _chat(brain)  # still open: chat gives the units output weights to drive with
        _solve(brain)
        ixn, own = brain.brain._ixn, brain._g9_actors["ii.xor"].factory["out_eligible"]
        masked = _publish(brain)
        assert not any(any(row) for row in masked["out_eligible"])
        code = ixn.encode(text_features("hello private r2", ixn.n_in))
        drives = chat_grown_drives(ixn, code)
        assert any(drives)
        ixn._g9_context = dict(masked, out_eligible=own)
        assert chat_grown_drives(ixn, code) == drives


@pytest.mark.pool
def test_a_solved_actor_a_read_named_comes_back_unchanged_after_a_restart():
    """Condition 3: neither the masked copy nor a chat deposit reaches the saved carrier."""
    from snn_data_lake.engine.brain import make_brain

    with _private_brain() as (brain, _):
        _, _, actor = _bind(brain)
        _teach(brain, actor)
        _solve(brain)
        carrier = brain._g9_actors["ii.xor"].state_dict()
        _publish(brain)
        _chat(brain)
        assert brain._flush_interaction_learner()
        _close_for_restart(brain)
        again = make_brain(seed=0, persist=True)
        try:
            assert again._r2_fault is None and not again._g9_refused
            assert again._g9_actors["ii.xor"].state_dict() == carrier
        finally:
            again.close()
