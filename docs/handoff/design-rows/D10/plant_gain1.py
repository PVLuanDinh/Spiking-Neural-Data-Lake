"""D10 gain=1 plant (PREREG R3 / A2.T condition 3; enforcer #8683 (a)): a pytest plugin, loaded with
`-p plant_gain1`, that forces the apical gain to 1 (A computed, never applied) for every test.
Lives OUTSIDE both repos; never imported by src."""

import pytest


@pytest.fixture(autouse=True)
def _d10_gain1_plant(monkeypatch):
    from snn_data_lake.growth import grown_code as gc

    monkeypatch.setattr(gc, "_apical_gain", lambda apical, theta: 1.0)
