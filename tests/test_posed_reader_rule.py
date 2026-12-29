"""POSED-READER RULE row (DESIGN specs/022-unified-brain-arc/evidence/
posed-reader-rule-DESIGN-1207.md r1 + sec 11, A+B confirmed for build 2026-12-07 09:07Z): one
answer-learning rule for every posed problem, `reader_teach: label_margin_v1` with m_r = D1 =
lr x |phi|^2 (sec 10.2). Reds written before the code (own commit). Fixtures only; no live path,
no claim."""

import ast
import inspect
import json
import math
import random
import re
import subprocess
from pathlib import Path

import pytest
from test_g9_posed_actor import _bind
from test_r2_replay_hydration import _private_brain

from snn_data_lake.readout import interaction_learning, posed_problem
from snn_data_lake.readout.posed_problem import (
    TEACH_CAP_V1,
    PosedRefused,
    posed_source,
    teach_cap_for,
)

ROOT = Path(__file__).resolve().parents[1]
BUILD_BEFORE = "d9c99be1"
RULE = "label_margin_v1"
#: sec 10.2 step 5, written before the code: n_in = t_post = 256, tau 8, lr 0.06
D1_PINNED = 0.06 * sum(math.exp(-2.0 * k / 8.0) for k in range(1, 257))


def _reader_d1():
    """The bind-time floor: reader_d1 on a learner built as the posed reader is (exact float; the
    pinned sum above differs from it only by summation order, checked to 1e-12 in R-D1-EXACT)."""
    from snn_data_lake.instruments import g5_part_d_cells as cells

    return posed_problem.reader_d1(cells._learner(["A", "B"], cells.PD_H, 0))


D1 = _reader_d1()


def _older(sha, rel):
    import sys
    import types

    src = subprocess.run(
        ["git", "show", f"{sha}:{rel}"], cwd=ROOT, capture_output=True, text=True, check=True
    ).stdout
    name = "_older_" + rel.replace("/", "_").replace(".", "_") + "_" + sha
    mod = types.ModuleType(name)
    mod.__dict__["__package__"] = rel.rsplit("/", 1)[0].replace("src/", "").replace("/", ".")
    sys.modules[name] = mod
    exec(compile(src, f"{rel}@{sha}", "exec"), mod.__dict__)
    return mod


def _bind_marked(
    brain,
    *,
    arm="RSTDP_BRAIN",
    problem_id="ii.twin",
    rule=RULE,
    m_r=None,
    teach_cap="registered",
    **kw,
):
    """The fixture `_bind` with the rule marker added to its factory (no other change)."""
    real = brain.bind_part_d_reader

    def marked(f):
        extra = {} if rule is None else {"reader_teach": rule}
        if rule is not None:
            extra["m_r"] = D1 if m_r is None else m_r
        if rule == RULE and teach_cap is not None:
            registered = teach_cap_for(f["problem_id"], f["seed"])
            extra["teach_cap"] = registered if teach_cap == "registered" else teach_cap
        return real({**f, **extra})

    brain.bind_part_d_reader = marked
    try:
        return _bind(brain, problem_id=problem_id, origin="constructed", arm=arm, **kw)
    finally:
        del brain.bind_part_d_reader


def _masks(a):
    return {
        "neuron_mask": [True] * len(a.reader.learner.neurons),
        "return_mask": [True] * len(a.port.rows),
        "return_neutered": False,
    }


def _items(pid):
    from snn_data_lake.readout.taught_problems import PROBLEMS

    return [tuple(ep) for ep in next(iter(PROBLEMS[pid].teach_epochs(0, 1)))]


def _epoch(brain, a, pid):
    for ep in _items(pid):
        brain.learn_part_d_episode(pid, ep, **_masks(a))


def _w(a):
    return json.dumps([list(n.w) for n in a.reader.learner.neurons])


def _spy_interact(monkeypatch, a):
    calls, cls = [], interaction_learning.SpikingInteractionLearner
    real = cls.interact

    def spy(self, stimulus, feedback, *args, **kw):
        if self is a.reader.learner:
            calls.append(feedback)
        return real(self, stimulus, feedback, *args, **kw)

    monkeypatch.setattr(cls, "interact", spy)
    return calls


