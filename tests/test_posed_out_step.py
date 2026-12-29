"""cq.and r3.4 (G10 design r3, docs PR 92 36884a8c5, g10-composite-answer-label-DESIGN-1215.md
sec 10): the composite-only factory key `out_step` multiplies the label-feedback d of Q's OUT
deposit only (after S1's arm), so the out step can sit on a tuned grid with the reader step held
at its pin. Absent = today's bytes. Fixtures only; G5 pins the value after red 3 picks a point."""

import pytest
from test_g10_alpha_route import Q, _older_posed
from test_g10_unit_answer_path import (
    _answer,
    _core_delta,
    _gg,
    _labels,
    _marked,
    _plant_out,
    _teach_gg,
    _three_marked,
    _vec,
)
from test_r2_replay_hydration import _private_brain

from snn_data_lake.readout import posed_problem
from snn_data_lake.readout.posed_problem import PosedRefused, posed_source


def _run(monkeypatch, step, rule="plain"):
    """One GG teach with a planted wrong pre-teach answer (GREET): returns the reader's weights,
    Q's unit out and its out_stats."""
    with _private_brain() as (brain, _):
        a, b, q = _three_stepped(brain, rule, step)
        _plant_out(q, _vec(_labels(brain), GREET=1.0))
        _answer(monkeypatch, q, lambda: "GREET")
        _gg(a, b)
        _teach_gg(brain, q)
        g = _labels(brain).index("GOAL")
        return (
            [list(n.w) for n in q.reader.learner.neurons],
            q.units[0].out,
            dict(q.out_stats),
            _core_delta(q, g, 1.0),
            q.factory,
        )


def _three_stepped(brain, rule, step):
    from test_g9_posed_actor import _bind

    _, _, a = _bind(brain, problem_id="ii.xor", first=0, origin="constructed")
    _, _, b = _bind(brain, problem_id="ii.twin", first=10, origin="constructed")
    f = _marked(brain, rule, w_target=0.8)
    brain.bind_part_d_reader(f if step is None else {**f, "out_step": step})
    assert brain._r2_fault is None
    return a, b, brain._g9_actors[Q]


def _marked_step(brain, step, **kw):
    f = {**_marked(brain, **kw), "credit": posed_problem.COMPOSITE_CREDIT, "out_w_max": 4.0}
    return {**f, "out_step": step}


def test_r_default_absent_key_is_byte_identical_and_out_step_1_matches_it(monkeypatch):
    base = _run(monkeypatch, None)
    one = _run(monkeypatch, 1.0)
    assert "out_step" not in base[4] and one[4]["out_step"] == 1.0
    assert base[:3] == one[:3]


@pytest.mark.parametrize("rule", ["plain", "1a", "1b"])
def test_r_x2_doubles_the_out_deposit_and_leaves_the_reader_deposit_unchanged(monkeypatch, rule):
    w1, out1, stats1, step1, _ = _run(monkeypatch, None, rule)
    w2, out2, stats2, _, _ = _run(monkeypatch, 2.0, rule)
    assert w2 == w1  # the reader's own deposit is untouched by the out step
    assert stats2 == stats1  # 1b's running mean keeps the arm's raw d, never the scaled one
    with _private_brain() as (brain, _):
        labels = _labels(brain)
        g, r = labels.index("GOAL"), labels.index("GREET")
    assert out1[g] == step1 > 0.0  # +1 on the taught label from 0 (unclipped)
    assert out2[g] == 2.0 * out1[g]  # exact: (lr * 2d) * e
    assert out1[r] < 1.0 and 1.0 - out2[r] == pytest.approx(2.0 * (1.0 - out1[r]), rel=1e-12)
    assert [x for i, x in enumerate(out2) if i not in (g, r)] == [
        x for i, x in enumerate(out1) if i not in (g, r)
    ]


def test_r_x2_on_the_one_deposit_body_is_exactly_twice_from_zero():
    # supporting check, NOT a red (lens D): passes before out_step too; reward_deltas is
    # (lr * d) * e, so a power-of-two d scale is exact in floating point
    with _private_brain() as (brain, _):
        _, _, q = _three_marked(brain, "plain", w_target=0.8)
        g = _labels(brain).index("GOAL")
        assert _core_delta(q, g, 2.0) == 2.0 * _core_delta(q, g, 1.0) != 0.0


@pytest.mark.parametrize(
    "bad", ["zero", "negative", "nan", "inf", "int", "str", "no_answer", "not_composite"]
)
def test_r_out_step_refusals(bad):
    with _private_brain() as (brain, _):
        f = _marked_step(brain, 2.0)
        assert posed_source({"op": "bind", "problem_id": Q, "factory": f})
        if bad == "zero":
            f["out_step"] = 0.0
        elif bad == "negative":
            f["out_step"] = -1.0
        elif bad == "nan":
            f["out_step"] = float("nan")
        elif bad == "inf":
            f["out_step"] = float("inf")
        elif bad == "int":
            f["out_step"] = 2
        elif bad == "str":
            f["out_step"] = "2"
        elif bad == "no_answer":
            for k in ("answer", "m_out", "out_rule", "out_w_max"):
                del f[k]
        else:
            for k in ("composite", "credit", "answer", "m_out", "out_rule", "out_w_max"):
                del f[k]
        with pytest.raises(PosedRefused, match="out_step"):
            posed_source({"op": "bind", "problem_id": Q, "factory": f})


def test_r_out_step_door_the_previous_build_refuses_the_key():
    old = _older_posed("dfde480d0")
    with _private_brain() as (brain, _):
        f = _marked_step(brain, 2.0)
        f["trace"] = "per_event"
        assert posed_source({"op": "bind", "problem_id": Q, "factory": f})
        with pytest.raises(old.PosedRefused, match="factory fields"):
            old.posed_source({"op": "bind", "problem_id": Q, "factory": f})
