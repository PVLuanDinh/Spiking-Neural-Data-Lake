"""Night practice in pieces (night-practice-pieces-DESIGN): the brain lives between them.

Eight taught and eight exam texts per problem, exposed seed 9900: bookkeeping, not learning."""

import gc
import json
import os
import shutil
import tempfile
from pathlib import Path

import pytest
from test_g3_shared_home import ONE, SEED, TWO, _exams, _small
from test_night_practice import OLD, PASSES, _made, _result, _solved_one
from test_r2_replay_hydration import _close_for_restart

from snn_data_lake.engine.brain import Brain
from snn_data_lake.growth import growth_loop as gl
from snn_data_lake.growth.grower import AdmissionRefused
from snn_data_lake.instruments import shared_home as sh
from snn_data_lake.readout import taught_problems as tp
from snn_data_lake.substrate import home


@pytest.fixture(autouse=True)
def small(monkeypatch):
    _small(monkeypatch)
    yield
    gc.collect()  # a closed brain keeps some hundred MB until Python's own next cleanup


def _pieces(size, problems=(ONE, TWO), **settings):
    return sh.night_practice(list(problems), SEED, piece=size, **{**OLD, **settings})


def _solved(brain):
    ledger = brain.grower.ledger
    return [p for p in (ONE, TWO) if p in ledger.problem_ids() and _state(ledger, p) == "SOLVED"]


def _state(ledger, problem_id):
    return ledger.ledger(problem_id).state


def _posed(brain):
    """The posed journal as (op, problem, what it says), no process or unit named: percept
    neurons take numbers from the same count, and `_result` compares the units themselves."""
    out = []
    for e in home.load_episodes(all_kinds=True):
        if e.get("kind") == "posed_problem":
            value = json.loads(e["source"])
            says = value if value["op"] in ("teach", "read", "rest") else {}
            says = {k: v for k, v in says.items() if k != "bracket"}
            out.append((value["op"], value["problem_id"], "bracket" in value, says))
            if value["op"] == "admit":
                out.append([len(value["units"]), len(value["birth_rows"])])
            if value["op"] == "trial_commit_open":
                out.append(value["n_ops"])
    return out


def _kill(brain):
    """The process ends here: whatever closing it writes is taken back."""
    where = Path(os.environ["NORD_HOME"])
    with tempfile.TemporaryDirectory() as kept:
        shutil.copytree(where, kept, dirs_exist_ok=True)
        brain._night_practice.stop = lambda: None
        _close_for_restart(brain)
        del brain._night_practice.stop
        brain._night_practice.stop()  # its waiting thread would keep the whole brain in memory
        shutil.rmtree(where)
        shutil.copytree(kept, where)


def _live(brain, until, limit=6000):
    """Tick until `until()`. The asleep ticks that practised, and whether any awake one did."""
    for _ in range(limit):
        if until():
            return
        brain.tick()
        assert brain._practice_fault is None, brain._practice_fault
    raise AssertionError("practice never got there")


@pytest.fixture(scope="module")
def plain():
    """The two problems taught by two plain calls, once."""
    with pytest.MonkeyPatch.context() as m, home.throwaway_home():
        _small(m)
        _exams(m, PASSES)
        brain = _made(None)
        try:
            sh.mark(brain.grower.ledger)
            for pid in (ONE, TWO):
                sh.teach(brain, pid, SEED, **OLD)
            return [_result(brain, p) for p in (ONE, TWO)], _posed(brain)
        finally:
            brain.close()


def test_in_pieces_the_brain_lives_between_them_and_ends_as_a_plain_teach_does(monkeypatch, plain):
    _exams(monkeypatch, PASSES)
    with home.throwaway_home():
        practice = _pieces(7)
        brain = _made(practice)
        pieces, real = [], sh.Pieces.__call__
        monkeypatch.setattr(
            sh.Pieces,
            "__call__",
            lambda self, b: (pieces.append((b._nights, b._asleep)), real(self, b)),
        )
        try:
            _live(brain, lambda: _solved(brain) == [ONE, TWO] and not practice.running)
            assert [_result(brain, p) for p in (ONE, TWO)] == plain[0]
            assert _posed(brain) == plain[1]
            assert len({night for night, _ in pieces}) > 2 and all(asleep for _, asleep in pieces)
            assert brain._practice_rest is None and not brain._practising
        finally:
            brain.close()


