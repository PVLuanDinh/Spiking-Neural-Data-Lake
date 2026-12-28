"""G9 path arms: the reservoir and return hooks named in a posed problem's bind row.

Throwaway homes and G3's spent fixture seed 9900 only; no campaign seed is read.
"""

import copy
import json

import numpy as np
import pytest
import test_module_home_isolation
from test_g9_posed_actor import (
    _bind,
    _close_for_restart,
    _private_brain,
    _restart,
    _saved_one_actor,
    _semantic,
)
from test_one_grower_t6b import _owner, _pose_args

from snn_data_lake.growth.grown_code import segment_psp
from snn_data_lake.instruments import g9_path_arms as gp
from snn_data_lake.instruments.g9_arms import G9Arm, G9ArmRefused
from snn_data_lake.instruments.g9_recut_run import run_row
from snn_data_lake.instruments.growth_confirm import RETURN_LABEL
from snn_data_lake.readout import inseparable_problem as ip
from snn_data_lake.readout import posed_path as path_of
from snn_data_lake.readout import posed_problem as pp
from snn_data_lake.readout.taught_problems import PROBLEMS, Turn
from snn_data_lake.substrate import home
from snn_data_lake.substrate.binlog import unpack_episode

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
        {"hook": ["reservoir"], "change": "removed"},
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
    assert path_of.check_path({"path": path})


def test_a_path_refuses_the_readers_it_does_not_cover():
    path = {"hook": "reservoir", "change": "removed"}
    assert path_of.check_path({"path": path}) is None
    assert path_of.check_path({"path": path, "composite": {}})
    assert path_of.check_path({"path": path, "reader_code": pp.READER_CODE_VRLS})


def test_a1_reads_the_units_and_nothing_of_the_pool():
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
    got = {}
    for change in (None, "pass", "half"):
        path = change and {"hook": "reservoir", "change": change}
        with home.throwaway_home(), _owner() as brain:
            actor = _posed(brain, path)
            got[change] = _features(actor), [n.w for n in actor.reader.learner.neurons]
    assert got[None] == got["pass"] and got[None] != got["half"]


def test_a4_sends_no_answer_back_and_its_return_weights_never_move():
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
        out, held = path_of.sent(factory, answer, i)
        factory = {**factory, "path_held": held}
        sent.append(out)
    assert sent[:block] == [None] * block
    assert all(a not in (None, b) for a, b in zip(sent[block:], answers[block:], strict=True))
    assert sorted(sent[block:] + factory["path_held"]) == sorted(answers)
    lags = {i - int(a[1:]) for i, a in enumerate(sent) if a}
    assert min(lags) >= 1 and len(lags) > 3  # the order is broken, not only delayed


def test_a4s_control_sends_other_answers_than_the_engines_own(monkeypatch):
    from snn_data_lake.growth.grown_code import GrownReturnPort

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
        {"hook": "weights", "change": "random", "seed": 7, "units": 5},
        {"hook": "weights", "change": "brain", "w": [[0.1 * (i + 1)] * 64 for i in range(3)]},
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
        for _ in range(2):
            restarted = _restart(private)
            assert restarted["fault"] is None
            assert restarted["semantic"] == expected


def _bind_path(brain, monkeypatch, **fields):
    real, path = brain.bind_part_d_reader, {"hook": "return", "change": "off"}
    changed = lambda f: real({**f, "path": path, **fields})  # noqa: E731
    monkeypatch.setattr(brain, "bind_part_d_reader", changed)


@pytest.mark.pool
def test_the_live_home_refuses_a_changed_path(monkeypatch):
    with _private_brain() as (brain, _):
        band = pp.canonical_out_w_max(len(brain.brain._ixn.responses), 0)
        live = {"reader_band": {"form": pp.READER_BAND_FORM, "w_max": band}}
        _bind_path(brain, monkeypatch, reader_teach=pp.READER_TEACH_RULE, **live)
        monkeypatch.setattr(type(brain), "_g9_on_live_home", lambda self: True)
        with pytest.raises(pp.PosedRefused, match="G9_PATH_LIVE"):
            _bind(brain)
        assert PID not in brain._g9_actors


