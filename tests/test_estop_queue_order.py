"""A queued E-STOP goes first, and stale motion never runs (design r1.1,
specs/022-unified-brain-arc/evidence/estop-queue-order-DESIGN-1211-r1.md).

The latch alone cannot be the guarantee: a stop this process tripped clears on HOME from anyone,
and the daemon's `NORD_ESTOP_SELF_CLEAR` applies HOME on its own. So `Acts` drops, never applies,
(a) every command queued before an E-STOP and (b) every command still queued when a stop it saw
clears. The self-clear is reproduced as the loop does it: an automated `apply_observed("HOME")`.

Run: pytest tests/test_estop_queue_order.py
"""

import threading

import pytest

from snn_data_lake.engine.brain import make_brain
from snn_data_lake.infra.cockpit import Acts

MOVE_A = "JOINT_SHOULDER_PAN_ROTATE(+20deg)"
MOVE_B = "JOINT_ELBOW_FLEX_ROTATE(+20deg)"


@pytest.fixture
def brain():
    b = make_brain(seed=0, persist=False)
    b.brain.arm.arm.apply("HOME")
    yield b
    b.close()


def _theta(b):
    return list(b.brain.arm.arm.state()["theta_deg"])


def _same(x, y, tol=1e-9):
    return all(abs(a - c) < tol for a, c in zip(x, y, strict=True))


def _self_clear(b):
    st = b.brain.arm.apply_observed("HOME")  # what autonomous_loop's self-clear calls
    assert not st["stopped"]


def _drain(acts, b):
    while acts.pending():
        acts.pump(b, budget=1)


@pytest.mark.parametrize("rearm", ["self_clear", "cockpit_home"])
def test_o1_motion_queued_before_a_stop_never_runs(brain, rearm):
    acts = Acts()
    ta, _ = acts.submit(MOVE_A)
    tb, _ = acts.submit(MOVE_B)
    ts, _ = acts.submit("EMERGENCY_STOP")
    acts.pump(brain, budget=1)
    assert brain.brain.arm.arm.state()["stopped"], "the E-STOP was not applied first"
    for t in (ta, tb):
        rec = acts.result(t)
        assert rec["applied"] is False
        assert rec["reason"] == f"dropped: superseded by E-STOP ticket {ts}"
    if rearm == "self_clear":
        _self_clear(brain)
    else:
        acts.submit("HOME")
    _drain(acts, brain)
    homed = _theta(brain)
    _drain(acts, brain)
    assert _same(homed, _theta(brain)), "a stale command moved the arm after the re-arm"
    assert not brain.brain.arm.arm.state()["stopped"]


@pytest.mark.parametrize("n", [1, 5, 64])
def test_o2_a_stop_behind_n_commands_runs_first(brain, n):
    acts = Acts()
    before = _theta(brain)
    tids = [acts.submit(MOVE_A)[0] for _ in range(n)]
    ts, _ = acts.submit("EMERGENCY_STOP")
    assert acts.pump(brain, budget=1) == 1
    assert brain.brain.arm.arm.state()["stopped"]
    # The stop's own hold step lets the pose settle by ~0.002 deg; a 20 deg move is ~10^4 larger.
    assert _same(before, _theta(brain), tol=0.05), "a command ahead of the stop moved the arm"
    assert acts.result(ts)["applied"] is True
    # Records are kept for the last _REPLY_KEEP (64) tickets; at n=64 the oldest is evicted.
    assert all(acts.result(t)["applied"] is False for t in tids[-60:])
    assert acts.pending() == 0


def test_o3_fifo_without_a_stop_and_after_one(brain):
    acts = Acts()
    tids = [acts.submit(c)[0] for c in (MOVE_A, MOVE_B, MOVE_A)]
    for _ in tids:
        acts.pump(brain, budget=1)
    assert acts._order[-3:] == tids, "commands ran out of submission order"
    assert all(acts.result(t)["applied"] is True for t in tids)
    ts, _ = acts.submit("EMERGENCY_STOP")
    after = [acts.submit(c)[0] for c in (MOVE_A, MOVE_B)]
    acts.pump(brain, budget=3)
    assert acts._order[-3:] == [ts, *after], "commands after a stop lost their FIFO order"
    assert all(acts.result(t)["stopped"] for t in after), "the latch must swallow them"


