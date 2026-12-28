"""The hook the G9 controls outside `g9_arms` plug into. Throwaway homes, fixture seed 9900 only."""

import contextlib

import pytest
import test_module_home_isolation
from test_g9_arms import SEED, S, _pose, _whole
from test_one_grower_t6b import _owner

from snn_data_lake.instruments import g9_arms
from snn_data_lake.instruments.g9_arms import Control, G9Arm, G9ArmRefused
from snn_data_lake.instruments.g9_recut_run import run_row
from snn_data_lake.readout.taught_problems import PROBLEMS
from snn_data_lake.substrate import home

_post_test_homes = test_module_home_isolation.post_test_homes


def _noted(name):
    @contextlib.contextmanager
    def around(*_):
        NOTES.append(name)
        yield
        NOTES.append(f"{name} ends")

    return around


@contextlib.contextmanager
def _deaf(brain):
    """A read switch the journal does not carry: every answer is the reader's last label."""
    learner = type(brain._g9_actors["ii.xor"].reader.learner)
    real, learner._argmax_label = learner._argmax_label, lambda self, code: len(self.responses) - 1
    try:
        yield
    finally:
        learner._argmax_label = real


NOTES = []
CONTROLS = {
    "T-noted": Control(
        check=lambda brain, pid, kw: NOTES.append("check") or {"epochs": kw["epochs"]},
        teach=_noted("teach"),
        sleep=_noted("sleep"),
    ),
    "T-deaf": Control(check=lambda *_: {}, read=_deaf),
    "T-pose": Control(
        check=lambda *_: {}, pose=lambda b, p, kw: {**kw, "k": 5}, changes=frozenset({"k"})
    ),
    "T-sneaks": Control(
        check=lambda *_: {}, pose=lambda b, p, kw: {**kw, "k": 5, "epochs": 2}, changes={"k"}
    ),
}


def _in_place(brain, problem, kw):
    kw["growth_fix"]["source"] = "column.random.v1"  # the same dict, edited
    return kw


CONTROLS["T-in-place"] = Control(check=lambda *_: {}, pose=_in_place)


def _refuse(brain, pid, kw):
    raise G9ArmRefused("G9_T_OFF: the switch did not take")


CONTROLS["T-off"] = Control(check=_refuse)
CONTROLS["T-frozen"] = Control(check=lambda *_: {}, frozen=True)


@pytest.fixture(autouse=True)
def hooked(monkeypatch):
    NOTES.clear()
    for arm_id in CONTROLS:
        monkeypatch.setitem(g9_arms.CONTROL_MODULES, arm_id, __name__)


def test_a_control_wraps_the_teaching_and_the_sleep_and_is_checked_after_teaching():
    with home.throwaway_home(), _owner() as brain:
        arm = G9Arm("T-noted", pose=_pose(), sleep_ticks=S)
        arm.teach(brain, "ii.xor")
        arm.sleep(brain)
    assert arm.taught[0]["control"] == {"epochs": arm.taught[0]["epochs"]}
    assert NOTES == ["teach", "teach ends", "check", "sleep", "sleep ends"]


def test_a_control_whose_switch_did_not_take_refuses():
    with home.throwaway_home(), _owner() as brain:
        with pytest.raises(G9ArmRefused, match="^G9_T_OFF"):
            G9Arm("T-off", pose=_pose(), sleep_ticks=S).teach(brain, "ii.xor")


def test_only_a_frozen_control_may_fall_short_of_its_schedule(monkeypatch):
    from snn_data_lake.growth.growth_loop import CanonicalGrowthAdapter

    # planted: the lessons run and the reader counts none
    monkeypatch.setattr(CanonicalGrowthAdapter, "attempt", lambda self, epochs: False)
    for arm_id in ("T-noted", "T-frozen"):
        with home.throwaway_home(), _owner() as brain:
            arm = G9Arm(arm_id, pose=_whole(_pose()), sleep_ticks=S)
            if arm_id == "T-noted":
                with pytest.raises(G9ArmRefused, match="^G9_SCHEDULE_SHORT: ii.xor: 0 teaches"):
                    arm.teach(brain, "ii.xor")
            else:
                arm.teach(brain, "ii.xor")
                assert arm.taught[0]["teaches"] == 0


def test_a_refusal_at_the_end_of_a_controls_context_passes_through(monkeypatch):
    @contextlib.contextmanager
    def moved(brain):
        yield
        raise G9ArmRefused("G9_T_MOVED: planted")

    monkeypatch.setitem(CONTROLS, "T-noted", Control(check=lambda *_: {}, sleep=moved))
    with home.throwaway_home(), _owner() as brain:
        with pytest.raises(G9ArmRefused, match="^G9_T_MOVED"):
            G9Arm("T-noted", pose=_pose(), sleep_ticks=S).sleep(brain)


def test_a_control_changes_only_the_pose_keywords_it_declares():
    with home.throwaway_home(), _owner() as brain:
        base = G9Arm("A0", pose=_pose(), sleep_ticks=S)._pose(brain, PROBLEMS["ii.xor"])
        kw = G9Arm("T-pose", pose=lambda *a: base, sleep_ticks=S)._pose(brain, PROBLEMS["ii.xor"])
        assert kw == {**base, "k": 5}
        with pytest.raises(G9ArmRefused, match=r"^G9_CONTROL_CHANGED: T-sneaks .*\['epochs'\]"):
            G9Arm("T-sneaks", pose=lambda *a: base, sleep_ticks=S)._pose(brain, PROBLEMS["ii.xor"])


def test_a_change_made_inside_a_keyword_counts_as_a_change():
    base = {"factory": {"seed": SEED}, "growth_fix": {"source": "column.v1"}, "projections": {}}
    with pytest.raises(G9ArmRefused, match=r"^G9_CONTROL_CHANGED: T-in-place .*\['growth_fix'\]"):
        G9Arm("T-in-place", pose=lambda *a: base, sleep_ticks=S)._pose(None, None)
    assert base["growth_fix"] == {"source": "column.v1"}  # A0's own pose is left alone


def test_a_control_is_posed_as_a0_and_keeps_a0s_checks():
    asked = []

    def pose(brain, problem, arm_id):
        asked.append(arm_id)
        return {"factory": {"seed": 9080}, "growth_fix": {"restart": "start_weights.v1"}}

    with pytest.raises(G9ArmRefused, match="^G9_FEED_ZERO"):
        G9Arm("T-pose", pose=pose, sleep_ticks=S)._pose(None, None)
    assert asked == ["A0"]


@pytest.mark.pool  # spawns two brain children
def test_a_controls_read_switch_is_on_in_the_fresh_process(monkeypatch):
    import os

    monkeypatch.setenv(  # the child must find this module
        "PYTHONPATH", os.pathsep.join([os.path.dirname(__file__), os.environ.get("PYTHONPATH", "")])
    )
    rows = {}
    for arm_id in ("A0", "T-deaf"):
        arm = G9Arm(arm_id, pose=_pose(), sleep_ticks=S)
        rows[arm_id] = run_row(("ii.xor",), arm, seed=SEED)
    (deaf,), (heard,) = rows["T-deaf"]["reads"], rows["A0"]["reads"]
    assert len(set(deaf["answers"])) == 1 and not set(deaf["answers"]) & set(heard["answers"])
