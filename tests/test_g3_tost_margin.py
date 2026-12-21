"""Dec 21 research item 1 (g3-tost-retention-matrix-DESIGN-1221.md D1-D4, r1 folds F1-F7): the TOST
helper on known-answer vectors, and the sample-size gate's `margin:` field. No seed is read."""

import math
import re
from fractions import Fraction
from pathlib import Path

import pytest

from snn_data_lake.gates import sample_size_gate as g
from snn_data_lake.infra import paired_statistic as pc
from snn_data_lake.instruments import growth_campaign as gc

E = [0.01, -0.01, 0.02, -0.02, 0.0, 0.0, 0.03, -0.03]  # mean 0, sd 0.02, n 8
M = 0.05


def _shift(c):
    return [c + e for e in E]


def _brute_fpr(xs, bar=pc.T_BAR):
    """The definition by brute force: the fraction of the 2^n sign flips whose t exceeds the bar."""
    n = len(xs)
    flips = ([-x if m >> i & 1 else x for i, x in enumerate(xs)] for m in range(1 << n))
    return sum(pc.paired_t(f) > bar for f in flips) / (1 << n)


def test_a_true_zero_is_non_inferior_not_equivalent():
    # r3 (9a not extended to the upper half): an ALL-TIED zero is non-inferior, NOT equivalent
    out = pc.tost("zero", [0.0] * 8, M)
    assert out.lower.degenerate and out.upper.degenerate
    assert out.lower.met and not out.upper.met and not out.equivalent and out.non_inferior
    assert pc.tost("zero", E, M).equivalent  # a true zero with spread passes


def test_a_planted_loss_of_one_and_a_half_margins_is_neither_equivalent_nor_non_inferior():
    flat = pc.tost("loss", [-1.5 * M] * 8, M)
    # r3: the degenerate upper half reads NOT MET (9a reaches the lower half only)
    assert (
        not flat.lower.met and not flat.upper.met and not flat.equivalent and not flat.non_inferior
    )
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


# ---- r1 (lens A F4): fewer than two seeds, the degenerate flag, a degenerate half's exact FPR ----


@pytest.mark.parametrize("diffs", [[], [0.01]])
def test_fewer_than_two_seeds_is_refused(diffs):
    """r0 read one seed with |d| < m as EQUIVALENT: no error control at all."""
    with pytest.raises(ValueError, match="at least two"):
        pc.tost("x", diffs, M)


def test_an_all_tied_sample_is_flagged_degenerate_and_a_spread_one_is_not():
    assert pc.tost("zero", [0.0] * 8, M).degenerate
    assert pc.tost("loss", [-1.5 * M] * 8, M).degenerate
    assert pc.tost("two", [0.01, 0.01], M).degenerate
    assert not pc.tost("tight", E, M).degenerate
    assert not pc.tost("loss", _shift(-1.5 * M), M).degenerate


def test_a_degenerate_half_records_its_exact_sign_flip_fpr():
    """[0.05] x 8: the 8 one-sign flips read t = 3 > the bar: 8/256 = 0.03125 (r0 recorded 0.0)."""
    out = pc.tost("zero", [0.0] * 8, M)
    assert out.lower.diffs == out.upper.diffs == (M,) * 8
    assert out.lower.fpr == out.upper.fpr == _brute_fpr([M] * 8) == 0.03125
    loss = pc.tost("loss", [-1.5 * M] * 8, M)
    assert loss.lower.fpr == _brute_fpr(list(loss.lower.diffs)) == 0.03125
    assert loss.upper.fpr == _brute_fpr(list(loss.upper.diffs)) == 0.03125
    assert pc.contrast("x", [M] * 8).fpr == 0.0  # contrast itself is unchanged: no re-pin


def test_on_an_all_tied_sample_the_lower_half_differs_from_c11_only_by_its_recorded_fpr():
    """Disclosed (r1): contrast records an all-tied sample's FPR as 0.0; tost, the exact one."""
    lower = pc.tost("C11", [0.0] * 8, 1).lower
    ni = gc.non_inferiority("C11", [1] * 8)
    assert ni.degenerate and ni.fpr == 0.0
    assert lower._replace(name="C11", fpr=0.0) == ni and lower.fpr == 0.03125


