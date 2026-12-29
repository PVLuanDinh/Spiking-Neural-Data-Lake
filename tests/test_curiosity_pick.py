"""Curiosity's picker (curiosity-pick-DESIGN-1228-r3.md sections 2, 3 and 5).

The brain tests use 32 lessons and eight exam texts per problem, exposed seed 9900, with scripted
exam verdicts: they show which problem is taught, and when, not that anything is learned."""

import itertools

import curiosity_pick_count as count
import pytest
from test_g3_shared_home import ONE, SEED, TWO, Stop, _exams, _stop
from test_night_practice import OLD, _made, _night, _result
from test_r2_replay_hydration import _close_for_restart

from snn_data_lake.growth.growth_loop import held_problem
from snn_data_lake.instruments import curiosity_pick as cp
from snn_data_lake.instruments import shared_home as sh
from snn_data_lake.readout import taught_problems as tp
from snn_data_lake.sensorimotor import web_inbox, web_records
from snn_data_lake.substrate import home

THREE = "gs.t2.p4.5"
LIST = [ONE, TWO, THREE]
PASSES = dict.fromkeys(LIST, 9)
ALL = 32


@pytest.fixture
def small(monkeypatch):
    """Eight taught word groups with every word at every place, two per tested split, one epoch."""
    real = tp.gs_deal

    def few(groups):
        out = []
        for g in groups:
            if any(g[p] not in {o[p] for o in out} for p in range(3)):
                out.append(g)
        return tuple([*out, *(g for g in groups if g not in out)][: ALL // 4])

    def deal(seed):
        slots, redraws = real(seed)
        return {
            s: {k: few(v) if k == "teach" else v[:2] for k, v in parts.items()}
            for s, parts in slots.items()
        }, redraws

    monkeypatch.setattr(tp, "gs_deal", deal)
    monkeypatch.setattr(tp, "GS_FIT_EPOCHS", 1)
    _exams(monkeypatch, PASSES)
    yield
    for pid in LIST:
        vars(tp.GS_PROBLEMS[pid]).pop("_items", None)


def _nightly(problems=LIST, **needs):
    return sh.night_practice(list(problems), SEED, picker=cp.Picker(**needs), **OLD)


def _lessons(pid, n=ALL):
    return cp._all_lessons(pid, SEED)[:n]


def _arrive(brain, pid, n=ALL):
    return cp.arrive(brain, pid, SEED, _lessons(pid, n))


def _looks(brain):
    return cp._rows(brain.grower.ledger, cp.LOOK_KIND)


def _opened(brain):
    return [p for p in brain.grower.ledger.problem_ids() if p in tp.GS_PROBLEMS]


@pytest.mark.parametrize("arrive, first", [(8, 1000), (8, 1050), (48, 1000), (48, 1050)])
def test_on_200_lists_it_names_the_problem_the_count_names_every_evening(arrive, first):
    evenings = named = 0
    for seed in range(first, first + 50):
        known = {}

        def evening(still, lib, picked, known=known):
            nonlocal evenings, named
            looks = {}
            for p in still:
                key = p.no, p.n, len(lib)
                if key not in known:
                    X = p.X[: p.n]
                    lessons = [
                        (tuple(x), y) for x, y in zip(X.tolist(), p.y.tolist(), strict=False)
                    ]
                    said = [count.says(r, X).tolist() for r in lib]
                    known[key] = cp.beyond_luck(lessons, said, 64, count.TWO)
                looks[p.no] = known[key], p.n == 128
            mine = cp.choose(looks)
            assert (mine and mine[0]) == (None if picked is None else picked.no)
            evenings, named = evenings + 1, named + (mine is not None)

        count.life(seed, arrive, 64, evening)
    assert evenings == 50 * 60 and named > (1000 if arrive == 48 else 0)


def test_the_list_waits_for_lessons_that_make_sense_and_for_enough_of_them(small):
    with home.throwaway_home():
        brain = _made(_nightly(grown=28))
        try:
            _arrive(brain, ONE, 27)  # an idea fits and all its cells were seen, one lesson too few
            _arrive(brain, TWO, 28)
            _night(brain)
            assert _opened(brain) == [TWO]
            (look,) = _looks(brain)
            assert (look["problem_id"], look["why"], look["lessons"]) == (TWO, "ready", 28)
            assert brain.grower.ledger.ledger(TWO).state == "SOLVED"
            _night(brain)  # nothing new for ONE but TWO's recipe, and still too few lessons
            assert _opened(brain) == [TWO] and _looks(brain)[-1]["problem_id"] is None
            rows = len(brain.grower.ledger.rows())
            _night(brain)  # nothing new at all: nothing is looked at or written
            assert not [r for r in brain.grower.ledger.rows()[rows:] if r["kind"] == cp.LOOK_KIND]
            assert _arrive(brain, ONE, 28) == 1
            _night(brain)
            assert _opened(brain) == [TWO, ONE]
            assert brain.state()["night_practice"] == {"fault": None}
        finally:
            brain.close()


def test_enough_lessons_that_make_no_sense_wait_until_all_are_there(small):
    with home.throwaway_home():
        brain = _made(_nightly(grown=4))
        try:
            _arrive(brain, ONE, 12)  # an idea fits, not all its cells were seen
            _night(brain)
            assert not _opened(brain) and _looks(brain)[-1]["found"] == {ONE: [12, None]}
        finally:
            brain.close()
    with home.throwaway_home():
        brain = _made(_nightly(grown=ALL + 1))  # no problem of this list is ever READY
        try:
            _arrive(brain, ONE, ALL - 1)
            _arrive(brain, THREE)
            _night(brain)
            assert _opened(brain) == [THREE] and _looks(brain)[-1]["why"] == "all lessons"
        finally:
            brain.close()


def test_a_look_changes_nothing_in_the_brain_and_reads_only_what_is_new(small, monkeypatch):
    with home.throwaway_home():
        brain = _made(None)
        try:
            sh.mark(brain.grower.ledger)
            sh.teach(brain, ONE, SEED, **OLD)
            _arrive(brain, TWO, 24)
            before, clock = _result(brain, ONE), brain._g9_actors[ONE].clock
            picker, read = cp.Picker(grown=30, combined=20), []
            real = picker._read
            monkeypatch.setattr(picker, "_read", lambda *a: read.append(a[2]) or real(*a))
            assert picker.pick(brain, LIST, SEED) is None
            assert read == list(_lessons(TWO, 24))
            assert _result(brain, ONE) == before and brain._g9_actors[ONE].clock == clock
            _arrive(brain, TWO, 28)
            assert picker.pick(brain, LIST, SEED) is None
            assert read == list(_lessons(TWO, 28))  # each once
            assert picker._said[(ONE, 0), TWO] == [
                tp.LABELS.index(
                    brain._g9_actors[ONE].read_held([[tp.combo_text(tp.GS, i), "probe", None]])
                )
                for i in _lessons(TWO, 28)
            ]
            assert _looks(brain)[-1]["held_reads"] == 4
            assert picker.pick(brain, LIST, SEED) is None and len(read) == 28  # nothing is new
            actor = brain._g9_actors[ONE]
            monkeypatch.setattr(actor, "factory", {**actor.factory, "corrections": [{}]})
            assert picker.pick(brain, LIST, SEED) is None
            assert read[28:] == list(_lessons(TWO, 28))  # a corrected recipe is asked again
        finally:
            brain.close()


def test_a_picked_problem_is_taught_exactly_as_without_a_picker(small):
    """The learner hears nothing of what the look found: rows, units, weights, answers are equal."""
    got = []
    for picker in (cp.Picker(grown=24), None):
        with home.throwaway_home():
            brain = _made(sh.night_practice([THREE, ONE], SEED, picker=picker, **OLD))
            try:
                if picker is not None:
                    _arrive(brain, THREE)
                    _arrive(brain, ONE)
                _night(brain)
                _night(brain)
                got.append([_result(brain, p) for p in (THREE, ONE)])
            finally:
                brain.close()
    assert got[0] == got[1]


@pytest.mark.parametrize("where", ["before the first start", "in its teaching", "after it"])
def test_after_a_restart_a_picked_problem_goes_on_with_the_lessons_it_had(
    small, monkeypatch, where
):
    ends = []
    for cut in (False, True):
        with home.throwaway_home():
            brain = _made(_nightly(grown=24))
            _arrive(brain, TWO, 26)
            if cut and where == "after it":
                _night(brain)
            elif cut:
                with monkeypatch.context() as stop, pytest.raises(Stop):
                    if where == "in its teaching":
                        _stop(stop, "before the exam", TWO, 2)
                    else:

                        def stopped(*a, **k):
                            raise Stop

                        stop.setattr(sh, "teach", stopped)
                    _night(brain)
            if cut:
                _arrive(brain, TWO)  # too late for TWO
                _arrive(brain, ONE)  # READY with more, and before TWO on the list
                _close_for_restart(brain)
                vars(tp.GS_PROBLEMS[TWO]).pop("_items", None)  # as in a new process
                brain = _made(_nightly(grown=24))
                assert not brain._g9_refused
            try:
                _night(brain)
                assert _opened(brain) == ([TWO, ONE] if cut and where == "after it" else [TWO])
                assert len(tp.GS_PROBLEMS[TWO].items(SEED, "teach")) == 26
                rows, units, *rest = _result(brain, TWO)
                ends.append((rows, units[:9], *rest))  # ONE's nine come after TWO's
                assert brain.state()["night_practice"] == {"fault": None}
            finally:
                brain.close()
    assert ends[0] == ends[1]


def test_the_look_may_stop_between_two_reads_and_lessons_that_come_then_wait(small, monkeypatch):
    with home.throwaway_home():
        brain = _made(None)
        try:
            sh.mark(brain.grower.ledger)
            sh.teach(brain, ONE, SEED, **OLD)
            _arrive(brain, TWO, 26)
            rests = []

            def rest(long):
                assert brain._r2_lock.acquire(blocking=False)
                brain._r2_lock.release()
                rests.append(long)
                _arrive(brain, TWO)

            monkeypatch.setattr(brain, "_practice_rest", rest)
            assert cp.Picker(grown=24).pick(brain, LIST, SEED) == TWO
            assert len(rests) == 26 and _looks(brain)[-1]["lessons"] == 26
            assert tp.GS_PROBLEMS[TWO].items(SEED, "teach") == _lessons(TWO, 26)
        finally:
            brain.close()


def test_wrong_lessons_and_a_list_that_some_order_would_spoil_are_refused(small):
    with home.throwaway_home():
        brain = _made(_nightly([ONE, "gs.q.x3.0"]))
        try:
            with pytest.raises(ValueError, match="LIST_LESSON"):
                cp.arrive(
                    brain,
                    ONE,
                    SEED,
                    [_lessons(ONE)[0], tp.GS_PROBLEMS[ONE].items(SEED, "validation")[0]],
                )
            assert not cp._rows(brain.grower.ledger, cp.LESSON_KIND)
            assert _arrive(brain, ONE, 3) == 3 and _arrive(brain, ONE, 3) == 0
            _night(brain)
            assert "LIST_ORDER" in brain.state()["night_practice"]["fault"]
            assert not _opened(brain)
        finally:
            brain.close()


def test_two_held_recipes_need_their_own_number_and_all_four_pairs_of_answers():
    texts = list(itertools.product((0, 1), (0, 1), (0, 1), (0,), (0,)))
    a, b = [i[0] for i in texts], [i[1] for i in texts]
    both = [(i, i[0] & i[1]) for i in texts]
    assert cp.beyond_luck(both, [a, b], grown=99, combined=8) == 8 - 4
    assert cp.beyond_luck(both, [a, b], grown=99, combined=9) is None
    assert cp.beyond_luck(both, [a, b], grown=99) is None  # growth is all there is
    assert cp.beyond_luck(both, [a, a], grown=99, combined=8) is None


def test_two_held_recipes_at_36_lessons_wait_for_as_many_as_a_grown_step():
    """Until a night can build the group that combines two (A and B, 2026-12-28)."""
    items = tp.GS_PROBLEMS[TWO].items(SEED, "teach")
    a, b = [i[0] % 2 for i in items], [i[1] % 2 for i in items]
    lessons = [(i, x & y) for i, x, y in zip(items, a, b, strict=True)]
    usual = cp.Picker()
    bits = [
        cp.beyond_luck(lessons[:n], [a[:n], b[:n]], usual.grown, usual.combined)
        for n in (36, 95, 96)
    ]
    assert bits[:2] == [None, None] and bits[2] > 0
    assert cp.beyond_luck(lessons[:36], [a[:36], b[:36]], usual.grown, combined=36) > 0


def test_a_brain_without_a_picker_is_taught_all_lessons_after_one_with_a_picker(small):
    """Both in one process: the short list sits on the problem itself."""
    for practice, n in ((_nightly(grown=24), 26), (sh.night_practice([TWO], SEED, **OLD), ALL)):
        with home.throwaway_home():
            brain = _made(practice)
            try:
                _arrive(brain, TWO, 26)
                _night(brain)
                (opened,) = [r for r in brain.grower.ledger._problem_rows(TWO) if r["op"] == "open"]
                assert opened["n_codes"] == len(tp.GS_PROBLEMS[TWO].items(SEED, "teach")) == n
            finally:
                brain.close()


def test_narrowed_lessons_pass_on_what_else_the_problem_is_asked(small, monkeypatch):
    """PR 227 gives `_items` a third argument, and the exam's reads always pass it."""
    asked, real = [], tp.Problem._items
    monkeypatch.setattr(
        tp.Problem,
        "_items",
        lambda self, seed, split, *more: asked.append(more) or real(self, seed, split),
    )
    problem = tp.GS_PROBLEMS[ONE]
    cp.Picker._narrow(problem, _lessons(ONE, 5), SEED)
    assert problem._items(SEED, "teach", "exam") == _lessons(ONE, 5)
    assert len(problem._items(SEED, "validation", "exam")) == 8
    assert asked.count(("exam",)) == 2


def test_an_idea_that_luck_could_fit_is_not_ready():
    texts = [(p, 0, r, 0, 0) for p in (0, 1) for r in range(6)]  # each of p's twelve cells once
    bits = cp.beyond_luck([(i, i[0]) for i in texts], [], grown=12)
    assert -3 < bits < 0
    assert cp.choose({0: (bits, False)}) is None
    assert cp.choose({0: (bits, False), 1: (None, True)}) == (1, "all lessons")


def test_the_look_is_told_no_exam_text(small, monkeypatch):
    asked = []
    real = tp.Problem._items
    monkeypatch.setattr(
        tp.Problem,
        "_items",
        lambda self, seed, split: asked.append(split) or real(self, seed, split),
    )
    with home.throwaway_home():
        brain = _made(None)
        try:
            for pid in LIST:
                _arrive(brain, pid, 24)
            asked.clear()
            assert cp.Picker(grown=24).pick(brain, LIST, SEED) in LIST
            assert set(asked) == {"teach"}
        finally:
            brain.close()


def test_corrections_of_a_picked_problem_survive_a_crash(small):
    """The picker narrows a problem in this process only, and the journal is replayed before any
    night: a correction finds the taught texts in the actor's own binding (reviewer C)."""
    who = {"teacher": "test:fixture", "time": "2026-12-28T06:00:00Z"}
    with home.throwaway_home():
        brain = _made(None)
        try:
            _arrive(brain, TWO, 26)
            _nightly([TWO], grown=24)(brain)
            actor = brain._g9_actors[TWO]
            assert actor.reader.solved is not None and len(actor.saved_episodes()) == 26
            assert brain._flush_interaction_learner()

            def correct(turns):
                actor = brain._g9_actors[TWO]
                new = next(x for x in actor.reader.labels if x != actor.read_held(turns))
                return brain.correct_posed(TWO, turns, new, **who)["op"]

            for turns in actor.saved_episodes()[:4]:
                correct(turns)
            digest = brain._g9_actors[TWO].held_digest()
            brain._r2_close("constructed_crash", RuntimeError("after the corrections"))
            vars(tp.GS_PROBLEMS[TWO]).pop("_items", None)  # a fresh process has not met the picker
            _close_for_restart(brain)
            brain = _made(None)
            assert brain._r2_fault is None and not brain._g9_refused
            actor = brain._g9_actors[TWO]
            assert actor.held_digest() == digest and len(actor.saved_episodes()) == 26
            # by day, before any night narrows it again: judged on the same 26 texts
            assert [correct(turns) for turns in actor.saved_episodes()[6:8]] == ["correct"] * 2
        finally:
            brain.close()


@pytest.mark.parametrize("saved", [False, True])
def test_after_a_restart_a_night_without_the_picker_asks_the_taught_lessons_alone(small, saved):
    """Reviewers C and D: the solved problem was read on all its lessons, so the next one ended
    for good as "brain lost", or (`saved`) learning closed over a missed change that was none."""
    plan = {"saved": True} if saved else {}
    with home.throwaway_home():
        brain = _made(None)
        try:
            _arrive(brain, TWO, 26)
            sh.night_practice([TWO], SEED, picker=cp.Picker(grown=24), **plan, **OLD)(brain)
            assert brain._g9_actors[TWO].reader.solved is not None
            texts = {ep[0][0] for ep in brain._g9_actors[TWO].saved_episodes()}
            record = brain.held_output_record(TWO)
            assert len(texts) == len(record["items"]) == 26
            vars(tp.GS_PROBLEMS[TWO]).pop("_items", None)  # a fresh process has not met the picker
            _close_for_restart(brain)
            brain = _made(sh.night_practice([TWO, THREE], SEED, **plan, **OLD))
            assert brain.held_output_record(TWO) == record
            held = held_problem(tp.GS_PROBLEMS[TWO], SEED, brain._g9_actors[TWO].first_round())
            assert set(held.texts) == texts
            _night(brain)
            assert brain.state()["night_practice"] == {"fault": None} and brain._r2_fault is None
            assert brain.grower.ledger.ledger(THREE).state == "SOLVED"
            assert brain.held_output_record(TWO) == record
        finally:
            brain.close()


def _look_up(name="K2", line="higher than 4,000 m"):
    """The owner wants one question looked up; the lookup's switch is not touched."""
    (web_inbox.folder() / "titles.txt").write_bytes(b"K2\n")
    web_records.main(["--says", name, line, "look it up"])


def _waiting():
    return [web_inbox.question(p) for p in web_inbox.folder("outbox").glob("*.json")]


@pytest.mark.parametrize("on", [True, False])
def test_web_questions_go_out_before_the_look_and_only_with_the_lookup_on(small, monkeypatch, on):
    with home.throwaway_home():
        brain = _made(_nightly(grown=24))
        try:
            _look_up()
            if on:
                (web_inbox.folder() / "ON").touch()
            _arrive(brain, TWO, 26)
            out, real = [], cp.choose
            monkeypatch.setattr(cp, "choose", lambda looks: out.append(_waiting()) or real(looks))
            _night(brain)
            assert out == [[("K2", "higher than 4,000 m")] if on else []]
            assert _opened(brain) == [TWO] and _looks(brain)[-1]["lessons"] == 26
            assert brain.state()["night_practice"] == {"fault": None}
        finally:
            brain.close()


def test_an_error_in_the_web_step_costs_no_practice_and_a_stopped_brain_opens_nothing(
    small, monkeypatch
):
    def broken(brain):
        brain._r2_fault = fault
        raise OSError("a file is in use")

    monkeypatch.setattr(cp.web_think, "look_again", broken)
    for fault, opened in ((None, [TWO]), ({"cause": "made up"}, [])):
        with home.throwaway_home():
            brain = _made(None)
            try:
                _arrive(brain, TWO, 26)
                night = _nightly(grown=24)
                if fault is None:
                    night(brain)
                else:
                    with pytest.raises(RuntimeError, match="NIGHT_NOT_READY"):
                        night(brain)
                assert _opened(brain) == opened
            finally:
                brain._r2_fault = None
                brain.close()


def test_a_night_without_a_picker_leaves_web_questions_alone(small, monkeypatch):
    monkeypatch.setattr(cp.web_think, "look_again", lambda brain: pytest.fail("no picker"))
    with home.throwaway_home():
        brain = _made(sh.night_practice([ONE], SEED, **OLD))
        try:
            _night(brain)
            assert _opened(brain) == [ONE]
        finally:
            brain.close()
