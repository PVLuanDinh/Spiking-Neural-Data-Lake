"""G9 re-cut arms (prereg 2.1, 2.3): teach on the grower's posed loop, sleep through Brain.tick.

Throwaway homes and G3's spent fixture seed 9900 only; no campaign seed is read.
"""

import pytest
import test_module_home_isolation
from test_one_grower_t6b import _owner, _pose_args

from snn_data_lake.growth.grower import AdmissionRefused
from snn_data_lake.instruments import g9_arms
from snn_data_lake.instruments.g9_arms import (
    BUILT,
    CONTROL_MODULES,
    UNBUILT,
    G9Arm,
    G9ArmRefused,
)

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
    plan |= {"A8-rule"}  # A8's drawn reference (reviewers A and B, 2026-12-28)
    plan |= {
        f"{a}-{kind}" for a in ("A1", "A2", "A3a", "A3c", "A4") for kind in ("sham", "planted")
    }  # O3
    assert len({*BUILT, *UNBUILT, *CONTROL_MODULES}) == sum(
        map(len, (BUILT, UNBUILT, CONTROL_MODULES))
    )
    assert {*BUILT, *UNBUILT, *CONTROL_MODULES} == plan | {
        *("A0", "A10T", "A3a-rand", "A4-shuf", "N0", "N0R")
    }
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


def _law_pose(presize=None):
    """`_pose` with every feed column drawn by join_law_ordinal.v1 (values draft r4)."""
    from snn_data_lake.growth.feed_readout import apply_feed_law

    def pose(brain, problem, arm_id):
        kw = _pose()(brain, problem, arm_id)
        kw["projections"], kw["feed_law"] = apply_feed_law(
            brain.reservoir, SEED, problem.id, 9, kw["projections"]
        )
        return kw if presize is None else {**kw, "presize": presize}

    return pose


def _reader_inputs_moved(brain, pid):
    """Validation probes whose reader input differs with the kept units silenced."""
    import copy

    from snn_data_lake.readout.taught_problems import PROBLEMS

    actor, moved = brain._g9_actors[pid], 0
    units = actor.population.units
    for episode in PROBLEMS[pid].episodes(SEED, "validation"):
        seen = []
        for held in (units, tuple(u.silenced() for u in units)):
            pool = copy.deepcopy(actor.reader.drive._pool)
            pool.reset_carriers()
            actor.population.units = held
            try:
                turns = [(t.text, t.role, t.label) for t in episode]
                seen.append(actor._turn_features(pool, turns, actor.reader.learner.tau, {})[0])
            finally:
                actor.population.units = units
        moved += seen[0] != seen[1]
    return moved


def test_grown_units_reach_the_reader_only_through_a_law_feed():
    from snn_data_lake.substrate import home

    for arm_id, pose, reaches in (("A0", _law_pose(), True), ("N0", _pose(), False)):
        with home.throwaway_home(), _owner() as brain:
            G9Arm(arm_id, pose=pose, sleep_ticks=S).teach(brain, "ii.xor")
            assert (_reader_inputs_moved(brain, "ii.xor") > 0) is reaches


def _untaught_return(projections):
    """The projections with one return row per unit, from the label no problem teaches."""
    back = [{"source": "EXPLORE", "sign": 1, "weight": 0.2, "delay": 0}]
    return {k: {**e, "return": back} for k, e in projections.items()}


