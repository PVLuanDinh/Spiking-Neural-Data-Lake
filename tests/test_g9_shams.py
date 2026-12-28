"""G9's O3 shams: the hooks of A1, A2, A3c, A3a and A4 passing the signal unchanged, and their planted twins.

Throwaway homes and G3's spent fixture seed 9900 only; no campaign seed is read.
"""

import json

import pytest
import test_module_home_isolation
from test_g9_arms import SEED, S, _law_pose
from test_one_grower_t6b import _owner

from snn_data_lake.instruments import g9_path_arms, g9_shams
from snn_data_lake.instruments.g9_arms import G9Arm, G9ArmRefused
from snn_data_lake.instruments.g9_recut_run import run_row
from snn_data_lake.instruments.g9_screen import pose_for
from snn_data_lake.instruments.g9_wiring_freeze import engine_digest
from snn_data_lake.substrate import home

_post_test_homes = test_module_home_isolation.post_test_homes


def _teach(arm_id, pid="c1d", pose=None):
    """One arm taught on a fresh brain: (its row, what the teaching left, its bind row's path)."""
    with home.throwaway_home(), _owner() as brain:
        arm = G9Arm(arm_id, pose=pose or pose_for("c1d", SEED, 1), sleep_ticks=S)
        arm.teach(brain, pid)
        actor = brain._g9_actors[pid]
        learned = [list(n.w) for n in actor.reader.learner.neurons]
        units = [(u.w_in, u.threshold, u.window) for u in actor.units]
        back = None if actor.port is None else list(actor.port.weights)
        parts = {k: v for k, v in engine_digest(brain).items() if k not in ("posed", "units")}
        return arm.taught[0], (learned, units, back, parts), actor.factory.get("path")


def _heard_pose(brain, problem, arm_id):
    """The fixture pose, whose return rows listen for labels the problem teaches."""
    kw = _law_pose()(brain, problem, arm_id)
    for entry in kw["projections"].values():
        for row in entry["return"]:
            row["weight"] = 0.2
    return kw


@pytest.mark.parametrize("arm", ["A1", "A2", "A3c", "A3a"])
def test_a_sham_leaves_the_engine_as_a0_does_and_the_planted_hook_does_not(arm):
    _, a0, _ = _teach("A0")
    row, sham, path = _teach(f"{arm}-sham")
    assert row["control"]["signals"] > 0 and row["control"]["changed"] == 0
    assert sham == a0
    assert path == (None if arm == "A2" else {"hook": g9_shams.PATHS[arm], "change": "pass"})
    row, planted, _ = _teach(f"{arm}-planted")
    assert row["control"]["changed"] > 0
    assert planted[0] != a0[0]  # the reader learned other weights


def test_the_return_sham_leaves_the_engine_as_a0_does_and_the_planted_hook_is_seen():
    _, a0, _ = _teach("A0", "ii.xor", _heard_pose)
    row, sham, path = _teach("A4-sham", "ii.xor", _heard_pose)
    assert row["control"]["signals"] > 0 and row["control"]["changed"] == 0
    assert sham == a0 and path == {"hook": "return", "change": "pass"}
    row, _, _ = _teach("A4-planted", "ii.xor", _heard_pose)
    assert row["control"]["changed"] == row["control"]["signals"] > 0


@pytest.mark.parametrize("kind", ["sham", "planted"])
def test_the_return_path_carries_nothing_on_the_signed_pose_and_says_so(kind):
    with pytest.raises(G9ArmRefused, match="^G9_SHAM_SILENT"):
        _teach(f"A4-{kind}")


def test_a_sham_whose_hook_is_not_transparent_refuses(monkeypatch):
    real = (
        g9_path_arms.pool_read
    )  # the reader takes 0.0 or 1.0 on each line, so the order is turned
    monkeypatch.setattr(g9_path_arms, "pool_read", lambda *a: real(*a)[::-1])
    with pytest.raises(G9ArmRefused, match="^G9_SHAM_MOVED"):
        _teach("A1-sham")


def test_a_planted_hook_that_changes_nothing_refuses(monkeypatch):
    monkeypatch.setattr(g9_path_arms, "pool_read", lambda factory, read, *_: read())
    with pytest.raises(G9ArmRefused, match="^G9_PLANT_UNSEEN"):
        _teach("A1-planted")


def test_the_self_check_passes():
    assert all(ok for _, ok in g9_shams.planted_checks())


@pytest.mark.pool  # each row reads its saved brain in a fresh process
@pytest.mark.parametrize("arm_id", ["A1-sham", "A2-planted", "A3c-planted"])
def test_a_hook_survives_the_restart(arm_id):
    arm = G9Arm(arm_id, pose=pose_for("c1d", SEED, 1), sleep_ticks=S)
    row = run_row(["c1d"], arm, seed=SEED)
    assert row["void"] is None, json.dumps(row, default=str)[:2000]
