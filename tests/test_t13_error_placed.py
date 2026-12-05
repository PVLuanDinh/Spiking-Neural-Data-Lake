"""One-grower T13: the error-directed candidate draw's fit-level benchmark (plan
one-grower-t13-error-placed-PLAN-DRAFT-1205.md, r2 frozen + amendment A). Mechanics only, on red
seeds (9900-9999) and hand-made rows: no dev, confirmatory or reserve seed is run here, and no
test asserts that any arm beats another on data (that is the dev block's and the block's job)."""

import pytest

torch = pytest.importorskip("torch")

from snn_data_lake.growth import candidate_lifecycle as lc  # noqa: E402
from snn_data_lake.growth.ng_snn import NGSNN  # noqa: E402
from snn_data_lake.instruments import growth_campaign as gc  # noqa: E402

SEED = 9950  # a red fixture seed (board line 59); nothing here is a reading
WIDTH, K, FINE = 16, 3, 0.2


def _fit(anchor=None, seed=SEED):
    X, y, _xt, _yt, inside = gc.t13_fixture(seed, width=WIDTH, k=K, fine=FINE, rows=120)
    model = NGSNN(l_max=12, eps_tol=0.0, T=15, device="cpu", seed=7)
    model.fit(X, y, anchor=anchor(inside) if anchor else None)
    return model


def test_the_default_draw_is_untouched_and_an_identity_move_changes_nothing():
    plain = _fit()
    same = _fit(lambda _inside: lambda _x, _e, _s: lambda Wp, _lam: Wp)
    for name in ("W", "b", "beta"):
        assert torch.equal(getattr(plain, name), getattr(same, name))
    assert plain.stop_ == "cap" and plain.candidates_drawn == same.candidates_drawn


class _Spy(gc.T13Anchor):
    def __call__(self, Xsel, Esel, Ssel):
        inner = super().__call__(Xsel, Esel, Ssel)
        self.seen = getattr(self, "seen", [])

        def move(Wp, lam):
            self.seen.append(Wp.clone())
            return inner(Wp, lam)

        return move


def test_the_uniform_draw_is_the_same_in_every_anchored_arm():
    draws = {}
    for arm in ("E", "S", "G", "S-cell", "O"):
        spy = {}

        def make(inside, arm=arm, spy=spy):
            spy["a"] = _Spy(arm, SEED, 0.5, inside, (WIDTH / 3.0) ** 0.5)
            return spy["a"]

        _fit(make)
        draws[arm] = spy["a"].seen
    n = min(len(v) for v in draws.values())
    assert n >= 9  # at least three blocks of three scales
    for arm, seen in draws.items():
        assert all(torch.equal(a, b) for a, b in zip(seen[:n], draws["E"][:n], strict=True)), arm


def _rows(n=40, units=3):
    g = torch.Generator().manual_seed(3)
    X = torch.rand(n, WIDTH, generator=g)
    E = torch.rand(n, 4, generator=g)
    S = torch.rand(n, units, generator=g)
    S[:5] = 0.0  # five rows no unit answers: the unclaimed bin
    return X, E, S


def _moved(arm, X, E, S, inside=None):
    chooser = gc.T13Anchor(arm, SEED, 0.5, inside or (lambda x: torch.arange(len(x)) < 10), 1.0)
    out = chooser(X, E, S)(torch.zeros(30, WIDTH), 1.0)
    return chooser, out


def test_s_reads_no_residual_and_g_reads_no_cell():
    X, E, S = _rows()
    other_e, other_s = E.flip(0) * 3.0, S.flip(1)
    assert torch.equal(_moved("S", X, E, S)[1], _moved("S", X, other_e, S)[1])
    assert not torch.equal(_moved("S-cell", X, E, S)[1], _moved("S-cell", X, other_e, S)[1])
    assert torch.equal(_moved("G", X, E, S)[1], _moved("G", X, E, other_s)[1])
    assert not torch.equal(_moved("G", X, E, S)[1], _moved("G", X, other_e, S)[1])


