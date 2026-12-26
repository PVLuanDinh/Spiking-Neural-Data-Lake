"""floor99.v1 (g3-growth-loop.md amendment (p) 14): the first growth of a `gs.` problem is eleven
batches of nine with no attempt in between. Tiny problems, throwaway homes and an exposed seed: the
bookkeeping, not learning. Exams are failed by script so that single steps reach 99 units too."""

import functools
import json
import random

import pytest
import test_g3_shared_home as base
from test_g3_column_v2 import _batch, _taught
from test_g3_shared_home import ONE, SEED, TWO, Stop, _answers, _ops, _restarted, _run_all
from test_g3_shared_home import brain as brain  # noqa: PLC0414
from test_g3_shared_home import small as small  # noqa: PLC0414

from snn_data_lake.growth import growth_loop as gl
from snn_data_lake.growth.grower import TRIAL_KIND
from snn_data_lake.growth.growth_loop import LedgerError
from snn_data_lake.instruments import shared_home as sh
from snn_data_lake.readout import posed_problem as pp
from snn_data_lake.readout import taught_problems as tp

FLOOR, V2 = "floor99.v1", "column.v2"
NAMED = {"exam": "exam.v2", "source": V2}
LEVEL = ["attempt"] * 4
FIRST = LEVEL + ["spend"] * 11 + LEVEL
BY_BRAIN = "first growth undone by the brain"
BY_STOP = "first growth undone by a stop from outside"
teach = functools.partial(sh.teach, **NAMED, floor=FLOOR)


@pytest.fixture(autouse=True)
def few_exam_texts(monkeypatch):
    """Two of the 40 spare word groups of exam.v2: these check the bookkeeping."""
    real = tp.gs_spare
    monkeypatch.setattr(tp, "gs_spare", lambda seed, slot: real(seed, slot)[:2])


@pytest.fixture
def floored(monkeypatch):
    monkeypatch.setattr(sh, "teach", teach)


def _first(brain, monkeypatch, passes=99):
    """ONE solved with nine units, without the setting, before TWO is taught with it."""
    read = base._exams(monkeypatch, {ONE: 9, TWO: passes})
    teach.func(brain, ONE, SEED, **NAMED)
    return read


def _born(brain, pid):
    rows = [r for r in brain.grower.ledger.units() if r["problem_id"] == pid]
    return [{k: v for k, v in r.items() if k not in ("seq", "ts")} for r in rows]


def _retired(brain, pid):
    events = brain.grower.ledger.events()
    return [r for r in events if r.get("kind") == "unit_retire" and r["problem_id"] == pid]


# ---- the rule ----
def test_the_first_growth_is_the_first_99_units_of_eleven_single_steps(small, monkeypatch):
    def run(**setting):
        with base.home.throwaway_home():
            made = base.gc.make(SEED)
            sh.mark(made.grower.ledger)
            try:
                with monkeypatch.context() as m:
                    base._exams(m, {ONE: 99})
                    rec = sh.teach(made, ONE, SEED, **NAMED, **setting)
                spends = [r for r in made.grower.ledger._problem_rows(ONE) if r["op"] == "spend"]
                return rec, _ops(made, ONE), _born(made, ONE), spends
            finally:
                made.close()

    single, at_once = run(), run(floor=FLOOR)
    for rec, *_ in (single, at_once):
        assert (rec.state, rec.spend_units, rec.budgets_drawn) == ("SOLVED", 99, 3)
    assert single[1] == LEVEL + (["spend"] + LEVEL) * 11 and at_once[1] == FIRST
    assert at_once[2] == single[2]  # ids, batches, places, signs, digests
    assert [r.get("floor") for r in at_once[3]] == [FLOOR] * 11
    assert not any("floor" in r for r in single[3])
    (epoch,) = tp.GS_PROBLEMS[ONE].teach_epochs(SEED, 1)  # as G10's `grown_units` takes them
    taught = {turns[-1].text: turns[-1].label for turns in epoch}
    want = []
    for o in range(0, 99, 9):
        want += gl.column_batch(tuple(taught), tuple(taught.values()), SEED, ONE, o, 9, V2, 0)[0]
    keys = ("w_in", "threshold", "window", "sign")
    assert [[list(u.w_in), u.threshold, u.window, u.sign] for u in want] == [
        [list(r["w_in"]) if k == "w_in" else r[k] for k in keys] for r in at_once[2]
    ]


