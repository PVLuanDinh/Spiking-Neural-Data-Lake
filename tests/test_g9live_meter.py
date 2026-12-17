"""G9LIVE step 8 (DESIGN-G9-LIVE-HOME.md section 4): the meter branch asks the owner for the handle.

The no-handle branch stays READ-ONLY and fail-closed, with its own error name; the handle's
torn-frame refusal PROPAGATES under its own name. The two E2b pins
(test_canonical_adapter_ready.py, test_fcc_e2b_pieces.py) stay UNEDITED and cover the
consumed-by-record and concurrency legs.
"""

import os

import pytest
from test_canonical_adapter_ready import _bound_adapter
from test_fcc_e2b_pieces import _batch, _bind, _owner  # COUPLING: helpers of test_fcc_e2b_pieces

from snn_data_lake.growth.growth_loop import BudgetValues, Ledger, LedgerError
from snn_data_lake.growth.learning_progress import GoalStore
from snn_data_lake.instruments.joint_mask_search import Meter
from snn_data_lake.substrate import home


def _frozen(winner=(True,)):
    meter = Meter(None)
    meter.freeze(winner)
    return meter


def test_a_no_handle_metered_read_appends_nothing(tmp_path, monkeypatch):
    """RED ON BASE (the base's Ledger path APPENDS the row and goes on to read). A no-handle owner
    on an ISOLATED lake the test pre-creates (a new store writes the 8-byte magic, so without this
    'bytes unchanged' fails for the wrong reason): read_retention with no prior row raises
    G9_NO_GOAL_HANDLE, never the CONSUMED name, and the lake bytes are unchanged."""
    lake = tmp_path / "lake.bin"
    Ledger(lake, BudgetValues(first=52, beta=1.5))
    size = os.path.getsize(lake)
    monkeypatch.setattr(home, "knowledge_path", lambda: str(lake))
    adapter = _bound_adapter()
    with pytest.raises(LedgerError, match="G9_NO_GOAL_HANDLE") as err:
        adapter.read_retention(adapter.problem.id, meter=_frozen())
    assert "CONSUMED" not in str(err.value)
    assert os.path.getsize(lake) == size


class _Handle:
    """A stub owner handle: no rows; record_event raises `error` when given, else records."""

    def __init__(self, error=None):
        self.error, self.calls, self.rows = error, 0, []

    def events(self):
        return []

    def record_event(self, row):
        self.calls += 1
        if self.error is not None:
            raise self.error
        self.rows.append(row)


def _adapter_with(handle):
    adapter = _bound_adapter()
    adapter._engine_binding["owner"].lend_goal_handle = lambda: handle
    return adapter


def test_a_torn_frame_refusal_propagates_under_its_own_name_and_reads_nothing():
    """RED ON BASE (no handle path). G9_OWNER_STORE_TORN (a foreign in-flight frame) is a plain
    RuntimeError, NOT a LedgerError: the meter branch lets it propagate unchanged. For THIS task
    it reads nothing and appends nothing (the write-ahead was refused; the stub owner has no
    retention sets, so a read would have ended in a KeyError instead). It is NOT a promise that a
    caller can simply retry: see test_a_torn_refusal_inside_judge_spends_the_judgment."""
    torn = RuntimeError("G9_OWNER_STORE_TORN: a torn frame sits at the cursor")
    handle = _Handle(torn)
    adapter = _adapter_with(handle)
    with pytest.raises(RuntimeError, match="G9_OWNER_STORE_TORN") as err:
        adapter.read_retention(adapter.problem.id, meter=_frozen())
    assert err.value is torn and not isinstance(err.value, LedgerError)
    assert handle.calls == 1 and handle.rows == []


def test_the_handle_branch_writes_one_write_ahead_row_before_the_read():
    """RED ON BASE (no handle path). With a handle the row goes through handle.record_event once
    (kind retention_final, the problem, the frozen winner); the stub has no retention sets, so the
    read that follows the write-ahead ends in a KeyError."""
    handle = _Handle()
    adapter = _adapter_with(handle)
    with pytest.raises(KeyError):
        adapter.read_retention(adapter.problem.id, meter=_frozen())
    assert handle.rows == [
        {
            "kind": "retention_final",
            "problem_id": adapter.problem.id,
            "winner": [True],
            "consumed": True,
        }
    ]


