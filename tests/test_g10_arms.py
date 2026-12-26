"""G10 part (b) arm runners over the FIXTURE binder (instruments/g10_arms.py). No brain is built."""

import pytest

from snn_data_lake.infra import brain_native_selfbuild as sb
from snn_data_lake.instruments import g10_arms as ga

NAME, N, AT, W = "readout.learning_rate", 60, 20, 4


@pytest.fixture
def ranges(monkeypatch):
    for k, v in ga.FIXTURE_RANGES.items():
        monkeypatch.setitem(sb._SETTINGS, k, v)


@pytest.fixture
def run(tmp_path, ranges):
    binder = ga.FixtureBinder(NAME, best=0.05, shifted=0.33, shift_at=AT)

    def go(arm, initial=ga.FIXTURE_INITIAL, n=N, binder=binder, **kw):
        if arm in ga._TRIALS:
            kw = {"window": W, "margin": 0.0, "no_trial": {AT}, **kw}
        lake = tmp_path / f"{arm}-{len(list(tmp_path.iterdir()))}.bin"
        go.lake = str(lake)
        return ga.run_arm(arm, n, binder, go.lake, initial, 2.0, 7, **kw)

    return go


def _own(rows):
    return [r for r in rows if r["id"] and r["id"].split(":")[0] in ga.CHOOSER_VALUES]


def test_red_planted_bad_value_loop_recovers_frozen_stays(run):
    loop, frozen = run("LOOP"), run("FROZEN")
    assert loop[AT - 1]["cost"] < frozen[AT - 1]["cost"]
    assert all(r["id"] is None and r["values"] == ga.FIXTURE_INITIAL for r in frozen)


def test_red_planted_shift_loop_follows_after_a_lock_in_lag(run):
    loop = run("LOOP")
    assert loop[-1]["cost"] < loop[AT]["cost"]
    lag, flips = ga.lock_in(loop, AT)
    assert lag > 3  # the greedy selector unlearns its old pick one rolled-back generation at a time
    assert flips >= 0


def test_the_rung_2_loop_never_touches_its_own_values(run):
    rows = run("LOOP")
    assert not _own(rows)
    assert all(r["values"][k] == ga.FIXTURE_INITIAL[k] for r in rows for k in ga.CHOOSER_VALUES)


def test_a_chooser_value_trial_is_pending_then_judged_by_cost_over_the_window(run):
    rows = run("TWO-LEVEL")
    opened = [r["generation"] for r in _own(rows)]
    verdicts = {r["trial"]["opened"]: (r["generation"], r["trial"]) for r in rows if r["trial"]}
    assert opened and set(verdicts) <= set(opened)
    for o, (closed_at, t) in verdicts.items():
        assert rows[o]["kept"] is None and closed_at == o + W  # pending for the whole window
        before = sum(r["cost"] for r in rows[o - W : o]) / W
        after = sum(r["cost"] for r in rows[o + 1 : o + 1 + W]) / W
        assert t["gain"] == pytest.approx(before - after) and t["kept"] == (t["gain"] > 0.0)
        name = t["id"].split(":")[0]
        held = rows[closed_at]["values"][name] == rows[o]["after"]
        assert held == t["kept"]  # a failed trial is reverted, a kept one stands


def test_red_trials_never_overlap_and_never_span_the_shift(run):
    opened = [r["generation"] for r in _own(run("TWO-LEVEL"))]
    assert all(b - a > W for a, b in zip(opened, opened[1:], strict=False))
    assert not any(o - W <= AT <= o + W for o in opened)
    assert all(o >= W and o + W < N for o in opened)  # a full window on both sides


