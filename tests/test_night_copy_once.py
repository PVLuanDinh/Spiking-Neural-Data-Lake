"""A night step writes the posed carriers out once per map, and its digest keeps its bytes."""

import copy

import pytest

import snn_data_lake.readout.interaction_learning as il
import snn_data_lake.substrate.learner_events as le
from snn_data_lake.readout.interaction_learning import SpikingInteractionLearner

CARRIERS = {
    "gs.b": {"schema": "x", "mask": [True, False] * 50, "w": [0.1, -2.5e-17], "ids": ("a", 1)},
    "gs.a": {'quote " and ~the posed carriers': None, "deep": [{"k": [1, 2]}]},
}


@pytest.fixture
def learner():
    out = SpikingInteractionLearner(("A", "B"), 8, seed=3)
    out._g9_carriers = copy.deepcopy(CARRIERS)
    return out


def _whole(learner):
    return le._sha(le._state_without_counters(learner))


def test_the_digest_is_the_whole_states_own(learner):
    for _ in range(2):
        assert le.sleep_digests(learner, None)["weights_digest"] == _whole(learner)
        learner._cursor = (4, 2)  # the place in the journal moves at every step
    learner.neurons[0].w[0] += 1e-9
    assert le.sleep_digests(learner, None)["weights_digest"] == _whole(learner)
    learner._g9_carriers = {**learner._g9_carriers, "gs.c": {"w": [3.0]}}  # a publish: a new map
    assert le.sleep_digests(learner, None)["weights_digest"] == _whole(learner)
    learner._g9_carriers = {}
    assert le.sleep_digests(learner, None)["weights_digest"] == _whole(learner)


def test_the_carriers_are_written_out_once_per_map(learner, monkeypatch):
    seen, real = [], il._encode_state

    def encode(obj):
        seen.append(obj is learner._g9_carriers)
        return real(obj)

    monkeypatch.setattr(il, "_encode_state", encode)
    for _ in range(3):
        le.sleep_digests(learner, None)
    assert sum(seen) == 1


def test_a_rollback_brings_the_same_carriers_back(tmp_path, monkeypatch):
    monkeypatch.setenv("NORD_HOME", str(tmp_path))
    from snn_data_lake.engine.brain import make_brain

    b = make_brain(seed=0, persist=True)
    ixn = b.brain._ixn
    ixn._g9_carriers = carriers = copy.deepcopy(CARRIERS)
    before = _whole(ixn)
    saved = b._r2_snapshot(ixn)
    assert saved["carriers"] is carriers and ixn._g9_carriers is carriers
    ixn.neurons[0].w[0] += 0.5
    ixn._g9_carriers = {}
    b._r2_restore(ixn, saved)
    assert ixn._g9_carriers is carriers and _whole(ixn) == before
