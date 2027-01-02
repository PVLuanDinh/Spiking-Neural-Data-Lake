"""Night practice (night-practice-DESIGN r2): the sleeping brain teaches itself one listed problem.

Eight taught and eight exam texts per problem, exposed seed 9900: bookkeeping, not learning."""

import threading
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from types import SimpleNamespace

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
from snn_data_lake.training import many_brains as mb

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
    settings = {"exam": "exam.v2", "source": "column.v2", "floor": "floor99.v1", "piece": None}
    assert seen == [(ONE, SEED, settings)]


def _percept_first(practice):
    """A brain whose own percept growth stands in the ledger before its first practice night."""
    brain = _made(practice)
    brain._night_practice = None
    for _ in range(8):
        if brain.grower.ledger.units():
            break
        _night(brain)
    assert {r["problem_id"] for r in brain.grower.ledger.units()} == {"percept"}
    brain.grower.ledger.new_teaching("percept", budget=60.0)  # as its own growth opens it
    brain._night_practice = practice
    return brain


def test_percept_neurons_are_no_unit_set_and_the_next_problem_is_not_spent(monkeypatch):
    _exams(monkeypatch, {ONE: 0, TWO: 0})
    with home.throwaway_home():
        brain = _percept_first(sh.night_practice([ONE, TWO], SEED, **OLD))
        try:
            _night(brain)
            assert _solved_one(brain) and brain._practice_fault is None
            for _ in range(2):
                _night(brain)
            assert "NO_UNIT_SET" in brain.state()["night_practice"]["fault"]
            assert not sh._rows(brain.grower.ledger, TWO, sh.START_KIND)
            assert TWO not in brain.grower.ledger.problem_ids()
        finally:
            brain.close()


def test_the_result_of_exam_v2_reads_past_the_percept_problem(monkeypatch):
    _exams(monkeypatch, PASSES)
    settings = {**OLD, "exam": "exam.v2"}
    with home.throwaway_home():
        brain = _percept_first(sh.night_practice([ONE, TWO], SEED, **settings))
        try:
            for _ in range(2):
                _night(brain)
            assert brain._practice_fault is None and _solved(brain) == [ONE, TWO]
            assert [sh.outcome(brain, p)["result"] for p in (ONE, TWO)] == ["passed", "passed"]
        finally:
            brain.close()


@pytest.mark.parametrize("later", [[TWO, ONE], [TWO]])
def test_an_open_problem_goes_first_also_when_the_list_was_changed(monkeypatch, later):
    _exams(monkeypatch, PASSES)
    with home.throwaway_home():
        brain = _made(sh.night_practice([ONE, TWO], SEED, **OLD))
        with monkeypatch.context() as stop, pytest.raises(Stop):
            _stop(stop, "before the exam", ONE, 2)
            _night(brain)
        _close_for_restart(brain)
        brain = _made(sh.night_practice(later, SEED, **OLD))
        try:
            _night(brain)
            assert _solved_one(brain) and TWO not in brain.grower.ledger.problem_ids()
        finally:
            brain.close()


def test_a_night_that_ends_brain_lost_stops_practice(monkeypatch):
    def lost(*a, **k):
        raise sh.AdmissionRefused("no place")

    monkeypatch.setattr(sh, "pose", lost)
    with home.throwaway_home():
        brain = _made(sh.night_practice([ONE, TWO], SEED, **OLD))
        try:
            for _ in range(2):
                _night(brain)
            assert "brain lost" in brain.state()["night_practice"]["fault"]
            assert TWO not in brain.grower.ledger.problem_ids()
        finally:
            brain.close()


@pytest.mark.parametrize(
    "name", ["_r2_fault", "_g9_refused", "_g9_unabandoned", "_g9_bracket", "_g9_trial"]
)
def test_a_brain_that_cannot_learn_opens_no_listed_problem(name):
    with home.throwaway_home():
        brain = _made(None)
        try:
            real = getattr(brain, name, None)
            setattr(brain, name, {"cause": "planted"})
            with pytest.raises(RuntimeError, match=f"NIGHT_NOT_READY: {name}"):
                sh.night_practice([ONE], SEED, **OLD)(brain)
            setattr(brain, name, real)
            assert ONE not in brain.grower.ledger.problem_ids()
        finally:
            brain.close()


