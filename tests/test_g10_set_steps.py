"""A new problem tries the solved problems' sets, one after another, before it may grow
(specs/022-unified-brain-arc/evidence/g10-set-grant-DESIGN-1224.md, sections 5 and 14.2 to 14.4).
The numbers are its section 8's. Two word groups a split, an exposed fixture seed and scripted exam
verdicts: these check the bookkeeping, not learning. Throwaway homes only; no measurement."""

import errno
import itertools
import json
import shutil
from contextlib import ExitStack, contextmanager

import pytest
from test_g3_shared_home import FOUR, SEED, _answers, _script, _small

from snn_data_lake.growth import set_steps as ss
from snn_data_lake.growth.growth_loop import FLOOR_STOPPED, LedgerError
from snn_data_lake.instruments import growth_confirm as gc
from snn_data_lake.instruments import shared_home as sh
from snn_data_lake.readout import posed_problem as pp
from snn_data_lake.readout import taught_problems as tp
from snn_data_lake.substrate import home

#: solved problems whose nine units each fire on every taught text of the new one
OLD = ("gs.t3.q4.2", "gs.t4.p5.1", "gs.t5.q5.2")
NEW = "gs.q.q3.1"
FAIL2 = ["fail", "fail"]


def _smaller(m):
    """`_small`, and quarters of single texts: two word groups can't be dealt in four."""
    _small(m)
    m.setattr(ss, "_unbroken", lambda quarters, groups: True)

    def quarters(problem, seed):
        texts = sorted(t for g in ss._word_groups(problem, seed).values() for t in g)
        return [texts[k::4] for k in range(4)]

    m.setattr(ss, "quarters", quarters)


@pytest.fixture(scope="module")
def start(tmp_path_factory):
    """A closed home whose brain solved OLD with nine units each and offers the three sets."""
    m = pytest.MonkeyPatch()
    kept = str(tmp_path_factory.mktemp("set_steps") / "home")
    try:
        _smaller(m)
        with home.throwaway_home() as where:
            brain = gc.make(SEED)
            sh.mark(brain.grower.ledger)
            for pid in OLD:
                loop = sh.pose(brain, pid, SEED)
                _script(m, loop, [*FOUR, "pass"])
                assert brain.grower.run(pid).state == "SOLVED"
            sh.offer_sets(brain)
            brain.close()
            shutil.copytree(where, kept)
    finally:
        m.undo()
    return kept


@contextmanager
def _booted(kept):
    with home.throwaway_home() as where:
        shutil.copytree(kept, where, dirs_exist_ok=True)
        brain = gc.make(SEED)
        assert brain._r2_fault is None and not brain._g9_refused
        try:
            yield brain
        finally:
            if not getattr(brain, "_r2_draft_closed", False):
                brain.close()


@pytest.fixture
def brain(start, monkeypatch):
    _smaller(monkeypatch)
    with _booted(start) as made:
        yield made


@contextmanager
def _next(brain):
    """The next process after this one ended here: a brain on a copy of the home on the disk."""
    with _booted(brain._boot_home) as again:
        yield again


def _plan(monkeypatch, plan):
    """The verdicts of NEW's exams, in order; every exam is asked for real. An exception in the plan
    is raised in that exam's place. What is left of the plan."""
    from snn_data_lake.growth.growth_loop import CanonicalGrowthAdapter as Adapter

    left, exam = list(plan), Adapter.exam

    def scripted(self):
        real = exam(self)
        if self.problem.id != NEW:
            return real
        said = left.pop(0)
        if isinstance(said, BaseException):
            raise said
        return {**real, "wrong": [] if said == "pass" else [["a text", "GREET", "GOAL"]]}

    monkeypatch.setattr(Adapter, "exam", scripted)
    return left


def _teach(brain, **settings):
    settings = {"exam": "exam.v2", "pick_sets": pp.PICK_SETS, **settings}
    return sh.teach(brain, NEW, SEED, **settings)


def _end(brain):
    """The last state row: (why the run ended, the refusal it names)."""
    rows = [r for r in brain.grower.ledger._problem_rows(NEW) if r["op"] == "state"]
    return rows[-1].get("reason"), rows[-1].get("refusal", "")


def _tries(brain):
    """(step, attempt, how it ended) of every attempt on record."""
    rows = ss._rows(brain.grower.ledger, NEW, ss.TRY_KIND)
    return [(r["step"], r["attempt"], r["result"]) for r in rows]


def _heard_units(brain):
    return sorted(u for u, s in brain._g9_population.scopes.items() if NEW in s)


def _units(brain, pid):
    return sorted(brain._g9_actors[pid].segment_ids())


def _order(brain):
    (row,) = ss._rows(brain.grower.ledger, NEW, ss.RANK_KIND)
    return row["order"]


def test_11_the_first_set_that_passes_is_kept_and_nothing_grows(brain, monkeypatch):
    before = {p: _answers(brain, p) for p in OLD}
    left = _plan(monkeypatch, [*FOUR, "fail", "pass", "pass", "pass"])
    rec = _teach(brain)
    assert rec.state == "SOLVED", _end(brain)
    assert not left and rec.spend_units == 0
    failed, kept = "failed", "right, not kept"
    assert _tries(brain) == [(1, 1, failed), (1, 2, kept), (1, 3, kept)]
    assert _heard_units(brain) == _units(brain, _order(brain)[0])
    assert {p: _answers(brain, p) for p in OLD} == before
    told, first = sh.outcome(brain, NEW), _order(brain)[0]
    assert told["steps"] == [{"sets": [first], "wrong": [1, 0, 0, 0]}]
    assert told["sets_kept"] == [first]


def test_growth_opens_after_every_set_failed(brain, monkeypatch):
    left = _plan(monkeypatch, [*FOUR, *FAIL2, "pass", *FAIL2, *FAIL2, *["pass"] * 4])
    rec = _teach(brain)
    assert rec.state == "SOLVED", _end(brain)
    assert not left and rec.spend_units == 9
    assert _heard_units(brain) == _units(brain, NEW)
    assert ss._rows(brain.grower.ledger, NEW, ss.START_KIND)[-1]["part"] == "grow"
    told = sh.outcome(brain, NEW)
    assert [s["wrong"] for s in told["steps"]] == [[1, 1], [0, 1, 1], [1, 1]]
    assert told["sets_kept"] == []


def test_11_a_right_set_ranked_third_is_kept_after_two_failed_steps(brain, monkeypatch):
    left = _plan(
        monkeypatch, [*FOUR, *FAIL2, "pass", *FAIL2, "pass", "pass", "pass", "fail", "pass"]
    )
    rec = _teach(brain, rank={"rule": "random", "seed": 1})
    assert rec.state == "SOLVED", _end(brain)
    assert not left and rec.spend_units == 0 and rec.attempts == 5
    assert [s for s, _, _ in _tries(brain)] == [1, 1, 2, 2, 2, 3, 3, 3, 3]
    assert _heard_units(brain) == _units(brain, _order(brain)[2])
    (solved,) = [r for r in brain.grower.ledger.events() if r.get("kind") == "taught_commit"][-1:]
    step = solved["report"]["step"]
    assert (step["step"], step["attempt"], step["earlier"]) == (3, 5, [True, True, True, False])


# ---- 22, 1 and 10: the rule of a step, what growth needs, the lesson orders ---------------------


