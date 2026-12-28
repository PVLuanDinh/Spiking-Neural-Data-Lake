"""The training core behind the trial door (training-core-1227 WIRING-NOTE-r2, step 1): what it
leaves in a reader and in a brain is what the engine's own lessons leave. Tiny problems, throwaway
homes and the exposed seed 9900: no measurement."""

import copy
import errno
import functools
import json

import pytest
import test_many_brains as tm
from test_g3_shared_home import ONE, SEED, TWO
from test_g3_shared_home import brain as small_brain  # noqa: F401, PLC0414
from test_g3_shared_home import small as small  # noqa: PLC0414
from test_many_brains import brain as brain  # noqa: PLC0414

import test_g3_shared_home as base  # isort: skip
from snn_data_lake.growth.grower import TRIAL_KIND
from snn_data_lake.growth.growth_loop import LedgerError
from snn_data_lake.instruments import shared_home as sh
from snn_data_lake.readout import posed_problem as pp
from snn_data_lake.readout import taught_problems as tp
from snn_data_lake.training import many_brains as mb

CORE = "many_brains.v1"
teach = functools.partial(sh.teach, exam="exam.v2", source="column.v2")


@pytest.fixture(autouse=True)
def few_exam_texts(monkeypatch):
    """Two of the 40 spare word groups of exam.v2: these check the bookkeeping."""
    real = tp.gs_spare
    monkeypatch.setattr(tp, "gs_spare", lambda seed, slot: real(seed, slot)[:2])


#: the digest of the last held read, and a flag the pool's kernel sets at its first step
NOT_LESSONS = ("last_held_afferents", "running")


# ---- one reader ----
def _whole(x):
    """Every value under an object, saved or only in memory, as text."""
    seen = {}

    def walk(v):
        if isinstance(v, type):
            return v.__name__
        if isinstance(v, dict):
            return {str(k): walk(w) for k, w in v.items() if k not in NOT_LESSONS}
        if isinstance(v, (list, tuple)):
            return [walk(w) for w in v]
        if isinstance(v, (set, frozenset)):
            return sorted(map(str, v))
        if hasattr(v, "tolist"):
            return v.tolist()
        if type(v).__module__.startswith("snn_data_lake") and hasattr(v, "__dict__"):
            if id(v) in seen:
                return seen[id(v)]
            seen[id(v)] = f"<{len(seen)}>"
            return walk(vars(v))
        return v if v is None or isinstance(v, (int, float, str)) else type(v).__name__

    return json.dumps(walk(x), sort_keys=True)


def _twins(brain, batches, epochs, change=lambda actor: None, cut=None):
    """The same lessons by the engine and by the core, from the same reader -> the two readers."""
    lessons = tm._lessons(tm.PID, epochs)[:cut]
    actors = [tm._actor(brain, tm.PID, batches)[0] for _ in range(2)]
    for actor in actors:
        change(actor)
    assert _whole(actors[0]) == _whole(actors[1])
    tm._teach(actors[0], tm.PID, lessons)
    done = mb.attempt(actors[1], lessons)
    mb.install(actors[1], lessons, [f"0-{i}" for i in range(len(lessons))], done)
    return *actors, done[1]


def _assert_twins(engine, core):
    assert engine.state_dict() == core.state_dict()
    for name in ("clock", "teaches", "busy", "last_event_id"):
        assert getattr(engine, name) == getattr(core, name), name
    mine, theirs = core.reader.learner, engine.reader.learner
    assert mine._g9_reader_clipped == theirs._g9_reader_clipped
    assert _whole(engine) == _whole(core)


@pytest.mark.parametrize("batches", [0, 1, 11])
def test_a_reader_taught_by_the_core_is_the_engines(brain, batches):
    engine, core, trace = _twins(brain, batches, 3)
    _assert_twins(engine, core)
    assert int(trace.count[0]) >= 64  # no fewer deposits than the ring holds


def test_fewer_deposits_than_the_ring_holds(brain):
    engine, core, trace = _twins(brain, 1, 1, cut=20)
    _assert_twins(engine, core)
    assert 0 < int(trace.count[0]) < 64


def test_the_band_and_its_count(brain):
    def tight(actor):
        actor.reader.learner._g9_reader_band = 0.31

    engine, core, trace = _twins(brain, 1, 2, tight)
    _assert_twins(engine, core)
    assert core.reader.learner._g9_reader_clipped > 0


