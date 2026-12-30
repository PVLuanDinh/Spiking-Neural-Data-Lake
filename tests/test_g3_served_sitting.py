"""G3 amendment (m) r2+r3+r4 (g3-generated-growth-AMENDMENTS-DRAFT-1215.md; A and B confirm with
changes): a sealed sitting's attempt epoch is fed by the scorer (`scorer_v1`). Piece M1:
GrowthLoop's one served branch. A served solve is SOLVED_SERVED (never SOLVED: no on_solve, no
save row, no solved event, no sink); a sitting cut short by the scorer is CLOSED_SERVED (no
attempt row); no trial on this path; no growth before one served epoch; diagnosis OFF. Reds'
intents, committed first. Scripted learners on tmp_path lakes; nothing measured."""

import inspect
import json

import pytest
from test_growth_loop import VALUES, GrowthLoop, ScriptedLearner, _source

from snn_data_lake.growth.grower import AdmissionRefused
from snn_data_lake.growth.growth_loop import Ledger, LedgerError, SittingClosed
from snn_data_lake.readout.posed_problem import PosedRefused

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


def test_a_served_loop_takes_no_presize(tmp_path):
    """Landing batch 4: `run` serves first, so a presize would be dropped silently."""
    with pytest.raises(LedgerError, match="SERVED: a served sitting takes no presize"):
        _served_loop(tmp_path, Served([True]), presize=9)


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


# ---- Piece M2: the served adapter (r3 R2, R3; r4 R2', R3'), the scorer_v1 form (r3 R4, R5) ----
JOB = "ab" * 32  # a 64-hex HMAC digest (the driver's; the examinee never sees the key)


def _opened(monkeypatch):
    from snn_data_lake.readout import taught_problems as tp

    monkeypatch.setattr(tp, "CAP_SCOREABLE", frozenset({"cap4d"}))  # G2 sec 8 switch
    monkeypatch.setitem(
        tp.C16G_PASSED, "cap4d", {"table": tp.capacity_table_digest(), "record": "fixture"}
    )


def _gen_id():
    from test_g3_generated_growth_admission import _served

    return _served()


def _no_items(monkeypatch):
    """Every road to the problem's own items raises (r4 R2' red): the served path reads the wire."""
    from snn_data_lake.readout import problem_generator_pure as pg
    from snn_data_lake.readout import taught_problems as tp

    def boom(*a, **k):
        raise AssertionError("an item of the problem was read on the served path")

    for name in ("items", "label", "cap_items"):
        monkeypatch.setattr(pg, name, boom)
    for name in ("teach_epochs", "n_teach_codes"):
        monkeypatch.setattr(tp.Problem, name, boom)


class Feed:
    """A scripted scorer feed: `script` holds ("teach", turns) / ("read", turns) / ("closed", why).
    Records every reply in order."""

    def __init__(self, script):
        self.script, self.replies = list(script), []

    def pull(self):
        return self.script.pop(0)

    def reply(self, answer):
        self.replies.append(answer)


def _turns(text, label=None):
    from snn_data_lake.readout import taught_problems as tp

    return (tp.Turn(text, "probe", label),)


def _schedule(feed, n_codes=4, job=JOB):
    from snn_data_lake.growth.growth_loop import ScorerSchedule

    return ScorerSchedule(job=job, n_codes=n_codes, feed=feed)


def _adapter(monkeypatch, feed, answers=None):
    """A served adapter on the canonical learner, its engine binding stubbed: `answers` maps a text
    to the posed read's answer; the stub owner records ("read"|"teach", text, labels seen)."""
    import threading
    import types

    from snn_data_lake.growth.growth_loop import ServedGrowthAdapter
    from snn_data_lake.readout import taught_problems as tp

    _opened(monkeypatch)
    problem = tp.growth_problem(_gen_id())
    _no_items(monkeypatch)
    adapter = ServedGrowthAdapter(
        tp.canonical_incumbent(9000), problem, seed=9000, schedule=_schedule(feed)
    )
    log = []
    answers = answers or {}

    class Owner:
        _r2_lock = threading.RLock()

        def read_part_d_episode(self, pid, episode, **kw):
            log.append(("read", episode[-1].text, tuple(t.label for t in episode)))
            return answers.get(episode[-1].text)

        def learn_part_d_episode(self, pid, episode, **kw):
            log.append(("teach", episode[-1].text, tuple(t.label for t in episode)))

    actor = types.SimpleNamespace(
        reader=types.SimpleNamespace(learner=types.SimpleNamespace(neurons=[0, 0])), port=None
    )
    monkeypatch.setattr(adapter, "_require_engine", lambda: ({"owner": Owner()}, actor))
    return adapter, log


def _epoch(labels=("A", "B", "A", "B"), texts=("w0 c0", "w1 c1", "w2 c2", "w3 c3")):
    return [("teach", _turns(t, lab)) for t, lab in zip(texts, labels, strict=True)]


def _labels():
    from snn_data_lake.readout import _IXN_INTENTS

    return _IXN_INTENTS[0], _IXN_INTENTS[1]


def test_the_served_adapter_reads_no_item_of_the_problem(monkeypatch):
    adapter, _ = _adapter(monkeypatch, Feed([]))
    assert adapter.served is True
    assert adapter._texts == () and adapter._labels == () and not adapter.has_served_epoch()