def test_22_every_order_of_five_attempts_ends_as_the_table_says():
    """The exam's rule written a second time: a step stops at its second wrong attempt; it passes at
    the fourth when that one is right with at most one wrong before it, and at the fifth when the
    fourth alone was wrong and the fifth is right."""

    def table(order):
        for n in range(1, 6):
            wrong = [k for k, right in enumerate(order[:n], 1) if not right]
            if len(wrong) == 2:
                return n, False
            if n == 4 and 4 not in wrong:
                return n, True
            if n == 5 and wrong == [4]:
                return n, True
        raise AssertionError(order)

    for order in itertools.product((True, False), repeat=5):
        n, passed = table(order)
        said = [ss.step_passed(list(order[:k])) for k in range(1, n + 1)]
        assert said == [None] * (n - 1) + [passed], order


SETS = {f"gs.t{k}.p3.{k}": [10 * k, 10 * k + 1] for k in range(5)}


class _Record:
    """A ledger's rows as `check_tried` reads them."""

    def __init__(self, zero, rows):
        self.zero, self.rows = zero, rows

    def _level_rights(self, pid):
        return self.zero

    def events(self):
        return self.rows


def _record(steps, order=None, every=False, sets=SETS):
    """Step 0 failed, then `steps`: the verdicts of each step's attempts, as `run` writes them."""
    order = list(sets) if order is None else order
    rows = [{"kind": ss.RANK_KIND, "problem_id": NEW, "order": order}]
    for (step, place, given), rights in zip(ss._plan(sets, order, every), steps, strict=True):
        for n, right in enumerate(rights, 1):
            number = ss.block(step if every else place, n, every)
            row = {"kind": ss.TRY_KIND, "problem_id": NEW, "step": step, "place": place}
            row |= {"attempt": n, "sets": given, "block": number}
            rows.append({**row, "wrong": [] if right else [["a", "b", "c"]]})
    return _Record([True, True, True, False], rows)


T, F = True, False
FAILED = [[F, F], [F, T, F], [T, F, T, F], [T, T, F, F], [T, T, T, F, F]]


@pytest.mark.parametrize("every", [False, True])
def test_1_growth_opens_after_steps_of_two_to_five_failed_attempts(every):
    for order in (None, list(reversed(SETS))):
        ss.check_tried(_record(FAILED, order, every), NEW, SETS, every)
    ss.check_tried(_Record([F] * 4, []), NEW, {})  # a brain without sets needs step 0 only


def _drop(k):
    return lambda r: r.rows.pop(k)


def _put(k, **changed):
    return lambda r: r.rows.__setitem__(k, {**r.rows[k], **changed})


#: the rows are: 0 the ranking, 1-2 step 1, 3-5 step 2, 6-9 step 3, 10-13 step 4, 14-18 step 5
@pytest.mark.parametrize(
    "change",
    [
        lambda r: r.zero.pop(),  # step 0 has three attempts
        lambda r: r.zero.__setitem__(3, True),  # step 0 passed
        lambda r: r.rows.__delitem__(slice(1, 3)),  # a step missing
        lambda r: r.rows.__delitem__(slice(14, 19)),  # the last step missing
        _drop(2),  # a step with one failure
        _put(18, wrong=[]),  # a step that passed
        _drop(4),  # a gap in the numbers
        _put(4, block=ss.block(2, 3)),  # a block of another attempt
        _put(5, block=ss.block(2, 2)),  # one block twice
        _put(5, place=3),
        _put(5, sets={"gs.t1.p3.1": [10]}),  # a part of the set
        lambda r: r.rows.extend(r.rows[1:3]),  # a step there twice
        lambda r: r.rows.insert(1, r.rows.pop(3)),  # steps mixed
        lambda r: r.rows.append({**r.rows[2], "attempt": 3, "block": ss.block(1, 3), "step": 5}),
        _drop(0),  # not ranked
        lambda r: r.rows.append(r.rows[0]),  # ranked twice
        _put(0, order=list(SETS)[:4]),  # four of the five
        _put(0, order=list(reversed(SETS))),  # another order than the steps
        _put(0, order=[]),
    ],
)
def test_1_growth_is_refused_on_any_other_record(change):
    record = _record(FAILED)
    change(record)
    with pytest.raises(LedgerError, match="SETS_NOT_TRIED|SET_RANK"):
        ss.check_tried(record, NEW, SETS)


def test_1_growth_is_refused_when_the_steps_did_not_run(brain, monkeypatch):
    _plan(monkeypatch, FOUR)
    monkeypatch.setattr(ss, "run", lambda *a: False)
    rec = _teach(brain)
    assert rec.state == "UNSOLVED" and rec.spend_units == 0
    assert "SET_RANK_MISSING" in _end(brain)[1] and not _units(brain, NEW)


def test_10_no_two_attempts_share_a_lesson_order():
    """Growth's own 64 attempts, five sets with five attempts each, and the arm with all sets."""
    problem, fit = tp.GS_PROBLEMS[NEW], 2
    growth = list(problem.teach_epochs(SEED, tp.GS_ATTEMPTS * fit))
    orders = [growth[k : k + fit] for k in range(0, len(growth), fit)]
    numbers = [
        ss.block(p, n, every)
        for every in (False, True)
        for p, n in itertools.product(range(1, 6), repeat=2)
    ]
    assert min(numbers) > tp.GS_ATTEMPTS and len(set(numbers)) == 50
    orders += [ss.block_epochs(problem, SEED, number, fit) for number in numbers]
    texts = [json.dumps([[e[0].text for e in epoch] for epoch in o]) for o in orders]
    assert len(set(texts)) == len(texts) == 114
    want = sorted(e[0].text for e in growth[0])
    assert all(sorted(e[0].text for e in epoch) == want for o in orders for epoch in o)
    # the same set has the same block whatever its rank
    plans = [ss._plan(SETS, order, False) for order in (list(SETS), list(reversed(SETS)))]
    places = [{next(iter(given)): place for _, place, given in plan} for plan in plans]
    assert places[0] == places[1]


# ---- 13 and 2: the ranking ----------------------------------------------------------------------


def test_13_a_broken_quarter_is_refused():
    problem = tp.GS_PROBLEMS[NEW]
    groups = ss._word_groups(problem, SEED)
    dealt = ss.quarters(problem, SEED)
    assert [len(q) for q in dealt] == [32] * 4 and ss._unbroken(dealt, groups)
    assert dealt == ss.quarters(problem, SEED)
    swapped = [list(q) for q in dealt]
    swapped[0][0], swapped[1][0] = swapped[1][0], swapped[0][0]
    assert not ss._unbroken(swapped, groups)  # two word groups are split
    assert not ss._unbroken(dealt[:3], groups)
    word = next(iter(groups))[0]  # one word in one quarter only
    alone = sorted(t for g, texts in groups.items() if g[0] == word for t in texts)
    rest = sorted(t for g, texts in groups.items() if g[0] != word for t in texts)
    third = len(rest) // 12 * 4
    broken = [alone, rest[:third], rest[third : 2 * third], rest[2 * third :]]
    assert not ss._unbroken(broken, groups)


def test_13_a_ranking_with_broken_quarters_ends_the_run(brain, monkeypatch):
    _plan(monkeypatch, FOUR)
    monkeypatch.setattr(ss, "_unbroken", lambda *a: False)
    _teach(brain)
    assert _end(brain)[0] == "refused" and "QUARTER_BROKEN" in _end(brain)[1]
    assert not _tries(brain) and not ss._rows(brain.grower.ledger, NEW, ss.RANK_KIND)


