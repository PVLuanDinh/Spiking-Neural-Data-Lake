"""Dec 21 research item 1 (g3-tost-retention-matrix-DESIGN-1221.md D1-D4): the TOST helper on
known-answer vectors, and the sample-size gate's `margin:` field. No seed is read."""

import math

import pytest

from snn_data_lake.gates import sample_size_gate as g
from snn_data_lake.infra import paired_statistic as pc
from snn_data_lake.instruments import growth_campaign as gc

E = [0.01, -0.01, 0.02, -0.02, 0.0, 0.0, 0.03, -0.03]  # mean 0, sd 0.02, n 8
M = 0.05


def _shift(c):
    return [c + e for e in E]


def test_a_true_zero_is_equivalent():
    out = pc.tost("zero", [0.0] * 8, M)
    assert out.lower.degenerate and out.upper.degenerate
    assert out.lower.met and out.upper.met and out.equivalent and out.non_inferior


def test_a_planted_loss_of_one_and_a_half_margins_is_neither_equivalent_nor_non_inferior():
    flat = pc.tost("loss", [-1.5 * M] * 8, M)
    assert not flat.lower.met and flat.upper.met and not flat.equivalent and not flat.non_inferior
    noisy = pc.tost("loss", _shift(-1.5 * M), M)
    assert noisy.lower.t == pytest.approx(-1.25 * math.sqrt(8), rel=1e-9)
    assert noisy.upper.t == pytest.approx(6.25 * math.sqrt(8), rel=1e-9)
    assert not noisy.equivalent and not noisy.non_inferior


def test_a_tight_zero_mean_sample_is_equivalent_with_both_t_known():
    out = pc.tost("tight", E, M)
    assert out.lower.t == pytest.approx(5 * math.sqrt(2), rel=1e-9)
    assert out.upper.t == pytest.approx(5 * math.sqrt(2), rel=1e-9)
    assert out.equivalent
    assert out.lower.fpr == pc.permutation_fpr(out.lower.diffs)


def test_no_loss_found_is_not_equivalence():
    """Mean exactly 0, sd 0.2: both t = 1/sqrt(2), both halves NOT MET."""
    out = pc.tost("wide", [0.3, -0.3, 0.2, -0.2, 0.1, -0.1, 0.0, 0.0], M)
    assert out.lower.t == pytest.approx(1 / math.sqrt(2), rel=1e-9)
    assert not out.lower.met and not out.upper.met and not out.equivalent


def test_equivalence_needs_both_halves():
    up = pc.tost("up", _shift(1.2 * M), M)
    assert up.lower.met and not up.upper.met
    assert up.non_inferior and not up.equivalent
    assert up.upper.t == pytest.approx(-0.5 * math.sqrt(8), rel=1e-9)
    down = pc.tost("down", _shift(-1.2 * M), M)
    assert not down.lower.met and down.upper.met
    assert not down.non_inferior and not down.equivalent


def test_the_bar_is_used():
    assert pc.tost("tight", E, M).equivalent
    assert not pc.tost("tight", E, M, bar=8.0).equivalent


@pytest.mark.parametrize("bad", [0, 0.0, -0.1, math.nan, math.inf, True, "0.05", None])
def test_a_margin_that_is_not_a_finite_positive_real_is_refused(bad):
    with pytest.raises(ValueError, match="margin"):
        pc.tost("x", E, bad)


def test_the_lower_half_is_c11s_non_inferiority_reading():
    fs, delta = [0, 1, 0, 2, 1, 0, 1, 0], 1
    lower = pc.tost("C11", [-f for f in fs], delta).lower
    ni = gc.non_inferiority("C11", [delta - f for f in fs])
    assert lower._replace(name="C11") == ni


# ---- the gate's margin: field ----

_EVT = "specs/s/evidence/"
_HEAD = "# t -- pre-registration\n\n"


def _codes(tmp_path, text, **kw):
    path = tmp_path / _EVT / "a.md"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(_HEAD + g._SECTION + "\n" + text, encoding="utf-8")
    lists = {"grandfathered": frozenset(), "owes_at_freeze": {}, "not_prereg": frozenset()}
    return g.check(tmp_path, **{**lists, **kw}).codes()


def test_a_non_inferiority_section_without_a_margin_line_reds(tmp_path):
    assert "R-MARGIN" in _codes(tmp_path, "Read as non-inferiority, one-sided.\n")


def test_an_equivalence_section_with_a_margin_word_but_no_number_reds(tmp_path):
    assert "R-MARGIN" in _codes(tmp_path, "Equivalence by TOST.\nmargin: owed\n")


def test_a_section_with_a_numbered_margin_line_is_green(tmp_path):
    assert not _codes(tmp_path, "Equivalence by TOST.\nmargin: 0.03 accuracy, before data\n")


def test_a_section_naming_no_equivalence_reading_owes_no_margin(tmp_path):
    assert not _codes(tmp_path, "Superiority, one-sided.\n")


def test_an_exempt_name_skips_the_margin_red(tmp_path):
    codes = _codes(tmp_path, "non-inferior.\n", margin_exempt=frozenset({_EVT + "a.md"}))
    assert not codes


def test_the_planted_margin_reds_are_in_the_self_check():
    assert {"R-MARGIN", "R-MARGIN no-number"} <= set(g._planted())
    assert g.self_check() == 0


def test_each_live_exemption_is_still_needed_and_the_live_tree_has_no_margin_red():
    """MARGIN_EXEMPT only shrinks: each entry is a file that reds R-MARGIN without it."""
    assert len(g.MARGIN_EXEMPT) == 3
    bare = g.check(g.REPO, margin_exempt=frozenset())
    margin = {r.where for r in bare.reds if r.code == "R-MARGIN"}
    assert margin == set(g.MARGIN_EXEMPT)
    assert "R-MARGIN" not in g.check(g.REPO).codes()