@pytest.mark.pool
def test_a_changed_path_replayed_on_the_live_home_is_refused(monkeypatch):
    """The journaled bind row replayed onto an empty registry, as the boot does."""
    with _private_brain() as (brain, _):
        _bind_path(brain, monkeypatch)
        _bind(brain)
        rows = [unpack_episode(r[1:]) for r in home._log().replay() if r[:1] == home._T_EPISODE]
        event = [e for e in rows if e["kind"] == "posed_problem"][-1]
        assert json.loads(event["source"])["op"] == "bind"
        monkeypatch.setattr(type(brain), "_g9_on_live_home", lambda self: True)
        actors = {}
        with pytest.raises(pp.PosedRefused, match="G9_PATH_LIVE"):
            brain._g9_replay_event(brain.brain._ixn, actors, event, False)
        assert actors == {}


@pytest.mark.pool
def test_a_saved_changed_path_is_refused_alone_on_the_live_home(monkeypatch):
    from snn_data_lake.engine.brain import Brain, make_brain

    with _private_brain() as (brain, _):
        _bind_path(brain, monkeypatch)
        _saved_one_actor(brain)
        monkeypatch.setattr(Brain, "_g9_on_live_home", lambda self: True)
        again = make_brain(seed=0, persist=True)
        try:
            entry = again._g9_refused[PID]
            assert PID not in again._g9_actors
            assert entry["reason"].startswith("G9_PATH_LIVE") and entry["carrier"]
        finally:
            again.close()


# ---- the transport arms, through `g9_arms` (c1d: the arms' own problem) ------------

C1D, EPOCHS = "c1d", 2


def _percept_units(brain, seed=0):
    """Real percept units on the brain's own grower; a fresh brain has none."""
    import torch

    from snn_data_lake.growth.ng_snn import NGSNN

    texts = [e[-1] for e in next(iter(PROBLEMS[C1D].teach_epochs(SEED, 1)))]
    x = torch.tensor(np.stack([path_of.code(t.text) for t in texts]), dtype=torch.float32)
    y = torch.tensor([int(t.label == texts[0].label) for t in texts])
    model = NGSNN(seed=seed, device="cpu", l_max=12)
    model.fit(x, y)
    brain.neuro._model = model
    return model


def _c1d_pose(brain, problem, arm_id):
    kw = _pose_args(brain)[1]
    kw["factory"]["problem_id"] = problem.id
    kw["teach_schedule"] = tuple(
        tuple(tuple(e) for e in epoch) for epoch in problem.teach_epochs(SEED, 15)
    )
    return kw


def _bound(brain, arm_id, pid=C1D):
    """`arm_id`'s pose on the brain, and two epochs of its lessons with no unit born."""
    kw = G9Arm(arm_id, pose=_c1d_pose, sleep_ticks=3)._pose(brain, PROBLEMS[pid])
    brain.grower.pose_taught(brain, PROBLEMS[pid], **kw)
    for epoch in kw["teach_schedule"][:EPOCHS]:
        for episode in epoch:
            _lesson(brain, pid, episode)
    return kw


def _lesson(brain, pid, episode):
    actor = brain._g9_actors[pid]
    brain.learn_part_d_episode(
        pid,
        tuple(Turn(*t) for t in episode),
        neuron_mask=[True] * len(actor.reader.learner.neurons),
        return_mask=[True] * (0 if actor.port is None else len(actor.port.rows)),
        return_neutered=False,
    )


def _held(brain, pid=C1D):
    """The problem's answers and drives on its kept texts, on a fork of THE reservoir."""
    actor = brain._g9_actors[pid]
    return actor.held_output(
        [[[t.text, t.role, None] for t in e] for e in PROBLEMS[pid].episodes(SEED, "future")]
    )