def test_a_night_of_practice_raises_no_flood_alarm_on_the_next_tick(monkeypatch):
    _exams(monkeypatch, PASSES)
    floods = []
    for practice in (None, sh.night_practice([ONE], SEED, **OLD)):
        with home.throwaway_home():
            brain = _made(practice)
            try:
                _night(brain)
                before = brain._append_floods
                brain.tick()
                floods.append(brain._append_floods - before)
            finally:
                brain.close()
    assert floods[0] == floods[1]


def test_a_brain_without_the_port_opens_no_listed_problem():
    from snn_data_lake.engine.brain import make_brain

    with home.throwaway_home():
        brain = make_brain(seed=SEED, persist=True)
        try:
            with pytest.raises(RuntimeError, match="NIGHT_NOT_READY: no multi_problem_port"):
                sh.night_practice([ONE], SEED, **OLD)(brain)
            assert ONE not in brain.grower.ledger.problem_ids()
        finally:
            brain.close()


def test_chat_and_practice_never_read_the_same_brain_at_once(monkeypatch):
    _exams(monkeypatch, PASSES)
    started, reading, go_on = (threading.Event() for _ in range(3))
    during = []
    with home.throwaway_home():
        brain = _made(sh.night_practice([ONE], SEED, **OLD))
        try:
            _night(brain)
            line = f"{ONE}: {tp.combo_text(tp.GS, tp.GS_PROBLEMS[ONE].items(SEED, 'teach')[0])}"
            answer, actor = brain._posed_answer(line), brain._g9_actors[ONE]

            def practice(_):
                started.set()
                with ThreadPoolExecutor(1) as chat:  # another thread asks in the middle of practice
                    during.append(chat.submit(brain._posed_answer, line).result(60)[0])

            def slow(turns, real=actor.read_held):
                reading.set()
                assert go_on.wait(60)
                return real(turns)

            def release():
                early = started.wait(8)  # a whole night comes round in less
                go_on.set()
                return early

            brain._night_practice = practice
            monkeypatch.setattr(actor, "read_held", slow)
            with ThreadPoolExecutor(2) as pool:
                asked = pool.submit(brain._posed_answer, line)
                assert reading.wait(60)
                early = pool.submit(release)
                _night(brain)  # only this thread may tick
                assert not early.result(60) and asked.result(60) == answer
            assert during == [f"I am practising now; ask me about {ONE} again later."]
            assert brain._practice_fault is None and brain._posed_answer(line) == answer
        finally:
            go_on.set()
            brain.close()


def test_a_solved_problem_off_the_list_is_not_left_out_without_a_word():
    states = {ONE: "SOLVED", "g.old": "SOLVED", "percept": "OPEN"}
    ledger = SimpleNamespace(
        problem_ids=lambda: list(states),
        ledger=lambda p: SimpleNamespace(state=states[p]),
        units=lambda: [{"problem_id": ONE}, {"problem_id": "percept"}],
        mixed_terms=dict,  # no amendment (r) mark
    )
    assert sh._solved(ledger, TWO) == [ONE, "g.old"]


def test_a_solved_problem_that_is_not_on_the_list_refuses_practice_before_any_row(monkeypatch):
    with home.throwaway_home():
        brain = _made(None)
        try:
            ledger = brain.grower.ledger
            real = ledger.rows
            row = {"kind": "problem", "problem_id": "g.old", "op": "state", "state": "SOLVED"}
            monkeypatch.setattr(ledger, "rows", lambda: [*real(), row])
            with pytest.raises(RuntimeError, match="NIGHT_NOT_READY: g.old was solved, but is not"):
                sh.night_practice([ONE], SEED, **OLD)(brain)
            assert ONE not in brain.grower.ledger.problem_ids()
        finally:
            brain.close()


def test_after_a_core_fault_by_day_and_a_restart_the_night_ends_no_problem(monkeypatch):
    def broken(*a, **kw):
        raise IndexError("x")

    monkeypatch.setattr(mb, "attempt", broken)
    settings = {**OLD, "exam": "exam.v2"}
    with home.throwaway_home():
        brain = _made(None)
        sh.mark(brain.grower.ledger)
        sh.teach(brain, ONE, SEED, core="many_brains.v2", **settings)
        assert sh.outcome(brain, ONE)["result"] == sh.CORE_VOID
        _close_for_restart(brain)
        brain = _made(sh.night_practice([TWO], SEED, **settings))
        try:
            _night(brain)
            fault = brain.state()["night_practice"]["fault"]
            assert f"NIGHT_NOT_READY: {ONE} ended void" in fault
            assert TWO not in brain.grower.ledger.problem_ids()
        finally:
            brain.close()