def test_2_a_text_that_was_not_taught_is_no_lesson_and_in_no_refit(brain, monkeypatch):
    learner = sh.pose(brain, NEW, SEED, "exam.v2", pick_sets=pp.PICK_SETS).learner
    problem = tp.GS_PROBLEMS[NEW]
    sets = brain._g9_set_offer(NEW)
    good = ss.block_epochs(problem, SEED, 1011, 1)
    for split in ("validation", "future"):
        item = problem.items(SEED, split)[0]
        lesson = problem._episode(item, problem.label(SEED, item))
        bad = [[*good[0][:-1], lesson]]
        learner.trial_open()
        with pytest.raises(LedgerError, match="SET_UNTAUGHT_TEXT"):
            learner.attempt(1, bad)
        learner.trial_discard()
        with pytest.raises(LedgerError, match="SET_UNTAUGHT_TEXT"):
            learner.four_refits(bad, [frozenset()], sets)
        with pytest.raises(LedgerError, match="SET_UNTAUGHT_TEXT"):
            learner.four_refits(good, [frozenset([lesson[-1].text])], sets)


def test_the_ranking_puts_the_set_with_the_most_right_answers_first(brain, monkeypatch):
    from snn_data_lake.growth.growth_loop import CanonicalGrowthAdapter as Adapter

    asked = []

    def refits(self, lessons, folds, given):
        asked.append((next(iter(given)), lessons, folds))
        return [{OLD[0]: 1, OLD[1]: 2, OLD[2]: 2}[next(iter(given))]] * 4

    monkeypatch.setattr(Adapter, "four_refits", refits)
    monkeypatch.setattr(
        Adapter, "lines_with", lambda self, given: (next(iter(given)), "the labels")
    )
    monkeypatch.setattr(ss, "_margin", lambda p, labels: {OLD[1]: 0.25, OLD[2]: 0.5}.get(p, 1.0))
    _plan(monkeypatch, [*FOUR, "pass", "pass", "pass", "pass"])
    assert _teach(brain).state == "SOLVED"
    assert _order(brain) == [OLD[2], OLD[1], OLD[0]]
    assert [p for p, *_ in asked] == list(OLD)  # each set once, on the same lessons and quarters
    assert all(a[1:] == asked[0][1:] for a in asked)
    (row,) = ss._rows(brain.grower.ledger, NEW, ss.RANK_KIND)
    assert row["scores"] == {OLD[0]: [4, 1.0], OLD[1]: [8, 0.25], OLD[2]: [8, 0.5]}
    # GIVEN takes these scores and puts the right set first
    ledger = _Record(None, [])
    ledger.record_event = ledger.rows.append
    loop = type("L", (), {"ledger": ledger, "learner": None, "problem_id": NEW})
    sets = {p: _units(brain, p) for p in OLD}
    rule = {"rule": "given", "first": OLD[0], "picked": row}
    assert ss._rank(loop, sets, rule, lambda part: None) == [OLD[0], OLD[2], OLD[1]]
    assert ledger.rows[0]["scores"] == row["scores"]
    assert ss._rank(loop, sets, rule, None) == [OLD[0], OLD[2], OLD[1]]  # a restart reads it


def test_the_margin_is_the_largest_lead_the_lines_allow():
    import numpy as np

    assert ss._margin(np.array([[1.0, 0], [0, 1.0]]), ["a", "b"]) > 0.9
    assert ss._margin(np.array([[1.0, 1], [1.0, 1]]), ["a", "b"]) == 0


# ---- 7 and 17: what an attempt leaves behind ---------------------------------------------------


def _brain_digest(brain):
    return (
        brain._g9_slice_digest(brain._g9_actors, brain._g9_population),
        brain._g9_chat_digest(),
        brain._r2_seq,
    )


def test_7_an_attempt_that_is_not_kept_leaves_a_start_row_and_its_own_row(brain, monkeypatch):
    seen, real = [], ss._attempt

    def attempt(loop, *args):
        before, rows = _brain_digest(brain), len(brain.grower.ledger.rows())
        kept = real(loop, *args)
        if not kept:
            assert _brain_digest(brain) == before and brain._g9_trial is None
        seen.append((kept, [r["kind"] for r in brain.grower.ledger.rows()[rows:]]))
        return kept

    monkeypatch.setattr(ss, "_attempt", attempt)
    _plan(monkeypatch, [*FOUR, "fail", "pass", "pass", "pass"])
    assert _teach(brain).state == "SOLVED"
    assert seen[:3] == [(False, [ss.START_KIND, ss.TRY_KIND])] * 3 and seen[3][0]
    (first, *_) = ss._rows(brain.grower.ledger, NEW, ss.TRY_KIND)
    problem = tp.GS_PROBLEMS[NEW]
    exam = [tp.combo_text(tp.GS, i) for i in tp.exam_items(problem, SEED, "exam.v2")]
    set_ = _order(brain)[0]
    place = 1 + OLD.index(set_)
    want = {"step": 1, "place": place, "attempt": 1, "sets": {set_: _units(brain, set_)}}
    want |= {"block": ss.block(place, 1), "exam": [8, ss._digest(exam)], "epochs": 1}
    want |= {"wrong": [["a text", "GREET", "GOAL"]], "result": "failed"}
    assert want.items() <= first.items() and 0 < first["fired"] <= 9
    held_out = {tp.combo_text(tp.GS, i) for i in problem.items(SEED, "future")}
    rows = json.dumps([r for r in brain.grower.ledger.events() if r.get("problem_id") == NEW])
    assert not [t for t in held_out if t in rows]


def _gift_of_nothing(m, brain):
    m.setattr(ss, "_give", lambda *a: None)


def _gift(m, brain, change):
    real = ss._give

    def give(owner, pid, sets):
        real(owner, pid, sets)
        people = owner._g9_trial["population"]
        lists = {u: list(s) for u, s in people.scopes.items()}
        change(lists, sorted(u for u in lists if pid in lists[u]))
        people.scopes = {u: tuple(sorted(s)) for u, s in lists.items()}

    m.setattr(ss, "_give", give)


def _one_too_few(m, brain):
    _gift(m, brain, lambda lists, given: lists[given[0]].remove(NEW))


def _one_too_many(m, brain):
    _gift(m, brain, lambda lists, given: lists[min(set(lists) - set(given))].append(NEW))


def _nothing_learned(m, brain):
    from snn_data_lake.growth.growth_loop import CanonicalGrowthAdapter as Adapter

    real = Adapter.exam

    def exam(self):
        actor = self._require_engine()[1]
        if brain._g9_trial and any(NEW in s for s in actor.population.scopes.values()):
            actor.reader.learner = actor._start_learner()
        return real(self)

    m.setattr(Adapter, "exam", exam)


def _half_a_fit(m, brain):
    from snn_data_lake.growth.growth_loop import CanonicalGrowthAdapter as Adapter

    real = Adapter.attempt

    def attempt(self, epochs, lessons=None):
        return real(self, epochs, lessons and [epoch[:4] for epoch in lessons])

    m.setattr(Adapter, "attempt", attempt)


def _other_lessons(m, brain):
    from snn_data_lake.growth.growth_loop import CanonicalGrowthAdapter as Adapter

    real = Adapter.attempt

    def attempt(self, epochs, lessons=None):
        return real(self, epochs, lessons and [epoch[::-1] for epoch in lessons])

    m.setattr(Adapter, "attempt", attempt)


def _silent_set(m, brain):
    m.setattr(pp.PosedActor, "fires_on_taught", lambda self, units: [])


def _short_exam(m, brain):
    from snn_data_lake.growth.growth_loop import CanonicalGrowthAdapter as Adapter

    real, items = Adapter.exam, tp.exam_items

    def exam(self):
        with pytest.MonkeyPatch.context() as inner:
            if brain._g9_trial and ss._rows(brain.grower.ledger, NEW, ss.RANK_KIND):
                inner.setattr(tp, "exam_items", lambda *a: items(*a)[:-1])
            return real(self)

    m.setattr(Adapter, "exam", exam)


