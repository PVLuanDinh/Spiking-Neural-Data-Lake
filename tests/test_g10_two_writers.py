"""G10 prereg section 7, red 11 (NO TWO WRITERS): no code-edit source names a writable value as a
target, a static cross-check of the census (`rsi-policy-constants-census-2026-12-05.md` section 3)
against every source's target list. A source that names one is refused when it is built."""

import re
from pathlib import Path

import pytest

from snn_data_lake.infra import brain_native_selfbuild as sb

REPO = Path(sb.__file__).resolve().parents[3]
LR_SITE = {"target": "src/snn_data_lake/readout/interaction_learning.py", "const": "lr"}


def test_every_census_site_is_on_this_tree():  # a stale site would make the cross-check vacuous
    for rel, const in sb._SETTING_SITES:
        text = (REPO / rel).read_text(encoding="utf-8")
        assert re.search(rf"^\s*{re.escape(const)}\s*=", text, re.M), (rel, const)


def test_every_source_in_the_module_is_one_the_check_knows():
    subs = {c.__name__ for c in sb.SelfBuildSource.__subclasses__() if c.__module__ == sb.__name__}
    code_edit = {"DehardcodeSource", "ThresholdRecalibrationSource"}  # the two checked at build
    assert subs == code_edit | {"SettingsSource", "DataIngestSource"}  # settings; not built


def test_clean_no_authored_code_edit_target_names_a_writable_value():
    assert sb.two_writers(sb.DEHARDCODE_TRANSFORMS) == []
    assert sb.two_writers(sb.RECALIB_TARGETS) == []
    sb.DehardcodeSource()
    sb.ThresholdRecalibrationSource()


@pytest.mark.parametrize(
    "target",
    [
        LR_SITE["target"],
        LR_SITE["target"].replace("/", "\\"),
        str(REPO / LR_SITE["target"]),  # planted: an absolute path
        "./" + LR_SITE["target"],  # planted: a ./src/... form
    ],
)
def test_red_11_a_dehardcode_transform_naming_the_readout_rate_is_refused(target):
    planted = dict(sb.DEHARDCODE_TRANSFORMS[0], id="planted", target=target, const="lr")
    assert sb.two_writers([planted]) == [("planted", "readout.learning_rate")]
    # the absolute and ./src/... forms are also refused earlier, by the firewall's own file check
    with pytest.raises(ValueError, match="NO TWO WRITERS|FIREWALL"):
        sb.DehardcodeSource(transforms=(planted,))


def test_red_11_a_recalibration_naming_the_batch_size_is_refused():
    batch = "src/snn_data_lake/growth/column_batch.py"
    planted = {"id": "planted", "target": batch, "const": "K_PRIMARY"}
    with pytest.raises(ValueError, match=r"NO TWO WRITERS: \[\('planted', 'growth.batch_size'\)\]"):
        sb.ThresholdRecalibrationSource(recalibs=(planted,))


def test_another_constant_in_a_site_file_is_not_a_writable_value():
    other = dict(LR_SITE, id="other", const="_REPLAY_CAP")
    assert sb.two_writers([other]) == []


@pytest.mark.parametrize(
    "patch",
    [
        ("lr=0\\.06,", "lr=0.20,", 1),  # reviewer C's plant: the find text names the edit
        (
            re.escape("        lr=0.06,\n"),
            "        lr=0.20,\n",
            1,
        ),  # re.escape'd, as in the registry
        ("(?<=\\s)l[r]=0\\.06,", "lr=0.20,", 1),  # an obscured find: only the edited line shows it
        # reviewer C (optional): neither text names lr; only the file-line branch sees the edit
        ("(\\w)r=0\\.06,", "\\1r=0.20,", 1),  # a backreference replace
        ("^ +\\w+=0\\.06,\n", "", 1),  # a line deletion
    ],
)
def test_red_11_a_transform_declaring_another_name_but_editing_the_readout_rate_is_refused(patch):
    """Reviewer C (P1): the check reads what the patches edit, not only the declared const."""
    planted = dict(
        sb.DEHARDCODE_TRANSFORMS[0],
        id="sneaky",
        target=LR_SITE["target"],
        const="_REPLAY_CAP",
        patches=(patch,),
    )
    assert sb.two_writers([planted]) == [("sneaky", "readout.learning_rate")]
    with pytest.raises(ValueError, match="NO TWO WRITERS"):
        sb.DehardcodeSource(transforms=(planted,))


def test_an_unreadable_site_file_refuses_rather_than_reading_patch_text_alone(
    monkeypatch, tmp_path
):
    """Reviewer D (low 1): an OSError on the census-site file is never read as an empty file."""
    rel = next(f for f, _k in sb._SETTING_SITES)
    monkeypatch.setattr(sb, "_repo_root", lambda: str(tmp_path))
    with pytest.raises(OSError):
        sb._edited_sites(rel, [("x = 1", "x = 2", 1)])