def test_red_a_pending_trial_gives_the_selector_no_reward(run, tmp_path):
    binder = ga.FixtureBinder(
        NAME, best=ga.FIXTURE_INITIAL[NAME]
    )  # nothing to gain: no brain change kept
    rows = run("TWO-LEVEL", n=W + 1, binder=binder)  # one trial can open at W, none can close
    assert (
        len(_own(rows)) == 0
    )  # ... and a trial that could not close inside the run is never opened
    rows = run("TWO-LEVEL", n=2 * W + 1, binder=binder)
    (trial,) = _own(rows)
    assert (
        trial["kept"] is None and rows[-1]["trial"]["kept"] is False
    )  # no gain: reverted at the close
    assert rows[-1]["values"] == ga.FIXTURE_INITIAL


def test_the_chooser_sham_trials_random_values_by_the_same_rule(run):
    rows = run("CHOOSER-SHAM")
    assert _own(rows) and all(
        r["trial"]["kept"] == (r["trial"]["gain"] > 0.0) for r in rows if r["trial"]
    )
    opened = [r["generation"] for r in _own(rows)]
    assert all(b - a > W for a, b in zip(opened, opened[1:], strict=False))


def test_knowledge_frozen_stops_learning_after_generation_0(run):
    rows = run("KNOWLEDGE-FROZEN")
    assert (
        len({r["id"] for r in rows[1:-1]}) == 1
    )  # frozen weights: the greedy pick never changes again


def test_shams_take_the_paired_runs_step_sizes(run):
    two = run("TWO-LEVEL")
    sham, rand = run("SHAM-SELECT", yoke=two), run("SHAM-RANDOM", yoke=two)
    assert [r["step"] for r in sham] == [r["step"] for r in rand] == [r["step"] for r in two]
    assert not _own(sham) and not _own(rand)
    assert all(r["kept"] for r in rand if r["id"])  # no keep-or-revert
    assert not all(r["kept"] for r in sham if r["id"])  # the same rule as the loop
    unyoked = run("SHAM-SELECT")  # paired with LOOP, whose step size never moves
    assert {r["step"] for r in unyoked} == {ga.FIXTURE_INITIAL["selfbuild.step_size"]}
    with pytest.raises(ValueError):
        run("LOOP", yoke=two)
    with pytest.raises(ValueError):
        run("LOOP", window=W, margin=0.0)
    with pytest.raises(ValueError):
        run("TWO-LEVEL", window=None, margin=None)


def test_tuned_fixed_holds_the_tuning_it_was_given(run):
    tuned = dict(ga.FIXTURE_INITIAL, **{NAME: 0.19})
    assert all(r["values"] == tuned for r in run("TUNED-FIXED", initial=tuned))


def test_every_change_and_revert_is_an_archive_row_and_a_rerun_is_identical(run):
    rows = run("TWO-LEVEL")
    _, archive = sb.fold_settings(run.lake, ga.FIXTURE_INITIAL)
    tried = [r for r in rows if r["id"]]
    reverts = sum(r["kept"] is False for r in tried) + sum(
        1 for r in rows if r["trial"] and not r["trial"]["kept"]
    )
    assert len(archive) == len(tried) + reverts
    assert run("TWO-LEVEL") == rows


def test_lock_in_reads_lag_and_flips_and_the_selector_alternates_at_the_best_value(run):
    """Characterization for the reviewers' stationary check: once the planted best value is reached,
    every proposal is rolled back, so the greedy pick alternates each generation. Flips must be
    counted while a gain is still to be had, or any pinned count is exceeded."""
    stationary = ga.FixtureBinder(NAME, best=0.05)
    rows = run("LOOP", binder=stationary)
    lag, flips = ga.lock_in(rows, len(rows))
    arrived = next(r["generation"] for r in rows if r["cost"] < 1e-9)
    _, early = ga.lock_in(rows, arrived)
    assert lag is None and early <= 1 and flips > 10


