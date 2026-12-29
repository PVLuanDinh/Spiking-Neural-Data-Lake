"""G9's seed block 672000-735999, every 64th number (g9-seed-block-PROPOSAL-1224.md, section 5).

Only grid seeds that are never claimed for a run are used: 672000, and the neighbours 674944 and
675008. Throwaway homes, problem c1d.
"""

import contextlib

import numpy as np
import pytest
import test_module_home_isolation

from snn_data_lake.engine.brain import make_brain
from snn_data_lake.growth import growth_loop as gl
from snn_data_lake.growth.grown_code import GrownUnit
from snn_data_lake.growth.grown_feed import random_feed
from snn_data_lake.growth.placement import DENSITY_FIXTURE_PER_MM2
from snn_data_lake.instruments import g9_arms, g9_recut_run, growth_confirm
from snn_data_lake.instruments import g9_screen as sc
from snn_data_lake.instruments.growth_campaign import RED_SEEDS
from snn_data_lake.readout.taught_problems import PROBLEMS
from snn_data_lake.substrate import home

_post_test_homes = test_module_home_isolation.post_test_homes

SEED, PAIR = 672000, (674944, 675008)
KW = {
    "site": (0.5 / 14, 1.5 / 4),
    "centre_um": (0.0, 0.0),
    "density_per_mm2": DENSITY_FIXTURE_PER_MM2,
}
UNITS = (GrownUnit(0, (0.0,), 1.0, 12, 1, (0.0,)),)


def _guards(seed, **block):
    """Every guard that takes a block by name, on one seed."""
    return (
        lambda: gl.make_admission(**KW, seed=seed, **block),
        lambda: gl.CanonicalGrowthAdapter(object(), object(), seed=seed, **block),
        lambda: random_feed(np.ones((3, 1)), UNITS, seed, **block),
    )


def _place(admission, batch_id):
    labels, _ = admission(
        UNITS, "c1d", batch_id, resolve_problem=lambda p: True, known_unit=lambda u: False
    )
    return [x["position"] for x in labels]


def _arm(arm_id="A0", seed=SEED, **change):
    pose = sc.pose_for("c1d", seed, 1)
    return g9_arms.G9Arm(arm_id, pose=lambda *a: {**pose(*a), **change}, sleep_ticks=1)


def test_the_block_and_its_spacing():
    assert (gl.G9_BLOCK, gl.G9_SPACING) == ((672000, 736000), 64)
    assert (gl.G9_BOARD_CLAIM["line"], gl.G9_BOARD_CLAIM["date"]) == (227, "2026-12-24")
    assert gl.seed_block(gl.G9_BLOCK) == gl.G9_BLOCK
    assert gl.seed_block() == gl.SEED_BLOCK == (9000, 10000)
    for other in ((672000, 673000), (9000, 736000)):
        with pytest.raises(ValueError, match="not a registered seed block"):
            gl.seed_block(other)


def test_every_guard_refuses_a_g9_seed_by_default():
    for guard in _guards(SEED):
        with pytest.raises(ValueError, match="block 9000-9999"):
            guard()


@pytest.mark.parametrize("seed", (SEED + 1, SEED + 63, 735999))
def test_every_guard_refuses_a_seed_off_the_spacing(seed):
    for guard in _guards(seed, allowed_block=gl.G9_BLOCK):
        with pytest.raises(ValueError, match="every 64th"):
            guard()


@pytest.mark.parametrize("seed", (9900, 736000, 671936))
def test_every_guard_refuses_a_seed_outside_the_named_block(seed):
    for guard in _guards(seed, allowed_block=gl.G9_BLOCK):
        with pytest.raises(ValueError, match="block 672000-735999"):
            guard()


def test_a_seed_on_the_spacing_passes_by_name():
    adapter, feed = _guards(SEED, allowed_block=gl.G9_BLOCK)[1:]
    with pytest.raises(ValueError, match="canonical learner class"):  # past the seed check
        adapter()
    assert feed().shape == (3, 1)


