"""Joined vs kept feed-only contrast (JOIN-CONTRAST-PREREG-DRAFT-1205.md r2): the reading's reds on
constructed per-seed scores only; no arm has run and no seed of a claimed block is read."""

import numpy as np
import pytest

from snn_data_lake.growth.feed_readout import ARMS, join_contrast_reading, permuted_row
from snn_data_lake.infra.paired_statistic import T_BAR

B_FEED = [0.50, 0.55, 0.45, 0.60, 0.50, 0.52, 0.48, 0.58]
A_FEED = [0.90, 0.85, 0.95, 0.90, 0.88, 0.92, 0.90, 0.86]


def _arm(b, a, stopped=None):
    stopped = stopped or [False] * len(b)
    return [(bi, ai, si) for bi, ai, si in zip(b, a, stopped, strict=True)]


LIFT = [0.10, 0.12, 0.09, 0.11, 0.13, 0.10, 0.08, 0.12]
LIFTED = [b + d for b, d in zip(B_FEED, LIFT, strict=True)]


def _scores(join_b, *, perm_b=None, rand_b=None, join_a=A_FEED, stopped=None):
    return {
        "FEED": _arm(B_FEED, A_FEED),
        "JOIN": _arm(join_b, join_a, stopped),
        "JOIN_RAND": _arm(B_FEED if rand_b is None else rand_b, A_FEED),
        "JOIN_PERM": _arm(B_FEED if perm_b is None else perm_b, A_FEED),
    }


def test_r1_a_planted_reuse_effect_reads_build():
    reading = join_contrast_reading(_scores(LIFTED), margin=0.05, bar=T_BAR)
    assert reading["verdict"] == "BUILD"
    assert all(reading[k].met for k in ("vs_FEED", "vs_JOIN_RAND", "vs_JOIN_PERM"))
    assert reading["guard"].met


def test_r2_a_planted_harm_fails_the_guard_whatever_the_primary():
    harmed = [a - 0.10 - 0.01 * i for i, a in enumerate(A_FEED)]
    reading = join_contrast_reading(_scores(LIFTED, join_a=harmed), margin=0.05, bar=T_BAR)
    assert not reading["guard"].met and reading["verdict"] == "NOT_MET"


def test_r3_identical_arms_read_not_met():
    reading = join_contrast_reading(_scores(B_FEED), margin=0.05, bar=T_BAR)
    assert reading["vs_FEED"].degenerate and not reading["vs_FEED"].met
    assert reading["guard"].met  # zero spread: all guard differences zero reads non-inferior
    assert reading["verdict"] == "NOT_MET"


def test_a_powered_tie_with_the_permuted_rows_reads_attribution_not_build():
    """D's amendment: JOIN beats FEED and JOIN_RAND, and the JOIN - JOIN_PERM contrast is not
    superior in a run powered for 0.05 -> "pool growth with code-aligned rows helps; inheritance
    not shown"."""
    jitter = [0.002, -0.001, 0.0, 0.001, -0.002, 0.001, 0.0, -0.001]
    near = [b + d for b, d in zip(LIFTED, jitter, strict=True)]
    reading = join_contrast_reading(_scores(LIFTED, perm_b=near), margin=0.05, bar=T_BAR)
    assert reading["mde_vs_JOIN_PERM"] <= 0.05 and reading["verdict"] == "ATTRIBUTION"


def test_an_unpowered_miss_against_the_permuted_rows_is_inconclusive():
    swing = [0.3, -0.3, 0.25, -0.25, 0.3, -0.3, 0.2, -0.2]
    noisy = [b + d for b, d in zip(LIFTED, swing, strict=True)]
    reading = join_contrast_reading(_scores(LIFTED, perm_b=noisy), margin=0.05, bar=T_BAR)
    assert reading["mde_vs_JOIN_PERM"] > 0.05 and reading["verdict"] == "INCONCLUSIVE"


def test_beating_feed_but_not_the_random_rows_is_not_met_more_units_not_these():
    reading = join_contrast_reading(_scores(LIFTED, rand_b=LIFTED), margin=0.05, bar=T_BAR)
    assert reading["vs_FEED"].met and not reading["vs_JOIN_RAND"].met
    assert reading["verdict"] == "NOT_MET" and reading["reason"] == "more units, not these units"


def test_a_seed_stopped_by_the_re_read_is_a_guard_failure_and_its_primary_is_read():
    stopped = [False] * 7 + [True]
    reading = join_contrast_reading(_scores(LIFTED, stopped=stopped), margin=0.05, bar=T_BAR)
    assert not reading["guard"].met and reading["vs_FEED"].met
    assert reading["verdict"] == "NOT_MET" and reading["stopped"] == 1


def test_the_reading_refuses_unpaired_or_malformed_scores():
    scores = _scores(LIFTED)
    with pytest.raises(ValueError, match="REFUSED"):
        join_contrast_reading(
            {k: v for k, v in scores.items() if k != "JOIN_PERM"}, margin=0.05, bar=T_BAR
        )
    with pytest.raises(ValueError, match="REFUSED"):
        join_contrast_reading(dict(scores, FEED=scores["FEED"][:7]), margin=0.05, bar=T_BAR)
    with pytest.raises(ValueError, match="REFUSED"):
        join_contrast_reading(dict(scores, FEED=[(1.5, 0.9, False)] * 8), margin=0.05, bar=T_BAR)
    assert set(ARMS) == {"FEED", "JOIN", "JOIN_RAND", "JOIN_PERM"}


def test_the_permuted_row_keeps_support_and_size():
    """JOIN_PERM: the same option (c) row permuted across the 52 live inputs; 52-63 stay zero."""
    row = np.zeros(64)
    row[:52] = np.linspace(-1.0, 1.0, 52)
    perm = permuted_row(row, 9901)
    assert perm.shape == (64,) and not np.any(perm[52:])
    assert np.array_equal(np.sort(perm[:52]), np.sort(row[:52])) and not np.array_equal(perm, row)
    assert np.array_equal(perm, permuted_row(row, 9901))  # deterministic from its seed


def test_the_seed_gate_admits_the_claimed_deciding_block_and_nothing_else():
    """Dated, named widening (prereg r2 item 8, reviewer D's blocker): 772000-772063 is admitted for
    the claimed deciding block; a seed outside the three named ranges still refuses."""
    from snn_data_lake.growth.feed_readout import _build_seed

    for seed in (9000, 9099, 9900, 9999, 772000, 772063):
        _build_seed(seed)
    for seed in (8999, 9100, 9899, 10000, 771999, 772064, 741000):
        with pytest.raises(ValueError, match="REFUSED"):
            _build_seed(seed)