# ---- the gate's margin: field ----

_EVT = "specs/s/evidence/"
_HEAD = "# t -- pre-registration\n\n"


def _check(tmp_path, body, **kw):
    path = tmp_path / _EVT / "a.md"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(_HEAD + body, encoding="utf-8")
    lists = {"grandfathered": frozenset(), "owes_at_freeze": {}, "not_prereg": frozenset()}
    return g.check(tmp_path, **{**lists, **kw})


def _codes(tmp_path, text, **kw):
    return _check(tmp_path, g._SECTION + "\n" + text, **kw).codes()


def test_a_non_inferiority_section_without_a_margin_line_reds(tmp_path):
    assert "R-MARGIN" in _codes(tmp_path, "Read as non-inferiority, one-sided.\n")


def test_an_equivalence_section_with_a_margin_word_but_no_number_reds(tmp_path):
    assert "R-MARGIN" in _codes(tmp_path, "Equivalence by TOST.\nmargin: owed\n")


def test_a_section_with_a_numbered_margin_line_is_green(tmp_path):
    assert not _codes(tmp_path, "Equivalence by TOST.\nmargin: 0.03 accuracy, before data\n")


def test_a_section_naming_no_equivalence_reading_owes_no_margin(tmp_path):
    assert not _codes(tmp_path, "Superiority, one-sided.\n")


def test_an_exempt_name_skips_the_margin_red(tmp_path):
    codes = _codes(tmp_path, "non-inferior.\n", margin_exempt={_EVT + "a.md": "draft"})
    assert not codes


def test_the_planted_margin_reds_are_in_the_self_check():
    assert {"R-MARGIN", "R-MARGIN no-number"} <= set(g._planted())
    assert g.self_check() == 0


def test_each_live_exemption_is_still_needed_and_the_live_tree_has_no_margin_red():
    """MARGIN_EXEMPT only shrinks: each entry is a file that reds R-MARGIN without it."""
    assert len(g.MARGIN_EXEMPT) == 3
    bare = g.check(g.REPO, margin_exempt={})
    margin = {r.where for r in bare.reds if r.code == "R-MARGIN"}
    assert margin == set(g.MARGIN_EXEMPT)
    assert "R-MARGIN" not in g.check(g.REPO).codes()


# ---- r1 (lenses A+B, F1-F3, F6-F7): a draft exemption ends at its freeze; margins are numbers ----


def test_a_draft_exemption_holds_until_a_line_says_the_file_froze(tmp_path):
    ex = {_EVT + "a.md": "draft"}
    assert not _codes(tmp_path, "Read as non-inferiority.\n", margin_exempt=ex)
    froze = _codes(tmp_path, "Read as non-inferiority.\nStatus: FROZEN\n", margin_exempt=ex)
    assert "R-MARGIN" in froze


def test_an_executed_exemption_holds_for_good(tmp_path):
    ex = {_EVT + "a.md": "executed"}
    assert not _codes(tmp_path, "Read as non-inferiority.\nStatus: FROZEN\n", margin_exempt=ex)


def test_only_the_executed_oracle_block_is_exempt_for_good():
    assert g.MARGIN_EXEMPT == {
        g._EV + "ORACLE-FRESH-BLOCK-PREDATA-1214.md": "executed",
        g._EV + "a1-lake-annealing-prereg-DRAFT.md": "draft",
        g._EV + "g9-campaign-prereg-DRAFT.md": "draft",
    }