def _late_fault(m, brain):
    from snn_data_lake.growth.growth_loop import CanonicalGrowthAdapter as Adapter

    def fault(self):
        ranked = ss._rows(brain.grower.ledger, NEW, ss.RANK_KIND)
        return ("trial", "a fault after the exam") if ranked else None

    m.setattr(Adapter, "trial_fault", fault)


def _earlier_answer(m, brain):
    real = brain.grower._retention_loss
    ranked = lambda: ss._rows(brain.grower.ledger, NEW, ss.RANK_KIND)  # noqa: E731
    m.setattr(brain.grower, "_retention_loss", lambda p: {OLD[0]: [0]} if ranked() else real(p))


def _earlier_unit(m, brain):
    real = ss._commit

    def commit(*args):
        people = brain._g9_trial["population"]
        people.frozen_by = {**people.frozen_by, OLD[0]: []}
        return real(*args)

    m.setattr(ss, "_commit", commit)


def _mismatch(m, brain):
    real = brain._g9_slice_digest

    def digest(actors, people, *ids):
        ranked = ss._rows(brain.grower.ledger, NEW, ss.RANK_KIND)
        broken = brain._g9_bracket and ranked
        return brain._g9_bracket if broken else real(actors, people, *ids)

    m.setattr(brain, "_g9_slice_digest", digest)


def _chat_turn_at_the_commit(m, brain):
    from snn_data_lake.growth.growth_loop import CanonicalGrowthAdapter as Adapter

    real = Adapter.trial_commit

    def commit(self, *args):
        if ss._rows(brain.grower.ledger, NEW, ss.RANK_KIND):
            raise RuntimeError("G9_TRIAL_DISCARDED (concurrent): a chat turn landed")
        return real(self, *args)

    m.setattr(Adapter, "trial_commit", commit)


EMPTY = {
    _gift_of_nothing: "TRY_SET_NOT_READ",
    _one_too_few: "TRY_SET_NOT_READ",
    _one_too_many: "TRY_SET_NOT_READ",
    _nothing_learned: "TRY_NOT_TAUGHT",
    _half_a_fit: "TRY_NOT_TAUGHT",
    _other_lessons: "TRY_NOT_TAUGHT",
    _silent_set: "TRY_SET_SILENT",
    _short_exam: "TRY_EXAM_CHANGED",
    _late_fault: "a fault after the exam",
}
FAULTS = {
    _earlier_answer: "TRY_ANSWER_CHANGED",
    _earlier_unit: "TRY_EARLIER_CHANGED",
    _chat_turn_at_the_commit: "TRY_DROPPED",
    _mismatch: "G9_TRIAL_MISMATCH",
}


@pytest.mark.parametrize("fault", [*EMPTY, *FAULTS])
def test_17_an_attempt_that_was_not_real_or_can_not_be_kept_ends_the_run_by_name(
    brain, monkeypatch, fault
):
    verdicts = ["fail"] * 9 if fault in EMPTY else ["pass"] * 9
    _plan(monkeypatch, [*FOUR, *verdicts])
    fault(monkeypatch, brain)
    rec = _teach(brain)
    reason, refusal = _end(brain)
    assert rec.state == "UNSOLVED" and reason == "refused" and rec.spend_units == 0
    assert ({**EMPTY, **FAULTS})[fault] in refusal, refusal
    assert len(_tries(brain)) == (0 if fault in EMPTY else 3)  # no row of it that counts
    assert not _heard_units(brain) and not _units(brain, NEW)
    rows = len(brain.grower.ledger.rows())
    assert _teach(brain).state == "UNSOLVED" and len(brain.grower.ledger.rows()) == rows
    if (
        fault is _mismatch
    ):  # all learning in this brain is closed; the end row is there all the same
        assert brain._r2_fault
        with _next(brain) as again:
            assert _teach(again).state == "UNSOLVED"
            assert len(again.grower.ledger.rows()) == rows


def test_17_an_attempt_without_a_set_that_taught_nothing_ends_the_run(brain, monkeypatch):
    from snn_data_lake.growth.growth_loop import CanonicalGrowthAdapter as Adapter

    _plan(monkeypatch, FOUR)
    real = Adapter.exam

    def exam(self):
        actor = self._require_engine()[1]
        actor.reader.learner = actor._start_learner()
        return real(self)

    monkeypatch.setattr(Adapter, "exam", exam)
    rec = _teach(brain)
    assert rec.attempts == 0 and "TRY_NOT_TAUGHT" in _end(brain)[1]


def test_17_a_stop_between_a_failed_check_and_its_end_row_repeats_the_attempt(brain, monkeypatch):
    _plan(monkeypatch, [*FOUR, "fail", "fail", "fail"])
    _silent_set(monkeypatch, brain)
    with monkeypatch.context() as m, pytest.raises(KeyboardInterrupt):
        m.setattr(sh, "_ended", _stop)
        _teach(brain)
    with _next(brain) as again:
        _teach(again)
        assert "TRY_SET_SILENT" in _end(again)[1] and not _tries(again)
        starts = [r for r in ss._rows(again.grower.ledger, NEW, ss.START_KIND) if "step" in r]
        assert [(r["step"], r["attempt"]) for r in starts] == [(1, 1)] * 2
        assert starts[0]["block"] == starts[1]["block"]


def _stop(*args, **kwargs):
    raise KeyboardInterrupt


# ---- 8: stops, crashes and holds -----------------------------------------------------------------

KEPT = [*FOUR, "fail", "fail", "fail", "pass", "pass", "pass"]  # the second step's fourth is kept
GROWN = [*FOUR, *FAIL2 * 3, *["pass"] * 4]


def _result(brain):
    """What a stopped run shares with the same run without a stop: everything but its start rows
    and the batch a stop took."""
    actor, ledger = brain._g9_actors[NEW], brain.grower.ledger
    learner = actor.reader.learner
    unit = lambda u: {k: v for k, v in pp.unit_rows([u])[0].items() if k != "unit_id"}  # noqa: E731
    return (
        ledger.ledger(NEW).state,
        [(r["solved"], r["check"]) for r in ledger._problem_rows(NEW) if r["op"] == "attempt"],
        ss._rows(ledger, NEW, ss.TRY_KIND),
        ss._rows(ledger, NEW, ss.RANK_KIND),
        pp.reader_weights_digest(learner.neurons),
        len(actor.segment_units()),
        _heard_units(brain) if not actor.segment_units() else None,
        [unit(u) for p in OLD for u in brain._g9_actors[p].segment_units()],
        actor.teaches,
        sum(
            r.get("kind") == "taught_commit" for r in ledger.events() if r.get("problem_id") == NEW
        ),
    )


@pytest.fixture(scope="module")
def whole(start):
    """The two plans run without a stop."""
    out = {}
    for name, plan in (("kept", KEPT), ("grown", GROWN)):
        with pytest.MonkeyPatch.context() as m:
            _smaller(m)
            with _booted(start) as brain:
                left = _plan(m, plan)
                assert _teach(brain).state == "SOLVED" and not left
                out[name] = _result(brain)
    return out


def _in_the_ranking(m, brain):
    from snn_data_lake.growth.growth_loop import CanonicalGrowthAdapter as Adapter

    real, calls = Adapter.four_refits, []

    def refits(self, *args):
        calls.append(1)
        return _raise() if len(calls) == 2 else real(self, *args)

    m.setattr(Adapter, "four_refits", refits)


