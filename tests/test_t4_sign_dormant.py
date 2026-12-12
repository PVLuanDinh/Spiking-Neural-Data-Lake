"""FINDING T4-ORACLE (reviewers A+B, 2026-12-12, relayed by the coordinator 04:27Z): one-grower T4's
signed readout (10bd17fc0: each percept unit's Dale sign from its placement draw binds the readout)
goes DORMANT BY DEFAULT for landing. Win32 at the landing fix 096afc3e4: CAP1 DEAD on 3 of 8 seeds
(2, 5, 6) vs 0 of 8 on main; mean CAP1 0.593 vs main 0.650; oracle mean -0.043 vs main -0.018.
Cause (UNVERIFIED): lone I-signed units. Switching it on is a dated step after the owed design row
(b) (sign by function, or Dale at the population level) passes. `decide`'s all-tie fix (a) stays.

Reds: the default is OFF and reproduces the pre-T4 readout layout (no signs on the model, the beta
is the unconstrained solve); ON reproduces the T4 draw (signs = placement signs, every row on its
Dale side); a mutant that defaults the flag ON fails the default red."""

import pytest

torch = pytest.importorskip("torch")

from snn_data_lake.growth import neurogenesis_engine as NE  # noqa: E402
from snn_data_lake.growth import ng_snn  # noqa: E402

SEED = 4100


def _driven(signed=None, ticks=400):
    eng = NE.NeurogenesisSelfImprove(seed=SEED, device="cpu")
    if signed is not None:
        eng._signed = signed
    stream = NE.SyntheticPerceptStream(seed=SEED)
    for _ in range(ticks):
        eng.observe(*stream.next())
        eng.tick()
    assert eng._model is not None and eng._placement
    return eng


def test_the_t4_sign_draw_is_off_by_default():
    assert NE.T4_SIGN_LIVE is False
    assert NE.NeurogenesisSelfImprove(seed=SEED, device="cpu")._signed is False


def test_flag_off_reproduces_the_pre_t4_layout():
    eng = _driven()
    assert eng._model.signs is None, "no Dale sign reaches the readout with the flag off"
    twin = _driven(signed=False)
    assert torch.equal(eng._model.beta, twin._model.beta)
    signs = [int(p[2]) for p in eng._placement]
    assert -1 in signs, "the fixture must draw an I sign, or the layout check is vacuous"
    off_side = any(
        (s > 0 and bool((r < 0).any())) or (s < 0 and bool((r > 0).any()))
        for s, r in zip(signs, eng._model.beta, strict=False)
    )
    assert off_side, "the unconstrained solve puts some row off its placement side"


def test_flag_on_reproduces_the_t4_draw():
    eng = _driven(signed=True)
    signs = [int(p[2]) for p in eng._placement]
    assert eng._model.signs == signs
    ng_snn.check_signed_rows(eng._model.beta, signs)


def test_a_mutant_that_defaults_the_flag_on_fails_the_default_red(monkeypatch):
    monkeypatch.setattr(NE, "T4_SIGN_LIVE", True)
    eng = NE.NeurogenesisSelfImprove(seed=SEED, device="cpu")
    assert eng._signed is True, "the engine must read the flag at construction"
    with pytest.raises(AssertionError):
        test_the_t4_sign_draw_is_off_by_default()