def test_a_served_epoch_answers_before_it_teaches_and_judges_every_teach_episode(monkeypatch):
    a, b = _labels()
    texts = ("w0 c0", "w1 c1", "w2 c2", "w3 c3")
    epoch = _epoch((a, b, a, b), texts)
    feed = Feed([*epoch, ("read", _turns("r0")), ("closed", "done")])
    answers = dict(zip(texts, (a, b, a, b), strict=True))
    adapter, log = _adapter(monkeypatch, feed, answers)
    assert adapter.attempt(1) is True
    assert [e[0] for e in log] == ["read", "teach"] * 4  # each answer is taken BEFORE its teach
    assert all(e[2] == (None,) for e in log if e[0] == "read")  # reads never see the label
    assert adapter._texts == texts and adapter._labels == (a, b, a, b)
    assert adapter.has_served_epoch()
    assert feed.replies == [a, b, a, b]  # the read after the epoch waits (lookahead)
    assert adapter.drain() == "done"
    assert feed.replies[-1] is None and log[-1] == ("read", "r0", (None,))


def test_one_wrong_answer_fails_the_attempt(monkeypatch):
    a, b = _labels()
    feed = Feed([*_epoch((a, b, a, b)), ("read", _turns("r0"))])
    adapter, _ = _adapter(monkeypatch, feed, {"w0 c0": a, "w1 c1": b, "w2 c2": b, "w3 c3": b})
    assert adapter.attempt(1) is False


def test_the_scorer_closing_mid_epoch_raises_and_fills_no_item(monkeypatch):
    from snn_data_lake.growth.growth_loop import SittingClosed

    a, b = _labels()
    feed = Feed([*_epoch((a, b, a, b))[:2], ("closed", "spent")])
    adapter, _ = _adapter(monkeypatch, feed)
    with pytest.raises(SittingClosed):
        adapter.attempt(1)
    assert adapter._texts == () and not adapter.has_served_epoch()
    assert adapter.drain() == "spent"


@pytest.mark.parametrize("bad", ["three_texts", "unknown_label", "conflict"])
def test_the_first_served_epoch_must_be_the_complete_item_set(monkeypatch, bad):
    a, b = _labels()
    if bad == "three_texts":
        epoch = _epoch((a, b, a, b), ("w0 c0", "w1 c1", "w2 c2", "w0 c0"))
    elif bad == "unknown_label":
        epoch = _epoch((a, b, a, "NOT-A-LABEL"))
    else:
        epoch = _epoch((a, b, a, b, a), ("w0 c0", "w1 c1", "w2 c2", "w3 c3", "w0 c0"))
        epoch[-1] = ("teach", _turns("w0 c0", b))
    adapter, _ = _adapter(monkeypatch, Feed([*epoch, ("read", _turns("r0"))]))
    with pytest.raises(LedgerError, match="SERVED_ITEM"):
        adapter.attempt(1)


def test_non_final_teach_turns_are_not_taught_and_reads_never_enter_the_items(monkeypatch):
    from snn_data_lake.readout import taught_problems as tp

    a, b = _labels()
    lead = ("teach", (tp.Turn("ctx", "context", None),))
    feed = Feed([("read", _turns("r9")), lead, *_epoch((a, b, a, b)), ("read", _turns("r0"))])
    adapter, log = _adapter(monkeypatch, feed)
    adapter.attempt(1)
    assert feed.replies[:2] == [None, None]  # the read before any teach is answered in the attempt
    assert "r9" not in adapter._texts and "ctx" not in adapter._texts
    assert [e for e in log if e[1] == "ctx"] == []


def test_a_served_attempt_is_one_epoch(monkeypatch):
    adapter, _ = _adapter(monkeypatch, Feed([]))
    with pytest.raises(LedgerError, match="one served epoch"):
        adapter.attempt(2)


def test_a_draw_before_the_first_served_epoch_refuses(monkeypatch, tmp_path):
    adapter, _ = _adapter(monkeypatch, Feed([]))
    ledger = Ledger(tmp_path / "lake.bin", VALUES)
    with pytest.raises(LedgerError, match="SERVED: no draw before"):
        adapter.grown_source(ledger)(3)


@pytest.mark.parametrize(
    "bad",
    [
        {"job": "AB" * 32},
        {"job": "ab" * 31},
        {"job": 7},
        {"n_codes": 3},
        {"n_codes": True},
        {"feed": object()},
    ],
)
def test_the_scorer_schedule_is_typed(monkeypatch, bad):
    from snn_data_lake.growth.growth_loop import ServedGrowthAdapter
    from snn_data_lake.readout import taught_problems as tp

    _opened(monkeypatch)
    kw = {"job": JOB, "n_codes": 4, "feed": Feed([]), **bad}
    with pytest.raises((ValueError, LedgerError)):
        ServedGrowthAdapter(
            tp.canonical_incumbent(9000),
            tp.growth_problem(_gen_id()),
            seed=9000,
            schedule=_schedule(**kw),
        )


def test_a_registered_problem_is_never_served(monkeypatch):
    from snn_data_lake.growth.growth_loop import ServedGrowthAdapter
    from snn_data_lake.readout import taught_problems as tp

    with pytest.raises(ValueError, match="generated problem required"):
        ServedGrowthAdapter(
            tp.canonical_incumbent(9000),
            tp.PROBLEMS["c1d"],
            seed=9000,
            schedule=_schedule(Feed([])),
        )


