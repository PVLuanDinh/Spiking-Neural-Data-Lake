"""A queued E-STOP goes first, and stale motion never runs (design r1.1,
specs/022-unified-brain-arc/evidence/estop-queue-order-DESIGN-1211-r1.md).

The latch alone cannot be the guarantee: a stop this process tripped clears on HOME from anyone,
and the daemon's `NORD_ESTOP_SELF_CLEAR` applies HOME on its own. So `Acts` drops, never applies,
(a) every command queued before an E-STOP and (b) every command still queued when a stop it saw
clears. The self-clear is reproduced as the loop does it: an automated `apply_observed("HOME")`.

Run: pytest tests/test_estop_queue_order.py
"""

import gc
import threading

import pytest

from snn_data_lake.engine.brain import make_brain
from snn_data_lake.infra.cockpit import Acts

MOVE_A = "JOINT_SHOULDER_PAN_ROTATE(+20deg)"
MOVE_B = "JOINT_ELBOW_FLEX_ROTATE(+20deg)"


@pytest.fixture(autouse=True)
def release_brain_cycles():
    yield
    gc.collect()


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


def _clear_operator_stop(b):
    """A cockpit E-STOP is an operator stop (PR 72): the automated self-clear may not lift it,
    so the clear in these tests is the human's deliberate HOME, after checking the refusal."""
    assert b.brain.arm.arm.state()["latch_source"] == "operator"
    assert b.brain.arm.apply_observed("HOME")["stopped"], "automation cleared an operator stop"
    assert not b.brain.arm.apply_observed("HOME", deliberate=True)["stopped"]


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
        _clear_operator_stop(brain)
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


def test_o4_tickets_and_earlier_stops_are_recorded(brain):
    acts = Acts()
    ts, _ = acts.submit("EMERGENCY_STOP")
    tm, _ = acts.submit(MOVE_A)
    ts2, _ = acts.submit("EMERGENCY_STOP")
    tm2, _ = acts.submit(MOVE_A)
    acts.pump(brain, budget=1)
    assert acts.result(ts2)["applied"] is True and acts.result(ts2)["stopped"] is True
    rec = acts.result(ts)
    assert rec["applied"] is False
    assert rec["reason"] == f"folded into E-STOP ticket {ts2}; no-op"
    assert acts.result(tm)["reason"] == f"dropped: superseded by E-STOP ticket {ts2}"
    assert acts.result(tm2) is None, "a command queued after the last stop keeps its place"
    assert acts.pending() == 1


def test_o8_a_command_submitted_while_stopped_never_runs_after_a_clear(brain):
    acts = Acts()
    ts, _ = acts.submit("EMERGENCY_STOP")
    acts.pump(brain, budget=1)
    ta, _ = acts.submit(MOVE_A)
    _clear_operator_stop(brain)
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
    assert (
        "operator stop held" in turns.result(held)["reply"]
    )  # PR 72: a cockpit stop is an operator stop
    tc = turns.submit("close the effector")  # typed while stopped, pumped after the clear
    _clear_operator_stop(brain)
    homed = _theta(brain)
    _pump_cockpit(brain, turns, acts)
    rec = turns.result(tc)
    assert rec["route"] == "act (refused: submitted while stopped)", rec
    assert _same(homed, _theta(brain))
    later = turns.submit("close the effector")  # typed after the clear: a new intent, it runs
    _pump_cockpit(brain, turns, acts)
    assert turns.result(later)["reply"].startswith("Done"), turns.result(later)


#: Every call of `apply_observed` in src, by (file, enclosing scope). Turns' motion swap (r1.3/r1.4)
#: is safe only because all of these run on the daemon's tick thread, which the swapped respond()
#: holds. A new caller, or one moved to another thread, fails this until that is re-argued.
_APPLY_OBSERVED_CALLERS = {
    ("snn_data_lake/engine/autonomous_loop.py", "AutonomousArm.step"),
    # 2026-12-22 (PR 61, reviewer C): step's own recovery reflex moved into a helper, its `not
    # stopped` guard with it. Only `step` calls it, synchronously, so it is on the same thread;
    # _RECOVERY_CALLERS below pins that.
    ("snn_data_lake/engine/autonomous_loop.py", "AutonomousArm._postural_recovery"),
    ("snn_data_lake/engine/live_brain.py", "LiveBrain.converse"),
    ("snn_data_lake/infra/cockpit.py", "Acts.pump"),
}
_RECOVERY_CALLERS = {("snn_data_lake/engine/autonomous_loop.py", "AutonomousArm.step")}


def test_r14_apply_observed_callers_are_pinned():
    import ast
    import pathlib

    src = pathlib.Path(__file__).resolve().parents[1] / "src"
    found, recovery = set(), set()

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
            if isinstance(ch, ast.Attribute) and ch.attr == "_postural_recovery":
                recovery.add((rel, ".".join(scope)))  # any reference, a thread target included
            walk(ch, inner, rel)

    for p in (src / "snn_data_lake").rglob("*.py"):
        walk(ast.parse(p.read_text(encoding="utf-8")), [], p.relative_to(src).as_posix())
    assert recovery == _RECOVERY_CALLERS, sorted(recovery ^ _RECOVERY_CALLERS)
    assert found == _APPLY_OBSERVED_CALLERS, (
        f"apply_observed callers changed: {sorted(found ^ _APPLY_OBSERVED_CALLERS)} -- re-argue "
        "that Turns._respond_without_motion's swap is single-threaded before updating this pin"
    )