def test_a_non_fixture_pose_without_a_feed_law_refuses():
    from snn_data_lake.readout.taught_problems import PROBLEMS
    from snn_data_lake.substrate import home

    def counted(brain, problem, arm_id):
        kw = _pose()(brain, problem, arm_id)
        kw["factory"] = {**kw["factory"], "seed": 9899}  # constructed: never posed
        kw["projections"] = _untaught_return(kw["projections"])
        kw["growth_fix"] = {"source": "column.v1"}
        return {**kw, "attempt_first": True, "fixed_schedule": True}

    with home.throwaway_home(), _owner() as brain:
        with pytest.raises(G9ArmRefused, match="^G9_FEED_ZERO"):
            G9Arm("A0", pose=counted, sleep_ticks=S).teach(brain, "ii.xor")
        late = lambda b, p, a: {**counted(b, p, a), "attempt_first": False}  # noqa: E731
        with pytest.raises(G9ArmRefused, match="^G9_GROWS_FIRST"):
            G9Arm("N0", pose=late, sleep_ticks=S).teach(brain, "ii.xor")
        # the named exception: N0 takes the zero table on any seed, and only the zero table
        n0 = G9Arm("N0", pose=counted, sleep_ticks=S)
        assert "feed_law" not in n0._pose(brain, PROBLEMS["ii.xor"])
        with pytest.raises(G9ArmRefused, match="^G9_N0_FED"):
            G9Arm("N0", pose=_law_pose(), sleep_ticks=S).teach(brain, "ii.xor")

        # G9's sign-off text r9: whole schedule, each arm's own restart, one untaught return row
        def posed(arm_id, **change):
            pose = lambda b, p, a: {**counted(b, p, a), **change}  # noqa: E731
            return G9Arm(arm_id, pose=pose, sleep_ticks=S)._pose(brain, PROBLEMS["ii.xor"])

        source = {"source": "column.v1"}
        plain = {"growth_fix": source}
        restart = {"growth_fix": {**source, "restart": "start_weights.v1"}}
        law = {"feed_law": {"name": "join_law_ordinal.v3"}}
        good = {
            "N0": plain,
            "N0R": restart,
            "A0": {**restart, **law},
            "A5": {**plain, **law, "presize": 135},
        }
        assert all(posed(arm_id, **change) for arm_id, change in good.items())
        # S1's growth settings and no others (reviewer D, 2026-12-23)
        for arm_id, change in good.items():
            fix = change["growth_fix"]
            for bad in (
                {**fix, "source": "column.shuffled.v1"},
                {**fix, "source": "column.random.v1"},
                {k: v for k, v in fix.items() if k != "source"},
                {**fix, "check": "four_refits.v1"},
            ):
                with pytest.raises(G9ArmRefused, match="^G9_GROWTH_FIX"):
                    posed(arm_id, **{**change, "growth_fix": bad})
            if "feed_law" in change:
                with pytest.raises(G9ArmRefused, match="^G9_FEED_LAW"):
                    posed(arm_id, **{**change, "feed_law": {"name": "join_law_ordinal.v1"}})
        with pytest.raises(G9ArmRefused, match="^G9_STOPS_ON_CHECK"):
            posed("N0", fixed_schedule=False)
        for arm_id, change in (
            ("N0", restart),
            ("N0R", plain),
            ("A0", {**plain, **law}),
            ("A5", {**restart, **law, "presize": 135}),
        ):
            with pytest.raises(G9ArmRefused, match=f"^G9_RESTART: {arm_id}'s"):
                posed(arm_id, **change)
        taught = _pose()(brain, PROBLEMS["ii.xor"], "N0")["projections"]
        with pytest.raises(G9ArmRefused, match="^G9_RETURN_ROWS"):
            posed("N0", projections=taught)


@pytest.mark.pool  # spawns two brain children
def test_law_fed_a0_and_a5_are_read_in_a_fresh_process():
    from snn_data_lake.instruments.g9_recut_run import run_row, sc012b

    a0 = G9Arm("A0", pose=_law_pose(), sleep_ticks=S)
    r0 = run_row(("ii.xor",), a0, seed=SEED)
    n = len(a0.taught[0]["unit_ids"])
    r5 = run_row(("ii.xor",), G9Arm("A5", pose=_law_pose(n), sleep_ticks=S), seed=SEED)
    assert r0["void"] is None and r5["void"] is None
    assert sc012b(r0, r5)["ii.xor"]["silenced"] == n


def _first(pose):
    """`pose` with one attempt before any growth, and the one more epoch that attempt teaches."""

    def posed(brain, problem, arm_id):
        kw = {**pose(brain, problem, arm_id), "attempt_first": True}
        kw["teach_schedule"] = tuple(
            tuple(tuple(e) for e in epoch) for epoch in problem.teach_epochs(SEED, 16)
        )
        return kw

    return posed


def _order(brain, pid):
    """The problem's ledger ops in order: G for a growth step, a for an attempt."""
    rows = [r for r in brain.grower.ledger.rows() if r.get("problem_id") == pid]
    ops = [r for r in rows if r.get("kind") == "problem"]
    return "".join(
        "a" if r["op"] == "attempt" else "G"
        for r in ops
        if r["op"] == "attempt" or (r["op"] == "spend" and r.get("units"))
    )


