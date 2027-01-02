"""Night practice with `practice_live`: its thread, its limits, and the way back after a void end

Scratch homes, eight taught texts, exposed seed 9900: bookkeeping, not learning."""

import threading
import time
from types import SimpleNamespace

import pytest
from test_g3_shared_home import ONE, SEED, TWO, _exams, _small
from test_night_practice import OLD, PASSES, _night, _result, _solved_one
from test_r2_replay_hydration import _close_for_restart

from snn_data_lake.engine import learn_daemon
from snn_data_lake.engine.brain import Brain, make_brain
from snn_data_lake.infra.cockpit import Acts, Turns
from snn_data_lake.instruments import combined_skill
from snn_data_lake.instruments import shared_home as sh
from snn_data_lake.instruments.curiosity_pick import Picker
from snn_data_lake.readout import corrections
from snn_data_lake.readout import posed_problem as pp
from snn_data_lake.readout.taught_problems import GS_PROBLEMS, LABELS
from snn_data_lake.substrate import home
from snn_data_lake.training import many_brains as mb


@pytest.fixture(autouse=True)
def small(monkeypatch):
    _small(monkeypatch)


def _exam_wrong(monkeypatch, wrong):
    """What `lift_void` finds when it reads an exam again: tiny problems pass no real one."""
    monkeypatch.setattr(pp, "relearn_check", lambda *a: (96, wrong))


def _made(practice, live=True):
    home.require_isolated_home()
    kw = {"night_practice": practice, "practice_live": live}
    return make_brain(seed=SEED, persist=True, multi_problem_port=True, day_period=20, **kw)


class Writes:
    """Practice in pieces that only writes: `size` bytes a piece, `pieces` pieces a night."""

    def __init__(self, size=0, pieces=1):
        self.size, self.pieces, self.running, self.calls = size, pieces, False, 0

    def __call__(self, brain):
        self.calls += 1
        self.running = self.calls % self.pieces != 0
        brain._append_budget.on_append(0x01, self.size)


class Holds:
    """A piece that lasts until the test lets it go."""

    running = False

    def __init__(self):
        self.began, self.go = threading.Event(), threading.Event()

    def __call__(self, brain):
        self.began.set()
        assert self.go.wait(60)


def _state(brain):
    brain.practice_busy(None)
    return brain.state()["night_practice"]


def test_practice_on_its_own_thread_teaches_as_a_plain_teach_does(monkeypatch):
    _exams(monkeypatch, PASSES)
    ends = []
    for live in (True, False):
        with home.throwaway_home():
            practice = sh.night_practice([ONE], SEED, piece=50, **OLD)
            brain = _made(practice if live else None, live)
            try:
                if live:
                    for _ in range(4000):
                        brain.tick()
                        brain.practice_busy(None)
                        known = ONE in brain.grower.ledger.problem_ids()
                        if known and _solved_one(brain) and not practice.running:
                            break
                    state = _state(brain)
                    assert state["fault"] is None and state["waits"] is None
                    assert state["total_bytes"] >= state["night_bytes"] > 0
                else:
                    sh.mark(brain.grower.ledger)
                    sh.teach(brain, ONE, SEED, **OLD)
                ends.append(_result(brain, ONE))
            finally:
                brain.close()
    assert ends[0] == ends[1]


