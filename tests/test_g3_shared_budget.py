"""G3 amendment (p) (g3-growth-loop.md, 2026-12-24): the same allowance for every problem of a
shared brain, on a marked ledger, only with the exam check. Throwaway lakes only; no measurement."""

import pytest

from snn_data_lake.growth.growth_loop import BudgetValues, Ledger, LedgerError
from snn_data_lake.instruments import engine_generation as eg
from snn_data_lake.instruments import growth_campaign as gc
from snn_data_lake.instruments import shared_home as sh
from snn_data_lake.readout import taught_problems as tp

ONE, TWO = "gs.t0.p3.0", "gs.t1.q3.1"
TAUGHT = 128


def _ledger(tmp_path, name="lake.bin"):
    return Ledger(str(tmp_path / name), BudgetValues(first=tp.FIRST_BUDGET, beta=None))


@pytest.fixture
def marked(tmp_path):
    ledger = _ledger(tmp_path)
    sh.mark(ledger)
    return ledger


def _fail(ledger, times=4):
    for _ in range(times):
        ledger.record_attempt(ONE, False, 25, check={"exam": 128, "wrong": [["a", "b", "c"]]})


def _rows(ledger):
    return [r for r in ledger._store.events() if r.get("kind") == "problem"]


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
    for draw in range(3):
        marked.record_spend(ONE, 45, 1)
        _fail(marked)
        marked.set_state(ONE, "UNSOLVED")
        if draw < 2:
            marked.new_teaching(ONE)
    with pytest.raises(LedgerError, match="growth exhausted"):
        marked.new_teaching(ONE)
    assert marked.ledger(ONE).spend_units == 135


@pytest.mark.parametrize(
    "units, failed, state",
    [
        (0, 4, "UNSOLVED"),
        (36, 4, "UNSOLVED"),
        (45, 4, None),
        (45, 4, "SOLVED"),
        (45, 0, "UNSOLVED"),  # a run that ended early: trials refused or discarded, lessons used up
        (45, 3, "UNSOLVED"),
    ],
)
def test_the_next_draw_waits_until_this_one_is_used_up_and_unsolved(marked, units, failed, state):
    marked.open_problem(ONE, TAUGHT, exam=True)
    if units:
        marked.record_spend(ONE, units, 1)
    _fail(marked, failed)
    if state:
        marked.set_state(ONE, state)
    before = _rows(marked)
    with pytest.raises(LedgerError, match="SHARED_DRAW_OPEN"):
        marked.new_teaching(ONE)
    assert _rows(marked) == before


def test_a_problem_is_over_only_after_its_last_draw(marked):
    """What the owner hears of a problem of their own rests on this (`own_lessons._lost`)."""
    over = sh.night_practice([ONE], 9900).over
    marked.open_problem(ONE, TAUGHT, exam=True)
    for draw in range(3):
        assert not over(marked, ONE)
        marked.record_spend(ONE, 45, 1)
        _fail(marked)
        marked.set_state(ONE, "UNSOLVED")
        assert marked.run_ended(ONE) and over(marked, ONE) == (draw == 2)
        if draw < 2:
            marked.new_teaching(ONE)


def test_only_a_driver_opens_a_draw():
    """Amendment (p) 2: the brain's own code calls `new_teaching` for the standing slot alone,
    and within the first growth of amendment (p) 14."""
    import ast
    from pathlib import Path

    import snn_data_lake

    root, callers = Path(snn_data_lake.__file__).parent, set()
    for path in root.rglob("*.py"):
        text = path.read_text(encoding="utf-8")
        if ".new_teaching(" in text:
            hits = [
                n
                for n in ast.walk(ast.parse(text))
                if isinstance(n, ast.Call) and getattr(n.func, "attr", "") == "new_teaching"
            ]
            callers |= {(path.relative_to(root).as_posix(), len(hits))}
    assert callers == {
        ("growth/growth_loop.py", 1),  # (p) 14 point 4: only while the first growth is not whole
        ("growth/grower.py", 1),  # the standing percept slot
        ("instruments/g9_arms.py", 1),
        ("instruments/growth_confirm.py", 1),
        ("instruments/shared_home.py", 1),
    }


def test_a_pose_without_the_exam_binds_and_writes_nothing(marked):
    """Reviewer B: the reader's binding and the pose row come before the loop opens the problem."""
    from types import SimpleNamespace

    from snn_data_lake.growth.grower import AdmissionRefused, Grower

    fake = SimpleNamespace(percept=object(), ledger=marked, problems={"percept": object()})
    fake._refuse_live_home = fake._require_open = lambda: None
    fake.solo_refusal = lambda *_: None
    before = list(marked._store.events())
    with pytest.raises(AdmissionRefused, match="SHARED_NO_EXAM"):
        Grower.pose_taught(
            fake,
            SimpleNamespace(grower=fake),
            tp.GS_PROBLEMS[ONE],
            factory={"seed": 9900},
            teach_schedule=(),
            projections={},
            unit_arm="BATCH9",
            k=1,
            diagnosis=False,
        )
    assert list(marked._store.events()) == before


def test_the_growth_confirmations_ledger_takes_no_second_marker(tmp_path):
    from snn_data_lake.instruments.growth_confirm import BUDGET_KIND

    ledger = _ledger(tmp_path)
    ledger.record_event({"kind": BUDGET_KIND})
    with pytest.raises(LedgerError, match="FLAT_FIRST_ORDER"):
        sh.mark(ledger)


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
