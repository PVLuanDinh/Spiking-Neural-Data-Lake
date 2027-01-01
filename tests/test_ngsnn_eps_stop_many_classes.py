"""ENGINE FINDING (2026-12-05, reviewers A and B; found by one-grower T13's smoke): NGSNN.fit's
train-RMSE stop is the RMS error over ALL output elements. With one-hot targets over K categories
the EMPTY predictor (no unit, output zero) already scores sqrt(1 / K), which is below the engine's
default eps_tol 0.28 from K = 13 up, so the fit ends before one unit is grown.

This is a stated LIMIT, not an owed repair (2027-01-01, growth-stop-eps-design-1205.md section 16): the
opt-in rule a3' that lifted it was not adopted and is removed, with its history kept there and in git. Below 13
categories a weaker form stays: the stop can also end a fit whose only unit answers the same on every row."""

import math

import pytest
import torch

from snn_data_lake.growth.ng_snn import NGSNN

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


def test_from_thirteen_classes_on_nothing_grows():
    x, y = _separable(13)
    model = NGSNN(l_max=None, eps_tol=ENGINE_EPS, T=15, device="cpu", seed=1)
    model.fit(x, y)
    assert model.W.shape[0] == 0


def _counts(counts, width=64, seed=0):
    g = torch.Generator().manual_seed(seed)
    centers = torch.rand(len(counts), width, generator=g) * 0.6 + 0.2
    y = torch.cat([torch.full((n,), i) for i, n in enumerate(counts)])
    x = (centers[y] + torch.randn(len(y), width, generator=g) * 0.02).clamp(0.0, 1.0)
    order = torch.randperm(len(y), generator=g)
    return x[order], y[order]


@pytest.mark.parametrize("counts", [[380, 20], [320, 20, 20, 20, 20]])
def test_no_stop_before_the_first_unit_below_thirteen(counts):
    x, y = _counts(counts)
    model = NGSNN(l_max=None, eps_tol=ENGINE_EPS, T=15, device="cpu", seed=1)
    model.fit(x, y)
    assert model.W.shape[0] >= 1


@pytest.mark.parametrize("counts", [[380, 20], [320, 20, 20, 20, 20]])
def test_the_stop_ends_on_a_net_whose_only_unit_is_constant(counts):
    """The fault of note r3 section 10.3, pinned as part of the limit."""
    x, y = _counts(counts)
    w0, b0 = torch.zeros(1, 64), torch.full((1,), 5.0)
    probe = NGSNN(T=15, device="cpu")
    rates = probe._rates(x, w0, b0)
    assert bool((rates == rates[0]).all())  # the seeded unit is constant on every row
    model = NGSNN(l_max=None, eps_tol=ENGINE_EPS, T=15, device="cpu", seed=1)
    model.fit(x, y, init_W=w0, init_b=b0)
    assert int(model.W.shape[0]) - model.n_seeded == 0