def test_the_scorer_v1_binding_form():
    from snn_data_lake.readout import posed_problem as pp

    ok = {"schedule": "scorer_v1", "job": JOB, "projections": {}}
    pp.check_engine_binding(ok)
    pp.check_engine_binding({"schedule": [[[["t", "probe", "A"]]]], "projections": {}})
    for bad in (
        {**ok, "extra": 1},
        {**ok, "job": "x"},
        {**ok, "schedule": "scorer_v2"},
        {"schedule": "scorer_v1", "projections": {}},
        {"schedule": [[[["t", "probe", "A"]]]], "job": JOB, "projections": {}},
    ):
        with pytest.raises(PosedRefused):
            pp.check_engine_binding(bad)


def test_a_served_bind_s_teach_cap_comes_from_the_family_not_the_items(monkeypatch):
    from snn_data_lake.readout import posed_problem as pp

    _opened(monkeypatch)
    pid = _gen_id()
    _no_items(monkeypatch)
    assert pp.served_teach_cap(pid) == pp.TEACH_CAP_V1 * pp.SERVED_N_CODES["cap4d"] == 1600


def test_teaching_never_reads_problem_items_or_labels(monkeypatch):
    """r2 point 6: no label is computed from the id on this path."""
    a, b = _labels()
    feed = Feed([*_epoch((a, b, a, b)), ("read", _turns("r0")), ("closed", "done")])
    adapter, _ = _adapter(monkeypatch, feed)
    adapter.attempt(1)
    adapter.drain()


# ---- Piece M3: the worker protocol (r2 point 3, 4; r3 R7-R9), ServedSitting (r4 R4'), the HMAC job
# digest (r3 R5), the served examinee and its receipt (witness, (n) label, N4, N9, L9) ----
def _play(script):
    """A `sealed_exam.take` stand-in: plays ("teach"|"read", turns) through the callbacks; a stop
    exception is answered "SPENT" (as take tells the scorer). Returns the count played."""

    def take(inp, out, route, teach, stop=()):
        for kind, turns in script:
            try:
                out.append(teach(turns) if kind == "teach" else route(turns))
            except stop:
                out.append("SPENT")
        return len(script)

    return take


class SpyBudget:
    """A TickBudget whose every charge records the thread it ran on."""

    def __init__(self, limit):
        from snn_data_lake.instruments.engine_generation import TickBudget

        self.inner, self.threads = TickBudget(limit), []

    def charge(self, n, kind):
        import threading

        self.threads.append(threading.current_thread())
        return self.inner.charge(n, kind)


def _feed(script, limit=100, teach_ticks=1):
    from snn_data_lake.instruments.engine_generation import ServedFeed

    out = []
    budget = SpyBudget(limit)
    feed = ServedFeed(_play(script), None, out, budget, teach_ticks)
    feed.start()
    return feed, out, budget


def _serve_all(feed, answer="X"):
    """The main thread: answer every turn until the terminal message; returns the messages."""
    seen = []
    while True:
        msg = feed.pull()
        seen.append(msg)
        if msg[0] == "closed":
            return seen
        if msg[0] != "spent":
            feed.reply(answer)


def test_the_worker_charges_each_labelled_teach_turn_before_main_sees_it(monkeypatch):
    a, b = _labels()
    script = [("teach", _turns("t0", a)), ("read", _turns("r0")), ("teach", _turns("t1", b))]
    feed, out, budget = _feed(script, teach_ticks=3)
    seen = _serve_all(feed)
    feed.join()
    assert [m[0] for m in seen] == ["teach", "read", "teach", "closed"]
    assert seen[-1] == ("closed", "done") and feed.acked == 3 and out == ["X"] * 3
    assert budget.inner.spent == 6 and budget.inner.by_kind == {"teach": 6}
    assert budget.threads and all(t is feed.worker for t in budget.threads)  # R8: worker only
    assert feed.worker.daemon


def test_an_unlabelled_teach_turn_is_not_charged():
    from snn_data_lake.readout import taught_problems as tp

    feed, _, budget = _feed([("teach", (tp.Turn("ctx", "context", None),))])
    _serve_all(feed)
    feed.join()
    assert budget.inner.spent == 0


def test_budget_spent_reaches_main_as_spent_then_the_scorer_closes():
    a, b = _labels()
    script = [("teach", _turns("t0", a)), ("teach", _turns("t1", b)), ("read", _turns("r0"))]
    feed, out, _ = _feed(script, limit=1)
    seen = _serve_all(feed)
    feed.join()
    assert [m[0] for m in seen] == ["teach", "spent", "read", "closed"]
    assert out == ["X", "SPENT", "X"]  # the spent turn is answered by take, never by main


def test_the_terminal_message_is_sent_when_take_raises():
    def take(*a, **k):
        raise OSError("pipe gone")

    from snn_data_lake.instruments.engine_generation import ServedFeed

    feed = ServedFeed(take, None, [], SpyBudget(10), 1)
    feed.start()
    msg = feed.pull()
    feed.join()
    assert msg[0] == "closed" and "pipe gone" in msg[1] and isinstance(feed.error, OSError)


def test_abandon_ends_take_and_closes_abandoned():
    a, _ = _labels()
    feed, out, _ = _feed([("teach", _turns("t0", a)), ("read", _turns("r0"))])
    assert feed.pull()[0] == "teach"
    feed.abandon()
    feed.join()
    assert feed.end == "abandoned" and out == []