def test_a_stop_is_served_while_a_piece_runs_and_all_else_waits():
    with home.throwaway_home():
        practice = Holds()
        brain = _made(practice)
        acts = Acts()
        turns = Turns(acts)
        arm = brain.brain.arm.arm
        try:
            _night(brain)  # comes back although the piece goes on
            assert practice.began.wait(30) and brain.practice_busy()
            loop = threading.Thread(
                target=learn_daemon._stops_while, args=(brain, turns, acts, brain.practice_busy)
            )
            loop.start()
            for stop in ("queue", "chat"):
                move, _ = acts.submit("ENGAGE")
                hello = turns.submit("hello")
                time.sleep(0.2)
                assert acts.result(move) is None and turns.result(hello) is None and not arm.stopped
                asked = time.monotonic()
                acts.submit("EMERGENCY_STOP") if stop == "queue" else turns.submit(
                    "STOP! emergency"
                )
                while not (arm.stopped and arm.latch_source):  # the arm steps once between the two
                    assert time.monotonic() - asked < 2
                    time.sleep(0.001)
                assert brain.practice_busy() and arm.latch_source == "operator"
                arm.apply("HOME", deliberate=True)
            assert turns.pending() == 3  # each still gets its reply
            practice.go.set()
            loop.join(30)
            assert not loop.is_alive() and not brain.practice_busy()
        finally:
            practice.go.set()
            brain.close()


def test_an_error_while_looking_for_a_stop_does_not_end_the_looking(monkeypatch, capsys):
    acts, busy, looks = Acts(), [True], []
    turns = Turns(acts)
    arm = SimpleNamespace(stopped=False)
    brain = SimpleNamespace(brain=SimpleNamespace(arm=SimpleNamespace(arm=arm)))

    def broken(b):
        looks.append(1)
        if len(looks) == 3:
            acts.submit("EMERGENCY_STOP")
        raise ValueError("x")

    def pump(b, budget):
        acts._next()
        arm.stopped, busy[0] = True, False

    monkeypatch.setattr(turns, "has_stop", broken)
    monkeypatch.setattr(acts, "pump", pump)
    learn_daemon._stops_while(brain, turns, acts, lambda seconds: busy[0])
    assert arm.stopped and len(looks) == 3
    assert capsys.readouterr().out.count("stop err: ValueError: x") == 1


def test_a_line_that_cannot_be_read_hides_no_later_stop():
    def interpret(text):
        if text == "bad":
            raise ValueError(text)
        return {"command": "EMERGENCY_STOP" if text == "stop" else None}

    brain = SimpleNamespace(brain=SimpleNamespace(_nl=SimpleNamespace(interpret=interpret)))
    turns = Turns()
    turns.submit("bad")
    assert not turns.has_stop(brain)
    turns.submit("stop")
    assert turns.has_stop(brain) and turns.pending() == 2
    for text in ("Estop now", "EMERGENCY_STOP"):  # words that the arm's own reader doesn't know
        turns = Turns()
        turns.submit(text)
        assert turns.has_stop(brain), text


def test_the_next_tick_and_closing_wait_for_the_piece():
    with home.throwaway_home():
        practice = Holds()
        brain = _made(practice)
        try:
            _night(brain)
            step = brain._step
            threading.Timer(0.3, practice.go.set).start()
            brain.tick()
            assert practice.go.is_set() and brain._step == step + 1
        finally:
            practice.go.set()
            brain.close()


def test_a_slow_correction_leaves_stops_served(monkeypatch):
    acts, stopped = Acts(), threading.Event()
    arm = SimpleNamespace(stopped=False)
    brain = SimpleNamespace(brain=SimpleNamespace(arm=SimpleNamespace(arm=arm)))
    monkeypatch.setattr(acts, "pump", lambda b, budget: (acts._next(), stopped.set()))
    acts.submit("EMERGENCY_STOP")
    turns = Turns(acts)
    assert learn_daemon._aside(brain, turns, acts, lambda b: stopped.wait(10)) is True
    with pytest.raises(KeyError):
        learn_daemon._aside(brain, turns, acts, lambda b: {}["x"])


