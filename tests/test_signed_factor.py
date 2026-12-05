"""GAP5 V2 (decided 2026-12-05, reviewers C + D, option A): ONE named signed conversion.

DopamineModulator.signed_factor is the conversion every consumer of a signed reward factor
calls; BrainProducer.to_signed delegates to it; its baseline is the live nucleus's tonic, read
at call time, so a nucleus with a different tonic moves the zero (no literal baseline).
"""

from snn_data_lake.faculties.competence_executive import DopamineModulator
from snn_data_lake.faculties.dopamine_nuclei import DopamineNuclei
from snn_data_lake.instruments.g5_readout_cells import BrainProducer


def test_zero_at_tonic_and_bounded():
    m = DopamineModulator(seed=0)
    assert m.signed_factor(m.tonic_lr) == 0.0
    assert m.signed_factor(m.LR_MAX) == 1.0 and m.signed_factor(m.LR_MIN) == -1.0
    assert m.lr_of_level(m._nuc.tonic_baseline) == m.tonic_lr


def test_brain_producer_delegates_to_the_one_conversion():
    m = DopamineModulator(seed=0)
    for lr in (m.LR_MIN, 0.7, m.tonic_lr, 1.3, m.LR_MAX):
        assert BrainProducer.to_signed(m, lr) == m.signed_factor(lr)


def test_baseline_follows_the_live_nucleus():
    nuc = DopamineNuclei(seed=0)
    m = DopamineModulator(seed=0, nucleus=nuc)
    lr = m.lr_of_level(0.35)
    before = m.signed_factor(lr)
    nuc.tonic_baseline = 0.35
    assert before != 0.0 and m.signed_factor(lr) == 0.0