def test_batches_of_nine_follow_up_to_135_units_and_24_attempts(brain, monkeypatch, floored):
    base._exams(monkeypatch, {ONE: 999})
    rec = sh.teach(brain, ONE, SEED)
    assert (rec.state, rec.spend_units, rec.attempts) == ("UNSOLVED", 135, 24)
    assert _ops(brain, ONE) == FIRST + (["spend"] + LEVEL) * 4
    spends = [r for r in brain.grower.ledger._problem_rows(ONE) if r["op"] == "spend"]
    assert ["floor" in r for r in spends] == [True] * 11 + [False] * 4
    out = sh.outcome(brain, ONE)
    assert out["result"] == "not solved within 135 units" and out["floor"] == FLOOR
    assert out["note"] == "the smallest set was not looked for"


def test_a_problem_that_passes_without_units_grows_none(brain, monkeypatch, floored):
    base._exams(monkeypatch, {ONE: 0})
    assert sh.teach(brain, ONE, SEED).spend_units == 0


def test_a_second_problem_commits_its_99_and_the_first_one_reads_as_before(
    brain, monkeypatch, floored
):
    base._exams(monkeypatch, {ONE: 99, TWO: 99})
    sh.teach(brain, ONE, SEED)
    before, units = _answers(brain, ONE), list(brain._g9_actors[ONE].segment_units())
    assert sh.teach(brain, TWO, SEED).state == "SOLVED"
    assert _ops(brain, TWO) == FIRST and not _retired(brain, TWO)
    assert _answers(brain, ONE) == before
    assert list(brain._g9_actors[ONE].segment_units()) == units


# ---- stops, a brain's first problem ----
@pytest.fixture(scope="module")
def unstopped():
    return {}


@pytest.mark.parametrize(
    "where, after",
    [
        *(("after a batch", n) for n in (0, 4, 10)),
        ("between draws", 0),
        ("between draws", 1),
        ("before the exam", 4),
        ("before the row", 4),
    ],
)
def test_a_first_problem_goes_on_with_the_next_batch(
    small, monkeypatch, floored, unstopped, where, after
):
    if not unstopped:
        unstopped["runs"] = _run_all(monkeypatch, {ONE: 99})[:2]
    want, read = unstopped["runs"]
    got, reread, outcome = _run_all(monkeypatch, {ONE: 99}, where, ONE, after)
    assert got == want and outcome[ONE]["restarts"] == ["stopped"]
    assert [x for k, x in enumerate(reread) if x not in reread[:k]] == [
        x for k, x in enumerate(read) if x not in read[:k]
    ]


def test_a_half_written_batch_is_a_lost_brain(brain, monkeypatch, floored):
    base._exams(monkeypatch, {ONE: 99})
    real, left = gl.Ledger.record_spend, [3]

    def spend(self, pid, units, evals, **k):
        left[0] -= bool(units)
        if not left[0]:
            raise Stop
        return real(self, pid, units, evals, **k)

    with monkeypatch.context() as m, pytest.raises(Stop):
        m.setattr(gl.Ledger, "record_spend", spend)
        sh.teach(brain, ONE, SEED)
    brain = _restarted(brain)
    try:
        sh.teach(brain, ONE, SEED)
        assert sh.outcome(brain, ONE)["result"] == sh.BRAIN_LOST
    finally:
        brain.close()


def test_a_batch_refused_in_the_middle_ends_the_problem_by_todays_name(brain, monkeypatch, floored):
    base._exams(monkeypatch, {ONE: 99})
    real, calls = gl.column_batch, []

    def two_only(*a, **k):
        calls.append(a)
        units, evals = real(*a, **k)
        return (units if len(calls) < 3 else units[:-1]), evals

    monkeypatch.setattr(gl, "column_batch", two_only)
    rec = sh.teach(brain, ONE, SEED)
    assert (rec.state, rec.spend_units) == ("UNSOLVED", 18)
    out = sh.outcome(brain, ONE)
    assert (out["result"], out["units_in_use"]) == (sh.REFUSED, 18)
    assert sh.teach(brain, ONE, SEED).spend_units == 18  # final
    assert sh._solved(brain.grower.ledger, TWO) == []


