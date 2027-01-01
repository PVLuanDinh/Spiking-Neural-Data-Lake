"""The training core reads the exams (STEP-3 draft, many_brains.v3): every answer is the engine's.
Tiny problems, throwaway homes and the exposed seed 9900: no measurement."""

import errno
from dataclasses import replace
from types import SimpleNamespace

import pytest
import test_g3_shared_home as base
from test_g3_shared_home import ONE, SEED, TWO
from test_g3_shared_home import brain as brain  # noqa: PLC0414
from test_g3_shared_home import small as small  # noqa: PLC0414
from test_live_core import _differ, _end, _rows, _spare, teach
from test_r2_replay_hydration import _close_for_restart

from snn_data_lake.growth import growth_loop as gl
from snn_data_lake.growth.growth_loop import CanonicalGrowthAdapter as Adapter
from snn_data_lake.instruments import shared_home as sh
from snn_data_lake.training import many_brains as mb

CORE = "many_brains.v3"
BY = f"{CORE}, cpu"
WHOLE = f"{BY}, repeated by the engine"


@pytest.fixture(autouse=True)
def few_exam_texts(monkeypatch):
    _spare(monkeypatch)


def _read_by(brain, pid=ONE):
    return [r["check"].get("read_by") for r in _rows(brain, pid)]


def _run(monkeypatch, core):
    """A brain's first problem and a second one, whose attempts are trials."""
    read = base._exams(monkeypatch, {ONE: 9, TWO: 9})
    with base.home.throwaway_home():
        made = base.gc.make(SEED)
        sh.mark(made.grower.ledger)
        made._session = "0" * len(made._session)
        try:
            assert teach(made, ONE, SEED, core=core).state == "SOLVED"
            first = _end(made)
            assert teach(made, TWO, SEED, core=core).state == "SOLVED"
            assert made._r2_fault is None
            return first, read, _read_by(made) + _read_by(made, TWO)
        finally:
            made.close()


def test_every_exam_reads_as_the_engines(small, monkeypatch):
    with monkeypatch.context() as m:
        engine, theirs, none = _run(m, None)
    with monkeypatch.context() as m:
        core, ours, by = _run(m, CORE)
    assert none == [None] * 16 and by == ([BY] * 3 + [WHOLE]) * 4
    assert len({len(wrong) for _, wrong, _ in theirs}) > 2  # so the exams tell readers apart
    assert ours == theirs  # each exam's wrong answers and the reader's weights
    assert _differ(engine, core) == []


@pytest.fixture
def ends(monkeypatch):
    base._exams(monkeypatch, {ONE: 9})


def test_the_engine_reads_some_texts_and_the_whole_fourth_exam(brain, ends, monkeypatch):
    real, asked = type(brain)._g9_core_exam, []
    monkeypatch.setattr(gl, "CORE_EXAM_TEXTS", 3)
    drawn = set()

    def exam(self, actor, texts, again):
        held, seen = actor.read_held, []
        actor.read_held = lambda t: seen.append(t[0][0]) or held(t)
        said = real(self, actor, texts, again)
        del actor.read_held
        drawn.add(tuple(again))
        asked.append((seen == again, len(seen) == len(texts), seen[-1] == texts[-1]))
        return said

    monkeypatch.setattr(type(brain), "_g9_core_exam", exam)
    assert teach(brain, ONE, SEED, core=CORE).state == "SOLVED"
    assert asked == ([(True, False, True)] * 3 + [(True, True, True)]) * 2
    assert len(drawn) > 4  # not the same few after every attempt


@pytest.mark.parametrize("fault, attempts", [("the last", 0), ("the first", 3), ("an error", 0)])
def test_a_wrong_answer_or_an_error_is_void(brain, ends, monkeypatch, fault, attempts):
    """A wrong answer to the first text is seen where the engine reads the whole exam."""
    real = mb.answers
    monkeypatch.setattr(gl, "CORE_EXAM_TEXTS", 1)

    def answers(actor, texts):
        said = real(actor, texts)
        if fault == "an error":
            raise RuntimeError("the core")
        text = texts[-1 if fault == "the last" else 0]
        labels = actor.reader.learner.responses
        said[text] = labels[labels.index(said[text]) - 1]
        return said

    monkeypatch.setattr(mb, "answers", answers)
    assert teach(brain, ONE, SEED, core=CORE).state == "UNSOLVED"
    assert sh.outcome(brain, ONE)["result"] == sh.CORE_VOID
    assert "G9_CORE_EXAM" in brain._r2_fault["cause"] and len(_rows(brain)) == attempts


