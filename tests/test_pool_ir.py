"""POOL-IR delay-line controls (G1C-NEW PREREG-NEW.md section 4, frozen
555fe10d...20e8 (v26)): the harness-built Synapses controls on the origin/main
f93f94f9 KernelTick, the 0.02 / 80% trace rule and L_IR. Registered for
(T_in, lambda) = (1, 0.9) per v26 0a item 4, N = 256 (the cuts scale with N, PREREG 8b); seeds
SeedSequence([404|505, case, i]) as section 1b pins them.

RED FIRST: this file was written before instruments/pool_ir.py existed and failed on its import."""

import numpy as np
import pytest

from snn_data_lake.instruments import pool_ir as pi

SINGLE, TAPPED, SINGLE_DRIVEN, TAPPED_DRIVEN, SPARSE10, SPARSE4, SUB, RECURRENT = range(1, 9)


# ---- the pure rule (fast) ----------------------------------------------------------------------
def test_l_ir_is_the_consecutive_run_from_lag_one():
    assert pi.l_ir([1, 2, 3, 4, 5]) == 5
    assert pi.l_ir([5]) == 0  # a lone delay at lag 5 has no trace at lag 1
    assert pi.l_ir([]) == 0
    assert pi.l_ir([1, 2, 4]) == 2


def test_present_lags_needs_eighty_percent_of_the_impulses():
    four_of_five = [[3]] * 4 + [[]]
    three_of_five = [[3]] * 3 + [[], []]
    assert pi.present_lags(four_of_five) == [3]  # 4 / 5 = 0.8 counts
    assert pi.present_lags(three_of_five) == []


def test_trace_cut_is_two_percent_of_units():
    d = np.zeros(65)
    d[2], d[3] = 0.0195, 0.02  # 5 of 256 absent, 5.12 -> the cut is fractional: >= 0.02 present
    assert pi.trace_lags(d) == [3]


