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


def test_base_arms_on_another_asset_sha_refuse_the_seed():
    arms = {"res_K1": {"perception": STD}}
    base = {"res_K1": {"perception": dict(STD, assets={"SNN_EPROP_CKPT": "ef" * 32})}}
    assert "perception_refused" in rh.seed_comparisons(arms, base)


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
    assert per["tier"] == "stdlib" and per["real"] is False
    assert per["assets"]["SNN_EPROP_CKPT"] is None
    assert per["assets"]["SNN_PERCEPTION_PACK"] == hashlib.sha256(b"not a real pack").hexdigest()
