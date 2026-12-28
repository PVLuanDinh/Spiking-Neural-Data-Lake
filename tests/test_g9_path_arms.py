"""G9 path arms: the reservoir and return hooks named in a posed problem's bind row.

Throwaway homes and G3's spent fixture seed 9900 only; no campaign seed is read.
"""

import copy
import json

import pytest
import test_module_home_isolation
from test_g9_posed_actor import _bind, _close_for_restart, _private_brain, _restart, _semantic
from test_one_grower_t6b import _owner, _pose_args

from snn_data_lake.growth.grown_code import segment_psp
from snn_data_lake.instruments import g9_path_arms as gp
from snn_data_lake.readout import inseparable_problem as ip
from snn_data_lake.readout import posed_problem as pp
from snn_data_lake.readout.taught_problems import PROBLEMS

_post_test_homes = test_module_home_isolation.post_test_homes

SEED, PID = 9900, "ii.xor"


def _posed(brain, path=None, epochs=8, run=True, weight=0.2):
    """`ii.xor` posed on the brain's own grower, with `path` in its bind row, and run."""
    problem, kw = _pose_args(brain)
    kw["teach_schedule"] = tuple(
        tuple(tuple(e) for e in epoch) for epoch in problem.teach_epochs(SEED, epochs)
    )
    for entry in kw["projections"].values():
        for row in entry["return"]:
            row["weight"] = weight
    if path is not None:
        kw["factory"]["path"] = path
    brain.grower.pose_taught(brain, problem, **kw)
    if run:
        brain.grower.run(PID)
    return brain._g9_actors[PID]


def _features(actor, pool=None):
    """The reader's lines for each taught text, on a reset copy of the pool."""
    pool = copy.deepcopy(actor.reader.drive._pool if pool is None else pool)
    out = {}
    for text in _texts():
        pool.reset_carriers()
        out[text] = actor._turn_features(pool, [(text, "probe", None)], 8.0, {})[0]
    return out


def _texts():
    return [e[-1].text for e in next(iter(PROBLEMS[PID].teach_epochs(SEED, 1)))]


def _teach(brain, k=0):
    actor = brain._g9_actors[PID]
    epoch = next(iter(PROBLEMS[PID].teach_epochs(SEED, 1)))
    brain.learn_part_d_episode(
        PID,
        epoch[k % len(epoch)],
        neuron_mask=[True] * len(actor.reader.learner.neurons),
        return_mask=[True] * (0 if actor.port is None else len(actor.port.rows)),
        return_neutered=False,
    )
    return brain._g9_actors[PID]


def _factory(**path):
    return {"path": path}


@pytest.mark.parametrize(
    "path",
    [
        None,
        {"hook": "reservoir"},
        {"hook": "reservoir", "change": "off"},
        {"hook": "return", "change": "removed"},
        {"hook": "return", "change": "off", "seed": 1},
        {"hook": "return", "change": "shuffled", "seed": 1},
        {"hook": "return", "change": "shuffled", "seed": 1, "block": 0},
        {"hook": "return", "change": "shuffled", "seed": 1, "block": 4.0},
    ],
)
def test_a_malformed_path_refuses(path):
    assert gp.check_path({"path": path})


def test_a_path_refuses_the_readers_it_does_not_cover():
    path = {"hook": "reservoir", "change": "removed"}
    assert gp.check_path({"path": path}) is None
    assert gp.check_path({"path": path, "composite": {}})
    assert gp.check_path({"path": path, "reader_code": pp.READER_CODE_VRLS})


def test_a1_reads_the_units_and_nothing_of_the_pool():
    from snn_data_lake.substrate import home

    with home.throwaway_home(), _owner() as brain:
        actor = _posed(brain, {"hook": "reservoir", "change": "removed"})
        assert actor.units
        lines = _features(actor)
        for text, got in lines.items():
            ranks, t_post = ip.ranks(text), actor.factory["t_post_g"]
            phi = segment_psp(actor.units, ranks, 8.0, t_post, afferents={})
            assert got[: len(phi)] == [float(p > 0) for p in phi]
            assert not any(got[len(phi) : -1]) and got[-1] == 1.0
        # another reservoir altogether: the reader sees no difference
        other = copy.deepcopy(actor.reader.drive._pool)
        other.w_in = -other.w_in[::-1]
        assert _features(actor, other) == lines
        # control: without the switch the same change of the pool reaches the reader
        actor.factory = {k: v for k, v in actor.factory.items() if k != "path"}
        assert _features(actor) != lines and _features(actor, other) != _features(actor)


