"""quiet.v1 (g3-growth-loop.md amendment (p) 13): an attempt ends after one whole scheduled epoch in
which no lesson made a deposit, or heard or left a waiting return signal. Tiny problems, throwaway
homes and an exposed seed: the bookkeeping and the claim of equality, not learning."""

import functools

import pytest
import test_g3_shared_home as base
from test_g3_shared_home import ONE, SEED, TWO, Stop, _restarted, _run_all, _small

from snn_data_lake.growth import growth_loop as gl
from snn_data_lake.growth.growth_loop import CanonicalGrowthAdapter as Adapter
from snn_data_lake.growth.growth_loop import LedgerError
from snn_data_lake.instruments import growth_confirm as gc
from snn_data_lake.instruments import shared_home as sh
from snn_data_lake.readout import posed_problem as pp
from snn_data_lake.readout import taught_problems as tp
from snn_data_lake.substrate import home

QUIET, EPOCHS, LESSONS = "quiet.v1", 12, 8
BOTH = {ONE: 9, TWO: 9}


@pytest.fixture(autouse=True)
def small(monkeypatch):
    _small(monkeypatch)
    monkeypatch.setattr(tp, "GS_FIT_EPOCHS", EPOCHS)


@pytest.fixture
def brain():
    with home.throwaway_home():
        made = gc.make(SEED)
        sh.mark(made.grower.ledger)
        try:
            yield made
        finally:
            if not getattr(made, "_r2_draft_closed", False):
                made.close()


@pytest.fixture
def quiet(monkeypatch):
    monkeypatch.setattr(sh, "teach", functools.partial(sh.teach, quiet=QUIET))


def _taught(rows):
    return [r["check"]["epochs"] for r in rows if type(r) is dict and r["op"] == "attempt"]


def _without_epochs(out):
    def plain(r):
        if type(r) is dict and "check" in r:
            return {**r, "check": {k: v for k, v in r["check"].items() if k != "epochs"}}
        return r

    return [(*o[:2], [plain(r) for r in o[2]], *o[3:]) for o in out]


@pytest.fixture(scope="module")
def runs():
    return {}


def _quiet_run(monkeypatch, runs):
    if "quiet" not in runs:
        with monkeypatch.context() as m:
            m.setattr(sh, "teach", functools.partial(sh.teach, quiet=QUIET))
            runs["quiet"] = _run_all(monkeypatch, BOTH)
    return runs["quiet"]


# ---- the claim ----
def test_a_brain_that_ends_its_attempts_early_is_the_brain_that_does_not(monkeypatch, runs):
    """Two problems, the second in trials: every exam, reader, unit, row and lesson count. In the
    long run no lesson after the early end was anything but quiet."""
    late, real = [], Adapter.attempt

    def attempt(self, epochs):
        out = real(self, epochs)
        actor = self._require_engine()[1]
        late.append(actor.quiet_epochs(actor.teaches - EPOCHS * LESSONS))
        return out

    out, read, _ = _quiet_run(monkeypatch, runs)
    with monkeypatch.context() as m:
        m.setattr(Adapter, "attempt", attempt)
        long_out, long_read, _ = _run_all(monkeypatch, BOTH)
    assert _without_epochs(out) == long_out and read == long_read
    taught = [k for o in out for k in _taught(o[2])]
    assert taught == late
    assert 1 < min(taught) < EPOCHS  # some attempt did end early


def test_the_skipped_epochs_are_one_event_before_the_exam(brain, monkeypatch, quiet):
    ops, real = [], pp.PosedActor.effect

    def effect(self, value, **k):
        ops.append((value["op"], value.get("lessons", 1)))
        return real(self, value, **k)

    base._exams(monkeypatch, {ONE: 9})
    monkeypatch.setattr(pp.PosedActor, "effect", effect)
    sh.teach(brain, ONE, SEED)
    rests = [n for op, n in ops if op == "rest"]
    taught = _taught(brain.grower.ledger._problem_rows(ONE))
    assert rests == [(EPOCHS - k) * LESSONS for k in taught if k < EPOCHS] and rests
    machine_check = LESSONS  # one epoch of a reader outside the brain, amendment (p) 9 point 5
    assert sum(op == "teach" for op, _ in ops) == machine_check + LESSONS * sum(taught)
    assert brain._g9_actors[ONE].teaches == LESSONS * EPOCHS * len(taught)


