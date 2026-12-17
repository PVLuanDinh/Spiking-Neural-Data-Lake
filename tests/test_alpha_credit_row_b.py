"""Alpha row (b) r1 (DESIGN specs/022-unified-brain-arc/evidence/
g10-alpha-credit-row-b-DESIGN-1206.md, A+B confirmed 2026-12-06 22:15Z; folds ee76599a):
composite keyed rows learn from the target unit's OWN error, two-sided, error-gated, margin-gated;
(a) the band guard. Fixtures only; no live path, no claim ("output map planted" applies to any
later re-run, never here)."""

import inspect
import math
import subprocess

import pytest
from test_g10_alpha_route import PARTS, Q, _q_factory, _three
from test_r2_replay_hydration import _private_brain
from test_return_port_trace import ROOT, RULE, _port

from snn_data_lake.growth import grown_code
from snn_data_lake.readout import posed_problem
from snn_data_lake.readout.posed_problem import COMPOSITE_MARGIN, PosedRefused, posed_source

THETA = 1.0


def _credit(should, peak, t_peak=5, band=None, rows=(0, 1)):
    return {
        "rows": rows,
        "units": {0: (should, peak, t_peak, THETA)},
        "m": COMPOSITE_MARGIN,
        "band": band,
    }


def _go(port, unit, *, crossing, credit, delivered=(("A", 2),), reward=1.0, k=0):
    start = k * 30.0
    port.apply(
        event_id=f"e{k}",
        units=(unit,),
        packet=("OWN", start + 15.0),
        target_latencies={0: crossing},
        start=start,
        end=start + 30.0,
        reward=reward,
        learn=True,
        eligible=(True, True),
        delivered=[list(d) for d in delivered],
        per_event=True,
        unit_credit=credit,
    )
    return list(port.weights)


def _pre_term(dt):
    return RULE["lr"] * RULE["a_plus"] * math.exp(-dt / RULE["tau_plus"])


def test_the_margin_is_the_polytopes_own():
    sig = inspect.signature(posed_problem.composite_polytope_misses)
    assert sig.parameters["m"].default == COMPOSITE_MARGIN


@pytest.mark.parametrize("should,peak,crossing", [(False, 1.3, 3), (True, 0.6, None)])
def test_r_no_rpe_the_read_reward_never_reaches_keyed_rows(should, peak, crossing):
    out = []
    for reward in (5.0, 0.0, -5.0):
        port, unit = _port()
        out.append(_go(port, unit, crossing=crossing, credit=_credit(should, peak), reward=reward))
    assert out[0] == out[1] == out[2]
    assert out[0][0] != 0.5  # the unit erred: the delivered row moved by its own credit


def test_r_depress_fired_and_should_not_depresses_only_the_delivered_row():
    port, unit = _port()
    w = _go(port, unit, crossing=3, credit=_credit(False, 1.3, t_peak=3))
    assert w[0] == pytest.approx(0.5 - _pre_term(1.0)) and w[1] == 0.5


def test_r_potentiate_silent_and_should_uses_the_pre_trace_at_the_peak_step():
    port, unit = _port()
    w = _go(port, unit, crossing=None, credit=_credit(True, 0.6, t_peak=5))
    assert w[0] == pytest.approx(0.5 + _pre_term(3.0)) and w[1] == 0.5
    port, unit = _port()  # silent and should not: correct, no change
    assert _go(port, unit, crossing=None, credit=_credit(False, 0.6)) == [0.5, 0.5]


def test_r_margin_inside_the_band_is_an_error_on_both_sides():
    port, unit = _port()  # crossed, but under theta + m, and should fire: potentiate
    assert _go(port, unit, crossing=5, credit=_credit(True, THETA + 0.01))[0] > 0.5
    port, unit = _port()  # silent, but over theta - m, and should not: depress on the pre trace
    w = _go(port, unit, crossing=None, credit=_credit(False, THETA - 0.01, t_peak=5))
    assert w[0] == pytest.approx(0.5 - _pre_term(3.0))


def test_r_correct_no_change():
    port, unit = _port()
    assert _go(port, unit, crossing=3, credit=_credit(True, 1.3)) == [0.5, 0.5]
    port, unit = _port()
    assert _go(port, unit, crossing=None, credit=_credit(False, 0.5)) == [0.5, 0.5]


def test_r_no_arrival_zero_a_row_with_no_pre_in_this_event_gets_nothing():
    port, unit = _port()
    _go(port, unit, crossing=None, credit=_credit(False, 0.5), k=0)  # A delivered in event 0
    w = _go(port, unit, crossing=None, credit=_credit(True, 0.6), delivered=(), k=1)
    assert w == [0.5, 0.5]  # should fire, silent, but no arrival in event 1: e = 0