def test_a_spent_message_closes_the_attempt_and_drain_runs_to_the_terminal(monkeypatch):
    from snn_data_lake.growth.growth_loop import SittingClosed

    a, b = _labels()
    feed = Feed([*_epoch((a, b, a, b))[:1], ("spent",), ("read", _turns("r0")), ("closed", "done")])
    adapter, _ = _adapter(monkeypatch, feed)
    with pytest.raises(SittingClosed):
        adapter.attempt(1)
    assert adapter.drain() == "done"
    assert len(feed.replies) == 2  # the teach before spent and the read after it


def test_the_runner_refuses_a_served_sitting_and_a_taught_sitting_refuses_a_string_schedule():
    import types

    from snn_data_lake.instruments import engine_generation as eg

    sitting = eg.ServedSitting(types.SimpleNamespace(), "gen.cap4d.v1.w0.i0", n_codes=4)
    assert sitting.per_epoch == 4
    engine = object.__new__(eg.CarriedLakeEngine)
    engine.B = 10
    with pytest.raises(eg.EngineRefused, match="examinee"):
        engine.runner(sitting, None)
    learner = types.SimpleNamespace(_require_engine=lambda: ({"schedule": "scorer_v1"}, None))
    with pytest.raises(eg.EngineRefused, match="pre-frozen"):
        eg.TaughtSitting(types.SimpleNamespace(learner=learner), "ii.xor")


def test_the_job_digest_is_an_hmac_the_driver_checks():
    from snn_data_lake.instruments import engine_generation as eg

    key, job = b"k" * 32, {"problem": "gen.cap4d.v1.w0.i0", "seed": 9900, "split": "exam"}
    got = eg.served_job_digest(key, job)
    assert len(got) == 64 and got == eg.served_job_digest(key, dict(reversed(job.items())))
    assert got != eg.served_job_digest(b"j" * 32, job)
    assert got != eg.served_job_digest(key, {**job, "seed": 9901})
    eg.check_served_job(key, job, {"served_job": got})
    for receipt in ({}, {"served_job": "0" * 64}, {"served_job": got.upper()}):
        with pytest.raises(eg.EngineRefused, match="served_job"):
            eg.check_served_job(key, job, receipt)
    for bad in (b"short", "k" * 32):
        with pytest.raises(ValueError):
            eg.served_job_digest(bad, job)


def test_the_examinee_argv_never_carries_the_key():
    import inspect

    from snn_data_lake.instruments import engine_generation as eg

    src = inspect.getsource(eg._examinee_main) + inspect.getsource(eg.examinee_session)
    assert "served_job_digest" not in src and "key" not in src.replace("keys", "")


def _served_pose(brain, problem, seed, admission_seed):
    """Fixture pose values for a served sitting (the real ones are G10's)."""
    from snn_data_lake.growth import growth_loop as gl
    from snn_data_lake.growth.placement import DENSITY_FIXTURE_PER_MM2

    labels = list(brain.brain._ixn.responses)
    ret = [{"source": lab, "sign": 1, "weight": 0.2, "delay": 0} for lab in labels]
    return {
        "factory": {
            "problem_id": problem.id,
            "labels": labels,
            "seed": seed,
            "arm": "RSTDP_BRAIN",
            "population_origin": "born",
            "units": [],
            "birth_rows": [],
            "w_feed": [[] for _ in range(256)],
            "t_post_g": 15.0,
            "source_signs": dict.fromkeys(labels, 1),
            "attachments": [],
            "out_eligible": [],
        },
        "projections": {str(i): {"feed": [0.0] * 256, "return": ret} for i in range(2000)},
        "unit_arm": "BATCH9",
        "k": 8,
        "admission": gl.make_admission(
            site=(0.5 / 14, 1.5 / 4),
            centre_um=(0.0, 0.0),
            density_per_mm2=DENSITY_FIXTURE_PER_MM2,
            seed=admission_seed,
        ),
    }


def _items_script(pid, seed, epochs, reads=1):
    from snn_data_lake.readout import taught_problems as tp

    (epoch,) = tp.growth_problem(pid).teach_epochs(seed, 1)
    out = []
    for _ in range(epochs):
        out += [("teach", tuple(ep)) for ep in epoch]
        out += [("read", tuple(tp.Turn(t.text, t.role, None) for t in ep)) for ep in epoch[:reads]]
    return out


#: G10 N37.2 admission seed used by the fixture sittings (in SEED_BLOCK, not the boot seed 9900)
ADMISSION = 9950


@pytest.fixture
def root():
    from snn_data_lake.substrate import home as H

    with H.throwaway_home() as d:
        yield d


def _sit(
    root, monkeypatch, script, *, B=400, served_kw=None, settings=None, dotted=None, plant=None
):
    from test_engine_generation import SEED, _engine

    from snn_data_lake.instruments import engine_generation as eg

    with _engine(root, "CARRIED", fresh_process=False) as e:
        e.make_learner()
        if plant is not None:  # rows or actors put on the carried home before the copy
            plant(e.brain)
        e.finish()
        with e.exam_copy(0) as copy:
            h = eg.saved_harness(root)
            out = []
            served = {
                "problem_id": _gen_id(),
                "job": JOB,
                "pose": "test_g3_served_sitting:_served_pose",
                "admission_seed": ADMISSION,
                **(served_kw or {}),
            }
            _no_items(monkeypatch)
            receipt = eg.examinee_session(
                copy, SEED, B, 1, settings or {}, dotted, None, out, _play(script), h, served=served
            )
            return receipt, out


