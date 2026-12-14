"""One-grower T4 (design D C3; record evidence/one-grower-t4-sign-1205.md): the readout solve is
sign-constrained, every deposit keeps each row on its Dale side, and restore checks it (a T4 blob
that breaks the sign or lost its marker is refused; a pre-T4 blob is projected)."""

import io

import numpy as np
import pytest
import torch

from snn_data_lake.growth import ng_snn
from snn_data_lake.growth.neurogenesis_engine import (
    NeurogenesisSelfImprove,
    SyntheticPerceptStream,
)
from snn_data_lake.readout.online_readout import OnlineReadout


@pytest.fixture(autouse=True)
def _t4_signed_on(monkeypatch):
    """DATED 2026-12-12 (FINDING T4-ORACLE, A+B): the T4 sign draw is dormant by default
    (neurogenesis_engine.T4_SIGN_LIVE = False). These reds' subject is the SIGNED path (the bounded
    solve and what rides on it), so they switch it on for the test only; never a live setting."""
    from snn_data_lake.growth import neurogenesis_engine as _ne

    monkeypatch.setattr(_ne, "T4_SIGN_LIVE", True)


SEED = 4100  # outside the A/B's seeds 4000-4039


def _driven(ticks=400, readout=None, signed=True):
    eng = NeurogenesisSelfImprove(seed=SEED, device="cpu", online_readout=readout)
    eng._signed = signed
    stream = SyntheticPerceptStream(seed=SEED)
    for _ in range(ticks):
        eng.observe(*stream.next())
        eng.tick()
    assert eng._model is not None, "the engine grew nothing"
    return eng, stream


def _on_side(eng):
    signs = [p[2] for p in eng._placement]
    ng_snn.check_signed_rows(eng._model.beta, signs)
    return signs


def test_rd4_one_wrong_side_output_is_refused():
    beta = torch.tensor([[0.2, 0.0], [-0.1, -0.3]])
    ng_snn.check_signed_rows(beta, [1, -1])
    beta[1, 0] = 1e-6
    with pytest.raises(ValueError, match="violates Dale sign"):
        ng_snn.check_signed_rows(beta, [1, -1])
    beta[1, 0] = float("nan")
    with pytest.raises(ValueError, match="not finite"):
        ng_snn.check_signed_rows(beta, [1, -1])


def test_the_bounded_solve_keeps_each_row_on_its_side_and_is_the_closed_form_without_signs():
    g = torch.Generator().manual_seed(0)
    S = torch.rand(40, 5, generator=g)
    Y = torch.zeros(40, 3)
    Y[torch.arange(40), torch.randint(0, 3, (40,), generator=g)] = 1.0
    m = ng_snn.NGSNN(seed=0, device="cpu")
    free = m._solve_beta(S, Y)
    assert torch.allclose(m._solve_beta(S, Y, signs=[0] * 5), free)
    signs = [1, -1, 1, -1, 0]
    beta = m._solve_beta(S, Y, signs=signs)
    ng_snn.check_signed_rows(beta, signs)
    assert bool((beta[4] < 0).any()) or bool((beta[4] > 0).any())  # the free row is not clipped


def test_a_row_whose_sign_opposes_its_best_weights_is_clipped_to_zero_and_reported():
    """Reviewers A+B on 0a121553: a sign drawn without regard to the unit's job can zero its row;
    sign_resolve reports how many rows are all-zero (here every row: all-I readout of a non-negative
    one-hot target on non-negative rates)."""
    eng, _ = _driven()
    m = eng._model
    L = int(m.W.shape[0])
    x = torch.tensor(eng._buf_x, dtype=torch.float32)
    y = torch.tensor(eng._buf_y, dtype=torch.long)
    assert m.sign_resolve(x, y, [-1] * L) == L
    assert float(m.beta.abs().sum()) == 0.0


def test_every_adopted_row_and_every_online_deposit_stays_on_its_side():
    eng, stream = _driven(readout=OnlineReadout("delta"))
    assert eng.online_readout.steps > 0
    signs = _on_side(eng)
    assert set(signs) <= {1, -1} and eng._model.signs == signs
    assert all("zero_rows" in r and "sign_solve_s" in r for r in eng.refit_records)
    for _ in range(50):  # online steps between refits are deposits too
        eng.observe(*stream.next())
        eng.tick()
        _on_side(eng)


def test_the_unconstrained_twin_is_unsigned():
    eng, _ = _driven(signed=False)
    assert eng._model.signs is None


def _members(blob, **edits):
    with np.load(io.BytesIO(blob), allow_pickle=False) as z:
        d = {k: z[k] for k in z.files}
    for k, v in edits.items():
        if v is None:
            d.pop(k, None)
        else:
            d[k] = v(d) if callable(v) else v
    out = io.BytesIO()
    np.savez(out, **d)
    return out.getvalue()


def _restored(blob):
    eng = NeurogenesisSelfImprove(seed=SEED, device="cpu")
    ok = eng.restore_growth_state(blob)
    return eng, ok


def test_a_t4_blob_restores_signed_and_a_broken_or_unmarked_one_is_refused():
    src, _ = _driven()
    blob = src.growth_state_bytes()
    eng, ok = _restored(blob)
    assert ok and eng.growth_refused is None
    _on_side(eng)
    signs = [p[2] for p in src._placement]
    j = signs.index(-1) if -1 in signs else signs.index(1)

    def flip(d):
        beta = d["beta"].copy()
        beta[j, 0] = 0.5 if signs[j] < 0 else -0.5
        return beta

    for bad in (_members(blob, beta=flip), _members(blob, beta_signed=None)):
        eng, ok = _restored(bad)
        assert not ok or eng.growth_refused is not None, "a broken T4 blob was installed"


def test_a_pre_t4_blob_is_projected_once_to_its_signs():
    src, _ = _driven(signed=False)  # an unconstrained readout, as every blob before T4
    blob = _members(src.growth_state_bytes(), blob_format=None, beta_signed=None)
    eng, ok = _restored(blob)
    assert ok and eng.growth_refused is None
    _on_side(eng)
