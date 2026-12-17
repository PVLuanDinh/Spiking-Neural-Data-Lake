"""G10 rung 1: the generation stream and its fresh-start twin (instruments/generation_twin.py)."""

import pytest

from snn_data_lake.instruments import generation_twin as gt

STREAM = [[("ii.twin", 9900)], [("ii.twin", 9900)]]


def _run(tmp_path, mode, tag):
    return gt.run_stream(STREAM, mode, *gt._fixture(tmp_path, tag))


def test_carried_gets_cheaper_on_a_planted_repeat_and_the_amnesic_twin_does_not(tmp_path):
    carried, amnesic = _run(tmp_path, "CARRIED", "c"), _run(tmp_path, "AMNESIC", "a")
    c, a = gt.generation_cost(carried), gt.generation_cost(amnesic)
    assert c[0] == a[0]  # generation 0 is the same run
    assert c[1] < c[0] and a[1] == a[0]
    assert all(r["outcome"]["solved"] for r in carried + amnesic)


def test_fresh_learner_and_ledger_per_generation_only_in_amnesic(tmp_path):
    for mode, expected in (("CARRIED", 1), ("AMNESIC", 2)):
        make_learner, make_ledger, runner = gt._fixture(tmp_path, mode)
        made = {"learner": 0, "ledger": 0}

        def learner(make=make_learner, made=made):
            made["learner"] += 1
            return make()

        def ledger(g, make=make_ledger, made=made):
            made["ledger"] += 1
            return make(g)

        gt.run_stream(STREAM, mode, learner, ledger, runner)
        assert made == {"learner": expected, "ledger": expected}


def test_a_repeat_run_is_identical_and_an_unknown_mode_is_refused(tmp_path):
    assert _run(tmp_path, "CARRIED", "x") == _run(tmp_path, "CARRIED", "y")
    with pytest.raises(ValueError):
        _run(tmp_path, "FROZEN", "z")


def test_a_dropped_segment_is_counted(tmp_path):
    make_learner, make_ledger, _ = gt._fixture(tmp_path, "d")

    def runner(arm, _ledger):
        from snn_data_lake.growth.grown_code import GrownUnit

        arm._install((GrownUnit(0, (0.1,) * 52, 1.0, 12, 1, (0.0,) * len(arm.learner.responses)),))
        return {"solved": False}

    rows = gt.run_stream(STREAM, "CARRIED", make_learner, make_ledger, runner)
    assert [r["segment_dropped"] for r in rows] == [0, 1] and [r["size"] for r in rows] == [1, 1]


#: Measured 2026-12-05 from PR 35's run_stream at 4db463ef (before the between/bind hooks), on the
#: planted repeat [[("ii.twin", 9900)], [("ii.twin", 9900)]] over `_fixture`.
BASE_ROWS_SHA256 = {
    "CARRIED": "80a227171fead1bbc7ca782214c525887aacf8ef7f2524a579310a8e14cf12a5",
    "AMNESIC": "e07547bf0f48b72c9e04a49e3ae97311615e0f875ba35ee78dd937e197b0b5ba",
}


@pytest.mark.parametrize("mode", gt.MODES)
def test_red_hooks_left_none_keep_existing_runs_byte_identical(mode, tmp_path):
    import hashlib
    import json

    from snn_data_lake.instruments import growth_campaign as gc

    stream = [[("ii.twin", 9900)], [("ii.twin", 9900)]]
    rows = gt.run_stream(stream, mode, *gt._fixture(tmp_path, "d"))
    digest = hashlib.sha256(json.dumps(rows, sort_keys=True, default=str).encode()).hexdigest()
    assert digest == BASE_ROWS_SHA256[mode]
    same = gt.run_stream(
        stream,
        mode,
        *gt._fixture(tmp_path, "e"),
        between=lambda g, learner, ledger: (learner, ledger),
        bind=gc.ArmLearner,
    )
    assert same == rows