def test_neighbouring_seeds_share_no_position_over_64_batches():
    a, b = (gl.make_admission(**KW, seed=s, allowed_block=gl.G9_BLOCK) for s in PAIR)
    pa, pb = ({p for i in range(64) for p in _place(x, i)} for x in (a, b))
    assert len(pa) == len(pb) == 64 and not pa & pb


def test_batch_64_is_refused_whichever_count_it_comes_from():
    class Ledger:
        def problem_batches(self, problem_id):
            return 64

    by_id = gl.make_admission(**KW, seed=SEED, allowed_block=gl.G9_BLOCK)
    _place(by_id, 63)
    with pytest.raises(gl.SeedBlockSpent, match="^G9_BLOCK_BATCH: 64"):
        _place(by_id, 64)
    own = gl.make_admission(**KW, seed=SEED, allowed_block=gl.G9_BLOCK, per_problem_ledger=Ledger())
    with pytest.raises(gl.SeedBlockSpent):
        _place(own, 0)
    _place(gl.make_admission(**KW, seed=9900), 64)  # every other block goes on


def test_the_test_seed_counts_as_real_and_is_never_the_screens():
    assert SEED not in RED_SEEDS and SEED not in sc.SEEDS
    assert g9_recut_run.SEEDS[SEED].startswith("tests only")
    with pytest.raises(sc.ScreenRefused):
        sc.check_run(SEED, "gc.m1", sc.EPOCHS)


def test_the_confirmations_pose_names_the_block_twice_or_not_at_all():
    with home.throwaway_home():
        brain = make_brain(seed=SEED, persist=True)
        try:
            with pytest.raises(ValueError, match="block 9000-9999"):  # left out: refused
                growth_confirm.pose(brain, "c1d", SEED, "learned", 1)
            kw = sc.pose_for("c1d", SEED, 1)(brain, PROBLEMS["c1d"], "A0")
            assert kw.pop("allowed_block") == gl.G9_BLOCK  # and `make_admission` took the seed
            with pytest.raises(ValueError, match="block 9000-9999"):  # named to it alone
                brain.grower.pose_taught(brain, PROBLEMS["c1d"], **kw)
        finally:
            brain.close()


def test_without_the_block_the_confirmations_pose_is_unchanged(monkeypatch):
    seen = []
    monkeypatch.setattr(gl, "make_admission", lambda **k: seen.append(k))
    with home.throwaway_home():
        brain = make_brain(seed=9900, persist=True)
        try:
            kw = growth_confirm.pose(brain, "c1d", 9900, "learned", 1)[1]
            screen = sc.pose_for("c1d", 9900, 1)(brain, PROBLEMS["c1d"], "A0")
        finally:
            brain.close()
    assert set(kw) == {
        *("factory", "teach_schedule", "projections", "unit_arm", "k", "diagnosis", "epochs"),
        *("growth_fix", "admission", "feed_law", "scope"),
    }
    assert "allowed_block" not in screen
    assert [set(k) for k in seen] == [{"site", "centre_um", "density_per_mm2", "seed"}] * 2


def test_an_arm_that_could_need_64_batches_is_refused_before_it_is_taught(monkeypatch):
    with home.throwaway_home():
        brain = make_brain(seed=SEED, persist=True)
        try:
            ledger = brain.grower.ledger
            _arm().check_batches(brain, ("c1d",))  # 15
            with pytest.raises(g9_arms.G9ArmRefused, match="^G9_BLOCK_BATCHES: 156 "):
                _arm("A7").check_batches(brain, ("c1d",))
            real, one = _arm(), _arm()._pose(brain, PROBLEMS["c1d"])
            real._pose = lambda b, problem: one  # the count, not the poses
            four = ("c1d", "ii.xor", "ii.twin", "gc.easy")
            real.check_batches(brain, four)  # 60
            real.check_batches(brain, ("say.back",))  # registered beside PROBLEMS (reviewer C)
            with pytest.raises(g9_arms.G9ArmRefused, match="^G9_BLOCK_BATCHES: 75 "):
                real.check_batches(brain, (*four, "gc.m1x6"))
            # the budget the ledger opens is read, not a typed 15
            monkeypatch.setattr(type(ledger), "budget_for", lambda *a: 200.0)
            with pytest.raises(g9_arms.G9ArmRefused, match="^G9_BLOCK_BATCHES: 66 "):
                _arm().check_batches(brain, ("c1d",))
        finally:
            brain.close()


