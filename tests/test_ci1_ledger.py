"""CI1 PREREG v6 (frozen sha256 1ee6d48e...d408) s3.3: the origin-tagged ledger on a real CI1
brain. Planted reds: R-L1 a past-class recording at input, R-L2 a past-class transition in the
buffer, R-L4 a replayed sample in a non-R arm; R's replay of a past class is exempt. Seed
741_001."""

import os
import random

import numpy as np

from snn_data_lake.instruments import ci1_arms as ca
from snn_data_lake.instruments.ci1_ledger import Ledger


def _brain(tmp_path, monkeypatch, arm, l_peak=None):
    from snn_data_lake.engine.brain import make_brain
    from snn_data_lake.sensorimotor.eprop_shd import EncoderInput

    monkeypatch.setenv("NORD_HOME", str(tmp_path))
    for var in ("SNN_EPROP_CKPT", "SNN_PERCEPTION_PACK", "SNN_EPROP_AUDIO_CKPT", "SNN_SHD_PACK"):
        monkeypatch.setenv(var, os.path.join(str(tmp_path), "absent"))
    P = np.random.default_rng(1).normal(0.0, 1.0 / 8.0, size=(64, 700))
    pmap = EncoderInput.projection(P, np.zeros(700), np.ones(700), 0.5)
    rng = random.Random(0)
    kw = ca.brain_kwargs(
        arm,
        2,
        input_map=pmap,
        l_peak=l_peak,
        percept_source=lambda: [rng.random() for _ in range(700)],
    )
    return make_brain(seed=741_001, **kw)


def _frames(seed, n=6):
    g = np.random.default_rng(seed)
    return [list(g.poisson(0.3, 700).astype(float)) for _ in range(n)]


def _recording(brain, label, seed, origin="live"):
    brain.break_chain()
    brain.set_class_target(label)
    if origin == "replay":
        brain.set_percept_origin("replay")
    for f in _frames(seed):
        brain.neuro.observe(f, label, origin)
    brain.set_percept_origin("live")


TASK2 = (5, 6)


def test_a_clean_task_has_no_violations(tmp_path, monkeypatch):
    b = _brain(tmp_path, monkeypatch, "E_SCOPED")
    try:
        led = Ledger(b, "E_SCOPED")
        _recording(b, 5, 1)
        _recording(b, 6, 2)
        b.neuro._refit()
        assert led.clean(TASK2), led.violations(TASK2)
    finally:
        b.close()


def test_red_l1_l2_a_past_class_recording_reds_input_refit_and_buffer(tmp_path, monkeypatch):
    b = _brain(tmp_path, monkeypatch, "E_SCOPED")
    try:
        led = Ledger(b, "E_SCOPED")
        _recording(b, 5, 1)
        _recording(b, 2, 3)  # class 2 belongs to an earlier task
        b.neuro._refit()
        v = led.violations(TASK2)
        assert v["input"] and v["refit"] and v["buffer"]
    finally:
        b.close()


def test_r_replay_of_a_past_class_is_exempt_and_a_non_r_replay_is_red(tmp_path, monkeypatch):
    r = _brain(tmp_path / "r", monkeypatch, "R", l_peak=8)
    try:
        led = Ledger(r, "R")
        _recording(r, 5, 1)
        _recording(r, 2, 3, origin="replay")
        assert led.clean(TASK2), led.violations(TASK2)
    finally:
        r.close()
    e = _brain(tmp_path / "e", monkeypatch, "E_SCOPED")
    try:
        led = Ledger(e, "E_SCOPED")
        _recording(e, 2, 3, origin="replay")  # R-L4: replay outside arm R
        assert not led.clean(TASK2)
    finally:
        e.close()
