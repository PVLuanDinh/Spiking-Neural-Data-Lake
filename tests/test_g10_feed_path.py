"""G10 alpha FEED-PATH step r1 (DESIGN specs/022-unified-brain-arc/evidence/
g10-alpha-feed-path-DESIGN-1207.md sec 9; A+B 2026-12-07 03:54Z picked O3; red intents committed at
5e5d6600 before these reds ran): a composite Q reader's label teaching gated by the ONE helper
out_arm_d (arm 1a), opt-in by the factory marker `reader_teach: label_1a`.
Fixtures only; no live path, no claim."""

import inspect
import json
import re
import subprocess
from pathlib import Path

import pytest
from test_g10_alpha_route import Q, _older_posed, _q_factory
from test_g10_unit_answer_path import _answer, _gg, _teach_gg
from test_r2_replay_hydration import _private_brain

from snn_data_lake.readout import interaction_learning, posed_problem
from snn_data_lake.readout.posed_problem import READER_TEACH, PosedRefused, posed_source

ROOT = Path(__file__).resolve().parents[1]
BUILD_BEFORE = "cd1664b2"


def _marked(brain, **kw):
    return {**_q_factory(brain, **kw), "reader_teach": READER_TEACH}


def _bound(brain, factory):
    from test_g9_posed_actor import _bind

    _, _, a = _bind(brain, problem_id="ii.xor", first=0, origin="constructed")
    _, _, b = _bind(brain, problem_id="ii.twin", first=10, origin="constructed")
    brain.bind_part_d_reader(factory)
    assert brain._r2_fault is None
    return a, b, brain._g9_actors[Q]


def _spy_interact(monkeypatch, q):
    calls, cls = [], interaction_learning.SpikingInteractionLearner
    real = cls.interact

    def spy(self, stimulus, feedback, *args, **kw):
        if self is q.reader.learner:
            calls.append(feedback)
        return real(self, stimulus, feedback, *args, **kw)

    monkeypatch.setattr(cls, "interact", spy)
    return calls


def _mark(q):
    """The reader's learner weights only (row (b) moves the port rows in the same teach)."""
    return json.dumps(q.reader.learner._snapshot(), sort_keys=True)


# ---- R-READER-1A ----
def test_r_reader_1a_a_right_answer_leaves_the_reader_a_wrong_one_is_one_label_step(monkeypatch):
    with _private_brain() as (brain, _):
        a, b, q = _bound(brain, _marked(brain, w_target=0.8))
        calls = _spy_interact(monkeypatch, q)
        planted = ["GOAL"]
        _answer(monkeypatch, q, lambda: planted[0])
        _gg(a, b)
        before = _mark(q)
        _teach_gg(brain, q)  # taught GOAL, pre-teach answer GOAL: right
        assert calls == [] and _mark(q) == before
        planted[0] = "GREET"
        _teach_gg(brain, q)  # wrong: the existing label step, +1 GOAL / -1 on the wrong answer
        assert calls == ["GOAL"] and _mark(q) != before


# ---- R-READER-GATE-GOLDEN ----
def test_r_reader_gate_golden_the_call_site_equals_the_s1_golden_1a_rows(monkeypatch):
    gold = json.loads(
        (Path(__file__).parent / "fixtures" / "s1_rule_d_golden_46094d50.json").read_text()
    )
    rows = [
        (r, o)
        for r, o in zip(gold["grid"], gold["outputs"]["1a"], strict=True)
        if r[1] == 1.0 and r[0] == r[2]
    ]
    assert len(rows) == 6
    src = inspect.getsource(posed_problem.PosedActor._reader_label_1a)
    assert src.count("out_arm_d(") == 1 and 'out_arm_d("1a",' in src
    with _private_brain() as (brain, _):
        _, _, q = _bound(brain, _marked(brain))
        labels = q.reader.learner.responses
        seen, real = [], posed_problem.out_arm_d
        monkeypatch.setattr(
            posed_problem, "out_arm_d", lambda *a, **k: seen.append((a, k)) or real(*a, **k)
        )
        calls = []  # a recording stub: the call site's decision only, nothing journaled
        monkeypatch.setattr(
            type(q.reader.learner), "interact", lambda self, x, fb, *a, **k: calls.append(fb)
        )
        value = {"neuron_mask": [True] * len(labels), "turns": [["x", "user", None]]}
        features = [0.0] * q.reader.learner.n_in
        for (li, _d, t, ans), out in rows:
            del seen[:], calls[:]
            q._reader_label_1a(value, f"golden-{li}-{ans}", features, labels[ans], labels[t])
            assert seen == [
                (("1a",), {"li": li, "d": 1.0, "target": t, "answer": ans, "stats": {}})
            ]
            assert (calls == [labels[t]]) == (out != 0.0)


