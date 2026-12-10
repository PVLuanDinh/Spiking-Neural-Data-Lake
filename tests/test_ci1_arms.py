"""CI1 PREREG v6 (frozen sha256 1ee6d48e...d408): the arm table (instruments/ci1_arms.py)
builds real CI1 brains that differ only in CI0's grower_kwargs. Synthetic frames; seed 741_001
(calibration block, no data read)."""

import os
import random

import numpy as np
import pytest

from snn_data_lake.instruments import ci1_arms as ca


@pytest.fixture
def lake_home(tmp_path, monkeypatch):
    monkeypatch.setenv("NORD_HOME", str(tmp_path))
    for var in ("SNN_EPROP_CKPT", "SNN_PERCEPTION_PACK", "SNN_EPROP_AUDIO_CKPT", "SNN_SHD_PACK"):
        monkeypatch.setenv(var, os.path.join(str(tmp_path), "absent"))
    return tmp_path


def _map():
    from snn_data_lake.sensorimotor.eprop_shd import EncoderInput

    P = np.random.default_rng(1).normal(0.0, 1.0 / 8.0, size=(64, 700))
    return EncoderInput.projection(P, np.zeros(700), np.ones(700), 0.5)


def _source():
    rng = random.Random(0)
    return lambda: [float(rng.randint(0, 3)) for _ in range(700)]  # raw spike counts, > 1 allowed


def test_the_table_matches_the_frozen_arms():
    # the FROZEN table (v6 text); grower_kwargs declares the unscoped arms' control_no_prune mode on
    # top of it (AMENDMENT-CI0v3-CI1v6-1210 A1; tests/test_amendment_control_no_prune_1210.py)
    assert ca.frozen_kwargs("E_REFIT", 2) == {
        "task_scope": 2,
        "scoped_refit": False,
        "prune": False,
    }
    assert ca.frozen_kwargs("R", 4, 33) == {
        "task_scope": 4,
        "scoped_refit": False,
        "prune": False,
        "presize": 33,
        "l_max": 33,
    }
    assert ca.frozen_kwargs("E_DEFAULT", 9) == {"prune": False}
    assert ca.grower_kwargs("E_DEFAULT", 9)["prune"].mode == "control_no_prune"
    assert ca.grower_kwargs("E_SCOPED", 9)["prune"] is False
    with pytest.raises(ValueError, match="REFUSED"):
        ca.grower_kwargs("P_SCOPED", 1)


@pytest.mark.parametrize("arm, l_peak", [("E_SCOPED", None), ("P_NAIVE", 12)])
def test_each_arm_builds_a_ci1_brain_that_ticks_on_raw_counts(lake_home, arm, l_peak):
    from snn_data_lake.engine.brain import make_brain

    b = make_brain(
        seed=741_001,
        **ca.brain_kwargs(arm, 1, input_map=_map(), percept_source=_source(), l_peak=l_peak),
    )
    try:
        b.break_chain()
        b.set_class_target(19)  # after break_chain: break_chain clears the target
        for _ in range(12):
            b.tick()
        st = b.state()
        assert st["reservoir_refusals"] == 0 and b._class_vocab == 20
        got = {k: (False if k == "prune" else v) for k, v in b._grower_kwargs.items()}
        assert got == ca.frozen_kwargs(arm, 1, l_peak)
        from snn_data_lake.growth.grower import _control_sealed  # the brain built the engine sealed

        assert _control_sealed(b.neuro) is (arm in ca.CONTROL_NO_PRUNE_ARMS)
    finally:
        b.close()
