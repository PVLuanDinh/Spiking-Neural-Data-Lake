"""G3 amendment (p) (g3-growth-loop.md, 2026-12-24): the same allowance for every problem of a shared
brain, on a marked ledger, only with the exam check. Throwaway lakes only; nothing here is a measurement."""

import pytest

from snn_data_lake.growth.growth_loop import BudgetValues, Ledger, LedgerError
from snn_data_lake.instruments import engine_generation as eg
from snn_data_lake.instruments import growth_campaign as gc
from snn_data_lake.instruments import shared_home as sh
from snn_data_lake.readout import taught_problems as tp

ONE, TWO = "gs.t0", "gs.t1"
TAUGHT = 128


def _ledger(tmp_path, name="lake.bin"):
    return Ledger(str(tmp_path / name), BudgetValues(first=tp.FIRST_BUDGET, beta=None))


@pytest.fixture
def marked(tmp_path):
    ledger = _ledger(tmp_path)
    sh.mark(ledger)
    return ledger


def _rows(ledger):
    return [r for r in ledger.events() if r.get("kind") == "problem"]


def test_every_problem_opens_at_the_first_budget_whatever_was_solved(marked):
    marked.open_problem(ONE, TAUGHT, exam=True)
    marked.record_spend(ONE, 45, 1)
    marked.record_attempt(ONE, True)
    marked.set_state(ONE, "SOLVED")
    rec = marked.open_problem(TWO, TAUGHT, exam=True)
    assert rec.budget == tp.FIRST_BUDGET
    row = [r for r in _rows(marked) if r["problem_id"] == TWO and r["op"] == "open"][0]
    assert (row["n_codes"], row["baseline"]) == (TAUGHT, None)
    assert row["budget_rule"] == "flat budget (p), not beta"


def test_without_the_exam_the_opening_is_refused_and_nothing_is_written(marked):
    with pytest.raises(LedgerError, match="SHARED_NO_EXAM"):
        marked.open_problem(ONE, TAUGHT)
    assert not _rows(marked)


@pytest.mark.parametrize("pid", ["c1d", "gf.easy", "gen.cap4d.v1.w0.i0"])
def test_only_shared_problems_open_on_a_marked_ledger(marked, pid):
    with pytest.raises(LedgerError, match="FLAT_FIRST_SCOPE"):
        marked.open_problem(pid, 8, exam=True)
    assert not _rows(marked)


def test_a_shared_problem_opens_on_no_other_ledger(tmp_path, monkeypatch):
    with pytest.raises(LedgerError, match="SHARED_UNMARKED"):
        _ledger(tmp_path).open_problem(ONE, 8, exam=True)
    other = _ledger(tmp_path, "gen.bin")
    eg.mark_flat_first(other)
    with pytest.raises(LedgerError, match="FLAT_FIRST_SCOPE"):
        other.open_problem(ONE, 8, exam=True)


def test_three_draws_and_no_fourth(marked):
    marked.open_problem(ONE, TAUGHT, exam=True)
    for _ in range(2):
        marked.new_teaching(ONE)
    with pytest.raises(LedgerError, match="growth exhausted"):
        marked.new_teaching(ONE)


def test_the_marker_has_one_writer_comes_first_and_stands_alone(tmp_path):
    ledger = _ledger(tmp_path)
    with pytest.raises(LedgerError, match="FLAT_FIRST_WRITER"):
        ledger.mark_flat_shared()
    sh.mark(ledger)
    for again in (sh.mark, eg.mark_flat_first):
        with pytest.raises(LedgerError, match="FLAT_FIRST_ORDER"):
            again(ledger)
    late = _ledger(tmp_path, "late.bin")
    late.open_problem("c1d", 8)
    with pytest.raises(LedgerError, match="FLAT_FIRST_ORDER"):
        sh.mark(late)


def test_no_beta_reader_takes_a_marked_ledger(marked):
    for read in (marked.baseline, marked._positive_solve_exists):
        with pytest.raises(LedgerError, match="FLAT_FIRST_NOT_A_G3_READ"):
            read()
    with pytest.raises(gc.HRunnerRefused, match="H_FLAT_FIRST_LEDGER"):
        gc.h_ledger_refusal(marked)


def test_the_two_marked_kinds_are_told_apart(tmp_path, marked):
    gen = _ledger(tmp_path, "gen.bin")
    eg.mark_flat_first(gen)
    assert gen.flat_rule() != marked.flat_rule() and gen.flat_first() and marked.flat_first()
    assert _ledger(tmp_path, "plain.bin").flat_rule() is None


def test_an_unmarked_ledger_keeps_its_floor(tmp_path):
    with pytest.raises(LedgerError, match="starved"):
        _ledger(tmp_path).open_problem("c1d", TAUGHT, exam=True)
