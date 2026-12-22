"""CI0 commit 6 (PREREG-CI0 v3 s6 (6), BUILD-PLAN s1 row 1e): the masked online delta rule (R-6e).

With a scope set and `scoped_refit=True`, a current-task online update leaves every past class
column of beta byte-identical. Planted red: the same stream with `scoped_refit=False` moves them
(the softmax gradient spans every column). With no scope the rule is today's (no mask reaches it).
"""

import random

import torch

from snn_data_lake.growth.neurogenesis_engine import NeurogenesisSelfImprove
from snn_data_lake.readout.online_readout import OnlineReadout

W = 8
SEED = 750_080


def _feed(eng, classes, n, seed):
    rng = random.Random(seed)
    for _ in range(n):
        c = rng.choice(classes)
        eng.observe([float(c == k) + 0.3 * rng.random() for k in range(W)], c)


def _run(scoped):
    # AMENDMENT-CI0v3-CI1v6-1210 A3 (read before this edit): R-6e's planted fault is "an UNMASKED
    # online rule moves past columns", not "an unpruned fit admitted", so the planted arm is
    # RE-PLANTED through control_no_prune (E_REFIT's declared mode); the claim arm is unchanged.
    from snn_data_lake.instruments.ci1_arms import ControlNoPrune

    eng = NeurogenesisSelfImprove(
        refit_every=5,
        seed=SEED,
        device="cpu",
        task_scope=1,
        scoped_refit=scoped,
        prune=False if scoped else ControlNoPrune("E_REFIT"),
        online_readout="delta",
    )
    _feed(eng, [5, 6], 150, SEED)
    for _ in range(5):
        eng.tick()
    eng.begin_scope(2)
    _feed(eng, [1, 2], 3, SEED + 1)  # a few wake pairs to warm the chain
    before = eng.grown_model.beta.detach().clone()
    _feed(eng, [1, 2], 40, SEED + 2)  # online updates only (no refit in between)
    return eng, before


def test_r6e_masked_online_rule_keeps_past_columns():
    eng, before = _run(scoped=True)
    beta = eng.grown_model.beta
    assert eng._readout_charge > 0  # the rule did move something
    for c in (5, 6):
        assert torch.equal(beta[:, c], before[:, c])


def test_r6e_planted_unmasked_rule_moves_past_columns():
    eng, before = _run(scoped=False)
    beta = eng.grown_model.beta
    assert any(not torch.equal(beta[:, c], before[:, c]) for c in (5, 6))


def test_mask_none_is_todays_rule():
    torch.manual_seed(0)
    s = torch.rand(5)

    class M:
        beta = torch.rand(5, 4)

    a, b = M(), M()
    b.beta = a.beta.clone()
    OnlineReadout("delta").learn(a, s, 2)
    OnlineReadout("delta").learn(b, s, 2, frozen=None)
    assert torch.equal(a.beta, b.beta)