def _plant(monkeypatch, a, *, answer, lead_label, lead):
    """PLANTED full read (`respond`, out term included) and reader drives (`_drive`, out excluded)
    of this actor's learner only: `lead_label` leads every other label by `lead`."""
    learner, cls = a.reader.learner, type(a.reader.learner)
    real_r, real_d = cls.respond, cls._drive
    top = learner.neurons[learner.responses.index(lead_label)]
    monkeypatch.setattr(
        cls, "respond", lambda self, f: answer if self is learner else real_r(self, f)
    )
    monkeypatch.setattr(
        cls,
        "_drive",
        lambda self, n, code: (
            (lead if n is top else 0.0) if self is learner else real_d(self, n, code)
        ),
    )


# ---- R-D1-EXACT (sec 10.2) ----
def test_r_d1_exact_formula_equals_one_measured_deposit_and_bounds_every_other_code():
    with _private_brain() as (brain, _):
        _, _, a = _bind_marked(brain)
        learner = a.reader.learner
        d1 = posed_problem.reader_d1(learner)
        assert abs(d1 - D1_PINNED) <= 1e-12 and abs(d1 - 0.2112487) < 1e-7
        rng = random.Random(7)
        stim = [rng.random() for _ in range(learner.n_in)]
        code = learner.encode(stim)
        others = [learner.encode([rng.random() for _ in range(learner.n_in)]) for _ in range(20)]
        n = learner.neurons[0]
        before = [learner._drive(n, c) for c in (code, *others)]
        learner._deposit(0, code, +1.0)
        after = [learner._drive(n, c) for c in (code, *others)]
        moved = [y - x for x, y in zip(before, after, strict=True)]
        assert abs(moved[0] - d1) <= 1e-12
        assert all(abs(m) <= d1 + 1e-12 for m in moved[1:])


# ---- R-NO-CLIP (sec 10.8) ----
def test_r_no_clip_the_posed_reader_has_no_stack_no_naca_no_band():
    from snn_data_lake.growth.grown_code import label_band

    with _private_brain() as (brain, _):
        _, _, a = _bind_marked(brain)
        learner = a.reader.learner
        assert learner.stack is None and learner.naca is None and label_band(learner) is None


# ---- R-RULE-EQ-MARGIN (sec 2 / 6) ----
def test_r_rule_eq_margin_wide_right_nothing_thin_right_target_step_wrong_label_step(monkeypatch):
    with _private_brain() as (brain, _):
        _, _, a = _bind_marked(brain)
        calls = _spy_interact(monkeypatch, a)
        ep = _items("ii.twin")[0]
        label = ep[-1].label
        _plant(monkeypatch, a, answer=label, lead_label=label, lead=D1)
        w0 = _w(a)
        brain.learn_part_d_episode("ii.twin", ep, **_masks(a))
        assert calls == [] and _w(a) == w0  # right by D1: nothing
        _plant(monkeypatch, a, answer=label, lead_label=label, lead=D1 * 0.999)
        brain.learn_part_d_episode("ii.twin", ep, **_masks(a))
        assert calls == [label]  # right but thin: the label step (+1 on the target only)
        other = next(x for x in a.reader.learner.responses if x != label)
        _plant(monkeypatch, a, answer=other, lead_label=label, lead=10.0)
        brain.learn_part_d_episode("ii.twin", ep, **_masks(a))
        assert calls == [label, label]  # wrong on the full read: the label step


# ---- R-OUT-FLIP (MEDIUM 1, sec 10.7) ----
def test_r_out_flip_a_full_read_flipped_by_the_out_term_is_wrong_and_steps(monkeypatch):
    """The gate judges "wrong" on the full read (out term included); the lead excludes the out term.
    Planted: reader lead >= D1 for the target, full read = another label (as an out vote of 0.893
    can make it). One label step must follow."""
    with _private_brain() as (brain, _):
        _, _, a = _bind_marked(brain)
        calls = _spy_interact(monkeypatch, a)
        ep = _items("ii.twin")[0]
        label = ep[-1].label
        other = next(x for x in a.reader.learner.responses if x != label)
        _plant(monkeypatch, a, answer=other, lead_label=label, lead=0.893)
        brain.learn_part_d_episode("ii.twin", ep, **_masks(a))
        assert calls == [label]