def test_o4_tickets_and_later_stops_are_recorded(brain):
    acts = Acts()
    ts, _ = acts.submit("EMERGENCY_STOP")
    tm, _ = acts.submit(MOVE_A)
    ts2, _ = acts.submit("EMERGENCY_STOP")
    acts.pump(brain, budget=1)
    assert acts.result(ts)["applied"] is True and acts.result(ts)["stopped"] is True
    rec2 = acts.result(ts2)
    assert rec2["applied"] is False
    assert rec2["reason"] == f"folded into E-STOP ticket {ts}; no-op"
    assert acts.result(tm) is None, "a command queued after the stop keeps its place"
    assert acts.pending() == 1


def test_o8_a_command_submitted_while_stopped_never_runs_after_a_clear(brain):
    acts = Acts()
    ts, _ = acts.submit("EMERGENCY_STOP")
    acts.pump(brain, budget=1)
    ta, _ = acts.submit(MOVE_A)
    _self_clear(brain)
    homed = _theta(brain)
    _drain(acts, brain)
    assert _same(homed, _theta(brain)), "a command submitted while stopped moved the arm"
    assert acts.result(ta)["reason"] == f"dropped: submitted while stopped (ticket {ta})"


def test_o8_reflex_stop_seen_by_a_pump_also_drops(brain):
    acts = Acts()
    brain.brain.arm.arm.apply("EMERGENCY_STOP")  # not through Acts: the reflex's own stop
    acts.pump(brain, budget=1)  # the daemon pumps every tick, so it sees the stop
    ta, _ = acts.submit(MOVE_A)
    _self_clear(brain)
    homed = _theta(brain)
    _drain(acts, brain)
    assert _same(homed, _theta(brain))
    assert acts.result(ta)["applied"] is False


def test_has_estop_reports_a_queued_stop():
    acts = Acts()
    acts.submit(MOVE_A)
    assert not acts.has_estop()
    acts.submit("EMERGENCY_STOP")
    assert acts.has_estop()


def test_o7_submit_racing_pumps_loses_nothing(brain):
    acts = Acts()
    tids = []
    seen = []
    real = acts._record
    acts._record = lambda t, r: (seen.append(t), real(t, r))

    def feed():
        for i in range(200):
            tids.append(acts.submit("EMERGENCY_STOP" if i % 37 == 0 else "HOLD")[0])

    t = threading.Thread(target=feed)
    t.start()
    while t.is_alive() or acts.pending():
        acts.pump(brain, budget=3)
    t.join()
    _drain(acts, brain)
    assert sorted(seen) == sorted(tids), "a ticket got no record, or more than one"


class _SlowTurns:
    """A planted chat turn that records whether the arm was already latched when it ran."""

    def __init__(self, b):
        self.b, self.seen = b, []

    def pump(self, b, budget=1):
        self.seen.append(bool(self.b.brain.arm.arm.stopped))


def test_o5_daemon_pumps_a_queued_stop_before_the_chat_turn(brain):
    from snn_data_lake.engine.learn_daemon import _pump_cockpit

    acts, turns = Acts(), _SlowTurns(brain)
    acts.submit("EMERGENCY_STOP")
    _pump_cockpit(brain, turns, acts)
    assert turns.seen == [True], "respond() ran before the queued E-STOP latched the arm"
    acts.submit(MOVE_A)
    _pump_cockpit(brain, turns, acts)  # no stop queued: the historical order, chat first
    assert turns.seen == [True, True]


def test_o6_ingest_applies_a_queued_stop_before_each_respond(brain):
    import inspect

    from snn_data_lake.engine import learn_daemon

    acts = Acts()
    assert learn_daemon._estop_before_respond(brain, acts) is False
    acts.submit("EMERGENCY_STOP")
    assert learn_daemon._estop_before_respond(brain, acts) is True
    assert brain.brain.arm.arm.stopped
    lines = [ln.strip() for ln in inspect.getsource(learn_daemon.main).splitlines()]
    calls = [i for i, ln in enumerate(lines) if ln.startswith("b.respond(")]
    assert calls, "the ingest respond() call moved; re-point this check"
    for i in calls:
        assert lines[i - 1].startswith("_estop_before_respond(b, acts)"), (
            "a respond() in the daemon loop is not preceded by the E-STOP check"
        )


