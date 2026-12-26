"""P4b part 2: what a saved record is bound to, the bounds of its values, and what a refused arm
record takes with it. Proposed by reviewer C for PR 180: each assert turns red on one planted fault
that the restart test lets through."""

import copy

import pytest

from snn_data_lake.engine.brain import PROTOTYPES_STATE, REFUSED_PREFIX, _record_id, make_brain
from snn_data_lake.substrate.home import load_state, named_states, save_state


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
