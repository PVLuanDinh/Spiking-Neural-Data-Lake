"""G9LIVE step 6 (DESIGN-G9-LIVE-HOME.md sections 3(c) and 6): the lent goal handle, RED 6, RED 9.

The `live_x` fixture is conftest.py's and the helpers are tests/g9live_support.py's (a persist
Brain built inside unarmed()); this file only adds the handle's tests. On the base head every test
here is RED at `Brain.lend_goal_handle` (AttributeError) or at the missing module.
"""

import os
import sys

import pytest
from g9live_support import NeverEqualStr, _journal_rows, _lake, _live_brain, unarmed

from snn_data_lake.growth import goal_handle
from snn_data_lake.growth.goal_handle import HANDLE_KINDS
from snn_data_lake.growth.learning_progress import GoalStore
from snn_data_lake.substrate import home

EVENT_KINDS = sorted(HANDLE_KINDS - {"sleep_save"})
LITERAL_KINDS = {
    "sleep_save",
    "sleep_bout",
    "sleep_verdict",
    "sleep_mask_prepared",
    "sleep_mask_commit",
    "retention_final",
}


def _disk_kinds(live_x, monkeypatch):
    """Kinds on the declared-live lake from a from-disk fold (cleared cache, unarmed)."""
    monkeypatch.setattr(home, "_LOG_CACHE", {})
    with unarmed():
        return [r["kind"] for r in GoalStore(_lake(live_x)).events()]


def test_the_lent_handle_is_two_doors_six_kinds_three_names(live_x, monkeypatch):
    """RED 6. RED on base: no Brain.lend_goal_handle. The public surface is exactly three names;
    problem-side names are absent; a traced GoalStore.append_event shows exactly two doors and
    exactly the six allow-listed kinds; the refusals are ValueErrors by name. CONTROL: each kind
    lands once in a from-disk fold. The lent handle is ONE cached object."""
    assert HANDLE_KINDS == LITERAL_KINDS and len(HANDLE_KINDS) == 6
    with _live_brain() as brain:
        handle = brain.lend_goal_handle()
        assert brain.lend_goal_handle() is handle
        assert handle._lock is brain._r2_lock
        names = {n for n in dir(type(handle)) if not n.startswith("_")}
        assert names == {"record_event", "record_sleep_save", "events"}
        for absent in ("open_problem", "record_units", "known_unit", "next_batch_id"):
            assert not hasattr(handle, absent)
        doors, kinds = set(), []
        real = GoalStore.append_event

        def traced(self, row):
            doors.add(sys._getframe(2).f_code.co_name)  # append_event <- _append_raw <- the door
            kinds.append(row["kind"])
            return real(self, row)

        with monkeypatch.context() as m:
            m.setattr(GoalStore, "append_event", traced)
            for kind in EVENT_KINDS:
                handle.record_event({"kind": kind, "n": 1})
            handle.record_sleep_save({"problem_id": "p", "unit_ids": [0]})
        assert doors == {"record_event", "record_sleep_save"}
        assert kinds == [*EVENT_KINDS, "sleep_save"] and set(kinds) == LITERAL_KINDS
        size = os.path.getsize(_lake(live_x))
        bad_rows = [{"kind": k} for k in ("posed_problem", "create", "lp", "outcome", "sleep_save")]
        for bad in [*bad_rows, {"n": 1}, "not a dict", None]:
            with pytest.raises(ValueError, match="record_event takes kinds"):
                handle.record_event(bad)
        with pytest.raises(ValueError, match="without 'kind'"):
            handle.record_sleep_save({"kind": "sleep_bout"})
        assert os.path.getsize(_lake(live_x)) == size
        assert sorted(_disk_kinds(live_x, monkeypatch)) == sorted(LITERAL_KINDS)
        assert sorted(r["kind"] for r in handle.events()) == sorted(LITERAL_KINDS)


class _LyingDict(dict):
    """A dict whose get() reports an allowed kind while its real items say another."""

    def get(self, key, default=None):
        return "sleep_bout"


