"""POSED READER PA-I on the band (DESIGN specs/022-unified-brain-arc/evidence/
posed-reader-pa1-DESIGN-1207.md r0 + A/B folds 21:04Z, relayed): `reader_teach: pa1_band_v1`.
loss = max(0, D1 - (z_y - z_r)) on the cold pre-teach drives (out term excluded; refused at bind
where the held read carries one: PA1_OUT_TERM), tau = min(C, loss / (2 |phi|^2)), +tau phi on y and
-tau phi on r through the one deposit body, the band ratchet projects, C = w_max / |phi|. Reds
written before the code (own commit). Fixtures only; no live path, no claim."""

import inspect
import math

import pytest
from test_g9_posed_actor import _bind
from test_r2_replay_hydration import _private_brain

from snn_data_lake.readout import interaction_learning, posed_problem
from snn_data_lake.readout.posed_problem import PosedRefused, teach_cap_for

PA1 = "pa1_band_v1"


def _items(pid):
    from snn_data_lake.readout.taught_problems import PROBLEMS

    return [tuple(ep) for ep in next(iter(PROBLEMS[pid].teach_epochs(0, 1)))]


def _d1():
    from snn_data_lake.instruments import g5_part_d_cells as cells

    return posed_problem.reader_d1(cells._learner(["A", "B"], cells.PD_H, 0))


def _extra(f, *, band=True, key=True, rule=PA1, m_r=None):
    extra = {
        "reader_teach": rule,
        "m_r": _d1() if m_r is None else m_r,
        "teach_cap": teach_cap_for(f["problem_id"], f["seed"]),
    }
    if band:
        wm = posed_problem.canonical_out_w_max(len(f["labels"]), f["seed"])
        extra["reader_band"] = {"form": posed_problem.READER_BAND_FORM, "w_max": wm}
    if key:
        extra["teach_key"] = posed_problem.TEACH_KEY_COLD
    return extra


def _bind_pa1(brain, *, problem_id="ii.xor", **kw):
    real = brain.bind_part_d_reader
    opts = {k: kw.pop(k) for k in ("band", "key", "rule", "m_r") if k in kw}

    def marked(f):
        return real({**f, **_extra(f, **opts)})

    brain.bind_part_d_reader = marked
    try:
        _bind(brain, problem_id=problem_id, origin="constructed", arm="RSTDP_D", **kw)
    finally:
        del brain.bind_part_d_reader
    return brain._g9_actors[problem_id]


def _masks(a):
    return {
        "neuron_mask": [True] * len(a.reader.learner.neurons),
        "return_mask": [True] * len(a.port.rows),
        "return_neutered": False,
    }


def _teach(brain, pid, ep):
    a = brain._g9_actors[pid]
    return brain.learn_part_d_episode(pid, ep, **_masks(a))


def _spy_deposits(monkeypatch, a):
    calls, cls = [], interaction_learning.SpikingInteractionLearner
    real = cls._deposit

    def spy(self, li, code, d):
        if self is a.reader.learner:
            calls.append((li, d))
        return real(self, li, code, d)

    monkeypatch.setattr(cls, "_deposit", spy)
    return calls


def _plant_drives(monkeypatch, a, drives):
    """PLANTED reader drives (out term excluded, as the gate reads them) of this actor's learner."""
    learner, cls = a.reader.learner, type(a.reader.learner)
    real = cls._drive
    index = {id(n): k for k, n in enumerate(learner.neurons)}
    monkeypatch.setattr(
        cls,
        "_drive",
        lambda self, n, code: drives[index[id(n)]] if self is learner else real(self, n, code),
    )


def _phi2(a):
    learner = a.reader.learner
    return _d1() / learner.neurons[0].lr  # |phi|^2 = D1 / lr (e = phi; reader_d1's own check)


def _labels(a):
    return list(a.reader.learner.responses)


