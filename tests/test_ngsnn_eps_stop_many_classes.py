"""ENGINE FINDING (2026-12-05, reviewers A and B; found by one-grower T13's smoke): NGSNN.fit's
train-RMSE stop is the RMS error over ALL output elements. With one-hot targets over K categories
the EMPTY predictor (no unit, output zero) already scores sqrt(1 / K), which is below the engine's
default eps_tol 0.28 from K = 13 up, so the fit ends before one unit is grown.

The xfail below is the red owed on the one-grower owner list: it turns green (and, being strict,
fails the suite until this mark is removed) the day the stop is fixed. The fix is its own design:
it changes live growth and fingerprints. Nothing here changes the engine.

OWNER: the one-grower build thread (PR 23, claude/project-thread-sc86l2). EXPIRY: 2027-02-15
(was 2026-12-31; re-dated ONCE, 2026-12-23, reviewers A and B: adopt the opt-in a3 stop under its
own read, or say why not; the live category count is read again at the first live restart)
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

EXPIRY = datetime.date(2027, 2, 15)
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


# ---- opt-in (a3), growth-stop-eps-design-1205.md r3 (reviewers A and B): default unchanged ----


def _counts(counts, width=64, seed=0):
    g = torch.Generator().manual_seed(seed)
    centers = torch.rand(len(counts), width, generator=g) * 0.6 + 0.2
    y = torch.cat([torch.full((n,), i) for i, n in enumerate(counts)])
    x = (centers[y] + torch.randn(len(y), width, generator=g) * 0.02).clamp(0.0, 1.0)
    order = torch.randperm(len(y), generator=g)
    return x[order], y[order]


def test_a3_grows_on_thirteen_separable_classes():
    x, y = _separable(13)
    model = NGSNN(l_max=None, eps_tol=ENGINE_EPS, T=15, device="cpu", seed=1, stop_rule="a3")
    model.fit(x, y)
    assert model.W.shape[0] >= 1


@pytest.mark.parametrize("counts", [[380, 20], [320, 20, 20, 20, 20]])
def test_no_stop_before_the_first_unit_under_either_rule(counts):
    x, y = _counts(counts)
    for rule in ("absolute", "a3"):
        model = NGSNN(l_max=None, eps_tol=ENGINE_EPS, T=15, device="cpu", seed=1, stop_rule=rule)
        model.fit(x, y)
        assert model.W.shape[0] >= 1, rule


@pytest.mark.parametrize("counts", [[380, 20], [320, 20, 20, 20, 20]])
def test_a3_never_stops_on_a_net_whose_only_unit_is_constant_and_today_does(counts):
    """The PRESENT fault (note r3 section 10.3) is pinned on the default rule; (a3) removes it."""
    x, y = _counts(counts)
    w0, b0 = torch.zeros(1, 64), torch.full((1,), 5.0)
    probe = NGSNN(T=15, device="cpu")
    rates = probe._rates(x, w0, b0)
    assert bool((rates == rates[0]).all())  # the seeded unit is constant on every row
    grown = {}
    for rule in ("absolute", "a3"):
        model = NGSNN(l_max=None, eps_tol=ENGINE_EPS, T=15, device="cpu", seed=1, stop_rule=rule)
        model.fit(x, y, init_W=w0, init_b=b0)
        grown[rule] = int(model.W.shape[0]) - model.n_seeded
    assert grown["absolute"] == 0, "today's rule stops on the constant-only net (present fault)"
    assert grown["a3"] >= 1


def test_a3_is_identical_to_today_on_exactly_balanced_five_classes():
    x, y = _counts([40] * 5)
    got = {}
    for rule in ("absolute", "a3"):
        model = NGSNN(l_max=60, eps_tol=ENGINE_EPS, T=15, device="cpu", seed=1, stop_rule=rule)
        model.fit(x, y)
        got[rule] = model
    a, b = got["absolute"], got["a3"]
    assert a.W.shape[0] < 60, "the eps stop must be what ends this fit, or the red reads nothing"
    for name in ("W", "b", "beta"):
        assert torch.equal(getattr(a, name), getattr(b, name)), name


def test_an_unknown_stop_rule_is_refused():
    with pytest.raises(ValueError, match="stop_rule"):
        NGSNN(device="cpu", stop_rule="relative")