def _event(m, brain, kind, after=False, nth=1):
    """The process ends at the `nth` row of `kind`, before or after it is written."""
    ledger, calls = brain.grower.ledger, []
    real = ledger.record_event

    def record(row):
        if row.get("kind") == kind and row.get("problem_id") == NEW:
            calls.append(1)
            if len(calls) == nth:
                if after:
                    real(row)
                _raise()
        return real(row)

    m.setattr(ledger, "record_event", record)


def _raise():
    raise STOPPED[0]


STOPPED = [KeyboardInterrupt()]


def _close_of_the_bracket(m, brain):
    real = brain._g9_mark_append

    def mark(value, **kw):
        if value["op"] == "trial_commit_close" and "step" in value["commit"]["report"]:
            _raise()
        return real(value, **kw)

    m.setattr(brain, "_g9_mark_append", mark)


def _solved_row(m, brain):
    ledger = brain.grower.ledger
    real = ledger.record_attempt

    def record(pid, solved, *args, **kw):
        return _raise() if solved else real(pid, solved, *args, **kw)

    m.setattr(ledger, "record_attempt", record)


def _units_in_the_trial(m, brain):
    ledger = brain.grower.ledger
    real = ledger.record_spend

    def record(*args, **kw):
        real(*args, **kw)
        _raise()

    m.setattr(ledger, "record_spend", record)


#: name: (which plan, how many exams were asked before the stop, where it stops)
POINTS = {
    "in the ranking": ("kept", 4, _in_the_ranking),
    "in an exam": ("kept", 5, None),
    "after a failed attempt's row": (
        "kept",
        6,
        lambda m, b: _event(m, b, ss.TRY_KIND, after=True, nth=2),
    ),
    "before a right attempt's row": ("kept", 7, lambda m, b: _event(m, b, ss.TRY_KIND, nth=4)),
    "between a right attempt and the next": (
        "kept",
        8,
        lambda m, b: _event(m, b, ss.TRY_KIND, after=True, nth=4),
    ),
    "inside the commit": ("kept", 9, _close_of_the_bracket),
    "after the commit": ("kept", 10, lambda m, b: _event(m, b, "taught_commit", nth=5)),
    "before the solved row": ("kept", 10, _solved_row),
    "before a batch": ("grown", 10, lambda m, b: _event(m, b, ss.START_KIND, after=True, nth=8)),
    "after a batch": ("grown", 10, _units_in_the_trial),
}


def _run_to(m, brain, point, how):
    """The run of `point` until `how` is raised there. How many exams are still to come."""
    name, asked, stop = POINTS[point]
    plan = {"kept": KEPT, "grown": GROWN}[name]
    m.setattr(f"{__name__}.STOPPED", [how])
    if stop is None:
        left = _plan(m, [*plan[:asked], how])
    else:
        left = _plan(m, plan)
        stop(m, brain)
    with pytest.raises(type(how)):
        _teach(brain)
    return name, plan[asked:], left


@pytest.mark.parametrize("point", [p for p in POINTS if p != "after a batch"])
def test_8_a_stopped_run_ends_as_the_same_run_without_a_stop(brain, whole, monkeypatch, point):
    with monkeypatch.context() as m:
        name, to_come, _ = _run_to(m, brain, point, KeyboardInterrupt())
    with _next(brain) as again:
        left = _plan(monkeypatch, to_come)
        rec = _teach(again)
        assert rec.state == "SOLVED", _end(again)
        assert rec.spend_units == {"kept": 0, "grown": 9}[name]
        assert sh.outcome(again, NEW)["batches_lost"] == 0
        assert not left and _result(again) == whole[name]


def test_8_a_batch_that_a_stop_took_is_spent_and_growth_goes_on(brain, whole, monkeypatch):
    """Without a floor, as amendment (p) 9 has it: four attempts on what is left, then the next
    batch. No step is made again."""
    with monkeypatch.context() as m:
        _, passes, _ = _run_to(m, brain, "after a batch", KeyboardInterrupt())
    with _next(brain) as again:
        left = _plan(monkeypatch, [*FOUR, *passes])
        rec = _teach(again)
        assert rec.state == "SOLVED" and not left, _end(again)
        assert rec.spend_units == 18 and sh.outcome(again, NEW)["batches_lost"] == 1
        got, want = _result(again), whole["grown"]
        # the state, the sets' attempts, the ranking, how many units it holds, the old units
        assert [got[i] for i in (0, 2, 3, 5, 7)] == [want[i] for i in (0, 2, 3, 5, 7)]


def test_8_a_stop_inside_the_first_growth_of_a_floor_ends_the_problem_by_name(brain, monkeypatch):
    """The one exception to "a stop goes on" (A and B, 2026-12-28 13:38Z): amendment (p) 14 point 6
    holds in this home, and the exam starts that arm again from its saved copy of the start."""
    floor = {"source": "column.v2", "floor": "floor99.v1"}
    with monkeypatch.context() as m, pytest.raises(KeyboardInterrupt):
        _plan(m, GROWN)
        m.setattr(f"{__name__}.STOPPED", [KeyboardInterrupt()])
        _units_in_the_trial(m, brain)
        _teach(brain, **floor)
    tries = _tries(brain)
    with _next(brain) as again:
        left = _plan(monkeypatch, ["pass"])
        assert _teach(again, **floor).state == "UNSOLVED" and left == ["pass"]
        assert _end(again)[0] == FLOOR_STOPPED and _tries(again) == tries


def test_8_one_crash_goes_on_and_a_second_one_at_another_attempt_ends_the_run(brain, monkeypatch):
    with monkeypatch.context() as m:
        _run_to(m, brain, "in an exam", RuntimeError("a crash"))
    with _next(brain) as again:
        _plan(monkeypatch, ["fail", "pass", RuntimeError("another crash")])
        with pytest.raises(RuntimeError, match="another crash"):
            _teach(again)
        tries = _tries(again)
        assert [t[:2] for t in tries] == [(1, 1), (1, 2), (2, 1)]
        with _next(again) as third:
            rec = _teach(third)
            assert rec.state == "UNSOLVED" and _end(third)[0] == sh.CRASHED_TWICE
            assert _tries(third) == tries and rec.attempts == 4 and rec.spend_units == 0
            rows = len(third.grower.ledger.rows())
            assert _teach(third).state == "UNSOLVED"
            assert len(third.grower.ledger.rows()) == rows


def _pose_ends(m, how):
    def pose(*args, **kwargs):
        raise how

    m.setattr(sh, "pose", pose)


@pytest.mark.parametrize("how", [KeyboardInterrupt(), MemoryError(), OSError(errno.ENOSPC, "full")])
def test_8_two_stops_at_one_point_end_nothing_and_five_hold_the_run(brain, monkeypatch, how):
    with monkeypatch.context() as m:
        _run_to(m, brain, "in an exam", how)
    with _next(brain) as again:
        with monkeypatch.context() as m:
            _pose_ends(m, how)
            for _ in range(4):  # the next starts end where the first one did
                with pytest.raises(type(how)):
                    _teach(again)
        rows = len(again.grower.ledger.rows())
        with pytest.raises(LedgerError, match="SHARED_HOLD"):
            _teach(again)
        assert len(again.grower.ledger.rows()) == rows
        assert sh.outcome(again, NEW)["result"] == "not ended"  # held is not failed
        if isinstance(how, MemoryError):  # A and B find that it can't go on
            assert sh.end_held(again, NEW).state == "UNSOLVED"
            assert sh.outcome(again, NEW)["result"] == sh.HELD_ENDED
            with pytest.raises(LedgerError, match="HELD_NOT"):
                sh.end_held(again, NEW)
            assert _teach(again, seen=5).state == "UNSOLVED" and not again._g9_trial
        elif isinstance(how, KeyboardInterrupt):  # they have seen the list: it goes on to its end
            left = _plan(monkeypatch, KEPT[5:])
            assert _teach(again, seen=5).state == "SOLVED" and not left


