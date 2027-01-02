"""SRC DIGEST ROW (DESIGN g10-src-held-output-digest-DESIGN-1207.md r0, CONFIRMED by A+B 2026-12-07
07:49Z in the outputs form held_out.v1; Q1 exact bits + platform/BLAS key, Q2 probe = held items /
compose_held_read episodes, Q3 port actors only). Reds written before the build.

Note (why-look, disclosed): today no other population unit reaches a PLAIN part's held read, so red
2 plants that channel (an extra drive tied to the population, own state untouched) to show the
outputs form sees it where an own-state digest would not."""

import gc
import subprocess
import sys
import types
import weakref
from pathlib import Path

import alpha_retention_port as drv
import pytest
from test_g9_posed_actor import _bind, _episode
from test_g10_composite_port import _bind_q, _quiet_parts
from test_multi_problem_port_2b import _port_brain
from test_r2_replay_hydration import _private_brain

from snn_data_lake.readout import posed_problem
from snn_data_lake.readout.posed_problem import (
    HELD_OUT_V,
    PosedRefused,
    compare_held_out,
    held_out_check,
    held_out_digest,
    platform_key,
)

ROOT = Path(__file__).resolve().parents[1]
#: the last build before this row (exact composite solve-row and part_reads field sets)
OLD = "1f800e04"


def test_a_silent_join_leaves_the_output_digest_unchanged_while_held_digest_moves():
    with _port_brain() as (brain, _):
        a, _b = _quiet_parts(brain)
        out, old = brain.held_output_record("ii.xor"), a.held_digest()
        _bind_q(brain)
        a = brain._g9_actors["ii.xor"]
        assert a.held_digest() != old  # the defect the why-look named
        assert brain.held_output_record("ii.xor") == out
        assert posed_problem.retention_digest(brain, "ii.xor") == out["digest"]


def test_a_planted_population_drive_on_a_held_item_moves_the_output_digest_not_own_state(
    monkeypatch,
):
    from snn_data_lake.readout.interaction_learning import SpikingInteractionLearner

    with _port_brain() as (brain, _):
        a, _b = _quiet_parts(brain)
        before, mark = brain.held_output_record("ii.xor"), drv._part_mark(a)
        real = SpikingInteractionLearner._drive

        def drive(self, n, code):  # a joined unit's drive into this reader (planted channel)
            v = real(self, n, code)
            return v + (0.75 if n is self.neurons[0] else 0.0)

        monkeypatch.setattr(SpikingInteractionLearner, "_drive", drive)
        assert drv._part_mark(a) == mark
        assert brain.held_output_record("ii.xor")["digest"] != before["digest"]


def test_a_drive_only_move_with_no_answer_flip_moves_the_digest(monkeypatch):
    from snn_data_lake.readout.interaction_learning import SpikingInteractionLearner

    with _port_brain() as (brain, _):
        _quiet_parts(brain)
        before = brain.held_output_record("ii.xor")
        real = SpikingInteractionLearner._drive
        monkeypatch.setattr(
            SpikingInteractionLearner, "_drive", lambda self, n, code: real(self, n, code) + 1e-12
        )
        after = brain.held_output_record("ii.xor")
        assert [i[0] for i in after["items"]] == [i[0] for i in before["items"]]
        assert after["digest"] != before["digest"]


def test_the_capture_seam_leaves_every_held_read_byte_identical():
    with _port_brain() as (brain, _):
        a, _b = _quiet_parts(brain)
        eps = drv._items("ii.xor")
        plain = [a.read_held([[t.text, t.role, None] for t in ep]) for ep in eps]
        rec = brain.held_output_record("ii.xor")
        assert [i[0] for i in rec["items"]] == plain
        assert "_g9_capture" not in a.reader.learner.__dict__
        assert [a.read_held([[t.text, t.role, None] for t in ep]) for ep in eps] == plain


