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


# ---- Q1 (A+B joint, 2026-12-08): a learner whose real percepts are expected-and-missing (why home
# or failed) is READ-ONLY for the whole boot: no recruit, no prototype update, its record flushed
# byte-equal to what was restored; each refused percept is counted by kind. "configured" with no
# home prototypes of that kind boots degraded as built (not frozen).


def _home_with_vision(dim=8):
    from snn_data_lake.engine.brain import PROTOTYPES_STATE
    from snn_data_lake.growth.growing_learner import GrowingLearner
    from snn_data_lake.substrate.home import save_state

    vis = GrowingLearner(vigilance=0.86, dim=dim)
    vis.observe([0.5] * dim)
    save_state(PROTOTYPES_STATE, {"vis": vis.state_dict()})
    return vis.state_dict()


def test_a_degraded_vision_learner_is_read_only_and_flushes_byte_equal(no_assets):
    """THE RED for Q1: synthetic percepts reaching a frozen vision learner neither recruit nor
    refine; the refusal is counted; the flushed record equals the restored one."""
    import json

    from snn_data_lake.engine.brain import PROTOTYPES_STATE, make_brain
    from snn_data_lake.substrate.home import load_state

    restored = _home_with_vision()
    b = make_brain(seed=0, persist=True)
    try:
        assert b._perception_frozen == {"vision"}
        b._real_percept = [0.0, 1.0] * 4  # novel: would recruit a second prototype
        b._consume_perception()
        b._real_percept = [0.4] * 8  # familiar: would refine the first
        b._consume_perception()
        assert b._vis_learner.n_units == 1
        assert b._perception_refused == {"vision": 2}
    finally:
        b.close()
    saved = load_state(PROTOTYPES_STATE, default=None)
    # PR 55 merge: the flush adds the prototype journal's `r2_cursor` (no row taken: None); the
    # learner state itself stays byte-equal
    assert "r2_cursor" in saved["vis"], "R2 closed: the flush wrote no journal cursor"
    assert saved["vis"].pop("r2_cursor") is None
    assert json.dumps(saved["vis"], sort_keys=True) == json.dumps(restored, sort_keys=True)


def test_a_frozen_vision_learner_leaves_audio_learning(no_assets):
    """CONTROL: the freeze is per kind -- an audio percept on the same degraded boot learns."""
    from snn_data_lake.engine.brain import make_brain

    _home_with_vision()
    b = make_brain(seed=0, persist=True)
    try:
        b._audio_percept = [0.5] * 8
        b._consume_perception()
        assert b._aud_learner is not None and b._aud_learner.n_units == 1
        assert b._perception_refused == {}
    finally:
        b.close()


def test_configured_without_home_prototypes_is_not_frozen(no_assets, monkeypatch):
    """CONTROL: a configured-but-absent checkpoint with no home prototypes of that kind boots
    degraded as built -- named, not frozen -- so a percept still learns."""
    from snn_data_lake.engine.brain import make_brain

    monkeypatch.setenv("SNN_EPROP_CKPT", str(no_assets / "absent.pt"))
    b = make_brain(seed=0, persist=False)
    try:
        assert b._perception_frozen == set()
        b._real_percept = [0.5] * 8
        b._consume_perception()
        assert b._vis_learner.n_units == 1
    finally:
        b.close()


def test_a_corrupt_pack_behind_a_good_checkpoint_names_the_pack(no_assets, monkeypatch):
    """THE RED for C+D: the vision except also wraps the pack load, so a good checkpoint with a
    corrupt pack used to be reported as "SNN_EPROP_CKPT failed". The failing stage's file is named,
    with the exception, and the vision learner is frozen."""
    from snn_data_lake.sensorimotor import eprop_nmnist

    monkeypatch.setattr(eprop_nmnist.EpropEncoder, "load", staticmethod(lambda p, device: object()))
    ckpt, pack = no_assets / "good.pt", no_assets / "bad.npz"
    ckpt.write_bytes(b"stands in for a checkpoint; load is patched")
    pack.write_bytes(b"not an npz")
    monkeypatch.setenv("SNN_EPROP_CKPT", str(ckpt))
    monkeypatch.setenv("SNN_PERCEPTION_PACK", str(pack))
    from snn_data_lake.engine.brain import make_brain

    b = make_brain(seed=0, persist=False)
    try:
        miss = b._perception_boot["missing"]
        assert [(m["kind"], m["asset"], m["why"]) for m in miss] == [
            ("vision", "SNN_PERCEPTION_PACK", "failed")
        ]
        assert miss[0]["error"] and b._perception_frozen == {"vision"}
    finally:
        b.close()


