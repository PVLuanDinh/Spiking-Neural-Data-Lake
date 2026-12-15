"""CI1 PREREG v6 (frozen sha256 1ee6d48e...d408) s3.8: the runtime store-audit census on a ticking
CI1 brain finds its known positives, lists no store without a row, and has no OWED row left (the
nine found rows carry the builder's proposed dispositions, acked in the CI1 A-section J1). Seed
741_001, synthetic frames."""

import os
import random

import numpy as np

from snn_data_lake.instruments import ci1_arms as ca
from snn_data_lake.instruments import ci1_store_audit as sa


def test_the_census_on_a_ticking_ci1_brain(tmp_path, monkeypatch):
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
            "E_SCOPED",
            1,
            input_map=pmap,
            percept_source=lambda: [float(rng.randint(0, 2)) for _ in range(700)],
        ),
    )
    try:
        b.break_chain()
        b.set_class_target(3)
        for _ in range(60):
            b.tick()
        g = np.random.default_rng(5)
        for _round in range(2):  # the gate is consulted from the SECOND fit on (a model exists)
            for i in range(40):
                b.neuro.observe(list(g.poisson(0.5, 700).astype(float)), 3 + i % 2)
            b.neuro._refit()
        out = sa.audit(b, after_refit=True)
        assert out["missing_positives"] == [], out
        assert out["unlisted"] == [], out
        assert out["owed"] == [], (
            out
        )  # the nine 2026-12-04 rows now carry proposed dispositions (A-section J1)
    finally:
        b.close()