def test_many_held_reads_take_one_copy_of_the_actor_and_leave_it_as_it_was(monkeypatch):
    """2026-12-28: a held read's own copy was over a third of its cost, the same copy every time."""
    from snn_data_lake.growth.growth_loop import held_items
    from snn_data_lake.readout.posed_problem import PosedActor
    from snn_data_lake.readout.taught_problems import growth_problem

    with _port_brain() as (brain, _):
        a, _b = _quiet_parts(brain)
        before, ring = a.state_dict(), a.reader.learner._snapshot()
        problem, seed = growth_problem("ii.xor"), a.factory["seed"]
        (epoch,) = problem.teach_epochs(seed, 1)
        plain = tuple(
            a.read_held([[t.text, t.role, None] for t in ep]) == ep[-1].label for ep in epoch
        )
        taken, real = [], PosedActor.snapshot
        monkeypatch.setattr(PosedActor, "snapshot", lambda self: taken.append(1) or real(self))
        assert held_items(brain, problem, seed) == plain and len(taken) == 1 < len(epoch)
        bare = [[[t.text, t.role, None] for t in ep] for ep in epoch]
        assert a.held_output(bare) == a.held_output(bare)
        assert len(taken) == 3
        assert a.state_dict() == before and a.reader.learner._snapshot() == ring


def test_many_held_reads_share_one_fork_and_notice_a_reader_that_moved(monkeypatch):
    from snn_data_lake.readout.taught_problems import growth_problem

    with _port_brain() as (brain, _):
        a, _b = _quiet_parts(brain)
        (epoch,) = growth_problem("ii.xor").teach_epochs(a.factory["seed"], 1)
        bare = [[[t.text, t.role, None] for t in ep] for ep in epoch]
        alone = [a.read_held(e) for e in bare]
        before, forks, real = a.state_dict(), [], posed_problem.reservoir_fork
        monkeypatch.setattr(
            posed_problem, "reservoir_fork", lambda pool: forks.append(1) or real(pool)
        )
        with a.many_reads() as snap:
            assert [a.read_held(e, snap=snap) for e in bare] == alone and len(forks) == 1
            other = real(brain.reservoir)
            assert a.read_held(bare[0], snap=snap, pool=other) == alone[0] and len(forks) == 2
        assert a.state_dict() == before

        respond = type(a.reader.learner).respond

        def learns(self, features):
            self.neurons[0].w[0] += 1.0
            return respond(self, features)

        with monkeypatch.context() as m:
            m.setattr(type(a.reader.learner), "respond", learns)
            with pytest.raises(PosedRefused, match="READ_LEARNED"):
                a.held_output(bare)
        assert a.state_dict() == before and "_g9_capture" not in a.reader.learner.__dict__

        for weights in ("w_in", "w"):  # a question leaves a changed weight in the shared fork

            def grows(self, features, weights=weights):
                pool = a.reader.drive._pool
                setattr(pool, weights, getattr(pool, weights) + 1.0)
                return respond(self, features)

            with monkeypatch.context() as m:
                m.setattr(type(a.reader.learner), "respond", grows)
                with pytest.raises(PosedRefused, match="READ_LEARNED: a read moved its fork"):
                    a.held_output(bare)
            assert a.state_dict() == before

            moved, kept = [], []

            def first_grows(self, features, weights=weights, moved=moved):
                if not moved:
                    moved.append(grows(self, features, weights))
                return respond(self, features)

            with monkeypatch.context() as m:  # as G9's `weights` path: a new pool for each question
                m.setattr(a.reader, "reservoir_of", lambda: real(brain.reservoir))
                with a.many_reads() as snap:
                    for e in bare:
                        assert a.read_held(e, snap=snap) == alone[bare.index(e)]
                        kept.append(weakref.ref(snap["held"]["fork"]))
                gc.collect()
                assert len(kept) > 2 and sum(r() is not None for r in kept) <= 1
                m.setattr(type(a.reader.learner), "respond", first_grows)
                with pytest.raises(PosedRefused, match="READ_LEARNED: a read moved its fork"):
                    a.held_output(bare)
            assert a.state_dict() == before
        with pytest.raises(PosedRefused, match="its own copy"), a.many_reads() as snap:
            a.read_held(bare[0], snap=snap, left_units=(1,))
        assert a.state_dict() == before