def test_an_encoder_without_its_pack_is_named(no_assets, monkeypatch):
    """C's Q3: an encoder on disk with no pack is named (why "pack"), not frozen (B)."""
    from snn_data_lake.sensorimotor import eprop_nmnist

    monkeypatch.setattr(eprop_nmnist.EpropEncoder, "load", staticmethod(lambda p, device: object()))
    ckpt = no_assets / "good.pt"
    ckpt.write_bytes(b"stands in for a checkpoint; load is patched")
    monkeypatch.setenv("SNN_EPROP_CKPT", str(ckpt))
    from snn_data_lake.engine.brain import make_brain

    b = make_brain(seed=0, persist=False)
    try:
        rec = b._perception_boot
        assert rec["tier"] == "eprop-snn" and rec["real"] is False
        assert [(m["asset"], m["why"]) for m in rec["missing"]] == [("SNN_PERCEPTION_PACK", "pack")]
        assert b._perception_frozen == set()
    finally:
        b.close()


def test_the_frozen_counter_is_named_at_close(no_assets, capfd):
    """A+B Q4 condition: the loud lines carry tier, degraded reason and the frozen counter. The
    counter only rises after boot, so close() names it when any percept was refused."""
    from snn_data_lake.engine.brain import make_brain

    _home_with_vision()
    b = make_brain(seed=0, persist=True)
    b._real_percept = [0.5] * 8
    b._consume_perception()
    b.close()
    err = capfd.readouterr().err
    assert "frozen=['vision']" in err
    assert "PERCEPTION FROZEN at close: refused {'vision': 1}" in err


# ---- owed row 1 (Q1-wide, A+B joint, 2026-12-08): PRECONDITION of the first live restart on a
# build carrying PR 61. While a boot is degraded-and-frozen, the grower's observe and the arm
# learner's recruitment are refused by name too: no percept-keyed growth and no arm prototype
# change, each refusal counted in `_perception_refused`. Row 2 (Q2): `growing_learners.json`
# carries the boot's `perception`; a home without it reads "tier unknown, first naming boot",
# not degraded.


def _spy_grower(b):
    """Count the grower's observe calls on this brain (forwarded unchanged)."""
    calls, observe = [], b.grower.observe

    def spy(*a, **k):
        calls.append(1)
        return observe(*a, **k)

    b.grower.observe = spy
    return calls


def _wake(b, n):
    for _ in range(n):
        b.clock.phase = 0.25
        b.tick()


def _home_with_arm_and_vision():
    """A home whose arm learned over a few wake ticks (a healthy boot), plus a vision record."""
    from snn_data_lake.engine.brain import PROTOTYPES_STATE, make_brain
    from snn_data_lake.substrate.home import load_state, save_state

    a = make_brain(seed=0, persist=True)
    _wake(a, 6)
    a.close()
    rec = load_state(PROTOTYPES_STATE, default=None)
    assert rec["arm"]["prototypes"], "the healthy boot must leave arm prototypes"
    vis = _home_with_vision()
    save_state(PROTOTYPES_STATE, dict(rec, vis=vis))
    return rec["arm"]


def test_a_frozen_boot_refuses_grower_observe_and_arm_recruitment(no_assets):
    """THE RED for owed row 1: wake ticks on a frozen boot change no arm prototype and feed the
    grower nothing; both refusals are counted by name and rise."""
    import json

    from snn_data_lake.engine.brain import make_brain

    arm = _home_with_arm_and_vision()
    b = make_brain(seed=0, persist=True)
    try:
        assert b._perception_frozen == {"vision"}
        calls, q = _spy_grower(b), b.brain.arm.q_state_dict()
        eng = b.neuro
        grower_before = (eng.transitions_buffered, len(eng._buf_x), eng.grown_units)
        _wake(b, 6)
        assert calls == []
        # A+B (8): the arm keeps restored units, so recognised percepts reach the feed and are
        # refused there; the grower is unchanged
        assert (eng.transitions_buffered, len(eng._buf_x), eng.grown_units) == grower_before
        # PR 55 merge: the record carries the prototype journal's `r2_cursor`, which is not learner
        # state; the frozen boot took no new arm row, so its live cursor is the record's
        assert "r2_cursor" in arm, "R2 closed: the healthy boot's flush wrote no journal cursor"
        cursor = arm.pop("r2_cursor")
        assert b._r2_cursor_live.get("arm") == cursor
        assert json.dumps(b.brain.arm.learner.state_dict(), sort_keys=True) == json.dumps(
            arm, sort_keys=True
        )
        assert b._perception_refused["grower_observe"] > 0
        assert b._perception_refused["arm_recruit"] > 0
        assert b._perception_refused["arm_q"] > 0  # A+B fold 1: Q updates refused, counted
        assert b.brain.arm.q_state_dict() == q  # the arm acts on its existing Q
    finally:
        b.close()


