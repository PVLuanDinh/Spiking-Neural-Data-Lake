"""Reviewer C, PR 179: checks in the new record loads that no test reaches yet."""

import math

import pytest

from snn_data_lake.faculties.fear_conditioning import Amygdala
from snn_data_lake.faculties.learned_evc import LearnedEVC
from snn_data_lake.faculties.percept_surprise import PerceptSurprise
from snn_data_lake.plasticity.valence_stdp import ValenceLearner
from snn_data_lake.readout.laminar_local_readout import LaminarLocalReadout


def _readout(seed=0):
    return LaminarLocalReadout(12, n_classes=3, n4=16, n23=8, seed=seed)


def test_a_readout_record_of_another_seed_is_refused():
    assert _readout().load_state_dict(_readout().state_dict())
    assert not _readout(1).load_state_dict(_readout().state_dict())


@pytest.mark.parametrize(
    "make, key, bad",
    [
        (_readout, "energy_base", 0.0),
        (lambda: PerceptSurprise(8, k=3, seed=0), "var", -1.0),
        (lambda: Amygdala(seed=0), "elapsed", -1.0),
        (lambda: LearnedEVC(seed=0), "value", 1e9),
        (lambda: ValenceLearner(n=2), "w", [0.0, math.inf]),
    ],
)
def test_an_out_of_range_value_is_refused(make, key, bad):
    rec = make().state_dict()
    assert make().load_state_dict(rec)
    assert not make().load_state_dict({**rec, key: bad})