def test_a_slow_correction_typed_in_chat_leaves_stops_served(monkeypatch):
    with home.throwaway_home():
        brain = _made(None, live=False)
        arm, acts, main = brain.brain.arm.arm, Acts(), threading.get_ident()
        turns = Turns(acts)

        def slow(b, message):
            with b._r2_lock:  # as a correction does: the main thread must not hold it
                assert threading.get_ident() != main and not arm.stopped
                acts.submit("EMERGENCY_STOP")
                end = time.monotonic() + 10
                while not arm.stopped and time.monotonic() < end:
                    time.sleep(0.01)
                return f"stopped meanwhile: {arm.stopped}"

        monkeypatch.setattr(corrections, "chat", slow)
        try:
            tid = turns.submit("correct p: a b = X")
            learn_daemon._pump_cockpit(brain, turns, acts)
            assert turns.result(tid)["reply"] == "stopped meanwhile: True"
            # talk is no correction: a typed HOME must not clear a stop that came after it
            seen = []
            monkeypatch.setattr(
                corrections, "chat", lambda b, m: seen.append(threading.get_ident())
            )
            turns.submit("home")
            learn_daemon._pump_cockpit(brain, turns, acts)
            assert seen == [main] and not arm.stopped
        finally:
            brain.close()


def test_the_night_limit_counts_all_pieces_of_a_night(monkeypatch):
    monkeypatch.setattr(Brain, "PRACTICE_LIVE_NIGHT_BYTES", 1000)
    with home.throwaway_home():
        practice = Writes(600, pieces=3)
        brain = _made(practice)
        try:
            _night(brain)
            assert _state(brain)["fault"] is None
            brain.tick()
            assert _state(brain)["fault"].startswith("PRACTICE_BYTES: 1")  # 1200 and its own note
            brain.tick()
            assert practice.calls == 2
        finally:
            brain.close()


def test_the_total_outlives_a_restart_and_counts_a_killed_piece(monkeypatch):
    monkeypatch.setattr(Brain, "PRACTICE_LIVE_TOTAL_BYTES", 10**7)
    with home.throwaway_home():
        brain = _made(Writes(600))
        _night(brain)
        first = _state(brain)["total_bytes"]
        assert 600 <= first < 1000  # its own note counts too
        lake = brain._lake_bytes()
        _close_for_restart(brain)
        brain = _made(Writes(600))
        assert _state(brain)["total_bytes"] == first
        brain._practice_keep(lake)  # as a piece that started there and never ended
        _close_for_restart(brain)
        brain = _made(None, live=False)  # a start without the switch settles it too
        settled = brain._practice_total
        assert settled > first and home.load_state("night_practice.json")["piece_from"] is None
        _close_for_restart(brain)
        brain = _made(Writes(10**7))
        counted = _state(brain)["total_bytes"]
        assert counted == settled
        _close_for_restart(brain)
        practice = Writes(10**7)
        brain = _made(practice)
        try:
            assert _state(brain)["total_bytes"] == counted  # once, not at every start
            for _ in range(2):
                _night(brain)
            assert "PRACTICE_TOTAL" in _state(brain)["fault"] and practice.calls == 1
        finally:
            brain.close()


def test_a_full_disk_makes_practice_wait_not_end(monkeypatch):
    with home.throwaway_home():
        practice = Writes()
        brain = _made(practice)
        try:
            with monkeypatch.context() as m:
                m.setattr(Brain, "PRACTICE_LIVE_FREE_BYTES", 10**18)
                _night(brain)
                assert "PRACTICE_DISK" in _state(brain)["waits"] and practice.calls == 0
            monkeypatch.setattr(Brain, "PRACTICE_LIVE_FREE_BYTES", 0)
            _night(brain)
            state = _state(brain)
            assert state["waits"] is state["fault"] is None and practice.calls == 1
        finally:
            brain.close()


def test_whole_problems_are_refused_and_an_error_in_a_piece_is_shown():
    def whole(brain):
        raise AssertionError("never called")

    class Breaks(Writes):
        def __call__(self, brain):
            raise SystemExit("broken")

    for practice, name in ((whole, "PRACTICE_LIVE_PIECES"), (Breaks(), "SystemExit: broken")):
        with home.throwaway_home():
            brain = _made(practice)
            try:
                _night(brain)
                assert name in _state(brain)["fault"]
                assert brain.tick() == "asleep"
            finally:
                brain.close()