# ---- the undo, a later problem ----
@pytest.mark.parametrize(
    "where, after, spent",
    [("after a batch", 0, 9), ("after a batch", 4, 45), ("between draws", 0, 45)]
    + [("after a batch", 10, 99), ("before the exam", 4, 99)],
)
def test_a_stop_before_the_commit_ends_a_later_problem_by_name(
    brain, monkeypatch, floored, where, after, spent
):
    _first(brain, monkeypatch)
    before = _answers(brain, ONE)
    with monkeypatch.context() as m, pytest.raises(Stop):
        base._stop(m, where, TWO, after)
        sh.teach(brain, TWO, SEED)
    brain = _restarted(brain)
    try:
        for _ in range(2):  # the second call finds a final end
            rec = sh.teach(brain, TWO, SEED)
            assert (rec.state, rec.spend_units, rec.attempts) == ("UNSOLVED", spent, 4)
        out = sh.outcome(brain, TWO)
        assert (out["result"], out["units_in_use"], out["batches_lost"]) == (BY_STOP, 0, 1)
        assert len(_retired(brain, TWO)) == spent and _answers(brain, ONE) == before
    finally:
        brain.close()


@pytest.mark.parametrize("closed", [False, True])
def test_a_stop_in_the_commit_keeps_all_99_or_none(brain, monkeypatch, floored, closed):
    """`closed`: the bracket is written and the grower's row is not, so the commit stands."""
    _first(brain, monkeypatch)
    door, record, seen = type(brain)._g9_door, gl.Ledger.record_event, []

    def at_door(self, value, *, ticket=None, mode):
        out = door(self, value, ticket=ticket, mode=mode)
        seen.append((mode, value["op"]))
        if not closed and seen.count(("bracket", "admit")) == 5:
            raise Stop
        return out

    def at_row(self, row):
        if closed and row["kind"] == "taught_commit" and len(row["unit_ids"]) == 99:
            raise Stop
        return record(self, row)

    with monkeypatch.context() as m, pytest.raises(Stop):
        m.setattr(type(brain), "_g9_door", at_door)
        m.setattr(gl.Ledger, "record_event", at_row)
        sh.teach(brain, TWO, SEED)
    brain = _restarted(brain)
    try:
        sh.teach(brain, TWO, SEED)
        out = sh.outcome(brain, TWO)
        want = ("passed", 99) if closed else (BY_STOP, 0)
        assert (out["result"], out["units_in_use"], out["units_spent"]) == (*want, 99)
    finally:
        brain.close()


@pytest.mark.parametrize("how", ["never-forget check", "discarded trial"])
def test_a_failed_check_takes_out_all_99_and_ends_the_problem_by_name(
    brain, monkeypatch, floored, how
):
    read = _first(brain, monkeypatch)
    before = _answers(brain, ONE)
    held = lambda: len(brain.grower._held[TWO]["since"])  # noqa: E731
    if how == "never-forget check":
        real = brain.grower._retention_loss
        monkeypatch.setattr(
            brain.grower, "_retention_loss", lambda pid: {ONE: [0]} if held() else real(pid)
        )
    else:
        fault = gl.CanonicalGrowthAdapter.trial_fault
        monkeypatch.setattr(
            gl.CanonicalGrowthAdapter,
            "trial_fault",
            lambda self: ("concurrent", "a chat turn landed") if held() else fault(self),
        )
    rec = sh.teach(brain, TWO, SEED)
    assert (rec.state, rec.spend_units, rec.attempts) == ("UNSOLVED", 99, 4)
    assert sum(pid == TWO for pid, *_ in read) == 5  # the attempt after the growth was the last
    lost = [r for r in brain.grower.ledger.events() if r.get("kind") == TRIAL_KIND]
    assert [len(r["unit_ids"]) for r in lost] == [99] and len(_retired(brain, TWO)) == 99
    assert sh.outcome(brain, TWO)["result"] == BY_BRAIN
    assert _answers(brain, ONE) == before


