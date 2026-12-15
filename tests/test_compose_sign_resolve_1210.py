"""T4 sign_resolve under CI0's scoped refit (A+B ruled 2026-12-10, compose of G3 onto main).

The frozen past columns enter the solve as fixed constants: byte-equal across sign_resolve, checked
on their Dale signs first (refused by name if off, never fixed); only the current scope's columns
are solved. The unscoped path is PR 23's. The probe that found the defect: scope 1 {0,1}, then
scope 2 {2,3}, past columns moved 0.916 under the whole-matrix re-solve.
"""

import random

import pytest
import torch

from snn_data_lake.growth.neurogenesis_engine import NeurogenesisSelfImprove
from snn_data_lake.growth.ng_snn import check_signed_rows

W, SEED = 6, 750_071


@pytest.fixture(autouse=True)
def _t4_signed_on(monkeypatch):
    """DATED 2026-12-15 (FINDING T4-ORACLE, A+B 2026-12-12): the T4 sign draw is dormant by default
    (neurogenesis_engine.T4_SIGN_LIVE = False, 6fd07a007). This file came in with the compose
    (34c88af48, 2026-12-10) before that, and 0f7e322af's follow-through that switched the
    signed-path reds on for the test only did not reach it: with T4 off no refit calls
    sign_resolve, so `model.signs` is None and the spy never runs. These reds' subject is the
    SIGNED path, so they switch it on for the test only; never a live setting."""
    from snn_data_lake.growth import neurogenesis_engine as _ne

    monkeypatch.setattr(_ne, "T4_SIGN_LIVE", True)


def _feed(eng, cats, n, rng):
    for i in range(n):
        c = cats[i % len(cats)]
        eng.observe([float(c == k) + 0.2 * rng.random() for k in range(W)], c)


def _two_scopes(monkey=None):
    rng = random.Random(1)
    eng = NeurogenesisSelfImprove(
        refit_every=10, seed=12, device="cpu", task_scope=1, prune=False, scoped_refit=True
    )
    _feed(eng, [0, 1], 80, rng)
    eng._refit()
    b0 = eng._model.beta.detach().cpu().clone()
    eng.begin_scope(2)
    _feed(eng, [2, 3], 80, rng)
    seen = {}
    real = type(eng._model).sign_resolve

    def spy(self, X, y, signs, frozen=None):
        seen["before"] = self.beta.detach().cpu().clone()
        seen["frozen"] = frozen
        if monkey:
            monkey(self, frozen)
        return real(self, X, y, signs, frozen=frozen)

    type(eng._model).sign_resolve = spy
    try:
        eng._refit()
    finally:
        type(eng._model).sign_resolve = real
    return eng, b0, seen


def test_past_columns_are_byte_equal_across_sign_resolve():
    eng, b0, seen = _two_scopes()
    beta = eng._model.beta.detach().cpu()
    assert sorted(seen["frozen"]) == [0, 1]
    for c in (0, 1):
        assert torch.equal(beta[:, c], seen["before"][:, c])  # a move of exactly 0.0
        k = int(b0.shape[0])
        assert float((beta[:k, c] - b0[:, c]).abs().max()) == 0.0


def test_current_scope_columns_are_sign_correct_and_solved():
    eng, _b0, seen = _two_scopes()
    beta = eng._model.beta.detach().cpu()
    signs = eng._model.signs
    assert any(signs), "vacuous: no signed row"
    check_signed_rows(beta, signs)
    assert all(bool(beta[:, c].abs().sum() > 0) for c in (2, 3)), "a current column was not solved"


def test_unscoped_path_is_pr23s_whole_solve():
    rng = random.Random(3)
    eng = NeurogenesisSelfImprove(refit_every=10, seed=13, device="cpu")
    _feed(eng, [0, 1, 2], 90, rng)
    eng._refit()
    m = eng._model
    X = torch.tensor(eng._buf_x, dtype=torch.float32)
    y = torch.tensor(eng._buf_y)
    signs = list(m.signs)
    # PR 23's body, verbatim: one whole-matrix solve under the bounds
    Y = torch.zeros(int(X.shape[0]), int(m.beta.shape[1]))
    Y[torch.arange(int(X.shape[0])), y] = 1.0
    ref = m._solve_beta(m._rates(X, m.W, m.b), Y, signs)
    m.sign_resolve(X, y, signs)
    assert torch.equal(m.beta, ref)


def test_a_planted_wrong_sign_frozen_column_refuses():
    def plant(model, frozen):
        j = next(i for i, s in enumerate(model.signs) if s != 0)
        model.beta[j, sorted(frozen)[0]] = -1.0 if model.signs[j] > 0 else 1.0

    with pytest.raises(ValueError, match="frozen column 0 is off its Dale sign"):
        _two_scopes(monkey=plant)
