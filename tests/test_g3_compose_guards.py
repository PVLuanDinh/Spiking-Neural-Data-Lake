"""G3's composite-only guards for G2 amendment 2.19, the `compose` kind (docs PR 92
bb85cc952; 2.19.7 items 2-3, 2.19.8 item 1). A compose problem opens only as Q through
`open_composite`, over exactly its own `parts`; never as a part, never through `open_problem`;
its spend never enters 2.7's baseline. The compose kind is not registered in this tree yet, so
a stand-in registered under a test id plays it (kind "compose", parts)."""

import types

import pytest

from snn_data_lake.growth import growth_loop as gl
from snn_data_lake.growth.growth_loop import BudgetValues, Ledger, LedgerError
from snn_data_lake.readout import taught_problems as tp

PARTS = ("ii.xor", "ii.twin")
CQ = "cq.test"


@pytest.fixture
def ledger(tmp_path, monkeypatch):
    monkeypatch.setattr(tp, "BETA", None)
    stand_in = types.SimpleNamespace(id=CQ, kind="compose", parts=PARTS)
    monkeypatch.setitem(tp.PROBLEMS, CQ, stand_in)
    return Ledger(tmp_path / "lake.bin", BudgetValues(first=52, beta=None))


def _lake(ledger):
    return ledger._path.read_bytes() if ledger._path.exists() else b""


def _solve(ledger, pid, units):
    ledger.record_spend(pid, units, units)
    ledger.record_attempt(pid, True)


def test_g1_compose_q_opens_over_exactly_its_parts(ledger):
    ledger.open_composite(CQ, [("ii.xor", 4), ("ii.twin", 4), (CQ, 8)])
    assert ledger.composite(CQ)["members"] == ["ii.xor", "ii.twin", CQ]


@pytest.mark.parametrize(
    "members",
    [
        [("ii.twin", 4), ("ii.xor", 4), (CQ, 8)],  # order differs from `parts`
        [("ii.xor", 4), ("c1d", 32), (CQ, 8)],  # another part
        [("ii.xor", 4), ("ii.twin", 4), ("c1d", 32), (CQ, 8)],  # an extra part
    ],
)
def test_g2_compose_q_over_other_parts_is_refused(ledger, members):
    before = _lake(ledger)
    with pytest.raises(LedgerError, match="COMPOSE_PARTS"):
        ledger.open_composite(CQ, members)
    assert _lake(ledger) == before


def test_g3_compose_id_as_a_part_is_refused(ledger):
    before = _lake(ledger)
    with pytest.raises(LedgerError, match="COMPOSE_AS_PART"):
        ledger.open_composite("c1d", [(CQ, 8), ("ii.twin", 4), ("c1d", 32)])
    assert _lake(ledger) == before


def test_g4_open_problem_refuses_a_compose_id_outside_a_composite(ledger):
    before = _lake(ledger)
    with pytest.raises(LedgerError, match="COMPOSE_SOLO"):
        ledger.open_problem(CQ, 8)
    with pytest.raises(LedgerError, match="COMPOSE_SOLO"):
        ledger.budget_for(CQ, 8)
    assert _lake(ledger) == before


def test_g5_open_problem_on_an_opened_compose_q_is_a_no_op(ledger):
    ledger.open_composite(CQ, [("ii.xor", 4), ("ii.twin", 4), (CQ, 8)])
    before = _lake(ledger)
    assert ledger.open_problem(CQ, 8).budget == 52
    assert _lake(ledger) == before


def test_g6_compose_spend_never_enters_the_baseline(ledger):
    ledger.open_composite(CQ, [("ii.xor", 4), ("ii.twin", 4), (CQ, 8)])
    _solve(ledger, "ii.xor", 45)
    _solve(ledger, "ii.twin", 18)
    _solve(ledger, CQ, 1)
    assert ledger.baseline() == 63  # the parts' spend only; Q's 1 unit is not counted


def test_g7_a_compose_q_alone_solved_is_not_a_positive_solve(tmp_path, monkeypatch):
    monkeypatch.setattr(tp, "BETA", None)
    monkeypatch.setitem(tp.PROBLEMS, CQ, types.SimpleNamespace(id=CQ, kind="compose", parts=PARTS))
    led = Ledger(tmp_path / "lake.bin", BudgetValues(first=52, beta=None))
    led.open_composite(CQ, [("ii.xor", 4), ("ii.twin", 4), (CQ, 8)])
    _solve(led, CQ, 1)
    assert not led._positive_solve_exists()


def test_g8_non_compose_ledgers_unchanged(ledger):
    """The guards read only compose ids: c1d as Q over two parts still opens (budget C1)."""
    ledger.open_composite("c1d", [("ii.xor", 4), ("ii.twin", 4), ("c1d", 32)])
    assert gl.Ledger.composite(ledger, "c1d")["members"][-1] == "c1d"
