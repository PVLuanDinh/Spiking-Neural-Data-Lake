"""The owner-lent, path-free goal handle (G9LIVE step 6; DESIGN-G9-LIVE-HOME.md section 3(c)).

The Brain owns ONE owner-mode GoalStore and lends this narrow handle over a Ledger view of it:
two append doors (`record_event`, `record_sleep_save`) and one read (`events`), three public names.
There is no "problem" door and no "unit" door (owner D-581): the handle cannot write a seq, a
batch id or a unit id. The doors take the owner's re-entrant lock themselves, so lending never
depends on caller discipline. Nothing here names a lake path.
"""

import tempfile
import threading
from pathlib import Path

from snn_data_lake.growth.learning_progress import GoalStore, fold_view

#: SIX kinds, a closed allow-list. "sleep_save" is reachable only through `record_sleep_save`.
HANDLE_KINDS = frozenset(
    {
        "sleep_save",
        "sleep_bout",
        "sleep_verdict",
        "sleep_mask_prepared",
        "sleep_mask_commit",
        "retention_final",
    }
)
_EVENT_KINDS = HANDLE_KINDS - {"sleep_save"}


class GoalHandle:
    """Two append doors and one read over an owner-mode Ledger view; `lock` is the owner's RLock.

    NOTE: the cached handle does not itself re-check a closed R2 fault. The meter branch
    re-checks through `_require_engine`; any later caller must do the same."""

    def __init__(self, ledger, lock, refusal):
        self._ledger = ledger
        self._lock = lock
        # zero-arg callable: None when this owner may write, else the refusal text. Both write
        # doors consult it; events() does not.
        self._refusal = refusal

    # distinct-from: growth_loop.py -- the handle's own write-door check against the owner lock
    def _require_writer(self):
        # called under self._lock by both write doors; a loser is read-only (events() still reads)
        why = self._refusal()
        if why is not None:
            raise RuntimeError("G9_OWNER_LOCK_HELD: " + why)

    def record_event(self, row):
        """Append one row of the five non-"sleep_save" handle kinds; any other kind is refused."""
        row = fold_view(dict(row)) if isinstance(row, dict) else None  # SNAPSHOT, as the fold sees
        kind = row.get("kind") if row is not None else None
        if not isinstance(kind, str) or kind not in _EVENT_KINDS:
            raise ValueError(
                f"the goal handle's record_event takes kinds {sorted(_EVENT_KINDS)}, got {kind!r}"
            )
        with self._lock:
            self._require_writer()
            self._ledger.record_event(row)

    def record_sleep_save(self, payload):
        """Append one "sleep_save" row (the payload may not carry a "kind": the Ledger refuses it,
        step 1's lock, which also covers this door's RED 9 half).

        P3 DISPOSITION: EXEMPT (owner: the G9LIVE row; date 2026-11-20), awaiting the G6
        sleep-save carrier reroute onto this handle (GrowthLoop._attempt's write and
        instruments/sleep_mask_apply.py); that reroute row retires the dormancy. Until then this
        door is declared dormant here, not hidden."""
        with self._lock:
            self._require_writer()
            self._ledger.record_sleep_save(dict(payload))

    def events(self):
        """Rows of the kinds the Ledger does not fold (everything but "problem" and "unit")."""
        with self._lock:
            return self._ledger.events()


def main():
    """Self-check on a throwaway lake: the six kinds land once each, the refusals are by name."""
    from snn_data_lake.growth.growth_loop import BudgetValues, Ledger

    with tempfile.TemporaryDirectory() as d:
        store = GoalStore(str(Path(d) / "lake.bin"), owner=True)
        view = Ledger._over_owner_store(store, BudgetValues(52, None))
        handle = GoalHandle(view, threading.RLock(), lambda: None)
        assert {n for n in vars(GoalHandle) if not n.startswith("_")} == {
            "record_event",
            "record_sleep_save",
            "events",
        }
        for kind in sorted(_EVENT_KINDS):
            handle.record_event({"kind": kind, "n": 1})
        handle.record_sleep_save({"problem_id": "p", "unit_ids": [0]})
        assert sorted(r["kind"] for r in handle.events()) == sorted(HANDLE_KINDS)
        for bad in ("problem", "unit", "sleep_save", "posed_problem", "create", None):
            try:
                handle.record_event({"kind": bad})
            except ValueError:
                continue
            raise AssertionError(f"red: kind {bad!r} must be refused")
        loser = GoalHandle(view, threading.RLock(), lambda: "held elsewhere")
        doors = ((loser.record_event, {"kind": "sleep_bout"}), (loser.record_sleep_save, {}))
        for door, arg in doors:
            try:
                door(arg)
            except RuntimeError as exc:
                assert str(exc).startswith("G9_OWNER_LOCK_HELD: "), exc
                continue
            raise AssertionError("red: a loser's door must refuse by name")
        assert len(loser.events()) == len(HANDLE_KINDS)  # reads still work
    print("goal_handle: 6 kinds land once each, 2 doors + 1 read, problem/unit refused by name")


if __name__ == "__main__":
    main()