def test_8_four_starts_stopped_in_the_same_exam_do_not_end_the_problem(brain, monkeypatch):
    """5.2: stops never count against it, where any other problem has ended after three ("no
    progress"). Each start gets as far as the lessons of the same attempt."""
    with monkeypatch.context() as m:
        _run_to(m, brain, "in an exam", KeyboardInterrupt())
    with ExitStack() as later:
        for _ in range(3):
            brain = later.enter_context(_next(brain))
            with monkeypatch.context() as m, pytest.raises(KeyboardInterrupt):
                _plan(m, [KeyboardInterrupt()])
                _teach(brain)
        brain = later.enter_context(_next(brain))
        left = _plan(monkeypatch, KEPT[5:])
        assert _teach(brain).state == "SOLVED" and not left, _end(brain)
        reached = [r["last_reached"] for r in sh._rows(brain.grower.ledger, NEW, sh.START_KIND)[1:]]
        assert len(reached) == 4 and sh._end(reached, 0) == sh.NO_PROGRESS  # what is left out


def test_8_a_run_that_is_not_held_is_not_ended_by_hand(brain, monkeypatch):
    with monkeypatch.context() as m:
        _run_to(m, brain, "in an exam", KeyboardInterrupt())
    with pytest.raises(LedgerError, match="HELD_NOT"):
        sh.end_held(brain, NEW)


def test_a_run_keeps_its_setting_at_every_start(brain, monkeypatch):
    with monkeypatch.context() as m, pytest.raises(KeyboardInterrupt):
        _pose_ends(m, KeyboardInterrupt())
        _teach(brain)
    with pytest.raises(LedgerError, match="SHARED_SETS"):
        _teach(brain, pick_sets=None)
    for bad in ({"exam": "exam.v1"}, {"core": "many_brains.v1"}, {"pick_sets": "two_sets"}):
        with pytest.raises(LedgerError, match="SHARED_SETTING"):
            _teach(brain, **bad)
    with pytest.raises(LedgerError, match="SHARED_RANK"):
        _teach(brain, rank={"rule": "random", "seed": 1})


@pytest.mark.parametrize(
    "settings, why",
    [
        ({"rank": {"rule": "refit"}}, "SET_RANK_RULE"),
        ({"rank": {"rule": "random"}}, "SET_RANK_RULE"),
        ({"rank": {"rule": "random", "seed": None}}, "SET_RANK_RULE"),
        ({"rank": {"rule": "refits", "seed": 1}}, "SET_RANK_RULE"),
        ({"rank": {"rule": "given"}}, "SET_RANK_RULE"),
        (
            {"rank": {"rule": "given", "first": "gs.t0.p3.0", "picked": "OF OLD"}},
            "SET_RANK_DIFFERS",
        ),
        ({"rank": {"rule": "refits"}, "pick_sets": None}, "SHARED_SETTING"),
    ],
)
def test_a_wrong_rank_or_setting_is_refused_before_anything_is_written(brain, settings, why):
    if settings.get("rank", {}).get("picked"):
        picked = {"rule": "refits", "problem_id": NEW, "order": list(OLD)}
        settings = {"rank": {**settings["rank"], "picked": picked}}
    rows = len(list(brain.grower.ledger.events()))
    with pytest.raises(LedgerError, match=why):
        _teach(brain, **settings)
    assert len(list(brain.grower.ledger.events())) == rows


# ---- 12, 15 and 21: growth beside the sets, and the report-only setting ------------------------


def test_12_after_growth_the_new_reader_hears_its_own_units_alone(brain, monkeypatch):
    _plan(monkeypatch, GROWN)
    assert _teach(brain).state == "SOLVED"
    actor = brain._g9_actors[NEW]
    read = pp.scoped_feed(actor.feed, actor.population.unit_scopes(), NEW)
    mine = {u: any(row[j] for row in read) for j, u in enumerate(x.unit_id for x in actor.units)}
    assert sorted(u for u, on in mine.items() if on) == _units(brain, NEW)
    assert not any(mine[u] for p in OLD for u in _units(brain, p))
    rows = brain.grower.ledger.units()
    assert [r["scope"] for r in rows if r["problem_id"] == NEW] == [[NEW]] * 9


@pytest.fixture
def unoffered(monkeypatch):
    """The brain of `start` without its offer record."""
    _smaller(monkeypatch)
    with home.throwaway_home():
        made = gc.make(SEED)
        sh.mark(made.grower.ledger)
        for pid in OLD:
            loop = sh.pose(made, pid, SEED)
            _script(monkeypatch, loop, [*FOUR, "pass"])
            assert made.grower.run(pid).state == "SOLVED"
        yield made
        made.close()


def test_21_with_one_set_left_out_growth_opens_after_the_offered_steps(unoffered, monkeypatch):
    sh.offer_sets(unoffered, [OLD[1]])
    left = _plan(monkeypatch, [*FOUR, *FAIL2 * 2, *["pass"] * 4])
    rec = _teach(unoffered)
    assert rec.state == "SOLVED" and rec.spend_units == 9 and not left
    assert sorted(_order(unoffered)) == [OLD[0], OLD[2]]
    assert _heard_units(unoffered) == _units(unoffered, NEW)


def test_a_brain_without_sets_grows_after_step_zero(monkeypatch):
    _smaller(monkeypatch)
    with home.throwaway_home():
        made = gc.make(SEED)
        try:
            sh.mark(made.grower.ledger)
            sh.offer_sets(made)
            left = _plan(monkeypatch, [*FOUR, *["pass"] * 4])
            assert _teach(made).state == "SOLVED", _end(made)
            assert not left and len(_units(made, NEW)) == 9
            assert not ss._rows(made.grower.ledger, NEW, ss.RANK_KIND)
        finally:
            made.close()


def test_15_the_report_only_setting_needs_its_mark_and_no_judged_read_takes_it(brain, monkeypatch):
    sh.require_judged(brain)
    with pytest.raises(pp.PosedRefused, match="PICK_EVERY_SET_HOME"):
        sh.pose(brain, NEW, SEED, "exam.v2", pick_sets=pp.PICK_EVERY_SET)
    sh.mark_report_only(brain)
    with pytest.raises(LedgerError, match="REPORT_ONLY_HOME"):
        sh.require_judged(brain)
    left = _plan(monkeypatch, [*FOUR, *FAIL2 * 3, *["pass"] * 4])
    rec = _teach(brain, pick_sets=pp.PICK_EVERY_SET)
    assert rec.state == "SOLVED", _end(brain)
    assert not left and rec.spend_units == 9
    every = {p: _units(brain, p) for p in OLD}
    rows = ss._rows(brain.grower.ledger, NEW, ss.TRY_KIND)
    assert [r["sets"] for r in rows] == [every] * 6
    assert [r["block"] for r in rows] == [ss.block(s, a, True) for s in (1, 2, 3) for a in (1, 2)]
    assert _heard_units(brain) == sorted(sum(every.values(), _units(brain, NEW)))


def test_18_three_failed_attempts_in_a_row_are_no_refused_trials(brain, monkeypatch):
    left = _plan(monkeypatch, [*FOUR, *FAIL2, "fail", "pass", "pass", "pass"])
    assert _teach(brain).state == "SOLVED" and not left
    kinds = {r.get("kind") for r in brain.grower.ledger.events()}
    assert not kinds & {sh.TRIAL_KIND, "taught_blocked"}


