"""GAP4 build step 7: the CAP PRINTER and its planted check (PREREG-GAP4-STANDING-PROBLEM.r11 9.2a,
OPEN-9). Pure arithmetic: no data, no seed, no lake. Each test names the wrong implementation it
kills, with a one-line mutant. The plants carry cap values computed BY HAND (see PLANTS in
instruments/gap4_cap_printer.py); the literals below are those hand values, not read from it.
The value 28 is a HYPOTHESIS until the printer prints it: the pin at the end tests that claim and
its failure message is the printed value, which stands.
"""

import math

import pytest


def _cp():
    from snn_data_lake.instruments import gap4_cap_printer

    return gap4_cap_printer


def _const(value):
    return lambda p, df: value


def _shaped(p, df):
    return 1.0 + 10.0 / df if p == 0.95 else 99.0


# ---- the plants: known by hand ------------------------------------------------------------------
def test_plants_print_their_hand_values():
    """Kills any search that is off by one in n or in the stepping start. Mutant:
    `range(N_MIN + 1, ...)`. It does NOT kill a search that stops at BELOW the target instead of at
    or below (mutant: `<=` becomes `<` in search()): no plant lands on equality, each first
    passing n has a half-width strictly below 1/6 (0.1658, 0.1656, 0.1611, hand), so that mutant
    prints 12, 58 and 22 and survives. It is harmless on the real quantile, which is irrational, so
    equality cannot occur and the cap is the same either way (review C1). The registered word is
    "at or below" (r11 9.2 cap row, OPEN-9); an exact equality plant, decided in the reduced form
    3t <= sqrt(n - 1), would pin it and needs a source change that is not part of this fold."""
    cp = _cp()
    assert cp.search(_const(1.1))["cap"] == 12  # n - 1 >= 10.89 (hand)
    assert cp.search(_const(2.5))["cap"] == 58  # n - 1 >= 56.25 (hand)
    assert cp.search(_shaped)["cap"] == 22  # m = 21: 4.429 <= 4.583; m = 20: 4.5 > 4.472 (hand)
    assert cp.planted_check() == []


def test_the_search_returns_the_smallest_n_not_a_later_one():
    """Kills a search that returns the last or a larger n. Mutant: `return rows[-1]` after a full
    scan to a fixed bound."""
    cp = _cp()
    rows = cp.search(_const(1.1))["rows"]
    assert [ok for *_, ok in rows] == [False] * 10 + [True], "n = 2..11 fail, n = 12 passes (hand)"


# ---- the planted check goes RED when the formula is perturbed ------------------------------------
def test_population_ceiling_instead_of_sample_ceiling_is_red(monkeypatch):
    """Kills r5's literal ceiling (0.5 with no sqrt(n / (n - 1))), the 27 against 28 error the
    judge corrected. Mutant: `sample_sd_ceiling` returns SD_CEILING. Hand: plant 1 prints 11."""
    cp = _cp()
    monkeypatch.setattr(cp, "sample_sd_ceiling", lambda n: cp.SD_CEILING)
    assert cp.search(_const(1.1))["cap"] == 11
    failures = cp.planted_check()
    assert len(failures) >= 1 and "known by hand 12" in failures[0]


def test_degrees_of_freedom_n_instead_of_n_minus_1_is_red(monkeypatch):
    """Kills a quantile taken at n d.f. Mutant: `t_quantile(LEVEL, n)` in half_width_ceiling. Only
    the d.f.-shaped plant sees it (a constant table ignores d.f.): it prints 21, hand value 22."""
    cp = _cp()

    def wrong(n, t_quantile):
        return t_quantile(cp.LEVEL, n) * cp.sample_sd_ceiling(n) / math.sqrt(n)

    monkeypatch.setattr(cp, "half_width_ceiling", wrong)
    assert cp.search(_shaped)["cap"] == 21
    assert any("t = 1 + 10 / df" in f for f in cp.planted_check())


def test_wrong_quantile_level_is_red(monkeypatch):
    """Kills a wrong level (OPEN-3 and OPEN-5: one-sided .95 of t). Mutant: LEVEL = 0.975."""
    cp = _cp()
    monkeypatch.setattr(cp, "LEVEL", 0.975)
    failures = cp.planted_check()
    assert any("t = 1 + 10 / df" in f for f in failures), failures


