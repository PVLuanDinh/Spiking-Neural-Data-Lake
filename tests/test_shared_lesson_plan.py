"""A bound plan holds each different lesson once in memory (Jan 2 2027).

Each list of a plan is walked at every run of Python's memory collector, which halts all threads. A
start left six copies of 411,201 lists for three problems."""

import copy
import json
import pickle

import pytest
from test_curiosity_pick import ONE, SEED, TWO, small  # noqa: F401
from test_g5_correction import WHO
from test_g9_posed_actor import _tamper_behaviour
from test_night_practice import OLD, _made, _night
from test_r2_replay_hydration import _close_for_restart
from test_relearn_posed import _plant

from snn_data_lake.engine.brain import Brain
from snn_data_lake.engine.learner_records import chat_snapshot, encode_carriers, share_plan
from snn_data_lake.instruments import shared_home as sh
from snn_data_lake.readout.interaction_learning import SpikingInteractionLearner, _encode_state
from snn_data_lake.substrate import home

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
    one, two = _factory(), _factory(7)
    was = copy.deepcopy((one, two))
    share_plan(one), share_plan(two)
    assert (one, two) == was and repr((one, two)) == repr(was)  # repr: 1, 1.0 and True are equal
    assert _lists(was[0]) == 40 + 200 and _lists(one) == 40 + 5
    a, b = one["engine_binding"]["schedule"], two["engine_binding"]["schedule"]
    assert not {id(x) for e in a for x in e} & {id(x) for e in b for x in e}  # none across problems


@pytest.mark.parametrize(
    "factory",
    [None, {}, {"engine_binding": None}, {"engine_binding": {"schedule": "scorer_v1"}},
     {"engine_binding": {"schedule": [1, 2]}}, {"engine_binding": (1,)}],
)  # fmt: skip
def test_what_holds_no_plan_is_left_alone(factory):
    was = copy.deepcopy(factory)
    share_plan(factory)
    assert factory == was
    for carriers in ({"a": factory}, {"a": {"factory": factory}}, {"a": None}, {}):
        assert encode_carriers(carriers) == _encode_state(carriers)


def test_a_bound_plan_refuses_every_edit_and_names_its_content():
    one, two = _factory(), _factory()
    plain = copy.deepcopy(one["engine_binding"]["schedule"])
    share_plan(one), share_plan(two)
    plan = one["engine_binding"]["schedule"]
    for part in (plan, plan[0], plan[0][0], plan[0][0][0]):
        for edit in (
            lambda x: x.append(1),
            lambda x: x.extend([1]),
            lambda x: x.insert(0, 1),
            lambda x: x.remove(x[0]),
            lambda x: x.pop(),
            lambda x: x.clear(),
            lambda x: x.sort(key=repr),
            lambda x: x.reverse(),
            lambda x: x.__setitem__(0, 1),
            lambda x: x.__setitem__(slice(0, 1), []),
            lambda x: x.__delitem__(0),
            lambda x: x.__iadd__([1]),
            lambda x: x.__imul__(2),
        ):
            with pytest.raises(TypeError, match="never edited"):
                edit(part)
        assert copy.deepcopy(part) is part and copy.copy(part) is part
    with pytest.raises(TypeError, match="never edited"):
        plan.digest = "0" * 64
    assert plan == plain and plan.digest == two["engine_binding"]["schedule"].digest
    share_plan(one)
    assert one["engine_binding"]["schedule"] is plan  # not made again
    for kind in KINDS[1:]:  # 1, 1.0 and True are equal, their digests are not
        other = _factory()
        other["engine_binding"]["schedule"][0][0] = copy.deepcopy(kind)
        share_plan(other)
        assert other["engine_binding"]["schedule"].digest != plan.digest


@pytest.mark.parametrize("shared", [False, True])
def test_the_saved_text_of_the_carriers_is_the_same_to_the_byte(shared):
    carriers = {
        "a": {"factory": _factory(), "clock": 1.5},
        "b": None,
        "c": {"factory": _factory(3)},
    }
    plain = json.dumps(_encode_state(carriers))
    if shared:
        for c in ("a", "c"):
            share_plan(carriers[c]["factory"])
    was = copy.deepcopy(carriers)
    got = encode_carriers(carriers)
    assert json.dumps(got) == plain  # the order of the keys too
    assert repr(carriers) == repr(was)


def test_a_plan_is_pickled_as_the_plain_list():
    factory = _factory()
    share_plan(factory)
    plan = pickle.loads(pickle.dumps(factory))["engine_binding"]["schedule"]
    assert type(plan) is list and repr(plan) == repr(_factory()["engine_binding"]["schedule"])


def test_the_chat_learner_is_written_out_as_before_with_a_bound_plan_in_it():
    chat = SpikingInteractionLearner(["A", "B"], 4)
    chat._g9_carriers = {"a": {"factory": _factory(), "clock": 1.5}, "b": None}
    was = json.dumps(chat._snapshot())  # the plans can still be edited: the learner's own way
    assert json.dumps(chat_snapshot(chat)) == was
    share_plan(chat._g9_carriers["a"]["factory"])
    held = chat._g9_carriers
    with pytest.raises(ValueError, match="unsupported checkpoint value"):  # never left out unsaid
        chat.state_dict()
    assert json.dumps(chat_snapshot(chat)) == was and chat._g9_carriers is held
    assert json.dumps(chat_snapshot(chat)["state"]) == json.dumps(json.loads(was)["state"])


def test_a_bad_number_in_a_plan_is_still_refused():
    factory = _factory()
    factory["engine_binding"]["schedule"][3][1] = [["a", "x", float("nan")]]
    with pytest.raises(ValueError, match="non-finite"):
        encode_carriers({"a": {"factory": factory}})


def test_no_plan_is_edited_by_a_night_a_correction_a_restart_or_a_relearning(small, monkeypatch):  # noqa: F811
    """Reviewer B, 2027-01-02: equal lessons are one object, so one edit would reach them all."""

    bound, real = {}, Brain.bind_part_d_reader

    def bind(self, factory):  # the plan's text before its first lesson
        bound[factory["problem_id"]] = repr(factory["engine_binding"]["schedule"])
        return real(self, factory)

    def same(brain):
        made = brain.brain._ixn._g9_carriers
        for pid in (ONE, TWO):
            plan = brain._g9_actors[pid].factory["engine_binding"]["schedule"]
            assert repr(plan) == bound[pid]
            assert made[pid]["factory"]["engine_binding"]["schedule"] is plan
            assert _lists({"engine_binding": {"schedule": plan}}) <= len(plan) + 32

    monkeypatch.setattr(Brain, "bind_part_d_reader", bind)
    _plant(monkeypatch)
    with home.throwaway_home():
        brain = _made(sh.night_practice([ONE, TWO], SEED, **OLD))
        try:
            _night(brain), _night(brain)
            assert brain._g9_actors[TWO].reader.solved is not None
            same(brain)
            turns = brain._g9_actors[TWO].saved_episodes()[0]
            labels = brain._g9_actors[TWO].reader.labels
            new = next(x for x in labels if x != brain._g9_actors[TWO].read_held(turns))
            row = brain.correct_posed(TWO, turns, new, **WHO)
            assert row["op"] in ("correct", "correct_held")
            same(brain)
            assert brain._flush_interaction_learner()
            _close_for_restart(brain)
            _tamper_behaviour(ONE)
            brain = _made(None)
            assert list(brain._g9_refused) == [ONE] and brain._r2_fault is None
            brain.relearn_posed(ONE)
            assert not brain._g9_refused
            same(brain)
        finally:
            brain.close()
