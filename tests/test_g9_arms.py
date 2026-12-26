"""G9 re-cut arms (prereg 2.1, 2.3): teach on the grower's posed loop, sleep through Brain.tick.

Throwaway homes and G3's spent fixture seed 9900 only; no campaign seed is read.
"""

import pytest
import test_module_home_isolation
from test_one_grower_t6b import _owner, _pose_args

from snn_data_lake.growth.grower import AdmissionRefused
from snn_data_lake.instruments import g9_arms
from snn_data_lake.instruments.g9_arms import BUILT, UNBUILT, G9Arm, G9ArmRefused

_post_test_homes = test_module_home_isolation.post_test_homes

SEED, S = 9900, 3  # S: a fixture sleep length, not the pre-registration's


def _pose(units=135, epochs=15):  # 15 = k_max 3 x 5 attempts per budget at batch 9
    def pose(brain, problem, arm_id):
        kw = _pose_args(brain, units)[1]
        if (
            epochs is not None
        ):  # one attempt epoch per batch: a single-neuron arm attempts more often
            kw["teach_schedule"] = tuple(
                tuple(tuple(e) for e in epoch) for epoch in problem.teach_epochs(SEED, epochs)
            )
        return kw

    return pose


def test_every_arm_the_plan_names_is_built_or_refused_by_name():
    plan = {"A0c", "A0a", "A1", "A2", "A3c", "A3a", "A4", "A5", "A6", "A7", "A8-imp", "A8-rand"}
    plan |= {"A9", "A0-shuf", "A10", "A11", "A11-planted", "O3-sham"}
    assert not set(BUILT) & set(UNBUILT)
    assert set(BUILT) | set(UNBUILT) == plan | {"A0", "A10T"}
    for arm_id in UNBUILT:
        with pytest.raises(G9ArmRefused, match=f"^G9_ARM_UNBUILT: {arm_id}:"):
            G9Arm(arm_id, pose=_pose(), sleep_ticks=S)


def test_a10_never_sleeps_and_the_sleeping_arms_must_sleep(monkeypatch):
    from snn_data_lake.substrate import home

    with home.throwaway_home(), _owner() as brain:
        a10, twin, a0 = (G9Arm(a, pose=_pose(), sleep_ticks=S) for a in ("A10", "A10T", "A0"))
        a10.sleep(brain)
        twin.sleep(brain)
        a0.sleep(brain)
        assert a10.slept == [{"entered": 0, "asleep_ticks": 0, "faults": {}}]
        assert twin.slept == a0.slept == [{"entered": 1, "asleep_ticks": S, "faults": {}}]
        # planted: the sleep is switched off under a sleeping arm -> the positive control refuses
        with g9_arms.gate_from(brain, lambda: False):
            with pytest.raises(G9ArmRefused, match="^G9_SLEEP_DID_NOT_RUN"):
                a0.sleep(brain)
        # planted: A10's gate override does not take -> A10 refuses
        monkeypatch.setattr(
            g9_arms, "gate_from", lambda brain, decide: g9_arms.contextlib.nullcontext()
        )
        with pytest.raises(G9ArmRefused, match="^G9_A10_SLEPT"):
            a10.sleep(brain)


def test_a7_grows_single_neurons_and_refuses_when_it_does_not(monkeypatch):
    from snn_data_lake.substrate import home

    with home.throwaway_home(), _owner() as brain:
        # 156 = k_max 3 x batch 1 x 52 lifetime births; 156 attempts fit k_max budgets at batch 1
        a7 = G9Arm("A7", pose=_pose(156, 156), sleep_ticks=S)
        a7.teach(brain, "ii.xor")
        (row,) = a7.taught
        assert row["unit_arm"] == "SINGLE" and row["batch"] == 1 and row["spend_units"] >= 1
        assert row["held"] is False
        assert row["state"] in ("SOLVED", "UNSOLVED")
    same = G9Arm("A7", pose=lambda b, p, a: {"unit_arm": "SINGLE"}, sleep_ticks=S)
    with pytest.raises(G9ArmRefused, match="^G9_A7_SAME_AS_A0"):
        same._pose(None, None)
    with home.throwaway_home(), _owner() as brain:
        a7 = G9Arm("A7", pose=_pose(), sleep_ticks=S)
        monkeypatch.setattr(
            G9Arm, "_pose", lambda self, brain, problem: self.pose(brain, problem, "A0")
        )
        with pytest.raises(G9ArmRefused, match="^G9_A7_NOT_SINGLE"):
            a7.teach(brain, "ii.xor")


