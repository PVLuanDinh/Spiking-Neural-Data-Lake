"""Owner option B (2026-12-11): an OPERATOR stop holds until the operator clears it.

A human's stop -- the cockpit E-STOP, or "stop" typed by a person in the cockpit chat -- is
`latch_source == "operator"`: the daemon's self-clear (NORD_ESTOP_SELF_CLEAR=1, ON in
learn_daemon.bat) does not undo it, an automated HOME is refused and counted, and the cockpit shows
it in a banner until a human's HOME (cockpit button or chat) clears it. Reflex stops and stops from
ingested text are unchanged: they still clear themselves once the breach reads clear.

O-1..O-9 per specs/022 evidence operator-estop-latch-DESIGN-1211.md. Each red failed on main
6380fd80 before the change, except the reflex/ingest controls (O-3, O-5), which pin what must NOT
change. Those three are GUARD reds: each has its own mutant that breaks the kept behaviour.
"""

import os
import subprocess
import sys

import pytest

from snn_data_lake.brainstem.so101_arm import So101Arm, _latch_path
from snn_data_lake.engine.autonomous_loop import CONTACT
from snn_data_lake.engine.brain import make_brain
from snn_data_lake.engine.live_brain import _reply_to_intent
from snn_data_lake.infra.cockpit import COCKPIT_HTML, Acts
from snn_data_lake.sensorimotor.nl_interface import ARM_LABELS

FAR = CONTACT * 3.0  # the breach predicate reads clear: the self-clear may run
NEAR = CONTACT * 0.5  # inside contact: the reflex trips
HELD = "operator stop held: press HOME to clear"


@pytest.fixture
def brain(monkeypatch):
    monkeypatch.setenv("NORD_ESTOP_SELF_CLEAR", "1")  # as learn_daemon.bat sets it
    b = make_brain(seed=0, persist=False)
    yield b
    b.close()


def _cockpit(brain, *cmds):
    acts = Acts()
    tids = [acts.submit(c)[0] for c in cmds]
    acts.pump(brain, budget=len(cmds) + 2)
    return [acts.result(t) for t in tids]


def _clear_ticks(brain, n=10):
    for _ in range(n):
        brain.brain.arm.step(0.5, 0.5, 0.5, distance=FAR)


def _st(brain):
    return brain.brain.arm.arm.state()


def test_o1_a_cockpit_stop_holds_over_self_clear_ticks(brain):
    _cockpit(brain, "EMERGENCY_STOP")
    _clear_ticks(brain)
    st = _st(brain)
    assert st["stopped"] is True and st["latch_source"] == "operator", st


def test_o2_the_cockpit_home_clears_it_and_the_sidecar(brain):
    """GUARD red (passes on main by design): the operator's clear keeps working. Its mutant makes
    the cockpit ticket non-deliberate, and this reds. The stop is a human's set at the arm itself,
    so the mutant cannot weaken the STOP and leave the HOME's power untested (the first mutant
    run, 12-11, found exactly that: a non-deliberate cockpit made a reflex stop, which any HOME
    clears)."""
    brain.brain.arm.arm.apply("EMERGENCY_STOP", deliberate=True)
    _cockpit(brain, "HOME")
    assert _st(brain)["stopped"] is False
    assert not os.path.exists(_latch_path()), "a cleared operator stop left its sidecar"


def test_o2b_the_clear_is_reached_behind_stale_tickets(brain):
    """Reviewer A, condition 1: motion tickets queued before the clear do not block it."""
    _cockpit(brain, "EMERGENCY_STOP")
    recs = _cockpit(
        brain, "JOINT_SHOULDER_PAN_ROTATE(+5deg)", "JOINT_ELBOW_FLEX_ROTATE(+5deg)", "HOME"
    )
    assert HELD in recs[0]["note"], recs[0]
    assert _st(brain)["stopped"] is False, recs