def test_r_out_flip_static_the_gate_answer_is_the_pre_teach_full_read():
    src = inspect.getsource(posed_problem.PosedActor._effect_read_teach)
    # the learner's own read, or its `teach_answer`: that read without the refusal of untaught lines
    assert src.index("respond = learner.respond\n") < src.index("answer = respond(features)")
    first = src.index("answer = respond(features)")
    assert first < src.index("_reader_label_1a(value, event_id, features, answer, label)")
    body = inspect.getsource(posed_problem.PosedActor._reader_label_1a)
    assert "pred = learner.responses.index(answer)" in body.replace(
        "tgt, pred = learner.responses.index(label), learner.responses.index(answer)",
        "pred = learner.responses.index(answer)",
    )


# ---- R-M_R-BOUND ----
@pytest.mark.parametrize("bad", ["m_r_off", "m_r_missing", "m_r_without_rule"])
def test_r_m_r_bound_bind_refuses_any_floor_but_d1(bad):
    with _private_brain() as (brain, _):
        if bad == "m_r_off":
            with pytest.raises(PosedRefused, match="m_r"):
                _bind_marked(brain, m_r=D1 * 1.01)
            return
        _, f, _ = _bind_marked(brain, rule=None)
        f = {k: v for k, v in f.items() if k not in ("reader_teach", "m_r")}
        if bad == "m_r_missing":
            f["reader_teach"] = RULE
        else:
            f["m_r"] = D1
        with pytest.raises(PosedRefused, match="m_r"):
            posed_source({"op": "bind", "problem_id": f["problem_id"], "factory": f})


# ---- R-ANY-PROBLEM ----
@pytest.mark.parametrize("arm", ["RSTDP_BRAIN", "RSTDP_D"])
def test_r_any_problem_the_marker_binds_on_a_plain_and_a_composite_factory(arm):
    from test_g10_alpha_route import Q, _q_factory

    with _private_brain() as (brain, _):
        _, f, a = _bind_marked(brain, arm=arm)
        assert a.factory["reader_teach"] == RULE and a.factory["m_r"] == D1
        assert "composite" not in f
        _bind(brain, problem_id="ii.xor", first=0, origin="constructed")
        q = {
            **_q_factory(brain),
            "arm": arm,
            "reader_teach": RULE,
            "m_r": D1,
        }
        q["teach_cap"] = teach_cap_for(Q, q["seed"])
        assert posed_source({"op": "bind", "problem_id": Q, "factory": q})


# ---- R-PRODUCER-INERT-STATIC / -DYNAMIC (Q4, sec 10.4) ----
def test_r_producer_inert_static_the_marked_branch_never_names_the_producer():
    assert "producer" not in inspect.getsource(posed_problem.PosedActor._reader_label_1a)
    tree = ast.parse(inspect.getsource(posed_problem.PosedActor._effect_read_teach).lstrip())
    marked = [
        n
        for n in ast.walk(tree)
        if isinstance(n, ast.If) and "READER_TEACH_GATED" in ast.unparse(n.test)
    ]
    assert marked, "the marked branch tests READER_TEACH_GATED (holds READER_TEACH_RULE)"
    assert posed_problem.READER_TEACH_RULE in posed_problem.READER_TEACH_GATED
    for n in marked:
        assert all("producer" not in ast.unparse(s) for s in n.body)


def test_r_producer_inert_dynamic_a_raising_producer_survives_40_epochs(monkeypatch):
    from snn_data_lake.readout.interaction_learning import _encode_state

    with _private_brain() as (brain, _):
        _, _, a = _bind_marked(brain, arm="RSTDP_BRAIN")
        assert a.reader.producer is not None
        state = json.dumps(_encode_state(a.reader.producer), sort_keys=True)

        mine, real = a.reader.producer, type(a.reader.producer).factor

        def boom(self, *x, **k):
            # the reader's OWN producer only: the save-time behaviour probe (behaviour_digest)
            # runs a deepcopy through the arm's reward form on a twin; disclosed in the record
            if self is mine:
                raise AssertionError("producer invoked on a marked reader")
            return real(self, *x, **k)

        monkeypatch.setattr(type(a.reader.producer), "factor", boom)
        for _ in range(40):
            _epoch(brain, a, "ii.twin")
        assert brain._r2_fault is None
        assert json.dumps(_encode_state(a.reader.producer), sort_keys=True) == state