def test_the_reservoir_sham_changes_nothing_and_the_planted_hook_does():
    from snn_data_lake.substrate import home

    got = {}
    for change in (None, "pass", "half"):
        path = change and {"hook": "reservoir", "change": change}
        with home.throwaway_home(), _owner() as brain:
            actor = _posed(brain, path)
            got[change] = _features(actor), [n.w for n in actor.reader.learner.neurons]
    assert got[None] == got["pass"] and got[None] != got["half"]


def test_a4_sends_no_answer_back_and_its_return_weights_never_move():
    from snn_data_lake.substrate import home

    heard = {}
    for change in (None, "pass", "half", "off"):
        path = change and {"hook": "return", "change": change}
        with home.throwaway_home(), _owner() as brain:
            _posed(brain, path)
            actor = _teach(brain)
            arrivals = actor._arrivals(False, ())
            weights = [r["weight"] for r in actor.factory["attachments"]]
            heard[change] = arrivals, list(actor.port.weights), weights
    assert not any(heard["off"][0].values()) and heard["off"][1] == heard["off"][2]
    # controls: with the return on, the same lessons send an answer and move a weight
    assert any(heard[None][0].values()) and heard[None][1] != heard[None][2]
    assert heard["pass"] == heard[None] and heard["half"] != heard[None]


def test_the_shuffled_return_sends_each_answer_once_and_later():
    block, factory, sent = 4, _factory(hook="return", change="shuffled", seed=7, block=4), []
    answers = [f"a{i}" for i in range(200)]
    for i, answer in enumerate(answers):
        out, held = gp.sent(factory, answer, i)
        factory = {**factory, "path_held": held}
        sent.append(out)
    assert sent[:block] == [None] * block
    assert all(a not in (None, b) for a, b in zip(sent[block:], answers[block:], strict=True))
    assert sorted(sent[block:] + factory["path_held"]) == sorted(answers)
    lags = {i - int(a[1:]) for i, a in enumerate(sent) if a}
    assert min(lags) >= 1 and len(lags) > 3  # the order is broken, not only delayed


def test_a4s_control_sends_other_answers_than_the_engines_own(monkeypatch):
    from snn_data_lake.growth.grown_code import GrownReturnPort
    from snn_data_lake.substrate import home

    real, log = GrownReturnPort.apply, []

    def apply(self, *, packet, neutered=False, **kw):
        log.append(None if neutered else packet[0])
        return real(self, packet=packet, neutered=neutered, **kw)

    path = {"hook": "return", "change": "shuffled", "seed": SEED, "block": 4}
    with home.throwaway_home(), _owner() as brain:
        _posed(brain, path)
        monkeypatch.setattr(GrownReturnPort, "apply", apply)
        held = list(brain._g9_actors[PID].factory["path_held"])
        assert len(held) == 4
        answers = iter(["GREET", "GOAL"] * 20)
        learner = type(brain._g9_actors[PID].reader.learner)
        monkeypatch.setattr(learner, "respond", lambda self, f, _a=answers: next(_a))
        for k in range(8):
            _teach(brain, k)
        assert len(log) == 8 and log[0] in held and None not in log
        assert log != ["GOAL"] * 8  # the engine's own answer after every lesson
        mark = brain._g9_actors[PID].factory["path_held"]
        brain._g9_actors[PID].read_held([[_texts()[0], "probe", None]])
        assert brain._g9_actors[PID].factory["path_held"] == mark  # a read sends nothing


@pytest.mark.pool  # boots a second brain in a fresh process
@pytest.mark.parametrize(
    "path",
    [
        {"hook": "reservoir", "change": "removed"},
        {"hook": "return", "change": "shuffled", "seed": 7, "block": 3},
    ],
)
def test_a_changed_path_survives_a_restart(path, monkeypatch):
    with _private_brain() as (brain, private):
        real = brain.bind_part_d_reader
        monkeypatch.setattr(brain, "bind_part_d_reader", lambda f: real({**f, "path": path}))
        _bind(brain)
        assert brain._flush_interaction_learner()
        for k in range(5):  # replayed from the journal, not from the checkpoint
            actor = _teach(brain, k)
        assert ("path_held" in actor.factory) == (path["change"] == "shuffled")
        expected = _semantic(brain)
        assert json.dumps(path, sort_keys=True) in json.dumps(expected["posed"], sort_keys=True)
        brain._r2_close("constructed_crash", RuntimeError("before checkpoint"))
        _close_for_restart(brain)
        restarted = _restart(private)
        assert restarted["fault"] is None
        assert restarted["semantic"] == expected


def test_the_live_home_refuses_a_changed_path(monkeypatch):
    from snn_data_lake.substrate import home

    with home.throwaway_home(), _owner() as brain:
        monkeypatch.setattr(type(brain), "_g9_on_live_home", lambda self: True)
        path = {"hook": "return", "change": "off"}
        with pytest.raises(Exception, match="_LIVE"):
            _posed(brain, path)
