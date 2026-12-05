"""The FEED-only pilot slice driver (research/join_contrast_feed_pilot.py) refuses to run without
the feed-column law (B2, in debate). No brain is built here."""

import importlib.util
from pathlib import Path

import pytest

_PATH = Path(__file__).resolve().parents[1] / "research" / "join_contrast_feed_pilot.py"
_spec = importlib.util.spec_from_file_location("join_contrast_feed_pilot", _PATH)
pilot = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(pilot)


def test_the_driver_refuses_without_the_feed_column_law():
    with pytest.raises(ValueError, match="REFUSED: the feed-column law"):
        pilot.run_feed_seed(
            9950, feed_column=None, return_rows=lambda labels: [], problem_a=None, problem_b=None
        )


def test_the_grid_is_the_frozen_one_and_the_schedule_holds_every_attempt():
    from snn_data_lake.growth.growth_loop import A_MAX

    assert pilot.GRID == (25, 50, 100, 200, 400)
    assert pilot.ATTEMPTS >= -(-52 // pilot.BATCH) + A_MAX


def test_unit_sign_follows_grown_sources_batch_shape():
    signs = [pilot.unit_sign(uid) for uid in range(2 * pilot.BATCH)]
    assert signs == ([1] * (pilot.BATCH - 1) + [-1]) * 2


def test_return_rows_start_at_zero_with_the_source_sign():
    rows = pilot.zero_return_rows(["a", "b"])
    assert rows == [
        {"source": "a", "sign": 1, "weight": 0.0, "delay": 0},
        {"source": "b", "sign": 1, "weight": 0.0, "delay": 0},
    ]