def test_a_controls_batches_are_counted_under_its_own_switch(monkeypatch):
    on, seen = [], []

    @contextlib.contextmanager
    def switch(brain, pid):
        on.append(pid)
        yield
        on.clear()

    control = g9_arms.Control(
        check=lambda *_: {}, teach=switch, pose=lambda b, p, kw: seen.append(list(on)) or kw
    )
    monkeypatch.setitem(g9_arms.CONTROL_MODULES, "T", __name__)
    monkeypatch.setattr(g9_arms, "control_of", lambda module, arm_id: control)
    with home.throwaway_home():
        brain = make_brain(seed=SEED, persist=True)
        try:
            _arm("T").check_batches(brain, ("c1d",))
        finally:
            brain.close()
    assert seen == [["c1d"]] and on == []


def test_a_run_refuses_too_many_batches_before_the_first_teach(monkeypatch):
    taught = []
    monkeypatch.setattr(g9_arms.G9Arm, "teach", lambda *a: taught.append(a))
    with pytest.raises(g9_arms.G9ArmRefused, match="^G9_BLOCK_BATCHES"):
        g9_recut_run.run_row(("c1d",), _arm("A7"), seed=SEED)
    assert taught == []


def test_a_stop_midway_is_a_void_row_and_writes_no_birth_row(monkeypatch):
    born, real = [], gl.Ledger.record_units
    monkeypatch.setattr(gl.Ledger, "next_batch_id", lambda self: 64 if born else 0)

    def record(self, *a, **k):
        born.append(a)
        return real(self, *a, **k)

    monkeypatch.setattr(gl.Ledger, "record_units", record)
    # the count before the start reads the same ledger: 0 batches so far
    row = sc.run_arm(SEED, "c1d", "A0", 1)
    assert row["void"].startswith("G9_BLOCK_BATCH: 64") and "solved" not in row
    assert len(born) == 1


def test_a_brain_in_the_block_goes_on_after_a_restart_only_with_the_block():
    problem = PROBLEMS["c1d"]
    with home.throwaway_home():
        brain = make_brain(seed=SEED, persist=True)
        try:
            kw = _arm()._pose(brain, problem)
            brain.grower.pose_taught(brain, problem, **kw)
            first = brain.grower.run("c1d")
            assert first.spend_units == 45
        finally:
            brain.close()
        brain = make_brain(seed=SEED, persist=True)
        try:
            kw = {**_arm()._pose(brain, problem), "factory": brain._g9_actors["c1d"].factory}
            without = {k: v for k, v in kw.items() if k != "allowed_block"}
            with pytest.raises(ValueError, match="block 9000-9999"):
                brain.grower.pose_taught(brain, problem, **without)
            brain.grower.pose_taught(brain, problem, **kw)
            brain.grower.ledger.new_teaching("c1d")
            assert brain.grower.run("c1d").spend_units == 90
            seeds = {r["unit_id"] for r in brain.grower.ledger.units()}
            assert len(seeds) == 90
        finally:
            brain.close()


@pytest.mark.pool  # spawns a brain child python
def test_a_screen_row_in_the_block_is_taught_saved_and_read():
    row = sc.run_arm(SEED, "c1d", "A0", 1)
    assert row["void"] is None and not row["rehearsal"]
    assert len(row["taught"]["passed"]) == sc.ATTEMPTS
    assert len(row["taught"]["unit_ids"]) == growth_confirm.UNITS
