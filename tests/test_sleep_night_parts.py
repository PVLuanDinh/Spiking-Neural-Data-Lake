"""G6 (e): a night saved in parts (`staged_sleep_bout.run_night`): stopped, killed, gone on with,
refused. Design: docs/handoff/G6-SOLVE-SLEEP-DESIGN-1228.md section 3. Scratch homes only."""

import pytest
import test_r2_replay_hydration as r2
from test_r2_replay_hydration import (
    _close_for_restart,
    _private_brain,
    _teach_a,
    _teach_b,
)

from snn_data_lake.engine import staged_sleep_bout as ssb


def _stage(name, n):
    return name, {"presentations": n, "structural_candidates": None}


CYCLE = [_stage("nrem", 4), _stage("rem", 2), _stage("nrem", 4)]
NIGHT = CYCLE * 2  # parts: nrem rem / nrem nrem rem / nrem
SEED = 3


def _state(brain):
    """The whole learned state but its place in the journal, which names the last writer."""
    state = r2._semantic(brain)
    del state["learner"]["state"]["tree"]["attrs"]["_cursor"]
    return state


def _taught():
    context = _private_brain()
    brain, _ = context.__enter__()
    _teach_a(brain)
    _teach_b(brain)
    return context, brain


@pytest.fixture
def brain():
    context, made = _taught()
    yield made
    context.__exit__(None, None, None)


@pytest.fixture(scope="module")
def whole():
    """The state after the uninterrupted night, and before it."""
    context, made = _taught()
    before = _state(made)
    reports, done, total = ssb.run_night(made, NIGHT, rng_seed=SEED)
    assert (len(reports), done, total) == (3, 3, 3)
    after = _state(made)
    context.__exit__(None, None, None)
    assert after != before
    return after


def _after(n):
    """A `stop` that ends the night after `n` parts."""
    asked = []
    return lambda: asked.append(1) or len(asked) > n


def _again(brain):
    from snn_data_lake.engine.brain import make_brain

    _close_for_restart(brain)
    return make_brain(seed=0, persist=True)


def test_a_night_is_cut_after_each_rem_and_before_each_flat():
    parts = ssb.night_parts(NIGHT, 7)
    assert [[s[0] for s in p] for p, _ in parts] == [
        ["nrem", "rem"],
        ["nrem", "nrem", "rem"],
        ["nrem"],
    ]
    assert [seed for _, seed in parts] == [7000, 7001, 7002]
    assert len(ssb.night_parts([_stage("flat", 4)] * 3, 0)) == 3
    assert ssb.night_parts([_stage("nrem", 4), _stage("rem", 2), _stage("rem", 2)], 0)[1:] == []
    with pytest.raises(ValueError, match="at most"):
        ssb.night_parts([_stage("flat", 1)] * 1001, 0)


@pytest.mark.parametrize("cut", [1, 2])
def test_a_stopped_night_goes_on_in_a_later_start_and_ends_the_same(brain, whole, cut):
    _, done, total = ssb.run_night(brain, NIGHT, rng_seed=SEED, stop=_after(cut))
    assert (done, total) == (cut, 3) and _state(brain) != whole
    again = _again(brain)
    reports, done, _ = ssb.run_night(again, NIGHT, rng_seed=SEED)
    assert (len(reports), done) == (3 - cut, 3)
    assert _state(again) == whole
    assert ssb.run_night(again, NIGHT, rng_seed=SEED) == ([], 3, 3)  # whole: nothing more
    assert _state(again) == whole
    again.close()


def test_a_kill_after_a_parts_save_and_before_its_checkpoint_loses_nothing(brain, whole):
    ssb.run_night(brain, NIGHT, rng_seed=SEED, stop=_after(2))
    brain._r2_close("constructed_crash", RuntimeError("before the checkpoint"))
    again = _again(brain)
    assert again.brain._ixn._redo_count > 0
    _, done, _ = ssb.run_night(again, NIGHT, rng_seed=SEED)
    assert done == 3 and _state(again) == whole
    again.close()


def test_a_lesson_after_the_first_part_ends_the_night(brain):
    ssb.run_night(brain, NIGHT, rng_seed=SEED, stop=_after(1))
    _teach_a(brain)
    state = _state(brain)
    with pytest.raises(ssb.NightRefused, match="NIGHT_TAUGHT_INTO"):
        ssb.run_night(brain, NIGHT, rng_seed=SEED)
    assert _state(brain) == state


def test_a_bout_out_of_its_place_is_refused(brain):
    ssb.run_night(brain, NIGHT, rng_seed=SEED, stop=_after(1))
    ssb.run_bout(brain, CYCLE, rng_seed=99)  # another night's bout, before this one is whole
    with pytest.raises(ssb.NightRefused, match="NIGHT_OUT_OF_ORDER"):
        ssb.run_night(brain, NIGHT, rng_seed=SEED)


def test_a_part_without_the_ones_before_it_is_refused(brain):
    part, seed = ssb.night_parts(NIGHT, SEED)[1]
    ssb.run_bout(brain, part, rng_seed=seed)
    with pytest.raises(ssb.NightRefused, match="NIGHT_OUT_OF_ORDER"):
        ssb.run_night(brain, NIGHT, rng_seed=SEED)


@pytest.mark.parametrize("when", ["between two calls", "between two parts"])
def test_a_learner_that_moved_since_the_last_part_is_refused(brain, when):
    neuron = brain.brain._ixn.neurons[0]

    def move():
        neuron.w = [w + 0.25 for w in neuron.w]

    if when == "between two calls":
        ssb.run_night(brain, NIGHT, rng_seed=SEED, stop=_after(1))
        move()
        stop = None
    else:
        asked = []

        def stop():
            asked.append(1)
            if len(asked) == 2:
                move()

    with pytest.raises(ssb.NightRefused, match="NIGHT_MOVED"):
        if (
            when == "between two parts"
        ):  # `stop` is asked before the check, so its own change is seen
            ssb.run_night(brain, NIGHT, rng_seed=SEED, stop=stop)
        ssb.run_night(brain, NIGHT, rng_seed=SEED)


def test_a_brain_that_saves_nothing_has_no_night_to_go_on_with():
    with pytest.raises(ValueError, match="saving brain"):
        ssb.run_night(ssb._Brain(), NIGHT, rng_seed=0)


def test_another_night_after_a_whole_one_starts_at_its_own_first_part(brain, whole):
    ssb.run_night(brain, NIGHT, rng_seed=SEED)
    _teach_a(brain)
    _, done, total = ssb.run_night(brain, NIGHT, rng_seed=SEED + 1)
    assert (done, total) == (3, 3) and _state(brain) != whole
    assert ssb.run_night(brain, NIGHT, rng_seed=SEED)[0] == []  # the first one stays whole