# ---- R-ARMS-BYTE-EQUAL (Q4) ----
def test_r_arms_byte_equal_marked_rstdp_brain_and_rstdp_d_hold_the_same_weights_every_epoch():
    marks = {}
    for arm in ("RSTDP_BRAIN", "RSTDP_D"):
        with _private_brain() as (brain, _):
            _, _, a = _bind_marked(brain, arm=arm)
            seq = [_w(a)]
            for _ in range(10):
                _epoch(brain, a, "ii.twin")
                seq.append(_w(a))
            marks[arm] = seq
    assert marks["RSTDP_BRAIN"] == marks["RSTDP_D"]
    assert marks["RSTDP_D"][0] != marks["RSTDP_D"][-1]  # the reader moved


# ---- R-DOOR-OLD-REFUSES (sec 3) ----
def test_r_door_old_refuses_the_previous_build_refuses_marked_plain_and_composite_binds():
    from test_g10_alpha_route import Q, _q_factory

    old = _older(BUILD_BEFORE, "src/snn_data_lake/readout/posed_problem.py")
    with _private_brain() as (brain, _):
        _, _, a = _bind_marked(brain)
        f = a.factory
        assert "composite" not in f and f["reader_teach"] == RULE
        with pytest.raises(old.PosedRefused, match="factory fields|reader_teach"):
            old.posed_source({"op": "bind", "problem_id": f["problem_id"], "factory": f})
        q = {**_q_factory(brain), "reader_teach": RULE, "m_r": D1}
        q["teach_cap"] = teach_cap_for(Q, q["seed"])
        assert posed_source({"op": "bind", "problem_id": Q, "factory": q})
        with pytest.raises(old.PosedRefused, match="factory fields|reader_teach"):
            old.posed_source({"op": "bind", "problem_id": Q, "factory": q})


# ---- R-OLD-ROWS (sec 3): old forms still validate and take their own paths ----
def test_r_old_rows_unmarked_and_label_1a_forms_still_validate_off_a_live_home(monkeypatch):
    from test_g10_alpha_route import Q, _q_factory

    with _private_brain() as (brain, _):
        _, f, a = _bind_marked(brain, rule=None)
        assert "reader_teach" not in a.factory
        calls = _spy_interact(monkeypatch, a)
        brain.learn_part_d_episode("ii.twin", _items("ii.twin")[0], **_masks(a))
        assert len(calls) == 1 and type(calls[0]) is float  # unmarked RSTDP_BRAIN: reward path
        for rt, extra in (("label_1a", {}), ("label_1a_margin", {"m_r": 0.2029078})):
            q = {**_q_factory(brain), "reader_teach": rt, **extra}
            assert posed_source({"op": "bind", "problem_id": Q, "factory": q})


# ---- R-RULE-REPLAY: a fresh process holds a marked reader's weights byte for byte ----
def test_r_rule_replay_a_fresh_process_holds_a_marked_readers_weights():
    import os
    import sys
    import time

    from test_r2_replay_hydration import _close_for_restart

    with _private_brain() as (brain, private):
        _, _, a = _bind_marked(brain)
        start = a.reader.state_mark()
        for _ in range(3):
            _epoch(brain, a, "ii.twin")
        want = a.reader.state_mark()
        assert want != start
        assert brain._flush_interaction_learner()
        _close_for_restart(brain)
        child = r"""
import gc, json
from snn_data_lake.engine.brain import make_brain
b = make_brain(seed=0, persist=True)
try:
    print("RULE RESTART " + json.dumps({"fault": b._r2_fault,
          "mark": b._g9_actors["ii.twin"].reader.state_mark()}), flush=True)
finally:
    b.close(); del b; gc.collect()
"""
        remaining = (int(os.environ["SNDL_R2_CHILD_DEADLINE_NS"]) - time.time_ns()) / 1e9
        assert remaining > 0
        res = subprocess.run(
            [sys.executable, "-B", "-X", "gil=0", "-X", "utf8", "-c", child],
            capture_output=True,
            timeout=remaining,
            env={**os.environ, "NORD_HOME": str(private)},
        )
        assert res.returncode == 0, res.stderr.decode()[-2000:]
        line = next(x for x in res.stdout.decode().splitlines() if x.startswith("RULE RESTART "))
        got = json.loads(line[len("RULE RESTART ") :])
        assert got["fault"] is None and got["mark"] == want