# ---- a stop ----
def _stop_at(monkeypatch, where):
    """`where`: "inside" the quiet epoch, "between" its end and the event, "after" the event; the
    last also in a "trial" and, when that is written down, in its "bracket"."""
    Brain = __import__("snn_data_lake.engine.brain", fromlist=["Brain"]).Brain
    lesson, source, door = Brain.learn_part_d_episode, Brain._g9_apply_source, Brain._g9_door

    def in_quiet_epoch(self, pid, *a, **k):
        actor = self._g9_actors[pid]
        if where == "inside" and actor.teaches % LESSONS == 4 and actor.teaches - actor.busy > 4:
            raise Stop(where)
        return lesson(self, pid, *a, **k)

    def at_event(self, value, **k):
        if value["op"] == "rest" and where == "between":
            raise Stop(where)
        out = source(self, value, **k)
        if value["op"] == "rest" and where == "after":
            raise Stop(where)
        return out

    def at_door(self, value, *, ticket=None, mode):
        out = door(self, value, ticket=ticket, mode=mode)
        if value["op"] == "rest" and mode == where:
            raise Stop(where)
        return out

    monkeypatch.setattr(Brain, "_g9_door", at_door)
    monkeypatch.setattr(Brain, "learn_part_d_episode", in_quiet_epoch)
    monkeypatch.setattr(Brain, "_g9_apply_source", at_event)


@pytest.mark.parametrize(
    "where, pid",
    [("inside", ONE), ("between", ONE), ("after", ONE), ("trial", TWO), ("bracket", TWO)],
)
def test_a_stop_around_the_early_end_changes_nothing(monkeypatch, runs, quiet, where, pid):
    want, read, _ = _quiet_run(monkeypatch, runs)
    monkeypatch.setattr(base, "_stop", lambda m, *a: _stop_at(m, where))
    got, reread, outcome = _run_all(monkeypatch, BOTH, where, pid)
    assert got == want and outcome[pid]["restarts"] == ["stopped"]
    assert outcome[pid]["quiet"] == QUIET
    assert [x for k, x in enumerate(reread) if x not in reread[:k]] == read


def test_a_reader_saved_without_the_number_watches_a_whole_epoch_first(brain, monkeypatch, quiet):
    actor, _ = _until_quiet(brain, monkeypatch, 1)
    saved = actor.state_dict()
    assert saved.pop("quiet") == actor.busy < actor.teaches
    old = pp.PosedActor.restore(
        saved,
        brain._g9_birth_records(),
        brain._reservoir_of,
        population=actor.population if actor.shared else None,
    )
    assert old.busy == old.teaches and old.rest_due() == 0 < actor.rest_due()


# ---- what is quiet ----
def _until_quiet(brain, monkeypatch, attempts):
    """The run is stopped where the `attempts`-th early end is about to be written."""
    left, seen = [attempts], []
    real = type(brain)._g9_apply_source

    def source(self, value, **k):
        if value["op"] == "rest":
            left[0] -= 1
            if not left[0]:
                seen.append(value)
                raise Stop
        return real(self, value, **k)

    with monkeypatch.context() as m, pytest.raises(Stop):
        base._exams(m, {ONE: 9})
        m.setattr(type(brain), "_g9_apply_source", source)
        sh.teach(brain, ONE, SEED)
    return brain._g9_actors[ONE], seen[0]


def _lesson(actor, k, op="teach"):
    item = list(tp.GS_PROBLEMS[ONE].items(SEED, "teach"))[k]
    text, label = tp.combo_text(tp.GS, item), tp.GS_PROBLEMS[ONE].label(SEED, item)
    return {
        "op": op,
        "problem_id": ONE,
        "turns": [[text, "probe", label]],
        "shifted_label": None,
        "neuron_mask": [True] * len(actor.reader.learner.neurons),
        "return_mask": [True] * (0 if actor.port is None else len(actor.port.rows)),
        "return_neutered": False,
    }


