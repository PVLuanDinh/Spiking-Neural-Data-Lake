"""CI-IN commit 4 (BUILD-PLAN v7 sec. 1 item 4, R-IN-1): Brain/LiveBrain pass-through + input map.

A CI1 brain built with a 700-wide percept source, a 700-wide learner, attention off and an
input map (the frozen e-prop encoder that replaced the fixed projection) drives its 64-input
reservoir every tick. Without the map the same frame is refused by the reservoir's width check
(the planted red). The default brain builds none of this.
"""

import os
import random

import numpy as np
import pytest

from snn_data_lake.engine.brain import make_brain
from snn_data_lake.sensorimotor.eprop_shd import EncoderInput, EpropAudioEncoder, EpropAudioNet


class _Source:
    def __init__(self, seed=0):
        self.rng = random.Random(seed)

    def __call__(self):
        return [self.rng.random() for _ in range(700)]


@pytest.fixture
def lake_home(tmp_path, monkeypatch):
    monkeypatch.setenv("NORD_HOME", str(tmp_path))  # never touch the live lake
    for var in ("SNN_EPROP_CKPT", "SNN_PERCEPTION_PACK", "SNN_EPROP_AUDIO_CKPT", "SNN_SHD_PACK"):
        monkeypatch.setenv(var, os.path.join(str(tmp_path), "absent"))  # PREREG r3.1 sec. 11
    return tmp_path


def _ci1_brain(mapped):
    enc = EpropAudioEncoder(EpropAudioNet(channels=700, num_classes=2, hidden=64, seed=11))
    proj = EncoderInput(enc, np.zeros(700), np.ones(700), 0.5) if mapped else None
    return make_brain(
        seed=0,
        device="cpu",
        percept_source=_Source(),
        learner_dim=700,
        attention=False,
        input_map=proj,
    )


def _ticks(brain, n=12):  # the brain starts late in a night phase; 12 ticks reach wake
    for _ in range(n):
        brain.tick()
    return brain.state()


def test_the_input_map_drives_the_reservoir_every_tick(lake_home):
    st = _ticks(_ci1_brain(mapped=True))
    assert st["reservoir_refusals"] == 0 and st["reservoir_width_refusals"] == 0
    assert st["reservoir_ticks"] >= 5


def test_without_the_input_map_the_frame_is_refused_by_width(lake_home):
    st = _ticks(_ci1_brain(mapped=False))
    assert st["reservoir_width_refusals"] >= 5
    assert st["reservoir_ticks"] == 0
