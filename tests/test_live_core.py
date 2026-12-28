"""The training core behind the live door (training-core-1227 STEP-2-r2): what it leaves in a
brain's first problem is what the engine's own lessons leave. Tiny problems, throwaway homes and the
exposed seed 9900: no measurement."""

import copy
import errno
import functools
import json
import os
import re
import subprocess
import sys
import threading

import pytest
from test_core_wiring import _whole
from test_g3_shared_home import ONE, SEED, TWO
from test_g3_shared_home import brain as brain  # noqa: PLC0414
from test_g3_shared_home import small as small  # noqa: PLC0414

import test_g3_shared_home as base  # isort: skip
from snn_data_lake.instruments import shared_home as sh
from snn_data_lake.readout import posed_problem as pp
from snn_data_lake.readout import taught_problems as tp
from snn_data_lake.readout.interaction_learning import _event_order
from snn_data_lake.substrate import home
from snn_data_lake.training import many_brains as mb

CORE = "many_brains.v2"
BY = f"{CORE}, cpu"
teach = functools.partial(sh.teach, exam="exam.v2", source="column.v2")


def _spare(monkeypatch):
    """Two of the 40 spare word groups of exam.v2: these check the bookkeeping."""
    real = tp.gs_spare
    monkeypatch.setattr(tp, "gs_spare", lambda seed, slot: real(seed, slot)[:2])


@pytest.fixture(autouse=True)
def few_exam_texts(monkeypatch):
    _spare(monkeypatch)


def _rows(brain, pid=ONE):
    return [r for r in brain.grower.ledger._problem_rows(pid) if r["op"] == "attempt"]


def _by(brain, pid=ONE):
    return [r["check"].get("taught_by") for r in _rows(brain, pid)]


def _bare(x):
    """Without what may differ: a birth's receipt holds its time, and the setting names the core."""
    if isinstance(x, dict):
        return {k: _bare(v) for k, v in x.items() if k not in ("receipt", "core")}
    return [_bare(v) for v in x] if isinstance(x, list) else x


def _untold(row):
    """An attempt's row without who taught and read it, and the clip count only v2 and v3 write there."""
    told = ("taught_by", "clipped", "read_by")
    return {**row, "check": {k: v for k, v in row["check"].items() if k not in told}}


def _end(brain, session=True):
    """Everything a run leaves, each lesson's event id by its place among the posed rows."""
    rows = [e for e in home.iter_episodes(kinds=("posed_problem",))]
    actor, ids = brain._g9_actors[ONE], [e["event_id"] for e in rows]
    sources = [json.loads(e["source"]) for e in rows]
    whole = [{**e, "source": s} for e, s in zip(rows, sources, strict=True)]
    population, ixn = brain._g9_population, brain.brain._ixn
    carriers, ixn._g9_carriers = ixn._g9_carriers, None  # they hold ids, so they go in as text
    chat, ixn._g9_carriers = brain._g9_chat_digest(), carriers
    text = json.dumps(
        {
            "saved": json.loads(json.dumps(actor.state_dict(), default=repr)),
            "memory": [actor.busy, actor.reader.learner._g9_reader_clipped],
            "answers": [[k, list(v)] for k, v in brain._g9_answers.items()],
            "lessons": [s for s in sources if s["op"] == "teach"],
            # the digest over the rows holds the setting and the births' times: each brain's own
            # is right if the next start accepts it (below), so here the rows themselves
            "journal": [whole, brain.brain._ixn._cursor] if session else None,
            "exams": [r["check"]["wrong"] for r in _rows(brain)],
            "attempts": [_untold(r) for r in _rows(brain)],
            "population": None if population is None else population.state(),
            "carriers": carriers,
            "chat": chat,
            "pool": brain._g9_pool_structure(),
        },
        default=repr,
    )
    place = {e: f"#{k}" for k, e in enumerate(ids)}
    text = re.sub('"([^"]*)"', lambda m: f'"{place.get(m[1], m[1])}"', text)
    return _bare(json.loads(text))


def _differ(a, b, at=""):
    """The places where two values differ."""
    if isinstance(a, dict) and isinstance(b, dict) and set(a) == set(b):
        return [x for k in a for x in _differ(a[k], b[k], f"{at}/{k}")]
    if isinstance(a, list) and isinstance(b, list) and len(a) == len(b):
        return [x for i in range(len(a)) for x in _differ(a[i], b[i], f"{at}/{i}")]
    return [] if a == b else [(at, a, b)]