def test_attempt_first_tries_with_no_units_before_any_growth(monkeypatch):
    from snn_data_lake.growth.growth_loop import CanonicalGrowthAdapter
    from snn_data_lake.substrate import home

    sizes, real = [], CanonicalGrowthAdapter.attempt

    def attempt(self, epochs):
        sizes.append(len(self.segment))
        return real(self, epochs)

    monkeypatch.setattr(CanonicalGrowthAdapter, "attempt", attempt)
    for pose, starts in (
        (_first(_pose()), "aGa"),
        (_pose(), "GaG"),
    ):  # red: today's order grows first
        sizes.clear()
        with home.throwaway_home(), _owner() as brain:
            n0 = G9Arm("N0", pose=pose, sleep_ticks=S)
            n0.teach(brain, "ii.xor")
            assert _order(brain, "ii.xor").startswith(starts)
            assert sizes[0] == (0 if starts == "aGa" else 9)
            (row,) = n0.taught
            if row["state"] == "UNSOLVED":
                assert row["attempts"] == (16 if starts == "aGa" else 15)


@pytest.mark.parametrize("arm_id, solves_at", [("A0", 1), ("A5", 1), ("A0", 99), ("A5", 99)])
def test_attempt_first_adds_no_unit_to_a_first_attempt_solve(monkeypatch, arm_id, solves_at):
    """Constructed attempts (no teaching), so the loop's own order and counts are what is read."""
    from snn_data_lake.growth.growth_loop import CanonicalGrowthAdapter
    from snn_data_lake.substrate import home

    n = []
    monkeypatch.setattr(
        CanonicalGrowthAdapter, "attempt", lambda self, epochs: n.append(1) or len(n) == solves_at
    )
    monkeypatch.setattr(CanonicalGrowthAdapter, "on_solved", lambda self: None)
    presize = {"presize": 18} if arm_id == "A5" else {}
    pose = _first(lambda b, p, a: {**_pose()(b, p, a), **presize})
    with home.throwaway_home(), _owner() as brain:
        arm = G9Arm(arm_id, pose=pose, sleep_ticks=S)
        arm.teach(brain, "ii.xor")
        (row,) = arm.taught
        grown = {("A0", 1): 0, ("A5", 1): 18, ("A0", 99): 135, ("A5", 99): 18}
        assert row["attempts"] == (1 if solves_at == 1 else 16)  # both arms: the same cap
        assert row["spend_units"] == grown[arm_id, solves_at]


def test_planted_unasked_growth_and_a_short_n0_refuse(monkeypatch):
    from snn_data_lake.growth.growth_loop import CanonicalGrowthAdapter, GrowthLoop
    from snn_data_lake.substrate import home

    monkeypatch.setattr(CanonicalGrowthAdapter, "on_solved", lambda self: None)

    def attempt(self, epochs, solved):  # counts its teaches, as a real attempt of 4 items does
        self._require_engine()[1].teaches += 4 * epochs
        return solved

    # the control: all 16 attempts, the whole budget, and N0 stands
    monkeypatch.setattr(CanonicalGrowthAdapter, "attempt", lambda s, e: attempt(s, e, False))
    with home.throwaway_home(), _owner() as brain:
        n0 = G9Arm("N0", pose=_first(_pose()), sleep_ticks=S)
        n0.teach(brain, "ii.xor")
        assert (n0.taught[0]["attempts"], n0.taught[0]["teaches"]) == (16, 64)
    # planted: the switch is ignored, so A0 grows unasked and N0 stops ONE attempt short (60 of 64)
    for arm_id, solved, red in (("A0", True, "G9_GREW_UNASKED"), ("N0", False, "G9_N0_SHORT.* 60")):
        monkeypatch.setattr(
            CanonicalGrowthAdapter, "attempt", lambda s, e, solved=solved: attempt(s, e, solved)
        )
        real = GrowthLoop.run

        def grows_first(self, real=real):
            self.attempt_first = False
            return real(self)

        with monkeypatch.context() as m, home.throwaway_home(), _owner() as brain:
            m.setattr(GrowthLoop, "run", grows_first)
            with pytest.raises(G9ArmRefused, match=f"^{red}"):
                G9Arm(arm_id, pose=_first(_pose()), sleep_ticks=S).teach(brain, "ii.xor")


