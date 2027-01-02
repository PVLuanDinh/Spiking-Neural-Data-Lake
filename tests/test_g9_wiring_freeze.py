"""G9's whole-engine freeze (A11, A11-planted), on throwaway homes and spent seed 9900 only."""

import numpy as np
import pytest
import test_module_home_isolation
from test_g9_arms import SEED, S
from test_one_grower_t6b import _owner

from snn_data_lake.instruments import g9_wiring_freeze as wf
from snn_data_lake.instruments.g9_arms import G9Arm, G9ArmRefused
from snn_data_lake.instruments.g9_recut_run import run_row
from snn_data_lake.instruments.g9_screen import pose_for
from snn_data_lake.substrate import home

_post_test_homes = test_module_home_isolation.post_test_homes


def _arm(arm_id, pose=None):
    return G9Arm(arm_id, pose=pose or pose_for("c1d", SEED, 1), sleep_ticks=S)


def test_a_frozen_engine_hears_everything_writes_nothing_and_its_planted_change_is_seen():
    with home.throwaway_home(), _owner() as brain:
        arm = _arm("A11-planted")
        before = wf.engine_digest(brain)
        arm.teach(brain, "c1d")
        arm.sleep(brain)
        after = wf.engine_digest(brain)
        assert {k for k in after if after[k] != before[k]} <= {"posed", "units"}  # the pose itself
        assert not brain.grower.ledger.units() and brain._g9_actors["c1d"].teaches == 0
    (row,) = arm.taught
    assert row["attempts"] == 16 and row["spend_units"] == 0  # A0's sixteen attempts, no unit
    got = row["control"]
    assert got["heard"] == 512 and got["slots"] == 15
    assert [got["floor"][m] for m in wf.METRICS] == [1.0] * 4
    assert all(got["planted"][m] < 1.0 for m in wf.METRICS)
    assert arm.slept == [{"entered": 1, "asleep_ticks": S, "faults": {}}]  # the night still came


@pytest.mark.parametrize(
    ("left_open", "part"),
    [("_enter_sleep", "reasoning"), ("_sleep_tick", "attractor"), ("_wake_tick", "attractor")],
)
def test_a_freeze_with_one_sleep_path_left_open_refuses(monkeypatch, left_open, part):
    monkeypatch.setattr(wf, "HANDLERS", tuple(h for h in wf.HANDLERS if h != left_open))
    with home.throwaway_home(), _owner() as brain:
        with pytest.raises(G9ArmRefused, match=f"^G9_A11_MOVED: the sleep moved .*{part}"):
            _arm("A11").sleep(brain)


def test_a_freeze_that_teaches_or_misses_a_lesson_refuses():
    with home.throwaway_home(), _owner() as brain:
        real, taught = brain.read_part_d_episode, []

        def leaks(problem_id, lesson, **masks):  # planted: one heard lesson is taught after all
            if not taught:
                taught.append(1)
                told = [t._replace(label="GREET") for t in lesson]
                return type(brain).learn_part_d_episode(brain, problem_id, told, **masks)
            return real(problem_id, lesson, **masks)

        brain.read_part_d_episode = leaks
        with pytest.raises(G9ArmRefused, match="^G9_A11_MOVED: the teaching moved .*posed"):
            _arm("A11").teach(brain, "c1d")
    with home.throwaway_home(), _owner() as brain:
        arm = _arm("A11")
        arm.teach(brain, "c1d")
        wf._state[brain]["heard"] -= 1
        with pytest.raises(G9ArmRefused, match="^G9_A11_EVENTS: 511 lessons of 512"):
            wf.check_frozen(brain, "c1d", None)


def test_a_frozen_engine_refuses_a_pose_that_may_stop_on_a_passed_check():
    def stops(*a):
        return {**pose_for("c1d", SEED, 1)(*a), "fixed_schedule": False}

    with home.throwaway_home(), _owner() as brain:
        with pytest.raises(G9ArmRefused, match="^G9_A11_SCHEDULE"):
            _arm("A11", stops).teach(brain, "c1d")


def test_drift_falls_for_a_changed_line_and_refuses_a_flat_response():
    pre = np.random.default_rng(0).random((6, 20))
    assert all(wf.drift(pre, pre)[m] == pytest.approx(1.0) for m in wf.METRICS)
    post = pre.copy()
    post[:, 3] = 3.0 * pre[::-1, 3]
    assert all(wf.drift(pre, post)[m] < 1.0 for m in wf.METRICS)
    with pytest.raises(G9ArmRefused, match="^G9_DRIFT_FLAT"):
        wf.drift(pre, np.ones_like(pre))


@pytest.mark.pool  # spawns a brain child python
def test_a_frozen_engine_restarts_to_the_same_state():
    row = run_row(("c1d",), _arm("A11"), seed=SEED)
    assert row["void"] is None and row["reads"][0]["n"] > 0