def test_paying_share_under_planted_noise_is_read_only_while_a_gain_remains(run):
    """Reviewer B's lock-in check, on the fixture. The keep verdict is flipped at a planted rate;
    the selector still picks the paying move in most generations before the best value is reached,
    and a higher selector learning rate holds the pick no better (it follows the noise more)."""
    width = ga.FIXTURE_RANGES[NAME][1] - ga.FIXTURE_RANGES[NAME][0]
    seen = {}
    for lr in (0.02, 0.2):
        initial = dict(ga.FIXTURE_INITIAL, **{"selfbuild.select_lr": lr})
        noisy = ga.FixtureBinder(NAME, best=0.05, noise=0.2, seed=4)
        rows = run("LOOP", initial=initial, binder=noisy)
        seen[lr] = ga.paying_share(rows, noisy, initial, width)
    (n, share, flips), (n_fast, share_fast, _) = seen[0.02], seen[0.2]
    assert n > 16 and 0.75 <= share < 1 and flips >= 1  # noise cost generations; the pick held
    assert n_fast >= n and 0.75 <= share_fast <= share
    clean = ga.FixtureBinder(NAME, best=0.05)
    n0, share0, _ = ga.paying_share(run("LOOP", binder=clean), clean, ga.FIXTURE_INITIAL, width)
    assert n0 <= 16 and share0 >= 0.9


def test_red_sham_random_runs_the_same_with_its_keep_verdicts_recorded_or_not(run):
    """Pilot only: SHAM-RANDOM may ask the keep rule so its keep rate can be read; the verdict is
    recorded and never applied, so the trajectory is identical with the shadow on and off."""
    off, on = run("SHAM-RANDOM"), run("SHAM-RANDOM", shadow_keep=True)
    assert [{k: v for k, v in r.items() if k != "verdict"} for r in on] == off
    verdicts = [r["verdict"] for r in on if r["id"]]
    assert True in verdicts and False in verdicts and all(r["kept"] for r in on if r["id"])


def test_a_binder_is_told_the_entering_values_before_the_decision_is_written(run):
    class Told(ga.FixtureBinder):
        seen = []

        def begin(self, values, generation):
            self.seen.append((generation, dict(values), len(sb.fold_settings(run.lake)[1])))

    binder = Told(NAME, best=0.05)
    rows = run("LOOP", n=5, binder=binder)
    assert [g for g, _, _ in binder.seen] == [0, 1, 2, 3, 4]
    assert binder.seen[0][1:] == (ga.FIXTURE_INITIAL, 0)  # nothing written yet at generation 0
    assert all(v == r["values"] for (_, v, _), r in zip(binder.seen[1:], rows, strict=False))


def test_the_last_generation_makes_no_decision(run):
    for arm in ("LOOP", "SHAM-SELECT", "SHAM-RANDOM", "TWO-LEVEL"):
        rows = run(arm, n=12)
        assert rows[-1]["id"] is None and rows[-1]["kept"] is None and rows[-2]["id"]


def test_weight_spread_reads_the_selector_off_uniform(tmp_path, ranges):
    """Section 5's spread w (N31 E6'(9), N32 item 6): a learned arm's rows carry the selector's
    weights; the spread is max minus min per decision; it starts at 0 (uniform) and an arm with no
    selector reads None."""

    b = ga.FixtureBinder("readout.learning_rate", best=0.05, shifted=0.33, shift_at=8)
    init = ga.FIXTURE_INITIAL
    loop = ga.run_arm("LOOP", 14, b, str(tmp_path / "l.bin"), init, 2.0, 7)
    frozen = ga.run_arm("FROZEN", 14, b, str(tmp_path / "f.bin"), init, 2.0, 7)
    out = ga.weight_spread(loop, range(7, 13))
    assert set(out["per_decision"]) == set(range(7, 13))
    assert out["max"] == max(out["per_decision"].values()) > 0
    assert ga.weight_spread(frozen, range(7, 13)) is None
    flat = [dict(generation=g, weights=[0.5, 0.5, 0.5]) for g in range(3)]
    assert ga.weight_spread(flat, range(3)) == {
        "per_decision": {0: 0.0, 1: 0.0, 2: 0.0},
        "max": 0.0,
    }