def test_a_real_fault_of_the_core_is_lifted_only_after_a_restart(monkeypatch):
    def broken(*a, **kw):
        raise IndexError("x")

    settings = {**OLD, "exam": "exam.v2"}
    with home.throwaway_home():
        brain = _made(None, live=False)
        sh.mark(brain.grower.ledger)
        with monkeypatch.context() as m:
            m.setattr(mb, "attempt", broken)
            sh.teach(brain, ONE, SEED, core="many_brains.v2", **settings)
        assert sh.outcome(brain, ONE)["result"] == sh.CORE_VOID
        with pytest.raises(sh.LedgerError, match="VOID_NOT_READY: _r2_fault"):
            sh.lift_void(brain, "yes")
        _close_for_restart(brain)
        brain = _made(None, live=False)
        try:
            row = sh.lift_void(brain, "Luan: go on")
            ((pid, why),) = row["voids"]
            assert pid == ONE and "IndexError" in why
            assert row["never_begun"] == [] and brain.grower.ledger.run_ended(ONE)
            before = len(brain.grower.ledger.rows())
            with pytest.raises(sh.LedgerError, match="VOID_CORE_OFF"):
                sh.teach(brain, TWO, SEED, core="many_brains.v2", **settings)
            assert len(brain.grower.ledger.rows()) == before
        finally:
            brain.close()


def _void(brain, pid):
    ledger = brain.grower.ledger
    ledger.open_problem(pid, 8, exam=True)
    ledger.set_state(pid, "UNSOLVED", reason=sh.CORE_VOID, refusal=f"{pid}: planted")


def test_one_void_end_can_be_lifted_once_and_only_with_every_answer_kept(monkeypatch):
    _exams(monkeypatch, PASSES)
    third = "gs.t0.p3.1"
    with home.throwaway_home():
        brain = _made(None, live=False)
        try:
            ledger = brain.grower.ledger
            sh.mark(ledger)
            sh.teach(brain, ONE, SEED, **OLD)
            assert _solved_one(brain)
            with pytest.raises(sh.LedgerError, match="VOID_NONE"):
                sh.lift_void(brain, "yes")
            _void(brain, third)
            _void(brain, "gs.t2.p3.0")
            with pytest.raises(sh.LedgerError, match="VOID_WORDS"):
                sh.lift_void(brain, " ")
            with monkeypatch.context() as m:
                m.setattr(brain, "_r2_fault", {"cause": "x"})
                with pytest.raises(sh.LedgerError, match="VOID_NOT_READY: _r2_fault"):
                    sh.lift_void(brain, "yes")
            with monkeypatch.context() as m:
                had = brain.grower._solve_snapshots()[ONE]
                m.setattr(
                    "snn_data_lake.growth.growth_loop.held_items", lambda *a: [False] * len(had)
                )
                with pytest.raises(sh.LedgerError, match="VOID_LOST"):
                    sh.lift_void(brain, "yes")
            assert sh.void_row(ledger)["problem_id"] == third
            _exam_wrong(monkeypatch, 1)
            with pytest.raises(sh.LedgerError, match="VOID_LOST: .* 1 of the 96 texts"):
                sh.lift_void(brain, "yes")
            group = {"seed": SEED, "composite": {"parts": ["a part"]}}
            part = SimpleNamespace(factory={"corrections": [{"new": "GOAL"}]})
            with monkeypatch.context() as m:  # a group one of whose parts was corrected
                m.setitem(brain._g9_actors, ONE, SimpleNamespace(factory=group))
                m.setitem(brain._g9_actors, "a part", part)
                m.setattr("snn_data_lake.growth.growth_loop.held_items", lambda *a: had)
                m.setattr("snn_data_lake.growth.growth_loop._check_failed", lambda *a: "moved")
                with pytest.raises(sh.LedgerError, match="VOID_CORRECTED: .* moved"):
                    sh.lift_void(brain, "yes")
            _exam_wrong(monkeypatch, 0)
            ledger.record_event({"kind": sh.START_KIND, "problem_id": third})
            _void(brain, "gs.t5.p3.1")  # a group that a night began: it has no start row
            built = {
                "kind": pp.COMBINED_BUILD_KIND,
                "problem_id": "gs.t5.p3.1",
                "parts": [ONE, TWO],
            }
            ledger.record_event(built)
            night = sh.night_practice([third, TWO], SEED, combine=True, **OLD)
            with pytest.raises(RuntimeError, match=f"NIGHT_NOT_READY: {third} ended void"):
                night(brain)
            row = sh.lift_void(brain, "Luan: go on")
            assert row["problem_id"] == third and row["still_right"][ONE] > 0
            assert [pid for pid, _ in row["voids"]] == [third, "gs.t2.p3.0", "gs.t5.p3.1"]
            assert row["never_begun"] == ["gs.t2.p3.0"] and row["counts_for_a_claim"] is False
            assert sh.void_row(ledger) is None
            asked = []
            monkeypatch.setattr(combined_skill, "combine", lambda b, pid, s: asked.append(pid))
            night(brain)  # it practises again, and the void one stays ended
            assert ledger.ledger(TWO).state == "SOLVED" and asked == [TWO]
            assert ledger.ledger(third).state == "UNSOLVED"
            assert ledger.run_ended(third) and not ledger.run_ended("gs.t2.p3.0")
            _void(brain, "gs.t2.p3.0")  # a new void end counts again
            assert ledger.run_ended("gs.t2.p3.0")
            with pytest.raises(sh.LedgerError, match="VOID_TWICE"):
                sh.lift_void(brain, "yes")
        finally:
            brain.close()