def test_sparse_counts_use_floor_half_up():
    assert pi.sparse_count(10, 256) == 10 and pi.sparse_count(4, 256) == 4
    assert pi.sparse_count(10, 102) == 4  # 10 * 102 / 256 = 3.98 -> floor(4.48) = 4
    assert pi.sparse_count(10, 120) == 5  # 4.69 -> floor(5.19) = 5
    assert pi.sparse_count(4, 512) == 8  # exactly 8.0 -> floor(8.5) = 8, not a half-to-even tie
    assert pi.sparse_count(10, 256 // 2 + 1) == 5  # 10 * 129 / 256 = 5.04 -> floor(5.54) = 5
    assert pi.sparse_count(1, 128) == 1  # 0.5 -> floor(1.0) = 1: Python's round(0.5) would give 0


def test_seeds_are_three_element_keys():
    a = pi.control_rng(404, SINGLE, 1).random(4)
    b = pi.control_rng(404, SINGLE, 1).random(4)
    c = pi.control_rng(404, SINGLE, 2).random(4)
    d = pi.control_rng(505, SINGLE, 1).random(4)
    assert np.array_equal(a, b) and not np.array_equal(a, c) and not np.array_equal(a, d)


# ---- the registered controls on the real KernelTick (slow, N = 256, R = 20) ---------------------
@pytest.fixture(scope="module")
def lags():
    return {case: pi.measure_case(case) for case in range(1, 9)}


def test_single_delay_reads_exactly_lag_five(lags):
    assert lags[SINGLE]["zero"] == [5]


def test_tapped_delay_reads_l_ir_five_and_nothing_after(lags):
    assert lags[TAPPED]["zero"] == [1, 2, 3, 4, 5] and pi.l_ir(lags[TAPPED]["zero"]) == 5


def test_driven_forms_read_the_same_sets(lags):
    assert lags[SINGLE_DRIVEN]["driven"] == [5]
    assert lags[TAPPED_DRIVEN]["driven"] == [1, 2, 3, 4, 5]


def test_sparse_impulses_bracket_the_cut(lags):
    assert lags[SPARSE10]["zero"] == [5]  # 10 / 256 = 0.039 present
    assert lags[SPARSE4]["zero"] == []  # 4 / 256 = 0.0156 absent


def test_subthreshold_charge_is_invisible_to_zero_drive_and_seen_when_driven(lags):
    assert lags[SUB]["zero"] == []
    assert lags[SUB]["driven"] and min(lags[SUB]["driven"]) >= 6


def test_recurrent_self_edge_red_fires_with_a_strict_superset(lags):
    assert set(lags[RECURRENT]["zero"]) > {
        5
    }  # a recurrent bank B re-fires: MORE lags than the lone delay


def test_no_impulse_twin_reads_zero_everywhere():
    assert float(pi.no_impulse_twin_curve(SINGLE).max()) == 0.0


def test_measurement_is_deterministic():
    assert pi.measure_case(SINGLE, n_impulses=3) == pi.measure_case(SINGLE, n_impulses=3)


# ---- reachable reds for the registered seeds, fraction and counts (reviewer-b #10990) ------
def test_registered_constants_are_the_frozen_values():
    assert (pi.CONTROL_DRIVE_TAG, pi.CONTROL_IMPULSE_TAG) == (404, 505)
    assert (pi.R, pi.RUN_FRACTION, pi.CUT, pi.FRAMES, pi.T_IN) == (20, 0.8, 0.02, 64, 1)
    assert (pi.SINGLE_DELAY, pi.TAPS, pi.SUB_WEIGHT) == (5, (1, 2, 3, 4, 5), 0.854)  # v26 0a item 4


def test_the_impulse_and_drive_masks_are_the_registered_draws():
    # computed here from the literal keys of PREREG section 1b, never from the module's constants
    for case, i in ((1, 1), (2, 3), (7, 20)):
        rng = np.random.default_rng(np.random.SeedSequence([505, case, i]))
        want_impulse = (rng.random(256) < 0.5).astype(float)
        got = pi._impulse(case, i, "bernoulli", 256)
        assert np.array_equal(got, want_impulse)
        rng = np.random.default_rng(np.random.SeedSequence([404, case, i]))
        want_drive = (rng.random((64, 256)) < 0.25).astype(float)
        assert np.array_equal(pi._drive(case, i, 256), want_drive)
    # the key order is [tag, case, i]: swapping case and i is a different draw
    swapped = np.random.default_rng(np.random.SeedSequence([505, 3, 2])).random(256) < 0.5
    assert not np.array_equal(pi._impulse(2, 3, "bernoulli", 256), swapped.astype(float))


def test_the_sparse_impulses_are_the_registered_exact_count_draws():
    for kind, count in ((10, 10), (4, 4)):
        rng = np.random.default_rng(np.random.SeedSequence([505, 5 if kind == 10 else 6, 2]))
        want = np.zeros(256)
        want[rng.choice(256, count, replace=False)] = 1.0
        got = pi._impulse(5 if kind == 10 else 6, 2, kind, 256)
        assert np.array_equal(got, want) and got.sum() == count


def test_the_eighty_percent_rule_at_twenty_impulses():
    sixteen = [[3]] * 16 + [[]] * 4
    fifteen = [[3]] * 15 + [[]] * 5
    assert pi.present_lags(sixteen) == [3]  # 16 / 20 = 0.8 counts
    assert pi.present_lags(fifteen) == []  # 15 / 20 = 0.75 does not


def test_the_no_impulse_twin_reads_zero_in_every_case_and_leg():
    for case in range(1, 9):
        for driven in (False, True):
            assert float(pi.no_impulse_twin_curve(case, driven=driven).max()) == 0.0, (case, driven)


def test_the_measured_spread_is_exposed_per_lag():
    spread = pi.measure_case_spread(SINGLE, n_impulses=4)
    zero = spread["zero"]
    assert set(zero) >= {5} and zero[5] == 4  # all four impulses show the lag-5 trace
    assert all(0 <= count <= 4 for count in zero.values())