@pytest.mark.pool  # spawns a brain child python
@pytest.mark.parametrize("arm_id", ["A0", "A10"])
def test_a_built_arm_runs_the_e_ret_row_on_the_real_posed_path(arm_id):
    from snn_data_lake.instruments.g9_recut_run import run_row

    arm = G9Arm(arm_id, pose=_pose(), sleep_ticks=S)
    row = run_row(("ii.xor",), arm, seed=SEED)
    assert row["void"] is None, row["void"]
    assert row["widths"] == [{"n": 256, "n0": 256, "joins": 0}] * 2
    (taught,) = arm.taught
    assert taught["state"] in ("SOLVED", "UNSOLVED") and taught["spend_units"] >= 9
    assert taught["batch"] == 9
    on = arm_id != "A10"
    assert arm.slept == [{"entered": int(on), "asleep_ticks": S * on, "faults": {}}]
    (read,) = row["reads"]
    assert read["problem"] == "ii.xor" and read["kind"] == "recall" and read["n"] > 0
    # C-COST is collected on every row (lifting amendment section 6): teach cost and read cost
    assert taught["cost"]["cpu_s"] > 0 and taught["cost"]["wall_s"] > 0 and read["cpu_s"] >= 0
    # SC-012b: the same problem read again with every kept unit silenced, after the intact read
    (off,) = row["silenced_reads"]
    assert row["arm"] == arm_id and off["problem"] == "ii.xor"
    assert off["silenced"] == len(taught["unit_ids"]) and off["n"] == read["n"]


def test_the_arms_fixture_seed_is_registered_and_others_still_refuse():
    from snn_data_lake.instruments.g9_recut_run import G9RunRefused, _check_seed

    _check_seed(SEED)
    with pytest.raises(G9RunRefused, match="^G9_SEED_UNREGISTERED"):
        _check_seed(9901)


def test_an_unsolved_problem_draws_k_max_budgets_by_new_teaching():
    from snn_data_lake.substrate import home

    with home.throwaway_home(), _owner() as brain:
        a0 = G9Arm("A0", pose=_pose(), sleep_ticks=S)
        a0.teach(brain, "ii.xor")
        (row,) = a0.taught
        rec = brain.grower.ledger.ledger("ii.xor")
        if row["state"] == "UNSOLVED":
            assert len(row["budgets"]) == 3 == rec.budgets_drawn
        else:
            assert row["state"] == "SOLVED" and 1 <= len(row["budgets"]) <= 3
        assert all(b["spend"] <= 52 for b in row["budgets"]) and row["epochs"] == 1


def test_a_pose_without_epochs_refuses_and_a_sleep_that_moves_a_posed_learner_refuses(
    monkeypatch,
):
    from snn_data_lake.substrate import home

    def no_epochs(brain, problem, arm_id):
        kw = _pose()(brain, problem, arm_id)
        del kw["epochs"]
        return kw

    with home.throwaway_home(), _owner() as brain:
        with pytest.raises(G9ArmRefused, match="^G9_EPOCHS_UNREGISTERED"):
            G9Arm("A0", pose=no_epochs, sleep_ticks=S).teach(brain, "ii.xor")
        a0 = G9Arm("A0", pose=_pose(), sleep_ticks=S)
        a0.teach(brain, "ii.xor")
        a0.sleep(brain)  # clean: a sleep moves no posed learner
        real = g9_arms._force

        def moving(brain, phase, n):  # planted: a sleep tick that moves a posed return port
            if phase == g9_arms.SLEEP:
                brain._g9_actors["ii.xor"].port.weights[0] += 1.0
            return real(brain, phase, n)

        monkeypatch.setattr(g9_arms, "_force", moving)
        with pytest.raises(G9ArmRefused, match="^G9_SLEEP_MOVED_POSED"):
            a0.sleep(brain)


