"""R2 live widening (docs/handoff/R2-LIVE-WIDENING-DESIGN-DRAFT-1217.md section 2): GF-W's
`widen_lines` keeps old drives only while the joined line is silent; the block rank rule keeps
them for any joined value (W-R5). Fixture seed 3, 32 lines, 2 labels, 200 teaching turns, 50
test percepts."""

import copy
import random

import pytest

from snn_data_lake.readout.block_rank import BlockRankLearner
from snn_data_lake.readout.interaction_learning import SpikingInteractionLearner, widen_lines

N_IN = 32


def _taught(cls):
    rng = random.Random(1)
    learner = cls(["a", "b"], N_IN, seed=3)
    for _ in range(200):
        x = [float(rng.random() < 0.3) for _ in range(N_IN)]
        learner.interact(x, "a" if x[0] else "b")
    tests = [[float(rng.random() < 0.3) for _ in range(N_IN)] for _ in range(50)]
    return learner, tests


def _drives(learner, percepts):
    return [[learner._drive(n, learner.encode(p)) for n in learner.neurons] for p in percepts]


def _changed(cls, widen, value):
    learner, tests = _taught(cls)
    before = _drives(learner, tests)
    wide = copy.deepcopy(learner)
    widen(wide)
    after = _drives(wide, [p + [value(p)] for p in tests])
    return sum(
        a != b
        for row_a, row_b in zip(before, after, strict=True)
        for a, b in zip(row_a, row_b, strict=True)
    )


# joined line's value: silent, mid, fires, large, and a tie with an existing born line's value
VALUES = {
    "silent": lambda p: 0.0,
    "half": lambda p: 0.5,
    "fires": lambda p: 1.0,
    "large": lambda p: 1e6,
    "tie": lambda p: p[0],
}


@pytest.mark.parametrize("name", sorted(VALUES))
def test_block_rank_widen_keeps_old_drives(name):
    assert _changed(BlockRankLearner, lambda w: w.widen(1), VALUES[name]) == 0


def test_widen_lines_keeps_old_drives_while_joined_line_silent():
    assert _changed(SpikingInteractionLearner, lambda w: widen_lines(w, 1), VALUES["silent"]) == 0


@pytest.mark.xfail(
    strict=True,
    reason="R2-LIVE-WIDENING-DESIGN-DRAFT-1217.md s2: widen_lines keeps rank_code, so a "
    "firing joined line moves every lower born rank (100 of 100 drives); live widening uses "
    "the block rule",
)
def test_widen_lines_keeps_old_drives_when_joined_line_fires():
    assert _changed(SpikingInteractionLearner, lambda w: widen_lines(w, 1), VALUES["fires"]) == 0