def test_problem_and_unit_are_refused_by_name_through_the_handle(live_x, tmp_path, monkeypatch):
    """RED 9. RED on base: no handle. record_event with "problem" or "unit" and a record_sleep_save
    payload whose "kind" is either raise ValueError naming it (the record_sleep_save half is the
    Ledger's own kind refusal from step 1, RED 0); lake bytes unchanged in all four. Also the two
    check-then-copy inputs (review defects A and B): a list-of-pairs payload on record_sleep_save
    and a dict whose get() lies on record_event; a from-disk read-back shows NO problem or unit
    row was written. NOTE: the list-of-pairs leg stays green without the handle's own code (the
    Ledger below refuses it): it is a CONTROL of that layer; the lying-dict leg is the handle's.
    CONTROL: a caller-built Ledger on an ISOLATED home writes a problem row and a unit row (its
    own open_problem / record_units) and reads them back, so the kinds are writable by their
    proper owner and refused only at the handle."""
    from snn_data_lake.growth.growth_loop import BudgetValues, Ledger

    with _live_brain() as brain:
        handle = brain.lend_goal_handle()
        size = os.path.getsize(_lake(live_x))
        for kind in ("problem", "unit"):
            with pytest.raises(ValueError, match=f"got '{kind}'"):
                handle.record_event({"kind": kind, "problem_id": "p"})
            with pytest.raises(ValueError, match=f"got '{kind}'"):
                handle.record_sleep_save({"kind": kind, "problem_id": "p"})
            assert os.path.getsize(_lake(live_x)) == size
        with pytest.raises(ValueError, match="without 'kind'"):
            handle.record_sleep_save([("kind", "unit"), ("unit_id", 1)])
        with pytest.raises(ValueError, match="record_event takes kinds"):
            handle.record_event(_LyingDict(kind="problem", problem_id="p"))
        # DEFECT C1: a key that never equals "kind" beside the real one (a wire duplicate)
        with pytest.raises(ValueError, match="collide"):
            handle.record_event({"kind": "sleep_bout", NeverEqualStr("kind"): "unit"})
        with pytest.raises(ValueError, match="collide"):
            handle.record_sleep_save({NeverEqualStr("kind"): "problem"})
        assert os.path.getsize(_lake(live_x)) == size
        kinds = _disk_kinds(live_x, monkeypatch)
        assert "problem" not in kinds and "unit" not in kinds
    _journal_rows(tmp_path, spend=False)  # an isolated Ledger writes both kinds
    owner = Ledger(tmp_path / "scratch_isolated" / "lake.bin", BudgetValues(52, None))
    assert owner.problem_ids() == ["fx"]
    assert [u["unit_id"] for u in owner.units()] == [0]


class _CountingLock:
    """A re-entrant lock stand-in that counts acquisitions."""

    def __init__(self):
        self.entered = 0

    def __enter__(self):
        self.entered += 1
        return self

    def __exit__(self, *exc):
        return False


def test_every_door_and_the_read_take_the_owner_lock(tmp_path):
    """Review item 3 (test only). RED 6 shows the handle's lock IS the Brain's; this shows each of
    record_event, record_sleep_save and events ACQUIRES it (a handle that dropped `with
    self._lock` from any one would fail here). RED on base: no module."""
    from snn_data_lake.growth.goal_handle import GoalHandle
    from snn_data_lake.growth.growth_loop import BudgetValues, Ledger

    store = GoalStore(str(tmp_path / "lake.bin"), owner=True)
    lock = _CountingLock()
    view = Ledger._over_owner_store(store, BudgetValues(52, None))
    handle = GoalHandle(view, lock, lambda: None)
    handle.record_event({"kind": "sleep_bout", "n": 1})
    assert lock.entered == 1
    handle.record_sleep_save({"problem_id": "p"})
    assert lock.entered == 2
    handle.events()
    assert lock.entered == 3


def test_a_handle_whose_refusal_is_set_refuses_both_doors_but_reads(tmp_path):
    """The per-Brain writer flag gates both write doors by name; events() ignores it."""
    from snn_data_lake.growth.goal_handle import GoalHandle
    from snn_data_lake.growth.growth_loop import BudgetValues, Ledger

    store = GoalStore(str(tmp_path / "lake.bin"), owner=True)
    view = Ledger._over_owner_store(store, BudgetValues(52, None))
    flag = [True]
    handle = GoalHandle(view, _CountingLock(), lambda: None if flag[0] else "the stated reason")
    handle.record_event({"kind": "sleep_bout", "n": 1})
    flag[0] = False
    with pytest.raises(RuntimeError, match="G9_OWNER_LOCK_HELD: the stated reason"):
        handle.record_event({"kind": "sleep_bout", "n": 2})
    with pytest.raises(RuntimeError, match="G9_OWNER_LOCK_HELD: the stated reason"):
        handle.record_sleep_save({"problem_id": "p"})
    assert [r["n"] for r in handle.events()] == [1]


def test_a_non_persist_brain_lends_no_handle(live_x):
    """RED on base (no lend_goal_handle). A non-persist Brain has no owner lock or store, so it
    refuses by name instead of lending."""
    from snn_data_lake.engine.brain import make_brain
    from snn_data_lake.readout.posed_problem import PosedRefused

    with unarmed():
        brain = make_brain(seed=0, persist=False)
    try:
        with pytest.raises(PosedRefused, match="no goal handle"):
            brain.lend_goal_handle()
    finally:
        brain.close()


def test_the_goal_handle_self_check_runs():
    """RED on base (no module). The module's own main() (a throwaway lake) passes."""
    goal_handle.main()
