"""R2 / T103 M4 (FR-038): boot hydration and _r2_sleep_learning make ZERO So101Arm.apply calls.

So101Arm.apply is the only path to motion. It is counted by a wrapper installed on the CLASS (the
brainstem file is not edited) that still calls through. Calls are counted inside a window around
the code under test (Brain._r2_boot for hydration; the _r2_sleep_learning call itself), so
construction-time arm traffic cannot hide or fake a result.

Scope: the window covers LEARNER hydration (Brain._r2_boot) and _r2_sleep_learning only.
Percept/grower hydration (Brain._attach_percept_transitions -> neuro.restore_transitions) and
Brain._sleep_tick are NOT covered here.

The Brain carries an arm by default: Brain.brain (LiveBrain).arm is an AutonomousArm whose .arm is
a So101Arm, and AutonomousArm.apply_observed calls self.arm.apply. The control proves the counter
can count: the same hydrated Brain, ticked awake, drives the arm and the counter moves.

Hydration is made non-trivial: the first Brain teaches A and B, checkpoints, runs one sleep
learning step and is closed latched (as test_real_sleep_redo_matches_complete_tick_in_new_process
does), so the restarted Brain's boot must REDO the journaled sleep event (ixn._redo_count == 1),
i.e. execute learner/structural effects. Every Brain is built inside throwaway_home(); the live
lake is never written.
"""

import gc
from contextlib import contextmanager

import pytest

# control: wake ticks allowed before the counter must have counted (HYPOTHESIS: one or two suffice)
WAKE_TICK_BUDGET = 40


@pytest.fixture
def arm_counter(monkeypatch):
    from snn_data_lake.brainstem.so101_arm import So101Arm

    real = So101Arm.apply
    calls = []

    def counting(self, *args, **kwargs):
        calls.append((args, kwargs))
        return real(self, *args, **kwargs)

    monkeypatch.setattr(So101Arm, "apply", counting)
    return calls


@contextmanager
def _window(calls):
    """Yields a one-item list that receives the number of apply calls made inside the block."""
    out = []
    start = len(calls)
    try:
        yield out
    finally:
        out.append(len(calls) - start)


@pytest.fixture
def boot_windows(monkeypatch, arm_counter):
    """Wrap Brain._r2_boot (the only boot hydration site): record each boot's apply-count."""
    from snn_data_lake.engine.brain import Brain

    real_boot = Brain._r2_boot
    windows = []

    def safe(self):
        start = len(arm_counter)
        try:
            return real_boot(self)
        finally:
            windows.append(len(arm_counter) - start)

    monkeypatch.setattr(Brain, "_r2_boot", safe)
    return windows


def _close(brain):
    brain.close()
    gc.collect()


def test_hydration_and_sleep_learning_make_zero_apply_calls_and_the_counter_counts_when_awake(
    arm_counter, boot_windows
):
    from snn_data_lake.brainstem.so101_arm import So101Arm
    from snn_data_lake.engine.brain import make_brain
    from snn_data_lake.substrate import home

    with home.throwaway_home():
        home.require_isolated_home()
        first = make_brain(seed=0, persist=True)
        try:
            assert first._r2_fault is None
            first.brain.teach("hello private r2", "GREET")
            first.brain.teach("set a private goal", "GOAL")
            assert first._flush_interaction_learner()
            with _window(arm_counter) as live_sleep:
                assert first._r2_sleep_learning() is True
            assert live_sleep == [0], "live sleep learning reached So101Arm.apply"
            # crash before the sleep checkpoint: the sleep event is journaled, its effect is not
            # checkpointed
            first._r2_close("constructed_crash", RuntimeError("before sleep checkpoint"))
        finally:
            _close(first)
        boot_windows.clear()

        second = make_brain(seed=0, persist=True)
        try:
            # reachability: an arm is attached by default and apply is the patched, counting wrapper
            assert isinstance(second.brain.arm.arm, So101Arm)
            assert So101Arm.apply.__name__ == "counting"
            # hydration really executed effects (not a vacuous empty boot)
            ixn = second.brain._ixn
            assert second._r2_fault is None, second._r2_fault
            assert ixn._hydration_count == 1 and ixn._redo_count == 1
            assert len(home.load_episodes(kinds=("sleep",))) == 1
            # FR-038: boot hydration made no motor call
            assert boot_windows == [0], f"hydration reached So101Arm.apply: {boot_windows}"

            # sleep learning on the restarted brain: zero motor calls, and it did real work
            before_events = len(home.load_episodes(kinds=("sleep",)))
            with _window(arm_counter) as sleep:
                assert second._r2_sleep_learning() is True
            assert len(home.load_episodes(kinds=("sleep",))) == before_events + 1
            assert sleep == [0], "_r2_sleep_learning reached So101Arm.apply"

            # CONTROL, not the method: the same brain ticked awake DOES drive the arm, so the
            # counter counts
            start = len(arm_counter)
            with _window(arm_counter) as awake:
                for _ in range(WAKE_TICK_BUDGET):
                    second._wake_tick()
                    if len(arm_counter) > start:
                        break
            assert awake[0] > 0, "counter never counted an awake action: it cannot prove a zero"
        finally:
            _close(second)