def test_an_attempt_that_quiet_v1_ends_early_is_one_whole_fit(brain, monkeypatch):
    """The real 25 epochs, with three quiet ends: each row says how many ran."""
    monkeypatch.setattr(tp, "GS_FIT_EPOCHS", 25)
    left = _plan(monkeypatch, [*FOUR, "fail", "pass", "pass", "pass"])
    assert _teach(brain, quiet="quiet.v1").state == "SOLVED", _end(brain)
    ran = [r["epochs"] for r in ss._rows(brain.grower.ledger, NEW, ss.TRY_KIND)]
    assert not left and all(1 < n < 25 for n in ran), ran


# ---- practice in pieces, and the limited check of saved answers ----------------------------------


class _Practice:
    """NEW's run as night practice makes it, `size` lessons or texts a piece."""

    def __init__(self, brain, size=9, **settings):
        self.brain = brain
        self.night = sh.Pieces(lambda b: _teach(b, piece=size, **settings), size)

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.night.stop()  # its waiting thread would keep the brain in memory

    def go(self, until=None, between=lambda: None):
        """Piece after piece to the end, or until `until()` holds between two: then True."""
        self.night(self.brain)
        while self.night.running:
            if until is not None and until():
                return True
            between()
            self.night(self.brain)
        return False


def _in(brain, part, step=1, attempt=1, lessons=5):
    """Whether the run stands inside the ranking, or that attempt's lessons, or its commit."""
    ledger, trial = brain.grower.ledger, brain._g9_trial
    starts = ss._rows(ledger, NEW, ss.START_KIND)
    if not starts:
        return False
    if part == "rank":
        return starts[-1]["part"] == "rank" and not ss._rows(ledger, NEW, ss.RANK_KIND)
    here = starts[-1]["part"] == "try" and (starts[-1]["step"], starts[-1]["attempt"]) == (
        step,
        attempt,
    )
    taught = 0 if trial is None else sum(json.loads(o)["op"] == "teach" for o, _ in trial["ops"])
    asked = trial is not None and "asked" in trial
    if here and trial is not None and taught == 8:
        trial["asked"] = True  # the ops are counted again from 0 when the commit repeats them
    return here and lessons <= taught < 8 and asked == (part == "commit")


@pytest.mark.parametrize("name", ["kept", "grown"])
@pytest.mark.parametrize("settings", [{"piece": 9}, {"piece": 9, "saved": True}, {"saved": True}])
def test_in_pieces_or_with_the_limited_check_a_run_ends_as_it_does_without(
    brain, whole, monkeypatch, name, settings
):
    left = _plan(monkeypatch, {"kept": KEPT, "grown": GROWN}[name])
    before = {p: _answers(brain, p) for p in OLD}
    if "piece" not in settings:
        _teach(brain, **settings)
    else:
        seen = []

        def live():
            brain.tick()
            seen.append(_in(brain, "rank"))

        with _Practice(brain, settings["piece"], saved=settings.get("saved", False)) as practice:
            practice.go(between=live)
        assert sum(seen) > 10  # the ranking is no long wait
    assert not left and _result(brain) == whole[name], _end(brain)
    assert {p: _answers(brain, p) for p in OLD} == before
    assert (brain._g9_saved is not None) == settings.get("saved", False)


def test_the_limited_check_finds_an_earlier_answer_that_a_kept_set_moved(brain, monkeypatch):
    _plan(monkeypatch, [*FOUR, *["pass"] * 9])
    _earlier_answer(monkeypatch, brain)
    assert _teach(brain, saved=True).state == "UNSOLVED"
    assert "TRY_ANSWER_CHANGED" in _end(brain)[1] and not _heard_units(brain)


PLACES = {
    "in the ranking": ("rank", 0, 0, 4),
    "in a set's lessons": ("try", 1, 2, 5),
    "in the commit": ("commit", 2, 4, 10),
}


@pytest.mark.parametrize("kill", [False, True])
@pytest.mark.parametrize("place", PLACES)
def test_a_stop_between_two_pieces_loses_only_the_attempt_it_is_in(
    brain, whole, monkeypatch, place, kill
):
    part, step, attempt, asked = PLACES[place]
    with _Practice(brain, 1) as practice:
        with monkeypatch.context() as m:
            left = _plan(m, KEPT)
            assert practice.go(lambda: _in(brain, part, step, attempt))
            assert len(KEPT) - len(left) == asked
        if not kill:
            practice.night.stop()
        with _next(brain) as again, _Practice(again, 50) as more:
            _plan(monkeypatch, KEPT[asked - (part == "commit") :])
            more.go()
            assert _result(again) == whole["kept"], _end(again)
            out = sh.outcome(again, NEW)
            assert out["restarts"] == ["stopped" if kill else "paused"]
            assert out.get("pauses_in_one_trial") == (None if kill or part == "rank" else 1)
            # a finished attempt's lessons were not taught in vain
            assert (0 < out["taught_again"] <= 8) == (part != "rank")


def test_practice_goes_on_while_attempts_are_finished_and_stops_when_none_is(brain, monkeypatch):
    def pause(at, where, asked, size=1):
        with monkeypatch.context() as m, _Practice(at, size) as practice:
            _plan(m, KEPT[asked:])
            assert practice.go(lambda: _in(at, *where))

    with ExitStack() as later:
        for where, asked in (("rank",), 0), (("try", 1, 1), 4), (("try", 1, 2), 4), (("rank",), 0):
            if where == ("rank",) and asked == 0 and ss._rows(brain.grower.ledger, NEW, "set_rank"):
                break
            pause(brain, where, asked)
            brain = later.enter_context(_next(brain))
        for _ in range(sh.STARTS_WITHOUT_ATTEMPT):  # the start before these finished one
            pause(brain, ("try", 1, 2), 5)
            brain = later.enter_context(_next(brain))
        rows = len(brain.grower.ledger.rows())
        with pytest.raises(LedgerError, match="PIECES_TOO_SMALL"), _Practice(brain, 1) as practice:
            practice.go()
        assert len(brain.grower.ledger.rows()) == rows
        with _Practice(brain, 50) as practice:
            left = _plan(monkeypatch, KEPT[5:])
            practice.go()
        assert not left and brain.grower.ledger.ledger(NEW).state == "SOLVED"


def _drops(m, brain, times):
    """A chat turn that moves a solved problem lands in the first `times` commits of a set."""
    from snn_data_lake.growth.growth_loop import CanonicalGrowthAdapter as Adapter

    real, calls = Adapter.trial_commit, []

    def commit(self, body):
        if "step" in body["report"] and len(calls) < times:
            calls.append(1)
            raise RuntimeError("G9_TRIAL_DISCARDED (concurrent): a chat turn landed")
        return real(self, body)

    m.setattr(Adapter, "trial_commit", commit)
    return calls


def test_in_pieces_an_attempt_that_a_chat_turn_dropped_is_made_again(brain, whole, monkeypatch):
    calls = _drops(monkeypatch, brain, 2)
    left = _plan(monkeypatch, [*KEPT, "pass", "pass"])
    with _Practice(brain, 50) as practice:
        practice.go()
    assert len(calls) == 2 and not left and _result(brain) == whole["kept"], _end(brain)
    starts = [r for r in ss._rows(brain.grower.ledger, NEW, ss.START_KIND) if r["part"] == "try"]
    assert len({json.dumps([r["step"], r["attempt"], r["block"]]) for r in starts[-3:]}) == 1