def test_the_accumulator_credits_every_fitted_row_exactly_once_and_keeps_its_sum():
    X, E, S = _rows()
    chooser, _ = _moved("E", X, E, S)
    credited, total = chooser.credited[0]
    assert credited == pytest.approx(total) and total > 0
    assert sum(chooser.acc.values()) == pytest.approx(float((E * E).sum()))
    assert -1 in chooser.acc  # the rows no unit answers are a cell of their own
    chooser(X, E, S)
    assert sum(chooser.acc.values()) == pytest.approx(2 * float((E * E).sum()))
    assert chooser.parents[0] == max(chooser.acc, key=lambda c: (chooser.acc[c], -c))


def test_the_oracle_anchors_only_inside_the_planted_cell():
    X, E, S = _rows()
    X[:10] = 0.9  # the planted rows, far from the rest
    X[10:] = X[10:] * 0.2
    _, out = _moved("O", X, E, S)
    toward = out / 0.5  # a = 0.5, lam = 1, norm = 1, u = 0: the unit vectors themselves
    want = X[0] - X.mean(dim=0)
    want = want / want.norm()
    assert torch.allclose(toward, want.expand_as(toward), atol=1e-5)


def _row(seed, arm, units, accuracy=0.99):
    return {
        "seed": seed,
        "arm": arm,
        "accuracy": accuracy,
        "cap": 800,
        "reach": {"0.95": units},
    }


def test_a_censored_run_scores_the_cap_plus_one_block():
    assert gc.t13_score(_row(1, "R", 12), 0.95)["score"] == 12
    lost = gc.t13_score(_row(1, "R", None), 0.95)
    assert (lost["solved"], lost["score"]) == (False, 801)


def _block(units_by_arm, accuracy=None):
    rows, seeds = [], range(8)
    for arm, units in units_by_arm.items():
        for s in seeds:
            n = units(s) if callable(units) else units
            acc = (accuracy or {}).get(arm, 0.99)
            rows.append(gc.t13_score(_row(s, arm, n, acc), 0.95))
    return rows


def test_the_readings_of_section_5_each_fire_on_a_planted_block():
    seeds = list(range(8))
    base = {"R": lambda s: 40 + s % 3, "S": lambda s: 40 + (s + 1) % 3, "S-cell": 38}
    met = _block({**base, "E": lambda s: 20 + s % 2, "G": lambda s: 30 + s % 2, "O": 15})
    assert gc.t13_reading(met, seeds)["reading"].startswith("MET")
    g_wins = _block({**base, "E": lambda s: 30 + s % 2, "G": lambda s: 30 + (s + 1) % 2, "O": 15})
    assert gc.t13_reading(g_wins, seeds)["reading"].startswith("residual-weighted anchoring")
    only_data = _block(
        {
            "R": lambda s: 40 + s % 3,
            "S": lambda s: 30 + s % 2,
            "S-cell": 30,
            "E": lambda s: 30 + (s + 1) % 2,
            "G": lambda s: 30 + s % 2,
            "O": 15,
        }
    )
    assert gc.t13_reading(only_data, seeds)["reading"].startswith("anchoring on data helps")
    blind = _block({**base, "E": 20, "G": 30, "O": lambda s: 40 + s % 3})
    assert gc.t13_reading(blind, seeds)["reading"].startswith("REFUSED")
    harm = _block({**base, "E": lambda s: 60 + s % 2, "G": 30, "O": 15})
    assert gc.t13_reading(harm, seeds)["reading"] == "HARM"
    worse_acc = _block(
        {**base, "E": lambda s: 20 + s % 2, "G": lambda s: 30 + s % 2, "O": 15},
        accuracy={"E": 0.90},
    )
    assert gc.t13_reading(worse_acc, seeds)["reading"] == "HARM"
    unread = _block({**base, "R": lambda s: None if s < 3 else 40, "E": 20, "G": 30, "O": 15})
    assert gc.t13_reading(unread, seeds)["reading"].startswith("UNREAD")
    null = _block({**base, "E": lambda s: 40 + (s + 2) % 3, "G": lambda s: 41 - s % 3, "O": 15})
    assert gc.t13_reading(null, seeds)["reading"].startswith("NULL or INCONCLUSIVE")
    more_censored = _block(
        {**base, "E": lambda s: None if s == 0 else 5, "G": lambda s: 30 + s % 2, "O": 15}
    )
    assert not gc.t13_reading(more_censored, seeds)["reading"].startswith("MET")