def test_a_full_memory_is_a_machine_fault(brain, ends, monkeypatch):
    def full(*a):
        raise MemoryError("full")

    monkeypatch.setattr(mb, "answers", full)
    with pytest.raises(MemoryError, match="full"):
        teach(brain, ONE, SEED, core=CORE)
    (row,) = sh._rows(brain.grower.ledger, ONE, sh.FAULT_KIND)
    assert row["cause"] == sh.MACHINE_FAULT


@pytest.mark.parametrize("why", ["CAPTURE", "SLEPT", "TEXT"])
def test_a_refusal_leaves_the_exam_to_the_engine(brain, ends, monkeypatch, why):
    real = mb.answers

    def answers(actor, texts):
        with monkeypatch.context() as m:
            if why == "CAPTURE":
                m.setattr(actor, "_g10_routing_capture", [])
            elif why == "SLEPT":
                m.setitem(actor.factory, "installed", {})
            else:
                forward = mb.forward
                m.setattr(mb, "forward", lambda b: forward(b) & False)
            return real(actor, texts)

    monkeypatch.setattr(mb, "answers", answers)
    assert teach(brain, ONE, SEED, core=CORE).state == "SOLVED" and brain._r2_fault is None
    assert all(by.startswith(f"engine: {why}") for by in _read_by(brain))


def test_the_exam_hears_the_reservoir_as_it_is_now(brain, ends, monkeypatch):
    """The reservoir moves after the lessons: `read_held` takes a new fork, and so the core."""
    real, seen = mb.answers, []

    def moved(actor, texts):
        was, pool, w_in = real(actor, texts), actor.reader.drive._pool, brain._reservoir_of().w_in
        w_in[:] = w_in[::-1].copy()
        now, kept = real(actor, texts), actor.reader.drive._pool is pool
        same = now == {t: actor.read_held([[t, "probe", None]]) for t in texts}
        w_in[:] = w_in[::-1].copy()
        seen.append((same, now != was, kept))
        return was

    monkeypatch.setattr(mb, "answers", moved)
    assert teach(brain, ONE, SEED, core=CORE).state == "SOLVED"
    assert {(same, kept) for same, _, kept in seen} == {(True, True)}
    assert any(differs for _, differs, _ in seen)


def test_the_exam_changes_nothing_in_the_reader(brain, ends, monkeypatch):
    from test_core_wiring import _whole

    real, seen = Adapter.exam, []

    def exam(self):
        actor = self._require_engine()[1]
        before = _whole(actor)
        out = real(self)
        seen.append(_whole(self._require_engine()[1]) == before)
        return out

    monkeypatch.setattr(Adapter, "exam", exam)
    assert teach(brain, ONE, SEED, core=CORE).state == "SOLVED" and seen == [True] * 8


