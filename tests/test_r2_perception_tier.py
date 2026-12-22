"""R2 rows record their perception tier and asset shas; comparisons refuse unequal or unnamed ones
(refit-xplat trace, PR 59 e337498a, reviewers A+B 2026-12-07 C4). The seed-15000 machine/cloud
byte diff compared two DIFFERENT perception tiers (machine: e-prop checkpoints + real frames;
cloud: synthetic stdlib), so a row is never compared with one of another tier or asset sha.
Mutant (R2PT_MUTANT=no_refusal): the refusal never fires; every red below but the recording one
must then fail."""

import copy
import hashlib
import os

import pytest

from snn_data_lake.instruments import replay_hydration as rh

STD = {"tier": "stdlib", "real": False, "audio": False, "assets": {"SNN_EPROP_CKPT": None}}
EPROP = {"tier": "eprop-snn", "real": True, "audio": False, "assets": {"SNN_EPROP_CKPT": "ab" * 32}}

if os.environ.get("R2PT_MUTANT") == "no_refusal":
    rh.perception_mismatch = lambda records: None
if os.environ.get("R2PT_MUTANT") == "no_used":  # the tier's used assets are never checked
    rh._used_assets = lambda per: set()


def test_equal_named_tiers_are_comparable_and_error_rows_are_skipped():
    rows = [("a", {"perception": STD}), ("b", {"perception": copy.deepcopy(STD)})]
    assert rh.perception_mismatch(rows + [("c", {"error": "timeout"})]) is None


@pytest.mark.parametrize(
    "other",
    [
        EPROP,  # another tier
        dict(STD, assets={"SNN_EPROP_CKPT": "cd" * 32}),  # same tier name, another asset sha
        dict(STD, real=True),  # real frames flowing on one side only
        None,  # unnamed (an older build's row)
    ],
)
def test_unequal_or_unnamed_tiers_are_refused(other):
    rec = {"role": "b"} if other is None else {"perception": other}
    why = rh.perception_mismatch([("a", {"perception": STD}), ("b", rec)])
    assert why is not None, "rows of unequal or unnamed perception were compared"


def test_a_seed_with_one_arm_on_another_tier_is_incomplete_never_read():
    arms = {"res_K1": {"perception": STD}, "twin_K1": {"perception": EPROP}}
    c = rh.seed_comparisons(arms)
    assert c["arms_complete"] is False and "perception_refused" in c
    assert any(str(i).startswith("perception:") for i in c["incomplete"])
    assert (c.get("c7") or {}).get("arms_complete") is False, "a P3 seed must refuse too"


@pytest.mark.parametrize(
    "base_rec", [{"perception": dict(STD, assets={"SNN_EPROP_CKPT": "ef" * 32})}, {}]
)
def test_base_arms_on_another_asset_sha_or_with_no_record_refuse_the_seed(base_rec):
    """D: a base-head row (base checkout e1b3ae3c, run by THIS instrument file) with another sha
    than its own head's other rows, or with no perception record at all, refuses the seed."""
    arms = {"res_K1": {"perception": STD}}
    c = rh.seed_comparisons(arms, {"res_K1": base_rec, "twin_K1": {"perception": STD}})
    assert "base:" in c.get("perception_refused", ""), c.get("perception_refused")


def test_seeds_on_unequal_tiers_are_never_read_together(monkeypatch):
    seeds = list(rh.DEV_SEEDS)[:2]
    per = {seeds[0]: {"perception": STD}, seeds[1]: {"perception": EPROP}}
    if os.environ.get("R2PT_MUTANT") == "no_refusal":
        pytest.skip("the verdict-level refusal is its own check, not the helper")
    with pytest.raises(ValueError, match="unequal perception tiers"):
        rh.verdict(per, seeds)