def test_o3_control_a_reflex_stop_still_self_clears(brain):
    """GUARD red (passes on main by design): a reflex stop keeps self-clearing. Its mutant makes the
    arm refuse a non-deliberate clear of a reflex latch too, and this reds."""
    brain.brain.arm.step(0.5, 0.5, 0.5, distance=NEAR)
    assert _st(brain)["stopped"] is True and _st(brain)["latch_source"] == "EMERGENCY_STOP"
    _clear_ticks(brain, 2)
    assert _st(brain)["stopped"] is False, "a reflex stop no longer clears itself"


def test_o4_an_operator_press_upgrades_a_reflex_latch(brain):
    brain.brain.arm.step(0.5, 0.5, 0.5, distance=NEAR)
    _cockpit(brain, "EMERGENCY_STOP")
    _clear_ticks(brain)
    st = _st(brain)
    assert st["stopped"] is True and st["latch_source"] == "operator", st


def test_o5_control_an_ingested_stop_is_a_reflex_stop(brain):
    """GUARD red (passes on main by design): ingested text stays a reflex stop. Its mutant makes
    every chat stop deliberate, and this reds."""
    brain.brain.converse("please stop", human=False)
    assert _st(brain)["stopped"] is True and _st(brain)["latch_source"] == "EMERGENCY_STOP"
    _clear_ticks(brain, 2)
    assert _st(brain)["stopped"] is False, "ingested text could hold the arm until noticed"


def test_o6_a_human_chat_stop_holds_and_a_human_chat_home_clears(brain):
    reply = brain.brain.converse("stop", human=True)
    assert "operator stop held" in reply, reply
    _clear_ticks(brain)
    assert _st(brain)["stopped"] is True and _st(brain)["latch_source"] == "operator"
    brain.brain.converse("go home", human=True)
    assert _st(brain)["stopped"] is False, "a person's chat HOME did not clear their own stop"


SENTENCES = (
    "my home town",
    "home page is slow",
    "I'm home now",
    "reset the counter",
    "reset the arm",
    "the center of the diff",
    "withdraw that",
    "pull back",
    "go home?",
    "don't go home",
    "please go home",
)
STOPS = {"operator": "operator", "restored": "restored", "reflex": "EMERGENCY_STOP"}


def _stop(brain, kind):
    arm = brain.brain.arm.arm
    arm.apply("EMERGENCY_STOP", deliberate=kind == "operator")
    if kind == "restored":
        arm.latch_source = "restored"  # as the arm marks a stop it finds at a start
    assert _st(brain)["latch_source"] == STOPS[kind]


def _record():
    with open(_latch_path(), "rb") as fh:
        return fh.read()


@pytest.mark.parametrize("kind", STOPS)
def test_o11_a_word_in_a_typed_sentence_does_not_clear_a_held_stop(brain, kind):
    """Reviewer C, 2026-12-31: "my home town" cleared a person's stop. Only the whole line does."""
    _stop(brain, kind)
    before = _record()
    for line in SENTENCES:
        brain.respond(line, human=True)
        st = _st(brain)
        assert st["stopped"] is True and st["latch_source"] == STOPS[kind], (line, st)
    assert _record() == before
    reply = brain.brain.converse("my home town", human=True)
    assert reply.endswith("press HOME (cockpit) or type exactly: go home.")
    assert _reply_to_intent(reply) == "ARM"  # what the line taught the router before
    for line in ("go home", "Home!", "  GO   HOME. "):
        if not _st(brain)["stopped"]:
            _stop(brain, kind)
        brain.respond(line, human=True)
        assert _st(brain)["stopped"] is False, line


def test_o12_the_typed_line_decides_not_what_the_filter_answers(brain, monkeypatch):
    """The filter's backend can be a language model that answers "home" to anything."""
    _stop(brain, "operator")
    monkeypatch.setattr(brain.brain._nl.backend, "complete", lambda prompt: "home")
    brain.brain.converse("tell me about the weather", human=True)
    assert _st(brain)["stopped"] is True
    monkeypatch.setattr(brain.brain._nl.backend, "complete", lambda prompt: "hold")
    brain.brain.converse("go home", human=True)
    assert _st(brain)["stopped"] is True
    monkeypatch.undo()
    brain.brain.converse("stop, go home", human=True)
    assert _st(brain)["stopped"] is True


