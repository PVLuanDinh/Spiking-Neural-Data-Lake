"""CI0 commit 0 (PREREG-CI0 v3 s6, BUILD-PLAN s0/s8): ONE `grower_kwargs` dict, Brain -> grower.

R-P3: an unknown key is refused at Brain construction (before `_make_neuro`, whose
`except Exception: return None` would otherwise swallow it: a brain with no grower).
R-P4: `l_max = L` reaches the engine and stops growth at L while the batch beta solve still runs.
R-0 (for this argument): no `grower_kwargs` builds the engine exactly as before (no `l_max`).
"""

import os
import random

import pytest

from snn_data_lake.engine.brain import make_brain
from snn_data_lake.growth.neurogenesis_engine import NeurogenesisSelfImprove


@pytest.fixture
def lake_home(tmp_path, monkeypatch):
    monkeypatch.setenv("NORD_HOME", str(tmp_path))  # never touch the live lake
    for var in ("SNN_EPROP_CKPT", "SNN_PERCEPTION_PACK", "SNN_EPROP_AUDIO_CKPT", "SNN_SHD_PACK"):
        monkeypatch.setenv(var, os.path.join(str(tmp_path), "absent"))
    return tmp_path


def test_unknown_grower_kwarg_is_refused(lake_home):
    with pytest.raises(ValueError, match="grower_kwargs"):
        make_brain(seed=750_000, device="cpu", grower_kwargs={"bogus": 1})


def test_l_max_reaches_the_engine_and_default_is_unchanged(lake_home):
    b = make_brain(seed=750_001, device="cpu", grower_kwargs={"l_max": 3})
    assert b.neuro is not None and b.neuro._l_max == 3
    d = make_brain(seed=750_002, device="cpu")
    assert d.neuro is not None and d.neuro._l_max is None  # R-0: the parent's default


def test_l_max_caps_growth_and_batch_beta_still_solves():
    eng = NeurogenesisSelfImprove(refit_every=10, l_max=3, seed=750_003, device="cpu")
    rng = random.Random(750_003)
    for _ in range(200):
        cat = rng.randrange(4)
        eng.observe([float(cat == k) + 0.1 * rng.random() for k in range(4)], cat)
    for _ in range(10):  # refit_every=10: the 10th sleep tick refits
        eng.tick()
    assert eng.grown_units > 0  # the refit ran
    assert eng.grown_units <= 3
    assert eng._batch_beta is not None