def test_every_row_records_the_tier_and_asset_shas_the_brain_booted_on(tmp_path, monkeypatch):
    """Recording (not refusal): `_made` reads the booted brain, `_write` puts it on the row; an
    asset is hashed at the path the brain resolves (here an env override), absent ones are None."""
    from snn_data_lake.engine.brain import make_brain
    from snn_data_lake.substrate import home

    pack = tmp_path / "pack.npz"
    pack.write_bytes(b"not a real pack")  # hashed, never loaded: no checkpoint enables vision
    monkeypatch.setenv("SNN_PERCEPTION_PACK", str(pack))
    monkeypatch.setenv("SNN_EPROP_CKPT", str(tmp_path / "absent.pt"))
    monkeypatch.setattr(rh, "_PERCEPTION", None)
    monkeypatch.setenv("R2_ASSET_SHA_CACHE", str(tmp_path / "shas.json"))
    with home.throwaway_home():
        home.require_isolated_home()
        b = rh._made(make_brain(seed=15000, persist=False, device="cpu"))
        try:
            out = tmp_path / "row.json"
            rh._write(out, {"role": "x"})
        finally:
            b.close()
    import json

    per = json.loads(out.read_text(encoding="utf-8"))["perception"]
    cache = json.loads((tmp_path / "shas.json").read_text(encoding="utf-8"))
    present = [v for v in per["assets"].values() if v]
    assert sorted(cache.values()) == sorted(present), "every present asset hashed once, cached"
    assert per["asset_rule"] == "model_asset"
    assert per["tier"] == "stdlib" and per["real"] is False
    assert per["assets"]["SNN_EPROP_CKPT"] is None
    assert per["assets"]["SNN_PERCEPTION_PACK"] == hashlib.sha256(b"not a real pack").hexdigest()


def test_a_per_seed_record_without_perception_is_never_read():
    """C L1: an old per_seed.json (no perception key, no refusal) is refused, not read as named."""
    seeds = list(rh.DEV_SEEDS)[:1]
    with pytest.raises(ValueError, match="perception not recorded"):
        rh.verdict({seeds[0]: {"c1": {}}}, seeds)


def test_the_base_head_records_its_tier_without_model_asset(tmp_path):
    """C H1: the base checkout e1b3ae3c has no `_model_asset`; under its PYTHONPATH `_perception`
    must still return a named tier (env-or-cwd rule), never raise. Runs this instrument file in a
    child on the base tree when one is present (R2_BASE_SRC, default the cloud checkout)."""
    import subprocess
    import sys

    base = os.environ.get("R2_BASE_SRC", "/home/claude/base-e1b3/src")
    if not os.path.isdir(base):
        pytest.skip("needs a checkout of the base head e1b3ae3c")
    code = (
        "import importlib.util, json, sys\n"
        "spec = importlib.util.spec_from_file_location('rhx', sys.argv[1])\n"
        "rh = importlib.util.module_from_spec(spec); spec.loader.exec_module(rh)\n"
        "from snn_data_lake.engine import brain\n"
        "assert not hasattr(brain, '_model_asset'), 'not the base head'\n"
        "b = brain.make_brain(seed=15000, persist=False)\n"
        "print('PER ' + json.dumps(rh._perception(b)))\n"
    )
    env = dict(os.environ, PYTHONPATH=base, NORD_HOME=str(tmp_path), PYTHONUTF8="1")
    proc = subprocess.run(
        [sys.executable, "-c", code, rh.__file__],
        capture_output=True,
        text=True,
        env=env,
        timeout=600,
        cwd=str(tmp_path),
    )
    line = [x for x in proc.stdout.splitlines() if x.startswith("PER ")]
    assert line, proc.stderr[-2000:]
    import json

    per = json.loads(line[0][4:])
    assert per["tier"] and per["asset_rule"] == "env-or-cwd", per


def test_same_files_at_other_paths_match_across_heads_used_assets_must_agree():
    """D's fold (23:52Z): content shas are path-independent, so the same used files resolved by
    another rule compare equal; with real frames flowing, one vision sha changed (or absent on one
    head) refuses; an asset the tier does not use may differ and is reported."""
    vis = {"SNN_EPROP_CKPT": "aa" * 32, "SNN_PERCEPTION_PACK": "bb" * 32, "SNN_SHD_PACK": "cc" * 32}
    r2 = dict(EPROP, asset_rule="model_asset", assets=vis)
    same = dict(r2, asset_rule="env-or-cwd", assets=dict(vis, SNN_SHD_PACK=None))
    ok = rh.seed_comparisons({"res_K1": {"perception": r2}}, {"res_K1": {"perception": same}})
    assert "perception_refused" not in ok, ok.get("perception_refused")
    assert ok["perception_unused_assets_differ"] == ["SNN_SHD_PACK"]
    for other in ("dd" * 32, None):
        base = dict(same, assets=dict(vis, SNN_PERCEPTION_PACK=other))
        bad = rh.seed_comparisons({"res_K1": {"perception": r2}}, {"res_K1": {"perception": base}})
        assert "perception_refused" in bad, other