def test_the_count_and_the_last_change_when_sums_are_redone(brain, monkeypatch):
    monkeypatch.setattr(mb, "_guard", lambda terms, largest: 1e9)

    def tight(actor):
        actor.reader.learner._g9_reader_band = 0.31

    engine, core, trace = _twins(brain, 0, 1, tight)
    assert trace.redone == [0]
    _assert_twins(engine, core)


def test_a_later_attempt_an_attempt_cut_in_two_and_one_without_a_deposit(brain):
    bound = brain._g9_actors[tm.PID].factory["engine_binding"]

    def one_epoch(actor):
        fix = {**bound["growth_fix"], "fit_epochs": 1}
        actor.factory["engine_binding"] = {**bound, "growth_fix": fix}

    engine, core, _ = _twins(brain, 1, 1, one_epoch)
    _assert_twins(engine, core)
    lessons = tm._lessons(tm.PID, 1)
    for epoch, part in (("1", lessons[:50]), ("2", lessons[50:])):
        tm._teach(engine, tm.PID, part, epoch)
        done = mb.attempt(core, part)
        mb.install(core, part, [f"{epoch}-{i}" for i in range(len(part))], done)
        _assert_twins(engine, core)

    def no_margin(actor):
        one_epoch(actor)
        actor.factory["m_r"] = -1e9

    text, label = lessons[0]
    actors = [tm._actor(brain, tm.PID, 1)[0] for _ in range(2)]
    for actor in actors:
        no_margin(actor)
        learner = actor.reader.learner
        learner.neurons[learner.responses.index(label)].w = [9.0] * learner.n_in
    tm._teach(actors[0], tm.PID, [(text, label)] * 3)
    done = mb.attempt(actors[1], [(text, label)] * 3)
    assert int(done[1].count[0]) == 0
    mb.install(actors[1], [(text, label)] * 3, ["0-0", "0-1", "0-2"], done)
    _assert_twins(*actors)


@pytest.mark.parametrize(
    "fault, seen",
    [
        ("the old learner kept", "saved"),
        # every label and the whole ring are written anew here, so only the count tells
        ("the old learner kept by install alone", "in memory"),
        ("a wrong ring id", "saved"),
        ("a missed clip count", "in memory"),  # no digest sees it
        ("a clock one lesson short", "saved"),
    ],
)
def test_a_planted_fault_is_seen(brain, monkeypatch, fault, seen):
    """Of WIRING-NOTE-r2 section 6 point 4. A clock multiplied instead of added is no fault to see:
    each lesson adds a whole number, so both give the same float (asserted below)."""
    bound = brain._g9_actors[tm.PID].factory["engine_binding"]
    lessons = tm._lessons(tm.PID, 1)
    actors = [tm._actor(brain, tm.PID, 1)[0] for _ in range(2)]
    for actor in actors:
        fix = {**bound["growth_fix"], "fit_epochs": 1}
        actor.factory["engine_binding"] = {**bound, "growth_fix": fix}
        actor.reader.learner._g9_reader_band = 0.31
        tm._teach(actor, tm.PID, lessons)
    _assert_twins(*actors)
    engine, core = actors
    before = engine.clock
    tm._teach(engine, tm.PID, lessons, "1")
    each = (engine.clock - before) / len(lessons)
    assert each == int(each) and before + len(lessons) * each == engine.clock
    if fault == "the old learner kept":
        monkeypatch.setattr(mb, "_at_next_lesson", lambda actor, count: actor)
    ids, done = [f"1-{i}" for i in range(len(lessons))], mb.attempt(core, lessons)
    changed = done[1].lesson[0].tolist()
    if fault.startswith("the old learner kept"):
        monkeypatch.setattr(core, "_new_fit", lambda: None)
    elif fault == "a wrong ring id":
        ids[changed[-2]] = "another"
    elif fault == "a missed clip count":
        assert int(done[1].clipped[0]) > 0
        done[1].clipped[0] = 0
    mb.install(core, lessons, ids, done)
    if fault == "a clock one lesson short":
        core.clock -= each
    monkeypatch.undo()
    assert (engine.state_dict() != core.state_dict()) == (seen == "saved")
    with pytest.raises(AssertionError):
        _assert_twins(engine, core)