def test_many_held_reads_start_from_an_empty_return_port():
    """An arrival still on its way is heard by no question, and is there again afterwards."""
    from snn_data_lake.readout.taught_problems import growth_problem

    with _port_brain() as (brain, _):
        a, _b = _quiet_parts(brain)
        (epoch,) = growth_problem("ii.xor").teach_epochs(a.factory["seed"], 1)
        bare = [[[t.text, t.role, None] for t in ep] for ep in epoch]
        alone = a.held_output(bare)
        empty = a.last_held_afferents
        a.port.pending.append((0, a.clock + 1.0))
        a.port.pre[0] = a.clock
        before = a.state_dict()
        assert posed_problem.afferent_digest(a.port.context(a.units, a.clock)) != empty
        assert a.state_dict() == before
        with a.many_reads() as snap:
            for e in bare:
                a.read_held(e, snap=snap)
                assert a.last_held_afferents == empty
        assert a.held_output(bare) == alone and a.last_held_afferents == empty
        assert a.state_dict() == before


def test_record_shape_exact_bits_and_platform_key():
    with _port_brain() as (brain, _):
        _quiet_parts(brain)
        rec = brain.held_output_record("ii.xor")
        assert rec["v"] == HELD_OUT_V == "held_out.v1" and rec["key"] == platform_key()
        assert all(
            type(d) is str and d.startswith(("0x", "-0x")) for i in rec["items"] for d in i[1]
        )


def test_compare_same_key_exact_known_keys_tolerant_unknown_key_fails(monkeypatch):
    rec = {"v": HELD_OUT_V, "key": "K1", "items": [["GOAL", [(1.0).hex(), (2.0).hex()]]]}
    near = {**rec, "key": "K2", "items": [["GOAL", [(1.0 + 1e-12).hex(), (2.0).hex()]]]}
    far = {**rec, "key": "K2", "items": [["GOAL", [(1.0 + 1e-6).hex(), (2.0).hex()]]]}
    flip = {**rec, "key": "K2", "items": [["GREET", [(1.0).hex(), (2.0).hex()]]]}
    same_key_near = {**near, "key": "K1"}
    known = {"K1", "K2"}
    assert compare_held_out(rec, dict(rec), known)
    assert not compare_held_out(rec, same_key_near, known)  # same key: exact bits
    assert compare_held_out(rec, near, known)  # known keys: drives within rel 1e-9
    assert not compare_held_out(rec, far, known)
    assert not compare_held_out(rec, flip, known)  # answers always exact
    assert not compare_held_out(rec, near, {"K1"})  # an unknown key fails


def test_a_non_port_actors_retention_digest_is_byte_identical_to_held_digest():
    with _private_brain() as (brain, _):
        _bind(brain, n=3)
        a = brain._g9_actors["ii.xor"]
        assert not a.shared
        assert posed_problem.retention_digest(brain, "ii.xor") == a.held_digest()


def test_the_adapter_uses_the_retention_digest():
    import inspect

    from snn_data_lake.growth.growth_loop import CanonicalGrowthAdapter

    assert "retention_digest" in inspect.getsource(CanonicalGrowthAdapter.held_digest)


def test_a_port_composite_solve_row_carries_held_out_and_names_its_door():
    from test_g10_alpha_route import PARTS, Q

    with _port_brain() as (brain, _):
        _quiet_parts(brain)
        _bind_q(brain, w_target=0.9)
        for pid in (*PARTS, Q):
            brain._g9_apply_source({"op": "solved", "problem_id": pid})
        base = brain._g9_actors[Q].factory["composite_solved"]  # the applied solve row's record
        assert base["digest_v"] == HELD_OUT_V and base["held_out_key"] == platform_key()
        for p in PARTS:
            rec = brain.held_output_record(p)
            assert base["parts"][p]["held_out"] == rec["digest"]
            stored = base["held_out_records"][rec["digest"]]  # B MEDIUM fold: the full record
            assert stored == {k: rec[k] for k in ("v", "key", "items")}
            assert held_out_check(brain, p, stored) == "held"


