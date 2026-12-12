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


def _spied(monkeypatch, signed):
    """Drive the engine (online readout on, so its deposit path runs too) and count every T4 entry
    point: the bounded solve, the adoption deposit, the projection, and any prune handed signs."""
    from snn_data_lake.growth import candidate_lifecycle as LC
    from snn_data_lake.readout.online_readout import OnlineReadout

    calls = {"bounded": 0, "sign_resolve": 0, "project": 0, "prune_signed": 0}

    def spy(name, real):
        def wrapped(*a, **k):
            calls[name] += 1
            return real(*a, **k)

        return wrapped

    monkeypatch.setattr(ng_snn, "_bounded_solve", spy("bounded", ng_snn._bounded_solve))
    monkeypatch.setattr(ng_snn, "project_to_signs", spy("project", ng_snn.project_to_signs))
    monkeypatch.setattr(
        ng_snn.NGSNN, "sign_resolve", spy("sign_resolve", ng_snn.NGSNN.sign_resolve)
    )
    real_prune = LC.heldout_prune

    def prune(*a, signs=None, **k):
        calls["prune_signed"] += signs is not None
        return real_prune(*a, signs=signs, **k)

    monkeypatch.setattr(LC, "heldout_prune", prune)
    eng = NE.NeurogenesisSelfImprove(seed=SEED, device="cpu", online_readout=OnlineReadout("delta"))
    if signed:
        eng._signed = True
    stream = NE.SyntheticPerceptStream(seed=SEED)
    for _ in range(400):
        eng.observe(*stream.next())
        eng.tick()
    return eng, calls


def test_flag_off_reaches_no_t4_entry_point(monkeypatch):
    """PARENT CHECK (A+B 2026-12-12 05:19Z), as a red: the off switch is COMPLETE. Measured: at
    10bd17fc0 with `_signed` False all 14 percept pins equal 10bd17fc0^ byte for byte; walking the
    29 later commits on the percept path with the flag off, the pins move at ONE commit only,
    bf9ca4581 (the G3 tie-order fix, 2026-12-06), on all 14 cases; e50b20b9f (decide's all-tie
    fix) moves none of them with the flag off (an unsigned readout has no all-zero rows here).
    This red pins the mechanism: with the flag off no T4 entry point runs, and with it on (the
    control) each does."""
    eng, calls = _spied(monkeypatch, signed=False)
    assert eng._model.signs is None
    assert calls == {"bounded": 0, "sign_resolve": 0, "project": 0, "prune_signed": 0}, calls


def test_flag_on_reaches_every_t4_entry_point(monkeypatch):
    eng, calls = _spied(monkeypatch, signed=True)
    assert eng._model.signs is not None
    assert all(v > 0 for v in calls.values()), calls
