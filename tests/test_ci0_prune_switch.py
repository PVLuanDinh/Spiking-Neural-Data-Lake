"""CI0 commit 3a (PREREG-CI0 v3 s6 (1); BUILD-PLAN s8 P4(c), ROW-PROPOSAL s4 R-8): the prune switch.

R-8a: with `prune=False` no refit drops a unit (the planted control, the default `prune=True`, drops
units on the same stream: that is the switch's charge).
R-8b: `prune=True` (the default) is today's engine: same trajectory and growth blob as no argument.
AMENDMENT-CI0v3-CI1v6-1210 A2: on this UNSCOPED engine "prune off" is the declared control_no_prune
mode (E_DEFAULT's keys); the planted control is unchanged. A bare prune=False is refused (R-P8b).
"""

import random

import pytest

from snn_data_lake.engine.brain import make_brain
from snn_data_lake.growth.neurogenesis_engine import NeurogenesisSelfImprove
from snn_data_lake.instruments.ci1_arms import ControlNoPrune

SEED = 750_010  # a stream on which the default prune drops units (found by search, disclosed)


def _run(**kw):
    eng = NeurogenesisSelfImprove(refit_every=5, seed=SEED, device="cpu", **kw)
    rng = random.Random(SEED)
    pruned, units = 0, []
    for _ in range(6):
        for _ in range(60):
            c = rng.randrange(4)
            eng.observe([float(c == k) + 0.5 * rng.random() for k in range(6)], c)
        for _ in range(5):
            eng.tick()
        pruned += eng._pruned or 0
        units.append(eng.grown_units)
    return eng, pruned, units


def test_prune_off_drops_no_unit_and_the_default_does():
    _, pruned_on, _ = _run()
    assert pruned_on > 0  # the control: the switch has something to switch
    eng, pruned_off, units = _run(prune=ControlNoPrune("E_DEFAULT"))
    assert pruned_off == 0
    assert units == sorted(units)  # never shrinks across refits
    assert len(eng.placement) == eng.grown_units


def test_prune_true_is_the_default_engine():
    a, _, ua = _run()
    b, _, ub = _run(prune=True)
    assert ua == ub and a.trajectory == b.trajectory
    assert a.growth_state_bytes() == b.growth_state_bytes()


def test_prune_key_reaches_the_engine(tmp_path, monkeypatch):
    monkeypatch.setenv("NORD_HOME", str(tmp_path))
    b = make_brain(seed=750_011, device="cpu", grower_kwargs={"prune": ControlNoPrune("E_DEFAULT")})
    assert b.neuro is not None and b.neuro._prune is False
    with pytest.raises(ValueError, match="grower_kwargs"):
        make_brain(seed=750_012, device="cpu", grower_kwargs={"prune": "no"})
