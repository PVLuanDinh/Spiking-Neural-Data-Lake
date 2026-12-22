"""CI-IN commit 6 (BUILD-PLAN v6q files 6, 7, 9; D-442; R-IN-L, R-IN-K3): class target + break.

On the CI1 brain the grower is the classifier: the harness sets the recording's class label, and
that label (not the learner's prototype id) is the grower's target. `Brain.break_chain` resets the
grower's chain at a recording start AND clears the label, so a stale label never reaches the next
recording (the planted red keeps it). Unset, the grower's target is the prototype id, as today.
"""

import os

import pytest

from snn_data_lake.engine.brain import make_brain


@pytest.fixture
def brain(tmp_path, monkeypatch):
    monkeypatch.setenv("NORD_HOME", str(tmp_path))
    for var in ("SNN_EPROP_CKPT", "SNN_PERCEPTION_PACK", "SNN_EPROP_AUDIO_CKPT", "SNN_SHD_PACK"):
        monkeypatch.setenv(var, os.path.join(str(tmp_path), "absent"))
    b = make_brain(seed=0, device="cpu")
    if b.neuro is None:
        pytest.skip("no neurogenesis tier in this environment")
    seen = []
    orig = b.grower.observe
    b.grower.observe = lambda f, c: (seen.append(c), orig(f, c))[1]
    b._seen_targets = seen
    return b


def _wake_ticks(b, n=3):
    for _ in range(n):
        b.clock.phase = 0.25
        b.tick()


def test_default_target_is_the_prototype_id(brain):
    _wake_ticks(brain)
    assert brain._seen_targets and all(t < 1000 for t in brain._seen_targets)


def test_a_set_class_target_reaches_the_grower(brain):
    brain.set_class_target(1007)
    _wake_ticks(brain)
    assert brain._seen_targets and set(brain._seen_targets) == {1007}


def test_break_chain_clears_the_label_and_the_grower_chain(brain):
    brain.set_class_target(1007)
    _wake_ticks(brain)
    brain.break_chain()
    assert brain.neuro._prev is None
    n = len(brain._seen_targets)
    _wake_ticks(brain)
    assert 1007 not in brain._seen_targets[n:], "a stale label reached the next recording"


def test_a_negative_label_is_refused(brain):
    with pytest.raises(ValueError):
        brain.set_class_target(-1)
