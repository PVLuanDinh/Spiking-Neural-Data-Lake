"""B (2026-12-11): an E-STOP pressed while a full-history stage chunk runs. The daemon has no lock:
one tick thread runs `b.tick()`, then the chat pump, then the arm pump (learn_daemon.py, pinned
below). The cockpit's E-STOP is queued (`Acts.submit`) and run by `Acts.pump` through the gated
arm. These reds use the real Acts/Turns queues and a real stage chunk; the brain and arm are stubs
that record every command the gated arm receives. No brainstem file is touched."""

import random
import re
import types
from pathlib import Path

import pytest
from test_full_history_refit import _engine, _Lake, _teach

from snn_data_lake.brainstem.arm_config import command_for
from snn_data_lake.engine import learn_daemon
from snn_data_lake.growth.neurogenesis_engine import NeurogenesisSelfImprove
from snn_data_lake.infra.cockpit import Acts, Turns

MOTION = command_for("shoulder_pan", 5)
SRC = Path(__file__).resolve().parents[1] / "src" / "snn_data_lake" / "engine" / "learn_daemon.py"


_PUMP = getattr(learn_daemon, "_pump_cockpit", None)  # PR 70 r1.1 (stacked) or None (this base)


def test_the_daemon_loop_order_is_what_the_reds_replay():
    """The order the reds below replay, pinned to the daemon's own source. Intent: the reds replay
    EXACTLY what the daemon does after a tick. Base: the loop body runs b.tick(), turns.pump,
    then acts.pump. Under PR 70 r1.1 that pin is WRONG by design (a queued stop is pumped
    BEFORE chat): the pumps moved into `_pump_cockpit`, so the loop must call it after the
    tick, and its body must pump a queued stop before any chat turn. The reds call
    `_pump_cockpit` itself when present."""
    body = SRC.read_text(encoding="utf-8")
    loop = body[body.index("while True:") :]
    if _PUMP is None:
        at = [
            loop.index(s) for s in ("b.tick()", "turns.pump(b, budget=1)", "acts.pump(b, budget=1)")
        ]
        assert at == sorted(at), at
        return
    assert loop.index("b.tick()") < loop.index("_pump_cockpit(b, turns, acts)")
    fn = body[body.index("def _pump_cockpit") :]
    fn = fn[: fn.index("\ndef ")]
    stop = fn.index("if acts.has_estop():")
    assert stop < fn.index("acts.pump(b, budget=1)") < fn.index("turns.pump(b, budget=1)"), fn


class _Arm:
    """Records what the gated arm receives; a latched arm moves nothing (the real gate's rule)."""

    def __init__(self):
        self.log, self.stopped = [], False
        self.arm = self  # PR 70's Acts reads brain.brain.arm.arm.stopped

    def apply_observed(self, cmd, deliberate=False):
        if cmd == "EMERGENCY_STOP":
            self.stopped = True
        self.log.append(("moved" if not self.stopped else "held", cmd))
        return {"stopped": self.stopped}


class _Brain:
    """Sleeps on a real full-history stage: every tick is one bounded chunk. `press` runs once,
    INSIDE the chunk (planted in the LIF step), like a click landing while the stage holds the
    thread. A chat turn that names a motion routes it through the gated arm, as respond() does."""

    def __init__(self, engine, press):
        self.engine, self.press = engine, press
        self.brain = types.SimpleNamespace(arm=_Arm())
        real = engine._counts

        def counts(model, rows, X):
            if self.press is not None:
                self.press(), setattr(self, "press", None)
            return real(model, rows, X)

        engine._counts = counts

    def tick(self):
        self.engine._fh_advance()

    def respond(self, text, human=False):
        self.brain.arm.apply_observed(text, deliberate=True)
        return {"reply": "", "route": "act (gated arm/lake command)"}


def _mid_stage():
    rng, lake = random.Random(3), _Lake()
    e = _engine(60, True, 3, lake)
    prev = _teach(e, [0, 1], 50, rng, None)
    e.tick()
    _teach(e, [2, 3], 80, rng, prev)
    e.tick()
    e.backfill_archive(e._n_evicted)  # a rebuild stage over every archived pair, in chunks
    assert not e._store_ready() and e._stage["kind"] == "rebuild"
    return e


def _daemon(b, turns, acts, ticks):
    for _ in range(ticks):  # learn_daemon's loop body, in its pinned order
        b.tick()
        if _PUMP is not None:
            _PUMP(b, turns, acts)
        else:
            turns.pump(b, budget=1)
            acts.pump(b, budget=1)
        b.brain.arm.apply_observed(MOTION)  # the next tick's own motion attempt


def test_an_estop_pressed_inside_a_stage_chunk_runs_before_any_motion(monkeypatch):
    e = _mid_stage()
    monkeypatch.setattr(NeurogenesisSelfImprove, "BIRTH_CHUNK_S", 0.0)  # chunk per batch
    monkeypatch.setattr(NeurogenesisSelfImprove, "_STAGE_BATCH", 4)
    turns, acts = Turns(), Acts()
    b = _Brain(e, press=lambda: acts.submit("EMERGENCY_STOP"))
    _daemon(b, turns, acts, 3)
    assert b.press is None, "the press must land inside a chunk"
    log = b.brain.arm.log
    assert log and log[0] == ("held", "EMERGENCY_STOP"), log
    assert all(k == "held" for k, _ in log), log  # nothing moved after the stop either


@pytest.mark.xfail(
    strict=True,
    reason="FINDING for A+B: Acts is FIFO, one per tick; a motion queued "
    "before the E-STOP runs first (not caused by this row; fix owned by draft PR 70, steps 6-8)",
)
def test_a_motion_queued_before_the_estop_does_not_run_first():
    e = _mid_stage()
    turns, acts = Turns(), Acts()
    acts.submit(MOTION)
    b = _Brain(e, press=lambda: acts.submit("EMERGENCY_STOP"))
    _daemon(b, turns, acts, 1)
    assert not [c for k, c in b.brain.arm.log if k == "moved"], b.brain.arm.log


@pytest.mark.xfail(
    strict=True,
    reason="FINDING for A+B: the chat pump runs before the arm pump, and "
    "a human chat turn routes motion through the gated arm "
    "(not caused by this row; fix owned by draft PR 70, steps 6-8)",
)
def test_a_chat_motion_does_not_run_before_a_pending_estop():
    e = _mid_stage()
    turns, acts = Turns(), Acts()
    b = _Brain(e, press=lambda: (turns.submit(MOTION), acts.submit("EMERGENCY_STOP")))
    _daemon(b, turns, acts, 1)
    assert not [c for k, c in b.brain.arm.log if k == "moved"], b.brain.arm.log


def test_red_reads_motion():  # a test of the test: with no E-STOP the stub does report motion
    arm = _Arm()
    arm.apply_observed(MOTION)
    assert arm.log == [("moved", MOTION)] and re.match(r"JOINT_", MOTION)