def test_an_owner_whose_lend_goal_handle_is_none_takes_the_no_handle_branch(tmp_path, monkeypatch):
    """DRIVES THE PRODUCTION BRANCH (replaces a vacuous attribute check). The detection rule is
    `getattr(owner, "lend_goal_handle", None) is None`, so an attribute that EXISTS but is None is
    the no-handle branch too: read-only, refusing the append with G9_NO_GOAL_HANDLE and writing
    nothing. The other two cases are pinned by name elsewhere in this file: an owner WITHOUT the
    attribute by test_a_no_handle_metered_read_appends_nothing, an owner WITH a handle by
    test_the_handle_branch_writes_one_write_ahead_row."""
    lake = tmp_path / "lake.bin"
    Ledger(lake, BudgetValues(first=52, beta=1.5))
    size = os.path.getsize(lake)
    monkeypatch.setattr(home, "knowledge_path", lambda: str(lake))
    adapter = _bound_adapter()
    adapter._engine_binding["owner"].lend_goal_handle = None
    with pytest.raises(LedgerError, match="G9_NO_GOAL_HANDLE"):
        adapter.read_retention(adapter.problem.id, meter=_frozen())
    assert os.path.getsize(lake) == size


def test_a_torn_refusal_inside_judge_spends_the_judgment(monkeypatch):
    """DISCLOSED COST (Opus review, C2). JointMaskSearch's judge (SolvedMaskProblem.judge) sets
    `_judged = True` BEFORE its old-task loop. A G9_OWNER_STORE_TORN from the meter branch inside
    that loop therefore spends the judgment: nothing was consumed for the refused task, but a
    retry raises SelectionLeak ("judge read twice"), and with two old tasks the earlier task's
    row would already be consumed. Fail-closed (never two reads); no retry loop was added; the
    cross-process arbitration row is the fix. Pinned here with ONE old task (the only other
    registered problem is the twin): the torn refusal consumed no row, the retry is refused."""
    from snn_data_lake.instruments.joint_mask_search import SelectionLeak, SolvedMaskProblem

    with _owner() as (brain, _):
        _bind(brain, "ii.twin")
        adapter = _bind(brain)
        ledger, units, rows, ticket = _batch(brain, adapter)
        adapter.admit(units, rows, ticket)
        ledger.record_attempt(adapter.problem.id, adapter.attempt(1))
        problem = SolvedMaskProblem(adapter, ledger.ledger(adapter.problem.id))
        winner = tuple([1] * problem.n)
        meter = Meter(problem)
        meter.freeze(winner)
        handle = brain.lend_goal_handle()

        def torn(row):
            raise RuntimeError("G9_OWNER_STORE_TORN: a torn frame sits at the cursor")

        with monkeypatch.context() as patch:
            patch.setattr(handle, "record_event", torn)
            with pytest.raises(RuntimeError, match="G9_OWNER_STORE_TORN"):
                problem.judge(winner, meter=meter)
        assert [r for r in handle.events() if r["kind"] == "retention_final"] == []
        with pytest.raises(SelectionLeak, match="twice"):
            problem.judge(winner, meter=meter)


def test_a_foreign_append_between_two_metered_reads_is_seen_by_the_second(monkeypatch):
    """GREEN ON BASE by design (the base folded a fresh Ledger per read); it pins the OWNER store's
    catch_up now. Read A consumes (twin, (True,)); a plain GoalStore on the same file (another
    writer) then lands a retention_final row for (twin, (False,)); read B on a rebound adapter
    with winner (False,) is refused BY THAT FOREIGN RECORD, and the lent handle's events() holds
    both rows."""
    with _owner() as (brain, _):
        _bind(brain, "ii.twin")
        adapter = _bind(brain)
        rebound = _bind(brain, factory=brain._g9_actors["ii.xor"].factory)
        assert adapter.read_retention("ii.twin", meter=_frozen((True,)))
        foreign = {"kind": "retention_final", "problem_id": "ii.twin"}
        GoalStore(home.knowledge_path()).append_event(
            {**foreign, "winner": [False], "consumed": True}
        )
        with pytest.raises(LedgerError, match="G9_RETENTION_FINAL_CONSUMED"):
            rebound.read_retention("ii.twin", meter=_frozen((False,)))
        winners = sorted(
            tuple(r["winner"])
            for r in brain.lend_goal_handle().events()
            if r["kind"] == "retention_final"
        )
        assert winners == [(False,), (True,)]