def test_every_exemption_quote_is_verbatim_in_its_file_and_g9s_quotes_both_lines():
    """Each double-quoted text in an entry's comment is in that file (whitespace folded). g9 (lens A
    F3): its R1.11 fixed delta = 0.05 for every leg; only its P1 table row says OWED."""
    src = Path(g.__file__).read_text(encoding="utf-8")
    block = src[src.index("# R-MARGIN's closed list") : src.index("# Matched by R1 or R2")]
    quotes, entries = [], 0
    for line in (ln.strip() for ln in block.splitlines()):
        if line.startswith("#"):
            quotes += re.findall(r'"([^"]+)"', line)
        elif m := re.match(r'_EV \+ "([^"]+)"', line):
            text = " ".join((g.REPO / g._EV / m.group(1)).read_text(encoding="utf-8").split())
            assert quotes and all(q in text for q in quotes), (m.group(1), quotes)
            quotes, entries = [], entries + 1
    assert entries == len(g.MARGIN_EXEMPT) == 3
    assert "**delta = 0.05** on the normalized held-out score" in block
    assert "Claimed effect (delta) | **OWED before the pilot**" in block


@pytest.mark.parametrize(
    "line",
    [
        "margin: owed",
        "margin: OWED before the pilot (2026-12-31)",
        "margin: see 2.3",
        "margin: TBD",
        "margin: delta_NI, OWED (2026-12-31)",
    ],
)
def test_a_margin_line_whose_value_is_not_a_number_reds(tmp_path, line):
    assert "R-MARGIN" in _codes(tmp_path, f"Equivalence by TOST.\n{line}\n")


@pytest.mark.parametrize(
    "line",
    [
        "margin: 0.03 accuracy, before data",
        "- margin: delta_NI = 0.03",
        "margin: `0.05` (R1.11)",
        "margin: **.05**",
        "Margin:0.03",
    ],
)
def test_a_margin_line_whose_value_is_a_number_is_green(tmp_path, line):
    assert not _codes(tmp_path, f"Equivalence by TOST.\n{line}\n")


@pytest.mark.parametrize(
    "words",
    ["no loss on the held items", "it loses nothing it held", "no worse than the incumbent"],
)
def test_a_no_loss_reading_owes_a_margin(tmp_path, words):
    assert "R-MARGIN" in _codes(tmp_path, f"The grown arm reads {words}.\n")


@pytest.mark.parametrize("words", ["the held rows are unchanged", "the feed stays dormant"])
def test_unchanged_and_dormant_stay_out_of_the_trigger(tmp_path, words):
    assert not _codes(tmp_path, f"Read: {words}.\n")


def test_the_margin_red_says_a_number_and_shows_the_accepted_form(tmp_path):
    (red,) = _check(tmp_path, g._SECTION + "\nRead as non-inferiority.\n").reds
    assert red.code == "R-MARGIN" and "a number" in red.message
    assert "`margin: 0.03`" in red.message and "`margin: delta_NI = 0.03`" in red.message


def test_the_limit_line_names_the_margin_fields_blind_spots(tmp_path):
    report = g.check(tmp_path, grandfathered=frozenset(), owes_at_freeze={}, not_prereg=frozenset())
    limit = g.render(report).split("LIMIT:")[1].split("\n")[0]
    for spot in ("we run no TOST", "Margin (delta_NI): 0.03", "**Margin**: 0.03", "table row"):
        assert spot in limit, spot


def test_the_r1_planted_margin_reds_are_in_the_self_check():
    planted = set(g._planted())
    assert {
        "R-MARGIN owed-dated",
        "R-MARGIN see",
        "R-MARGIN frozen-draft",
        "R-MARGIN no-worse",
    } <= planted
    assert g.self_check() == 0


# D3's three paths (lens B F7): a grandfathered file and a statused one are never read for a
# margin; a deferred file defers it, and a lapsed deferral names the problem's code


def test_a_grandfathered_file_is_never_read_for_a_margin(tmp_path):
    grand = frozenset({_EVT + "a.md"})
    assert not _codes(tmp_path, "Read as non-inferiority.\n", grandfathered=grand)


def test_a_statused_file_is_never_read_for_a_margin_and_its_sized_meaning_is_unchanged(tmp_path):
    body = g._DEV + "\n" + g._SECTION + "\nRead as non-inferiority.\n"
    assert _check(tmp_path, body).codes() == {"R-STATUS-COUNTED"}


