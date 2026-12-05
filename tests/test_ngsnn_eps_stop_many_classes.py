"""ENGINE FINDING (2026-12-05, reviewers A and B; found by one-grower T13's smoke): NGSNN.fit's
train-RMSE stop is the RMS error over ALL output elements. With one-hot targets over K categories
the EMPTY predictor (no unit, output zero) already scores sqrt(1 / K), which is below the engine's
default eps_tol 0.28 from K = 13 up, so the fit ends before one unit is grown.

The xfail below is the red owed on the one-grower owner list: it turns green (and, being strict,
fails the suite until this mark is removed) the day the stop is fixed. The fix is its own design:
it changes live growth and fingerprints. Nothing here changes the engine.

OWNER: the one-grower build thread (PR 23, claude/project-thread-sc86l2). EXPIRY: 2026-12-31
(reviewer A: no permanent quiet red). By then the stop is fixed under its own reviewed design, or
the date is renewed by a dated line with the reviewers' read; the last test goes red after it.
Live category count when written: K = 5 on the lake copy taken 2026-12-05, whose source file was
last written 2026-10-15 (the empty predictor scores 0.447, so the stop could not fire before growth
as of that day); K reaches 13 once 13 prototype ids exist."""

import datetime
import math

import pytest
import torch

from snn_data_lake.growth.ng_snn import NGSNN

EXPIRY = datetime.date(2026, 12, 31)
ENGINE_EPS = 0.28  # neurogenesis_engine's default, passed to every NGSNN it builds


def _separable(k, rows_per_class=40, width=64, seed=0):
    g = torch.Generator().manual_seed(seed)
    centers = torch.rand(k, width, generator=g) * 0.6 + 0.2
    y = torch.arange(k * rows_per_class) % k
    x = (centers[y] + torch.randn(len(y), width, generator=g) * 0.02).clamp(0.0, 1.0)
    return x, y


def test_the_arithmetic_of_the_empty_predictor():
    assert math.sqrt(1 / 12) > ENGINE_EPS > math.sqrt(1 / 13)


def test_twelve_classes_still_grow_at_the_engine_stop():
    x, y = _separable(12)
    model = NGSNN(l_max=None, eps_tol=ENGINE_EPS, T=15, device="cpu", seed=1)
    model.fit(x, y)
    assert model.W.shape[0] >= 1


@pytest.mark.xfail(
    strict=True, reason="engine finding 2026-12-05: the stop passes the empty predictor"
)
def test_thirteen_separable_classes_grow_at_least_one_unit():
    x, y = _separable(13)
    model = NGSNN(l_max=None, eps_tol=ENGINE_EPS, T=15, device="cpu", seed=1)
    model.fit(x, y)
    assert model.W.shape[0] >= 1, "the fit ended with no unit on a separable 13-class problem"


def test_the_expected_fail_has_not_outlived_its_expiry():
    assert datetime.date.today() <= EXPIRY, (
        "the eps-stop red is past its expiry: fix it or renew it"
    )