def test_o13_with_no_stop_held_only_a_line_that_is_one_command_moves_the_arm(brain, monkeypatch):
    """A + B, 2027-01-01: "reset the counter" sent the arm home, "my shoulder hurts" lifted it."""
    sent = []
    real = brain.brain.arm.apply_observed
    monkeypatch.setattr(
        brain.brain.arm, "apply_observed", lambda c, **k: (sent.append(c), real(c, **k))[1]
    )
    for line in (
        "my home town",
        "reset the counter",
        "my shoulder hurts",
        "the shop will open tomorrow",
        "pull back the curtain",
        "close to home",
        "lift the wrist",
        "open 3",
        "the wrist",
        "your shoulder",
        "the base",
        "go to the base",
        "\u274c go home",
        "\u2260 home",
        "~~go home~~",
    ):
        reply = brain.brain.converse(line, human=True)
        assert "nothing moved" in reply and not sent, (line, reply, sent)
        assert _reply_to_intent(reply) == "GREET"  # as any other sentence, not an arm command
    for line, command in (
        ("home", "HOME"),
        ("please go home", "HOME"),
        ("move to home.", "HOME"),
        ("open", "RELEASE"),
        ("open the gripper", "RELEASE"),
        ("let go", "RELEASE"),
        ("close the effector", "ENGAGE"),
        ("retract all", "RETRACT_ALL"),
        ("shoulder lift", ARM_LABELS["shoulder_lift"]),
        ("raise the shoulder", ARM_LABELS["shoulder_lift"]),
        ("turn the elbow", ARM_LABELS["elbow_flex"]),
        ("move your wrist", ARM_LABELS["wrist_flex"]),
        ("Wrist roll!", ARM_LABELS["wrist_roll"]),
        ("wait for the bus", "HOLD"),
    ):
        reply = brain.brain.converse(line, human=True)
        assert reply.startswith("Done") and sent == [command], (line, reply, sent)
        sent.clear()
    # a model behind the filter can't send another movement than the line names
    with monkeypatch.context() as m:
        m.setattr(brain.brain._nl.backend, "complete", lambda prompt: "open")
        assert "nothing moved" in brain.brain.converse("go home", human=True) and not sent
        m.setattr(brain.brain._nl.backend, "complete", lambda prompt: "home")
        assert "nothing moved" in brain.brain.converse("go home?", human=True) and not sent
    assert "only from a human" in brain.brain.converse("go home", human=False)
    brain.brain.converse("should I stop you", human=True)
    assert not sent and _st(brain)["stopped"] is True  # a stop goes its own way


def test_o16_a_line_that_is_no_arm_command_still_stops_the_arm(brain):
    """PRs 349 and 352 joined (A, 2027-01-01): the check of arm commands comes after every stop."""
    for line in ("stop? go home", "my wrist hurts, stop", "stop, go home", "~~stop~~", "hey stop"):
        brain.brain.converse(line, human=True)
        st = _st(brain)
        assert st["stopped"] is True and st["latch_source"] == "operator", (line, st)
        brain.brain.converse("go home", human=True)
        assert _st(brain)["stopped"] is False, line


def test_o7_an_operator_stop_survives_a_restart_and_shows_its_banner():
    env = dict(os.environ)
    env["PYTHONPATH"] = os.pathsep.join(
        p
        for p in (
            os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"),
            env.get("PYTHONPATH", ""),
        )
        if p
    )
    subprocess.run(
        [
            sys.executable,
            "-c",
            "from snn_data_lake.brainstem.so101_arm import So101Arm; "
            "So101Arm().apply('EMERGENCY_STOP', deliberate=True)",
        ],
        check=True,
        env=env,
    )
    arm = So101Arm()
    assert arm.state()["stopped"] is True and arm.state()["latch_source"] == "restored"
    arm.apply("HOME")
    assert arm.state()["stopped"] is True, "an automated HOME cleared a restored operator stop"
    assert "STOP restored from last run: held until you press HOME" in COCKPIT_HTML
    assert "b.latch_source==='restored'" in COCKPIT_HTML
    arm.apply("HOME", deliberate=True)
    assert arm.state()["stopped"] is False and not os.path.exists(_latch_path())


