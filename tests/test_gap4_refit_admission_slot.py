"""GAP4 step 2: the admission slot in `NeurogenesisSelfImprove._refit`.

The slot is `engine.admission(stage, n_added) -> bool`, None by default. Each test is a red the
slot can fail. The control is the same engine with no slot (and tests/test_grower.py's byte-identity
tests, which never set one). CPU, 1 thread, seeds in the 9000 block, no home or lake touched.
"""

import pytest

torch = pytest.importorskip("torch")

from snn_data_lake.growth.neurogenesis_engine import (  # noqa: E402
    NeurogenesisSelfImprove,
    SyntheticPerceptStream,
    growth_fingerprint,
)

SEED = 9000
TICKS = 200  # a never-grown engine at seed 9000 grows by tick 200 (tests/test_candidate_lifecycle)


def _engine(slot=None):
    torch.set_num_threads(1)
    engine = NeurogenesisSelfImprove(seed=SEED, device="cpu")
    engine.admission = slot
    return engine


def _drive(engine, ticks=TICKS):
    return SyntheticPerceptStream(seed=SEED).drive(engine, ticks)


def _state(engine):
    return (
        growth_fingerprint(engine),
        list(engine.trajectory),
        list(engine.baselines),
        engine.placement,
    )


def test_refusing_slot_on_a_never_grown_engine_grows_nothing():
    asked = []

    def refuse(stage, n_added):
        asked.append((stage, n_added))
        return False

    engine = _drive(_engine(refuse))
    assert engine.grown_model is None
    assert engine.grown_units == 0
    assert asked and {stage for stage, _ in asked} == {"pre"}
    assert engine.placement == []
    assert engine.trajectory == []
    assert len(engine.baselines) == len(asked)  # the floors are still measured per refit


def test_post_fit_refusal_adopts_nothing_and_leaves_no_placement():
    asked = []

    def refuse_after_fit(stage, n_added):
        asked.append((stage, n_added))
        return stage == "pre"

    engine = _drive(_engine(refuse_after_fit))
    posts = [n_added for stage, n_added in asked if stage == "post"]
    assert posts and all(n_added > 0 for n_added in posts)  # the fit did add units to refuse
    assert engine.grown_model is None
    assert engine.grown_units == 0
    assert engine.placement == []
    assert engine.trajectory == []


def _substrate(engine):
    m = engine.grown_model
    raw = tuple(t.detach().cpu().numpy().tobytes() for t in (m.W, m.b, m.beta))
    return (id(m), raw, engine.grown_units, engine.placement)


def test_refusal_after_growth_keeps_the_model_and_keeps_measuring():
    box = {}

    def refuse_once_grown(stage, n_added):
        return box["engine"].grown_model is None

    engine = _engine(refuse_once_grown)
    box["engine"] = engine
    _drive(engine)
    assert engine.grown_model is not None
    # the SUBSTRATE is frozen (model object, W/b/beta bytes, units, placement). growth_fingerprint
    # also covers acc, which a refused refit legitimately re-measures on a fresh slice; it matched
    # before only by coincidence (one-grower record section 10 moved the candidate stream)
    frozen = _substrate(engine)
    rows = len(engine.trajectory)
    _drive(engine, 100)
    assert _substrate(engine) == frozen
    assert len(engine.trajectory) > rows  # a refused refit still appends its measurement row


def test_post_fit_refusal_after_growth_restores_the_placement_and_keeps_the_model():
    box = {}

    def refuse_post_once_grown(stage, n_added):
        return stage == "pre" or box["engine"].grown_model is None

    engine = _engine(refuse_post_once_grown)
    box["engine"] = engine
    _drive(engine)
    assert engine.grown_model is not None
    # the SUBSTRATE is frozen (model object, W/b/beta bytes, units, placement). growth_fingerprint
    # also covers acc, which a refused refit legitimately re-measures on a fresh slice; it matched
    # before only by coincidence (one-grower record section 10 moved the candidate stream)
    frozen = _substrate(engine)
    pruned = getattr(engine, "_pruned", 0)
    rows = len(engine.trajectory)
    _drive(engine, 100)
    assert _substrate(engine) == frozen
    assert getattr(engine, "_pruned", 0) == pruned  # the refused fit's prune count is not kept
    assert len(engine.trajectory) > rows


def test_admitting_slot_is_byte_identical_to_no_slot_and_reports_the_adopted_units():
    asked = []

    def admit(stage, n_added):
        asked.append((stage, n_added))
        return True

    control = _drive(_engine())
    slotted = _drive(_engine(admit))
    assert _state(slotted) == _state(control)
    assert asked[0] == ("pre", 0)
    first_post = next(n_added for stage, n_added in asked if stage == "post")
    assert first_post == slotted.trajectory[0][1]  # first fit: every survivor is new
