"""Plain posed actors' return rows are structurally inert under eligibility row r1.

Dated ruling 2026-12-15: specs/022-unified-brain-arc/evidence/
posed-plain-return-inert-RULING-1215.md (G3 finding PR 23 08c5c4918). A plain actor's only pre on
a return row is its own readout packet, emitted at start + t_post (256), after the units' first
crossings (start + 1..window). Under per_event, causal pairing needs pre >= start, and the carried
arrival lands at next_start - 1, so it can never pair. Only the anticausal term forms (bounded).
Fixtures only; no live path."""

import math

import pytest
from test_g9_posed_actor import _bind, _teach
from test_r2_replay_hydration import _private_brain
from test_return_port_trace import _port

from snn_data_lake.readout.posed_problem import TRACE_PER_EVENT


def _rule(port):
    return port.factory["rule"]


@pytest.mark.pool
def test_r_plain_inert_and_pending_never_lands_on_a_real_plain_actor():
    """R-PLAIN-INERT: on a real plain per_event actor, rewarded teaches with crossing targets move
    no return weight beyond the anticausal-only ceiling. R-PENDING-NEVER-LANDS: every carried
    arrival is earlier than the next event's start (pins the +1 in `end`, so Q1's carried-arrival
    clause stays vacuous for posed actors)."""
    with _private_brain() as (brain, _):
        _, _, actor = _bind(brain)
        assert actor.factory.get("trace") == TRACE_PER_EVENT  # the live door's marker (r1)
        assert "composite" not in actor.factory
        t_post = float(actor.reader.learner.t_post)
        rule = _rule(actor.port)
        window = max(u.window for u in actor.units)
        delay = max((r["delay"] for r in actor.port.rows), default=0)
        ceiling = (
            rule["lr"] * rule["a_minus"] * math.exp(-(t_post + delay - window) / rule["tau_minus"])
        )
        assert ceiling < 1e-12
        before = list(actor.port.weights)
        crossed = 0
        for _ in range(10):
            w0 = list(actor.port.weights)
            _teach(brain, actor)
            assert all(a < actor.clock for _, a in actor.port.pending)  # R-PENDING-NEVER-LANDS
            crossed += any(p is not None for p in actor.port.post)
            for a, b in zip(w0, actor.port.weights, strict=True):
                assert abs(b - a) <= ceiling * 1.0000001
        assert crossed  # the targets did cross: the (d2) precondition holds, yet nothing can pair
        assert (
            max(abs(b - a) for a, b in zip(before, actor.port.weights, strict=True)) <= 10 * ceiling
        )


def test_r_plain_inert_control_a_delivered_pre_breaks_the_ceiling():
    """Control: the same per_event port with an in-event delivered pre (the composite route) moves
    far past the plain ceiling, so the red can see learning."""
    port, unit = _port()
    w0 = list(port.weights)
    start = 0.0
    port.apply(
        event_id="e0",
        units=(unit,),
        packet=("OWN", start + 15.0),
        target_latencies={0: 5},
        start=start,
        end=start + 30.0,
        reward=1.0,
        learn=True,
        eligible=(True, True),
        delivered=[["A", 2]],
        per_event=True,
    )
    assert abs(port.weights[0] - w0[0]) > 1e-3