def test_a_problem_picked_with_fewer_lessons_is_checked_on_those(monkeypatch):
    """After a restart only the reader's own binding knows which lessons it had."""
    _exams(monkeypatch, PASSES)
    problem = GS_PROBLEMS[ONE]
    items = problem.items(SEED, "teach")
    with home.throwaway_home():
        brain = _made(None, live=False)
        sh.mark(brain.grower.ledger)
        Picker._narrow(problem, items[:-4], SEED)
        try:
            sh.teach(brain, ONE, SEED, **OLD)
        finally:
            vars(problem).pop("_items", None)  # as in a new process
        had = brain.grower._solve_snapshots()[ONE]
        assert _solved_one(brain) and len(had) == len(items) - 4
        _void(brain, "gs.t0.p3.1")
        _close_for_restart(brain)
        brain = _made(None, live=False)
        _exam_wrong(monkeypatch, 0)
        try:
            row = sh.lift_void(brain, "Luan: go on")
            assert sum(map(bool, had)) <= row["still_right"][ONE] <= len(had)
        finally:
            brain.close()


def test_a_corrected_rule_is_taken_back_before_the_lift(monkeypatch):
    """Its exam answers moved because the owner said so; the refusal names the way out (A)."""
    _exams(monkeypatch, PASSES)
    for name, limit in {"RULE_SEEN": (0, 0), "RULE_TEXTS": 1, "RULE_REST": 1.0}.items():
        monkeypatch.setattr(pp, name, limit)  # eight texts are too few for the real limits
    who = {"teacher": corrections.TEACHERS[0], "time": "2027-01-01T20:00:00Z"}
    with home.throwaway_home():
        brain = _made(None, live=False)
        try:
            sh.mark(brain.grower.ledger)
            sh.teach(brain, ONE, SEED, **OLD)

            def exam():
                return [answer for answer, _ in pp.relearn_reads(brain._g9_actors[ONE])]

            solved = (
                exam()
            )  # a tiny problem passes no real exam: these answers stand for the right ones
            monkeypatch.setattr(
                pp,
                "relearn_check",
                lambda *a: (len(solved), sum(x != y for x, y in zip(solved, exam(), strict=True))),
            )
            actor = brain._g9_actors[ONE]
            for turns in actor.saved_episodes():
                old = actor.read_held(turns)
                new = next(label for label in LABELS if label != old)
                try:
                    row = brain.correct_rule(ONE, turns[0][0].split(), new, **who)
                except pp.PosedRefused:
                    continue
                if row["op"] == "correct_rule":
                    break
            assert row["op"] == "correct_rule" and exam() != solved
            _void(brain, "gs.t0.p3.1")
            with pytest.raises(sh.LedgerError, match="VOID_CORRECTED: .*: undo"):
                sh.lift_void(brain, "yes")
            brain.undo_rule(ONE, **who)
            assert exam() == solved
            assert sh.lift_void(brain, "Luan: go on")["never_begun"] == ["gs.t0.p3.1"]
        finally:
            brain.close()


