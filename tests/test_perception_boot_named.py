"""Owed-list item 17 (reviewer A): the brain names its perception tier and asset shas at boot, and a
boot that EXPECTED real-frame assets but did not get them is named loudly, never silent.

Before this, `Brain.__init__` resolved the four perception assets with `_model_asset` and fell
to the synthetic "stdlib" tier on any miss or load failure with no trace beyond `perception_tier`;
the seed-15000 machine/cloud byte diff (PR 59 trace, 2026-12-07) was two tiers nothing named. The
record's shape and asset rule are the R2 instrument's (PR 55, replay_hydration.py blob 7b8f5def
`_perception`): tier, real, audio, the content sha256 of each asset `_model_asset` resolves (None:
absent), asset_rule "model_asset".

"Expected" (each named in `missing`):
  * configured -- an SNN_* override set NON-EMPTY to a path that is not a file (an empty override
    stays the deliberate "no asset", as test_perception_assets_root pins);
  * failed     -- a checkpoint file is there but its encoder did not load;
  * home       -- the home holds prototypes learned from real vision/audio percepts, but this boot
    has no real percepts of that kind (a home that perceived real frames before expects them again).

Hermetic: every asset is a tmp file or an absent path, so this runs the same on CI and in the cloud.
"""

import hashlib

import pytest

_ASSET_VARS = ("SNN_EPROP_CKPT", "SNN_PERCEPTION_PACK", "SNN_EPROP_AUDIO_CKPT", "SNN_SHD_PACK")


@pytest.fixture
def no_assets(tmp_path, monkeypatch):
    """Every asset var points at an absent default-like path, so no real asset is found and nothing
    counts as configured (absent vars resolve to this checkout's models/, which may hold packs)."""
    for var in _ASSET_VARS:
        monkeypatch.setenv(var, "")
    return tmp_path


def _boot(**kw):
    from snn_data_lake.engine.brain import make_brain

    b = make_brain(seed=0, **kw)
    try:
        return b._perception_boot
    finally:
        b.close()


def test_the_record_names_tier_and_asset_shas(no_assets, monkeypatch):
    """THE RED for (1): the tier and every asset's content sha256 are kept on the brain, in the R2
    instrument's shape. The pack is a real file, so a sha (not None) must be its content hash."""
    pack = no_assets / "pack.npz"
    pack.write_bytes(b"not-a-real-pack")
    monkeypatch.setenv("SNN_SHD_PACK", str(pack))
    rec = _boot(persist=False)
    assert rec["tier"] == "stdlib"
    assert rec["real"] is False and rec["audio"] is False
    assert rec["asset_rule"] == "model_asset"
    assert set(rec["assets"]) == set(_ASSET_VARS)
    assert rec["assets"]["SNN_SHD_PACK"] == hashlib.sha256(b"not-a-real-pack").hexdigest()
    assert rec["assets"]["SNN_EPROP_CKPT"] is None
    assert rec["missing"] == []  # the pack is unused without its encoder: not an expectation


def test_an_empty_override_is_not_an_expectation(no_assets, capfd):
    """CONTROL: all-empty overrides (the deliberate no-asset brain, CI's shape) boot stdlib with
    nothing missing and no loud line."""
    rec = _boot(persist=False)
    assert rec["tier"] == "stdlib" and rec["missing"] == []
    assert "PERCEPTION" not in capfd.readouterr().err


def test_a_configured_absent_checkpoint_is_named_loudly(no_assets, monkeypatch, capfd):
    """THE RED for (2), configured: an override naming a file that is not there boots degraded and
    says so on stderr, naming the variable."""
    monkeypatch.setenv("SNN_EPROP_CKPT", str(no_assets / "absent.pt"))
    rec = _boot(persist=False)
    assert rec["tier"] == "stdlib"
    assert [m["asset"] for m in rec["missing"]] == ["SNN_EPROP_CKPT"]
    assert rec["missing"][0]["why"] == "configured"
    err = capfd.readouterr().err
    assert "PERCEPTION DEGRADED" in err and "SNN_EPROP_CKPT" in err


def test_a_checkpoint_that_fails_to_load_is_named(no_assets, monkeypatch, capfd):
    """THE RED for (2), failed: a checkpoint file that is there but does not load used to land in
    the vision handler's blanket except with no trace."""
    bad = no_assets / "bad.pt"
    bad.write_bytes(b"garbage, not a checkpoint")
    monkeypatch.setenv("SNN_EPROP_CKPT", str(bad))
    rec = _boot(persist=False)
    assert rec["tier"] == "stdlib"
    assert rec["assets"]["SNN_EPROP_CKPT"] == hashlib.sha256(bad.read_bytes()).hexdigest()
    assert [(m["asset"], m["why"]) for m in rec["missing"]] == [("SNN_EPROP_CKPT", "failed")]
    assert "PERCEPTION DEGRADED" in capfd.readouterr().err


def test_a_home_that_perceived_real_frames_expects_them(no_assets, capfd):
    """THE RED for (2), home: the home holds a vision prototype record learned from real percepts,
    this boot has no vision encoder -> named, and the record survives (degraded, not dropped)."""
    from snn_data_lake.engine.brain import PROTOTYPES_STATE
    from snn_data_lake.growth.growing_learner import GrowingLearner
    from snn_data_lake.substrate.home import save_state

    vis = GrowingLearner(vigilance=0.86, dim=8)
    vis.observe([0.5] * 8)  # one real-percept prototype, as _consume_perception grows
    assert vis.n_units == 1
    save_state(PROTOTYPES_STATE, {"vis": vis.state_dict()})
    rec = _boot(persist=True)
    assert rec["tier"] == "stdlib"
    assert [(m["asset"], m["why"]) for m in rec["missing"]] == [("vision", "home")]
    err = capfd.readouterr().err
    assert "PERCEPTION DEGRADED" in err and "vision" in err


def test_a_live_boot_logs_its_tier(no_assets, capfd):
    """(1) logged: a persisting (live-shaped) boot prints its tier and shas once, even when nothing
    is missing; a hermetic persist=False brain stays quiet (gates and pytest compare outputs)."""
    _boot(persist=True)
    assert "perception boot: tier=stdlib" in capfd.readouterr().err