# ---- R-READER-OPT-IN ----
def test_r_reader_opt_in_without_the_marker_the_reward_path_and_the_gate_never_runs(monkeypatch):
    """Dated amendment of the 9.1 intent (2026-12-07): byte-identity with the cd1664b2 build is
    shown by the unmarked path never reaching the new method (a raise planted there) and taking the
    reward path; the posed suites and pool goldens pass unchanged in the regression."""
    with _private_brain() as (brain, _):
        a, b, q = _bound(brain, _q_factory(brain, w_target=0.8))
        calls = _spy_interact(monkeypatch, q)

        def never(*_a, **_k):
            raise AssertionError("gate reached without the marker")

        monkeypatch.setattr(posed_problem.PosedActor, "_reader_label_1a", never)
        _gg(a, b)
        _teach_gg(brain, q)
        assert len(calls) == 1 and type(calls[0]) is float


# ---- R-READER-TEACH-REFUSED / R-READER-DOOR ----
@pytest.mark.parametrize("bad", ["not_composite", "bad_value"])
def test_r_reader_teach_refused(bad):
    with _private_brain() as (brain, _):
        f = _marked(brain)
        if bad == "not_composite":
            del f["composite"]
        else:
            f["reader_teach"] = "label"
        with pytest.raises(PosedRefused, match="reader_teach"):
            posed_source({"op": "bind", "problem_id": Q, "factory": f})


def test_r_reader_door_the_previous_build_refuses_the_key():
    old = _older_posed(BUILD_BEFORE)
    with _private_brain() as (brain, _):
        f = _marked(brain)
        assert posed_source({"op": "bind", "problem_id": Q, "factory": f})
        with pytest.raises(old.PosedRefused, match="factory fields"):
            old.posed_source({"op": "bind", "problem_id": Q, "factory": f})


# ---- R-PARTS-HELD ----
def test_r_parts_held_a_marked_q_teaching_epoch_leaves_both_parts_digests(monkeypatch):
    with _private_brain() as (brain, _):
        a, b, q = _bound(brain, _marked(brain, w_target=0.8))
        before = (a.held_digest(), b.held_digest())
        planted = ["GREET"]
        _answer(monkeypatch, q, lambda: planted[0])
        _gg(a, b)
        for ans in ("GREET", "GOAL", "ARM", "GREET"):
            planted[0] = ans
            _teach_gg(brain, q)
        assert (a.held_digest(), b.held_digest()) == before


# ---- R-BAND-OUT-UNCHANGED ----
def _def_source(text, name):
    m = re.search(rf"^(@[^\n]*\n)*def {name}\(.*?(?=^\S)", text, re.S | re.M)
    assert m, name
    return m.group(0)


#: grown_out_deposit's body on this lineage is the grown cascade's cascade-aware form (05536455,
#: PR 23's merge into the PR 45 grown cascade branch: one latencies() call keyed by unit_id,
#: 6170ff99), which BUILD_BEFORE's lineage (PR 44) did not carry; the landing batch (PR 89)
#: composes both. The feed-path build still may not touch it.
CASCADE_DEPOSIT = "05536455"