def _run(monkeypatch, core, passes=9):
    base._exams(monkeypatch, {ONE: passes})
    with base.home.throwaway_home():
        made = base.gc.make(SEED)
        sh.mark(made.grower.ledger)
        made._session = "0" * len(made._session)  # so that the journals of two brains can be equal
        try:
            assert teach(made, ONE, SEED, core=core).state == "SOLVED"
            return _end(made), _by(made)
        finally:
            made.close()


def test_a_first_problem_ends_as_the_engines(small, monkeypatch):
    with monkeypatch.context() as m:
        engine, _ = _run(m, None)
    with monkeypatch.context() as m:
        core, by = _run(m, CORE)
    assert by == ([BY] * 3 + [f"{BY}, repeated by the engine"]) * 2
    assert len(engine["answers"]) == 64
    assert _differ(engine, core) == []


@pytest.fixture
def ends(monkeypatch):
    base._exams(monkeypatch, {ONE: 9})


def _repeating(monkeypatch, brain):
    """Every attempt once more by the engine."""
    real = type(brain)._g9_live_core
    monkeypatch.setattr(type(brain), "_g9_live_core", lambda self, v, repeat: real(self, v, True))


def test_every_attempt_repeated_ends_solved_and_unlatched(brain, ends, monkeypatch):
    _repeating(monkeypatch, brain)
    assert teach(brain, ONE, SEED, core=CORE).state == "SOLVED" and brain._r2_fault is None
    assert _by(brain) == [f"{BY}, repeated by the engine"] * 8


def test_a_later_problem_is_taught_in_trials_as_with_v1(brain, monkeypatch):
    base._exams(monkeypatch, {ONE: 9, TWO: 9})
    assert teach(brain, ONE, SEED, core=CORE).state == "SOLVED"
    assert teach(brain, TWO, SEED, core=CORE).state == "SOLVED"
    assert _by(brain, TWO) == [BY] * 8 and brain._r2_fault is None


def test_an_attempt_that_meets_the_band_with_units_is_repeated(brain, ends, monkeypatch):
    monkeypatch.setattr(pp, "canonical_out_w_max", lambda *a, **k: 0.31)
    monkeypatch.setattr(tp, "GS_FIT_EPOCHS", 3)
    assert teach(brain, ONE, SEED, core=CORE).state == "SOLVED"
    rows = [
        (r["check"]["clipped"] > 0, "repeated" in by)
        for r, by in zip(_rows(brain), _by(brain), strict=True)
    ]
    assert rows[:4] == [(True, False)] * 3 + [(True, True)] and rows[4:] == [(True, True)] * 4


# ---- faults: each is void ----
def _posed_teaches():
    rows = home.iter_episodes(kinds=("posed_problem",))
    return sum(json.loads(e["source"])["op"] == "teach" for e in rows)