def test_n0_void_names_an_answer_its_units_moved():
    from snn_data_lake.instruments.g9_recut_run import n0_void

    read = {"problem": "c1d", "answers": ["GREET", "GOAL"]}
    assert n0_void({"reads": [read], "silenced_reads": [read]}) is None
    assert n0_void({"reads": [read], "silenced_reads": [{"problem": "c1d", "empty": True}]}) is None
    swapped = {**read, "answers": ["GOAL", "GREET"]}  # planted: an equal right count can hide this
    assert n0_void({"reads": [read], "silenced_reads": [swapped]}).startswith("G9_N0_UNITS_ANSWER")
    refused = {"problem": "c1d", "refused": "x"}
    assert n0_void({"reads": [read], "silenced_reads": [refused]}).startswith("G9_N0_UNITS_ANSWER")


@pytest.mark.pool  # spawns a brain child python
def test_an_n0_row_is_read_silenced_in_a_fresh_process_and_stands():
    from snn_data_lake.instruments.g9_recut_run import run_row

    row = run_row(("ii.xor",), G9Arm("N0", pose=_first(_pose()), sleep_ticks=S), seed=SEED)
    assert row["void"] is None, row["void"]
    assert row["reads"][0]["answers"] and row["silenced_reads"][0]["problem"] == "ii.xor"


def _whole(pose):
    """`pose` on the fixed schedule: a passed check is recorded and ends nothing."""
    return lambda b, p, a: {**_first(pose)(b, p, a), "fixed_schedule": True}


@pytest.mark.parametrize("arm_id", ["A0", "A5"])
def test_a_fixed_schedule_runs_every_attempt_past_a_passed_check(monkeypatch, arm_id):
    """Constructed attempts that always pass; the same pose without the switch ends at the first."""
    from snn_data_lake.growth.growth_loop import CanonicalGrowthAdapter
    from snn_data_lake.substrate import home

    def attempt(self, epochs):
        self._require_engine()[1].teaches += 4 * epochs
        return True

    told = []
    monkeypatch.setattr(CanonicalGrowthAdapter, "attempt", attempt)
    monkeypatch.setattr(CanonicalGrowthAdapter, "on_solved", lambda self: told.append(1))
    presize = {"presize": 135} if arm_id == "A5" else {}
    pose = lambda b, p, a: {**_pose()(b, p, a), **presize}  # noqa: E731
    for wrap, attempts, state in ((_whole, 16, "UNSOLVED"), (_first, 1, "SOLVED")):
        told.clear()
        with home.throwaway_home(), _owner() as brain:
            arm = G9Arm(arm_id, pose=wrap(pose), sleep_ticks=S)
            arm.teach(brain, "ii.xor")
            (row,) = arm.taught
            assert (row["attempts"], row["state"]) == (attempts, state)
            assert len(told) == (state == "SOLVED")  # the learner is told of no solve
            assert row["passed"] == [True] * attempts  # the check's result, not the solve
            rows = [r for r in brain.grower.ledger.rows() if r.get("op") == "attempt"]
            if wrap is _whole:
                assert row["spend_units"] == 135 and row["teaches"] == 64
                assert [(r["solved"], r["passed"]) for r in rows] == [(False, True)] * 16
            else:
                assert "passed" not in rows[0]


def test_planted_short_schedules_and_short_units_refuse(monkeypatch):
    from snn_data_lake.growth.growth_loop import CanonicalGrowthAdapter, GrowthLoop
    from snn_data_lake.substrate import home

    def attempt(self, epochs):
        self._require_engine()[1].teaches += 4 * epochs
        return True

    monkeypatch.setattr(CanonicalGrowthAdapter, "attempt", attempt)
    monkeypatch.setattr(CanonicalGrowthAdapter, "on_solved", lambda self: None)
    real = GrowthLoop.run

    def stops(self):  # planted: the switch is ignored, so the first passed check ends the run
        self.fixed_schedule = False
        return real(self)

    with monkeypatch.context() as m, home.throwaway_home(), _owner() as brain:
        m.setattr(GrowthLoop, "run", stops)
        with pytest.raises(G9ArmRefused, match="^G9_SCHEDULE_SHORT: ii.xor: 4 teaches of 64"):
            G9Arm("A0", pose=_whole(_pose()), sleep_ticks=S).teach(brain, "ii.xor")
    # planted: every lesson is taught, on 18 units where the budgets allow 135
    pose = _whole(lambda b, p, a: {**_pose()(b, p, a), "presize": 18})
    with home.throwaway_home(), _owner() as brain:
        with pytest.raises(G9ArmRefused, match="^G9_UNITS_SHORT: ii.xor: 18 units of 135"):
            G9Arm("A5", pose=pose, sleep_ticks=S).teach(brain, "ii.xor")