def test_a5_is_presized_then_never_grows_and_refuses_when_unsized():
    from snn_data_lake.substrate import home

    def sized(n):
        def pose(brain, problem, arm_id):
            return {**_pose()(brain, problem, arm_id), "presize": n}

        return pose

    with home.throwaway_home(), _owner() as brain:
        with pytest.raises(G9ArmRefused, match="^G9_A5_UNSIZED"):
            G9Arm("A5", pose=_pose(), sleep_ticks=S).teach(brain, "ii.xor")
        with pytest.raises(G9ArmRefused, match="^G9_PRESIZE_NOT_A5"):
            G9Arm("A0", pose=sized(18), sleep_ticks=S).teach(brain, "ii.xor")
        for bad in (10, 144):  # not whole batches; past the lifetime bound 3 x 9 x 5 = 135
            with pytest.raises(AdmissionRefused, match="^G9_PRESIZE_INVALID"):
                G9Arm("A5", pose=sized(bad), sleep_ticks=S).teach(brain, "ii.xor")
        assert "ii.xor" not in brain.grower.problems  # refused before the owner binding
        with pytest.raises(G9ArmRefused, match="^G9_A5_HELD"):
            G9Arm("A5", pose=lambda *a: {**sized(18)(*a), "held": ()}, sleep_ticks=S).teach(
                brain, "ii.xor"
            )
    with home.throwaway_home(), _owner() as brain:
        a5 = G9Arm(
            "A5", pose=sized(63), sleep_ticks=S
        )  # 63 > one budget of 52: N is A0's lifetime N
        a5.teach(brain, "ii.xor")
        (row,) = a5.taught
        assert row["presize"] == 63 == row["spend_units"] == len(row["unit_ids"])
        assert row["batch"] == 9
        # an unsolved budget makes exactly the attempts a growing one could: floor(52 / 9) = 5
        runs = [0] + [b["runs"] for b in row["budgets"]]
        for i, b in enumerate(row["budgets"]):
            assert (
                (runs[i + 1] - runs[i] == 5) if b["state"] == "UNSOLVED" else b["state"] == "SOLVED"
            )
        assert all(b["spend"] == 0 for b in row["budgets"][1:])


def test_a_partial_presize_refuses_at_the_next_run():
    from snn_data_lake.growth.growth_loop import LedgerError
    from snn_data_lake.readout.taught_problems import PROBLEMS
    from snn_data_lake.substrate import home

    with home.throwaway_home(), _owner() as brain:
        grower = brain.grower
        kw = {**_pose()(brain, PROBLEMS["ii.xor"], "A5"), "presize": 18}
        grower.pose_taught(brain, PROBLEMS["ii.xor"], **kw)
        loop, calls = grower.problems["ii.xor"], []
        real = loop.source

        def dries(n):  # planted: the source gives one batch, then none (a dry source mid-presize)
            calls.append(n)
            return real(n) if len(calls) == 1 else []

        loop.source = dries
        assert grower.run("ii.xor").state == "UNSOLVED"
        grower.ledger.new_teaching("ii.xor")
        with pytest.raises(LedgerError, match="G9_A5_PRESIZE_PARTIAL"):
            grower.run("ii.xor")


def test_a_silenced_read_silences_only_its_own_units_for_that_read(monkeypatch):
    from snn_data_lake.growth import grown_code
    from snn_data_lake.instruments.g9_recut_run import eret_read
    from snn_data_lake.readout.posed_problem import PosedRefused
    from snn_data_lake.substrate import home

    with home.throwaway_home(), _owner() as brain:
        a0 = G9Arm("A0", pose=_pose(), sleep_ticks=S)
        a0.teach(brain, "ii.xor")
        ids = a0.taught[0]["unit_ids"]
        actor = brain._g9_actors["ii.xor"]
        before = actor.units
        off = eret_read(brain, "ii.xor", SEED, silenced=ids)
        assert off["silenced"] == len(ids) and actor.units is before  # restored after the read
        assert all(u.active for u in actor.units)
        with pytest.raises(PosedRefused, match="G9_SILENCED_OUTSIDE_SEGMENT"):
            eret_read(brain, "ii.xor", SEED, silenced=[max(ids) + 1000])
        # planted: a silencer that leaves the unit active must refuse, not read as silenced
        monkeypatch.setattr(grown_code.GrownUnit, "silenced", lambda u: u)
        with pytest.raises(PosedRefused, match="G9_SILENCE_NOT_APPLIED"):
            eret_read(brain, "ii.xor", SEED, silenced=ids)