def test_a_served_examinee_answers_every_turn_through_the_posed_actor(root, monkeypatch):
    from test_engine_generation import SEED

    from snn_data_lake.engine.brain import Brain

    _opened(monkeypatch)
    script = _items_script(_gen_id(), SEED, epochs=3)
    reads, chat = [], []
    real_read = Brain.read_part_d_episode
    monkeypatch.setattr(
        Brain, "read_part_d_episode", lambda s, *a, **k: reads.append(1) or real_read(s, *a, **k)
    )
    from snn_data_lake.readout import taught_problems as tp

    monkeypatch.setattr(tp.Reader, "route", lambda *a, **k: chat.append(1))
    monkeypatch.setattr(tp.Reader, "teach", lambda *a, **k: chat.append(1))
    receipt, out = _sit(root, monkeypatch, script)
    assert len(out) == len(script) and "SPENT" not in out
    assert chat == [] and len(reads) == len(script)  # every turn, read on the posed actor
    assert receipt["acked"] == len(script)
    assert receipt["state"] in ("SOLVED_SERVED", "UNSOLVED", "CLOSED_SERVED")
    assert receipt["served_job"] == JOB
    assert receipt["examinee_reader_lr"] is None  # no harness rate in force
    assert receipt["port_control"] == "C16g, stack OFF"
    assert type(receipt["units_admitted"]) is int and receipt["units_admitted"] >= 0
    assert "budget_rule" not in receipt  # an unmarked home carries no (n) label
    # r2 point 5: the sitting's offline trace_train work, reported (G10 decides a charge)
    assert type(receipt["growth_evals"]) is int and receipt["growth_evals"] >= 0


def test_a_served_examinee_censored_by_b_drains_and_closes(root, monkeypatch):
    from test_engine_generation import SEED

    _opened(monkeypatch)
    script = _items_script(_gen_id(), SEED, epochs=4)
    receipt, out = _sit(root, monkeypatch, script, B=6)
    assert receipt["ticks"] <= 6 and "SPENT" in out
    assert len(out) == len(script)  # no served turn is dropped
    assert receipt["state"] in ("CLOSED_SERVED", "SOLVED_SERVED", "UNSOLVED")


def test_a_served_examinee_refuses_an_id_already_run_on_the_home(root, monkeypatch):
    """(n) N9: a sitting on an id the home has already run is refused, not silently growth-free."""
    from test_engine_generation import SEED, _engine

    from snn_data_lake.instruments import engine_generation as eg

    _opened(monkeypatch)
    script = _items_script(_gen_id(), SEED, epochs=1)
    with _engine(root, "CARRIED", fresh_process=False) as e:
        e.make_learner()
        e.brain.grower.ledger._write(_gen_id(), "open", budget=52.0, baseline=None, n_codes=4)
        e.finish()
        with e.exam_copy(0) as copy:
            served = {
                "problem_id": _gen_id(),
                "job": JOB,
                "pose": "test_g3_served_sitting:_served_pose",
                "admission_seed": ADMISSION,
            }
            with pytest.raises((eg.EngineRefused, LedgerError, AdmissionRefused), match="SERVED"):
                eg.examinee_session(
                    copy,
                    SEED,
                    400,
                    1,
                    {},
                    None,
                    None,
                    [],
                    _play(script),
                    eg.saved_harness(root),
                    served=served,
                )


CHOOSER_IDS = ("readout.learning_rate:up", "readout.learning_rate:down")


@pytest.mark.parametrize("leak", [None, "lake", "chooser"])
def test_red_13_a_taught_grown_sitting_leaves_the_arm_lake_and_chooser_byte_identical(
    root, monkeypatch, leak
):
    """G10 prereg section 7 red 13 (E5.4): after a sitting the arm's lake and chooser are
    byte-identical to before it. The chooser is the learned selector's archive in the arm's home
    (`g10_engine_binder.SETTINGS_FILE`: its settings rows and its weights; g10_pilot refuses any
    other archive). The sitting is served on the exam copy, so it teaches AND grows there (fixture
    pose). Planted: the sitting's grown unit row written into the arm's lake; the chooser learning
    from the exam in the arm's archive. The exam copy's guard (the one mechanism) refuses both."""
    from test_engine_generation import SEED, _engine

    from snn_data_lake.growth.learning_progress import GoalStore
    from snn_data_lake.infra import brain_native_selfbuild as sb
    from snn_data_lake.instruments import engine_generation as eg
    from snn_data_lake.instruments import g10_arms as ga
    from snn_data_lake.instruments import g10_engine_binder as gb

    for k, v in ga.FIXTURE_RANGES.items():
        monkeypatch.setitem(sb._SETTINGS, k, v)
    _opened(monkeypatch)
    script = _items_script(_gen_id(), SEED, epochs=6)
    with _engine(root, "CARRIED", fresh_process=False) as e:
        e.make_learner()
        e.finish()
        home = e.home(0)
        archive = str(home / gb.SETTINGS_FILE)
        for name, value in ga.FIXTURE_INITIAL.items():
            row = {"kind": sb.SETTING_KIND, "target": name, "value": value}
            sb.record_setting(row, value, -1, "initial", archive)

        def chooser():
            return sb.BrainNativeSelfBuildProposer(
                seed=SEED, repo=str(home), sources=[], lake_path=archive, ids=CHOOSER_IDS
            )

        chooser().observe([{"id": CHOOSER_IDS[0], "status": "kept"}])  # learned weights, saved
        before = {f: (home / f).read_bytes() for f in (gb.LAKE, gb.SETTINGS_FILE)}
        weights = chooser().weights()
        assert weights[CHOOSER_IDS[0]] != weights[CHOOSER_IDS[1]]

        def sit():
            with e.exam_copy(0) as copy:
                base = gb.lake_baseline(copy)
                served = {
                    "problem_id": _gen_id(),
                    "job": JOB,
                    "pose": "test_g3_served_sitting:_served_pose",
                    "admission_seed": ADMISSION,
                }
                _no_items(monkeypatch)
                eg.examinee_session(
                    copy,
                    SEED,
                    400,
                    1,
                    {},
                    None,
                    None,
                    [],
                    _play(script),
                    eg.saved_harness(root),
                    served=served,
                )
                grown = gb.units_admitted(copy, _gen_id(), base)["units_admitted"]
                assert grown > 0  # the sitting taught and grew on the copy
                if leak == "lake":
                    unit = next(
                        r
                        for r in GoalStore(str(copy / gb.LAKE)).events()[base[2] :]
                        if r.get("kind") == "unit"
                    )
                    GoalStore(str(home / gb.LAKE)).append_event(unit)
                if leak == "chooser":
                    chooser().observe([{"id": CHOOSER_IDS[1], "status": "kept"}])

        if leak is None:
            sit()
            assert {f: (home / f).read_bytes() for f in before} == before
            assert chooser().weights() == weights
        else:
            with pytest.raises(eg.EngineRefused, match="changed during an exam sitting"):
                sit()
            assert {f: (home / f).read_bytes() for f in before} != before