def test_o8_no_refusal_storm_under_an_operator_stop(brain):
    _cockpit(brain, "EMERGENCY_STOP")
    before = _st(brain)["latch_refusals"]
    _clear_ticks(brain, 50)
    assert _st(brain)["stopped"] is True
    assert _st(brain)["latch_refusals"] == before, "the self-clear refused-and-counted every tick"


def test_o9_a_refused_automated_clear_is_counted_and_the_cockpit_says_why(brain):
    """Reviewer A, condition 2: nothing is refused silently."""
    recs = _cockpit(brain, "EMERGENCY_STOP")
    assert recs[0]["stopped"] is True and HELD in recs[0]["note"], recs[0]
    before = _st(brain)["latch_refusals"]
    brain.brain.arm.apply_observed("HOME")  # an automated clear (a policy-picked token)
    assert _st(brain)["stopped"] is True
    assert _st(brain)["latch_refusals"] == before + 1
    assert "OPERATOR STOP held" in COCKPIT_HTML and 'id="estopBanner"' in COCKPIT_HTML
    assert "b.latch_source==='operator'" in COCKPIT_HTML


def test_o10_a_home_post_without_the_page_token_is_refused(brain):
    """Reviewer B, 12-11: any local process can reach the loopback port; only the page this
    process served is the operator. A tokenless HOME is refused and the stop holds; the same HOME
    carrying the served page's token clears it."""
    import json
    import re
    import urllib.error
    import urllib.request

    from snn_data_lake.infra.cockpit import serve

    acts = Acts()
    srv = serve(brain, port=0, acts=acts, block=False)
    base = f"http://127.0.0.1:{srv.server_address[1]}"

    def post(cmd, headers=None):
        req = urllib.request.Request(
            base + "/api/act",
            data=json.dumps({"command": cmd}).encode(),
            method="POST",
            headers=headers or {},
        )
        try:
            with urllib.request.urlopen(req, timeout=5) as resp:
                return resp.status
        except urllib.error.HTTPError as e:
            return e.code

    try:
        with urllib.request.urlopen(base + "/", timeout=5) as resp:
            page = resp.read().decode()
        token = {"X-SNDL-Act": re.search(r"'X-SNDL-Act':'([0-9a-f]{32})'", page).group(1)}
        assert post("EMERGENCY_STOP", token) == 200
        acts.pump(brain, budget=2)
        assert _st(brain)["latch_source"] == "operator"
        assert post("HOME") == 403 and post("HOME", {"X-SNDL-Act": "0" * 32}) == 403
        assert acts.pending() == 0, "a tokenless HOME reached the queue"
        _clear_ticks(brain, 3)
        assert _st(brain)["stopped"] is True, "a tokenless HOME cleared an operator stop"
        assert post("HOME", token) == 200
        acts.pump(brain, budget=2)
        assert _st(brain)["stopped"] is False
    finally:
        srv.shutdown()
        srv.server_close()


@pytest.mark.parametrize(
    "line",
    [
        "hey stop",
        "stop, forget the goal",
        "emergency stop, goal",
        "stop thinking and stop the arm",
        "please stop; memory",
        "are you real? e-stop",
        "estop/goal",
        "freeze, hi",
        "emergency!",
        "EMERGENCY_STOP, goal",
    ],
)
def test_o14_no_topic_word_hides_a_typed_stop(brain, line):
    """Reviewer F on PR 342: the chat answered the topic, and the arm ran on."""
    brain.respond(line)  # ingested text gains no new way to hold the arm
    assert not _st(brain)["stopped"]
    brain.respond(line, human=True)
    assert _st(brain)["latch_source"] == "operator"


def test_o14b_a_word_that_only_contains_stop_is_no_stop(brain):
    for line in ("your goal is a nonstop one", "how do you keep the arm in safety"):
        brain.respond(line, human=True)
        assert not _st(brain)["stopped"], line