def test_a_later_batch_of_nine_lost_to_a_stop_is_not_the_first_growth(brain, monkeypatch, floored):
    _first(brain, monkeypatch, 117)
    with monkeypatch.context() as m, pytest.raises(Stop):
        base._stop(m, "after a batch", TWO, 11)
        sh.teach(brain, TWO, SEED)
    brain = _restarted(brain)
    try:
        rec = sh.teach(brain, TWO, SEED)
        assert (rec.state, rec.spend_units) == ("SOLVED", 117)
        assert sh.outcome(brain, TWO)["units_in_use"] == 108
    finally:
        brain.close()


# ---- the tickets of one trial (ticket rule D, point 5's dated line) ----
@pytest.fixture
def held(brain, monkeypatch, floored):
    """TWO stopped with its eleven batches in the open trial. -> (its adapter, the tickets held)."""
    _first(brain, monkeypatch)
    with monkeypatch.context() as m, pytest.raises(Stop):
        real = gl.CanonicalGrowthAdapter.attempt
        discard = gl.CanonicalGrowthAdapter.trial_discard
        full = lambda a: len(getattr(a, "_held_ticket", None) or ()) == 11  # noqa: E731

        def attempt(self, epochs):
            if full(self):
                raise Stop
            return real(self, epochs)

        m.setattr(gl.CanonicalGrowthAdapter, "attempt", attempt)
        # the stop leaves the trial open, as nothing of a killed program runs on
        m.setattr(gl.CanonicalGrowthAdapter, "trial_discard", lambda a: full(a) or discard(a))
        sh.teach(brain, TWO, SEED)
    adapter = brain.grower.problems[TWO].learner
    return adapter, [h["ticket"] for h in adapter._held_ticket]


def _segment(brain, pid):
    return brain._g9_actors[pid].segment_units()


def test_a_trial_holds_one_ticket_for_each_batch_and_no_twelfth(brain, held):
    adapter, tickets = held
    assert [len(t.ids) for t in tickets] == [9] * 11
    assert len(frozenset().union(*(t.ids for t in tickets))) == 99
    assert all(adapter.holds_ticket(t) and not t.consumed for t in tickets)
    trial = brain._g9_trial
    assert trial["admissions"] == 11
    admits = [json.loads(source) for source, _ in trial["ops"]]
    with pytest.raises(pp.PosedRefused, match="G9_ADMISSIONS: 11"):
        brain._g9_trial_apply(admits[-1])
    units = brain._g9_trial["actors"][TWO].segment_units()[-9:]
    births = [r for r in brain.grower.ledger.units() if r["unit_id"] in tickets[-1].ids]
    with pytest.raises(pp.PosedRefused, match="G9_TICKET_HELD"):
        adapter.admit(units, births, tickets[-1])
    adapter.trial_discard()
    assert all(t.consumed for t in tickets) and not _segment(brain, TWO)
    adapter.trial_open()  # the growth is spent: the next trial holds one again
    assert brain._g9_trial["admissions"] == 1
    adapter.trial_discard()


def test_no_admission_follows_a_lesson_of_the_trial(brain, held):
    trial = brain._g9_trial
    last = json.loads(trial["ops"][-1][0])
    trial["ops"][-1] = ("a lesson", None)
    with pytest.raises(pp.PosedRefused, match="after a lesson"):
        brain._g9_trial_apply(last)
    held[0].trial_discard()


@pytest.mark.parametrize("how", ["swapped", "missing", "repeated", "extra"])
def test_each_batch_is_paid_by_its_own_ticket(brain, held, how):
    adapter, tickets = held
    h = adapter._held_ticket
    h[:] = {
        "swapped": [h[1], h[0], *h[2:]],
        "missing": h[:-1],
        "repeated": [*h[:-1], h[0]],
        "extra": [*h, h[0]],
    }[how]
    with pytest.raises(pp.PosedRefused, match="G9_TICKETS"):
        adapter.trial_commit({"problem_id": TWO})
    assert all(t.consumed for t in (x["ticket"] for x in h))
    assert not _segment(brain, TWO) and brain._g9_trial is None


