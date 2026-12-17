"""Bounded return carry (lens D ticket 2026-12-15): `GrownReturnPort.pending` was never pruned, so a
long-lived actor's queue (and its context() and state_dict) grew one entry per row per event.
`prune_pending(tau)` drops only arrivals whose PSP is exactly 0.0 at every later read step, so every
drive and latency stays byte-equal to the unpruned queue. Fixtures only; no live path."""

import copy
import math

import pytest
from test_g9_posed_actor import _bind, _teach
from test_r2_replay_hydration import _private_brain
from test_return_port_trace import EVENT, _port

from snn_data_lake.growth.grown_code import _drive, latency

TAU = 8.0


def _horizon_events(tau, event):
    """Events an arrival can stay live: its PSP is nonzero only while dt < 746 * tau."""
    return math.ceil(746.0 * tau / event) + 1


def _event(port, unit, k):
    start = k * EVENT
    port.apply(
        event_id=f"e{k}",
        units=(unit,),
        packet=("A", start + 15.0),
        target_latencies={0: None},
        start=start,
        end=start + EVENT,
        reward=0.0,
        learn=False,
        eligible=(True, True),
        per_event=True,
    )


def test_r_prune_bounded_and_every_drive_byte_equal():
    """R-PRUNE-EXACT + R-PRUNE-BOUNDED: over 600 events the pruned queue stays inside the PSP
    horizon while the unpruned twin grows by one per event, and at every next start the drive at
    every step of the window and the latency are byte-equal between the two."""
    pruned, unit = _port()
    full = copy.deepcopy(pruned)
    bound = _horizon_events(TAU, EVENT)
    for k in range(600):
        _event(pruned, unit, k)
        _event(full, unit, k)
        pruned.prune_pending(TAU)
        start = (k + 1) * EVENT
        a = pruned.context((unit,), start)
        b = full.context((unit,), start)
        for t in range(1, unit.window + 1):
            assert _drive(unit, (0,), TAU, t, afferents=a) == _drive(
                unit, (0,), TAU, t, afferents=b
            )
        assert latency(unit, (0,), TAU, afferents=a) == latency(unit, (0,), TAU, afferents=b)
        assert len(pruned.pending) <= bound
    assert len(full.pending) == 600
    assert len(pruned.pending) >= bound - 2  # pruning keeps every live arrival, not fewer
    assert pruned.state_dict() != full.state_dict()  # the carrier itself is what shrank


def test_r_prune_keeps_future_and_live_arrivals():
    """An arrival after `clock`, or one whose PSP is still nonzero, is never dropped."""
    port, _ = _port()
    port.clock = 10_000.0
    port.pending = [(0, 10_005.0), (1, 9_999.0), (0, 10_000.0 - 700.0 * TAU), (1, 0.0)]
    port.prune_pending(TAU)
    assert port.pending == [(0, 10_005.0), (1, 9_999.0), (0, 10_000.0 - 700.0 * TAU)]
    with pytest.raises(ValueError, match="positive finite tau"):
        port.prune_pending(0.0)


@pytest.mark.pool
def test_r_prune_bounded_on_a_real_actor():
    """On a real plain actor the queue stops growing past the horizon, every carried arrival still
    lands before the next start, and the chat learner reads the published afferents with the same
    tau the actor prunes with (the exactness premise for the chat read)."""
    with _private_brain() as (brain, _):
        _, _, actor = _bind(brain)
        tau = actor.reader.learner.tau
        assert brain.brain._ixn.tau == tau
        events = []  # distinct carried arrival times = events still in the queue (one packet each)
        spans = []
        for _ in range(40):
            start = actor.clock
            _teach(brain, actor)
            spans.append(actor.clock - start)
            events.append(len({a for _, a in actor.port.pending}))
            assert all(a < actor.clock for _, a in actor.port.pending)
        horizon = _horizon_events(tau, min(spans))
        assert horizon < 40
        assert max(events) <= horizon  # unpruned, the queue holds all 40 events' arrivals
        brain.brain._ixn.tau = tau + 1.0  # a chat learner that would feel pruned arrivals
        # Dated 2026-12-15 (P11b merge, origin/main bd479a81a): the door's publish installs no
        # context any more, so the tau exactness refusal is pinned on its one home, the named
        # chat-side read's context rule `Brain._g9_actor_context`.
        from snn_data_lake.readout.posed_problem import actor_context

        with pytest.raises(ValueError, match="chat tau differs"):
            brain._g9_actor_context(actor, actor_context)
        brain.brain._ixn.tau = tau
        assert brain._g9_actor_context(actor, actor_context)["problem_id"] == "ii.xor"