def test_a_first_problem_that_ended_without_a_unit_loses_no_other(monkeypatch):
    """Reviewer C: the next one can't join a brain without units (F8), and ended "brain lost"."""
    _exams(monkeypatch, PASSES)
    with home.throwaway_home():
        brain = _made(sh.night_practice([ONE, TWO], SEED, **OLD))
        with monkeypatch.context() as m, pytest.raises(Stop):
            _stop(m, "before the exam", ONE)
            _night(brain)
        assert not brain._g9_actors[ONE].units
        brain.grower.ledger.set_state(ONE, "UNSOLVED", reason=sh.CRASHED_TWICE)
        _close_for_restart(brain)
        brain = _made(sh.night_practice([ONE, TWO], SEED, **OLD))
        try:
            _night(brain)
            fault = brain.state()["night_practice"]["fault"]
            assert f"NIGHT_NOT_READY: {ONE} ended before this brain had a unit" in fault
            assert TWO not in brain.grower.ledger.problem_ids()
        finally:
            brain.close()


def test_a_night_that_ends_void_stops_practice_and_names_it(monkeypatch):
    def void(brain, pid, seed, **kw):
        ledger = brain.grower.ledger
        ledger.record_event({"kind": sh.START_KIND, "problem_id": pid})
        monkeypatch.setattr(
            ledger, "_problem_rows", lambda p: [{"op": "state", "reason": sh.CORE_VOID}]
        )

    monkeypatch.setattr(sh, "teach", void)
    with home.throwaway_home():
        brain = _made(sh.night_practice([ONE, TWO], SEED, **OLD))
        try:
            _night(brain)
            assert f"{ONE} ended: {sh.CORE_VOID}" in brain.state()["night_practice"]["fault"]
        finally:
            brain.close()


def test_a_night_that_writes_too_much_stops_practice(monkeypatch):
    size, nights = [0], []

    def writes(brain):
        nights.append(brain._nights)
        brain._append_budget.on_append(0x01, size[0])

    with home.throwaway_home():
        brain = _made(writes)
        try:
            monkeypatch.setattr(brain, "PRACTICE_NIGHT_BYTES", 1000)
            size[0] = 600
            for _ in range(2):  # each night has its own count
                _night(brain)
            assert brain.state()["night_practice"] == {"fault": None}
            size[0] = 1001
            for _ in range(2):
                _night(brain)
            assert len(nights) == 3
            assert "PRACTICE_BYTES: 1001 B" in brain.state()["night_practice"]["fault"]
        finally:
            brain.close()


def test_the_pieces_of_one_night_are_counted_together_and_the_first_fault_stays(monkeypatch):
    with home.throwaway_home():
        brain = _made(lambda b: None)
        try:
            monkeypatch.setattr(brain, "PRACTICE_NIGHT_BYTES", 1000)
            for want in (False, True):
                brain._append_budget.on_append(0x01, 600)
                brain._practice_wrote()
                assert (brain._practice_fault is not None) == want
            brain._practice_fault = "first"
            brain._practice_wrote()
            assert brain._practice_fault == "first"
        finally:
            brain.close()


def test_a_brain_that_cannot_count_what_it_writes_does_not_practise():
    with home.throwaway_home():
        brain = _made(sh.night_practice([ONE], SEED, **OLD))
        try:
            brain._append_budget = None  # as when the counter failed to start
            _night(brain)
            fault = brain.state()["night_practice"]["fault"]
            assert "NIGHT_NOT_READY: nothing counts what a night writes" in fault
            assert ONE not in brain.grower.ledger.problem_ids()
        finally:
            brain.close()


def test_a_solved_problem_off_the_list_costs_no_listed_problem_in_three_boots():
    with home.throwaway_home():
        brain = _made(None)
        ledger = brain.grower.ledger
        ledger.values = sh.taught_values()
        sh.mark(ledger)
        ledger.open_problem("gs.old", 1, exam=True)
        ledger.set_state("gs.old", "SOLVED")
        for _ in range(3):
            _close_for_restart(brain)
            brain = _made(sh.night_practice([ONE], SEED, **OLD))
            _night(brain)
            assert "gs.old was solved" in brain.state()["night_practice"]["fault"]
            assert ONE not in brain.grower.ledger.problem_ids()
            assert not sh._rows(brain.grower.ledger, ONE, sh.START_KIND)
        brain.close()