def test_a_frozen_boot_refuses_a_class_target_and_a_replay_origin_by_name(no_assets):
    """Reviewer D (PR 131): the freeze refuses the grower's whole feed, so a CI-IN class target and
    a CI0/CI1 replay origin are refused by name, never a run that learns nothing behind a counter.
    "live" (the default) is still accepted; a healthy boot accepts all three."""
    from snn_data_lake.engine.brain import make_brain

    _home_with_vision()
    b = make_brain(seed=0, persist=True)
    try:
        assert b._perception_frozen == {"vision"}
        with pytest.raises(ValueError, match=r"set_class_target .*frozen \(vision\)"):
            b.set_class_target(0)
        with pytest.raises(ValueError, match=r"set_percept_origin\('replay'\) .*frozen"):
            b.set_percept_origin("replay")
        b.set_percept_origin("live")
        assert b._grower_target is None and b.percept_origin == "live"
    finally:
        b.close()
    h = make_brain(seed=0, persist=False)
    try:
        assert h._perception_frozen == set()
        h.set_class_target(0)
        h.set_percept_origin("replay")
        assert h._grower_target == 0 and h.percept_origin == "replay"
    finally:
        h.close()


def test_a_healthy_boot_still_feeds_the_grower_and_recruits(no_assets):
    """CONTROL: nothing frozen -> the grower is fed and the arm learner recruits."""
    from snn_data_lake.engine.brain import make_brain

    b = make_brain(seed=0, persist=False)
    try:
        assert b._perception_frozen == set()
        calls = _spy_grower(b)
        _wake(b, 6)
        assert calls
        assert b.brain.arm.learner.n_units > 0
        assert "arm_recruit" not in b._perception_refused
        assert "grower_observe" not in b._perception_refused
    finally:
        b.close()


def test_the_prototype_flush_carries_the_boot_perception(no_assets):
    """THE RED for owed row 2: the flush writes tier, real/audio and the USED assets' shas (none on
    the stdlib tier); the next boot reads it back as the home's last tier."""
    from snn_data_lake.engine.brain import PROTOTYPES_STATE, make_brain
    from snn_data_lake.substrate.home import load_state

    a = make_brain(seed=0, persist=True)
    assert a._perception_boot["home"] == "tier unknown, first naming boot"
    _wake(a, 3)
    a.close()
    want = {"tier": "stdlib", "real": False, "audio": False, "assets": {}}
    assert load_state(PROTOTYPES_STATE, default=None)["perception"] == want
    b = make_brain(seed=0, persist=True)
    try:
        assert b._perception_boot["home"] == want
        assert b._perception_boot["missing"] == []
    finally:
        b.close()


def test_a_home_without_the_field_is_not_degraded(no_assets):
    """CONTROL: an older home (no `perception` field) is named "tier unknown", not degraded."""
    from snn_data_lake.engine.brain import PROTOTYPES_STATE, make_brain
    from snn_data_lake.substrate.home import load_state, save_state

    a = make_brain(seed=0, persist=True)
    _wake(a, 3)
    a.close()
    rec = load_state(PROTOTYPES_STATE, default=None)
    rec.pop("perception", None)
    save_state(PROTOTYPES_STATE, rec)
    b = make_brain(seed=0, persist=True)
    try:
        assert b._perception_boot["home"] == "tier unknown, first naming boot"
        assert b._perception_boot["missing"] == [] and b._perception_frozen == set()
    finally:
        b.close()


def test_a_frozen_empty_arm_holds_and_still_recovers_posture():
    """A+B fold 2 (B MEDIUM): a frozen arm with no unit to recognise holds through SAFE_ACTION
    and the postural recovery reflex still fires on ground contact. No brainstem file is touched."""
    from snn_data_lake.brainstem.arm_config import CONTACT
    from snn_data_lake.engine import autonomous_loop as al

    arm = al.AutonomousArm()
    arm.recruit_frozen = True
    sent = []

    def observed(command, **k):
        sent.append(command)
        return {"collision": "GROUND", "stopped": False}

    arm.apply_observed = observed
    ctx = {"visual": [0.5] * 4, "temperature": [0.5], "audio": [0.5] * 4, "distance": CONTACT * 3}
    res = [arm.step(**ctx) for _ in range(al._GROUND_RECOVER_TICKS)]
    assert [r["action"] for r in res] == [al.SAFE_ACTION] * al._GROUND_RECOVER_TICKS
    assert all(r["unit"] is None and r["frozen"] for r in res)
    assert arm._recoveries == 1 and len(sent) == al._GROUND_RECOVER_TICKS + 1
    assert arm.learner.n_units == 0 and arm.q == {} and arm.recruit_refused == 3