def test_what_the_core_does_not_cover_is_refused_and_changes_nothing(brain, monkeypatch):
    lessons = tm._lessons(tm.PID, 1)

    def refused(change, why):
        actor = tm._actor(brain, tm.PID, 1)[0]
        change(actor)
        before = _whole(actor)
        with pytest.raises(mb.CoreRefused, match=why):
            mb.attempt(actor, lessons)
        assert _whole(actor) == before

    def set_(name, value):
        return lambda a: setattr(a.reader.learner, name, value)

    refused(set_("delta_sink", print), "SINK")
    refused(set_("_g9_key_capture", []), "CAPTURE")
    refused(lambda a: setattr(a, "_g10_routing_capture", []), "CAPTURE")
    refused(lambda a: a.factory.pop("trace"), "TRACE")
    refused(lambda a: a.factory.update(installed={}), "SLEPT")
    monkeypatch.setattr(pp.PosedActor, "_quiet", lambda self: True)
    refused(lambda a: None, "QUIET")


# ---- a brain ----
# With an earlier problem to keep, EVERY attempt is a trial, taught twice by the engine. A brain's
# first problem has none: its attempts are live.
def _checks(brain, pid=TWO):
    return [r["check"].get("taught_by") for r in _rows(brain, pid)]


def _rows(brain, pid=TWO):
    return [r for r in brain.grower.ledger._problem_rows(pid) if r["op"] == "attempt"]


@pytest.fixture
def ready(small_brain, monkeypatch):  # noqa: F811
    base._exams(monkeypatch, {ONE: 9, TWO: 9, THREE: 9})
    assert teach(small_brain, ONE, SEED).state == "SOLVED"
    return small_brain


BY, THREE = f"{CORE}, cpu", "gs.t2.p4.2"


@pytest.mark.parametrize("earlier", [1, 2])
def test_the_trial_is_the_cores_and_the_brain_ends_as_the_engines(ready, monkeypatch, earlier):
    """Every trial once more by the engine before the commit, whose own comparison follows."""
    same, real = [], type(ready)._g9_trial_commit

    def commit(self, *a, **kw):
        self._g9_trial_recheck()
        trial = self._g9_trial
        if "core" not in trial:  # the second problem, taught by the engine
            return real(self, *a, **kw)
        first, actors, population = trial["core"]
        same.append(all(_whole(actors[p]) == _whole(trial["actors"][p]) for p in trial["slice"]))
        assert population.state() == trial["population"].state()
        return real(self, *a, **kw)

    monkeypatch.setattr(type(ready), "_g9_trial_commit", commit)
    pid = TWO if earlier == 1 else THREE
    if earlier == 2:
        assert teach(ready, TWO, SEED).state == "SOLVED"
        same.clear()
    others = [p for p in ready._g9_actors if p != pid]
    assert len(others) == earlier
    before = {p: ready._g9_actors[p].reader.state_dict() for p in others}
    rec = teach(ready, pid, SEED, core=CORE)
    assert rec.state == "SOLVED" and rec.spend_units == 9 and same == [True] * 8
    assert _checks(ready, pid) == [BY] * 8 and ready._r2_fault is None
    assert {p: ready._g9_actors[p].reader.state_dict() for p in others} == before


def test_a_first_problem_is_taught_live_by_the_engine(small_brain, monkeypatch):  # noqa: F811
    base._exams(monkeypatch, {ONE: 9})
    assert teach(small_brain, ONE, SEED, core=CORE).state == "SOLVED"
    assert _checks(small_brain, ONE) == ["engine: a live attempt"] * 8


def test_off_nothing_is_named_and_the_core_is_not_called(ready, monkeypatch):
    monkeypatch.setattr(mb, "attempt", None)
    teach(ready, TWO, SEED)
    assert _checks(ready) == [None] * 8
    (start,) = sh._rows(ready.grower.ledger, TWO, sh.START_KIND)
    assert "core" not in start
    assert "core" not in ready._g9_actors[TWO].factory["engine_binding"]["growth_fix"]


