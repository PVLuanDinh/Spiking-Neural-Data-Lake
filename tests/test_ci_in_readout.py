"""G1C-NEW reference readout, Gate 1 and the pool-free known answers (PREREG-NEW.md
sections 1b, 3 and 5, frozen sha256 555fe10d...20e8 (v26)).

The known answers are registered to three decimals: the oracle's iid reading on
the TAG 242 plant at L_plant 2..9, the oracle control on the TAG 202 plant, and
Gate 1's positive control on TAG 101. A mismatch at three decimals is a harness
defect even if every reading has the registered MET / NOT MET direction.

RED FIRST: this file was written before instruments/ci_in_readout.py existed."""

import numpy as np
import pytest

from snn_data_lake.instruments import ci_in_readout as ro

TAG242 = [0.232, 0.139, 0.307, 0.827, 0.000, -0.096, -0.676, -0.269]
TAG202 = [21.921, 23.400, 28.405, 55.511, 59.903, 56.334, 58.843, 46.968]
GATE1_CONTROL = 15.167


def test_category_is_the_largest_group_lowest_index_on_a_tie():
    frame = np.zeros(700, dtype=int)
    assert ro.frame_category(frame) == 20  # an all-zero frame
    frame[35 * 3 : 35 * 3 + 4] = 1  # group 3 has 4 spikes
    frame[35 * 7 : 35 * 7 + 4] = 1  # group 7 ties with it
    assert ro.frame_category(frame) == 3


def test_ridge_misses_until_the_first_solve_and_is_fresh_per_call():
    cats = [3] * 100
    feats = np.ones((100, 1))
    assert ro.frame_accuracy(feats, cats) == pytest.approx(
        79 / 99
    )  # 20 predictions precede the solve
    assert ro.frame_accuracy(feats, cats) == ro.frame_accuracy(
        feats, cats
    )  # a fresh readout each call


def test_the_ridge_is_the_existing_reference_readout_not_a_copy():
    from snn_data_lake.instruments.memory_diagnostic import ReferenceReadout

    assert issubclass(ro.RoundedReadout, ReferenceReadout)  # P2: one mechanism
    # only predict() is overridden: the schedule, the penalty and the solve are the parent's
    assert ro.RoundedReadout._solve is ReferenceReadout._solve
    assert ro.RoundedReadout._penalty is ReferenceReadout._penalty
    readout = ro.RoundedReadout()
    readout.observe([1.0, 0.0], 0)  # one pair needs a second event to exist; builds x with the bias
    readout.observe([0.0, 1.0], 1)
    assert (
        readout._penalty()[-1, -1] == 0.0
    )  # the bias is unpenalized (hand check of the parent's rule)
    assert readout._penalty()[0, 0] == 1.0


def test_argmax_is_over_scores_rounded_to_nine_decimals_lowest_on_a_tie():
    assert ro.argmax_rounded(np.array([0.5, 0.5 + 1e-12, 0.1])) == 0  # sub-1e-9 noise is a tie
    assert ro.argmax_rounded(np.array([0.1, 0.5, 0.5])) == 1
    assert ro.argmax_rounded(np.array([0.5, 0.5 + 1e-6])) == 1


def test_paired_t_standard_deviation_zero_rule():
    assert ro.paired_t([0.0, 0.0, 0.0]) == 0.0
    assert ro.paired_t([0.1, 0.1, 0.1]) == float("inf")
    assert ro.paired_t([-0.1, -0.1]) == float("-inf")
    assert ro.paired_t([1.0, 2.0, 3.0]) == pytest.approx(2.0 / (1.0 / np.sqrt(3)))


def test_categories_are_drawn_before_anything_else_from_a_three_element_free_key():
    a = ro.plant_categories(202, 1, 3)
    b = ro.plant_categories(202, 1, 3)
    assert a == b and len(a) == 100
    assert all(a[t] == (a[t - 3] + 1) % 20 for t in range(3, 100))
    iid = ro.iid_categories(242, 1)
    assert len(iid) == 100 and iid != a


def test_gate1_control_recurrence():
    c = ro.gate1_control_categories(1)
    assert len(c) == 100 and all(c[t] == (c[t - 2] + 1) % 20 for t in range(2, 100))


def test_tag242_oracle_iid_known_answers_three_decimals():
    got = [round(ro.oracle_iid_t(L), 3) for L in range(2, 10)]
    assert got == TAG242
    assert all(not ro.t_met(t, 25) for t in got)  # every L reads NOT MET


def test_tag202_oracle_control_known_answers_three_decimals():
    got = [round(ro.oracle_control_t(L), 3) for L in range(2, 10)]
    assert got == TAG202
    assert all(ro.t_met(t, 25) for t in got)


def test_gate1_positive_control_known_answer():
    t = ro.gate1_control_t()
    assert round(t, 3) == GATE1_CONTROL and ro.t_met(t, 12)


# ---- fold of reviewer-b #11011 B2 and B4 --------------------------------------------------------
def test_the_rounded_argmax_is_what_predict_uses_not_the_parents_raw_argmax():
    from snn_data_lake.instruments.memory_diagnostic import ReferenceReadout

    for cls in (ro.RoundedReadout, ReferenceReadout):
        r = cls()
        r.x = np.array([1.0, 1.0])
        r.classes = (4, 9)
        r.w = np.array([[0.5, 0.5 + 1e-12], [0.0, 0.0]])  # scores .5 and .5 + 1e-12: a tie at 9 dp
        got = r.predict()
        assert got == (4 if cls is ro.RoundedReadout else 9)  # the registered change, and only that
    # a gap of 1e-7 is a real difference at 9 decimals: both pick the larger score
    r = ro.RoundedReadout()
    r.x = np.array([1.0, 1.0])
    r.classes = (4, 9)
    r.w = np.array([[0.5, 0.5 + 1e-7], [0.0, 0.0]])
    assert r.predict() == 9


def test_paired_t_delegates_to_the_existing_helper_and_keeps_only_the_infinity_rule_local():
    from snn_data_lake.instruments import paired_contrast as pc

    sample = [0.02, -0.01, 0.03, 0.0, 0.015, 0.011]
    assert ro.paired_t(sample) == pc.paired_t(sample)
    # equal values: the helper's variance is float fuzz (1e16 here), the registered rule is +/- inf
    assert ro.paired_t([0.1, 0.1, 0.1]) == float("inf")
    assert ro.paired_t([-0.1, -0.1]) == float("-inf")
    assert ro.paired_t([0.0, 0.0, 0.0]) == 0.0
