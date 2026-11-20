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


class _ShiftyMapping:
    """Its membership test says no 'kind', but its keys (read once, by dict()) include it."""

    def __contains__(self, key):
        return False

    def keys(self):
        return ["problem_id", "kind"]

    def __getitem__(self, key):
        return {"problem_id": "p", "kind": "unit"}[key]


@pytest.mark.parametrize(
    "payload",
    [
        [("kind", "unit"), ("unit_id", 1)],  # a list of pairs: `"kind" in payload` is False
        _ShiftyMapping(),  # the check and the copy disagree about the keys
    ],
    ids=["list_of_pairs", "shifty_mapping"],
)
def test_record_sleep_save_checks_the_copy_it_writes(tmp_path, payload):
    """DEFECT A (review of steps 5-6). RED before the snapshot fix: the membership test passes on
    the original while dict() then lets 'unit' override 'sleep_save', writing a raw unit row.
    The payload is copied FIRST and the check and the row use that copy."""
    lake = tmp_path / "lake.bin"
    ledger = Ledger(lake, VALUES)
    before = os.path.getsize(lake)
    with pytest.raises(ValueError, match="without 'kind'"):
        ledger.record_sleep_save(payload)
    assert os.path.getsize(lake) == before and _kinds(lake) == []


def test_record_event_checks_the_copy_it_writes(tmp_path):
    """DEFECT B's Ledger half: a dict subclass whose get() lies passed the kind check and was then
    written as itself (dict(row) reads the real items). The row is copied FIRST."""

    class Lying(dict):
        def get(self, key, default=None):
            return "sleep_bout"

    lake = tmp_path / "lake.bin"
    ledger = Ledger(lake, VALUES)
    before = os.path.getsize(lake)
    with pytest.raises(ValueError, match="takes another owner's row"):
        ledger.record_event(Lying(kind="problem", problem_id="p"))
    assert os.path.getsize(lake) == before and _kinds(lake) == []


def test_goal_store_append_event_checks_the_copy_it_writes(tmp_path):
    """DEFECT B's GoalStore half: a lying get() must not carry a goal kind past the refusal."""

    class Lying(dict):
        def get(self, key, default=None):
            return "sleep_bout"

    lake = tmp_path / "lake.bin"
    store = GoalStore(str(lake))
    before = os.path.getsize(lake)
    with pytest.raises(ValueError, match="non-goal event row"):
        store.append_event(Lying(kind="create", goal_id=0))
    assert os.path.getsize(lake) == before


def test_a_key_that_never_equals_kind_cannot_write_a_second_kind_key(tmp_path):
    """DEFECT C1 (Opus review of steps 7-8). A str-subclass key that never equals "kind" survives
    every snapshot beside the real "kind"; json.dumps writes BOTH under one text and the fold's
    json.loads keeps the last: {"kind": "sleep_bout", K("kind"): "unit"} became a "unit" row. Judged
    AS THE FOLD SEES IT (encode, decode), the row is refused by name at every door and nothing is
    written. RED before the fix: no door refused it and the lake held a unit row."""
    from g9live_support import NeverEqualStr

    lake = tmp_path / "lake.bin"
    ledger = Ledger(lake, VALUES)
    before = os.path.getsize(lake)
    sneaky = {"kind": "sleep_bout", NeverEqualStr("kind"): "unit"}
    with pytest.raises(ValueError, match="collide"):
        ledger.record_event(dict(sneaky))
    with pytest.raises(ValueError, match="collide"):
        ledger.record_sleep_save({NeverEqualStr("kind"): "problem"})
    with pytest.raises(ValueError, match="collide"):
        GoalStore(str(lake)).append_event(dict(sneaky))
    assert os.path.getsize(lake) == before and _kinds(lake) == []


def test_a_kind_value_whose_text_is_a_goal_kind_is_judged_as_decoded(tmp_path):
    """DEFECT C1, the value half: a str subclass that never equals "create" but encodes as it
    passed the goal-kind refusal (`in` uses ==) and was written as a create row. The refusal now
    reads the DECODED kind."""
    from g9live_support import NeverEqualStr

    lake = tmp_path / "lake.bin"
    store = GoalStore(str(lake))
    before = os.path.getsize(lake)
    with pytest.raises(ValueError, match="non-goal event row"):
        store.append_event({"kind": NeverEqualStr("create"), "goal_id": 0})
    assert os.path.getsize(lake) == before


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