def test_an_error_between_the_paid_batches_leaves_no_ticket_and_no_unit(brain, held, monkeypatch):
    adapter, tickets = held
    door, seen = type(brain)._g9_door, []

    def at_door(self, value, *, ticket=None, mode):
        if mode == "bracket" and len(seen) == 5:
            raise base.Fault
        seen.append(value["op"])
        return door(self, value, ticket=ticket, mode=mode)

    monkeypatch.setattr(type(brain), "_g9_door", at_door)
    body = {"problem_id": TWO, "unit_ids": [], "epochs": 1, "solved": False, "report": {}}
    with pytest.raises(base.Fault):
        adapter.trial_commit({**body, "held_gained": {}, "held_gained_then_lost": {}})
    assert seen == ["admit"] * 5 and all(t.consumed for t in tickets)
    assert not _segment(brain, TWO) and brain._r2_fault is not None  # closed, as today


def test_a_commit_that_leaves_one_ticket_unpaid_is_an_error(brain, held, monkeypatch):
    adapter, tickets = held
    monkeypatch.setattr(
        type(brain),
        "_g9_trial_commit",
        lambda self, commit, tickets: [t.consume(h["rows"]) for t, h in paid[:-1]],
    )
    paid = [(h["ticket"], h) for h in adapter._held_ticket]
    with pytest.raises(LedgerError, match="without paying"):
        adapter.trial_commit({"problem_id": TWO})
    assert not adapter.holds_ticket(tickets[-1])


def test_without_the_setting_a_trial_holds_one_admission(brain, monkeypatch):
    _first(brain, monkeypatch, 9)
    door, seen = type(brain)._g9_door, []

    def at_door(self, value, *, ticket=None, mode):
        out = door(self, value, ticket=ticket, mode=mode)
        if mode == "trial" and value["op"] == "admit":
            seen.append(self._g9_trial["admissions"])
            with pytest.raises(pp.PosedRefused, match="G9_ADMISSIONS: 1 "):
                door(self, value, ticket=ticket, mode=mode)
        return out

    monkeypatch.setattr(type(brain), "_g9_door", at_door)
    assert sh.teach(brain, TWO, SEED, **NAMED).state == "SOLVED" and seen == [1]


# ---- the setting and the twin ----
@pytest.mark.parametrize("other", [{"exam": "exam.v1"}, {"source": "column.v1"}])
def test_it_runs_only_with_the_second_exam_and_source(brain, other):
    with pytest.raises(LedgerError, match="SHARED_SETTING"):
        sh.teach(brain, ONE, SEED, **{**NAMED, **other}, floor=FLOOR)
    assert ONE not in brain.grower.ledger.problem_ids()
    fix = {"check": "exam.v2", "fit_epochs": 25, "source": V2, "floor": FLOOR}
    gl.check_growth_fix(fix, tp.GS_PROBLEMS[ONE])
    wrong = {"check": other.get("exam", "exam.v2"), "source": other.get("source", V2)}
    with pytest.raises(pp.PosedRefused, match="GROWTH_FIX_FLOOR"):
        gl.check_growth_fix({**fix, **wrong}, tp.GS_PROBLEMS[ONE])


def test_it_is_off_unless_named_and_a_problem_keeps_what_it_began_with(brain, monkeypatch):
    with monkeypatch.context() as m, pytest.raises(Stop):
        base._exams(m, {ONE: 9})
        base._stop(m, "before the exam", ONE, 1)
        sh.teach(brain, ONE, SEED, **NAMED)
    assert sh._rows(brain.grower.ledger, ONE, sh.START_KIND)[0]["floor"] is None
    brain = _restarted(brain)
    try:
        with pytest.raises(LedgerError, match="SHARED_FLOOR"):
            teach(brain, ONE, SEED)
    finally:
        brain.close()


def test_the_new_twin_shuffles_the_labels_afresh_for_every_batch():
    _, labels = _taught(ONE)
    mixes = []
    for ordinal in (0, 9, 18):
        key = f"shuf:{SEED}:{ONE}:{ordinal}"
        mixes.append(random.Random(key).sample(labels, len(labels)))
        assert _batch(ONE, "column.shuffled.v3", ordinal) == _batch(
            ONE, V2, ordinal, labels=mixes[-1]
        )
    assert mixes[0] != mixes[1] != mixes[2]
