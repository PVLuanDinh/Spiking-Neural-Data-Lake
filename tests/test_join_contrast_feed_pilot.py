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


def test_unit_sign_follows_grown_sources_batch_shape():
    signs = [fr.pilot_unit_sign(uid) for uid in range(2 * fr.PILOT_BATCH)]
    assert signs == ([1] * (fr.PILOT_BATCH - 1) + [-1]) * 2


def test_return_rows_start_at_zero_with_the_source_sign():
    rows = fr.zero_return_rows(["a", "b"])
    assert rows == [
        {"source": "a", "sign": 1, "weight": 0.0, "delay": 0},
        {"source": "b", "sign": 1, "weight": 0.0, "delay": 0},
    ]