def test_a_reading_refuses_a_block_with_a_seed_missing():
    rows = _block({a: 10 for a in gc.T13_ARMS})
    with pytest.raises(ValueError, match="not complete"):
        gc.t13_reading(rows[:-1], list(range(8)))
    with pytest.raises(ValueError, match="seed is missing"):
        gc.t13_beats({1: 1, 2: 2}, {1: 1, 3: 2})


def test_only_registered_t13_seeds_run_and_the_block_waits_for_the_values_line():
    gc.preflight_t13(gc.T13_DEV_SEEDS)
    assert gc.T13_DEV_SEEDS == tuple(range(9760, 9768))  # r4's board line 99 (plan section 16)
    for spent in (gc.T13_SPENT_SEEDS, [9752], [9759, SEED]):
        with pytest.raises(PermissionError, match="spent"):
            gc.preflight_t13(spent)
    gc.preflight_t13([SEED])
    assert gc.T13_VALUES is None
    for bad in (gc.T13_SEEDS, gc.T13_RESERVE_SEEDS, [gc.T13_SEEDS[0]]):
        with pytest.raises(PermissionError, match="values line"):
            gc.preflight_t13(bad)
    for bad in ([9000], [9440], [9700], [SEED, 9000]):
        with pytest.raises(PermissionError, match="registered blocks"):
            gc.preflight_t13(bad)
    assert set(gc.T13_DEV_SEEDS) <= gc.REGISTERED and gc.T13_SEEDS in gc.FAMILIES
    assert not set(gc.T13_DEV_SEEDS) & (set(gc.T13_SEEDS) | set(gc.T13_RESERVE_SEEDS))


def test_one_run_on_a_red_seed_gives_a_scorable_row_and_the_arms_share_the_fixture():
    r = gc.t13_run(SEED, "R", k=K, fine=FINE, width=WIDTH)
    e = gc.t13_run(SEED, "E", k=K, fine=FINE, a=0.25, width=WIDTH)
    assert r["stop"] in ("patience", "cap", "saturated") and r["units"] > 0
    assert set(r["reach"]) == {str(b) for b in gc.T13_BARS}
    assert e["blocks"] >= 1 and 0 <= e["parent_unclaimed"] <= e["blocks"]
    assert gc.t13_score(r, 0.90)["score"] <= r["cap"] + 1
    with pytest.raises(ValueError, match="a must be one of"):
        gc.t13_run(SEED, "E", k=K, fine=FINE, a=0.4, width=WIDTH)
    a = gc.t13_fixture(SEED, width=WIDTH, k=K, fine=FINE)
    b = gc.t13_fixture(SEED, width=WIDTH, k=K, fine=FINE)
    assert torch.equal(a[0], b[0]) and torch.equal(a[1], b[1])
    twin = gc.t13_fixture(SEED, width=WIDTH, k=K, fine=FINE, planted=False)
    assert int(a[1].max()) + 1 == K + 1 and int(twin[1].max()) + 1 == 2 * K


def test_the_sizing_rule_grows_with_the_sd_and_uses_the_upper_bound():
    assert gc.t13_size(0.5, 1.0) < gc.t13_size(1.0, 1.0) < gc.t13_size(2.0, 1.0)
    assert gc.t13_size(1.0, 1.0, power=0.8) < gc.t13_size(1.0, 1.0, power=0.93)
    assert gc.t13_size(1000.0, 1.0, limit=50) is None
    assert lc.draw_and_score.__defaults__ == (None,)


def _o(reach_by_seed, bar=0.99):
    return [{"seed": s, "reach": {str(bar): v}} for s, v in enumerate(reach_by_seed)]


def test_the_a_choice_ranks_censored_oracle_seeds_first_then_solved_mean_then_smaller_a():
    """Reviewer A's pin (r4 fold): a censored O seed counts before any mean (it tripped r3)."""
    planted = {
        0.1: _o([5, 5, 5, 5, 5, 5, 5, None]),  # lowest solved mean, one censored seed
        0.2: _o([20] * 8),
        0.25: _o([20] * 8),
    }
    assert gc.t13_choose_a(planted, 0.99) == 0.2  # fewer censored wins; the tie goes to the smaller
    planted[0.25] = _o([19] * 8)
    assert gc.t13_choose_a(planted, 0.99) == 0.25
    everywhere = {a: _o([None] * 8) for a in gc.T13_A_VALUES}
    assert gc.t13_choose_a(everywhere, 0.99) is None  # the candidate does not qualify