def _two_attempts(monkeypatch):
    """Real lessons and real growth, ended after the second attempt whatever its check says."""
    from snn_data_lake.growth.growth_loop import CanonicalGrowthAdapter

    real, done = CanonicalGrowthAdapter.attempt, []

    def attempt(self, epochs):
        real(self, epochs)
        done.append(epochs)
        return len(done) >= 2

    monkeypatch.setattr(CanonicalGrowthAdapter, "attempt", attempt)


def _checked(brain, arm_id, kw):
    return gp.CONTROLS[arm_id].check(brain, C1D, kw)


def test_a_brain_with_no_percept_units_refuses_every_transport_arm():
    with home.throwaway_home(), _owner() as brain:
        for arm_id in ("A0c", "A3c", "A0a", "A3a", "A3a-rand"):
            with pytest.raises(G9ArmRefused, match=f"^G9_{arm_id}_NO_UNITS"):
                G9Arm(arm_id, pose=_c1d_pose, sleep_ticks=3)._pose(brain, PROBLEMS[C1D])


def test_a4_refuses_a_pose_whose_return_never_fires():
    """The signed pose: one return row per unit, from the label no problem teaches."""

    def pose(brain, problem, arm_id):
        kw = _c1d_pose(brain, problem, arm_id)
        for entry in kw["projections"].values():
            entry["return"] = [{"source": RETURN_LABEL, "sign": 1, "weight": 0.2, "delay": 0}]
        return kw

    with home.throwaway_home(), _owner() as brain:
        for arm_id in ("A4", "A4-shuf"):
            with pytest.raises(G9ArmRefused, match=f"^G9_{arm_id}_NO_RETURN"):
                G9Arm(arm_id, pose=pose, sleep_ticks=3)._pose(brain, PROBLEMS[C1D])


def test_the_copied_weights_drive_the_problems_fork_and_never_the_reservoir():
    got, encoders = {}, {}
    for arm_id in ("A0", "A0c", "A3c"):
        with home.throwaway_home(), _owner() as brain:
            model = _percept_units(brain)
            before = brain.reservoir.w_in.copy()
            kw = _bound(brain, arm_id)
            assert np.array_equal(brain.reservoir.w_in, before)
            got[arm_id] = _held(brain)
            encoders[arm_id] = brain._g9_actors[C1D].reader.drive._pool.w_in.copy()
            if arm_id == "A0":
                assert np.array_equal(encoders["A0"], before)
                continue
            units = len(model.W)
            assert _checked(brain, arm_id, kw)["units"] == units
            # the percept grower grows on: the bound problem keeps the weights it was posed with
            _percept_units(brain, seed=1)
            assert not np.array_equal(brain.neuro._model.W[0], model.W[0])
            assert _held(brain) == got[arm_id]
            assert _checked(brain, arm_id, kw)["units"] == units
            # planted: a fork that lost the change is refused by name
            brain._g9_actors[C1D].reader.drive._pool.w_in = before.copy()
            with pytest.raises(G9ArmRefused, match="^G9_WEIGHTS_NOT_CARRIED"):
                _checked(brain, arm_id, kw)
    w = model.W.double().numpy()
    cosine = (encoders["A0c"][:units] * w).sum(1) / np.linalg.norm(w, axis=1)
    assert np.allclose(cosine, np.linalg.norm(encoders["A0c"][:units], axis=1))  # same directions
    assert np.allclose(
        np.linalg.norm(encoders["A3c"][:units], axis=1),
        np.linalg.norm(encoders["A0c"][:units], axis=1),
    )
    assert not np.allclose(encoders["A3c"][:units], encoders["A0c"][:units])
    assert np.array_equal(encoders["A3c"][units:], encoders["A0c"][units:])
    assert len({json.dumps(v) for v in got.values()}) == 3  # each arm reads its own drives