# ---- R-LIVE-HOME-MARKED (Q5, sec 10.5) ----
@pytest.mark.parametrize("rule", [None, "label_1a_margin"])
def test_r_live_home_marked_a_live_home_refuses_a_new_bind_without_the_rule(monkeypatch, rule):
    from snn_data_lake.engine.brain import Brain

    with _private_brain() as (brain, _):
        monkeypatch.setattr(Brain, "_g9_on_live_home", lambda self: True)
        with pytest.raises(PosedRefused, match="READER_RULE_LIVE"):
            if rule is None:
                _bind_marked(brain, rule=None)
            else:
                _bind_marked(brain, rule=rule, m_r=0.2029078)


def test_r_dormant_a_live_home_refuses_a_marked_bind_too(monkeypatch):
    """Item 3 (A+B 11:01Z, dated change of R-LIVE-HOME-MARKED's second half): while the rule is
    dormant, a marked bind on the live home is refused too (no live posed caller); off a live
    home the marked bind is taken."""
    from test_posed_reader_band import _bind_banded

    from snn_data_lake.engine.brain import Brain

    with _private_brain() as (brain, _):
        monkeypatch.setattr(Brain, "_g9_on_live_home", lambda self: True)
        with pytest.raises(PosedRefused, match="READER_RULE_DORMANT"):
            _bind_banded(brain)  # the band row also needs reader_band on the live home
        assert "ii.twin" not in brain._g9_actors
        monkeypatch.setattr(Brain, "_g9_on_live_home", lambda self: False)
        _, _, a = _bind_marked(brain)
        assert a.factory["reader_teach"] == RULE


# ---- R-NO-UNGATED-REPLAY (sec 3; narrowed to a static red, build record) ----
def test_r_no_ungated_replay_no_source_calls_replay_on_a_posed_readers_learner():
    hits = []
    for path in (ROOT / "src" / "snn_data_lake").rglob("*.py"):
        text = path.read_text(encoding="utf-8")
        hits += [
            f"{path.name}:{m.group(0)}"
            for m in re.finditer(r"reader\.learner\.replay\(|reader\.learner,\s*\"replay\"", text)
        ]
    assert hits == []


# ---- R-CONE-STRUCT / R-CONE-FREE-KEPT (Q6, sec 10.6) ----
def test_r_cone_struct_a_marked_rstdp_brain_reader_reads_the_struct_cone():
    from snn_data_lake.growth import capacity_certificate as cc

    ys = [0, 1, 1, 0]
    assert cc.cone_signs("RSTDP_BRAIN", ys, 3, reader_teach=RULE) == cc.cone_signs("RSTDP_D", ys, 3)
    with _private_brain() as (brain, _):
        _, _, a = _bind_marked(brain)
        learner = a.reader.learner
        assert cc.cone_coverage(learner, "RSTDP_BRAIN", reader_teach=RULE) is None
        marked = cc.cone_rule_digest(learner, "RSTDP_BRAIN", reader_teach=RULE)
        assert marked != cc.cone_rule_digest(learner, "RSTDP_BRAIN")
        assert marked != cc.cone_rule_digest(learner, "RSTDP_D")


def test_r_cone_free_kept_unmarked_rstdp_brain_still_free_and_its_digest_unchanged():
    from snn_data_lake.growth import capacity_certificate as cc

    old = _older(BUILD_BEFORE, "src/snn_data_lake/growth/capacity_certificate.py")
    ys = [0, 1, 1, 0]
    assert cc.cone_signs("RSTDP_BRAIN", ys, 3) == [["free"] * 4] * 3
    with _private_brain() as (brain, _):
        _, _, a = _bind_marked(brain, rule=None)
        for arm in ("RSTDP_BRAIN", "RSTDP_D"):
            assert cc.cone_rule_digest(a.reader.learner, arm) == old.cone_rule_digest(
                a.reader.learner, arm
            )