def test_the_served_receipt_carries_the_n_label_and_the_witness_of_the_answering_actor():
    import types

    from snn_data_lake.instruments import engine_generation as eg

    actor = types.SimpleNamespace(
        factory={"reader_lr": 0.37},
        reader=types.SimpleNamespace(
            learner=types.SimpleNamespace(lr=0.37, neurons=[types.SimpleNamespace(lr=0.37)])
        ),
        # N40 (A+B 2026-12-15): the return port's rate (the population's founder rate) is recorded
        port=types.SimpleNamespace(factory={"rule": {"lr": 0.02}}),
    )
    ledger = types.SimpleNamespace(flat_first=lambda: True)
    got = eg.served_receipt_fields(actor, ledger, job=JOB, state="UNSOLVED", units_admitted=9)
    assert got == {
        "served_job": JOB,
        "state": "UNSOLVED",
        "units_admitted": 9,
        "port_control": "C16g, stack OFF",
        "budget_rule": "flat budget (n), not beta",
        "examinee_reader_lr": 0.37,
        "port_rule_lr": 0.02,
    }


# ---- lens round on (m) as built (A and B, both CONFIRM WITH CHANGES): fold reds ----
def test_drain_teaches_every_remaining_teach_turn(monkeypatch):
    """r2 point 4 (A2, B M1): drain answers AND teaches; no turn is dropped."""
    a, b = _labels()
    texts = ("w0 c0", "w1 c1", "w2 c2", "w3 c3")
    epoch = _epoch((a, b, a, b), texts)
    feed = Feed([*epoch, ("read", _turns("r0")), *epoch, ("closed", "done")])
    adapter, log = _adapter(monkeypatch, feed, dict(zip(texts, (a, b, a, b), strict=True)))
    assert adapter.attempt(1) is True
    n = len(log)
    assert adapter.drain() == "done"
    assert [e[0] for e in log[n:]] == ["read"] + ["read", "teach"] * 4
    assert len(feed.replies) == 9


def test_the_served_adapter_refuses_diagnosis(monkeypatch):
    """r4 R2' (A6): the bound diagnose is not reached on this path and refuses if called."""
    adapter, _ = _adapter(monkeypatch, Feed([]))
    with pytest.raises(LedgerError, match="SERVED"):
        adapter.diagnose()


def test_a_served_solve_is_no_positive_solve(tmp_path):
    """r2 point 1 (A7): the readers of SOLVED treat SOLVED_SERVED as not solved."""
    loop, ledger = _served_loop(tmp_path, Served([True]))
    loop.run()
    assert ledger._positive_solve_exists() is False and ledger.baseline() is None


def test_the_served_teach_cap_check_refuses_a_non_dict_carrier_by_name():
    """B4: a non-dict engine_binding is a PosedRefused, never an AttributeError."""
    from snn_data_lake.readout import posed_problem as pp

    for bad in ("scorer_v1", ["scorer_v1"]):
        with pytest.raises(PosedRefused):
            pp.check_engine_binding(bad)
    src = inspect.getsource(pp.posed_source)
    assert '(f.get("engine_binding") or {}).get(' not in src


def test_the_pre_frozen_grown_source_reads_its_items_once():
    """A5/B5: only the served adapter reads items per draw; pre-frozen unchanged."""
    from snn_data_lake.growth.growth_loop import CanonicalGrowthAdapter

    src = inspect.getsource(CanonicalGrowthAdapter.grown_source)
    assert "frozen_items" not in src


def _adopt_rate(brain, settings):
    from snn_data_lake.instruments import g10_engine_binder as gb

    brain.adopt_harness_settings(settings, {gb.CONSTRUCTOR_RATE})


def test_the_examinee_witness_is_the_rate_in_force_exactly(root, monkeypatch):
    """N38.4 (A4): with readout.learning_rate in force the receipt carries it exactly as a float."""
    from test_engine_generation import SEED

    _opened(monkeypatch)
    rate = 0.1 + 0.2
    receipt, _ = _sit(
        root,
        monkeypatch,
        _items_script(_gen_id(), SEED, epochs=1),
        settings={"readout.learning_rate": rate},
        dotted="test_g3_served_sitting:_adopt_rate",
    )
    got = json.loads(json.dumps(receipt))["examinee_reader_lr"]
    assert type(got) is float and got == rate == 0.30000000000000004