# ---- R1: the step equals the formula, on y and r only ----
def test_r1_one_thin_event_steps_tau_on_the_target_and_minus_tau_on_the_strongest_competitor(
    monkeypatch,
):
    with _private_brain() as (brain, _):
        a = _bind_pa1(brain)
        ep = _items("ii.xor")[0]
        labels = _labels(a)
        y = labels.index(ep[-1].label)
        r = 0 if y != 0 else 1
        drives = [0.0] * len(labels)
        drives[y], drives[r] = 1.0, 0.95  # right, thin: lead 0.05 < D1
        _plant_drives(monkeypatch, a, drives)
        calls = _spy_deposits(monkeypatch, a)
        _teach(brain, "ii.xor", ep)
        a = brain._g9_actors["ii.xor"]
        lr = a.reader.learner.neurons[0].lr
        tau = min(4.0 / math.sqrt(_phi2(a)), (_d1() - 0.05) / (2.0 * _phi2(a)))
        assert len(calls) == 2
        assert calls[0][0] == y and calls[1][0] == r
        assert calls[0][1] == pytest.approx(tau / lr, rel=1e-12)
        assert calls[1][1] == pytest.approx(-tau / lr, rel=1e-12)


# ---- R2: right+wide -> nothing; wrong -> against the strongest (= answer); ties lowest ----
def test_r2_right_and_wide_deposits_nothing(monkeypatch):
    with _private_brain() as (brain, _):
        a = _bind_pa1(brain)
        ep = _items("ii.xor")[0]
        labels = _labels(a)
        drives = [0.0] * len(labels)
        drives[labels.index(ep[-1].label)] = 5.0
        _plant_drives(monkeypatch, a, drives)
        calls = _spy_deposits(monkeypatch, a)
        _teach(brain, "ii.xor", ep)
        assert calls == []


def test_r2_wrong_steps_against_the_strongest_and_a_tie_takes_the_lowest_index(monkeypatch):
    with _private_brain() as (brain, _):
        a = _bind_pa1(brain)
        ep = _items("ii.xor")[0]
        labels = _labels(a)
        y = labels.index(ep[-1].label)
        others = [k for k in range(len(labels)) if k != y]
        drives = [0.0] * len(labels)
        drives[others[1]] = drives[others[2]] = 2.0  # a tie: the lower index is the competitor
        _plant_drives(monkeypatch, a, drives)
        calls = _spy_deposits(monkeypatch, a)
        _teach(brain, "ii.xor", ep)
        assert [li for li, _ in calls] == [y, others[1]]


# ---- R3: an unclipped full step brings that event's lead OVER r to D1 exactly (real drives) ----
# Build finding (disclosed to A+B): the design's "lead exactly to D1" holds against r, the
# competitor the step is taken on; a third label within reach of r can become the strongest after r
# drops (this fixture: MEMORY 2.2903 vs r EXPLORE 2.3539). The red pins what the rule guarantees.
def test_r3_an_unclipped_full_step_lands_the_items_lead_over_r_on_d1():
    with _private_brain() as (brain, _):
        a = _bind_pa1(brain)
        ep = _items("ii.xor")[0]
        learner = a.reader.learner
        before = [list(n.w) for n in learner.neurons]
        rows = []
        learner.__dict__["_g9_key_capture"] = rows
        try:
            _teach(brain, "ii.xor", ep)
        finally:
            brain._g9_actors["ii.xor"].reader.learner.__dict__.pop("_g9_key_capture", None)
        a = brain._g9_actors["ii.xor"]
        learner = a.reader.learner
        (cold,) = [r for r in rows if r["pass"] == "cold"]
        code = list(cold["code"])
        z = [learner._drive(n, code) for n in learner.neurons]
        y = learner.responses.index(ep[-1].label)
        psp = [learner._psp(learner.t_post - t) for t in code]
        z0 = [sum(w * p for w, p in zip(ws, psp, strict=True)) for ws in before]
        r = max((k for k in range(len(z0)) if k != y), key=lambda k: z0[k])  # lowest on ties
        assert z0[y] - z0[r] < _d1()  # the event stepped
        assert max(abs(w) for n in learner.neurons for w in n.w) < 4.0  # unclipped
        assert z[y] - z[r] == pytest.approx(_d1(), abs=1e-9)


