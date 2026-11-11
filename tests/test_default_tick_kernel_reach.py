"""D14 R1: the default wake tick reaches the kernel (D14 PREREG R1, REACH-PROBE-PLAN KP1, small).

This file imports NO D14 module, so it runs on the BASE tree (f93f94f9) as well as the D14 tree:
RED on the base (0 reservoir percepts, 0 KernelTick.tick calls while the grower is fed), GREEN on
the D14 tree (one percept per feed tick, eight kernel ticks per percept). The feed ticks are
counted by CODE OBJECT (`Brain._wake_tick.__code__`); the counter has a planted positive.

Run: python -I -B -m pytest tests/test_default_tick_kernel_reach.py -p no:cacheprovider --no-cov
(from the worktree root; pyproject's pythonpath puts THIS tree's src first)."""

import sys

import numpy as np

from snn_data_lake.engine.brain import Brain, make_brain
from snn_data_lake.growth.grower import Grower
from snn_data_lake.reservoir import kernel_tick
from snn_data_lake.reservoir import recurrent_pool as rp

MAX_TICKS = 240  # a brain with an engine feeds on most awake ticks; the loop stops at WANT_FEEDS
WANT_FEEDS = 4
T_IN = 8


def _count(monkeypatch):
    seen = {"feeds": 0, "percepts": 0, "kernel": 0}
    wake = Brain._wake_tick.__code__
    real_observe, real_percept, real_tick = (
        Grower.observe,
        rp._Pool.percept,
        kernel_tick.KernelTick.tick,
    )

    def observe(self, *a, **k):
        if sys._getframe(1).f_code is wake:  # the brain's own wake-tick feed, by code object
            seen["feeds"] += 1
        return real_observe(self, *a, **k)

    def percept(self, x):
        seen["percepts"] += 1
        return real_percept(self, x)

    def tick(self, *a, **k):
        seen["kernel"] += 1
        return real_tick(self, *a, **k)

    monkeypatch.setattr(Grower, "observe", observe)
    monkeypatch.setattr(rp._Pool, "percept", percept)
    monkeypatch.setattr(kernel_tick.KernelTick, "tick", tick)
    return seen


def test_the_counter_counts_a_known_positive(monkeypatch):
    seen = _count(monkeypatch)
    pool = rp.make_pool("lsm", rp.R_B3_WITNESS["lsm"], rp.DEV_SEED, "carried", window=0)
    pool.percept(np.full(rp.N_IN, 0.5))  # one direct pool percept, no brain
    assert (seen["percepts"], seen["kernel"]) == (1, T_IN)  # the instrument sees what it should
    assert seen["feeds"] == 0  # and a pool call is not a brain feed tick


def test_r1_the_default_wake_tick_drives_the_pool_through_the_kernel(monkeypatch):
    brain = make_brain(seed=0, persist=False)
    assert brain.neuro is not None, "VOID: no engine, so no feed tick can exist on this host"
    seen = _count(monkeypatch)
    for _ in range(MAX_TICKS):
        brain.tick()
        if seen["feeds"] >= WANT_FEEDS:
            break
    assert seen["feeds"] >= WANT_FEEDS, "VOID: the brain made too few feed ticks to read"
    # exactly one percept per feed tick, eight kernel ticks per percept (T_in = 8): KT == 8 x P
    assert seen["percepts"] == seen["feeds"]
    assert seen["kernel"] == T_IN * seen["percepts"]
    res = getattr(brain, "_reservoir", None)  # absent on the base, where the asserts above are red
    if res is not None:
        assert (res.refusals, res.faults) == (0, 0)  # a clean run counts no refusal and no fault
    brain.close()


def test_a_brain_with_no_engine_ticks_no_pool(monkeypatch):
    monkeypatch.setattr(Brain, "_make_neuro", lambda self, seed, device: None)
    brain = make_brain(seed=0, persist=False)
    assert brain.neuro is None and brain.grower is None
    seen = _count(monkeypatch)
    for _ in range(60):
        brain.tick()
    assert seen["percepts"] == 0 and seen["kernel"] == 0  # A1.4: no engine, no pool tick
    brain.close()
