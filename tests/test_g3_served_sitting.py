"""G3 amendment (m) r2+r3+r4 (g3-generated-growth-AMENDMENTS-DRAFT-1215.md; A and B confirm with
changes): a sealed sitting's attempt epoch is fed by the scorer (`scorer_v1`). Piece M1:
GrowthLoop's one served branch. A served solve is SOLVED_SERVED (never SOLVED: no on_solve, no
save row, no solved event, no sink); a sitting cut short by the scorer is CLOSED_SERVED (no
attempt row); no trial on this path; no growth before one served epoch; diagnosis OFF. Reds'
intents, committed first. Scripted learners on tmp_path lakes; nothing measured."""

import pytest
from test_growth_loop import VALUES, GrowthLoop, ScriptedLearner, _source

from snn_data_lake.growth.growth_loop import Ledger, LedgerError, SittingClosed

PID = "gen.cap4d.v1.w0.i0"


class Served(ScriptedLearner):
    """A scripted served learner: `script` is consumed per attempt: True (served solve), False, or
    "closed" (the scorer's spent/done reached the attempt)."""

    served = True

    def __init__(self, script):
        super().__init__(["CAPACITY"])
        self.script = list(script)
        self.calls = []  # ("attempt", epochs) / ("draw", n), in order
        self.told = 0

    def has_served_epoch(self):
        return any(c[0] == "attempt" for c in self.calls)

    def diagnose(self, **kw):
        raise AssertionError("diagnosis is OFF on a served sitting")

    def on_solved(self):
        self.told += 1

    def attempt(self, epochs):
        self.calls.append(("attempt", epochs))
        step = self.script.pop(0) if self.script else False
        if step == "closed":
            raise SittingClosed("spent")
        return step


def _served_loop(tmp_path, learner, **kw):
    ledger = Ledger(tmp_path / "lake.bin", VALUES)
    draw = _source(9)

    def source(n):
        learner.calls.append(("draw", n))
        return draw(n)

    kw.setdefault("diagnosis", False)
    return GrowthLoop(learner, PID, ledger, source, 9, epochs=1, served=True, **kw), ledger


def _rows(ledger):
    return [r for r in ledger.rows() if r.get("problem_id") == PID]


def test_a_served_solve_is_solved_served_never_solved(tmp_path):
    sunk = []
    learner = Served([False, True])
    loop, ledger = _served_loop(tmp_path, learner, solved_sink=sunk.append)
    loop.on_solve = lambda _loop: sunk.append("on_solve")
    rec = loop.run()
    assert rec.state == "SOLVED_SERVED" and rec.open is True
    attempts = [r for r in _rows(ledger) if r.get("op") == "attempt"]
    assert [r["solved"] for r in attempts] == [False, False]
    assert [r.get("served_solved") for r in attempts] == [None, True]
    assert not [r for r in ledger.events() if r.get("kind") == "sleep_save"]
    assert sunk == [] and learner.told == 0
    assert ledger.baseline() is None  # a served solve never enters the baseline


def test_a_sitting_cut_short_is_closed_served_with_no_attempt_row(tmp_path):
    learner = Served([False, "closed"])
    loop, ledger = _served_loop(tmp_path, learner)
    rec = loop.run()
    assert rec.state == "CLOSED_SERVED" and rec.open is True
    attempts = [r for r in _rows(ledger) if r.get("op") == "attempt"]
    assert len(attempts) == 1 and attempts[0]["solved"] is False
    assert "served_solved" not in attempts[0]


def test_the_first_act_is_an_attempt_no_draw_before_one_served_epoch(tmp_path):
    learner = Served([False, True])
    loop, _ = _served_loop(tmp_path, learner)
    loop.run()
    assert learner.calls[0] == ("attempt", 1)
    assert ("draw", 9) in learner.calls


def test_a_served_loop_grows_until_its_budget_then_pauses(tmp_path):
    learner = Served([False] * 20)
    loop, ledger = _served_loop(tmp_path, learner)
    rec = loop.run()
    assert rec.state == "UNSOLVED" and rec.open is True
    assert rec.spend_units == 45  # 5 batches of 9 under first=52


def test_a_served_loop_refuses_diagnosis_on(tmp_path):
    with pytest.raises(LedgerError, match="SERVED"):
        _served_loop(tmp_path, Served([True]), diagnosis=True)


def test_a_served_loop_refuses_a_trial_hook(tmp_path):
    loop, _ = _served_loop(tmp_path, Served([True]))
    loop.before_attempt = lambda _loop: None
    with pytest.raises(LedgerError, match="SERVED"):
        loop.run()
    (tmp_path / "b").mkdir()
    loop, _ = _served_loop(tmp_path / "b", Served([True]))
    loop.after_attempt = lambda *a: True
    with pytest.raises(LedgerError, match="SERVED"):
        loop.run()


def test_served_needs_a_served_learner_and_a_plain_learner_never_serves(tmp_path):
    ledger = Ledger(tmp_path / "lake.bin", VALUES)
    with pytest.raises(LedgerError, match="SERVED"):
        GrowthLoop(ScriptedLearner(["CAPACITY"]), PID, ledger, _source(9), 9, served=True)
    with pytest.raises(LedgerError, match="SERVED"):
        GrowthLoop(Served([True]), PID, ledger, _source(9), 9, diagnosis=False)


def test_a_served_solve_is_not_a_failed_attempt_in_the_fold(tmp_path):
    learner = Served([True])
    loop, ledger = _served_loop(tmp_path, learner)
    rec = loop.run()
    assert rec.attempts == 1 and rec.state == "SOLVED_SERVED"
    assert ledger.ledger(PID).state != "SOLVED"


def test_a_served_re_run_is_refused_not_a_retry(tmp_path):
    loop, ledger = _served_loop(tmp_path, Served([False] * 20))
    loop.run()
    again = GrowthLoop(
        Served([True]), PID, ledger, _source(9), 9, epochs=1, served=True, diagnosis=False
    )
    with pytest.raises(LedgerError, match="SERVED"):
        again.run()