def _disturbed(brain, nights):
    """Until practice waits for a next night, `nights` disturbed ones on record."""
    return lambda: (
        brain._practice_disturbed is not None
        and len(ss._rows(brain.grower.ledger, NEW, ss.DROPS_KIND)) == nights
    )


def _next_night(brain, practice):
    """Tick until the brain has woken and sleeps again; practice, asked each tick, does nothing."""
    night, rows = brain._night_onset, len(ss._rows(brain.grower.ledger, NEW, ss.START_KIND))
    while brain._night_onset == night:
        practice.night(brain)
        assert len(ss._rows(brain.grower.ledger, NEW, ss.START_KIND)) == rows
        brain.tick()


def _same_attempts(brain, calls):
    """Every dropped attempt and the one after them had one step, number and lesson order."""
    starts = [r for r in ss._rows(brain.grower.ledger, NEW, ss.START_KIND) if r["part"] == "try"]
    made = starts[-calls - 1 :]
    return len({json.dumps([r["step"], r["attempt"], r["block"]]) for r in made}) == 1


def test_after_two_disturbed_nights_a_quiet_one_ends_as_an_undisturbed_run(
    brain, whole, monkeypatch
):
    calls = _drops(monkeypatch, brain, 2 * ss.DROPS)
    left = _plan(monkeypatch, [*KEPT, *["pass"] * 2 * ss.DROPS])
    with _Practice(brain, 50) as practice:
        for night in (1, 2):
            assert practice.go(_disturbed(brain, night)) and len(calls) == night * ss.DROPS
            with monkeypatch.context() as m:
                m.setattr(brain, "_night_practice", practice.night)
                assert "TRY_DROPPED" in brain.state()["night_practice"]["disturbed"]
            _next_night(brain, practice)
        practice.go()
    assert not left and _result(brain) == whole["kept"], _end(brain)
    assert _same_attempts(brain, len(calls)) and brain._practice_disturbed is None
    assert len(ss._rows(brain.grower.ledger, NEW, sh.START_KIND)) == 1


def test_the_third_disturbed_night_in_a_row_ends_the_run_by_name(brain, monkeypatch):
    calls = _drops(monkeypatch, brain, 99)
    _plan(monkeypatch, [*FOUR, *["pass"] * 99])
    with _Practice(brain, 50) as practice:
        for night in (1, 2):
            assert practice.go(_disturbed(brain, night))
            brain._night_onset = night
        practice.go()
    assert len(calls) == 3 * ss.DROPS and "TRY_DROPPED" in _end(brain)[1]
    assert not _heard_units(brain) and brain._practice_disturbed is None


def test_the_disturbed_nights_of_one_attempt_do_not_count_for_the_next(brain, monkeypatch):
    from snn_data_lake.growth.growth_loop import CanonicalGrowthAdapter as Adapter

    real = Adapter.trial_fault

    def fault(self):
        """The first two attempts with a set are dropped for two nights each."""
        starts = ss._rows(brain.grower.ledger, NEW, ss.START_KIND)
        made = [r["attempt"] for r in starts if r.get("step") == 1]
        if made and made[-1] <= 2 and made.count(made[-1]) <= 2 * ss.DROPS:
            return "concurrent", "a chat turn landed"
        return real(self)

    monkeypatch.setattr(Adapter, "trial_fault", fault)
    _plan(monkeypatch, [*FOUR, *["fail"] * 99])
    with _Practice(brain, 50) as practice:
        for night in (1, 2, 3, 4):
            assert practice.go(_disturbed(brain, night)), _end(brain)
            brain._night_onset = night
        practice.go(lambda: len(_tries(brain)) >= 2)
    assert [r["attempt"] for r in ss._rows(brain.grower.ledger, NEW, ss.DROPS_KIND)] == [1, 1, 2, 2]
    assert len(_tries(brain)) >= 2


def _live_until(brain, practice, done):
    """The brain ticks and asks for practice by itself, until `done()`."""
    brain._night_practice = practice.night
    while not done():
        brain.tick()
        assert brain._practice_fault is None, brain._practice_fault


@pytest.mark.parametrize("kill", [False, True])
def test_a_stop_after_a_disturbed_night_changes_nothing(brain, whole, monkeypatch, kill):
    with _Practice(brain, 50) as practice:
        with monkeypatch.context() as m:
            _drops(m, brain, 99)
            _plan(m, [*KEPT, *["pass"] * ss.DROPS])
            _live_until(brain, practice, _disturbed(brain, 1))
        onset = brain._night_onset
        if not kill:
            practice.night.stop()
        with _next(brain) as again, _Practice(again, 50) as more:
            calls = _drops(monkeypatch, again, 2 * ss.DROPS)
            _plan(monkeypatch, ["pass"] * (2 * ss.DROPS + 1))
            assert again._asleep and again._step == brain._step  # in that night, not before it
            # killed before the clock was saved, it would live this night again: it counts once
            again._night_onset = onset
            assert more.go(_disturbed(again, 2))
            assert "night 1 in a row" in again._practice_disturbed
            _live_until(again, more, _disturbed(again, 3))
            assert "night 2 in a row" in again._practice_disturbed
            _live_until(again, more, lambda: not more.night.running)
            assert _result(again) == whole["kept"], _end(again)
            assert _same_attempts(again, len(calls))
            assert sh.outcome(again, NEW)["restarts"] == ["stopped" if kill else "paused"]


def test_a_brain_restarted_asleep_practises_only_from_its_next_night_on(brain, monkeypatch):
    """So every row of a disturbed night has a night's name, also after a restart in one."""
    with _Practice(brain, 50) as practice:
        with monkeypatch.context() as m:
            _drops(m, brain, 99)
            _plan(m, [*KEPT, *["pass"] * ss.DROPS])
            _live_until(brain, practice, _disturbed(brain, 1))
        with _next(brain) as again, _Practice(again, 50) as more:
            _drops(monkeypatch, again, 99)
            _plan(monkeypatch, ["pass"] * 99)
            assert again._asleep and again._night_onset is None
            _live_until(again, more, lambda: again._night_onset is not None or more.night.running)
            assert again._night_onset > brain._step
            _live_until(again, more, _disturbed(again, 2))
            nights = [r["night"] for r in ss._rows(again.grower.ledger, NEW, ss.DROPS_KIND)]
            assert nights == [brain._night_onset, again._night_onset]


def test_a_stop_between_the_third_nights_row_and_the_end_still_ends_it(brain, monkeypatch):
    _plan(monkeypatch, [*FOUR, *["pass"] * 99])
    with monkeypatch.context() as m, _Practice(brain, 50) as practice:
        _drops(m, brain, 99)
        m.setattr(sh, "_ended", _stop)
        for night in (1, 2):
            assert practice.go(_disturbed(brain, night))
            brain._night_onset = night
        with pytest.raises(KeyboardInterrupt):
            practice.go()
    with _next(brain) as again, _Practice(again, 50) as more:
        more.go()
        assert "TRY_DROPPED" in _end(again)[1]
        assert len(ss._rows(again.grower.ledger, NEW, ss.DROPS_KIND)) == 3


def test_in_pieces_an_offer_that_does_not_fit_is_refused_before_anything_is_written(
    brain, monkeypatch
):
    """A list goes on to a second problem, and the one offer of this home no longer fits it:
    that must not end the problem for good."""
    monkeypatch.setattr(brain, "_g9_solved_sets", lambda but=None: {})
    rows = len(brain.grower.ledger.rows())
    with pytest.raises(pp.PosedRefused, match="SET_OFFER_DIFFERS"), _Practice(brain) as practice:
        practice.go()
    assert len(brain.grower.ledger.rows()) == rows and NEW not in brain.grower.ledger.problem_ids()