def test_r_cone_marker_passed_the_loop_hands_the_marker_to_the_certificate():
    src = (ROOT / "src/snn_data_lake/growth/growth_loop.py").read_text(encoding="utf-8")
    assert 'reader_teach=actor.factory.get("reader_teach")' in src


# ---- R-ONE-HELPER ----
def test_r_one_helper_one_gate_call_site():
    src = Path(posed_problem.__file__).read_text(encoding="utf-8")
    assert len(re.findall(r'out_arm_d\(\s*"1a"', src)) == 1


# ---- A+B 09:28Z folds (2) and (3): reds before the probe change's run ----
def test_r_replay_dynamic_a_raising_replay_survives_teach_held_read_restart_and_replay(monkeypatch):
    """(2, A) test-time DYNAMIC partner of R-NO-UNGATED-REPLAY: every learner's `replay` raises
    (class-level; the stricter form), then a full teach, held read, checkpoint, in-process restart
    from the journal, and held read again. Throwaway home: nothing persists."""
    from snn_data_lake.engine.brain import make_brain
    from snn_data_lake.substrate import home

    def boom(self, *a, **k):
        raise AssertionError("learner.replay called")

    with _private_brain() as (brain, _):
        _, _, a = _bind_marked(brain)
        monkeypatch.setattr(interaction_learning.SpikingInteractionLearner, "replay", boom)
        for _ in range(3):
            _epoch(brain, a, "ii.twin")
        held = brain.held_output_record("ii.twin")
        want = a.reader.state_mark()
        assert brain._flush_interaction_learner()
        brain.close()
        brain._r2_draft_closed = True
        home.require_isolated_home()
        again = make_brain(seed=0, persist=True)
        try:
            assert again._r2_fault is None
            b = again._g9_actors["ii.twin"]
            assert b.reader.rule == RULE and b.reader.state_mark() == want
            assert again.held_output_record("ii.twin")["digest"] == held["digest"]
        finally:
            again.close()


def test_r_probe_label_form_a_marked_reader_is_probed_in_its_own_form(monkeypatch):
    """(3) behaviour_digest GATES restores (G9_BEHAVIOUR_CHANGED, load_state_dict), so a marked
    reader is probed in the label form: its digest equals the same reader's with no producer, and no
    producer (copy or own) is invoked."""
    import copy

    with _private_brain() as (brain, _):
        _, _, a = _bind_marked(brain, arm="RSTDP_BRAIN")
        assert a.reader.rule == RULE and a.reader.producer is not None
        bare = copy.copy(a.reader)
        bare.producer = None

        def boom(*_a, **_k):
            raise AssertionError("producer invoked by the probe on a marked reader")

        monkeypatch.setattr(type(a.reader.producer), "factor", boom)
        assert posed_problem.behaviour_digest(a.reader) == posed_problem.behaviour_digest(bare)


def test_r_probe_unmarked_digest_unchanged_against_the_previous_build():
    old = _older(BUILD_BEFORE, "src/snn_data_lake/readout/posed_problem.py")
    with _private_brain() as (brain, _):
        _, _, a = _bind_marked(brain, rule=None, arm="RSTDP_BRAIN")
        assert a.reader.rule is None
        assert posed_problem.behaviour_digest(a.reader) == old.behaviour_digest(a.reader)


def test_r_save_byte_equal_state_held_record_and_journal_unchanged_by_a_probed_save():
    """(3, B): a save that runs the probe leaves the marked reader's state, its held_out.v1 record
    and the journal rows byte-equal."""
    from snn_data_lake.substrate.home import load_episodes

    def journal():
        return json.dumps(list(load_episodes()), sort_keys=True, default=repr)

    with _private_brain() as (brain, _):
        _, _, a = _bind_marked(brain, arm="RSTDP_BRAIN")
        for _ in range(3):
            _epoch(brain, a, "ii.twin")
        before = (
            json.dumps(a.state_dict(), sort_keys=True, default=repr),
            brain.held_output_record("ii.twin"),
            journal(),
        )
        assert a.reader._bound() is not None  # the probe runs (not UNBOUND)
        assert brain._flush_interaction_learner()
        after = (
            json.dumps(a.state_dict(), sort_keys=True, default=repr),
            brain.held_output_record("ii.twin"),
            journal(),
        )
        assert after == before