def test_one_problem_a_night_also_in_pieces(monkeypatch):
    _exams(monkeypatch, PASSES)
    with home.throwaway_home():
        brain = _made(_pieces(100_000))
        try:
            _live(brain, lambda: _solved(brain))  # some nights: long rests end a piece of any size
            assert _solved(brain) == [ONE] and brain._asleep
            while brain._asleep:
                brain.tick()
            assert TWO not in brain.grower.ledger.problem_ids()
        finally:
            brain.close()


def _solve_one_first(brain):
    sh.mark(brain.grower.ledger)
    sh.teach(brain, ONE, SEED, **OLD)
    assert _solved_one(brain)


def test_a_solved_problem_is_read_between_pieces_and_an_open_trial_does_not_notice(monkeypatch):
    _exams(monkeypatch, PASSES)
    item = tp.GS_PROBLEMS[ONE].items(SEED, "teach")[0]
    text = tp.combo_text(tp.GS, item)
    with home.throwaway_home():
        brain = _made(None)
        try:
            _solve_one_first(brain)
            want = brain._g9_actors[ONE].read_held([[text, "probe", None]])
            practice = brain._night_practice = _pieces(5)
            seen = 0
            while TWO not in _solved(brain):
                brain.tick()
                assert brain._practice_fault is None
                if practice.running and brain._g9_trial is not None:
                    seen += 1
                    digest = brain._g9_trial["open_digest"]
                    assert brain._g9_actors[ONE].read_held([[text, "probe", None]]) == want
                    assert brain._posed_answer(f"{ONE}: {text}")[0] == f"{ONE}: {want}."
                    trial = brain._g9_trial
                    now = {p: brain._g9_actors[p] for p in trial["slice"]}
                    assert brain._g9_slice_digest(now, brain._g9_population) == digest
                    assert brain.respond("hello there")["reply"]
            assert seen > 10
            brain._g9_trial_open(ONE)  # someone else's trial: chat stays away, as before
            assert "mid-trial" in brain._posed_answer(f"{ONE}: {text}")[0]
            brain._g9_trial_discard()
            assert not [r for r in brain.grower.ledger.events() if r.get("kind") == sh.TRIAL_KIND]
        finally:
            brain.close()


#: where the brain is stopped: the function that asks for the rest, and the how-many-eth time
PLACES = {
    "a lesson of the first attempt": ("note", 3),
    "a lesson with new units in the trial": ("note", 37),
    "an exam": ("exam", 12),
    "the judge of an admission": ("_g9_shared_admit_judge", 13),
    "a re-read of the solved problem": ("held_items", 13),  # past the look: its eight texts
    "the re-execution at a commit": ("_g9_rehearse", 35),
    "the look at the old answers": ("_damaged", 5),
    "the machine check": ("_machine_check", 4),
    "between the start row and the pose": ("teach", 1),  # `teach` itself asks for it
    "inside the pose": ("pose", 2),
}


@pytest.mark.parametrize("kill", [False, True])
@pytest.mark.parametrize("place", PLACES)
def test_a_stop_between_two_pieces_loses_nothing(monkeypatch, plain, place, kill):
    import sys

    _exams(monkeypatch, PASSES)
    name, count = PLACES[place]
    with home.throwaway_home():
        brain = _made(None)
        _solve_one_first(brain)
        practice = brain._night_practice = _pieces(1)
        real, left = practice.rest, [count]

        def rest(long=False):
            frame = sys._getframe(1)
            names = {frame.f_back.f_code.co_name} if name == "teach" else set()
            if names:
                frame = None
            while frame is not None:
                names.add(frame.f_code.co_name)
                frame = frame.f_back
            if name in names:
                left[0] -= 1
            practice._left = 1 if left[0] <= 0 else 2  # go on until the place is reached
            real()

        practice.rest = rest
        _live(brain, lambda: practice.running)
        assert left[0] == 0
        if kill:
            _kill(brain)
        else:
            brain.close()
            assert not practice.running
        practice = _pieces(50)
        brain = _made(practice)
        try:
            _live(brain, lambda: TWO in _solved(brain) and not practice.running)
            assert _result(brain, TWO) == plain[0][1]
            out = sh.outcome(brain, TWO)
            assert out["batches_lost"] == 0 and out["result"] == "passed"
            started = name not in ("_machine_check", "_damaged")
            assert out["restarts"] == (["stopped" if kill else "paused"] if started else [])
            if place not in ("an exam", "a re-read of the solved problem"):  # those may be either
                early = list(PLACES)[-4:]  # every attempt of a later problem stands in a trial
                one = place not in early and not kill
                assert out.get("pauses_in_one_trial") == (1 if one else None)
        finally:
            brain.close()