# ---- R4: a huge loss is capped at C exactly ----
def test_r4_a_huge_loss_steps_exactly_c(monkeypatch):
    with _private_brain() as (brain, _):
        a = _bind_pa1(brain)
        ep = _items("ii.xor")[0]
        labels = _labels(a)
        y = labels.index(ep[-1].label)
        drives = [0.0] * len(labels)
        drives[0 if y else 1] = 1000.0
        _plant_drives(monkeypatch, a, drives)
        calls = _spy_deposits(monkeypatch, a)
        _teach(brain, "ii.xor", ep)
        a = brain._g9_actors["ii.xor"]
        lr = a.reader.learner.neurons[0].lr
        c = 4.0 / math.sqrt(_phi2(a))
        assert calls[0][1] == pytest.approx(c / lr, rel=1e-12)


# ---- R5: projection, no |w| above the band after real teaching (fresh reader inside it) ----
def test_r5_no_weight_leaves_the_band_over_three_epochs():
    with _private_brain() as (brain, _):
        _bind_pa1(brain, n=3, feed=0.5)
        for _ in range(3):
            for ep in _items("ii.xor"):
                _teach(brain, "ii.xor", ep)
        a = brain._g9_actors["ii.xor"]
        assert max(abs(w) for n in a.reader.learner.neurons for w in n.w) <= 4.0


# ---- R6: doors ----
@pytest.mark.parametrize(
    ("opts", "why"),
    [({"band": False}, "PA1_NEEDS_BAND"), ({"key": False}, "PA1_NEEDS_COLD_KEY")],
)
def test_r6_the_marker_needs_the_band_and_the_cold_key(opts, why):
    with _private_brain() as (brain, _), pytest.raises(PosedRefused, match=why):
        _bind_pa1(brain, **opts)


def test_r6_m_r_must_equal_d1():
    with _private_brain() as (brain, _), pytest.raises(PosedRefused, match="m_r"):
        _bind_pa1(brain, m_r=0.3)


def test_r6_an_actor_whose_held_read_carries_an_out_term_is_refused():
    from test_g10_alpha_route import PARTS, _q_factory

    with _private_brain() as (brain, _):
        _bind(brain, problem_id=PARTS[0], first=0, origin="constructed")
        _bind(brain, problem_id=PARTS[1], first=10, origin="constructed")
        f = _q_factory(brain)
        with pytest.raises(PosedRefused, match="PA1_OUT_TERM"):
            brain.bind_part_d_reader({**f, **_extra(f)})


def test_r6_the_live_home_refuses_the_marker(monkeypatch):
    with _private_brain() as (brain, _):
        monkeypatch.setattr(type(brain), "_g9_on_live_home", lambda self: True)
        with pytest.raises(PosedRefused, match="PA1_RULE_LIVE"):
            _bind_pa1(brain)


def test_r6_the_previous_build_refuses_the_marker():
    import subprocess
    from pathlib import Path

    root = Path(__file__).resolve().parents[1]
    old = subprocess.run(
        ["git", "show", "673d69eb:src/snn_data_lake/readout/posed_problem.py"],
        cwd=root,
        capture_output=True,
        text=True,
        check=True,
    ).stdout
    assert '"pa1_band_v1"' not in old  # the marker is unknown there: its reader_teach check refuses


# ---- R7: static, one deposit body, no producer ----
def test_r7_static_the_pa1_step_calls_deposit_only_and_never_the_producer():
    src = inspect.getsource(posed_problem.PosedActor._pa1_step)
    assert "_deposit(" in src and "producer" not in src and "interact(" not in src
    assert posed_problem.READER_TEACH_PA1 == PA1
    assert PA1 in posed_problem.READER_TEACH_GATED