def test_the_same_brain_with_and_without_the_core(small, monkeypatch):
    base._exams(monkeypatch, {ONE: 9, TWO: 9})

    def run(core):
        with base.home.throwaway_home():
            made = base.gc.make(SEED)
            sh.mark(made.grower.ledger)
            try:
                teach(made, ONE, SEED)
                teach(made, TWO, SEED, core=core)
                tree = made._g9_actors[TWO].state_dict()
                assert (tree["factory"]["engine_binding"]["growth_fix"].pop("core", None)) == core
                for row in tree["factory"]["attachments"]:
                    del row["receipt"]  # the birth's own, with its time
                learner = made._g9_actors[TWO].reader.learner
                wrong = [r["check"]["wrong"] for r in _rows(made)]
                return wrong, made._g9_actors[TWO].busy, learner._g9_reader_clipped, tree
            finally:
                made.close()

    engine, core = run(None), run(CORE)
    assert engine == core and len(engine[0]) == 8


def _wrong(monkeypatch):
    real = mb.install

    def install(actor, *rest):
        real(actor, *rest)
        w = actor.reader.learner.neurons[0].w
        w[0] = w[0] + 2.0**-40

    monkeypatch.setattr(mb, "install", install)


def test_a_wrong_core_stops_at_the_commit(ready, monkeypatch):
    _wrong(monkeypatch)
    assert teach(ready, TWO, SEED, core=CORE).state == "UNSOLVED"
    assert "G9_TRIAL_MISMATCH" in ready._r2_fault["cause"] and _checks(ready) == []
    assert sh.outcome(ready, TWO)["result"] == sh.CORE_VOID


def _refusing(brain, monkeypatch):
    monkeypatch.setattr(brain.grower, "_retention_loss", lambda pid: {ONE: [0]})


def _trials(brain):
    return [r for r in brain.grower.ledger.events() if r.get("kind") == TRIAL_KIND]


def test_a_refused_trial_is_repeated_by_the_engine_first(ready, monkeypatch):
    _refusing(ready, monkeypatch)
    taught, real = [], type(ready)._g9_trial_apply

    def apply(self, value, **kw):
        taught.append(value["op"])
        return real(self, value, **kw)

    monkeypatch.setattr(type(ready), "_g9_trial_apply", apply)
    teach(ready, TWO, SEED, core=CORE)
    rows, lessons = _trials(ready), len(tp.GS_PROBLEMS[TWO].items(SEED, "teach"))
    assert rows and {r["taught_by"] for r in rows} == {BY}
    assert taught.count("teach") == lessons * len(rows) and ready._r2_fault is None


def test_a_wrong_core_in_a_refused_trial_stops_before_its_row(ready, monkeypatch):
    _refusing(ready, monkeypatch)
    _wrong(monkeypatch)
    assert teach(ready, TWO, SEED, core=CORE).state == "UNSOLVED"
    assert "G9_CORE_MISMATCH" in ready._r2_fault["cause"] and not _trials(ready)
    assert sh.outcome(ready, TWO)["result"] == sh.CORE_VOID


@pytest.mark.parametrize("core", [None, CORE])
def test_a_void_end_voids_every_later_problem_of_the_home(ready, monkeypatch, core):
    with monkeypatch.context() as m:
        _wrong(m)
        teach(ready, TWO, SEED, core=CORE)
    ready._r2_fault = None  # as after a restart
    assert teach(ready, THREE, SEED, core=core).state == "UNSOLVED"
    assert sh.outcome(ready, THREE)["result"] == sh.CORE_VOID
    (end,) = [r for r in ready.grower.ledger._problem_rows(THREE) if r["op"] == "state"]
    assert end["refusal"].startswith(TWO) and "MISMATCH" in end["refusal"]
    assert not _rows(ready, THREE) and not sh._rows(ready.grower.ledger, THREE, sh.START_KIND)


def _raising(monkeypatch, where, name, error):
    def broken(*a, **kw):
        raise error

    monkeypatch.setattr(where, name, broken)


@pytest.mark.parametrize(
    "inside, error",
    [
        ("from_actor", IndexError("x")),  # in `attempt`
        ("_hear", RuntimeError("DefaultCPUAllocator: can't allocate memory")),
        ("install", IndexError("x")),
        ("install", pp.PosedRefused("x")),  # while computing, a refusal leaves it to the engine
    ],
)
def test_an_error_out_of_the_core_is_void_at_once(ready, monkeypatch, inside, error):
    _raising(monkeypatch, mb, inside, error)
    assert teach(ready, TWO, SEED, core=CORE).state == "UNSOLVED"
    assert sh.outcome(ready, TWO)["result"] == sh.CORE_VOID and not _rows(ready)
    assert not sh._rows(ready.grower.ledger, TWO, sh.FAULT_KIND)
    assert ready._r2_fault["phase"] == "training core"


