"""ENGINE FINDING (2026-12-05, reviewers A and B; found by one-grower T13's smoke): NGSNN.fit's
train-RMSE stop is the RMS error over ALL output elements. With one-hot targets over K categories
the EMPTY predictor (no unit, output zero) already scores sqrt(1 / K), which is below the engine's
default eps_tol 0.28 from K = 13 up, so the fit ends before one unit is grown.

CLOSED by version 1 of growth-stop-eps-design-1205.md section 15: the standard stop is now a3'
(`ng_snn.STOP_RULE`), which cannot end a fit on the empty predictor. The strict expected-fail and
its date (2027-02-15) went with the fault; the test itself is unchanged. The old rule stays
selectable, for the tests that compare with numbers saved under it."""

import math

import pytest
import torch

from snn_data_lake.growth import ng_snn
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


def test_thirteen_separable_classes_grow_at_least_one_unit():
    x, y = _separable(13)
    model = NGSNN(l_max=None, eps_tol=ENGINE_EPS, T=15, device="cpu", seed=1)
    model.fit(x, y)
    assert model.W.shape[0] >= 1, "the fit ended with no unit on a separable 13-class problem"


def test_the_engine_grows_useful_units_at_fifteen_columns():
    """The living brain's newest record has 15 category columns (RESULT-STEP-C-1230.md: 721 fits
    there, no birth). Births alone prove nothing, so the units must also answer better than the
    commonest category."""
    from snn_data_lake.growth.neurogenesis_engine import NeurogenesisSelfImprove

    x, y = _separable(3)
    y = y + 12  # three categories, in turn, that carry the three highest of fifteen numbers
    grown = {}
    for rule in ("absolute", "a3"):
        with pytest.MonkeyPatch.context() as mp:
            if rule == "absolute":
                mp.setattr(ng_snn, "STOP_RULE", rule)
            eng = NeurogenesisSelfImprove(seed=1, device="cpu")
            for row, label in zip(x[:-30].tolist(), y[:-30].tolist(), strict=True):
                eng.observe(row, label)
                eng.tick()
        grown[rule] = eng
    assert grown["absolute"].grown_units == 0
    assert grown["a3"].grown_units >= 1
    # the engine predicts the NEXT category; the floor (always the commonest) is 1/3
    right = 0
    for row, label in zip(x[-30:].tolist(), y[-30:].tolist(), strict=True):
        right += grown["a3"].predict_next() == label
        grown["a3"].observe(row, label)
    assert right >= 20


# ---- a3 against the old rule, growth-stop-eps-design-1205.md r3 (reviewers A and B) ----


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


def test_a3_prime_does_not_stop_the_balanced_two_class_case_the_old_a3_stopped():
    """The finding (A+B 23:02Z): with m < 5 the un-amended a3 stopped where "absolute" did not (RMSE
    0.32 on a balanced 2-class target, centred ratio 0.64 < 0.7). Under a3' neither rule stops."""
    import torch

    from snn_data_lake.growth.ng_snn import NGSNN

    n = 100
    y = torch.tensor([i % 2 for i in range(n)])
    Y = torch.nn.functional.one_hot(y, 2).float()
    E = torch.full((n, 2), 0.32)
    yc = (Y - Y.mean(dim=0)).norm().item()
    assert E.norm().item() / yc < 0.7  # the centred condition alone would pass
    for rule in ("absolute", "a3"):
        m = NGSNN(eps_tol=0.28, device="cpu", stop_rule=rule)
        m.m = 2
        assert m._stop_reached(E, yc) is False, rule


def test_a3_prime_never_stops_where_absolute_does_not_for_m_2_to_20():
    """Property red over planted fits: for every m in 2..20 and residuals spanning both bars,
    a3' stopping implies "absolute" stopping."""
    import torch

    from snn_data_lake.growth.ng_snn import NGSNN

    g = torch.Generator().manual_seed(0)
    stops = only_absolute = 0
    for m in range(2, 21):
        y = torch.randint(0, m, (60,), generator=g)
        y[:m] = torch.arange(m)
        Y = torch.nn.functional.one_hot(y, m).float()
        yc = (Y - Y.mean(dim=0)).norm().item()
        rules = {}
        for rule in ("absolute", "a3"):
            rules[rule] = NGSNN(eps_tol=0.28, device="cpu", stop_rule=rule)
            rules[rule].m = m
        for k in range(200):
            scale = 0.02 + 0.6 * k / 200
            E = (Y - Y.mean(dim=0)) * scale + 0.01 * torch.randn(60, m, generator=g)
            if rules["a3"]._stop_reached(E, yc):
                stops += 1
                assert rules["absolute"]._stop_reached(E, yc), (m, scale)
            elif rules["absolute"]._stop_reached(E, yc):
                only_absolute += 1
        constant = Y - Y.mean(dim=0)  # the class-frequency predictor's residual (ratio 1)
        assert not rules["a3"]._stop_reached(constant, yc)
        only_absolute += rules["absolute"]._stop_reached(constant, yc)  # true from m = 13
    assert stops and only_absolute  # both directions exercised: the red is not vacuous
