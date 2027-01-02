"""The saved learner holds each different lesson of a bound plan once (Dec 28 2026).

A solved full-size problem took 9.2 MB in every save, 8.5 MB of it one plan of 204,800 lessons of
128 kinds. The packed form lives in the file only: what a restart gets back is the plan itself."""

import copy
import json

import pytest

from snn_data_lake.engine.learner_records import (
    pack_plan,
    pack_plans,
    unpack_plan,
    unpack_plans,
)
from snn_data_lake.readout.interaction_learning import _encode_state, _merge_state


def _lesson(i, label="GOAL"):
    return [[f"awl bee {i}", "probe", label]]


def _plan(kinds, epochs):
    return [[_lesson((i * 7 + e) % kinds) for i in range(kinds)] for e in range(epochs)]


@pytest.mark.parametrize(
    "plan",
    [
        [],
        [[]],
        _plan(5, 3),
        [_plan(5, 1)[0], [], [_lesson(1)]],  # epochs of different length
        _plan(256, 2),  # the last size with one byte a lesson
        _plan(257, 2),
        [[[["a", "x", 1]], [["a", "x", 1.0]], [["a", "x", True]], [["a", "x", None]]]],
        [[[("a", "x", "é")], [["a", "x", "é"]]]],  # a tuple is not a list
    ],
)
def test_a_packed_plan_comes_back_as_it_was(plan):
    packed = json.loads(json.dumps(pack_plan(_encode_state(plan)), sort_keys=True))
    back = _merge_state(None, unpack_plan(packed))
    assert back == plan and repr(back) == repr(plan)  # repr: 1, 1.0 and True are equal


@pytest.mark.parametrize(
    "change",
    [
        {"order": "AAE"},  # not base64
        {"order": "AAEC"},  # too short
        {"order": 3},
        {"items": [_lesson(0)]},  # a lesson that is not there
        {"items": {}},
        {"sizes": [5, 5, 4]},
        {"sizes": [5, 5, 6, -1]},
        {"sizes": [5, 5, 5.0]},
        {"extra": 1},
    ],
)
def test_a_damaged_packed_plan_is_refused(change):
    packed = {**pack_plan(_encode_state(_plan(5, 3))), **change}
    with pytest.raises(ValueError):
        unpack_plan(packed)


def test_a_carrier_that_holds_no_plan_is_left_alone():
    """A refused carrier is kept as it was saved, whatever it holds."""

    def bound(schedule):
        return {"factory": {"engine_binding": {"schedule": schedule}}}

    carriers = {
        "a": None,
        "b": [1],
        "c": {"factory": None},
        "d": {"factory": {"engine_binding": None}},
        "e": {"factory": {"engine_binding": {}}},
        "f": bound("scorer_v1"),
        "g": bound([1, 2]),
        "h": {"factory": {"engine_binding": (1,)}},
    }
    encoded = _encode_state(carriers)
    before = copy.deepcopy(encoded)
    pack_plans(encoded)
    unpack_plans(encoded)
    assert encoded == before
    encoded = _encode_state({"p": bound(_plan(5, 3)), **carriers})
    full = copy.deepcopy(encoded)
    unpack_plans(encoded)  # a plan written out in full stays as it is
    assert encoded == full
    pack_plans(encoded)
    assert encoded != full
    unpack_plans(encoded)
    assert encoded == full
    for nothing in (None, [], {}, {"items": None}):  # the loader refuses these by its own rules
        unpack_plans(nothing)


@pytest.mark.pool
def test_a_restart_gets_the_plan_back_and_an_old_file_still_opens(monkeypatch):
    from test_g3_growth_fix import _brain, _grown, _teach

    from snn_data_lake.engine import learner_records
    from snn_data_lake.substrate import home

    def saved():
        rec = home.load_state("interaction_learner.json")
        node = rec["tree"]["attrs"]["_g9_carriers"]["items"]["c1d"]
        for name in ("factory", "engine_binding"):
            node = node["items"][name]
        return rec, node["items"]["schedule"]

    def look(b):
        assert not b._g9_refused
        return json.dumps(b._g9_actors["c1d"].state_dict(bind=True), sort_keys=True)

    with home.throwaway_home():
        b = _brain()
        _grown(b)
        _teach(b)
        before, plan = look(b), b._g9_actors["c1d"].factory["engine_binding"]["schedule"]
        plan = json.loads(json.dumps(plan))  # a plain list: `_encode_state` refuses a bound one
        with monkeypatch.context() as older:
            older.setattr(learner_records, "pack_plans", lambda carriers: None)
            assert b._flush_interaction_learner()
        full, written = saved()
        assert written == _encode_state(plan)
        assert b._flush_interaction_learner()
        packed, written = saved()
        sizes = [len(json.dumps(rec, sort_keys=True)) for rec in (full, packed)]
        assert b.state()["learner_saved_bytes"] == sum(sizes)
        assert b._flush_interaction_learner()  # nothing new: nothing written, nothing counted
        assert b.state()["learner_saved_bytes"] == sum(sizes) and sizes[1] < sizes[0]
        assert written == pack_plan(_encode_state(plan)) and look(b) == before
        b.close()
        for rec in (packed, full):
            home.save_state("interaction_learner.json", rec)
            b = _brain()
            try:
                assert look(b) == before
            finally:
                b.close()
        assert saved()[1] == written  # the restart from the old file wrote the small form
