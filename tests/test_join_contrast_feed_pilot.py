"""The FEED-only pilot slice driver (feed_readout.run_feed_pilot_seed) refuses to run without the
feed-column law. No brain is built here."""

import pytest

from snn_data_lake.growth import feed_readout as fr


def test_the_driver_refuses_without_the_feed_column_law():
    with pytest.raises(ValueError, match="REFUSED: the feed-column law"):
        fr.run_feed_pilot_seed(
            9950, feed_column=None, return_rows=lambda labels: [], problem_a=None, problem_b=None
        )


def test_the_grid_is_the_frozen_one_and_the_schedule_holds_every_attempt():
    from snn_data_lake.growth.growth_loop import A_MAX

    assert fr.PILOT_GRID == (25, 50, 100, 200, 400)
    assert fr.PILOT_ATTEMPTS >= -(-52 // fr.PILOT_BATCH) + A_MAX


def test_the_pilot_loop_is_posed_through_the_grower_at_the_pilot_batch():
    """One-grower T6b/T6c: the pilot builds no GrowthLoop itself; it poses A through
    Grower.over_ledger(...).pose_arm as BATCH9 at K_PRIMARY, whose batch is PILOT_BATCH."""
    import ast
    import inspect

    from snn_data_lake.growth.column_batch import K_PRIMARY
    from snn_data_lake.growth.grower import unit_batch

    assert unit_batch("BATCH9", K_PRIMARY) == fr.PILOT_BATCH
    tree = ast.parse(inspect.getsource(fr.run_feed_pilot_seed))
    calls = [
        getattr(c.func, "id", getattr(c.func, "attr", None))
        for c in ast.walk(tree)
        if isinstance(c, ast.Call)
    ]
    assert "GrowthLoop" not in calls and calls.count("pose_arm") == 1


def test_unit_sign_follows_grown_sources_batch_shape():
    signs = [fr.pilot_unit_sign(uid) for uid in range(2 * fr.PILOT_BATCH)]
    assert signs == ([1] * (fr.PILOT_BATCH - 1) + [-1]) * 2


def test_return_rows_start_at_zero_with_the_source_sign():
    rows = fr.zero_return_rows(["a", "b"])
    assert rows == [
        {"source": "a", "sign": 1, "weight": 0.0, "delay": 0},
        {"source": "b", "sign": 1, "weight": 0.0, "delay": 0},
    ]


SEEDS = tuple(range(9960, 9968))


def _rows(kind, witness=True, seeds=SEEDS):
    return [{"seed": s, "kind": kind, "lift_witness": witness} for s in seeds]


def test_the_screen_picks_the_first_candidate_with_capacity_and_a_witness_on_every_seed():
    assert fr.SCREEN_ORDER == ("c1d", "i.S0C1", "ac1d", "aii")
    rows = {"c1d": _rows("SEPARABLE"), "i.S0C1": _rows("CAPACITY"), "ac1d": _rows("CAPACITY")}
    assert fr.screen_pick(rows) == ("i.S0C1", False)
    one_off = _rows("CAPACITY")[:7] + [{"seed": 9967, "kind": "DATA", "lift_witness": False}]
    assert fr.screen_pick({"c1d": one_off, "ac1d": _rows("STATE+CAPACITY")}) == ("ac1d", True)
    assert fr.screen_pick({"c1d": _rows("STATE")}) == (None, False)  # STATE alone does not count
    assert fr.screen_pick({"c1d": _rows("CAPACITY", witness=False)}) == (None, False)
    assert fr.screen_pick({"ii.xor": _rows("CAPACITY")}) == (None, False)  # excluded as A


def test_the_screen_refuses_a_candidate_not_read_on_exactly_the_eight_seeds():
    with pytest.raises(ValueError, match="REFUSED"):
        fr.screen_pick({"c1d": _rows("CAPACITY", seeds=(9960, 9961, 9962))})
    with pytest.raises(ValueError, match="REFUSED"):
        fr.screen_pick({"c1d": _rows("CAPACITY", seeds=(*range(9960, 9967), 9000))})


def test_the_report_names_a_history_bound_candidate_without_calling_it_contradictory():
    report = fr.screen_report({"i.S0C1": _rows("DATA"), "c1d": _rows("DATA")})
    assert report["i.S0C1"]["note"] == "not readable without history through this reader"
    assert report["c1d"]["note"] is None
    assert report["c1d"]["kinds"] == ["DATA (history absent)"] * 8


def test_an_ineligible_row_is_a_row_with_its_reason_never_a_pick():
    rows = _rows("CAPACITY")[:7] + [
        {"seed": 9967, "kind": "INELIGIBLE", "lift_witness": False, "reason": "boom"}
    ]
    assert fr.screen_pick({"c1d": rows}) == (None, False)
    assert fr.screen_report({"c1d": rows})["c1d"]["kinds"][-1] == "INELIGIBLE"