def test_the_event_is_refused_unless_a_whole_scheduled_epoch_was_quiet(brain, monkeypatch, quiet):
    actor, value = _until_quiet(brain, monkeypatch, 1)
    actor.validate_effect(value)
    for wrong in ({**value, "lessons": value["lessons"] - 1}, {**value, "lessons": 0}):
        with pytest.raises(pp.PosedRefused):
            actor.validate_effect(wrong)
    was = actor.busy
    actor.busy = actor.teaches - LESSONS + 1  # the epoch's first lesson
    with pytest.raises(pp.PosedRefused, match="QUIET_NOT"):
        actor.validate_effect(value)
    actor.busy = was
    for n in range(4):  # quiet still, but the last whole epoch is not the last eight lessons
        actor.effect(_lesson(actor, n), event_id=f"9-{n}")
    assert actor.busy == was and actor.rest_due() == 0


def test_a_waiting_signal_keeps_the_attempt_going(brain, monkeypatch, quiet):
    """EXPLORE is planted as the answer of the last lesson before a quiet epoch: every lesson that
    hears its signal counts as not quiet, right or not."""
    actor, value = _until_quiet(brain, monkeypatch, 5)  # the first attempt with units
    assert actor.port.rows and not actor.port.pending
    actor.port.pending.append((0, actor.clock - 1.0))
    start = actor.teaches
    for n in range(LESSONS):
        actor.effect(_lesson(actor, n), event_id=f"9-{n}")
    assert actor.port.pending  # it fades, and is dropped only when it adds exactly nothing
    assert actor.busy == actor.teaches == start + LESSONS and actor.rest_due() == 0
    actor.port.pending.clear()
    for n in range(LESSONS):
        actor.effect(_lesson(actor, n), event_id=f"8-{n}")
    assert actor.busy == start + LESSONS and actor.rest_due() == value["lessons"] - 2 * LESSONS


def test_a_part_that_moved_in_the_quiet_epoch_stops_the_run_by_name(brain, monkeypatch, quiet):
    seen = iter(range(10**6))
    monkeypatch.setattr(pp.PosedActor, "hearing", lambda self: next(seen))
    base._exams(monkeypatch, {ONE: 9})
    rec = sh.teach(brain, ONE, SEED)
    assert rec.state == "UNSOLVED"
    states = [r for r in brain.grower.ledger._problem_rows(ONE) if r["op"] == "state"]
    assert "QUIET_MOVED" in states[-1]["refusal"]


# ---- the setting ----
def test_it_is_off_unless_named_and_a_problem_keeps_what_it_began_with(brain, monkeypatch):
    with monkeypatch.context() as m, pytest.raises(Stop):
        base._exams(m, {ONE: 9})
        base._stop(m, "before the exam", ONE, 1)
        sh.teach(brain, ONE, SEED)
    actor = brain._g9_actors[ONE]
    assert "quiet" not in actor.state_dict() and actor.rest_due() == 0
    assert sh._rows(brain.grower.ledger, ONE, sh.START_KIND)[0]["quiet"] is None
    brain = _restarted(brain)
    try:
        with pytest.raises(LedgerError, match="SHARED_QUIET"):
            sh.teach(brain, ONE, SEED, quiet=QUIET)
    finally:
        brain.close()


def test_an_unknown_name_is_refused_before_anything_is_written(brain):
    with pytest.raises(LedgerError, match="SHARED_SETTING"):
        sh.teach(brain, ONE, SEED, quiet="quiet.v2")
    assert ONE not in brain.grower.ledger.problem_ids()


def test_only_a_gs_problem_under_an_exam_takes_it():
    fix = {"check": "exam.v1", "fit_epochs": 25, "quiet": QUIET}
    gl.check_growth_fix(fix, tp.GS_PROBLEMS[ONE])
    with pytest.raises(pp.PosedRefused, match="GROWTH_FIX_QUIET"):
        gl.check_growth_fix(fix, tp.GF_PROBLEMS["gf.easy"])
    with pytest.raises(pp.PosedRefused, match="GROWTH_FIX_QUIET"):
        gl.check_growth_fix({"check": "four_refits.v1", "quiet": QUIET}, tp.GS_PROBLEMS[ONE])
