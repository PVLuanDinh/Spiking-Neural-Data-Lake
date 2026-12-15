"""The certificate reads held lines through ONE accessor (G10 protected-certificate criteria r1,
PR 28 929c173): unset = today's behaviour byte for byte; held lines sit at the learner's current
weights; a Farkas form with the held lines' drive as bias proves NOT SEPARABLE UNDER PROTECTION.
Fixture seeds 7 and 9900."""

import hashlib
import json

import pytest

from snn_data_lake.growth import capacity_certificate as cc
from snn_data_lake.instruments import g10_shared_weights as sw
from snn_data_lake.readout import problem_generator_pure as pg

GOLDEN = (
    "b7da6df3032922ec7667acf663c07d7b36da2bf0b032ffb8a34328582f8d799c"  # pinned before the edit
)


def _case(seed=7, position=4, stack=False):
    # stack=False: the protected path is the stack-OFF branch 4 (merge 2026-12-06: a stacked
    # learner with held lines is refused closed, STACK_HELD_WHY; with none it takes PR 23's
    # stack-ON branch 4)
    learner = sw._bare_fork(sw.build(seed, "combined"))
    if not stack:
        learner.stack = None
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
    assert d.kind == "UNRESOLVED" and d.log["protected"] and d.log["proof"] is True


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


# --- Proof rule form Z (A+B, Dec 5): lam >= 0 and residual <= tol x scale re-checked apart from
# the LP; lam.b <= 0; within 100 x tol of zero counts only on a structural boundary (two differently
# labelled items with equal free-line inputs AND equal held-line drive on every label).

A2 = [[1.0, -1.0], [-1.0, 1.0]]  # two rows; lam = (0.5, 0.5) gives A^T lam = 0
TOL = 1e-9


def test_a_clearly_negative_lam_b_with_a_clean_vector_is_a_proof():
    j = cc.judge_proof(A2, [-1.0, 0.0], [0.5, 0.5], TOL, structural=False)
    assert j["proof"] and j["lam_b"] == -0.5 and j["residual"] == 0.0


def test_a_positive_lam_b_inside_tolerance_is_not_a_proof():
    j = cc.judge_proof(A2, [1e-9, 0.0], [0.5, 0.5], TOL, structural=True)
    assert not j["proof"] and j["lam_b"] > 0


def test_a_spurious_ray_from_a_near_feasible_lp_is_not_a_proof():
    # the vector misses A^T lam = 0 beyond tolerance: re-checked apart from the LP status
    j = cc.judge_proof(A2, [-1.0, -1.0], [0.6, 0.4], TOL, structural=False)
    assert not j["proof"] and j["residual"] > TOL


def test_a_negative_lam_entry_is_not_a_proof():
    j = cc.judge_proof(A2, [-1.0, 0.0], [1.5, -0.5], TOL, structural=False)
    assert not j["proof"]


def test_lam_b_within_100_tol_of_zero_counts_only_on_the_structural_boundary():
    near = [-50e-9, 0.0]  # lam.b = -25 x tol (scale 1)
    assert not cc.judge_proof(A2, near, [0.5, 0.5], TOL, structural=False)["proof"]
    assert cc.judge_proof(A2, near, [0.5, 0.5], TOL, structural=True)["proof"]
    zero = cc.judge_proof(A2, [0.0, 0.0], [0.5, 0.5], TOL, structural=True)
    assert zero["proof"] and zero["lam_b"] == 0.0


def test_identical_free_inputs_and_held_drive_with_different_labels_is_structural():
    phis = [[1.0, 2.0, 3.0], [1.0, 2.0, 3.0]]
    held = [frozenset({2}), frozenset({2})]
    offset = [[0.3, 0.1], [0.3, 0.1]]
    assert cc.identical_pair(phis, [0, 1], held, offset, TOL)
    assert not cc.identical_pair(phis, [0, 0], held, offset, TOL)  # same label: no boundary


def test_equal_free_lines_with_different_held_drive_is_not_structural():
    phis = [[1.0, 2.0, 3.0], [1.0, 2.0, 9.0]]  # line 2 is held and differs
    held = [frozenset({2}), frozenset({2})]
    offset = [[0.3, 0.1], [0.9, 0.1]]
    assert not cc.identical_pair(phis, [0, 1], held, offset, TOL)


def test_identical_texts_with_different_labels_under_protection_read_as_a_structural_proof():
    learner, texts, labels = _case()
    other = next(lab for lab in learner.responses if lab != labels[0])
    learner._g9_line_mask = [i % 2 == 0 for i in range(learner.n_in)]
    p = cc.protected_proof(
        learner, [texts[0], texts[0]], [labels[0], other], cc.effective_held(learner)
    )
    assert p["proof"] and p["structural"] and abs(p["lam_b"]) <= 100 * TOL


def test_the_protected_diagnosis_writes_lam_b_and_the_residual():
    learner, texts, labels = _case()
    learner._g9_line_mask = [False] * learner.n_in
    d = cc.diagnose(learner, texts, labels)
    assert d.log["protected"] and d.log["proof"] is True
    assert d.log["lam_b"] < 0 and d.log["residual"] >= 0.0


def test_a_stacked_learner_with_held_lines_is_refused_closed():
    # merge of PR 23 f14fb5e2+ into PR 44: the combination is not derived (STACK_HELD_WHY)
    learner, texts, labels = _case(stack=True)
    learner._g9_line_mask = [True] * learner.n_in
    d = cc.diagnose(learner, texts, labels)
    assert d.kind == "UNRESOLVED" and d.log == {"protected": True, "why": cc.STACK_HELD_WHY}


def test_a_stacked_learner_without_held_lines_takes_the_stack_on_branch():
    learner, texts, labels = _case(stack=True)
    d = cc.diagnose(learner, texts, labels)
    assert d.log["reader_config"]["stack"] == "ON" and d.log["reader_config"]["branch"] == 4


def test_a_stacked_learner_with_a_neuron_mask_hold_is_carried_not_refused():
    # fold (i) refused this until row (ii) (PR 23 4c23eca5) pinned a held neuron at its current
    # weight in both certificate LPs; dropped in the merge of PR 23 750a04c1 (A+B 20:07Z)
    learner, texts, labels = _case(stack=True)
    assert getattr(learner, "_g9_line_mask", None) is None
    learner._g9_neuron_mask = [False] + [True] * (len(learner.neurons) - 1)
    d = cc.diagnose(learner, texts, labels)
    assert (d.log or {}).get("why") != cc.STACK_HELD_WHY


def test_the_grown_separator_carries_a_neuron_mask_hold_and_refuses_a_line_mask():
    from snn_data_lake.instruments import capacity_family as cf

    pid = cf.all_ids("cap4", 0)[0]
    learner = cf.incumbent()
    assert learner.stack is not None
    items = cf.items(pid)
    units, _ = cf.witness(learner, items, [])
    texts, labs = [t for t, _ in items], [y for _, y in items]
    scratch = cc._detached_copy(learner)
    cf._port(scratch, units)
    scratch._g9_neuron_mask = [False] + [True] * (len(scratch.neurons) - 1)
    _, log = cc.grown_separator(scratch, texts, labs, units, None, taught=(texts, labs))
    assert log.get("why") != cc.STACK_HELD_WHY
    scratch._g9_line_mask = [True] * scratch.n_in
    sep, log = cc.grown_separator(scratch, texts, labs, units, None, taught=(texts, labs))
    assert sep is None and log["why"] == cc.STACK_HELD_WHY
