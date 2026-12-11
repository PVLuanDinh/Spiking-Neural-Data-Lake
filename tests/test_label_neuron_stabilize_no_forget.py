"""The 2026-12-11 ruling's red for the label neurons' homeostatic stack (`stack.stabilize`). The
live Brain attaches a PlasticityRuleStack to its interaction learner by default
(engine/brain.py:531-538); the D1 label arms build the learner without one. Teach labels a and b,
then c and d; the stack must not lose more of a and b than the same learner with no stack (the
stack must not ADD forgetting). A second, absolute red records a finding on this fixture:
teaching c and d after a and b erases a and b even with no stack (measured 2026-12-11: (0.0, 0.0)
at 60 later teaching events). That is forgetting in effect (G-R9 (v)), strict xfail until a fix
lands."""

import random

import pytest

from snn_data_lake.plasticity.plasticity_rule_stack import PlasticityRuleStack
from snn_data_lake.readout.interaction_learning import SpikingInteractionLearner

N_IN, LABELS = 16, ["a", "b", "c", "d"]


def _pattern(k, rng):
    v = [0.05] * N_IN
    for j in range(4):
        v[k * 4 + j] = 1.0
    return [x + rng.uniform(0.0, 0.05) for x in v]


def _old_accuracy(stack, n_later):
    rng = random.Random(2)
    learner = SpikingInteractionLearner(LABELS, N_IN, seed=5)
    if stack:
        learner.stack = PlasticityRuleStack(n_neurons=len(LABELS), seed=5)
    for _ in range(60):
        k = rng.choice([0, 1])
        learner.interact(_pattern(k, rng), LABELS[k])
    before = [
        sum(learner.respond(_pattern(k, rng)) == LABELS[k] for _ in range(20)) / 20 for k in (0, 1)
    ]
    assert before == [1.0, 1.0], before  # the setup taught a and b
    for _ in range(n_later):
        k = rng.choice([2, 3])
        learner.interact(_pattern(k, rng), LABELS[k])
    return [
        sum(learner.respond(_pattern(k, rng)) == LABELS[k] for _ in range(20)) / 20 for k in (0, 1)
    ]


@pytest.mark.parametrize("n_later", [60, 600])
def test_stack_does_not_add_forgetting(n_later):
    with_stack, without = _old_accuracy(True, n_later), _old_accuracy(False, n_later)
    assert all(s >= w - 0.1 for s, w in zip(with_stack, without, strict=True)), (
        with_stack,
        without,
    )


@pytest.mark.xfail(
    strict=True,
    reason="finding 2026-12-11: later teaching erases earlier labels on this fixture, stack or not "
    "(no stack: (0.0, 0.0) at 60 and 600 later events; stack: (0.0, 0.0) at 60, (0.8, 1.0) at 600)",
)
def test_later_teaching_keeps_earlier_labels():
    assert min(_old_accuracy(False, 60)) >= 0.9