class _ChatHome:
    """A human chat turn that re-arms through the chat route (deliberate, as respond() does)."""

    def pump(self, b, budget=1):
        b.brain.arm.apply_observed("HOME", deliberate=True)


class _Quiet:
    def pump(self, b, budget=1):
        pass


def test_r12_stop_and_chat_clear_in_one_tick_still_drop_stale_motion(brain):
    from snn_data_lake.engine.learn_daemon import _pump_cockpit

    acts = Acts()
    ta, _ = acts.submit(MOVE_A)
    brain.brain.arm.arm.apply("EMERGENCY_STOP")  # the tick's reflex trip
    _pump_cockpit(brain, _ChatHome(), acts)  # same tick: a human chat HOME clears it
    homed = _theta(brain)
    _drain(acts, brain)
    assert _same(homed, _theta(brain)), "motion queued before a same-tick stop moved the arm"
    assert acts.result(ta)["reason"] == f"dropped: submitted while stopped (ticket {ta})"


def test_r12_stop_and_self_clear_in_adjacent_ticks_drop_stale_motion(brain):
    from snn_data_lake.engine.learn_daemon import _pump_cockpit

    acts = Acts()
    ta, _ = acts.submit(MOVE_A)
    brain.brain.arm.arm.apply("EMERGENCY_STOP")  # tick N: reflex trip
    _pump_cockpit(brain, _Quiet(), acts)
    _self_clear(brain)  # tick N+1: the loop's self-clear
    homed = _theta(brain)
    _pump_cockpit(brain, _Quiet(), acts)
    assert _same(homed, _theta(brain)), "motion queued before the stop moved the arm"
    rec = acts.result(ta)  # pumped in tick N, while latched: swallowed, never moved
    assert rec["stopped"] is True and "latched" in rec["note"], rec


def test_r12_chat_motion_typed_while_stopped_is_refused_after_the_clear(brain):
    from snn_data_lake.engine.learn_daemon import _pump_cockpit
    from snn_data_lake.infra.cockpit import Turns

    assert brain.brain._nl.interpret("close the effector").get("kind") == "arm"
    acts = Acts()
    turns = Turns(acts)
    acts.submit("EMERGENCY_STOP")
    _pump_cockpit(brain, turns, acts)  # the stop latches
    held = turns.submit("close the effector")  # pumped while still stopped: the gate refuses it
    _pump_cockpit(brain, turns, acts)
    assert "frozen" in turns.result(held)["reply"]
    tc = turns.submit("close the effector")  # typed while stopped, pumped after the clear
    _self_clear(brain)
    homed = _theta(brain)
    _pump_cockpit(brain, turns, acts)
    rec = turns.result(tc)
    assert rec["route"] == "act (refused: submitted while stopped)", rec
    assert _same(homed, _theta(brain))
    later = turns.submit("close the effector")  # typed after the clear: a new intent, it runs
    _pump_cockpit(brain, turns, acts)
    assert turns.result(later)["reply"].startswith("Done"), turns.result(later)


def test_y5_the_daemon_wires_the_refit_yield_to_a_queued_stop(brain):
    from snn_data_lake.engine.learn_daemon import _wire_estop_yield

    if brain.neuro is None:
        pytest.skip("no torch tier: no refit engine")
    acts = Acts()
    _wire_estop_yield(brain, acts)
    acts.submit(MOVE_A)
    assert brain.neuro.abort_check() is False
    acts.submit("EMERGENCY_STOP")
    assert brain.neuro.abort_check() is True
    assert acts.pending() == 2, "the peek consumed or dropped an entry"
    assert acts._order == [], "the peek applied an entry"


def test_r13_a_turn_typed_before_an_unseen_stop_is_refused_after_stop_and_clear(brain):
    from snn_data_lake.infra.cockpit import Turns

    acts = Acts()
    turns = Turns(acts)
    tc = turns.submit("close the effector")  # stamped at epoch e (even): the stop is not seen yet
    brain.brain.arm.arm.apply("EMERGENCY_STOP")
    acts.observe(brain)  # e + 1
    _self_clear(brain)
    acts.observe(brain)  # e + 2: even again, but not the stamped epoch
    assert acts.epoch() == 2
    homed = _theta(brain)
    turns.pump(brain)
    assert turns.result(tc)["route"] == "act (refused: submitted while stopped)"
    assert _same(homed, _theta(brain)), "a turn typed before the stop moved the arm after it"


