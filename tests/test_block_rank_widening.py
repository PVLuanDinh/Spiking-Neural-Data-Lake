"""Readout widening law r2, R2 (docs/handoff/READOUT-WIDENING-LAW-DESIGN-1205.md): the
prefix-stable BLOCK rank rule for a learner still learning. Fixture seeds only (7300-7309);
no board seed, no real home."""

import random

import pytest

from snn_data_lake.readout.block_rank import BlockRankLearner, block_rank_code
from snn_data_lake.readout.interaction_learning import SpikingInteractionLearner
from snn_data_lake.sensorimotor.rank_order_coding import rank_code

LABELS = ["A", "B", "C"]


def _stream(seed, n, length=60):
    rng = random.Random(seed)
    return [([rng.random() for _ in range(n)], rng.choice(LABELS)) for _ in range(length)]


def _drives(learner, x):
    code = learner.encode(x)
    return [learner._drive(nr, code) for nr in learner.neurons]


@pytest.mark.parametrize("seed", [7300, 7301])
def test_k0_byte_identical_to_incumbent(seed):
    """k = 0: with no joined line the block learner is the incumbent, byte for byte."""
    n = 32
    inc = SpikingInteractionLearner(LABELS, n, seed=seed)
    blk = BlockRankLearner(LABELS, n, seed=seed)
    for x, y in _stream(seed, n):
        assert inc.interact(x, y) == blk.interact(x, y)
        assert _drives(inc, x) == _drives(blk, x)
    assert [nr.w for nr in inc.neurons] == [nr.w for nr in blk.neurons]
    assert inc.t_post == blk.t_post


def test_block_code_born_prefix_is_rank_code():
    x = [0.3, 0.9, 0.1, 0.5, 2.0, -1.0]
    assert block_rank_code(x, 4) == rank_code(x[:4]) + rank_code(x[4:])
    assert block_rank_code(x[:4], 4) == rank_code(x[:4])


@pytest.mark.parametrize("seed", [7302, 7303])
@pytest.mark.parametrize("k", [1, 3])
def test_widened_drives_on_old_rows_byte_identical(seed, k):
    """Neutrality red: widened by k lines, drives on old rows are byte-identical for ANY
    value of the new inputs."""
    n = 32
    blk = BlockRankLearner(LABELS, n, seed=seed)
    for x, y in _stream(seed, n):
        blk.interact(x, y)
    probes = [x for x, _ in _stream(seed + 50, n, 20)]
    before = [_drives(blk, x) for x in probes]
    t_post = blk.t_post
    blk.widen(k)
    assert blk.n_in == n + k and blk.born == n and blk.t_post == t_post
    rng = random.Random(seed)
    for extra in ([10.0] * k, [-10.0] * k, [rng.random() for _ in range(k)], [0.5] * k):
        assert [_drives(blk, x + extra) for x in probes] == before


def test_widen_appends_zero_lines():
    blk = BlockRankLearner(LABELS, 8, seed=7304)
    old = [list(nr.w) for nr in blk.neurons]
    blk.widen(2)
    for nr, w in zip(blk.neurons, old, strict=True):
        assert nr.w == w + [0.0, 0.0] and len(nr.e) == 10 and len(nr.t_pre) == 10 and nr.n == 10


def test_widen_refuses_stack_and_zoo():
    with pytest.raises(ValueError, match="BLOCK_RANK"):
        BlockRankLearner(LABELS, 8, seed=7304, stack=object())
    with pytest.raises(ValueError, match="BLOCK_RANK"):
        BlockRankLearner(LABELS, 8, seed=7304, t_post=4.0).widen(0)


def _reachable(seed, n, k, epochs=30):
    """Born inputs are noise with one distribution for both labels; only the joined units
    separate the labels: label A has joined unit 0 above the rest of the joined block, B below."""
    rng = random.Random(seed)
    blk = BlockRankLearner(["A", "B"], n, seed=seed)
    blk.widen(k)

    def sample(label):
        joined = [rng.random() * 0.5 for _ in range(k)]
        joined[0] = 1.0 if label == "A" else -1.0
        return [rng.random() for _ in range(n)] + joined, label

    train = [sample(rng.choice("AB")) for _ in range(200)]
    test = [sample(rng.choice("AB")) for _ in range(200)]
    for _ in range(epochs):
        for x, y in train:
            blk.interact(x, y)
    return sum(blk.respond(x) == y for x, y in test) / len(test)


@pytest.mark.xfail(
    strict=True,
    reason="R2.1 (2026-12-05): FAILS at chance; joined ranks 0..k-1 give PSP ~1e-14 "
    "at t_post 256, tau 8. Note says 'W1 is not neutral; every join is judged by the "
    "transaction alone' until C+D rule.",
)
@pytest.mark.parametrize("seed", [7305, 7306])
def test_reachable_posed_config(seed):
    """Reachable red at the posed learner's configuration (n_in 256, t_post 256, tau 8): a
    learner taught where only joined units separate the labels must come to answer by them."""
    assert _reachable(seed, 256, 4) >= 0.9