def test_the_units_rates_drive_the_pool_and_the_shuffle_breaks_their_label():
    got = {}
    for arm_id in ("A0", "A0a", "A3a"):
        with home.throwaway_home(), _owner() as brain:
            model = _percept_units(brain)
            kw = _bound(brain, arm_id)
            got[arm_id] = _held(brain)
            if arm_id == "A0":
                continue
            row, path = _checked(brain, arm_id, kw), kw["factory"]["path"]
            assert row["units"] == len(model.W) and row["distinct"] > 1
            for text in {e[0][0] for e in kw["teach_schedule"][0]}:  # the units' own rates
                assert np.allclose(path_of.rates(path, text)[: len(model.W)], _rates(model, text))
            if arm_id == "A3a":
                assert abs(row["kept_label"] - row["chance"]) <= gp.CHANCE_SLACK
                actor = brain._g9_actors[C1D]
                texts = sorted({e[0][0] for e in kw["teach_schedule"][0]})
                n = len(texts)
                for epoch in range(EPOCHS):  # each epoch drives with the same texts, rearranged
                    heard = [path_of.heard_text(actor.factory, t, epoch * n) for t in texts]
                    assert sorted(heard) == texts
                    assert all(a != b for a, b in zip(heard, texts, strict=True))
                first = [path_of.heard_text(actor.factory, t, 0) for t in texts]
                assert first != [path_of.heard_text(actor.factory, t, n) for t in texts]
                with pytest.raises(ValueError, match="^G9_A3A_TEXT"):
                    actor.read_held([["a text on no list", "probe", None]])
    assert len({json.dumps(v) for v in got.values()}) == 3


def _rates(model, text):
    import torch

    x = torch.tensor(path_of.code(text), dtype=torch.float32)[None]
    return model._rates(x, model.W, model.b)[0].numpy()


def test_a_transported_problem_leaves_an_older_problem_alone():
    with home.throwaway_home(), _owner() as brain:
        _percept_units(brain)
        actor = _posed(brain, run=False)
        for k in range(4):
            _teach(brain, k)
        before = _held(brain, PID)
        assert "path" not in actor.factory
        kw = G9Arm("A0c", pose=_c1d_pose, sleep_ticks=3)._pose(brain, PROBLEMS[C1D])
        actor = pp.PosedActor(
            kw["factory"], brain._g9_birth_records(), brain._reservoir_of
        )  # a second problem on one brain is not posable yet (BETA unset): its reader alone
        assert not np.array_equal(actor.reader.drive._pool.w_in, brain.reservoir.w_in)
        assert _held(brain, PID) == before


@pytest.mark.parametrize("arm_id", ["A1", "A4", "A4-shuf", "A0c", "A3c", "A0a", "A3a", "A3a-rand"])
def test_every_arm_teaches_grows_and_passes_its_own_check(arm_id, monkeypatch):
    _two_attempts(monkeypatch)
    with home.throwaway_home(), _owner() as brain:
        _percept_units(brain)
        arm = G9Arm(arm_id, pose=_c1d_pose, sleep_ticks=3)
        arm.teach(brain, C1D)
        row = arm.taught[0]["control"]
        assert row["change"] == brain._g9_actors[C1D].factory["path"]["change"]
        assert brain._g9_actors[C1D].units


@pytest.mark.pool  # spawns a brain child per arm
@pytest.mark.parametrize("arm_id", ["A1", "A4-shuf", "A0c", "A3a"])
def test_every_kind_of_path_reads_the_same_in_a_fresh_process(arm_id, monkeypatch):
    """`run_row` voids a child that does not boot back to the saved state."""
    _two_attempts(monkeypatch)
    told = []

    def pose(brain, problem, arm):
        if not told:
            _percept_units(brain)
        return _c1d_pose(brain, problem, arm)

    class Arm(G9Arm):
        def sleep(self, brain):  # the answers before the restart, and after a real sleep
            told.append(_held(brain))
            super().sleep(brain)
            assert _held(brain) == told[-1]

    row = run_row((C1D,), Arm(arm_id, pose=pose, sleep_ticks=3), seed=SEED)
    assert row["void"] is None
    assert row["reads"][0]["answers"] == [answer for answer, _ in told[-1]]