def _old_posed_problem():
    src = subprocess.run(
        ["git", "show", f"{OLD}:src/snn_data_lake/readout/posed_problem.py"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=True,
    ).stdout
    mod = types.ModuleType("old_posed_problem_held_out")
    mod.__dict__["__name__"] = "old_posed_problem_held_out"
    sys.modules[mod.__name__] = mod
    exec(compile(src, "old_posed_problem.py", "exec"), mod.__dict__)
    return mod


def _solve_row(door):
    base = {
        "parts": {
            "ii.xor": {"solved": True, "digest": "a" * 64},
            "ii.twin": {"solved": True, "digest": "b" * 64},
        },
        "probe": ["GOAL"],
    }
    if door:
        rec = {"v": HELD_OUT_V, "key": "K", "items": [["GOAL", [(1.0).hex()]]]}
        base["digest_v"] = HELD_OUT_V
        base["held_out_key"] = "K"
        base["held_out_records"] = {held_out_digest(rec): rec}
        for r in base["parts"].values():
            r["held_out"] = held_out_digest(rec)
    return {"op": "solved", "problem_id": "c1d", "composite_solved": base}


def test_one_way_door_old_build_refuses_a_held_out_solve_row_and_new_build_replays_old_rows():
    old = _old_posed_problem()
    with pytest.raises(old.PosedRefused):
        old.posed_source(_solve_row(True))
    old.posed_source(_solve_row(False))
    posed_problem.posed_source(_solve_row(False))  # a pre-door row still replays
    posed_problem.posed_source(_solve_row(True))


def test_one_way_door_old_build_refuses_a_four_field_part_reads_row():
    old = _old_posed_problem()
    value = {
        "op": "teach",
        "problem_id": "c1d",
        "turns": [[t.text, t.role, t.label] for t in _episode()],
        "shifted_label": None,
        "neuron_mask": [True],
        "return_mask": [],
        "return_neutered": False,
        "delivered": [["ii.xor:GOAL", 1], ["ii.twin:GOAL", 2]],
        "part_reads": [
            ["ii.xor", "h" * 16, "d" * 16, "o" * 16],
            ["ii.twin", "h" * 16, "d" * 16, "o" * 16],
        ],
        "part_solved": [True, True],
    }
    with pytest.raises(old.PosedRefused):
        old.posed_source(value)
    posed_problem.posed_source(value)


def test_a_record_under_another_key_is_never_read_as_a_retention_loss():
    """B MEDIUM (A+B 08:16Z): the same read stored under a different platform key is UNREAD when
    the key is not known, and HELD (answers exact, drives within rel 1e-9) when both keys are known;
    never "moved"."""
    with _port_brain() as (brain, _):
        _quiet_parts(brain)
        rec = brain.held_output_record("ii.xor")
        other = {"v": rec["v"], "key": "other-platform", "items": rec["items"]}
        assert held_out_check(brain, "ii.xor", other) == "unread"
        assert brain._g9_held_out_unread_session_only == {"ii.xor": 1}
        assert brain._g9_held_out_status.startswith(posed_problem.HELD_OUT_UNREAD_STATUS)
        assert held_out_check(brain, "ii.xor", other, {"other-platform", rec["key"]}) == "held"
        flipped = [[("GREET" if a == "GOAL" else "GOAL"), d] for a, d in rec["items"]]
        moved = {"v": rec["v"], "key": rec["key"], "items": flipped}
        assert held_out_check(brain, "ii.xor", moved) == "moved"


def test_every_recorded_answer_is_the_argmax_of_its_captured_drives_multi_turn_included():
    """B low 1: answer == responses[argmax(capture[-1])] (ties to the lowest index) on every item of
    the plain parts, the composite, and a multi-turn problem (i.S0C0: 3 turns per episode)."""
    from test_g10_alpha_route import Q
    from test_multi_problem_port_2di import _bind_b

    def check(brain, pids):
        labels = list(brain.brain._ixn.responses)
        for pid in pids:
            for answer, drives in brain.held_output_record(pid)["items"]:
                d = [float.fromhex(x) for x in drives]
                assert answer == labels[max(range(len(d)), key=lambda k: d[k])]

    with _port_brain() as (brain, _):
        _quiet_parts(brain)
        _bind_q(brain, w_target=0.9)
        check(brain, ("ii.xor", "ii.twin", Q))
    with _port_brain() as (brain, _):
        _quiet_parts(brain)
        _bind_b(brain, first=50, problem_id="i.S0C0")
        eps = list(next(iter(posed_problem_problems()["i.S0C0"].teach_epochs(0, 1))))
        assert all(len(ep) == 3 for ep in eps)  # multi-turn episodes
        check(brain, ("i.S0C0",))


def posed_problem_problems():
    from snn_data_lake.readout.taught_problems import PROBLEMS

    return PROBLEMS