def test_the_boot_line_reports_a_home_tier_that_differs(no_assets, capfd):
    """A+B fold 6: a home whose last flushed tier differs from this boot's is reported on the boot
    line ("home tier X, boot tier Y"), never refused."""
    from snn_data_lake.engine.brain import PROTOTYPES_STATE, make_brain
    from snn_data_lake.substrate.home import load_state, save_state

    a = make_brain(seed=0, persist=True)
    _wake(a, 3)
    a.close()
    rec = load_state(PROTOTYPES_STATE, default=None)
    rec["perception"] = {"tier": "eprop-snn", "real": True, "audio": False, "assets": {"x": "y"}}
    save_state(PROTOTYPES_STATE, rec)
    capfd.readouterr()
    b = make_brain(seed=0, persist=True)
    try:
        err = capfd.readouterr().err
        assert "home tier eprop-snn, boot tier stdlib" in err
        assert b._perception_boot["missing"] == []
    finally:
        b.close()


def test_an_older_build_boots_a_home_carrying_the_perception_key(no_assets, tmp_path):
    """A+B fold 5 (one-way door): the build before this field (d2b68ba4, via git archive) boots a
    home whose growing_learners.json carries `perception` with no fault and restores the arm."""
    import json
    import os
    import shutil
    import subprocess
    import sys
    from pathlib import Path

    root = Path(__file__).resolve().parents[1]
    old = tmp_path / "old"
    old.mkdir()
    tar = subprocess.run(
        ["git", "archive", "d2b68ba4", "src", "tools"], cwd=root, capture_output=True, check=True
    ).stdout
    subprocess.run(["tar", "-x", "-C", str(old)], input=tar, check=True)
    for so in (root / "src" / "snn_data_lake").glob("_native*"):
        shutil.copy(so, old / "src" / "snn_data_lake" / so.name)
    from snn_data_lake.engine.brain import PROTOTYPES_STATE, make_brain
    from snn_data_lake.substrate.home import load_state

    a = make_brain(seed=0, persist=True)
    _wake(a, 3)
    a.close()
    assert "perception" in load_state(PROTOTYPES_STATE, default=None)
    units = a.brain.arm.learner.n_units
    child = (
        "import json; from snn_data_lake.engine.brain import make_brain\n"
        "b = make_brain(seed=0, persist=True)\n"
        "print('@@' + json.dumps([b.state()['prototypes_restore'], b.brain.arm.learner.n_units]))\n"
        "b.close()\n"
    )
    env = dict(os.environ, PYTHONPATH=str(old / "src"), PYTHONUTF8="1")
    out = subprocess.run(
        [sys.executable, "-c", child], capture_output=True, text=True, env=env, cwd=old
    )
    assert out.returncode == 0, out.stderr[-2000:]
    note, n = json.loads([x for x in out.stdout.splitlines() if x.startswith("@@")][-1][2:])
    assert note is None and n == units


def test_frozen_ticks_leave_the_persisted_q_byte_equal(no_assets):
    """A+B (1): a recognised unit with no restored q row gets an in-memory zero row while frozen;
    that row is never flushed. The home's q record (keys and bytes) is equal before and after."""
    import json

    from snn_data_lake.engine.brain import PROTOTYPES_STATE, make_brain
    from snn_data_lake.substrate.home import load_state, save_state

    _home_with_arm_and_vision()
    rec = load_state(PROTOTYPES_STATE, default=None)
    rec["q"] = dict(rec["q"], rows={})  # every arm unit restored, none with a q row
    save_state(PROTOTYPES_STATE, rec)
    before = json.dumps(rec["q"], sort_keys=True)
    b = make_brain(seed=0, persist=True)
    try:
        assert b._perception_frozen == {"vision"} and b.brain.arm.learner.n_units > 0
        _wake(b, 6)
        assert b._perception_refused["arm_recruit"] > 0
    finally:
        b.close()
    assert json.dumps(load_state(PROTOTYPES_STATE, default=None)["q"], sort_keys=True) == before