def test_an_unreadable_sha_cache_is_treated_as_empty(tmp_path, monkeypatch):
    class B:
        _perception_tier, _perceiving_real, _perceiving_audio = "stdlib", False, False

    cache = tmp_path / "shas.json"
    cache.write_text("{not json", encoding="utf-8")
    monkeypatch.setenv("R2_ASSET_SHA_CACHE", str(cache))
    assert rh._perception(B())["tier"] == "stdlib"
    import json

    assert isinstance(json.loads(cache.read_text(encoding="utf-8")), dict)


def test_a_used_asset_absent_on_both_heads_refuses_never_equal(tmp_path, monkeypatch):
    """A 00:06Z: an unreadable cache never turns a used asset into "absent on both, so equal". The
    cache is only a memo: a present file is re-hashed (never None); a used asset that is None on
    both heads (real tier) still refuses, since "present on both" fails."""

    class B:
        _perception_tier, _perceiving_real, _perceiving_audio = "eprop-snn", True, False

    ckpt = tmp_path / "e.pt"
    ckpt.write_bytes(b"ckpt")
    cache = tmp_path / "shas.json"
    cache.write_text("{broken", encoding="utf-8")
    monkeypatch.setenv("R2_ASSET_SHA_CACHE", str(cache))
    monkeypatch.setenv("SNN_EPROP_CKPT", str(ckpt))
    assert rh._perception(B())["assets"]["SNN_EPROP_CKPT"] == hashlib.sha256(b"ckpt").hexdigest()
    gone = dict(EPROP, assets={"SNN_EPROP_CKPT": None, "SNN_PERCEPTION_PACK": None})
    c = rh.seed_comparisons({"res_K1": {"perception": gone}}, {"res_K1": {"perception": gone}})
    assert "absent on a head" in c.get("perception_refused", ""), c.get("perception_refused")


def test_the_used_asset_rule_matches_the_brain_boot():
    """C 00:07Z: `_used_assets` against brain.py's perception boot (static pin). The e-prop tier is
    set only when the vision checkpoint loads; the vision pack is read only under that encoder and
    `_perceiving_real` only from its frames; `_perceiving_audio` only from the audio pack read
    under the audio checkpoint. So real => vision ckpt + pack used, audio => both audio assets used;
    an encoder whose pack carries no frames never perceives (its checkpoint shapes no row)."""
    import inspect

    from snn_data_lake.engine import brain

    src = inspect.getsource(brain.Brain.__init__)
    order = [
        '_model_asset("SNN_EPROP_CKPT", "models/eprop_nmnist.pt")',
        'self._perception_tier = "eprop-snn"',
        "self._perception_enc is not None",
        '_model_asset("SNN_PERCEPTION_PACK", "models/nmnist_pack.npz")',
        "self._perceiving_real = bool(self._real_frames.size)",
        '_model_asset("SNN_EPROP_AUDIO_CKPT", "models/eprop_shd.pt")',
        '_model_asset("SNN_SHD_PACK", "models/shd_pack.npz")',
        "self._perceiving_audio = bool(self._audio_frames.size)",
    ]
    at = [src.find(x) for x in order]
    assert -1 not in at and at == sorted(at), dict(zip(order, at, strict=True))
    used = rh._used_assets({"tier": "eprop-snn", "real": True, "audio": True})
    assert used == {"SNN_EPROP_CKPT", "SNN_PERCEPTION_PACK", "SNN_EPROP_AUDIO_CKPT", "SNN_SHD_PACK"}
    assert rh._used_assets({"tier": "stdlib", "real": False, "audio": False}) == set()