def test_two_nights_of_practice_are_taught_as_the_engine_teaches_them(small, monkeypatch):
    """A slept brain: each night's own learning runs before its practice."""
    from test_night_practice import _made, _night

    def nights(m, core):
        read = base._exams(m, {ONE: 9, TWO: 9})
        settings = {} if core is None else {"core": core}
        practice = sh.night_practice([ONE, TWO], SEED, floor=None, **settings)
        with base.home.throwaway_home():
            made = _made(practice)
            made._session = "0" * len(made._session)
            try:
                _night(made)
                _night(made)
                assert made.state()["night_practice"] == {"fault": None}
                assert made._rewirer is not None and made._rewirer.state_dict()["cycles"] > 0
                ledger = made.grower.ledger
                assert [ledger.ledger(p).state for p in (ONE, TWO)] == ["SOLVED"] * 2
                checks = [r["check"] for p in (ONE, TWO) for r in _rows(made, p)]
                by = [(c.get("taught_by"), c.get("read_by")) for c in checks]
                return _end(made), made._g9_actors[TWO].reader.learner.neurons, read, by
            finally:
                made.close()

    with monkeypatch.context() as m:
        engine = nights(m, None)
    with monkeypatch.context() as m:
        core = nights(m, CORE)
    assert len(core[3]) == 16 and all(t.startswith(BY) and r.startswith(BY) for t, r in core[3])
    assert core[2] == engine[2]
    assert [n.w for n in core[1]] == [n.w for n in engine[1]]
    # all but the second problem's eight trial digests, which hold the setting's name
    moved = [at.split("/")[-1] for at, *_ in _differ(engine[0], core[0])]
    assert moved == ["trial_digest_masked"] * 8


# ---- the commit of a later problem's trials ----
def _both(m, core, band=False):
    """ONE, then TWO in trials; how many commits were the core's, and all the brain ends with.
    `band`: whether every attempt met it."""
    count = []
    base._exams(m, {ONE: 9, TWO: 9})
    with base.home.throwaway_home():
        made = base.gc.make(SEED)
        Brain = type(made)
        real = Brain._g9_core_bracket
        m.setattr(Brain, "_g9_core_bracket", lambda self, *a: (count.append(1), real(self, *a))[1])
        sh.mark(made.grower.ledger)
        made._session = "0" * len(made._session)
        try:
            for pid in (ONE, TWO):
                assert teach(made, pid, SEED, core=core).state == "SOLVED"
            checks = [r["check"] for r in _rows(made, TWO)]
            by = [c.get("taught_by") for c in checks]
            assert core is None or all((c["clipped"] > 0) is band for c in checks)
            state = made._g9_actors[TWO].state_dict()
            end = _end(made)
        finally:
            _close_for_restart(made)
        again = base.gc.make(SEED)  # the rows and the save are the ones the next start accepts
        try:
            assert again._r2_fault is None and not again._g9_unabandoned
            assert again._g9_actors[TWO].state_dict() == state
        finally:
            again.close()
    return end, by, len(count)


def test_the_core_commits_a_trial_as_the_engine_does(small, monkeypatch):
    with monkeypatch.context() as m:
        engine, _, none = _both(m, None)
    with monkeypatch.context() as m:
        core, by, count = _both(m, CORE)
    assert (none, count) == (0, 6) and by == ([BY] * 3 + [WHOLE]) * 2
    moved = [at.split("/")[-1] for at, *_ in _differ(engine, core)]
    assert moved == ["trial_digest_masked"] * 8


@pytest.fixture
def ready(brain, monkeypatch):
    base._exams(monkeypatch, {ONE: 9, TWO: 9})
    assert teach(brain, ONE, SEED, core=CORE).state == "SOLVED"
    return brain


@pytest.mark.parametrize(
    "fault",
    ["a wrong weight", "a wrong install", "an error in the install", "a row refused", "no disk"],
)
def test_a_fault_in_the_cores_commit(ready, monkeypatch, fault):
    """A wrong weight is seen before a row, a wrong install at the masked digest; either is void."""
    Brain, attempt, install = type(ready), mb.attempt, mb.install
    before = len(ready.brain._ixn._g9_carriers)
    if fault == "a wrong weight":

        def wrong(actor, lessons):
            w, trace, heard = attempt(actor, lessons)
            w[0, 0, 0] += 2.0**-40
            return w, trace, heard

        monkeypatch.setattr(mb, "attempt", wrong)
    elif "install" in fault:

        def wrong(actor, lessons, ids, done):
            install(actor, lessons, ids, done)
            if not ids[0].startswith("trial:"):
                actor.clock += 1.0
                if fault == "an error in the install":
                    raise ValueError("planted")

        monkeypatch.setattr(mb, "install", wrong)
    else:
        real = Brain._g9_core_bracket

        def broken(self, kind, slots):
            if fault == "no disk":
                raise OSError(errno.ENOSPC, "full")
            return None

        def bracket(self, *a):
            with monkeypatch.context() as m:
                m.setattr(Brain, "_append_learner_event", broken)
                return real(self, *a)

        monkeypatch.setattr(Brain, "_g9_core_bracket", bracket)
    assert teach(ready, TWO, SEED, core=CORE).state == "UNSOLVED"
    void = sh.outcome(ready, TWO)["result"] == sh.CORE_VOID
    assert void == (fault not in ("a row refused", "no disk"))  # the writer's, as in any commit
    assert ready._r2_fault is not None and not _rows(ready, TWO)
    assert ready._g9_bracket is None and len(ready.brain._ixn._g9_carriers) >= before
    assert ready._g9_actors[TWO].teaches == 0


