"""The output limit (`out_band`) and the growth stop tied to it (`GrowthLoop(stop_rule="band")`) are
retired (2026-12-31, A + B): off everywhere, dated 2027-01-31 / 2027-02-28, and nobody had a use for them.
Their one read (G10 S1, 2026-12-07) sat at a floor. What a save, a bind or a caller that still names them
meets is written here; what stays (the ratchet, `label_band`, the certificate's `band_margin`, the write
sites) is held by tests/test_grown_output_band.py."""

import copy
import importlib.util
import inspect
import json
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

from snn_data_lake.growth import growth_loop as gl
from snn_data_lake.growth.grown_code import GrownUnit
from snn_data_lake.readout import posed_problem as pp

ROOT = Path(__file__).resolve().parents[1]
#: the last main commit that held both
BEFORE = "1124af875341facdf1b0e6e012f81da2674f4748"


def _before():
    """readout/posed_problem.py as it stood before the retirement: a real older build's population."""
    name = "_posed_with_out_band"
    if name not in sys.modules:
        src = subprocess.run(
            ["git", "show", f"{BEFORE}:src/snn_data_lake/readout/posed_problem.py"],
            cwd=ROOT,
            capture_output=True,
            encoding="utf-8",
            check=True,
        ).stdout
        mod = importlib.util.module_from_spec(importlib.util.spec_from_loader(name, loader=None))
        sys.modules[name] = mod
        exec(compile(src, "posed_problem@before", "exec"), mod.__dict__)
    return sys.modules[name]


def _population(mod, on):
    pop = mod.GrownPopulation()
    if on:
        pop.out_band = True
    pop.units = (
        GrownUnit(0, (0.1,) * 52, 0.5, 12, 1, (3.9,) * 9),
        GrownUnit(1, (0.1,) * 52, 0.5, 12, -1, (-72.0,) * 9),
    )
    return pop


def test_a_plain_population_saved_before_opens_with_the_same_bytes():
    saved = _population(_before(), on=False).state()
    now = pp.GrownPopulation.from_state(copy.deepcopy(saved)).state()
    assert json.dumps(now, sort_keys=True) == json.dumps(saved, sort_keys=True)
    assert json.dumps(_population(pp, on=False).state(), sort_keys=True) == json.dumps(
        saved, sort_keys=True
    )


def test_a_population_saved_with_the_limit_on_is_refused():
    saved = _population(_before(), on=True).state()
    assert saved["schema"] == "g9.posed.population.v2" and saved["out_band"] is True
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