@pytest.mark.parametrize(
    "fault, repeat, rows",
    [
        ("a wrong weight", True, 0),
        ("a wrong weight", False, 0),
        ("a missed clip count", False, 0),
        ("a wrong answer", True, 0),
        ("the old learner kept", False, 8),  # seen at the second attempt
        ("a wrong live install", False, 8),
        ("a row refused", False, 3),
        ("the cursor before the rows", False, 8),
        ("an error in the replay", False, 0),
    ],
)
def test_a_fault_is_void(brain, ends, monkeypatch, fault, repeat, rows):
    Brain = type(brain)
    if repeat:
        _repeating(monkeypatch, brain)
    if fault in ("a wrong weight", "a missed clip count"):
        real = mb.attempt

        def attempt(actor, lessons):
            w, trace, heard = real(actor, lessons)
            if fault == "a wrong weight":
                w[0, 0, 0] += 2.0**-40
            else:
                trace.clipped[0] += 1
            return w, trace, heard

        monkeypatch.setattr(mb, "attempt", attempt)
    elif fault == "a wrong answer":
        real = Brain._g9_core_answers
        monkeypatch.setattr(
            Brain, "_g9_core_answers", lambda self, *a: [*real(self, *a)[:-1], "FAREWELL"]
        )
    elif fault == "the old learner kept":
        real = Brain._g9_core_answers

        def kept(self, actor, lessons, done):
            with monkeypatch.context() as m:
                m.setattr(type(actor), "_new_fit", lambda self: None)
                return real(self, actor, lessons, done)

        monkeypatch.setattr(Brain, "_g9_core_answers", kept)
    elif fault == "a wrong live install":
        real = mb.install

        def install(actor, lessons, ids, done):
            real(actor, lessons, ids, done)
            if not ids[0].startswith("trial:"):
                actor.clock += 1.0

        monkeypatch.setattr(mb, "install", install)
    elif fault == "a row refused":
        real, left = Brain._append_learner_event, [3]

        def append(self, kind, slots):
            if json.loads(slots.get("source", "{}")).get("op") == "teach":
                left[0] -= 1
                if left[0] < 0:
                    return None
            return real(self, kind, slots)

        monkeypatch.setattr(Brain, "_append_learner_event", append)
    elif fault == "the cursor before the rows":
        real = Brain._append_learner_event

        def append(self, kind, slots):
            eid = real(self, kind, slots)
            if getattr(self, "_g9_attempt_open", False):
                self.brain._ixn._cursor = _event_order(eid)
            return eid

        monkeypatch.setattr(Brain, "_append_learner_event", append)
    else:
        monkeypatch.setattr(Brain, "_g9_core_answers", lambda *a: 1 / 0)
    assert teach(brain, ONE, SEED, core=CORE).state == "UNSOLVED"
    assert sh.outcome(brain, ONE)["result"] == sh.CORE_VOID
    assert "G9_CORE_LIVE" in brain._r2_fault["cause"] and _posed_teaches() == rows
    assert len(_rows(brain)) == (fault == "the old learner kept")
    assert not brain._g9_attempt_open and brain._g9_trial is None


@pytest.mark.parametrize("number, machine", [(errno.ENOSPC, True), (errno.EIO, False)])
def test_only_a_full_machine_is_a_machine_fault(brain, ends, monkeypatch, number, machine):
    """A disk error while the rows are written: a full disk stops the run, any other is void."""

    def broken(*a, **k):
        raise OSError(number, "disk")

    real = type(brain)._g9_live_core

    def live(self, *a):
        with monkeypatch.context() as m:
            m.setattr(type(self), "_append_learner_event", broken)
            return real(self, *a)

    monkeypatch.setattr(type(brain), "_g9_live_core", live)
    if machine:
        with pytest.raises(OSError, match="disk"):
            teach(brain, ONE, SEED, core=CORE)
        (row,) = sh._rows(brain.grower.ledger, ONE, sh.FAULT_KIND)
        assert row["cause"] == sh.MACHINE_FAULT and brain._r2_fault is not None
    else:
        assert teach(brain, ONE, SEED, core=CORE).state == "UNSOLVED"
        assert sh.outcome(brain, ONE)["result"] == sh.CORE_VOID
        assert "G9_CORE_LIVE: OSError" in brain._r2_fault["cause"]


# ---- refusals: the engine teaches, from the untouched state ----
@pytest.mark.parametrize(
    "why",
    [
        "SLEPT",
        "COMPOSITE",
        "POSED_TEACH_CAP",
        "a partial mask",
        "another lesson",
        "a posed trial",
        "moved",
    ],
)
def test_a_refusal_leaves_the_attempt_to_the_engine(brain, ends, monkeypatch, why):
    real, Brain = type(brain)._g9_live_core, type(brain)

    def live(self, values, repeat):
        actor, sent = self._g9_actors[ONE], copy.deepcopy(values)
        with monkeypatch.context() as m:
            if why == "SLEPT":
                m.setattr(self, "_rewirer", object())
            elif why == "COMPOSITE":
                m.setitem(actor.factory, "composite", {})
            elif why == "POSED_TEACH_CAP":
                m.setitem(actor.factory, "teach_cap", actor.teaches + 1)
            elif why == "a partial mask":
                sent[-1]["neuron_mask"][0] = False
            elif why == "another lesson":
                sent.append({**sent[0], "return_neutered": True})
            elif why == "a posed trial":
                m.setattr(self, "_g9_trial", {})
            else:
                states = iter(range(99))
                m.setattr(Brain, "_g9_pool_structure", lambda self: next(states))
            before, rows = _whole(actor), _posed_teaches()
            said = real(self, sent, repeat)
            assert _whole(actor) == before and _posed_teaches() == rows and self._r2_fault is None
        assert why in said[0] and said[1] is False
        return said

    monkeypatch.setattr(Brain, "_g9_live_core", live)
    assert teach(brain, ONE, SEED, core=CORE).state == "SOLVED"
    assert all(by.startswith("engine: ") for by in _by(brain)) and len(_by(brain)) == 8


