"""P4b part 2: what a saved record is bound to, the bounds of its values, and what a refused arm
record takes with it. Proposed by reviewer C for PR 180: each assert turns red on one planted fault
that the restart test lets through."""

import copy

import pytest

from snn_data_lake.engine.brain import PROTOTYPES_STATE, REFUSED_PREFIX, _record_id, make_brain
from snn_data_lake.substrate.home import load_state, named_states, save_state


def _tell(brain):
    """A chat in which the person saw the first move and not the second."""
    brain._tom_update("I put the ball in the basket")
    brain._tom_update("you moved the ball to the box while I was away")


@pytest.fixture(scope="module")
def lived(tmp_path_factory):
    pytest.importorskip("torch")
    with pytest.MonkeyPatch.context() as mp:
        mp.setenv("NORD_HOME", str(tmp_path_factory.mktemp("bindings")))
        brain = make_brain(seed=7, persist=True)
        for i in range(60):
            brain.tick()
            if i == 20:
                brain.brain.tick(dict(brain._safe_ctx(), distance=0.0))
        _tell(brain)
        brain._flush_prototypes()
        yield brain, load_state(PROTOTYPES_STATE)


def _load(brain, saved, name, rec):
    return brain._learner_records.load(name, rec, _record_id(saved["arm"]))


@pytest.mark.parametrize(
    ("name", "key"),
    [
        ("arm_gains", "arm"),
        ("attention", "encoder"),
        ("percept_readout", "encoder"),
        ("percept_surprise", "encoder"),
        ("policy", "actions"),
        ("policy", "drives"),
        ("simulator", "actions"),
        ("place", "actions"),
        ("forward_model", "body"),
        ("climb", "body"),
        ("curiosity", "arm"),
        ("day_buffer", "arm"),
        ("baselines", "encoder"),
        ("crossmodal", "encoder"),
        ("crossmodal", "audio"),
    ],
)
def test_a_record_names_what_it_is_bound_to(lived, name, key):
    brain, saved = lived
    rec = saved[name]
    assert key in rec["bind"], rec["bind"]
    assert not _load(brain, saved, name, {**rec, "bind": {**rec["bind"], key: "another"}})


@pytest.mark.parametrize(
    ("name", "spoil"),
    [
        ("arm_gains", lambda s: s["visits"][0].__setitem__(0, 10**6)),
        ("arm_gains", lambda s: s["rext_base"].append([-1, 0.5])),
        ("policy", lambda s: s["drive_w"].update({next(iter(s["drive_w"])): 1.5})),
        ("place", lambda s: s["map"].update(seed=s["map"]["seed"] + 1)),
        ("curiosity", lambda s: s["ctx"][0].__setitem__(0, 10**6)),
        ("curiosity", lambda s: s["ctx"].append(s["ctx"][0])),
        ("curiosity", lambda s: s["ctx"][0][5].pop()),
        ("day_buffer", lambda s: s["rows"][0].__setitem__(0, 10**6)),
        ("day_buffer", lambda s: s.update(at=s["capacity"])),
        ("baselines", lambda s: s.update(_nov_base=-0.1)),
        ("baselines", lambda s: s.update(_nov_base=None)),
        ("baselines", lambda s: s["reliability"].update(p=0.5)),
        ("baselines", lambda s: s["reliability"]["_q"].pop()),
        ("crossmodal", lambda s: s["objects"].append(s["objects"][0])),
        ("links", lambda s: s["_use"][0].__setitem__(0, 1.5)),
        ("links", lambda s: s["_assoc"].append(s["_assoc"][0])),
        ("interoception", lambda s: s["insula"][0].pop("stress")),
        ("interoception", lambda s: s["insula"][1].update(stress=-1.0)),
        ("agency", lambda s: s["channels"][0].update(status="?")),
        ("agency", lambda s: s["channels"][0].pop("ecf")),
        ("surprise_progress", lambda s: s["drive"]["ctx"][0].__setitem__(1, 0)),
        ("criticality", lambda s: s.update(inhib_gain=1e6)),
        ("criticality", lambda s: s.update(seed=s["seed"] + 1)),
        ("climb", lambda s: s.update(FLY=0.1)),
        ("chat_beliefs", lambda s: s.update(about=3)),
        ("chat_beliefs", lambda s: s["told"]["content"].remove("box")),
        ("chat_beliefs", lambda s: s["told"]["beliefs"].append(s["told"]["beliefs"][0])),
        ("chat_beliefs", lambda s: s["told"]["beliefs"][0][0].extend(["a", "b", "c"])),
        ("chat_beliefs", lambda s: s["told"]["world"].update(believes=1.5)),
    ],
)
def test_a_value_out_of_range_refuses_the_record(lived, name, spoil):
    brain, saved = lived
    rec = copy.deepcopy(saved[name])
    assert _load(brain, saved, name, rec), "the record must load before it is spoiled"
    spoil(rec["state"])
    assert not _load(brain, saved, name, rec)