def test_a_brain_opened_from_its_journal_is_the_one_that_committed_in_pieces(monkeypatch):
    _exams(monkeypatch, PASSES)

    def whole(brain):
        states = {p: a.state_dict() for p, a in brain._g9_actors.items()}
        return json.dumps([states, brain._g9_population.state()], sort_keys=True, default=repr)

    with home.throwaway_home():
        brain = _made(None)
        _solve_one_first(brain)
        assert brain._flush_interaction_learner()
        brain._night_practice = _pieces(1)
        real, done = Brain._g9_trial_commit, []
        with monkeypatch.context() as m:
            m.setattr(Brain, "_flush_interaction_learner", lambda self, *a, **k: False)
            m.setattr(sh, "_save", lambda brain: None)

            def commit(self, *a, **k):
                closed = real(self, *a, **k)
                done.append(closed)
                return closed

            m.setattr(Brain, "_g9_trial_commit", commit)
            _live(brain, lambda: done, limit=20000)
        living = whole(brain)
        _kill(brain)
        brain = _made(None)
        try:
            assert whole(brain) == living
        finally:
            brain.close()


def test_pauses_are_no_silent_stops_and_are_never_judged(monkeypatch):
    _exams(monkeypatch, PASSES)
    with home.throwaway_home():
        for n in range(sh.SILENT_STOPS + 2):
            practice = _pieces(12 + n)  # past the machine check, into the first lessons
            brain = _made(practice)
            while not practice.running:
                brain.tick()
            brain.close()
        brain = _made(_pieces(500))
        try:
            _live(brain, lambda: ONE in _solved(brain))
            causes = sh.outcome(brain, ONE)["restarts"]
            assert causes == ["paused"] * (sh.SILENT_STOPS + 2)
        finally:
            brain.close()


def test_three_starts_without_an_attempt_stop_practice_until_the_pieces_are_larger(monkeypatch):
    _exams(monkeypatch, PASSES)

    def until_in_a_trial(brain, size, lessons):
        practice = brain._night_practice = _pieces(size)

        def far():
            trial = brain._g9_trial
            done = trial and sum(json.loads(o)["op"] == "teach" for o, _ in trial["ops"])
            return practice.running and bool(done) and done >= lessons

        _live(brain, far)

    with home.throwaway_home():
        brain = _made(None)
        _solve_one_first(brain)
        for _ in range(sh.STARTS_WITHOUT_ATTEMPT):
            until_in_a_trial(brain, 5, 3)
            brain.close()
            brain = _made(None)
        brain._night_practice = _pieces(5)
        while brain._practice_fault is None:
            brain.tick()
        assert brain._practice_fault.startswith("LedgerError: PIECES_TOO_SMALL")
        out = sh.outcome(brain, TWO)
        assert out["batches_lost"] == 0 and out["pauses_in_one_trial"] == sh.STARTS_WITHOUT_ATTEMPT
        # each start counts what the one before it lost; the refused one writes no row
        assert out["taught_again"] >= 3 * (sh.STARTS_WITHOUT_ATTEMPT - 1)
        brain.close()
        brain = _made(_pieces(50))
        try:
            _live(brain, lambda: TWO in _solved(brain))
        finally:
            brain.close()


@pytest.mark.parametrize("stopped_again", [False, True])
def test_an_error_in_a_piece_is_shown_and_its_trial_is_not_taken_up_again(
    monkeypatch, stopped_again
):
    """Also not when the start after the error ends before it wrote the trial off (reviewer E)."""
    _exams(monkeypatch, PASSES)
    with home.throwaway_home():
        brain = _made(None)
        _solve_one_first(brain)
        brain._night_practice = _pieces(5)
        real = Brain._g9_trial_apply

        def broken(self, value, **kw):
            if (
                value["op"] == "teach"
                and len(self._g9_trial["ops"])
                and self._g9_trial["ops"][0][1]
            ):
                raise RuntimeError("boom")
            return real(self, value, **kw)

        with monkeypatch.context() as m:
            m.setattr(Brain, "_g9_trial_apply", broken)
            while brain._practice_fault is None:
                brain.tick()
        assert brain.state()["night_practice"] == {"fault": "RuntimeError: boom"}
        assert not brain._night_practice.running and brain._practice_rest is None
        brain.close()
        if stopped_again:
            practice = _pieces(50)
            brain = _made(practice)
            _live(brain, lambda: practice.running)
            assert TWO not in brain.grower.problems  # the first rest: before the pose
            brain.close()
        practice = _pieces(50)
        brain = _made(practice)
        try:
            _live(brain, lambda: TWO in brain.grower.problems)
            _live(brain, lambda: sh.outcome(brain, TWO)["batches_lost"] == 1)
        finally:
            brain.close()


