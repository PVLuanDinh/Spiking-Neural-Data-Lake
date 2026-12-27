"""Night practice (night-practice-DESIGN r2): the sleeping brain teaches itself one listed problem.

Eight taught and eight exam texts per problem, exposed seed 9900: bookkeeping, not learning."""

from dataclasses import replace

import pytest
from test_g3_shared_home import (
    ONE,
    SEED,
    TWO,
    Stop,
    _answers,
    _exams,
    _small,
    _stop,
)
from test_r2_replay_hydration import _close_for_restart

from snn_data_lake.instruments import shared_home as sh
from snn_data_lake.readout import posed_problem as pp
from snn_data_lake.readout import taught_problems as tp
from snn_data_lake.substrate import home

OLD = {"exam": "exam.v1", "source": "column.v1", "floor": None}  # nine units first, so it is quick
PASSES = {ONE: 9, TWO: 9}


@pytest.fixture(autouse=True)
def small(monkeypatch):
    _small(monkeypatch)


def _made(practice):
    from snn_data_lake.engine.brain import make_brain

    home.require_isolated_home()
    kw = {} if practice is None else {"night_practice": practice}
    return make_brain(seed=SEED, persist=True, multi_problem_port=True, day_period=20, **kw)


def _night(brain):
    """Ticks up to and with the first tick of the next night."""
    while brain._asleep:
        brain.tick()
    while brain.tick() != "asleep":
        pass


def _result(brain, pid):
    ledger, actor = brain.grower.ledger, brain._g9_actors[pid]
    rows = [
        {k: v for k, v in r.items() if k not in ("seq", "ts")}
        for r in ledger._problem_rows(pid)
        if r["op"] != "run"
    ]
    digest = pp.reader_weights_digest(actor.reader.learner.neurons)
    held = brain.held_output_record(pid)["digest"]
    # percept neurons take numbers from the same count: only the numbers may differ
    units = [replace(u, unit_id=0) for u in actor.units]
    return rows, units, actor.teaches, digest, held, _answers(brain, pid)


def _solved(brain):
    return [p for p in (ONE, TWO) if brain.grower.ledger.ledger(p).state == "SOLVED"]


def test_two_nights_solve_two_problems_as_a_plain_teach_does_and_chat_answers_them(monkeypatch):
    _exams(monkeypatch, PASSES)
    with home.throwaway_home():
        brain = _made(sh.night_practice([ONE, TWO], SEED, **OLD))
        try:
            _night(brain)
            assert _solved_one(brain) and TWO not in brain.grower.ledger.problem_ids()
            _night(brain)
            assert _solved(brain) == [ONE, TWO]
            _night(brain)  # nothing is left: no row, no error
            assert brain.state()["night_practice"] == {"fault": None}
            got = [_result(brain, p) for p in (ONE, TWO)]
            for pid in (ONE, TWO):
                item = tp.GS_PROBLEMS[pid].items(SEED, "teach")[0]
                text = tp.combo_text(tp.GS, item)
                want = brain._g9_actors[pid].read_held([[text, "probe", None]])
                assert brain._posed_answer(f"{pid}: {text}")[0] == f"{pid}: {want}."
        finally:
            brain.close()
    with home.throwaway_home():
        plain = _made(None)
        try:
            sh.mark(plain.grower.ledger)
            for pid in (ONE, TWO):
                sh.teach(plain, pid, SEED, **OLD)
            assert [_result(plain, p) for p in (ONE, TWO)] == got
        finally:
            plain.close()


def _solved_one(brain):
    return brain.grower.ledger.ledger(ONE).state == "SOLVED"


def test_a_night_cut_short_goes_on_after_a_restart_and_ends_the_same(monkeypatch):
    _exams(monkeypatch, PASSES)
    ends = []
    for cut in (False, True):
        with home.throwaway_home():
            brain = _made(sh.night_practice([ONE, TWO], SEED, **OLD))
            if cut:
                with monkeypatch.context() as stop, pytest.raises(Stop):
                    _stop(stop, "before the exam", ONE, 2)
                    _night(brain)
                _close_for_restart(brain)
                brain = _made(sh.night_practice([ONE, TWO], SEED, **OLD))
            try:
                _night(brain)
                assert _solved_one(brain) and TWO not in brain.grower.ledger.problem_ids()
                ends.append(_result(brain, ONE))
            finally:
                brain.close()
    assert ends[0] == ends[1]


def test_an_error_in_the_night_is_shown_and_stops_practice():
    nights = []

    def broken(brain):
        nights.append(brain._nights)
        raise RuntimeError("boom")

    with home.throwaway_home():
        brain = _made(broken)
        try:
            _night(brain)
            _night(brain)
            assert len(nights) == 1
            assert brain.state()["night_practice"] == {"fault": "RuntimeError: boom"}
        finally:
            brain.close()


def test_a_brain_without_it_says_nothing_of_it_and_opens_no_problem():
    with home.throwaway_home():
        brain = _made(None)
        try:
            _night(brain)
            assert "night_practice" not in brain.state()
            assert ONE not in brain.grower.ledger.problem_ids()
        finally:
            brain.close()


def test_the_settings_are_the_ones_g3_and_g10_use(monkeypatch):
    seen = []
    monkeypatch.setattr(sh, "teach", lambda brain, pid, seed, **kw: seen.append((pid, seed, kw)))
    with home.throwaway_home():
        brain = _made(None)
        try:
            sh.night_practice([ONE], SEED)(brain)
        finally:
            brain.close()
    settings = {"exam": "exam.v2", "source": "column.v2", "floor": "floor99.v1"}
    assert seen == [(ONE, SEED, settings)]