@pytest.mark.parametrize(
    ("arm_id", "name", "does_nothing", "refusal"),
    [
        ("A1", "pool_read", lambda f, read, *a: read(), "G9_A1_RESERVOIR"),
        ("A4", "return_off", lambda f: False, "G9_A4_RETURNED"),
        ("A4-shuf", "sent", lambda f, answer, lesson: (answer, None), "G9_A4-shuf_UNSENT"),
        ("A0c", "carried", lambda f, pool: pool, "G9_WEIGHTS_NOT_CARRIED"),
        ("A3c", "carried", lambda f, pool: pool, "G9_WEIGHTS_NOT_CARRIED"),
        ("A0a", "pool_read", lambda f, read, *a: read(), "G9_DRIVE_UNCHANGED"),
        ("A3a", "pool_read", lambda f, read, *a: read(), "G9_DRIVE_UNCHANGED"),
        ("A3a", "heard_text", lambda f, text, lesson: text, "G9_A3A_LABELS"),
    ],
)
def test_an_arm_whose_switch_does_nothing_refuses(monkeypatch, arm_id, name, does_nothing, refusal):
    monkeypatch.setattr(path_of, name, does_nothing)
    _two_attempts(monkeypatch)
    with home.throwaway_home(), _owner() as brain:
        _percept_units(brain)
        with pytest.raises(G9ArmRefused, match=f"^{refusal}"):
            G9Arm(arm_id, pose=_c1d_pose, sleep_ticks=3).teach(brain, C1D)


@pytest.mark.parametrize("arm_id", ["A0a", "A3a", "A3a-rand"])
def test_a_drive_at_the_wrong_scale_refuses(monkeypatch, arm_id):
    with home.throwaway_home(), _owner() as brain:
        _percept_units(brain)
        kw = _bound(brain, arm_id)
        _checked(brain, arm_id, kw)
        for name, refusal in (("rates", "G9_RATES_WRONG"), ("_input", "G9_DRIVE_WRONG")):
            real = getattr(path_of, name)
            with monkeypatch.context() as m:
                m.setattr(path_of, name, lambda *a, real=real: 3 * real(*a))
                with pytest.raises(G9ArmRefused, match=f"^{refusal}"):
                    _checked(brain, arm_id, kw)


def test_the_random_units_are_the_brains_with_their_weights_shuffled():
    paths, heard, rows = {}, {}, {}
    for arm_id in ("A0a", "A3a-rand"):
        with home.throwaway_home(), _owner() as brain:
            _percept_units(brain)
            kw = _bound(brain, arm_id)
            rows[arm_id] = _checked(brain, arm_id, kw)
            paths[arm_id], heard[arm_id] = kw["factory"]["path"], _held(brain)
            if arm_id == "A3a-rand":  # planted: the brain's own units under the control's name
                actor = brain._g9_actors[C1D]
                actor.factory["path"] = kw["factory"]["path"] = paths["A0a"]
                with pytest.raises(G9ArmRefused, match="^G9_A3A_RAND_NOT_SHUFFLED"):
                    _checked(brain, arm_id, kw)
    own, drawn = (np.array(paths[a].pop("w")) for a in ("A0a", "A3a-rand"))
    assert paths["A0a"] == paths["A3a-rand"]  # the same biases and constants
    assert np.array_equal(np.sort(own, axis=1), np.sort(drawn, axis=1))
    assert rows["A3a-rand"]["own_mean_rate"] == rows["A0a"]["mean_rate"] > 0
    assert not np.allclose(own, drawn) and heard["A0a"] != heard["A3a-rand"]


def test_random_units_that_never_fire_are_scored_and_not_refused():
    with home.throwaway_home(), _owner() as brain:
        _percept_units(brain).v_th = 1e9
        row = _checked(brain, "A3a-rand", _bound(brain, "A3a-rand"))
        assert row["distinct"] == 1 and row["mean_rate"] == 0.0
