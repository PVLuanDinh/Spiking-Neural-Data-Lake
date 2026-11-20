"""G9LIVE RED 0 (DESIGN-G9-LIVE-HOME.md section 6): record_sleep_save refuses a "kind" key.

`Ledger.record_sleep_save` builds `{"kind": "sleep_save", **dict(payload)}`, so a payload carrying
"kind" overrides it and writes a raw "problem" or "unit" row past `record_event`'s door refusal.
Every lake here is pytest's tmp_path (an isolated home); the live home is never touched.
"""

import os

import pytest

from snn_data_lake.growth.growth_loop import BudgetValues, Ledger
from snn_data_lake.growth.learning_progress import GoalStore

VALUES = BudgetValues(first=52, beta=1.5, k_max=3)


@pytest.fixture(autouse=True)
def throwaway_home(tmp_path, monkeypatch):
    """Point NORD_HOME into the throwaway dir so no resolution can reach the live lake."""
    home = tmp_path / "throwaway_home"
    home.mkdir()
    monkeypatch.setenv("NORD_HOME", str(home))
    return home


def _kinds(lake):
    """Kinds of every non-goal row on the lake, read through a fresh GoalStore."""
    return [r["kind"] for r in GoalStore(str(lake)).events()]


@pytest.mark.parametrize("kind", ["problem", "unit", "sleep_save", "x"])
def test_record_sleep_save_refuses_a_payload_that_carries_a_kind(tmp_path, kind):
    """RED on base: the payload's "kind" overrides "sleep_save" and a raw row of that kind is
    WRITTEN (no raise, lake grows). Green after: ValueError, lake byte count unchanged."""
    lake = tmp_path / "lake.bin"
    ledger = Ledger(lake, VALUES)
    before = os.path.getsize(lake)
    payload = {"kind": kind, "problem_id": "p", "seq": 0, "op": "open"}
    with pytest.raises(ValueError, match="record_sleep_save takes a payload without 'kind'"):
        ledger.record_sleep_save(payload)
    assert os.path.getsize(lake) == before
    assert _kinds(lake) == []


def test_record_sleep_save_refusal_names_the_kind(tmp_path):
    """RED on base (nothing raises). The message carries the offending kind's repr."""
    ledger = Ledger(tmp_path / "lake.bin", VALUES)
    with pytest.raises(ValueError, match=r"got 'problem'"):
        ledger.record_sleep_save({"kind": "problem"})


def test_record_sleep_save_without_a_kind_still_lands_one_row(tmp_path):
    """CONTROL (green on base by design): a normal payload writes exactly one sleep_save row,
    so the refusal is the kind lock and not a broken fixture."""
    lake = tmp_path / "lake.bin"
    ledger = Ledger(lake, VALUES)
    ledger.record_sleep_save({"problem_id": "xor", "unit_ids": [0, 1]})
    assert _kinds(lake) == ["sleep_save"]
    rows = GoalStore(str(lake)).events()
    assert rows == [{"kind": "sleep_save", "problem_id": "xor", "unit_ids": [0, 1]}]