@pytest.mark.parametrize(
    "where, name, error, cause",
    [
        (mb, "attempt", MemoryError(), sh.MACHINE_FAULT),
        (mb, "install", OSError(errno.ENOSPC, "full"), sh.MACHINE_FAULT),
        ("brain", "_g9_copy_slice", IndexError("x"), sh.CRASH),  # the engine's, in the core's door
    ],
)
def test_a_full_machine_and_an_engine_error_are_named_as_before(
    ready, monkeypatch, where, name, error, cause
):
    real = type(ready)._g9_trial_core

    def trial_core(self, values, repeat):
        with monkeypatch.context() as m:
            _raising(m, type(ready) if where == "brain" else where, name, error)
            return real(self, values, repeat)

    monkeypatch.setattr(type(ready), "_g9_trial_core", trial_core)
    with pytest.raises(type(error)):
        teach(ready, TWO, SEED, core=CORE)
    (fault,) = sh._rows(ready.grower.ledger, TWO, sh.FAULT_KIND)
    assert fault["cause"] == cause


def test_the_engines_own_refusal_is_not_the_cores_fault(ready, monkeypatch):
    def refuse(self, *a, **kw):
        raise LedgerError("another refusal")

    monkeypatch.setattr(type(ready), "_g9_trial_commit", refuse)
    teach(ready, TWO, SEED, core=CORE)
    assert sh.outcome(ready, TWO)["result"] == sh.REFUSED


@pytest.mark.parametrize(
    "why, change",
    [
        ("SLEPT", None),
        ("POSED_TEACH_CAP", None),
        ("RETURN", None),
        ("a partial mask", None),
        ("registered target", None),
        # a repeat is the lesson the checks saw, or it is refused (C's fold 2)
        ("another lesson", {"neuron_mask": []}),
        ("another lesson", {"shifted_label": "GOAL"}),
        ("another lesson", {"return_neutered": True}),
        ("another lesson", {"op": "read"}),
        ("another lesson", {"problem_id": ONE}),
    ],
)
def test_a_refusal_leaves_the_trial_to_the_engine(ready, monkeypatch, why, change):
    real, lessons = type(ready)._g9_trial_core, mb.lessons

    def heard(b, mask):
        w, trace = lessons(b, mask)
        trace.returns += 1
        return w, trace

    def trial_core(self, values, repeat):
        trial = self._g9_trial
        actor = trial["actors"][TWO]
        with monkeypatch.context() as m:
            if why == "SLEPT":
                m.setattr(self, "_rewirer", object())
            elif why == "POSED_TEACH_CAP":
                m.setitem(actor.factory, "teach_cap", actor.teaches + 1)
            elif why == "RETURN":
                m.setattr(mb, "lessons", heard)
            before, sent = _whole([actor, trial["ops"]]), copy.deepcopy(values)
            if why == "a partial mask":
                sent[-1]["neuron_mask"][0] = False
            elif why == "registered target":
                sent[-1]["shifted_label"] = "GOAL"
            elif change:
                sent.append({**sent[0], **change})
            said = real(self, sent, repeat)
            assert _whole([actor, trial["ops"]]) == before and "core" not in trial
        return said

    monkeypatch.setattr(type(ready), "_g9_trial_core", trial_core)
    assert teach(ready, TWO, SEED, core=CORE).state == "SOLVED"
    assert all(by.startswith(f"engine: {why}") for by in _checks(ready))


def test_the_setting_is_kept_at_every_start_and_needs_exam_v2(small_brain):  # noqa: F811
    with pytest.raises(LedgerError, match="exam.v2 and no early end"):
        sh.teach(small_brain, ONE, SEED, core=CORE)
    with pytest.raises(LedgerError, match="exam.v2 and no early end"):
        teach(small_brain, ONE, SEED, core=CORE, quiet="quiet.v1")
    with pytest.raises(LedgerError, match="not one of"):
        teach(small_brain, ONE, SEED, core="other")
    sh._start(small_brain, ONE, SEED, 0, "exam.v2", "column.v2", None, None, CORE)
    with pytest.raises(LedgerError, match="SHARED_CORE"):
        sh._start(small_brain, ONE, SEED, 0, "exam.v2", "column.v2", None, None)