def test_a_commit_that_met_the_band_is_the_engines_only_when_the_reader_hears_a_unit(
    small, monkeypatch
):
    """TWO meets the band in every attempt. At its first level the brain holds only ONE's units."""
    from snn_data_lake.readout import posed_problem as pp
    from snn_data_lake.readout import taught_problems as tp

    monkeypatch.setattr(pp, "canonical_out_w_max", lambda *a, **k: 0.31)
    monkeypatch.setattr(tp, "GS_FIT_EPOCHS", 3)
    with monkeypatch.context() as m:
        engine, _, none = _both(m, None)
    with monkeypatch.context() as m:
        core, by, count = _both(m, CORE, band=True)
    assert (none, count) == (0, 3) and by == [BY] * 3 + [WHOLE] * 5
    moved = [at.split("/")[-1] for at, *_ in _differ(engine, core)]
    assert moved == ["trial_digest_masked"] * 8


@pytest.mark.parametrize("fault", ["a lesson passed over", "a line that did not fire"])
@pytest.mark.parametrize("pid", [ONE, TWO])
def test_the_engines_rule_sees_it_on_an_attempt_it_does_not_repeat(brain, monkeypatch, fault, pid):
    """A live problem and one in trials: void before the fourth attempt."""
    base._exams(monkeypatch, {ONE: 9, TWO: 9})
    if pid == TWO:
        assert teach(brain, ONE, SEED, core=CORE).state == "SOLVED"
    lessons, forward = mb.lessons, mb.forward
    if fault == "a lesson passed over":
        monkeypatch.setattr(mb, "lessons", lambda b, m: lessons(replace(b, margin=b.margin / 2), m))
    else:

        def missed(b):
            mask = forward(b)
            mask[0, 0, int(mask[0, 0].nonzero()[0])] = 0
            return mask

        monkeypatch.setattr(mb, "forward", missed)
        monkeypatch.setattr(mb, "answers", lambda actor, texts: _engine_reads(actor, texts))
    assert teach(brain, pid, SEED, core=CORE).state == "UNSOLVED"
    assert sh.outcome(brain, pid)["result"] == sh.CORE_VOID
    assert len(_rows(brain, pid)) < 3


def _engine_reads(actor, texts):
    return {t: actor.read_held([[t, "probe", None]]) for t in texts}


def test_checked_repeats_everything(brain, monkeypatch):
    base._exams(monkeypatch, {ONE: 9, TWO: 9})
    core = f"{CORE}.checked"
    for pid in (ONE, TWO):
        assert teach(brain, pid, SEED, core=core).state == "SOLVED"
        by = [f"{core}, cpu, repeated by the engine"] * 8
        assert _read_by(brain, pid) == by and brain._r2_fault is None
        assert [r["check"]["taught_by"] for r in _rows(brain, pid)] == by


@pytest.mark.parametrize("before", range(6))
def test_which_attempts_the_engine_repeats(before):
    rights = SimpleNamespace(_level_rights=lambda pid: [True] * before)
    owner = SimpleNamespace(grower=SimpleNamespace(ledger=rights))
    one = SimpleNamespace(_engine_binding={"owner": owner}, problem=SimpleNamespace(id=ONE))
    asks = [Adapter._engine_repeats(one, c) for c in ("many_brains.v2", CORE, f"{CORE}.checked")]
    assert asks == [before == 3, before >= 3, True]