def test_an_open_silenced_read_of_linked_units_is_refused_before_the_append():
    """Reviewers A+B, 2026-12-23: silencing only the source of a linked pair would quiet its reader
    too, while the reader still counts as active. The closed set (source and reader) is accepted."""
    from dataclasses import replace

    from snn_data_lake.growth.grown_cascade import SILENCING_SITES, Link
    from snn_data_lake.instruments.g9_recut_run import eret_read
    from snn_data_lake.readout.posed_problem import PosedRefused
    from snn_data_lake.substrate import home

    assert SILENCING_SITES["readout/posed_problem.py::_effect silenced read"]
    with home.throwaway_home(), _owner() as brain:
        a0 = G9Arm("A0", pose=_pose(), sleep_ticks=S)
        a0.teach(brain, "ii.xor")
        src, dst = sorted(a0.taught[0]["unit_ids"])[:2]
        actor = brain._g9_actors["ii.xor"]
        kept = actor.units
        sign = next(u.sign for u in kept if u.unit_id == src)
        link = Link(src, sign, 0.0, 1, 0.0, 1.0)
        actor.units = tuple(
            replace(u, pre=(link,), depth=1) if u.unit_id == dst else u for u in kept
        )
        seen, real = [], actor.validate_effect
        actor.validate_effect = lambda value: seen.append(value) or real(value)
        last = actor.last_event_id
        try:
            with pytest.raises(PosedRefused, match=rf"G9_SILENCED_OPEN_SET.*\[{dst}\]"):
                eret_read(brain, "ii.xor", SEED, silenced=[src])
            assert len(seen) == 1 and actor.last_event_id == last  # refused before any effect
            real({**seen[0], "silenced": [src, dst]})  # control: the closed set
            real({**seen[0], "silenced": [dst]})  # control: a leaf may go alone
        finally:
            del actor.validate_effect
            actor.units = kept


@pytest.mark.pool  # spawns two brain children
def test_a0_then_a5_pair_into_the_sc012b_control_at_equal_counts():
    from snn_data_lake.instruments.g9_recut_run import run_row, sc012b

    a0 = G9Arm("A0", pose=_pose(), sleep_ticks=S)
    r0 = run_row(("ii.xor",), a0, seed=SEED)
    n = len(a0.taught[0]["unit_ids"])

    def presized(brain, problem, arm_id):
        return {**_pose()(brain, problem, arm_id), "presize": n}

    a5 = G9Arm("A5", pose=presized, sleep_ticks=S)
    r5 = run_row(("ii.xor",), a5, seed=SEED)
    assert r0["void"] is None and r5["void"] is None
    (pair,) = sc012b(r0, r5).values()
    assert pair["silenced"] == n == len(a5.taught[0]["unit_ids"])
    assert pair["n"] > 0 and {"a0_drop", "a5_drop"} <= set(pair)


def test_a_silenced_read_on_the_live_home_refuses(monkeypatch):
    from snn_data_lake.engine.brain import Brain
    from snn_data_lake.instruments.g9_recut_run import eret_read
    from snn_data_lake.readout.posed_problem import PosedRefused
    from snn_data_lake.substrate import home

    with home.throwaway_home(), _owner() as brain:
        a0 = G9Arm("A0", pose=_pose(), sleep_ticks=S)
        a0.teach(brain, "ii.xor")
        ids = a0.taught[0]["unit_ids"]
        monkeypatch.setattr(Brain, "_g9_on_live_home", lambda self: True)  # planted: the live home
        with pytest.raises(PosedRefused, match="SILENCED_READ_LIVE"):
            eret_read(brain, "ii.xor", SEED, silenced=ids)