def test_a_deferred_file_defers_its_margin_and_a_lapsed_one_names_r_margin(tmp_path):
    a, body = _EVT + "a.md", g._SECTION + "\nRead as non-inferiority.\n"
    later = _check(tmp_path, body, owes_at_freeze={a: "2999-01-01"})
    assert not later.reds and later.deferred == [a]
    (red,) = _check(tmp_path, body, owes_at_freeze={a: "2000-01-01"}).reds
    assert red.code == "R-DEFERRAL-EXPIRED" and "R-MARGIN" in red.message
    assert "write the section" not in red.message


def test_the_census_docstring_says_margin_exempt_still_applies():
    assert "MARGIN_EXEMPT" in (g.census.__doc__ or "")


# ---- r3 (lens B B2, lens A on ruling 9a, lens B B6): reds in 1fbe2f47d, green from the build ----
def _exact_tied_fpr(n, bar=pc.T_BAR):
    """Brute force in exact arithmetic over the 2^n sign flips of an all-tied sample: the share
    whose t exceeds the bar. A zero-variance flip (all signs the same) has no t: not counted."""
    v, b2, hits = Fraction(1, 20), Fraction(bar) ** 2, 0
    for mask in range(1 << n):
        xs = [-v if mask >> i & 1 else v for i in range(n)]
        mean = sum(xs) / n
        var = sum((x - mean) ** 2 for x in xs) / (n - 1)
        hits += var > 0 and mean > 0 and mean * mean * n > b2 * var
    return Fraction(hits, 1 << n)


def test_a_degenerate_halfs_fpr_is_exact_for_every_n_from_two_to_sixteen():
    """B2: [0.05] x 3 read 0.125 in float (exact 0), [0.05] x 12 was off by 1/2^12."""
    for n in range(2, 17):
        exact = _exact_tied_fpr(n)
        for d in (0.0, 0.025, -0.02, 0.01):
            out = pc.tost("tied", [d] * n, M)
            assert out.lower.fpr == out.upper.fpr == float(exact), (n, d)
    assert _exact_tied_fpr(3) == 0 and _exact_tied_fpr(8) == Fraction(8, 256)


def test_a_symmetric_all_tied_input_gives_equal_halves():
    out = pc.tost("sym", [0.025] * 3, 0.05)  # halves 0.075 and 0.025: the same flips
    assert out.lower.fpr == out.upper.fpr == 0.0


def test_a_degenerate_upper_half_reads_not_met():
    """Ruling 9a reads a zero-variance sample by its common value for NON-INFERIORITY bars only; it
    is not extended to the upper half (fail closed until A+B rule): all-tied is never EQUIVALENT."""
    for d in (0.0, 0.01, -0.01, -1.5 * M):
        out = pc.tost("tied", [d] * 8, M)
        assert out.upper.degenerate and not out.upper.met and not out.equivalent
        assert out.non_inferior is (d + M > 0) and out.lower.met is (d + M > 0)
    spread = pc.tost("tight", E, M)  # a spread sample is untouched
    assert spread.equivalent and not spread.degenerate


@pytest.mark.parametrize(
    "line",
    [
        "margin: 2026-12-31 (owed)",
        "margin: 2026/12/31",
        "margin: 0",
        "margin: 0.0 accuracy",
        "margin: -0.03",
        "margin: delta_NI = -0.03",
        "margin: delta_NI = 0",
        "margin: 31 Dec 2026",  # r3 lens A: a date in words
        "margin: 1e-3",  # r3 lens B: an exponent is not read as its mantissa
    ],
)
def test_a_margin_line_that_is_a_date_zero_or_negative_reds(tmp_path, line):
    """B6: the value is a positive number, not a date."""
    assert "R-MARGIN" in _codes(tmp_path, f"Equivalence by TOST.\n{line}\n")


@pytest.mark.parametrize("line", ["margin: +0.03", "margin: 0.03.", "margin: 2 items"])
def test_a_positive_margin_stays_green(tmp_path, line):
    assert not _codes(tmp_path, f"Equivalence by TOST.\n{line}\n")
