"""The output limit (`out_band`) and the growth stop tied to it (`GrowthLoop(stop_rule="band")`) are
retired (2026-12-31, A + B): off everywhere, dated 2027-01-31 / 2027-02-28, and nobody had a use for them.
Their one read (G10 S1, 2026-12-07) sat at a floor. What a save, a bind or a caller that still names them
meets is written here; what stays (the ratchet, `label_band`, the certificate's `band_margin`, the write
sites) is held by tests/test_grown_output_band.py."""

import copy
import inspect
import json
from pathlib import Path
from types import SimpleNamespace

import pytest

from snn_data_lake.growth import growth_loop as gl
from snn_data_lake.growth.grown_code import GrownUnit
from snn_data_lake.readout import posed_problem as pp

#: `GrownPopulation.state()` as main 1124af875, the last commit that held both, wrote it (switch off)
SAVED = {
    "schema": "g9.posed.population.v1",
    "units": [
        {
            "unit_id": uid,
            "w_in": [0.1] * 52,
            "threshold": 0.5,
            "window": 12,
            "sign": sign,
            "out": [out] * 9,
            "active": True,
        }
        for uid, sign, out in ((0, 1, 3.9), (1, -1, -72.0))
    ],
    "feed": [],
    "learned": None,
    "frozen_by": {},
    "mid_episode_binds": [],
    "retired_over": {},
}


def test_a_plain_population_saved_before_opens_with_the_same_bytes():
    now = pp.GrownPopulation.from_state(copy.deepcopy(SAVED)).state()
    assert json.dumps(now) == json.dumps(SAVED)


def test_a_population_saved_with_the_limit_on_is_refused():
    saved = {**copy.deepcopy(SAVED), "schema": "g9.posed.population.v2", "out_band": True}
    with pytest.raises(pp.PosedRefused, match="complete population carrier"):
        pp.GrownPopulation.from_state(saved)


def test_a_bind_that_asks_for_the_limit_is_refused_and_writes_nothing():
    from test_g9_posed_actor import _bind
    from test_r2_replay_hydration import _private_brain

    with _private_brain() as (brain, _):
        _, factory, actor = _bind(brain)
        row = {"op": "bind", "problem_id": "ii.xor", "factory": dict(actor.factory)}
        pp.posed_source(row)  # as bound: accepted
        row["factory"]["out_band"] = True
        with pytest.raises(pp.PosedRefused, match="factory fields"):
            pp.posed_source(row)
        before = actor.state_dict()
        with pytest.raises(Exception, match="factory fields"):
            brain._g9_apply_source(row)
        assert actor.state_dict() == before and sorted(brain._g9_actors) == ["ii.xor"]


def _arm(out):
    """C16's control arm (seed 9900) with one planted grown unit in its chat context."""
    from snn_data_lake.instruments import growth_campaign as gc
    from snn_data_lake.readout import taught_problems as tp

    arm = gc.ArmLearner(tp.canonical_incumbent(9900), tp.PROBLEMS["c1d"], 9900)
    arm.learner._g9_context = {
        "problem_id": "c1d",
        "units": pp.unit_rows((GrownUnit(0, (0.1,) * 52, 0.5, 12, 1, (out,) * 9),)),
        "afferents": [[0, []]],
        "t_post_g": 15.0,
        "out_eligible": [[True] * 9],
    }
    return arm


def test_a_chat_taught_output_has_no_upper_limit():
    """What is true without the switch (B): the chat deposit moves an output past the label band."""
    from snn_data_lake.growth.grown_code import label_band
    from snn_data_lake.readout.interaction_learning import text_features

    arm = _arm(3.9)
    for _ in range(5):
        for text, label in zip(arm.texts, arm.labels, strict=True):
            arm.learner.interact(text_features(text, 52), label)
    out = arm.learner._g9_context["units"][0]["out"]
    assert min(out) >= 0.0 and max(out) > label_band(arm.learner) == 4.0


def test_a_chat_deposit_under_the_switch_is_refused_and_writes_nothing():
    learner = _arm(3.9).learner
    learner._g9_context["out_band"] = True
    before = copy.deepcopy(learner._g9_context)
    with pytest.raises(pp.PosedRefused, match="out_band is retired"):
        pp.chat_grown_deposit(learner, 0, None, 1.0)
    assert learner._g9_context == before


def test_the_loop_has_one_stop_and_no_adapter_takes_the_band_keyword():
    from snn_data_lake.instruments import growth_campaign as gc

    assert "stop_rule" not in inspect.signature(gl.GrowthLoop.__init__).parameters
    adapters = (gl.CanonicalGrowthAdapter, gl.ServedGrowthAdapter, gc.ArmLearner)
    assert all(set(inspect.signature(a.diagnose).parameters) == {"self"} for a in adapters)


@pytest.mark.parametrize("module", [gl, pp])
def test_the_names_are_gone_from_the_loop_and_the_posed_path(module):
    """But for one function whose text the capacity table pins, and the refusal beside it."""
    text = Path(module.__file__).read_text(encoding="utf-8")
    if module is pp:
        for keeps in (pp._chat_context, pp.chat_grown_deposit):
            text = text.replace(inspect.getsource(keeps), "")
        text = text.replace("the retired `out_band` key stays named", "")
    for name in (
        "out_band",
        "STOP_RULE",
        "stop_rule",
        "band_margin",
        "BAND_UNREAD",
        "population.v2",
    ):
        assert name not in text, name


@pytest.mark.parametrize("kind", ["CAPACITY_IN_BAND", "CAPACITY_IN_CONE", "CAPACITY_AT_RESOLUTION"])
def test_a_cone_capacity_kind_still_holds_growth_back(kind):
    """These words are the exact certificate's, not the retired stop's (A)."""
    read = SimpleNamespace(kind=kind, log={})
    assert gl._cone_kind_to_loop(read) == "UNRESOLVED"
    assert read.log["why"] == gl.CONE_ADMISSION_WITHHELD


def test_the_brain_groups_own_stop_rule_is_another_one_and_stays():
    """`NGSNN(stop_rule="a3")` in growth/ng_snn.py only shares the argument's name (B)."""
    from snn_data_lake.growth.ng_snn import NGSNN

    assert "stop_rule" in inspect.signature(NGSNN.__init__).parameters
    for name in ("absolute", "a3"):
        assert NGSNN(stop_rule=name).stop_rule == name
    with pytest.raises(ValueError, match="stop_rule must be"):
        NGSNN(stop_rule="band")