# ---- STOP (A+B 11:01Z item 1): a per-problem teach cap on every label_margin_v1 bind ----
@pytest.mark.parametrize("bad", ["missing", "zero", "float", "without_rule", "over_ceiling"])
def test_r_teach_cap_bind_refuses_a_marked_bind_without_a_positive_int_cap(bad):
    with _private_brain() as (brain, _):
        _, f, _ = _bind_marked(brain, rule=None)
        f = {k: v for k, v in f.items() if k not in ("reader_teach", "m_r", "teach_cap")}
        if bad != "without_rule":
            f.update({"reader_teach": RULE, "m_r": D1})
        if bad == "zero":
            f["teach_cap"] = 0
        elif bad == "float":
            f["teach_cap"] = 8.0
        elif bad == "without_rule":
            f["teach_cap"] = 8
        elif bad == "over_ceiling":
            f["teach_cap"] = teach_cap_for(f["problem_id"], f["seed"]) + 1
        with pytest.raises(PosedRefused, match="teach_cap"):
            posed_source({"op": "bind", "problem_id": f["problem_id"], "factory": f})


def test_r_teach_cap_an_unsolved_reader_is_refused_at_its_cap_and_the_cap_survives_restart(capsys):
    from snn_data_lake.engine.brain import make_brain
    from snn_data_lake.substrate import home

    with _private_brain() as (brain, _):
        _, _, a = _bind_marked(brain, teach_cap=8)
        assert a.factory["teach_cap"] == 8 and a.reader.solved is None
        _epoch(brain, a, "ii.twin")
        assert brain.posed_port_report()["unsolved_at_teach_cap"] == {}
        _epoch(brain, a, "ii.twin")  # 8 teaches: at the cap
        assert a.teaches == 8
        at_cap = {"ii.twin": {"teaches": 8, "teach_cap": 8}}
        assert brain.posed_port_report()["unsolved_at_teach_cap"] == at_cap  # never a silent stall
        w = _w(a)
        ep = _items("ii.twin")[0]
        with pytest.raises(PosedRefused, match="POSED_TEACH_CAP"):
            brain.learn_part_d_episode("ii.twin", ep, **_masks(a))
        assert a.teaches == 8 and _w(a) == w  # refused before the append: nothing moved
        brain.read_part_d_episode(  # reads are not capped
            "ii.twin", tuple(type(t)(t.text, t.role, None) for t in ep), **_masks(a)
        )
        assert brain._flush_interaction_learner()
        brain.close()
        brain._r2_draft_closed = True
        home.require_isolated_home()
        again = make_brain(seed=0, persist=True)
        try:
            b = again._g9_actors["ii.twin"]
            assert b.factory["teach_cap"] == 8 and b.teaches == 8  # the cap rides the bind row
            assert again.posed_port_report()["unsolved_at_teach_cap"] == at_cap
            boot = capsys.readouterr().err  # A's boot line (11:11Z): named at boot, one per reader
            assert boot.count("unsolved at teach cap") == 1
            assert "posed actor ii.twin unsolved at teach cap (8 teaches, cap 8)" in boot
            with pytest.raises(PosedRefused, match="POSED_TEACH_CAP"):
                again.learn_part_d_episode("ii.twin", ep, **_masks(b))
        finally:
            again.close()


def test_r_teach_cap_is_400_epochs_times_the_problem_items():
    """Per problem (A+B 11:14Z): TEACH_CAP_V1 = A1's 400 epochs; a bind's cap in teach events is
    400 x the item count of the problem's own teach epoch (registered texts)."""
    assert TEACH_CAP_V1 == 400
    assert teach_cap_for("ii.twin", 0) == teach_cap_for("ii.xor", 0) == 1600
    assert teach_cap_for("c1d", 0) == 12_800


def test_r_teach_cap_every_registered_problem_has_one_item_count_per_epoch():
    """A 11:18Z (low): the cap is 400 x ONE item count, so every epoch of every registered problem
    must have the same count (seeds 0-3, 16 epochs each); teach_cap_for refuses otherwise."""
    from snn_data_lake.readout.taught_problems import PROBLEMS

    for pid, problem in sorted(PROBLEMS.items()):
        if pid == "hx.draw":  # G10 X1 sec 13 B-2: refused fail-closed
            continue
        for seed in range(4):
            assert len({len(e) for e in problem.teach_epochs(seed, 16)}) == 1, (pid, seed)
            assert teach_cap_for(pid, seed) == 400 * len(next(iter(problem.teach_epochs(seed, 1))))