def test_a_kept_record_is_adopted_when_the_live_one_is_refused(lived, tmp_path, monkeypatch):
    _brain, saved = lived
    monkeypatch.setenv("NORD_HOME", str(tmp_path))
    bad = {**saved["attention"], "bind": {"encoder": "another"}}
    save_state(PROTOTYPES_STATE, {**saved, "attention": bad})
    save_state(f"{REFUSED_PREFIX}attention.{_record_id(saved['attention'])}", saved["attention"])
    note = make_brain(seed=7, persist=True)._prototypes_restore_note
    assert "refused: ['attention']" in note and "adopted" in note, note


def test_a_replaced_arm_record_takes_its_gains_along(lived, tmp_path, monkeypatch):
    _brain, saved = lived
    monkeypatch.setenv("NORD_HOME", str(tmp_path))
    save_state(
        PROTOTYPES_STATE, {**saved, "arm": {**saved["arm"], "dim": int(saved["arm"]["dim"]) + 1}}
    )
    brain = make_brain(seed=7, persist=True)
    brain.tick()
    brain.brain.tick(dict(brain._safe_ctx(), distance=0.0))
    brain.brain.arm._visits.clear()  # the arm has learned; its gains are as they were built
    brain._learner_records.note_fresh("arm_gains")
    brain._flush_prototypes()
    now = load_state(PROTOTYPES_STATE)
    assert now["arm"] != saved["arm"] and now["arm"]["dim"] == saved["arm"]["dim"], (
        "the arm must be written"
    )
    gains = now.get("arm_gains")
    assert gains is None or gains["bind"]["arm"] == _record_id(now["arm"]), (
        "gains of the replaced arm stay live"
    )
    kept = [n for n, _ in named_states(REFUSED_PREFIX)]
    assert any(n.startswith(f"{REFUSED_PREFIX}arm_gains.") for n in kept), kept


def test_a_restart_goes_on_from_the_saved_averages(lived, tmp_path, monkeypatch):
    """The first waking tick must blend its surprise into the saved average, not start one, and a
    sight the brain was taught with a sound is still bound to it."""
    from snn_data_lake.engine.learner_records import BASELINES

    brain, saved = lived
    monkeypatch.setenv("NORD_HOME", str(tmp_path))
    save_state(PROTOTYPES_STATE, saved)
    again = make_brain(seed=7, persist=True)
    was = saved["baselines"]["state"]
    assert {k: getattr(again, k) for k in BASELINES} == {k: was[k] for k in BASELINES}
    assert was["_pc_surprise_ema"] > 0.0
    while again._wake_ticks == 0:
        again.tick()
    blended = 0.95 * was["_pc_surprise_ema"] + 0.05 * again._pc_surprise
    assert again._pc_surprise_ema == pytest.approx(blended, abs=1e-4)
    for _handle, sight, sound in saved["crossmodal"]["state"]["objects"]:
        assert again._xmodal.bind(sight, sound) == brain._xmodal.bind(sight, sound)
        assert again._xmodal.recall(sight, "vision") == brain._xmodal.recall(sight, "vision")
    for unit, *_rest in saved["curiosity"]["state"]["ctx"]:
        assert unit in again.brain.arm.curiosity._ctx


def test_an_arm_record_that_is_replaced_takes_every_store_of_its_units_along():
    from snn_data_lake.engine.brain import ARM_IDS
    from snn_data_lake.engine.learner_records import ARM_BOUND

    assert ARM_IDS == ("q", *ARM_BOUND)


def test_the_night_s_value_replay_is_not_done_twice_by_a_restart(tmp_path, monkeypatch):
    """The day buffer and the value table its replay moves are saved in one write (reviewer B):
    a restart after the night gives back the moved values and replays nothing by itself."""
    monkeypatch.setenv("NORD_HOME", str(tmp_path))
    brain = make_brain(seed=7, persist=True)
    for _ in range(60):
        brain.tick()
    arm = brain.brain.arm
    before = copy.deepcopy(arm.q)
    assert brain.buffer.replay(arm.q, arm.lr) > 0 and arm.q != before  # the night's own call
    assert brain._flush_prototypes()
    again = make_brain(seed=7, persist=True)
    assert again.brain.arm.q == arm.q and again.buffer.buf == brain.buffer.buf


def test_a_restart_keeps_what_the_brain_believes_about_the_person(tmp_path, monkeypatch):
    monkeypatch.setenv("NORD_HOME", str(tmp_path))
    brain = make_brain(seed=7, persist=True)
    _tell(brain)
    assert (
        brain._false_beliefs == ["user", "user->brain"]
        and brain._tom_live()["false_belief"] is True
    )
    assert brain._flush_prototypes()
    again = make_brain(seed=7, persist=True)
    assert again._tom_report() == brain._tom_report() and "'basket'" in again._tom_report()
    assert again._tom_live() == brain._tom_live() and again._false_beliefs == brain._false_beliefs
    for b in (brain, again):  # and both go on alike
        b._tom_update("we put the ball on the shelf")
    assert again._tom_live() == brain._tom_live() and again._false_beliefs == brain._false_beliefs
    assert again._recursive_tom.state_dict() == brain._recursive_tom.state_dict()