def test_r13_the_refusal_sits_where_motion_is_applied(brain, monkeypatch):
    from snn_data_lake.infra.cockpit import Turns

    monkeypatch.setattr(Turns, "_is_arm", staticmethod(lambda b, t: False))  # misclassified
    acts = Acts()
    turns = Turns(acts)
    tc = turns.submit("close the effector")
    brain.brain.arm.arm.apply("EMERGENCY_STOP")
    acts.observe(brain)
    _self_clear(brain)
    acts.observe(brain)
    homed = _theta(brain)
    effector = brain.brain.arm.arm.state().get("effector")
    turns.pump(brain)
    rec = turns.result(tc)
    assert "error" not in rec and rec["reply"], "the non-arm reply must still be allowed"
    assert "no motion" in rec["motion_refused"], rec
    assert _same(homed, _theta(brain))
    assert brain.brain.arm.arm.state().get("effector") == effector, "the effector moved"
    assert "apply_observed" not in vars(brain.brain.arm), "the passage was not restored"


def test_r14_a_stop_inside_a_swapped_respond_reaches_the_gate(brain):
    from snn_data_lake.infra.cockpit import Turns

    seen = []

    def fake_respond(text, human=False):  # a reflex-shaped stop sent through the passage
        seen.append(brain.brain.arm.apply_observed("EMERGENCY_STOP"))
        brain.brain.arm.apply_observed(MOVE_A)
        return {"reply": "ok", "route": "test"}

    brain.respond = fake_respond
    homed = _theta(brain)
    out, refused = Turns._respond_without_motion(brain, "anything")
    assert brain.brain.arm.arm.stopped, "the swap swallowed an E-STOP"
    assert seen[0]["stopped"] is True
    assert refused == [MOVE_A]
    assert _same(homed, _theta(brain), tol=0.05)
    assert "apply_observed" not in vars(brain.brain.arm), "the passage was not restored"


def test_r14_a_stop_typed_during_a_stop_runs_after_the_clear(brain):
    from snn_data_lake.infra.cockpit import Turns

    acts = Acts()
    turns = Turns(acts)
    brain.brain.arm.arm.apply("EMERGENCY_STOP")
    acts.observe(brain)
    tc = turns.submit("stop")  # typed during the stop
    _self_clear(brain)
    acts.observe(brain)  # the epoch moved
    homed = _theta(brain)
    turns.pump(brain)
    assert brain.brain.arm.arm.stopped, "a stop typed during a stop was refused after the clear"
    assert "motion_refused" not in turns.result(tc)
    assert _same(homed, _theta(brain), tol=0.05)
    assert "apply_observed" not in vars(brain.brain.arm), "the passage was not restored"


#: Every call of `apply_observed` in src, by (file, enclosing scope). Turns' motion swap (r1.3/r1.4)
#: is safe only because all of these run on the daemon's tick thread, which the swapped respond()
#: holds. A new caller, or one moved to another thread, fails this until that is re-argued.
_APPLY_OBSERVED_CALLERS = {
    ("snn_data_lake/engine/autonomous_loop.py", "AutonomousArm.step"),
    ("snn_data_lake/engine/live_brain.py", "LiveBrain.converse"),
    ("snn_data_lake/infra/cockpit.py", "Acts.pump"),
}


def test_r14_apply_observed_callers_are_pinned():
    import ast
    import pathlib

    src = pathlib.Path(__file__).resolve().parents[1] / "src"
    found = set()

    def walk(node, scope, rel):
        for ch in ast.iter_child_nodes(node):
            defs = (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)
            inner = [*scope, ch.name] if isinstance(ch, defs) else scope
            if (
                isinstance(ch, ast.Call)
                and isinstance(ch.func, ast.Attribute)
                and ch.func.attr == "apply_observed"
            ):
                found.add((rel, ".".join(scope)))
            walk(ch, inner, rel)

    for p in (src / "snn_data_lake").rglob("*.py"):
        walk(ast.parse(p.read_text(encoding="utf-8")), [], p.relative_to(src).as_posix())
    assert found == _APPLY_OBSERVED_CALLERS, (
        f"apply_observed callers changed: {sorted(found ^ _APPLY_OBSERVED_CALLERS)} -- re-argue "
        "that Turns._respond_without_motion's swap is single-threaded before updating this pin"
    )