def test_a_fixed_schedule_is_recorded_on_the_pose_and_refuses_held():
    from snn_data_lake.readout.taught_problems import PROBLEMS
    from snn_data_lake.substrate import home

    problem = PROBLEMS["ii.xor"]
    with home.throwaway_home(), _owner() as brain:
        kw = {**_pose()(brain, problem, "A0"), "fixed_schedule": True}
        with pytest.raises(AdmissionRefused, match="^G9_FIXED_SCHEDULE_HELD"):
            brain.grower.pose_taught(brain, problem, **kw, held={"x": None})
    with home.throwaway_home(), _owner() as brain:
        kw = {**_pose()(brain, problem, "A0"), "fixed_schedule": True}
        brain.grower.pose_taught(brain, problem, **kw)
        assert brain.grower.posed["ii.xor"]["fixed_schedule"] is True
        del brain.grower.problems["ii.xor"]
        kw["factory"] = brain._g9_actors["ii.xor"].factory  # a re-pose names the restored factory
        with pytest.raises(AdmissionRefused, match="was posed as"):
            brain.grower.pose_taught(brain, problem, **{**kw, "fixed_schedule": False})


def test_a_return_signal_voids_a_row_off_the_fixture_seeds():
    from snn_data_lake.instruments.g9_recut_run import signal_void

    assert signal_void(9080, 0) is None and signal_void(SEED, 3) is None
    assert signal_void(9080, 1).startswith("G9_RETURN_SIGNAL: 1 ")


@pytest.mark.parametrize("arm_id", ["A0", "N0", "N0R"])
def test_a_row_counts_the_runs_own_signals_and_checks_both_n0_forms(monkeypatch, arm_id):
    """The run is a stand-in and so is its fresh process; `run_row` itself is real."""
    import contextlib
    import json
    import subprocess
    from types import SimpleNamespace

    from snn_data_lake.instruments import g9_recut_run, growth_confirm

    @contextlib.contextmanager
    def signals():
        yield [3]

    read = {"problem": "c1d", "answers": ["A", "B"]}
    fresh = {"void": None, "return_signals": 2, "reads": [read]}
    fresh["silenced_reads"] = [{**read, "answers": ["B", "A"]}]
    out = (g9_recut_run.ROW_PREFIX + json.dumps(fresh)).encode()
    monkeypatch.setattr(growth_confirm, "return_signals", signals)
    monkeypatch.setattr(
        subprocess, "run", lambda *a, **k: SimpleNamespace(returncode=0, stdout=out, stderr=b"")
    )
    arm = SimpleNamespace(id=arm_id, teach=lambda *a: None, sleep=lambda *a: None)
    row = g9_recut_run.run_row(("c1d",), arm, seed=SEED)
    assert row["return_signals"] == 5
    assert (row["void"] is None) if arm_id == "A0" else row["void"].startswith("G9_N0_UNITS_ANSWER")


@pytest.mark.pool  # spawns a brain child python
def test_an_n0r_row_restarts_runs_whole_and_stands():
    """Real attempts: the reader restarts at each admission and no return signal is sent."""
    from snn_data_lake.instruments.g9_recut_run import run_row

    def pose(brain, problem, arm_id):
        kw = _whole(_pose())(brain, problem, arm_id)
        kw["projections"] = _untaught_return(kw["projections"])
        return {**kw, "growth_fix": {"restart": "start_weights.v1"}}

    arm = G9Arm("N0R", pose=pose, sleep_ticks=S)
    row = run_row(("ii.xor",), arm, seed=SEED)
    assert row["void"] is None, row["void"]
    assert row["return_signals"] == 0
    assert (arm.taught[0]["attempts"], arm.taught[0]["spend_units"]) == (16, 135)
