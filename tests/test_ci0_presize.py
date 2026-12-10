"""CI0 commit 1b (PREREG-CI0 v3 s6 (2), BUILD-PLAN s7b/s8/s11.6): presize at the first refit.

R-P1: `presize = l_max = L` gives EXACTLY L units at the first refit, all seeded (0 grown).
R-P2/R-P7: `presize = 0` is today's engine byte-identically (trajectory, growth blob).
R-P6: the first-refit report counts live units beside L; a planted all-dead draw reports live 0.
P4(a): a buffer with fewer training rows than L waits (no fit): no underdetermined head.
"""

import random

import pytest
import torch

from snn_data_lake.engine.brain import make_brain
from snn_data_lake.growth.neurogenesis_engine import NeurogenesisSelfImprove
from snn_data_lake.instruments.ci1_arms import ControlNoPrune

# AMENDMENT-CI0v3-CI1v6-1210 A2: a presized UNSCOPED engine is a CI1 control (P_DEFAULT's keys), so
# it runs under the declared control_no_prune mode; a bare prune=False is refused (R-P8b).
NO_PRUNE = ControlNoPrune("P_DEFAULT")

SEED = 750_020
L = 6


def _feed(eng, n, seed=SEED):
    rng = random.Random(seed)
    for _ in range(n):
        c = rng.randrange(4)
        eng.observe([float(c == k) + 0.5 * rng.random() for k in range(6)], c)


def _refit_once(eng):
    for _ in range(eng.refit_every):
        eng.tick()


def test_presize_gives_exactly_L_seeded_units():
    eng = NeurogenesisSelfImprove(
        refit_every=5, seed=SEED, device="cpu", presize=L, l_max=L, prune=NO_PRUNE
    )
    _feed(eng, 120)
    _refit_once(eng)
    assert eng.grown_units == L
    assert eng.grown_model.n_seeded == L  # all L came from the presize draw, none from growth
    rep = eng.presize_report
    assert rep["L"] == L and 0 <= rep["live"] <= L and rep["live"] + rep["dead"] == L
    assert len(eng.placement) == L


def test_presize_zero_is_the_default_engine():
    a = NeurogenesisSelfImprove(refit_every=5, seed=SEED, device="cpu")
    b = NeurogenesisSelfImprove(refit_every=5, seed=SEED, device="cpu", presize=0)
    for e in (a, b):
        _feed(e, 120)
        _refit_once(e)
        _feed(e, 60, seed=SEED + 1)
        _refit_once(e)
    assert a.trajectory == b.trajectory
    assert a.growth_state_bytes() == b.growth_state_bytes()
    assert b.presize_report is None


def test_planted_dead_draw_is_reported(monkeypatch):
    eng = NeurogenesisSelfImprove(
        refit_every=5, seed=SEED, device="cpu", presize=L, l_max=L, prune=NO_PRUNE
    )

    def dead(model, d):  # every unit silent: zero input weights, a bias far below threshold
        return torch.zeros(L, d), torch.full((L,), -100.0)

    monkeypatch.setattr(eng, "_presize_draw", dead)
    _feed(eng, 120)
    _refit_once(eng)
    assert eng.presize_report["live"] == 0 and eng.presize_report["dead"] == L


def test_presize_waits_for_enough_rows():
    eng = NeurogenesisSelfImprove(
        refit_every=5, seed=SEED, device="cpu", presize=200, l_max=200, prune=NO_PRUNE
    )
    _feed(eng, 60)
    _refit_once(eng)
    assert eng.grown_units == 0 and eng.presize_waits == 1


def test_presize_key_reaches_the_engine(tmp_path, monkeypatch):
    monkeypatch.setenv("NORD_HOME", str(tmp_path))
    b = make_brain(
        seed=750_021, device="cpu", grower_kwargs={"presize": 4, "l_max": 4, "prune": NO_PRUNE}
    )
    assert b.neuro._presize == 4
    with pytest.raises(ValueError):
        NeurogenesisSelfImprove(presize=-1)
