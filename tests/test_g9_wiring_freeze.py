"""G9's whole-engine freeze (A11, A11-planted) and drawn wirings (A8-imp, A8-rand, A8-rule).

Throwaway homes and G3's spent fixture seed 9900 only. The two admission gates on linked units are
opened inside a test alone; on the engine they stay shut.
"""

import numpy as np
import pytest
import test_module_home_isolation
from test_g9_arms import SEED, S, _law_pose
from test_one_grower_t6b import _owner

from snn_data_lake.growth import grown_cascade
from snn_data_lake.instruments import g9_wiring_freeze as wf
from snn_data_lake.instruments.g9_arms import G9Arm, G9ArmRefused
from snn_data_lake.instruments.g9_recut_run import run_row
from snn_data_lake.instruments.g9_screen import pose_for
from snn_data_lake.substrate import home

_post_test_homes = test_module_home_isolation.post_test_homes

PLACED = wf.PLACED + wf._record()[0]["edges_sha256"][:12]
FIXTURE = {  # fixture values, not the pre-registration's
    "links": 68,
    "column": 9,
    "weight": 2.5,
    "overlap_max": 0.9,
    "kept": lambda: range(10**6),
}


@pytest.fixture
def opened(monkeypatch):
    monkeypatch.setattr(wf, "WIRING", FIXTURE)
    monkeypatch.setattr(grown_cascade, "MEASURED_PLACEMENT_SOURCES", frozenset({PLACED}))


def _arm(arm_id, pose=None):
    return G9Arm(arm_id, pose=pose or pose_for("c1d", SEED, 1), sleep_ticks=S)


# ---- A11 ------------------------------------------------------------------------------------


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


# ---- A8 -------------------------------------------------------------------------------------


def test_the_wiring_arms_are_off_until_the_pre_registration_names_their_values():
    assert wf.WIRING is None
    for arm_id in wf.FORMS:
        with home.throwaway_home(), _owner() as brain:
            with pytest.raises(G9ArmRefused, match="^G9_A8_UNREGISTERED"):
                _arm(arm_id).teach(brain, "c1d")


@pytest.mark.parametrize("arm_id", wf.FORMS)
def test_a_wiring_arm_grows_exactly_its_drawn_links_on_the_same_units(opened, arm_id):
    with home.throwaway_home(), _owner() as brain:
        arm = _arm(arm_id, _law_pose())
        arm.teach(brain, "ii.xor")
        units = brain._g9_actors["ii.xor"].units
        got = arm.taught[0]["control"]
        assert len(units) == 135 and sum(len(u.pre) for u in units) == got["links"] == 68
        assert {abs(k.weight) for u in units for k in u.pre} == {2.5}
        assert (got["inside_columns"] == 68) is (arm_id == "A8-imp")
        assert got["spikes_moved"] > 0 and got["form"] == wf.FORMS[arm_id]
        # the same units as A0's own source gives, whatever the wiring
        assert [(u.w_in, u.sign) for u in units] == [
            (u.w_in, u.sign) for u in wf._state[brain]["units"]
        ]


@pytest.mark.parametrize("gate", ["kept", "placement"])
def test_the_engines_own_gates_refuse_a_linked_unit(monkeypatch, gate):
    monkeypatch.setattr(wf, "WIRING", {**FIXTURE, **({"kept": None} if gate == "kept" else {})})
    want = "`kept` reader" if gate == "kept" else "not a registered measured source"
    with home.throwaway_home(), _owner() as brain:
        with pytest.raises(ValueError, match=want):
            _arm("A8-rule").teach(brain, "c1d")


def test_links_that_reach_no_spike_refuse_as_they_do_between_column_units(opened):
    # a c1d column unit first fires at the last step of its window: no link can act on another
    with home.throwaway_home(), _owner() as brain:
        with pytest.raises(G9ArmRefused, match=r"^G9_A8_INERT.*reach: 0\.000$"):
            _arm("A8-rand").teach(brain, "c1d")


def test_a_unit_is_reachable_only_when_another_fires_before_its_last_chance():
    from snn_data_lake.growth.grown_code import GrownUnit
    from snn_data_lake.readout import inseparable_problem as ip
    from snn_data_lake.readout.taught_problems import PROBLEMS

    text = next(iter(PROBLEMS["c1d"].teach_epochs(SEED, 1)))[0][-1].text
    n = len(ip.ranks(text))

    def unit(uid, threshold, window):  # every input at weight 1: the drive rises with each word
        return GrownUnit(uid, (1.0,) * n, threshold, window, 1, (0.0, 0.0))

    early, late, silent = unit(1, 0.01, 4), unit(2, 0.01, 1), unit(3, 1e9, 4)
    assert wf.reachable([early, late], [text], 8.0) == 0.0  # both fire in the first step
    assert wf.reachable([early, silent], [text], 8.0) == 0.5  # the silent one has steps left
    assert wf.reachable([early, unit(3, 1e9, 1)], [text], 8.0) == 0.0  # its window is over


def test_a_wiring_arm_whose_links_were_dropped_refuses(opened, monkeypatch):
    monkeypatch.setattr(wf, "_linked", lambda unit, plan, by_id: unit)
    with home.throwaway_home(), _owner() as brain:
        with pytest.raises(G9ArmRefused, match="^G9_A8_WIRING: 0 links on 135 units"):
            _arm("A8-imp").teach(brain, "c1d")


def test_the_drawn_wirings_differ_in_kind_and_are_equal_in_count(monkeypatch):
    from snn_data_lake.instruments.g4_part_e import columns

    _, kernel, _ = wf._record()
    xy = np.random.default_rng(1).uniform(-400.0, 400.0, (90, 2))  # wide: the rule reads distance
    um = wf._distances(xy)
    kw = {"xy": xy, "kernel": kernel, "column": 9, "batch": 9, "windows": [12] * 90}
    kw |= {"delays": um // 600.0, "seed": SEED}
    drawn = {f: wf.draw_wiring(f, 45, **kw)[0] for f in wf.FORMS.values()}
    length = {f: np.mean([um[e] for e in edges]) for f, edges in drawn.items()}
    column = columns(xy, 9)
    assert {len(set(e)) for e in drawn.values()} == {45}
    assert all(i < j and i // 9 != j // 9 for e in drawn.values() for i, j in e)
    assert all(column[i] == column[j] for i, j in drawn["imposed"])
    assert length["rule"] < 0.5 * length["random"]
    assert wf.overlap(xy, kernel, 9) < 0.5 < wf.overlap(xy / 100.0, kernel, 9)
    with pytest.raises(G9ArmRefused, match="^G9_A8_INFEASIBLE: imposed: count limit"):
        wf.draw_wiring("imposed", 455, **kw)  # H01's mean degree at the engine's column size
    monkeypatch.setattr(wf, "DRAWS", 20)
    with pytest.raises(G9ArmRefused, match="^G9_A8_NOT_HOSTABLE"):
        wf.draw_wiring("random", 455, **{**kw, "windows": [4] * 90})


@pytest.mark.pool  # spawns a brain child python
def test_a_restart_rebuilds_the_links_from_the_journal(opened):
    row = run_row(("ii.xor",), _arm("A8-imp", _law_pose()), seed=SEED)
    assert row["void"] is None and row["reads"][0]["n"] > 0
