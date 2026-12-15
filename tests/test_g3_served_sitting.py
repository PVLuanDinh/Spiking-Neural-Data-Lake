"""G3 amendment (m) r2+r3+r4 (g3-generated-growth-AMENDMENTS-DRAFT-1215.md; A and B confirm with
changes): a sealed sitting's attempt epoch is fed by the scorer (`scorer_v1`). Piece M1:
GrowthLoop's one served branch. A served solve is SOLVED_SERVED (never SOLVED: no on_solve, no
save row, no solved event, no sink); a sitting cut short by the scorer is CLOSED_SERVED (no
attempt row); no trial on this path; no growth before one served epoch; diagnosis OFF. Reds'
intents, committed first. Scripted learners on tmp_path lakes; nothing measured."""

import pytest
from test_growth_loop import VALUES, GrowthLoop, ScriptedLearner, _source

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
    from snn_data_lake.readout import problem_generator_pure as pg
    from snn_data_lake.readout import taught_problems as tp

    monkeypatch.setattr(pg, "CAP_IN_SET", True)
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