def test_wrong_half_width_target_is_red(monkeypatch):
    """Kills a target other than 1/6 (OD-4). Mutant: HALF_WIDTH = 0.2; plant 1 then prints 9."""
    cp = _cp()
    monkeypatch.setattr(cp, "HALF_WIDTH", 0.2)
    assert cp.search(_const(1.1))["cap"] == 9  # n - 1 >= 7.5625 (hand)
    assert cp.planted_check() != []


def test_wrong_sd_ceiling_constant_is_red(monkeypatch):
    """Kills a ceiling other than 0.5. Mutant: SD_CEILING = 0.4 (the cap shrinks, so every plant
    prints less than its hand value)."""
    cp = _cp()
    monkeypatch.setattr(cp, "SD_CEILING", 0.4)
    assert len(cp.planted_check()) == 3


# ---- the search refuses, the printer halts ------------------------------------------------------
def test_a_search_with_no_answer_is_refused_not_returned(monkeypatch):
    """Kills a search that falls off the end and returns its last n as if it were a cap. Mutant:
    drop the raise after the loop."""
    cp = _cp()
    monkeypatch.setattr(cp, "N_LIMIT", 50)
    with pytest.raises(cp.CapSearchError):
        cp.search(_const(1.0e9))


def test_a_red_plant_halts_the_printer_before_any_cap_is_printed(monkeypatch, capsys):
    """Kills a printer that prints the cap beside a red planted check. Mutant: ignore the failures
    list in main(). The real quantile is replaced by a bomb, so the halt must come first."""
    cp = _cp()
    monkeypatch.setattr(cp, "SD_CEILING", 0.4)

    def bomb():
        raise AssertionError("the real search ran after a red plant")

    monkeypatch.setattr(cp, "default_t_quantile", bomb)
    assert cp.main() == 1
    out = capsys.readouterr().out
    assert "planted check RED" in out and "CAP per condition" not in out


# ---- reuse, and the registered value ------------------------------------------------------------
def test_the_quantile_is_the_existing_pool_selection_one():
    """Kills a second t-quantile implementation (P2). Mutant: a local bisection in the printer."""
    pytest.importorskip("torch")  # pool_selection pulls torch
    from snn_data_lake.instruments import pool_selection

    assert _cp().default_t_quantile() is pool_selection.t_quantile


def test_the_registered_cap_28_is_what_the_real_quantile_prints():
    """HYPOTHESIS pin (r11 9.2a: 28 stands only once printed). Hand and recalled tables, not read in
    a file: t(.95, 26) 1.706 and t(.95, 27) 1.703; n = 27 fails (5.118 > 5.099), n = 28 passes
    (5.109 <= 5.196). If this fails, the printed value stands and r11 9.2 is amended by the entry
    that contains no data (r11 9.2 'cap' row). Kills a printer that is right on plants and wrong on
    the real quantile (for example the p argument swapped with df)."""
    pytest.importorskip("torch")
    cp = _cp()
    result = cp.search(cp.default_t_quantile())
    assert result["cap"] == cp.REGISTERED_CAP == 28
    (n27, t27, lhs27, rhs27, ok27), (n28, t28, lhs28, rhs28, ok28) = result["rows"][-2:]
    assert (n27, ok27, n28, ok28) == (27, False, 28, True)
    assert abs(t27 - 1.706) < 1e-3 and abs(t28 - 1.703) < 1e-3
    assert lhs27 > rhs27 and lhs28 <= rhs28
    assert all(not ok for *_, ok in result["rows"][:-1]), "28 is the SMALLEST n"


def test_main_prints_the_cap_and_the_seed_total_per_condition(capsys):
    """The command line that prints the cap:
    PYTHONUTF8=1 PYTHONPATH=src python -m snn_data_lake.instruments.gap4_cap_printer
    Kills a printer that reports a cap without the per-condition seed sum. HYPOTHESIS values 28 and
    73 (17 + 28 + 28, hand-computed in r11 8.4)."""
    pytest.importorskip("torch")
    assert _cp().main() == 0
    out = capsys.readouterr().out
    assert "planted check GREEN" in out
    assert "CAP per condition (main = contingency): 28" in out
    assert "existence 17 + main 28 + contingency 28 = 73" in out