def test_r_guard_the_band_caps_keyed_rows_by_the_ratchet():
    port, unit = _port()
    port._learned.weights[:] = [0.98, 1.5]
    w = _go(
        port,
        unit,
        crossing=None,
        credit=_credit(True, 0.6, t_peak=3, band=1.0),
        delivered=(("A", 2), ("B", 2)),
    )
    assert w[0] == 1.0 and w[1] == 1.5  # inside stays inside; above the band never grows


def test_put_back_without_credit_keyed_rows_follow_the_read_rpe():
    port, unit = _port()
    plus = _go(port, unit, crossing=3, credit=None, reward=1.0)
    port, unit = _port()
    minus = _go(port, unit, crossing=3, credit=None, reward=-1.0)
    assert plus[0] > 0.5 > minus[0]


def test_unit_credit_needs_the_per_event_trace():
    port, unit = _port()
    with pytest.raises(ValueError, match="per-event trace"):
        port.apply(
            event_id="e0",
            units=(unit,),
            packet=("OWN", 15.0),
            target_latencies={0: 3},
            start=0.0,
            end=30.0,
            reward=1.0,
            learn=True,
            eligible=(True, True),
            delivered=[["A", 2]],
            per_event=False,
            unit_credit=_credit(False, 1.3),
        )


def test_every_live_composite_bind_carries_the_credit_marker_and_only_composites_may():
    with _private_brain() as (brain, _):
        a, _, q = _three(brain)
        assert q.factory["credit"] == "unit_error_v1" and "credit" not in a.factory
        with pytest.raises(PosedRefused, match="credit"):
            posed_source(
                {"op": "bind", "problem_id": PARTS[0], "factory": {**a.factory, "credit": "x"}}
            )


def test_r_credit_sign_should_comes_from_the_units_out_weight_only(monkeypatch):
    """should = out[y] > 0, never wiring; flipping the vote flips the half; the peak step is the
    EARLIEST peak (R-TREF-TIE)."""
    from test_g9_posed_actor import _episode

    with _private_brain() as (brain, _):
        _three(brain)
        q = brain._g9_actors[Q]
        labels = q.factory["labels"]
        turns = [[t.text, t.role, None] for t in _episode()]
        turns[-1][2] = "GOAL"
        value = {"op": "teach", "turns": turns}
        flat = [0.4, 0.7, 0.7, 0.2] + [0.0] * 8  # a tie at steps 2 and 3
        monkeypatch.setattr(grown_code, "_drive", lambda u, r, tau, t, afferents=None: flat[t - 1])
        unit = q.units[0]
        for vote, want in ((1.0, True), (-0.0, False), (0.0, False)):
            out = [0.0] * len(labels)
            out[labels.index("GOAL")] = vote
            q.units = (grown_code.GrownUnit(unit.unit_id, unit.w_in, 1.0, 12, 1, tuple(out)),)
            got = q._unit_credit(value, (), 8.0, {})
            assert got["units"][unit.unit_id] == (want, 0.7, 2, 1.0)
        q.port._learned.weights[:] = [3.0] * len(q.port.rows)  # wiring moves; should() does not
        assert q._unit_credit(value, (), 8.0, {}) == got
        assert q._unit_credit({"op": "read", "turns": turns}, (), 8.0, {}) is None


def test_r_credit_door_an_older_build_refuses_the_credit_field():
    import importlib.util
    import pathlib
    import sys
    import tempfile

    src = subprocess.run(
        ["git", "-C", str(ROOT), "show", "1fe0fd7e:src/snn_data_lake/readout/posed_problem.py"],
        capture_output=True,
        text=True,
        check=True,
    ).stdout
    path = pathlib.Path(tempfile.mkdtemp()) / "_posed_before_credit.py"
    path.write_text(src)
    spec = importlib.util.spec_from_file_location("_posed_before_credit", path)
    old = importlib.util.module_from_spec(spec)
    sys.modules["_posed_before_credit"] = old
    spec.loader.exec_module(old)
    with _private_brain() as (brain, _):
        f = {**_q_factory(brain), "trace": "per_event"}
        old.posed_source({"op": "bind", "problem_id": Q, "factory": f})
        with pytest.raises(old.PosedRefused, match="factory fields"):
            old.posed_source(
                {"op": "bind", "problem_id": Q, "factory": {**f, "credit": "unit_error_v1"}}
            )