# ---- stops and saves ----
def test_a_save_asked_for_in_the_window_is_put_off(brain, ends, monkeypatch):
    """From the same thread at a row and at the live install, and once from another thread."""
    Brain = type(brain)
    said, late = [], []
    append, install, threads = Brain._append_learner_event, mb.install, []

    def ask(self):
        if getattr(self, "_g9_attempt_open", False):
            said.append(self._flush_interaction_learner())
            if not threads:
                threads.append(
                    threading.Thread(target=lambda: late.append(self._flush_interaction_learner()))
                )
                threads[0].start()

    def row(self, *a):
        ask(self)
        return append(self, *a)

    def installing(actor, *rest):
        ask(brain)
        install(actor, *rest)

    monkeypatch.setattr(Brain, "_append_learner_event", row)
    monkeypatch.setattr(mb, "install", installing)
    assert teach(brain, ONE, SEED, core=CORE).state == "SOLVED"
    threads[0].join(60)
    assert said and not any(said) and late == [True]  # the lock held it until the attempt was in
    again = base._restarted(brain)
    assert again._g9_actors[ONE].teaches == 64
    again.close()


KILL = """if True:
    import os, signal, sys
    import pytest
    import test_g3_shared_home as t
    import test_live_core as live
    m = pytest.MonkeyPatch()
    t._small(m)
    live._spare(m)
    t._exams(m, {t.ONE: 9})
    where, attempt = sys.argv[1], int(sys.argv[2])
    brain = t.gc.make(t.SEED)
    Brain, seen = type(brain), [0, 0]
    real, append, install = Brain._g9_live_core, Brain._append_learner_event, live.mb.install
    def die():
        os.kill(os.getpid(), getattr(signal, "SIGKILL", signal.SIGTERM))
    def core(self, *a):
        seen[:] = [seen[0] + 1, 0]
        return real(self, *a)
    def row(self, kind, slots):
        if seen[0] == attempt and getattr(self, "_g9_attempt_open", False):
            if where.isdigit() and seen[1] == int(where):
                die()
            seen[1] += 1
        return append(self, kind, slots)
    def installing(actor, lessons, ids, done):
        if seen[0] == attempt and where == "before the install" and not ids[0].startswith("trial"):
            die()
        install(actor, lessons, ids, done)
    m.setattr(Brain, "_g9_live_core", core)
    m.setattr(Brain, "_append_learner_event", row)
    m.setattr(live.mb, "install", installing)
    live.teach(brain, t.ONE, t.SEED, core=live.CORE)
"""


@pytest.fixture(scope="module")
def unstopped():
    return {}


@pytest.mark.parametrize(
    "where, attempt", [("0", 1), ("1", 1), ("5", 2), ("before the install", 2), ("5", 6)]
)
def test_a_killed_attempt_ends_as_an_engine_brain_that_never_stopped(
    brain, monkeypatch, unstopped, where, attempt
):
    from test_r2_replay_hydration import _close_for_restart

    _close_for_restart(brain)
    paths = [os.path.dirname(__file__), *sys.path]
    env = {**os.environ, "PYTHONPATH": os.pathsep.join(p for p in paths if p)}
    done = subprocess.run(
        [sys.executable, "-c", KILL, where, str(attempt)], env=env, capture_output=True, text=True
    )
    assert done.returncode not in (0, 1), done.stderr[-2000:]
    rows = 8 if where == "before the install" else int(where)
    assert _posed_teaches() == 8 * (attempt - 1) + rows
    base._exams(monkeypatch, {ONE: 9})
    again = base.gc.make(SEED)
    try:
        assert again._g9_actors[ONE].teaches == 8 * (attempt - 1) + rows
        assert teach(again, ONE, SEED, core=CORE).state == "SOLVED"
        cut = "engine: a cut attempt" if rows % 8 else f"{BY}"
        assert again._r2_fault is None and len(_by(again)) == 8
        if rows % 8:
            assert _by(again)[attempt - 1] == cut
        end = _end(again, session=False)
    finally:
        again.close()
    if not unstopped:
        with monkeypatch.context() as m:
            unstopped.update(_run(m, None)[0])
    for part in ("saved", "memory", "lessons", "exams"):  # the answers live in memory only
        assert _differ(unstopped[part], end[part]) == [], part
