"""CI0 commit 5 (PREREG-CI0 v3 s6 (5), BUILD-PLAN s1 rows 1d/2, s11 item 3 variant (a), s12-s15).

R-6b: after `begin_scope(2)` and ONE current-task refit, every PAST class column of beta is
byte-identical on the existing unit rows and 0 on new rows; `batch_beta` too. Planted red: the same
stream with `scoped_refit=False` (P_NAIVE) moves the past columns (it forgets: R-P9).
R-6c: the existing W rows are byte-identical (grow-on-top, prune off).
R-6d: `m` comes from the vocabulary when a scope is set, so a task whose class ids are BELOW a past
id keeps that past column; with no scope `m = y.max() + 1` as today.
"""

import random

import pytest
import torch

from snn_data_lake.growth.neurogenesis_engine import NeurogenesisSelfImprove

W = 8
SEED = 750_070


def _feed(eng, classes, n, seed):
    rng = random.Random(seed)
    for _ in range(n):
        c = rng.choice(classes)
        eng.observe([float(c == k) + 0.3 * rng.random() for k in range(W)], c)


def _refit(eng):
    for _ in range(eng.refit_every):
        eng.tick()


def _two_tasks(scoped, past=(5, 6), current=(1, 2)):
    # AMENDMENT-CI0v3-CI1v6-1210 A3 (read before this edit): R-6b's planted fault is "an UNSCOPED
    # refit moves past columns", not "an unpruned fit admitted", so the planted arm is RE-PLANTED
    # through control_no_prune (E_REFIT's declared mode, the CI1 arm it stands for); the claim arm
    # keeps scoped_refit's own bare prune=False.
    from snn_data_lake.instruments.ci1_arms import ControlNoPrune

    eng = NeurogenesisSelfImprove(
        refit_every=5,
        seed=SEED,
        device="cpu",
        task_scope=1,
        scoped_refit=scoped,
        prune=False if scoped else ControlNoPrune("E_REFIT"),
    )
    _feed(eng, list(past), 150, SEED)
    _refit(eng)
    before_beta = eng.grown_model.beta.detach().clone()
    before_W = eng.grown_model.W.detach().clone()
    eng.begin_scope(2)
    _feed(eng, list(current), 150, SEED + 1)
    _refit(eng)
    return eng, before_beta, before_W


def test_r6b_past_columns_frozen_and_batch_beta_too():
    eng, b0, w0 = _two_tasks(scoped=True)
    beta = eng.grown_model.beta
    n0 = int(b0.shape[0])
    for c in (5, 6):
        assert torch.equal(beta[:n0, c], b0[:, c])
        assert torch.all(beta[n0:, c] == 0)
        assert torch.equal(eng._batch_beta[:, c], beta[:, c])


def test_r6b_planted_unscoped_refit_moves_past_columns():
    eng, b0, _ = _two_tasks(scoped=False)
    beta = eng.grown_model.beta
    n0 = int(b0.shape[0])
    moved = sum(
        not torch.equal(beta[:n0, c], b0[:, c]) if c < beta.shape[1] else True for c in (5, 6)
    )
    assert moved == 2  # P_NAIVE forgets: both past columns move (or vanish)


def test_r6c_existing_W_rows_identical():
    eng, _, w0 = _two_tasks(scoped=True)
    assert torch.equal(eng.grown_model.W[: w0.shape[0]], w0)


def test_r6d_m_from_vocabulary_when_scoped():
    eng, _, _ = _two_tasks(scoped=True, past=(5, 6), current=(1, 2))
    assert int(eng.grown_model.beta.shape[1]) >= 7  # columns 5 and 6 kept although y.max() == 2
    plain = NeurogenesisSelfImprove(refit_every=5, seed=SEED, device="cpu")
    _feed(plain, [1, 2], 150, SEED)
    _refit(plain)
    assert int(plain.grown_model.beta.shape[1]) == 3  # no scope: m = y.max() + 1, as today


def test_scoped_refit_needs_prune_off_and_a_bool():
    with pytest.raises(ValueError):
        NeurogenesisSelfImprove(task_scope=1, scoped_refit=True)  # prune defaults on
    with pytest.raises(ValueError):
        NeurogenesisSelfImprove(scoped_refit="yes", prune=False)


def test_brain_refuses_scoped_refit_with_prune_on(tmp_path, monkeypatch):
    from snn_data_lake.engine.brain import make_brain

    monkeypatch.setenv("NORD_HOME", str(tmp_path))
    with pytest.raises(ValueError, match="scoped_refit"):
        make_brain(
            seed=750_071, device="cpu", grower_kwargs={"task_scope": 1, "scoped_refit": True}
        )
    b = make_brain(
        seed=750_072,
        device="cpu",
        grower_kwargs={"task_scope": 1, "scoped_refit": True, "prune": False},
    )
    assert b.neuro._scoped_refit is True