def test_the_end_to_end_outcomes_are_pinned(root, monkeypatch):
    """A3: the fixture sitting's outcomes (dev pins, cloud platform): B 400 -> CLOSED_SERVED with 27
    units admitted on the copy; B 6 -> CLOSED_SERVED with 9."""
    from test_engine_generation import SEED

    _opened(monkeypatch)
    script = _items_script(_gen_id(), SEED, epochs=3)
    receipt, _ = _sit(root, monkeypatch, script)
    assert (receipt["state"], receipt["units_admitted"]) == ("CLOSED_SERVED", 27)


def test_the_end_to_end_censored_outcome_is_pinned(root, monkeypatch):
    from test_engine_generation import SEED

    _opened(monkeypatch)
    script = _items_script(_gen_id(), SEED, epochs=4)
    receipt, _ = _sit(root, monkeypatch, script, B=6)
    assert (receipt["state"], receipt["units_admitted"]) == ("CLOSED_SERVED", 9)


def _plant_solved_and_bound(brain):
    """A home holding a SOLVED problem: a bound registered actor (constructed) and its ledger's
    solved attempt row (planted, not a real solve)."""
    from test_g9_posed_actor import _bind

    ledger, _, _ = _bind(brain, problem_id="ii.twin", origin="constructed")
    ledger._write("ii.twin", "attempt", solved=True, epochs=1)


def test_a_copy_holding_a_solved_problem_writes_no_trial_rows_and_builds_no_retention(
    root, monkeypatch
):
    """r4 R1' (A1, B M3): no trial/commit/held rows, no RetentionSets, every teach stands."""
    from test_engine_generation import SEED

    from snn_data_lake.engine.brain import Brain
    from snn_data_lake.growth import grower
    from snn_data_lake.instruments.joint_mask_search import RetentionSets

    _opened(monkeypatch)
    script = _items_script(_gen_id(), SEED, epochs=2)
    taught, rows = [], []
    real_learn = Brain.learn_part_d_episode

    def learn(self, pid, *a, **k):
        taught.append(pid)
        return real_learn(self, pid, *a, **k)

    def no_retention(*a, **k):
        raise AssertionError("RetentionSets built on a served sitting")

    real_session = Brain.close

    def keep_rows(self, *a, **k):
        rows.extend(self.grower.ledger.rows())
        return real_session(self, *a, **k)

    monkeypatch.setattr(Brain, "learn_part_d_episode", learn)
    monkeypatch.setattr(RetentionSets, "for_problem", no_retention)
    monkeypatch.setattr(Brain, "close", keep_rows)
    receipt, out = _sit(root, monkeypatch, script, plant=_plant_solved_and_bound)
    labelled = sum(1 for kind, turns in script if kind == "teach" and turns[-1].label)
    assert taught.count(_gen_id()) == labelled and "SPENT" not in out
    assert receipt["state"] in ("CLOSED_SERVED", "SOLVED_SERVED", "UNSOLVED")
    kinds = {grower.TRIAL_KIND, grower.COMMIT_KIND, grower.HELD_ADDED_KIND, grower.BLOCKED_KIND}
    assert any(r.get("problem_id") == _gen_id() for r in rows)  # the copy's rows were read
    assert any(r.get("problem_id") == "ii.twin" and r.get("solved") for r in rows)
    assert not [r for r in rows if r.get("kind") in kinds]


def _held_pose(brain, problem, seed, admission_seed):
    return {**_served_pose(brain, problem, seed, admission_seed), "held": {"ii.twin": object()}}


def test_a_served_pose_naming_held_problems_is_refused(root, monkeypatch):
    from test_engine_generation import SEED

    _opened(monkeypatch)
    with pytest.raises(AdmissionRefused, match="SERVED: no held"):
        _sit(
            root,
            monkeypatch,
            _items_script(_gen_id(), SEED, epochs=1),
            served_kw={"pose": "test_g3_served_sitting:_held_pose"},
        )


def _plant_bound_gen(brain):
    """The served id bound on the home with NO ledger row (B M3: the binding check)."""
    import test_g9_posed_actor as g9

    from snn_data_lake.readout import taught_problems as tp

    real = tp.PROBLEMS
    tp.PROBLEMS = {**real, _gen_id(): tp.growth_problem(_gen_id())}
    try:
        g9._bind(brain, problem_id=_gen_id(), origin="constructed")
    finally:
        tp.PROBLEMS = real


def test_a_served_bind_refuses_an_id_bound_on_the_home_without_a_ledger_row(root, monkeypatch):
    from test_engine_generation import SEED

    from snn_data_lake.readout import posed_problem as pp

    _opened(monkeypatch)
    real = pp.PosedActor.__init__
    with pytest.raises((PosedRefused, AdmissionRefused, LedgerError), match="never bound|SERVED"):
        _sit(
            root,
            monkeypatch,
            _items_script(_gen_id(), SEED, epochs=1),
            plant=_plant_bound_gen,
        )
    assert pp.PosedActor.__init__ is real


