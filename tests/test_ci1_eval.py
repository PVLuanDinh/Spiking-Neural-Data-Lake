"""CI1 PREREG v6 (frozen sha256 1ee6d48e...d408) s3.5 K2: the ONE eval path
(instruments/ci1_eval.py). Reds R-IN-K2: eval leaves the grower buffer, the lake percept-event
count and the live chain unchanged; the pool advances exactly one counted tick per eval bin; a
planted eval through observe changes the buffer (the leak the path exists to prevent). Seed
741_001, synthetic frames."""

import os
import random

import numpy as np
import pytest

from snn_data_lake.instruments import ci1_arms as ca
from snn_data_lake.instruments import ci1_eval as ce


@pytest.fixture
def brain(tmp_path, monkeypatch):
    from snn_data_lake.engine.brain import make_brain
    from snn_data_lake.sensorimotor.eprop_shd import EncoderInput

    monkeypatch.setenv("NORD_HOME", str(tmp_path))
    for var in ("SNN_EPROP_CKPT", "SNN_PERCEPTION_PACK", "SNN_EPROP_AUDIO_CKPT", "SNN_SHD_PACK"):
        monkeypatch.setenv(var, os.path.join(str(tmp_path), "absent"))
    P = np.random.default_rng(1).normal(0.0, 1.0 / 8.0, size=(64, 700))
    pmap = EncoderInput.projection(P, np.zeros(700), np.ones(700), 0.5)
    rng = random.Random(0)
    b = make_brain(
        seed=741_001,
        **ca.brain_kwargs(
            "E_SCOPED", 1, input_map=pmap, percept_source=lambda: [rng.random() for _ in range(700)]
        ),
    )
    yield b
    b.close()


def _frames(seed, n=10):
    g = np.random.default_rng(seed)
    return [list(g.poisson(0.3, 700).astype(float)) for _ in range(n)]


def _percept_events():
    from snn_data_lake.substrate import home

    return sum(1 for e in home.load_episodes(all_kinds=True) if e.get("kind") == "percept")


def _fit(brain):
    eng = brain.neuro
    for rec, label in ((1, 3), (2, 7), (3, 3), (4, 7)):
        brain.break_chain()
        brain.set_class_target(label)
        for f in _frames(rec):
            eng.observe(f, label)
    eng._refit()
    assert eng._model is not None and eng._model.W is not None


def test_eval_scores_without_touching_training_state(brain):
    _fit(brain)
    eng = brain.neuro
    before = (len(eng._buf_x), _percept_events(), eng._prev, brain.state()["reservoir_ticks"])
    s = ce.score_recording(brain, _frames(9))
    assert s is not None and s.ndim == 1
    after = (len(eng._buf_x), _percept_events(), eng._prev, brain.state()["reservoir_ticks"])
    assert after[:3] == before[:3], "eval must not buffer, journal or move the live chain"
    assert after[3] == before[3] + 10, "the pool takes exactly one counted tick per eval bin"
    assert ce.predict_recording(brain, _frames(9)) == int(np.argmax(s))


def test_planted_red_an_eval_through_observe_changes_the_buffer(brain):
    _fit(brain)
    eng = brain.neuro
    n = len(eng._buf_x)
    for f in _frames(9):
        eng.observe(f, 3)  # the leak the eval path exists to prevent
    assert len(eng._buf_x) > n


def test_accuracy_counts_a_none_prediction_as_a_miss(brain):
    out = ce.accuracy(brain, [0, 1], lambda r: _frames(r), {0: 3, 1: 7})
    assert out == {3: 0.0, 7: 0.0, "all": 0.0}  # no fitted model yet: every prediction is None


def test_scorer_red_a_narrow_beta_scores_all_20_classes_without_a_column_shift():
    """s7 SCORER RED: a width-5 beta over 20 classes gives a finite accuracy; classes >= 5 never
    predicted, and a class below 5 is predicted at its own column (no crash, no shift)."""
    import types

    import torch

    from snn_data_lake.instruments import ci1_eval

    beta = torch.zeros(1, 5)
    beta[0, 3] = 1.0  # column 3 always wins: class id 3, by id
    model = types.SimpleNamespace(
        W=torch.zeros(1, 2),
        b=torch.zeros(1),
        beta=beta,
        _rates=lambda x, W, b: torch.ones(x.shape[0], 1),
    )
    brain = types.SimpleNamespace(
        neuro=types.SimpleNamespace(_model=model), _drive_reservoir=lambda f: None
    )
    labels = list(range(20))
    acc = ci1_eval.accuracy(brain, labels, lambda r: [[0.0, 0.0]], labels)
    assert acc["all"] == 1 / 20 and acc[3] == 1.0
    assert all(acc[c] == 0.0 for c in range(20) if c != 3)


@pytest.mark.parametrize("plant", ["none", "reversed", "float16"])
def test_2_16_the_wake_grower_input_is_byte_equal_to_the_eval_input(brain, plant, monkeypatch):
    """2.16 real brain: stored percept == eval tensor. No concat on this route, so the order
    plant is a reversed frame; the dtype plant is float16."""
    import torch

    frame = _frames(9, 1)[0]
    brain.break_chain()
    brain.set_class_target(3)
    brain.neuro.observe(frame, 3)
    stored = brain.neuro._prev
    if plant == "none":
        assert ce.feature_equality(stored, frame)
        return
    real = ce.grower_input
    bad = {"reversed": lambda f: real(f[::-1]), "float16": lambda f: real(f).to(torch.float16)}[
        plant
    ]
    monkeypatch.setattr(ce, "grower_input", bad)
    with pytest.raises(ValueError, match="R-FEAT"):
        ce.feature_equality(stored, frame)