def test_a_problem_ended_void_before_its_first_lesson_is_taught_after_the_lift(monkeypatch):
    """The home was void, so `teach` ended it untouched; the exam is read for real on the way."""
    _exams(monkeypatch, PASSES)
    read, real = [], pp.relearn_check

    def check(*a):
        read.append(real(*a))
        return read[-1][0], 0

    monkeypatch.setattr(pp, "relearn_check", check)
    with home.throwaway_home():
        brain = _made(None, live=False)
        try:
            ledger = brain.grower.ledger
            sh.mark(ledger)
            sh.teach(brain, ONE, SEED, **OLD)
            _void(brain, "gs.t0.p3.1")
            assert sh.teach(brain, TWO, SEED, **OLD).reason == sh.CORE_VOID
            assert sh.teach(brain, TWO, SEED, **OLD).attempts == 0
            assert TWO in sh.lift_void(brain, "Luan: go on")["never_begun"]
            assert len(read) == 1 and read[0][0] > 0
            assert sh.teach(brain, TWO, SEED, **OLD).state == "SOLVED"
            assert sh.outcome(brain, TWO)["result"] == "passed"
        finally:
            brain.close()


def test_the_owners_line_lifts_a_void_end_after_the_restart(monkeypatch):
    """From chat to the ledger; the line waits while the fault of this process stands."""

    def broken(*a, **kw):
        raise IndexError("x")

    line = "lift void: the core is repaired"
    with home.throwaway_home():
        brain = _made(None, live=False)
        sh.mark(brain.grower.ledger)
        assert "no void end" in brain.respond(line, human=True)["reply"]
        with monkeypatch.context() as m:
            m.setattr(mb, "attempt", broken)
            sh.teach(brain, ONE, SEED, core="many_brains.v2", **{**OLD, "exam": "exam.v2"})
        with monkeypatch.context() as m:
            m.setattr(brain, "corrections_off", lambda: True)
            assert "CORRECT_LIVE" in brain.respond(line, human=True)["reply"]
        assert not list(corrections.folder().glob("*.json"))
        assert "Restart me first" in brain.respond(line, human=True)["reply"]
        assert corrections.step(brain) == {}
        (path,) = corrections.folder().glob("*.json")
        kept = path.read_text()
        _close_for_restart(brain)
        brain = _made(None, live=False)
        try:
            ledger = brain.grower.ledger
            assert sh.void_row(ledger)["problem_id"] == ONE
            assert corrections.step(brain)[path.name].startswith("done: this home may learn again")
            assert sh.void_row(ledger) is None and not path.exists()
            (row,) = [r for r in ledger.events() if r.get("kind") == sh.VOID_LIFTED]
            assert line in row["said"] and corrections.TEACHERS[0] in row["said"]
            path.write_text(kept)  # a stop before the file was removed
            assert "in effect already" in corrections.step(brain)[path.name]
            corrections.say(line)
            ((_, came),) = corrections.step(brain).items()
            assert came.startswith("not changed: VOID_NONE")
        finally:
            brain.close()