@pytest.mark.parametrize(
    "path,name,ref",
    [
        ("src/snn_data_lake/growth/grown_code.py", "label_band", BUILD_BEFORE),
        ("src/snn_data_lake/readout/posed_problem.py", "canonical_out_w_max", BUILD_BEFORE),
        ("src/snn_data_lake/readout/posed_problem.py", "grown_out_deposit", CASCADE_DEPOSIT),
        ("src/snn_data_lake/readout/posed_problem.py", "out_arm_d", BUILD_BEFORE),
    ],
)
def test_r_band_out_unchanged_sources_equal_the_previous_build(path, name, ref):
    old = subprocess.run(
        ["git", "show", f"{ref}:{path}"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=True,
    ).stdout
    assert _def_source((ROOT / path).read_text(), name) == _def_source(old, name)


# ---- R-FEED-EXISTING ----
def test_r_feed_existing_turn_features_is_the_only_feed_into_qs_features():
    text = (ROOT / "src/snn_data_lake/readout/posed_problem.py").read_text()
    assert text.count("pool_features(") == 1
    assert "pool_features(" in inspect.getsource(posed_problem.PosedActor._turn_features)


# ---- R-READER-REPLAY ----
def test_r_reader_replay_a_fresh_process_holds_qs_reader_weights_byte_for_byte():
    import os
    import sys
    import time

    from test_r2_replay_hydration import _close_for_restart

    with _private_brain() as (brain, private):
        a, b, q = _bound(brain, _marked(brain, w_target=0.8))
        _gg(a, b)
        start = _mark(q)
        full = q.reader.state_mark
        for _ in range(3):
            _teach_gg(brain, q)
        assert _mark(q) != start
        want = full()
        assert want  # the natural answers were wrong at least once: the reader moved
        assert brain._flush_interaction_learner()
        _close_for_restart(brain)
        child = r"""
import gc, json
from snn_data_lake.engine.brain import make_brain
b = make_brain(seed=0, persist=True)
try:
    print("READER RESTART " + json.dumps({"fault": b._r2_fault,
          "mark": b._g9_actors["c1d"].reader.state_mark()}), flush=True)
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
        line = next(x for x in res.stdout.decode().splitlines() if x.startswith("READER RESTART "))
        got = json.loads(line[len("READER RESTART ") :])
        assert got["fault"] is None and got["mark"] == want


# ---- reader margin row r1 (DESIGN g10-alpha-reader-margin-DESIGN-1207.md secs 5 + 7.1;
# intents 381a6950 + 578ce90a, own commits before these reds ran) ----
def _margin_marked(brain, m_r, **kw):
    return {**_q_factory(brain, **kw), "reader_teach": "label_1a_margin", "m_r": m_r}


def _plant_lead(monkeypatch, q, label, lead):
    """PLANTED reader drives of Q's learner only: `label` leads every other label by `lead`."""
    learner, cls = q.reader.learner, type(q.reader.learner)
    top, real = learner.neurons[learner.responses.index(label)], cls._drive
    monkeypatch.setattr(
        cls,
        "_drive",
        lambda self, n, code: (
            (lead if n is top else 0.0) if self is learner else real(self, n, code)
        ),
    )


def test_r_reader_margin_thin_right_is_one_target_step_wide_right_is_nothing_wrong_as_1a(
    monkeypatch,
):
    with _private_brain() as (brain, _):
        a, b, q = _bound(brain, _margin_marked(brain, 0.5, w_target=0.8))
        calls = _spy_interact(monkeypatch, q)
        _gg(a, b)
        _plant_lead(monkeypatch, q, "GOAL", 0.4)  # right by 0.4 < m_r 0.5: thin
        before = _mark(q)
        _teach_gg(brain, q)
        assert calls == ["GOAL"] and _mark(q) != before
        _plant_lead(monkeypatch, q, "GOAL", 0.6)  # right by 0.6 >= m_r: nothing
        before = _mark(q)
        _teach_gg(brain, q)
        assert calls == ["GOAL"] and _mark(q) == before
        _plant_lead(monkeypatch, q, "GREET", 5.0)  # wrong: the 1a label step
        _teach_gg(brain, q)
        assert calls == ["GOAL", "GOAL"]


def test_r_reader_margin_one_helper_and_label_1a_unchanged():
    src = inspect.getsource(posed_problem.PosedActor._reader_label_1a)
    assert src.count("out_arm_d(") == 1 and 'out_arm_d("1a",' in src
    assert posed_problem.READER_TEACH == "label_1a"


@pytest.mark.parametrize("bad", ["no_m_r", "m_r_without_margin", "zero", "int"])
def test_r_reader_margin_refusals(bad):
    with _private_brain() as (brain, _):
        f = _margin_marked(brain, 0.2029078)
        if bad == "no_m_r":
            del f["m_r"]
        elif bad == "m_r_without_margin":
            f["reader_teach"] = READER_TEACH
        elif bad == "zero":
            f["m_r"] = 0.0
        else:
            f["m_r"] = 1
        with pytest.raises(PosedRefused, match="m_r"):
            posed_source({"op": "bind", "problem_id": Q, "factory": f})


def test_r_reader_margin_door_the_feed_path_build_refuses_it():
    old = _older_posed("d7bb5efc")
    with _private_brain() as (brain, _):
        f = _margin_marked(brain, 0.2029078)
        assert posed_source({"op": "bind", "problem_id": Q, "factory": f})
        with pytest.raises(old.PosedRefused):
            old.posed_source({"op": "bind", "problem_id": Q, "factory": f})


@pytest.mark.parametrize("marker", ["label_1a", "label_1a_margin"])
def test_r_reward_path_off_the_producer_never_runs_under_reader_teach(monkeypatch, marker):
    with _private_brain() as (brain, _):
        f = _marked(brain, w_target=0.8)
        if marker == "label_1a_margin":
            f = _margin_marked(brain, 0.2029078, w_target=0.8)
        a, b, q = _bound(brain, f)
        assert q.reader.producer is not None  # the reward path exists on this reader
        produced = []
        cls = type(q.reader.producer)
        real = cls.factor
        monkeypatch.setattr(
            cls, "factor", lambda self, *x, **k: produced.append(1) or real(self, *x, **k)
        )
        calls = _spy_interact(monkeypatch, q)
        _gg(a, b)
        for ans in ("GREET", "GOAL", "GREET"):
            _answer(monkeypatch, q, lambda ans=ans: ans)
            _teach_gg(brain, q)
        assert produced == [] and all(type(c) is str for c in calls) and calls


def test_r_nothing_drifts_the_label_step_rests_once_every_item_clears_m_r(monkeypatch):
    with _private_brain() as (brain, _):
        a, b, q = _bound(brain, _margin_marked(brain, 0.2029078, w_target=0.8))
        _gg(a, b)
        _plant_lead(monkeypatch, q, "GOAL", 1.0)  # clears m_r
        before = (_mark(q), a.held_digest(), b.held_digest())
        calls = _spy_interact(monkeypatch, q)
        for _ in range(10):
            _teach_gg(brain, q)
        assert calls == [] and (_mark(q), a.held_digest(), b.held_digest()) == before
