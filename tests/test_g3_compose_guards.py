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


def test_g7_a_compose_q_solved_alone_still_needs_beta_for_a_plain_open(ledger):
    """Lens B (as-built read): 2.19.7 item 2 keeps compose spend out of the BASELINE only; a solved
    compose Q with positive spend still means a plain open needs beta (r0 of this red said the
    opposite;
    flipped on the lenses' ruling before any data)."""
    ledger.open_composite(CQ, [("ii.xor", 4), ("ii.twin", 4), (CQ, 8)])
    _solve(ledger, CQ, 1)
    assert ledger._positive_solve_exists() and ledger.baseline() is None
    with pytest.raises(ValueError, match="BETA is unset"):
        ledger.open_problem("c1d", 32)


def test_g8_non_compose_ledgers_unchanged(ledger):
    """The guards read only compose ids: c1d as Q over two parts still opens (budget C1)."""
    ledger.open_composite("c1d", [("ii.xor", 4), ("ii.twin", 4), ("c1d", 32)])
    assert gl.Ledger.composite(ledger, "c1d")["members"][-1] == "c1d"


def test_g9_new_teaching_on_a_compose_q_is_refused(ledger):
    """2.19.7 item 2: a compose problem has no G3 attempt and K does not apply."""
    ledger.open_composite(CQ, [("ii.xor", 4), ("ii.twin", 4), (CQ, 8)])
    before = _lake(ledger)
    with pytest.raises(LedgerError, match="COMPOSE_NO_ATTEMPT"):
        ledger.new_teaching(CQ)
    assert _lake(ledger) == before


def test_g10_no_growth_loop_runs_on_a_compose_q(ledger):
    with pytest.raises(LedgerError, match="COMPOSE_NO_ATTEMPT"):
        gl.GrowthLoop(None, CQ, ledger, None, 9, admission=None, resolve_problem=None)


def test_g11_no_canonical_problem_is_compose():
    """Vacuous until 2.19 registers the kind; then it catches a compose id in the posed list."""
    assert all(
        getattr(tp.PROBLEMS.get(pid), "kind", None) != "compose" for pid in gl.CANONICAL_PROBLEMS
    )