def test_a_main_thread_error_abandons_the_worker(root, monkeypatch):
    """R9 (A8, B E1): an error on the main thread posts ABANDON; take ends; the error propagates."""
    from test_engine_generation import SEED

    from snn_data_lake.instruments import engine_generation as eg

    feeds = []

    class Spy(eg.ServedFeed):
        def __init__(self, *a, **k):
            super().__init__(*a, **k)
            feeds.append(self)

    monkeypatch.setattr(eg, "ServedFeed", Spy)
    _opened(monkeypatch)
    with pytest.raises(AdmissionRefused):
        _sit(
            root,
            monkeypatch,
            _items_script(_gen_id(), SEED, epochs=1),
            served_kw={"pose": "test_g3_served_sitting:_held_pose"},
        )
    assert len(feeds) == 1 and not feeds[0].worker.is_alive() and feeds[0].end == "abandoned"


def test_a_served_bind_refuses_a_port_mode_home():
    """B3: the served bind refuses a multi-problem-port Brain (its shared-admit judge reads other
    problems' texts and labels)."""
    from snn_data_lake.growth import growth_loop as gl

    src = inspect.getsource(gl.CanonicalGrowthAdapter.bind_engine)
    assert "_g9_port_mode" in src and "SERVED" in src


# --- G10 N39 B1 (N37.2): the served dict carries the admission seed BESIDE the boot seed

POSE_CALLS = []


def _spy_pose(brain, problem, seed, admission_seed):
    POSE_CALLS.append((seed, admission_seed))
    return _served_pose(brain, problem, seed, admission_seed)


def _bare_served(**extra):
    return {
        "problem_id": _gen_id(),
        "job": JOB,
        "pose": "test_g3_served_sitting:_spy_pose",
        "admission_seed": ADMISSION,
        **extra,
    }


def test_the_pose_gets_the_boot_seed_and_the_admission_seed_beside_it(root, monkeypatch):
    """N39 B1: served_pose(brain, problem, seed, admission_seed): `seed` is the boot seed (the
    learner's, the factory's, the adapter's); the admission seed is a separate argument, and the
    fixture pose hands it to make_admission (G10's pose does the same, N39.1 item 3)."""
    from test_engine_generation import SEED

    from snn_data_lake.growth import growth_loop as gl

    assert ADMISSION != SEED
    _opened(monkeypatch)
    adapter_seeds, admission_seeds = [], []
    real_init, real_admission = gl.ServedGrowthAdapter.__init__, gl.make_admission

    def spy_init(self, learner, problem, *, seed, **kw):
        adapter_seeds.append(seed)
        real_init(self, learner, problem, seed=seed, **kw)

    def spy_admission(**kw):
        admission_seeds.append(kw["seed"])
        return real_admission(**kw)

    monkeypatch.setattr(gl.ServedGrowthAdapter, "__init__", spy_init)
    monkeypatch.setattr(gl, "make_admission", spy_admission)
    POSE_CALLS.clear()
    script = _items_script(_gen_id(), SEED, epochs=1)
    served_kw = {"pose": "test_g3_served_sitting:_spy_pose"}
    receipt, out = _sit(root, monkeypatch, script, served_kw=served_kw)
    assert POSE_CALLS == [(SEED, ADMISSION)] and admission_seeds == [ADMISSION]
    assert type(receipt["admission_seed"]) is int and receipt["admission_seed"] == ADMISSION  # R5
    assert adapter_seeds and set(adapter_seeds) == {SEED}
    assert len(out) == len(script)


@pytest.mark.parametrize("bad", [True, False, 9950.0, "9950", None, 8999, 10000, -1, 2**64])
def test_an_admission_seed_not_an_exact_int_in_seed_block_is_refused_before_the_pose(bad):
    """Refused by name before anything runs (no pose call, no worker). G3 checks SEED_BLOCK only:
    the run's claimed [lo, hi) and the HMAC formula are G10's checks (N37.2)."""
    from snn_data_lake.instruments import engine_generation as eg

    POSE_CALLS.clear()
    with pytest.raises(eg.EngineRefused, match="SERVED: the admission seed"):
        eg._served_sitting(None, 9900, None, 1, _bare_served(admission_seed=bad), None, None, None)
    assert POSE_CALLS == []


def test_a_served_dict_without_the_admission_seed_or_with_any_other_key_is_refused():
    """No silent fall-back to the boot seed: the fourth key is required; `seed`, `K` or any other
    key refuses (K never reaches the examinee)."""
    from snn_data_lake.instruments import engine_generation as eg

    POSE_CALLS.clear()
    no_admission = {"problem_id": _gen_id(), "job": JOB, "pose": "test_g3_served_sitting:_spy_pose"}
    bad = [no_admission, _bare_served(seed=9950), _bare_served(K="00" * 32)]
    for served in bad:
        with pytest.raises(eg.EngineRefused, match="problem_id, job, pose and admission_seed"):
            eg._served_sitting(None, 9900, None, 1, served, None, None, None)
    assert POSE_CALLS == []


def test_a_served_pose_that_puts_the_admission_seed_in_the_factory_is_refused(root, monkeypatch):
    """The canonical adapter refuses a factory seed other than the learner's (boot) seed."""
    from test_engine_generation import SEED

    _opened(monkeypatch)
    script = _items_script(_gen_id(), SEED, epochs=1)
    with pytest.raises(ValueError, match="canonical seed must match learner.seed"):
        _sit(root, monkeypatch, script, served_kw={"pose": "test_g3_served_sitting:_factory_pose"})


def _factory_pose(brain, problem, seed, admission_seed):
    kw = _served_pose(brain, problem, seed, admission_seed)
    kw["factory"]["seed"] = admission_seed
    return kw
