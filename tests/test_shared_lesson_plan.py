"""A bound plan holds each different lesson once in memory (Jan 2 2027).

Each list of a plan is walked at every run of Python's memory collector, which halts all threads. A
start left six copies of 411,201 lists for three problems."""

import copy
import json

import pytest

from snn_data_lake.engine.learner_records import encode_carriers, share_plan
from snn_data_lake.readout.interaction_learning import _encode_state

KINDS = [
    [["a", "x", 1]],
    [["a", "x", 1.0]],
    [["a", "x", True]],
    [["a", "x", None]],
    [["b", "x", "é"]],
]


def _factory(epochs=40):
    plan = [[copy.deepcopy(KINDS[(i * 3 + e) % 5]) for i in range(5)] for e in range(epochs)]
    return {"problem_id": "p", "engine_binding": {"schedule": plan, "projections": {"k": (1, 2)}}}


def _lists(factory):
    plan = factory["engine_binding"]["schedule"]
    return len({id(x) for x in plan} | {id(x) for e in plan for x in e})


def test_a_shared_plan_says_the_same_with_few_lists():
    one, two, kinds = _factory(), _factory(7), {}
    was = copy.deepcopy((one, two))
    share_plan(one, kinds), share_plan(two, kinds)
    assert (one, two) == was and repr((one, two)) == repr(was)  # repr: 1, 1.0 and True are equal
    assert _lists(was[0]) == 40 + 200 and _lists(one) == 40 + 5
    a, b = one["engine_binding"]["schedule"], two["engine_binding"]["schedule"]
    assert {id(x) for e in a for x in e} == {id(x) for e in b for x in e}


@pytest.mark.parametrize(
    "factory",
    [None, {}, {"engine_binding": None}, {"engine_binding": {"schedule": "scorer_v1"}},
     {"engine_binding": {"schedule": [1, 2]}}, {"engine_binding": (1,)}],
)  # fmt: skip
def test_what_holds_no_plan_is_left_alone(factory):
    was = copy.deepcopy(factory)
    share_plan(factory, {})
    assert factory == was
    for carriers in ({"a": factory}, {"a": {"factory": factory}}, {"a": None}, {}):
        assert encode_carriers(carriers) == _encode_state(carriers)


@pytest.mark.parametrize("shared", [False, True])
def test_the_saved_text_of_the_carriers_is_the_same_to_the_byte(shared):
    carriers = {
        "a": {"factory": _factory(), "clock": 1.5},
        "b": None,
        "c": {"factory": _factory(3)},
    }
    if shared:
        for c in ("a", "c"):
            share_plan(carriers[c]["factory"], {})
    was = copy.deepcopy(carriers)
    got = encode_carriers(carriers)
    assert json.dumps(got) == json.dumps(_encode_state(carriers))  # the order of the keys too
    assert repr(carriers) == repr(was)


def test_a_bad_number_in_a_plan_is_still_refused():
    factory = _factory()
    factory["engine_binding"]["schedule"][3][1] = [["a", "x", float("nan")]]
    with pytest.raises(ValueError, match="non-finite"):
        encode_carriers({"a": {"factory": factory}})