def test_r_teach_cap_refuses_a_problem_whose_epochs_differ(monkeypatch):
    from snn_data_lake.readout.taught_problems import PROBLEMS

    twin = PROBLEMS["ii.twin"]
    real = type(twin).teach_epochs

    def ragged(self, seed, epochs):
        for k, e in enumerate(real(self, seed, epochs)):
            yield e[:-1] if k == 1 else e

    monkeypatch.setattr(type(twin), "teach_epochs", ragged)
    with pytest.raises(PosedRefused, match="teach epochs differ in item count"):
        teach_cap_for("ii.twin", 0)


def test_r_teach_cap_an_unregistered_problem_is_refused_at_bind():
    with _private_brain() as (brain, _):
        _, _, a = _bind_marked(brain)
        f = {**a.factory, "problem_id": "no.such"}
        with pytest.raises(PosedRefused, match="teach_cap: a registered problem"):
            posed_source({"op": "bind", "problem_id": "no.such", "factory": f})
        with pytest.raises(PosedRefused, match="teach_cap: a registered problem"):
            teach_cap_for("no.such", 0)


def test_r_teach_cap_an_l1_reader_flooring_at_epoch_314_is_not_refused():
    """The slowest L1 floor measured (epoch 314, run 50182) is inside the cap: the counter is
    planted at 313 epochs of twin teaches, and the whole 314th epoch is taken."""
    with _private_brain() as (brain, _):
        _, _, a = _bind_marked(brain)
        a.teaches = 313 * 4  # planted counter: the door judges teaches against the cap
        _epoch(brain, a, "ii.twin")
        assert a.teaches == 314 * 4 < a.factory["teach_cap"] == 1600
        assert brain.posed_port_report()["unsolved_at_teach_cap"] == {}


def test_r_teach_cap_a_reader_solved_on_its_last_allowed_teach_is_not_listed():
    """(b) 11:11Z: listed only while unsolved. Solved stamp PLANTED at the cap (a real solve on
    exactly the last allowed teach needs a seed search); a refused reader is not in the registry."""
    with _private_brain() as (brain, _):
        _, _, a = _bind_marked(brain, teach_cap=4)
        _epoch(brain, a, "ii.twin")
        assert brain.posed_port_report()["unsolved_at_teach_cap"] == {
            "ii.twin": {"teaches": 4, "teach_cap": 4}
        }
        a.reader.solved = {"planted": True}
        assert brain.posed_port_report()["unsolved_at_teach_cap"] == {}


def test_r_teach_cap_source_a_live_home_bind_carries_the_registered_cap(monkeypatch):
    """Item 3 owed line 1 (per problem 11:14Z): a live-home bind's teach_cap must equal
    teach_cap_for(problem, seed), judged before the dormant refusal so it holds for the first live
    bind; off the live home a smaller cap is taken."""
    from test_posed_reader_band import _bind_banded

    from snn_data_lake.engine.brain import Brain

    with _private_brain() as (brain, _):
        monkeypatch.setattr(Brain, "_g9_on_live_home", lambda self: True)
        for cap in (8, 1599):  # banded: READER_BAND_LIVE (PR 23 band row) is judged before
            with pytest.raises(PosedRefused, match="TEACH_CAP_SOURCE"):
                _bind_banded(brain, teach_cap=cap)
        with pytest.raises(PosedRefused, match="READER_RULE_DORMANT"):
            _bind_banded(brain)


def test_r_teach_cap_an_unmarked_reader_has_no_cap():
    """A solved reader takes no teach at all (G9_SOLVED_FROZEN, existing), so the cap only ever
    meets unsolved readers; an unmarked reader carries no cap."""
    with _private_brain() as (brain, _):
        _, _, u = _bind_marked(brain, rule=None)
        assert "teach_cap" not in u.factory
        for _ in range(3):
            _epoch(brain, u, "ii.twin")
        assert u.teaches == 12
        assert brain.posed_port_report()["unsolved_at_teach_cap"] == {}
