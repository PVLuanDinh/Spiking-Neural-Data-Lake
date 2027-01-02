"""A lesson in a brain with many solved problems (25-rule brain, 2026-12-29): three checks went
through every unit or every problem again at each lesson. Each is done once now, and still refuses
what it refused."""

import math
from types import SimpleNamespace as NS

import pytest
from test_g9_posed_actor import _teach
from test_multi_problem_port_2b import _port_brain, _sources
from test_multi_problem_port_2di import _two
from test_posed_event_reader import _bind_event
from test_r2_replay_hydration import _private_brain

from snn_data_lake.engine.brain import Brain
from snn_data_lake.growth.learning_progress import GoalStore
from snn_data_lake.readout import posed_problem as pp


def test_a_copy_of_a_checked_reader_is_not_checked_again_and_an_edited_one_is_refused(monkeypatch):
    checked, real = [], pp.posed_source

    def counted(value):
        if value.get("op") == "bind":
            checked.append(value["problem_id"])
        return real(value)

    with _port_brain() as (brain, _):
        _two(brain)
        pids = sorted(brain._g9_actors)
        monkeypatch.setattr(pp, "posed_source", counted)
        monkeypatch.setattr(pp, "_BOUND", {})
        first, _ = brain._g9_copy_slice(pids)
        assert sorted(checked) == pids
        again, _ = brain._g9_copy_slice(pids)
        assert sorted(checked) == pids  # equal contents, other objects
        assert {p: a.state_dict() for p, a in again.items()} == {
            p: a.state_dict() for p, a in first.items()
        }
        factory = brain._g9_actors[pids[0]].factory
        good = factory["t_post_g"]
        # an equal number of another kind, and no number
        for bad in (int(good), math.nan, math.inf):
            factory["t_post_g"] = bad  # edited in place, in memory
            for _ in range(2):  # what was refused is not kept as checked
                with pytest.raises(pp.PosedRefused, match="source-bound grown read time"):
                    brain._g9_copy_slice(pids)
        factory["t_post_g"] = good
        brain._g9_copy_slice(pids)


def test_the_kept_binds_stay_few(monkeypatch):
    monkeypatch.setattr(pp, "posed_source", lambda value: None)
    monkeypatch.setattr(pp, "_BOUND", {})
    for k in range(300):
        pp._bind_checked({"op": "bind", "k": k})
    assert len(pp._BOUND) == 256
    pp._bind_checked({"op": "bind", "k": NS()})  # not plain values: checked, never kept
    assert len(pp._BOUND) == 256


@pytest.mark.pool
def test_the_door_reads_a_lesson_text_once_and_a_replay_still_checks_it(monkeypatch):
    read, real = [], pp.PosedActor._event_percept_check

    def counted(self, value):
        read.append(value["op"])
        return real(self, value)

    with _private_brain() as (brain, _):
        _, _, actor = _bind_event(brain, monkeypatch)
        monkeypatch.setattr(pp.PosedActor, "_event_percept_check", counted)
        _teach(brain, actor)
        rows = _sources()
        lessons = [r for r in rows if r["op"] in ("teach", "read")]
        assert read == [r["op"] for r in lessons] and lessons

        def refused(self, value):
            raise pp.PosedRefused("READER_CODE_PERCEPT: planted")

        monkeypatch.setattr(pp.PosedActor, "_event_percept_check", refused)
        with pytest.raises(Exception, match="READER_CODE_PERCEPT"):
            _teach(brain, actor)
        assert _sources() == rows and brain._r2_fault is None  # before the append
        with pytest.raises(pp.PosedRefused, match="READER_CODE_PERCEPT"):  # a replay's own way in
            actor.effect(lessons[0], event_id="a replay")

        def silent(self, stimulus):
            raise ValueError("EVENT_CODE: planted")

        before = actor.state_dict()
        with monkeypatch.context() as m:  # a held question is refused by name on its one reading
            m.setattr(type(actor.reader.learner), "encode", silent)
            with pytest.raises(pp.PosedRefused, match="READER_CODE_PERCEPT"):
                actor.read_held([[text, role, None] for text, role, _ in lessons[0]["turns"]])
        assert actor.state_dict() == before


def _born(uid):
    return {"kind": "unit", "origin": "born", "unit_id": uid}


def test_birth_records_go_on_from_the_last_row_and_a_doubled_birth_is_still_refused(tmp_path):
    lake = str(tmp_path / "lake.bin")
    store = GoalStore(lake, owner=True)
    own, given, real = NS(_g9_store=store), [], store.events_after

    def counted(seen):
        out = real(seen)
        given.append(len(out[2]))
        return out

    store.events_after = counted

    def records():
        got = Brain._g9_birth_records(own)
        assert got == {r["unit_id"]: r for r in store.events() if r.get("origin") == "born"}
        return sorted(got)

    store.append_event(_born(1))
    store.append_event(_born(2))
    assert records() == [1, 2] and given == [2]
    for k in range(3):  # a row that is no birth, as a lesson's
        store.append_event({"kind": "other", "n": k})
        assert records() == [1, 2]
    assert given == [2, 1, 1, 1]
    GoalStore(lake).append_event(_born(3))  # another writer's
    assert records() == [1, 2, 3] and given[-1] == 1
    records().append(9)
    Brain._g9_birth_records(own).pop(1)  # a caller's own dict
    assert records() == [1, 2, 3]
    store._cursor = 0  # the store folds from zero, as after a shortened file
    store.append_event(_born(4))
    assert records() == [1, 2, 3, 4] and given[-1] == 7
    store.append_event(_born(2))
    for _ in range(2):
        with pytest.raises(pp.PosedRefused, match="duplicate/malformed real birth"):
            Brain._g9_birth_records(own)