@pytest.mark.parametrize("way", ["during a chat HOME", "slow teaching after a self-clear"])
def test_a_stop_pressed_after_a_clear_is_never_dropped(brain, way):
    """A clear that no pump made is seen only at the next pump. A stop pressed in between is newer
    than the clear, and dropping it would leave the arm free. Queued motion is still dropped."""
    from snn_data_lake.engine.learn_daemon import _pump_cockpit, _stops_while
    from snn_data_lake.infra.cockpit import Turns

    acts = Acts()
    arm = brain.brain.arm.arm
    if way == "during a chat HOME":
        acts.submit("EMERGENCY_STOP")
        _pump_cockpit(brain, Turns(acts), acts)
        turns, real = Turns(acts), brain.respond

        def respond(text, **kw):
            out = real(text, **kw)
            assert not arm.stopped
            pressed.extend([acts.submit(MOVE_A)[0], acts.submit("EMERGENCY_STOP")[0]])
            return out

        pressed, brain.respond = [], respond
        turns.submit("home")
        _pump_cockpit(brain, turns, acts)
    else:
        arm.apply("EMERGENCY_STOP")  # a reflex trip
        _pump_cockpit(brain, _Quiet(), acts)
        _self_clear(brain)  # the next tick's self-clear; the same tick starts slow teaching
        pressed = [acts.submit(MOVE_A)[0], acts.submit("EMERGENCY_STOP")[0]]
        looks = iter([True, True, False])
        _stops_while(brain, Turns(acts), acts, lambda seconds: next(looks))
    assert arm.stopped and arm.latch_source == "operator", acts.result(pressed[1])
    assert not acts.result(pressed[0])["applied"] and acts.result(pressed[1])["applied"]


def test_a_home_pressed_between_two_stops_does_not_clear_the_later_one(brain):
    """Reviewers C and D, 2027-01-02."""
    acts = Acts()
    presses = ("EMERGENCY_STOP", "HOME", "EMERGENCY_STOP", "HOME")
    for last in (3, 4):  # a HOME after the last stop is newer, and clears it
        tickets = [acts.submit(c)[0] for c in presses[:last]]
        _drain(acts, brain)
        assert brain.brain.arm.arm.stopped is (last == 3)
        assert [acts.result(t)["applied"] for t in tickets] == [False, False, True, True][:last]


def test_a_stop_pressed_after_a_typed_home_outdates_it(brain):
    """Reviewer C, 2027-01-02: the arm is stopped already, so only the press says it is newer."""
    from snn_data_lake.engine.learn_daemon import _pump_cockpit
    from snn_data_lake.infra.cockpit import Turns

    acts = Acts()
    turns, arm = Turns(acts), brain.brain.arm.arm
    acts.submit("EMERGENCY_STOP")
    _pump_cockpit(brain, turns, acts)
    turns.submit("home")
    acts.submit("EMERGENCY_STOP")
    for _ in range(3):
        _pump_cockpit(brain, turns, acts)
    assert arm.stopped
    turns.submit("home")  # typed after the last press
    _pump_cockpit(brain, turns, acts)
    assert not arm.stopped


def test_a_stop_typed_after_a_home_was_pressed_outdates_it(brain):
    """Reviewer D, 2027-01-02: the button's later turn cleared the stop."""
    from snn_data_lake.engine.learn_daemon import _pump_cockpit
    from snn_data_lake.infra.cockpit import Turns

    acts = Acts()
    turns, arm = Turns(acts), brain.brain.arm.arm
    home, _ = acts.submit("HOME")
    turns.submit("stop")
    for _ in range(2):
        _pump_cockpit(brain, turns, acts)
    assert arm.stopped and acts.result(home)["applied"] is False
    turns.submit("stop")
    home, _ = acts.submit("HOME")  # pressed after the typed stop: it clears
    for _ in range(2):
        _pump_cockpit(brain, turns, acts)
    assert not arm.stopped and acts.result(home)["applied"] is True


def test_it_holds_when_the_reply_to_the_typed_stop_fails(brain, monkeypatch):
    """Reviewer C, 2027-01-02: the stop has run before the reply fails."""
    from snn_data_lake.engine.learn_daemon import _pump_cockpit
    from snn_data_lake.infra.cockpit import Turns

    def reason(text):
        raise RuntimeError("planted: the reply fails")

    monkeypatch.setattr(brain, "reason", reason)
    acts = Acts()
    turns = Turns(acts)
    acts.submit("HOME")
    typed = turns.submit("stop")
    for _ in range(2):
        _pump_cockpit(brain, turns, acts)
    assert "planted" in turns.result(typed)["error"]
    assert brain.brain.arm.arm.stopped
