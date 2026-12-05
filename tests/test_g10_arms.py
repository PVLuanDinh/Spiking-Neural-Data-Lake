"""G10 part (b) arm runners over the FIXTURE binder (instruments/g10_arms.py). No brain is built."""

import pytest

from snn_data_lake.infra import brain_native_selfbuild as sb
from snn_data_lake.instruments import g10_arms as ga

NAME, N, AT = "readout.learning_rate", 40, 12


@pytest.fixture
def ranges(monkeypatch):
    for k, v in ga.FIXTURE_RANGES.items():
        monkeypatch.setitem(sb._SETTINGS, k, v)


@pytest.fixture
def run(tmp_path, ranges):
    binder = ga.FixtureBinder(NAME, best=0.05, shifted=0.33, shift_at=AT)

    def go(arm, initial=ga.FIXTURE_INITIAL, **kw):
        return ga.run_arm(arm, N, binder, str(tmp_path / f"{arm}.bin"), initial, 2.0, 7, **kw)

    go.binder = binder
    return go


def _gap(run, rows, g):
    return abs(rows[g]["values"][NAME] - run.binder.best(g))


def test_red_planted_bad_value_rsi_recovers_frozen_stays(run):
    rsi, frozen = run("RSI"), run("FROZEN")
    assert _gap(run, rsi, AT - 1) < _gap(run, frozen, AT - 1)
    assert all(r["id"] is None and r["values"] == ga.FIXTURE_INITIAL for r in frozen)


def test_red_planted_shift_rsi_follows_after_a_lock_in_lag(run):
    rsi = run("RSI")
    assert _gap(run, rsi, N - 1) < _gap(run, rsi, AT)
    lag = next(r["generation"] for r in rsi[AT:] if r["kept"]) - AT
    assert lag > 3  # the greedy selector unlearns its old pick one rolled-back generation at a time


def test_finding_a_change_to_a_chooser_value_is_never_kept_by_a_same_generation_rule(run):
    rsi = run("RSI")
    own = [r for r in rsi if r["id"] and r["id"].split(":")[0] in ga.CHOOSER_VALUES]
    assert own and not any(r["kept"] for r in own)


def test_one_level_never_proposes_a_chooser_value(run):
    rows = run("ONE-LEVEL")
    assert all(r["id"].split(":")[0] == NAME for r in rows if r["id"])
    assert all(r["values"][k] == ga.FIXTURE_INITIAL[k] for r in rows for k in ga.CHOOSER_VALUES)


def test_knowledge_frozen_stops_learning_after_generation_0(run, tmp_path):
    rows = run("KNOWLEDGE-FROZEN")
    # with frozen weights the greedy selector repeats one proposal for ever after
    assert len({r["id"] for r in rows[1:]}) == 1


def test_shams_are_yoked_to_the_paired_rsi_step_sizes_and_need_it(run):
    rsi = run("RSI")
    sham, rand = run("SHAM-SELECT", yoke=rsi), run("SHAM-RANDOM", yoke=rsi)
    assert [r["step"] for r in sham] == [r["step"] for r in rand] == [r["step"] for r in rsi]
    assert all(r["id"].split(":")[0] == NAME for r in sham if r["id"])
    assert all(r["kept"] for r in rand if r["id"])  # no keep-or-revert
    assert not all(r["kept"] for r in sham if r["id"])  # the same rule as RSI
    with pytest.raises(ValueError):
        run("SHAM-SELECT")
    with pytest.raises(ValueError):
        run("RSI", yoke=rsi)


def test_tuned_fixed_holds_the_tuning_it_was_given(run):
    tuned = dict(ga.FIXTURE_INITIAL, **{NAME: 0.19})
    rows = run("TUNED-FIXED", initial=tuned)
    assert all(r["values"] == tuned for r in rows)


def test_every_change_and_revert_is_an_archive_row_and_a_rerun_is_identical(run, tmp_path):
    rsi = run("RSI")
    _, archive = sb.fold_settings(str(tmp_path / "RSI.bin"), ga.FIXTURE_INITIAL)
    tried = [r for r in rsi if r["id"]]
    assert len(archive) == len(tried) + sum(not r["kept"] for r in tried)
    again = ga.run_arm("RSI", N, run.binder, str(tmp_path / "b.bin"), ga.FIXTURE_INITIAL, 2.0, 7)
    assert again == rsi