def test_a_refusal_while_a_trial_is_taken_up_ends_that_problem_alone(monkeypatch):
    """The brain can still learn: not "brain lost", which would stop practice (reviewer E)."""
    _exams(monkeypatch, PASSES)
    with home.throwaway_home():
        brain = _made(None)
        _solve_one_first(brain)
        brain._night_practice = _pieces(5)
        _live(brain, lambda: brain._g9_trial and any(ids for _, ids in brain._g9_trial["ops"]))
        brain.close()
        brain = _made(_pieces(50))

        def refused(self, units, rows, ticket):
            raise AdmissionRefused("refused")

        monkeypatch.setattr(gl.CanonicalGrowthAdapter, "admit", refused)
        try:
            _live(brain, lambda: brain.grower.ledger.run_ended(TWO))
            assert sh.outcome(brain, TWO)["result"] == sh.REFUSED
            assert brain._g9_trial is None and brain._r2_fault is None
            _live(brain, lambda: brain._asleep)
            while brain._asleep:
                brain.tick()
            assert brain._practice_fault is None
        finally:
            brain.close()


@pytest.mark.parametrize("inside", [False, True])
def test_a_kill_in_the_middle_of_a_first_growth_of_99_does_not_end_the_problem(monkeypatch, inside):
    """Killed before the fifth batch, or inside it: born and paid, not yet admitted."""
    _exams(monkeypatch, {ONE: 9, TWO: 99})
    texts = tp.exam_items  # eight of the 256: the verdict is scripted
    monkeypatch.setattr(tp, "exam_items", lambda *a: texts(*a)[:8])
    settings = {"exam": "exam.v2", "source": "column.v2", "floor": "floor99.v1"}
    with home.throwaway_home():
        brain = _made(None)
        _solve_one_first(brain)
        practice = brain._night_practice = _pieces(10_000, **settings)
        grown, born = gl.GrowthLoop._grow, []

        def grow(self):
            born.append(1)
            if inside and len(born) == 5:
                practice._left = 1
            return grown(self)

        with monkeypatch.context() as m:
            m.setattr(gl.GrowthLoop, "_grow", grow)
            _live(brain, lambda: len(born) == (5 if inside else 4))
        assert practice.running
        assert brain.grower.ledger.ledger(TWO).spend_units == (45 if inside else 36)
        assert len(brain._g9_trial["actors"][TWO].segment_ids()) == 36
        _kill(brain)
        practice = _pieces(10_000, **settings)
        brain = _made(practice)
        try:
            _live(brain, lambda: TWO in _solved(brain) and not practice.running)
            out = sh.outcome(brain, TWO)
            assert (out["result"], out["units_spent"], out["units_in_use"]) == ("passed", 99, 99)
        finally:
            brain.close()


@pytest.mark.parametrize("size", [0, -1, 1.5, True])
def test_a_piece_is_a_positive_number_of_lessons(size):
    with pytest.raises(ValueError, match="a piece is a positive number"):
        _pieces(size)


@pytest.mark.parametrize("core", gl.GROWTH_FIXES["core"])
def test_the_training_core_does_not_teach_in_pieces(core):
    with pytest.raises(ValueError, match="engine alone"):
        _pieces(5, core=core)


def test_a_stop_inside_a_judge_shows_the_brain_its_own_readers(monkeypatch):
    _exams(monkeypatch, PASSES)
    with home.throwaway_home():
        brain = _made(None)
        try:
            _solve_one_first(brain)
            practice = brain._night_practice = _pieces(1)
            real, seen = Brain._g9_rest_inside, []

            def inside(self):
                seen.append(None)
                real(self)

            monkeypatch.setattr(Brain, "_g9_rest_inside", inside)
            _live(brain, lambda: len(seen) > 2)
            assert practice.running and brain._g9_aside is None
            assert brain._g9_actors[TWO] is not brain._g9_trial["actors"][TWO]
            before = brain._g9_chat_digest()
            brain.correct("hello there", "GOAL")
            assert brain._g9_chat_digest() != before
            _live(brain, lambda: TWO in _solved(brain))
            assert brain._r2_fault is None
        finally:
            brain.close()
