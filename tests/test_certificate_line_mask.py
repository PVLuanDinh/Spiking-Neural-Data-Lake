"""The certificate reads held lines through ONE accessor (G10 protected-certificate criteria r1,
PR 28 929c173): unset = today's behaviour byte for byte; held lines sit at the learner's current
weights; a Farkas form with the held lines' drive as bias proves NOT SEPARABLE UNDER PROTECTION.
Fixture seeds 7 and 9900."""

import hashlib
import json

import pytest

from snn_data_lake.growth import capacity_certificate as cc
from snn_data_lake.instruments import g10_shared_weights as sw
from snn_data_lake.readout import problem_generator as pg

GOLDEN = (
    "b7da6df3032922ec7667acf663c07d7b36da2bf0b032ffb8a34328582f8d799c"  # pinned before the edit
)


def _case(seed=7, position=4):
    learner = sw._bare_fork(sw.build(seed, "combined"))
    problem = pg.problem(sw.stream_ids("B", 0)[position])
    items = problem.items(seed, "teach")
    return learner, [pg.text(it) for it in items], [problem.label(seed, it) for it in items]


def _digest(sep):
    return hashlib.sha256(json.dumps([sep.weights, sep.reads]).encode()).hexdigest()


def test_unset_masks_leave_the_witness_byte_identical():
    learner, texts, labels = _case()
    assert cc.effective_held(learner) is None
    assert _digest(cc.separating_witness(learner, texts, labels)) == GOLDEN
    d = cc.diagnose(learner, texts, labels)
    assert d.kind == "SEPARABLE" and d.log == {}


def test_the_accessor_expands_the_neuron_mask_and_adds_the_line_mask():
    learner, _, _ = _case()
    n, d = len(learner.neurons), learner.n_in
    learner._g9_neuron_mask = [k != 1 for k in range(n)]
    held = cc.effective_held(learner)
    assert held[1] == frozenset(range(d)) and held[0] == frozenset()
    learner._g9_line_mask = [i != 3 for i in range(d)]
    held = cc.effective_held(learner)
    assert held[0] == frozenset({3}) and held[1] == frozenset(range(d))
    learner._g9_line_mask = (True,) * d
    with pytest.raises(ValueError):
        cc.effective_held(learner)


def test_with_every_line_free_the_protected_path_still_finds_a_setting():
    learner, texts, labels = _case()
    learner._g9_line_mask = [True] * learner.n_in
    d = cc.diagnose(learner, texts, labels)
    assert d.kind == "SEPARABLE" and d.log["protected"] is True


def test_a_protected_setting_keeps_held_lines_at_current_weights():
    learner, texts, labels = _case()
    held = set(range(0, learner.n_in, 2))
    learner._g9_line_mask = [i not in held for i in range(learner.n_in)]
    sep = cc.separating_witness(learner, texts, labels)
    if sep is not None:
        for k, row in enumerate(sep.weights):
            assert all(row[i] == learner.neurons[k].w[i] for i in held)


def test_with_every_line_held_a_learner_that_reads_wrong_gets_a_farkas_proof():
    learner, texts, labels = _case()
    assert [learner.route_text(t) for t in texts] != labels  # untaught: some item wrong
    learner._g9_line_mask = [False] * learner.n_in
    assert cc.separating_witness(learner, texts, labels) is None
    d = cc.diagnose(learner, texts, labels)
    assert d.kind == "UNRESOLVED" and d.log == {"protected": True, "proof": True}


def test_with_every_line_held_a_learner_that_reads_right_is_separable_at_its_own_weights():
    learner, texts, labels = _case()
    for _ in range(40):  # teach until it reads every item right (fixture)
        for t, y in zip(texts, labels, strict=True):
            learner.learn_turn(t, None, feedback=y)
        if [learner.route_text(t) for t in texts] == labels:
            break
    assert [learner.route_text(t) for t in texts] == labels
    learner._g9_line_mask = [False] * learner.n_in
    sep = cc.separating_witness(learner, texts, labels)
    assert sep is not None
    assert sep.weights == [[float(w) for w in n.w] for n in learner.neurons]


def test_the_grown_reader_reads_the_same_accessor():
    from tests.test_g3_separability_reader import _arm, _witness

    arm = _arm()
    arm._install(_witness())
    base = cc.diagnose(arm.learner, arm.texts, arm.labels, units=arm.segment, afferents=None,
                       taught=(arm.texts, arm.labels))  # fmt: skip
    arm.learner._g9_line_mask = [True] * arm.learner.n_in  # nothing held: same separator
    free = cc.diagnose(arm.learner, arm.texts, arm.labels, units=arm.segment, afferents=None,
                       taught=(arm.texts, arm.labels))  # fmt: skip
    assert base.kind == free.kind == "SEPARABLE"
    assert base.separator.weights == free.separator.weights
    arm.learner._g9_line_mask = [False] * arm.learner.n_in  # every line held
    held = cc.diagnose(arm.learner, arm.texts, arm.labels, units=arm.segment, afferents=None,
                       taught=(arm.texts, arm.labels))  # fmt: skip
    if held.kind == "SEPARABLE":
        assert held.separator.weights == [[float(w) for w in n.w] for n in arm.learner.neurons]
