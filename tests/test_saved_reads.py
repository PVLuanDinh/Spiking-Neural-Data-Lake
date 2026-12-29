"""The limited saved-answer check gives what the full one gives, for every planted change (G11).

Text: specs/022-unified-brain-arc/evidence/g11-cost/SAVED-CHECK-DESIGN-1228.md. Each case also says
whether the full check itself moves, so a case that changes nothing cannot pass for a catch.
Hand-placed units and throwaway homes only."""

import collections
import json
import random
from dataclasses import replace
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest
from test_g3_shared_home import ONE, SEED, TWO, Stop, _exams, _restarted, _run_all, _small
from test_g9_posed_actor import _bind
from test_g10_shared_admit import _carriers, _counts, _pop, _trial_admit, _value_and_ticket
from test_g10_shared_admit import _unit as _new_unit
from test_multi_problem_port_2b import _port_brain, _sources
from test_multi_problem_port_2di import _two
from test_night_practice import OLD, PASSES, _made, _result
from test_r2_replay_hydration import _private_brain

from snn_data_lake.growth import grown_code, growth_loop
from snn_data_lake.growth.grower import REFUSAL_KIND
from snn_data_lake.growth.growth_loop import LedgerError, held_items
from snn_data_lake.instruments import g11_cost as g
from snn_data_lake.instruments import growth_confirm, shared_home
from snn_data_lake.readout import posed_problem
from snn_data_lake.readout import saved_reads as sr
from snn_data_lake.readout.posed_problem import PosedActor, PosedRefused
from snn_data_lake.readout.taught_problems import PROBLEMS, growth_problem
from snn_data_lake.substrate import home

PID = "ii.xor"


@pytest.fixture(scope="module")
def placed():
    """(actor, its saved texts, their outputs): four units, all under the equal pulse."""
    with _private_brain() as (brain, _):
        _, _, actor = _bind(brain, n=4, feed=0.5)
        actor.population.equal_pulse = frozenset(u.unit_id for u in actor.units)
        (epoch,) = PROBLEMS[PID].teach_epochs(0, 1)
        texts = [[[t.text, t.role, None] for t in ep] for ep in epoch]
        yield actor, texts, actor.held_output(texts)


@pytest.fixture
def kept(placed):
    """`placed` with a check that has kept every read; the population is put back afterwards."""
    actor, texts, before = placed
    pop, port = actor.population, actor.population.learned
    held = (pop.units, [r[:] for r in pop.feed], dict(pop.scopes), pop.equal_pulse, port.factory)
    saved = sr.SavedReads(always=0, beside=0)
    assert saved.check({PID: actor}, {PID: texts}) == {PID: before}
    yield actor, texts, before, saved
    pop.units, pop.feed, pop.scopes, pop.equal_pulse, port.factory = held


def _unit(pop, k, **new):
    u = replace(pop.units[k], **new)
    pop.units = (*pop.units[:k], u, *pop.units[k + 1 :])
    record = dict(pop.learned.factory)
    born = dict(record["birth_rows"])
    seen = {n: list(v) if n == "w_in" else v for n, v in new.items() if n in born[u.unit_id]}
    born[u.unit_id] = {**born[u.unit_id], **seen}
    record["birth_rows"] = type(record["birth_rows"])(born.items())
    pop.learned.factory = record


def _feed(
    pop, k, change
):  # every second line: a drive that is the same on all lines changes nothing
    for row in pop.feed[::2]:
        row[k] = change(row[k])


def _swap(pop):
    a, b, *rest = pop.units
    pop.units = (b, a, *rest)
    for row in pop.feed:
        row[0], row[1] = row[1], row[0]


def _loud(pop):
    g.add_units(pop, 1, (PID,))
    k = len(pop.units) - 1
    _unit(pop, k, threshold=1e-6, w_in=(1.0,) * len(pop.units[0].w_in))
    _feed(pop, k, lambda v: -5.0)


CHANGES = {  # name: (what is changed, the full check moves)
    "a loud unit is added": (_loud, True),
    "a unit for another problem": (lambda p: g.add_units(p, 1, ("another",)), False),
    "a unit that never fires": (
        lambda p: (g.add_units(p, 1, None), _unit(p, len(p.units) - 1, threshold=1e9)),
        False,
    ),
    "a unit falls silent": (lambda p: _unit(p, 0, threshold=1e9), True),
    "a unit is switched off": (lambda p: _unit(p, 0, active=False), True),
    "a feed column, in place": (lambda p: _feed(p, 0, lambda v: v - 5.0), True),
    "a feed column is lost": (lambda p: _feed(p, 0, lambda v: 0.0), True),
    "a pulse is lost": (lambda p: setattr(p, "equal_pulse", p.equal_pulse - {0}), True),
    "a unit is no longer heard": (lambda p: p.scopes.update({0: ("another",)}), True),
}


@pytest.mark.parametrize("name", CHANGES)
def test_a_planted_change_gives_what_the_full_check_gives(kept, name):
    actor, texts, before, saved = kept
    change, moves = CHANGES[name]
    change(actor.population)
    full = actor.held_output(texts)
    assert (full != before) is moves
    assert saved.check({PID: actor}, {PID: texts}) == {PID: full}


def test_two_units_in_another_order_are_read_in_full(kept):
    actor, texts, _, saved = kept
    _swap(actor.population)
    assert saved.check({PID: actor}, {PID: texts}) == {PID: actor.held_output(texts)}
    assert saved.last["touched"] == len(texts)


@pytest.mark.parametrize("where", ["reader", "pool"])
def test_a_change_outside_the_units_is_read_in_full(kept, where):
    actor, texts, before, saved = kept
    if where == "pool":
        weights = actor.reader.reservoir_of().w_in
        old = weights.copy()
        weights *= 3
    else:
        neuron = actor.reader.learner.neurons[0]
        old, neuron.w = neuron.w, [np.nextafter(w, 9.0).item() for w in neuron.w]
    try:
        assert saved.check({PID: actor}, {PID: texts}) == {PID: actor.held_output(texts)}
        assert saved.last["touched"] == len(texts)
    finally:
        if where == "pool":
            weights[...] = old
        else:
            neuron.w = old


def test_nothing_moved_reads_one_item_and_a_unit_for_another_problem_too(kept, monkeypatch):
    actor, texts, before, saved = kept
    reads = []
    read = type(actor).held_output
    monkeypatch.setattr(type(actor), "held_output", lambda a, e: reads.append(len(e)) or read(a, e))
    saved.check({PID: actor}, {PID: texts})
    g.add_units(actor.population, 1, ("another",))
    saved.check({PID: actor}, {PID: texts})
    # after the birth that one is read twice: on the units it hears, and on all
    assert reads == [1, 1, 1] and saved.last["touched"] == 0


def test_a_new_attribute_counts_without_being_named(kept):
    actor, texts, _, saved = kept
    actor.population.something_new = 1
    try:
        saved.check({PID: actor}, {PID: texts})
        assert saved.last["touched"] == len(texts)
        actor.population.something_new = lambda: 1  # it cannot be seen into
        for _ in range(2):
            saved.check({PID: actor}, {PID: texts})
            assert saved.last["touched"] == len(texts)
    finally:
        del actor.population.something_new


def _with_default(x=1):
    return x


class _Deque(collections.deque):
    pass


class _Dict(dict):
    pass


class _Array(np.ndarray):
    pass


class _Random(random.Random):
    pass


class _Float(float):
    pass


class _Number(np.float64):
    pass


@pytest.mark.parametrize(
    "thing",
    [
        _Deque([1]),
        ValueError("a"),
        _Dict(),
        np.zeros(2).view(_Array),
        _Random(0),
        _Float(1.0),
        _Number(1.0),
        lambda: 1,
        _with_default,
    ],
    ids=[
        "deque",
        "error",
        "dict",
        "array",
        "random",
        "float",
        "numpy number",
        "lambda",
        "function with a default",
    ],
)
def test_what_could_hide_a_value_is_refused_not_marked(thing):
    """F, 2026-12-28: a subclass with an attribute of its own had the mark of one without it."""
    with pytest.raises(TypeError, match="cannot see into|of its own"):
        sr.content(thing)


class _Slot:
    __slots__ = ("__x", "unset")

    def __init__(self, x):
        self.__x = x


class SparseRows:  # named like one that NOT_IN_MARK names
    def __init__(self, n):
        self.n = n


@pytest.mark.parametrize("make", [_Slot, SparseRows])
def test_two_values_never_have_one_mark(make):
    """E, 2026-12-28: a private slot and a class that only shares a name were left out unseen."""
    assert sr.content(make(1)) == sr.content(make(1)) != sr.content(make(2))


def test_a_read_that_hears_the_return_port_is_never_kept(kept, monkeypatch):
    """The return weights are in no mark. If a held read ever hears them, all is read (A)."""
    actor, texts, _, saved = kept
    reads, read = [], type(actor).held_output

    def warm(a, episodes):
        reads.append(len(episodes))
        out = read(a, episodes)
        a.last_held_afferents = "arrivals"
        return out

    monkeypatch.setattr(type(actor), "held_output", warm)
    for _ in range(2):
        reads.clear()
        saved.check({PID: actor}, {PID: texts})
        assert reads[-1] == len(texts)


def _left_out(actor):
    """(object, name) of all the mark leaves out for good, without what it marks apart."""
    apart = {"population", "reader", "port", "factory", "_learned"}
    apart |= {"units", "_units", "feed", "scopes", "equal_pulse"}
    for thing in (actor, actor.reader, actor.port, actor.population):
        kind = type(thing)
        for name in sorted(sr.NOT_IN_MARK[f"{kind.__module__}.{kind.__qualname__}"] - apart):
            if name in vars(thing):
                yield vars(thing), name
    for name in sr.PER_UNIT:
        if name in actor.port.factory:
            yield actor.port.factory, name


def test_what_only_teaching_reads_moves_no_answer(kept, monkeypatch):
    actor, texts, before, _ = kept
    bound = dict(actor.factory.get("engine_binding") or {})
    for name in sr.TEACH_ONLY:
        monkeypatch.setitem(actor.factory, "engine_binding", {**bound, name: "another"})
        assert actor.held_output(texts) == before, name


#: left-out names that a read does use, so that every planted value is refused aloud. Safe because:
#: `drive`: a read first puts a pool fork of its own there; `reservoir_of`: gives the pool, and that
#: is marked; `targets`, `birth_rows`: every read checks them whole, so the one at every check does
REFUSED = {"drive", "reservoir_of", "targets", "birth_rows"}


def test_what_the_mark_leaves_out_moves_no_answer(kept):
    """If a read ever starts to use one of these names, this fails and the name has to go (A)."""
    actor, texts, before, _ = kept
    tried, answered = set(), set()
    for held, name in _left_out(actor):
        was = held[name]
        for other in (None, not was, 7, frozenset({99})):
            held[name] = other
            try:
                now = actor.held_output(texts)
            except Exception:
                continue
            finally:
                held[name] = was
            assert now == before, name
            answered.add(name)
        tried.add(name)
    assert {"frozen_by", "_out_band", "probe", "birth_rows"} <= tried
    assert tried - answered == REFUSED


def test_a_kept_answer_that_is_not_what_a_read_gives_is_loud(kept):
    actor, texts, _, saved = kept
    saved.always = len(texts)
    saved.kept[PID]["items"] = dict.fromkeys(saved.kept[PID]["items"], ["wrong", []])
    with pytest.raises(RuntimeError, match="SAVED_READS_MISSED"):
        saved.check({PID: actor}, {PID: texts})
    assert saved.kept == {}  # the next check is the full one


def test_a_caller_that_changes_what_it_got_does_not_change_what_is_kept(kept):
    actor, texts, before, saved = kept
    saved.check({PID: actor}, {PID: texts})[PID][-1][1].clear()
    assert saved.check({PID: actor}, {PID: texts}) == {PID: before}


def test_a_texts_list_that_changes_is_read(kept):
    actor, texts, _, saved = kept
    more = [*texts[1:], [["one more text", texts[0][0][1], None]]]
    assert saved.check({PID: actor}, {PID: more}) == {PID: actor.held_output(more)}
    assert saved.last["touched"] == 1


def test_the_cost_is_measured_on_the_same_answers(kept):
    actor, texts, _, _ = kept
    (row,) = g.saved_cost({PID: actor}, {PID: texts[:2]}, (3,), reps=1)
    assert (row["problems"], row["items"], row["read_again"]) == (3, 6, 0)
    assert g.saved_findings([row]) == []


def test_the_first_checks_after_a_change_of_units_read_everything(placed):
    """Side by side (B): only a check that came after a real change of units counts."""
    actor, texts, before = placed
    pop, port = actor.population, actor.population.learned
    held = (pop.units, [r[:] for r in pop.feed], dict(pop.scopes), pop.equal_pulse, port.factory)
    saved = sr.SavedReads(beside=2)
    try:
        left = []
        for births in (0, 0, 1, 0, 1, 0):
            if births:
                g.add_units(pop, 1, ("another",))
            assert saved.check({PID: actor}, {PID: texts}) == {PID: before}
            left.append((saved.beside, saved.last["read"]))
        n = len(texts)
        saved.beside, pop.units = (
            1,
            pop.units[::-1],
        )  # reordered: nothing compared, not counted
        assert saved.check({PID: actor}, {PID: texts}) and saved.last["why"][PID] == "all units"
        assert saved.beside == 1
        saved.beside = 0
        assert left[:5] == [(2, n), (2, n), (1, n), (1, n), (0, n)]
        saved.always = 0
        saved.check({PID: actor}, {PID: texts})
        assert saved.last["read"] == 1
    finally:
        pop.units, pop.feed, pop.scopes, pop.equal_pulse, port.factory = held


def test_a_full_check_names_every_answer_that_moved_unseen(kept):
    actor, texts, _, saved = kept
    keys = list(saved.kept[PID]["items"])
    saved.kept[PID]["items"] = {**saved.kept[PID]["items"], keys[1]: ["x", []], keys[3]: ["x", []]}
    with pytest.raises(sr.SavedReadsMissed) as missed:
        saved.check({PID: actor}, {PID: texts}, full=True)
    assert missed.value.items == {PID: [1, 3]}


def test_red_a_check_that_reads_everything_after_each_birth_is_flagged(kept, monkeypatch):
    actor, texts, _, _ = kept
    monkeypatch.setattr(sr, "_fork_content", lambda pool: object())  # the pool never looks the same
    (row,) = g.saved_cost({PID: actor}, {PID: texts[:2]}, (1,), reps=1)
    assert [f[0] for f in g.saved_findings([row])] == ["SAVED_READ_AGAIN"]


# ---- built in: a batch that the judge itself refuses, with both checks -------------------------


def _answers_right(monkeypatch, brain):
    """PLANTED: the labels of ii.xor's held texts are what its actor answers now, so every
    item is right (the fixture knows none after one lesson). The reads, the judge and the
    refusal are real."""
    xor = PROBLEMS[PID]
    real = type(xor).teach_epochs
    (epoch,) = xor.teach_epochs(0, 1)
    items = brain._g9_actors[PID].held_output(
        [[[t.text, t.role, None] for t in ep] for ep in epoch]
    )
    right = [
        (*ep[:-1], SimpleNamespace(text=ep[-1].text, role=ep[-1].role, label=answer))
        for ep, (answer, _) in zip(epoch, items, strict=True)
    ]

    monkeypatch.setattr(
        type(xor),
        "teach_epochs",
        lambda p, seed, n: [right] if p is xor and n == 1 else real(p, seed, n),
    )


def _refused(limited):
    """(what the door says, every carrier, the lake's rows, the counts) after one loud unit."""
    with _port_brain() as (brain, _), pytest.MonkeyPatch.context() as m:
        _two(brain)
        _answers_right(m, brain)
        if limited:
            brain.saved_reads_on()
            brain._g9_saved.beside = brain._g9_saved.always = 0
        # PLANTED: the silence test before the judge is off, or it refuses a loud unit first
        m.setattr(posed_problem, "held_silence", lambda *a, **k: ({}, [], {}))
        value, ticket = _value_and_ticket(brain, "ii.twin", _new_unit(12, loud=True))
        value["w_feed"] = [[*row[:-1], 30.0 * (k % 2)] for k, row in enumerate(value["w_feed"])]
        before = _pop(brain), _carriers(brain), len(_sources())
        with pytest.raises(PosedRefused, match="shared admit: held items lost") as said:
            brain._g9_apply_source(value, ticket=ticket)
        assert (_pop(brain), _carriers(brain), len(_sources())) == before and not ticket.consumed
        return str(said.value), before, _counts(brain)


def test_the_judge_refuses_a_harmful_batch_the_same_with_both_checks():
    full, limited = _refused(False), _refused(True)
    assert full == limited and PID in full[0]


@pytest.mark.parametrize("limited", [False, True])
def test_a_solved_actor_that_moved_between_two_admits_is_refused_with_both_checks(
    monkeypatch, limited
):
    """C 2026-12-28: read afresh, the move stood on both sides and the second admit went through."""
    with _port_brain() as (brain, _):
        _two(brain)
        _answers_right(monkeypatch, brain)
        if limited:
            brain.saved_reads_on()
        brain._g9_trial_open("ii.twin", admissions=2)
        _trial_admit(monkeypatch, brain, 12)
        for neuron in brain._g9_trial["actors"][PID].reader.learner.neurons:  # PLANTED
            neuron.w = [w + 1e-9 for w in neuron.w]  # the drives move and no answer does
        with pytest.raises(PosedRefused, match="shared admit: held_out moved"):
            _trial_admit(monkeypatch, brain, 13)


def test_a_missed_change_closes_the_learning_and_writes_no_row():
    with _port_brain() as (brain, _):
        _two(brain)
        brain.saved_reads_on()
        first = brain._g9_saved_outputs(brain._g9_actors, [PID])
        kept = brain._g9_saved.kept[PID]
        kept["items"] = dict.fromkeys(kept["items"], ["wrong", []])
        rows = len(_sources())
        with pytest.raises(sr.SavedReadsMissed):
            brain._g9_saved_outputs(brain._g9_actors, [PID])
        assert brain._r2_fault["phase"] == "g9_saved_reads" and len(_sources()) == rows
        assert brain._g9_saved is None  # full reads from here
        assert json.loads(brain._g9_saved_report().read_text()) == {
            PID: list(range(len(first[PID][0])))
        }
        with pytest.raises(PosedRefused, match="SAVED_READS_HOLD"):  # until A and B have seen it
            brain.saved_reads_on()


def test_two_problems_grow_into_the_same_brain_with_and_without_it(monkeypatch):
    """Two whole growths by `shared_home.teach`: all exams, rows, units and weights equal."""
    _small(monkeypatch)
    runs, reads, teach, check = [], [], shared_home.teach, sr.SavedReads.check
    monkeypatch.setattr(
        sr.SavedReads,
        "check",
        lambda s, *a, **k: (reads.append(k.get("full", False)), check(s, *a, **k))[1],
    )
    for saved in (False, True):
        with monkeypatch.context() as m:
            m.setattr(shared_home, "teach", lambda *a, s=saved, **k: teach(*a, saved=s, **k))
            runs.append(_run_all(m, {ONE: 9, TWO: 9}))
        assert saved or not reads  # off by default
    assert runs[0] == runs[1]
    assert True in reads and "commit" in reads  # the solve, and the commits before it
    assert False in reads  # the limited ones between


def test_a_miss_inside_the_commit_is_a_crash_and_refuses_no_problem(monkeypatch):
    """D 2026-12-28: caught there as a failed commit, it ended the problem for good."""
    _small(monkeypatch)
    with home.throwaway_home():
        brain = growth_confirm.make(9900)
        shared_home.mark(brain.grower.ledger)
        _exams(monkeypatch, {ONE: 9, TWO: 9})
        shared_home.teach(brain, ONE, 9900, saved=True)
        with pytest.raises(LedgerError, match="SHARED_SAVED"):  # the start row says what is true
            shared_home.teach(brain, TWO, 9900)
        with monkeypatch.context() as m, pytest.raises(sr.SavedReadsMissed):
            check = sr.SavedReads.check

            def missed(self, *a, **k):
                if brain._g9_bracket is not None:
                    raise sr.SavedReadsMissed({ONE: [0]})
                return check(self, *a, **k)

            m.setattr(sr.SavedReads, "check", missed)
            shared_home.teach(brain, TWO, 9900, saved=True)
        kinds = {r.get("kind") for r in brain.grower.ledger.events()}
        assert REFUSAL_KIND not in kinds and brain._r2_fault["phase"] == "g9_saved_reads"
        brain = _restarted(brain)
        try:
            assert shared_home.teach(brain, TWO, 9900).state == "SOLVED"  # with full reads
            assert shared_home.outcome(brain, TWO)["restarts"] == ["crash"]
        finally:
            brain.close()


def test_a_corrected_answer_counts_as_right_in_both_checks(monkeypatch):
    """C 2026-12-28: asked for the first lesson's label, it took a correction for a loss."""
    _small(monkeypatch)
    with home.throwaway_home():
        brain = growth_confirm.make(9900)
        try:
            shared_home.mark(brain.grower.ledger)
            _exams(monkeypatch, {ONE: 9})
            assert shared_home.teach(brain, ONE, 9900, saved=True).state == "SOLVED"
            brain.saved_reads_settle(whole=True)  # a row with ONE's own answers
            assert brain._g9_saved_rows()
            for turns in brain._g9_actors[ONE].saved_episodes():
                actor = brain._g9_actors[ONE]
                new = next(x for x in actor.reader.labels if x != actor.read_held(turns))
                when = {"teacher": "test:luan", "time": "2026-12-28T06:00:00Z"}
                if brain.correct_posed(ONE, turns, new, **when)["op"] == "correct":
                    break
            else:
                pytest.fail("no text could be corrected")
            full = held_items(brain, growth_problem(ONE), 9900)
            assert brain._g9_saved_outputs(brain._g9_actors, [ONE])[ONE][1] == full
            assert True in full
            # and after a restart it is no answer that moved unseen since the last row (2026-12-29)
            row = brain._g9_saved_rows()[-1]
            assert row["held"][ONE] != brain.held_output_record(ONE)["digest"]
            assert row["corrected"] == {}
            brain = _restarted(brain)
            brain.saved_reads_on()
            brain.saved_reads_settle(start={"source": "one", "core": None})
            assert set(brain._g9_saved_rows()[-1]["corrected"]) == {ONE}
        finally:
            brain.close()


# ---- the part that looks only at what was added ------------------------------------------------


def _staged(pop):
    """The population as every admission stages it: new objects that hold the same."""
    return type(pop).from_state(pop.state())


def test_only_a_unit_that_is_new_or_moved_is_copied(kept):
    actor, *_ = kept
    pop, last = actor.population, {}
    first = sr._Units(pop, last)
    other = _staged(pop)
    again = sr._Units(other, last)
    assert all(a is b for a, b in zip(first.held, again.held, strict=True))
    assert again.moved_from(first) == ([], [])
    other.feed[7][2] += 1.0  # in place
    other.units = (*other.units, replace(other.units[0], unit_id=99))
    other.feed = [[*row, row[0]] for row in other.feed]
    now = sr._Units(other, last)
    assert now.moved_from(first) == ([2, 4], [2])
    assert [a is b for a, b in zip(first.held, now.held, strict=False)] == [True, True, False, True]
    assert sr._Units(pop, last).moved_from(first) == ([], [])  # back: equal, if not the same


@pytest.mark.parametrize("name", CHANGES)
def test_a_read_on_the_units_a_problem_hears_is_the_read_on_all(kept, name):
    actor, texts, *_ = kept
    CHANGES[name][0](actor.population)
    g.add_units(actor.population, 5, ("another",))
    whole, before = actor.held_output(texts), sr.content(actor.reader)
    own = sr.on_own_units(actor)
    assert {u.unit_id for u in own.units} == {
        u.unit_id for u in actor.units if PID in (actor.population.scopes.get(u.unit_id) or (PID,))
    }
    assert own.held_output(texts) == whole
    assert sr.content(actor.reader) == before and actor.held_output(texts) == whole


def test_a_full_check_reads_every_text_on_its_own_units_and_a_few_on_all(kept, monkeypatch):
    actor, texts, before, saved = kept
    g.add_units(actor.population, 5, ("another",))
    reads, read = [], type(actor).held_output

    def count(a, episodes):
        reads.append((len(a.units), len(episodes)))
        return read(a, episodes)

    monkeypatch.setattr(type(actor), "held_output", count)
    assert saved.check({PID: actor}, {PID: texts}, full=True) == {PID: before}
    assert sum(n for units, n in reads if units == 4) == len(texts)
    assert sum(n for units, n in reads if units == 9) == 2  # rule (e)'s and the alarm's


def test_a_unit_that_is_heard_and_left_out_is_loud(kept, monkeypatch):
    """PLANTED: the copy leaves a heard unit out. The reads on all units find it."""
    actor, texts, _, saved = kept
    real = sr.on_own_units

    def deaf(a):
        own = real(a)
        for row in own.population.feed:
            row[0] = 0.0
        return own

    monkeypatch.setattr(sr, "on_own_units", deaf)
    saved.always = len(texts)
    with pytest.raises(sr.SavedReadsMissed):
        saved.check({PID: actor}, {PID: texts}, full=True)


def test_a_check_with_stops_keeps_nothing_when_something_moved_in_one(kept):
    actor, texts, before, saved = kept
    stops = []
    out = saved.check({PID: actor}, {PID: texts}, full=True, rest=lambda: stops.append(1))
    assert out == {PID: before} and len(stops) == len(texts)
    was = dict(saved.kept)

    def move():
        if len(stops) == len(texts) + 2:
            _feed(actor.population, 0, lambda v: v - 5.0)
        stops.append(1)

    assert saved.check({PID: actor}, {PID: texts}, full=True, rest=move) is None
    assert saved.kept == was and not saved.passed
    assert saved.check({PID: actor}, {PID: texts}) == {PID: actor.held_output(texts)}


def _only_on(actor, texts, k):
    """A new unit for another problem that fires on text `k` and no other."""
    pop, tau = actor.population, actor.reader.learner.tau
    ranks = [sr._ranks((json.dumps(t),))[0][0] for t in texts]
    g.add_units(pop, 1, ("another",))
    at = len(pop.units) - 1
    psp = [[grown_code._psp(pop.units[at].window - r, tau) for r in row] for row in ranks]
    weight = float(np.linalg.norm(psp[k]))
    _unit(pop, at, w_in=tuple(x / weight for x in psp[k]), threshold=1e-6)  # its own text's trace
    steps = range(1, pop.units[at].window + 1)
    top = [max(grown_code._drive(pop.units[at], list(r), tau, t) for t in steps) for r in ranks]
    others = max(x for j, x in enumerate(top) if j != k)
    assert others < top[k]
    _unit(pop, at, threshold=(others + top[k]) / 2)
    _feed(pop, at, lambda v: -5.0)
    return pop.units[at].unit_id


def test_a_unit_that_leaks_out_of_its_scope_on_one_text_is_found_by_the_next_full_read(
    kept, monkeypatch
):
    """B 2026-12-28. PLANTED: the scope lets one unit through to a problem that must not hear it."""
    actor, texts, _, saved = kept
    k = len(texts) - 1
    _only_on(actor, texts, k)
    at, real = len(actor.units) - 1, posed_problem.scoped_feed
    saved.check({PID: actor}, {PID: texts}, full=True)
    assert k in saved.last["whole"][PID]  # no leak yet, and it was asked there
    saved.base.clear()  # as if it had come after the last full read

    def leaky(feed, scopes, pid):
        out = real(feed, scopes, pid)
        if at < len(actor.units) and len(scopes) and ("another",) in scopes:
            j = list(scopes).index(("another",))
            out = [[*row[:j], was[j], *row[j + 1 :]] for row, was in zip(out, feed, strict=True)]
        return out

    monkeypatch.setattr(posed_problem, "scoped_feed", leaky)
    with pytest.raises(sr.SavedReadsMissed) as missed:
        saved.check({PID: actor}, {PID: texts}, full=True)
    assert missed.value.items == {PID: [k]}


def test_a_whole_read_takes_every_text_on_all_units(kept):
    actor, texts, before, saved = kept
    g.add_units(actor.population, 5, ("another",))
    assert saved.check({PID: actor}, {PID: texts}, full="whole") == {PID: before}
    assert saved.last["whole"] == {PID: list(range(len(texts)))}
    assert saved.last["full"] == "whole"


def test_the_whole_last_read_goes_without_the_word_index(kept, monkeypatch):
    actor, texts, before, saved = kept
    g.add_units(actor.population, 5, ("another",))
    monkeypatch.setattr(grown_code, "WORD_INDEX", True)
    asked, real = [], grown_code._within_reach
    monkeypatch.setattr(grown_code, "_within_reach", lambda *a: asked.append(1) or real(*a))
    monkeypatch.setattr(grown_code, "_QUIET", [])
    assert saved.check({PID: actor}, {PID: texts}, full="whole") == {PID: before}
    assert not asked and grown_code.WORD_INDEX is True
    assert saved.check({PID: actor}, {PID: texts}, full=True) == {PID: before}
    assert asked


def test_two_problems_grow_into_the_same_brain_with_and_without_the_word_index(monkeypatch):
    """Row G11: whole growths by `shared_home.teach`: all exams, rows, units and weights equal."""
    _small(monkeypatch)
    monkeypatch.setattr(grown_code, "WORD_INDEX", False)  # put back at the end
    runs, asked, teach, real = [], [], shared_home.teach, grown_code._within_reach
    monkeypatch.setattr(grown_code, "_within_reach", lambda *a: asked.append(1) or real(*a))
    for words in (False, True):
        with monkeypatch.context() as m:
            m.setattr(shared_home, "teach", lambda *a, w=words, **k: teach(*a, words=w, **k))
            runs.append(_run_all(m, {ONE: 9, TWO: 9}))
        assert bool(asked) == words  # off by default
    assert runs[0] == runs[1]


def test_a_round_that_is_thrown_away_is_counted_and_its_texts_are_asked_again(kept):
    """A 2026-12-28."""
    actor, texts, _, saved = kept
    turn = saved.turn
    move = lambda: _feed(actor.population, 0, lambda v: v - 0.5)  # noqa: E731
    assert saved.check({PID: actor}, {PID: texts}, full=True, rest=move) is None
    assert (saved.turn, saved.again) == (turn, 1)


def test_the_last_read_of_a_run_can_be_whole_and_its_row_says_so():
    """B 2026-12-28: what a counted run says about kept answers rests on this read."""
    with _port_brain() as (brain, _):
        _two(brain)
        brain.saved_reads_on()
        brain._g9_saved.again = 2
        brain._g9_actors[PID].reader.solved = brain._g9_actors[PID].reader.line_stamp()
        brain.saved_reads_settle(whole=True)
        row = brain._g9_saved_rows()[-1]
        assert (row["whole"], row["again"], brain._g9_saved.again) == (True, 2, 0)
        n = len(brain._g9_saved.kept[PID]["items"])
        assert brain._g9_saved.last["whole"] == {PID: list(range(n))}


def test_a_whole_last_read_with_the_check_off_is_refused_by_name():
    """E and F 2026-12-28: a driver that forgot the switch would believe that it was done."""
    with _port_brain() as (brain, _):
        with pytest.raises(PosedRefused, match="SAVED_READS_OFF"):
            brain.saved_reads_settle(whole=True)
        assert brain.saved_reads_settle() is None


def test_a_report_keeps_the_texts_that_only_the_two_ways_of_reading_differ_on(kept, monkeypatch):
    """E 2026-12-28: 0 and 2 differ between the two ways, 1 from what was kept."""
    actor, texts, _, saved = kept
    saved.kept[PID]["items"][json.dumps(texts[1])] = ["wrong", []]
    real = sr._read
    monkeypatch.setattr(sr, "_read", lambda *a: (real(*a)[0], {0, 2}, True))
    with pytest.raises(sr.SavedReadsMissed) as missed:
        saved.check({PID: actor}, {PID: texts}, full=True)
    assert missed.value.items == {PID: [0, 1, 2]}


def test_with_the_check_off_no_held_problem_is_looked_at():
    """E 2026-12-28: the way it was before."""
    owner = SimpleNamespace(_g9_saved=None)
    adapter = SimpleNamespace(_require_engine=lambda: ({"owner": owner}, None))
    many = growth_loop.CanonicalGrowthAdapter.held_items_many
    assert many(adapter, [(ONE, 1)], False) == {}


def test_what_cannot_be_marked_is_not_read_with_stops_only_to_be_thrown_away(kept):
    """F 2026-12-28: no mark can say that nothing moved."""
    actor, texts, before, saved = kept
    actor.population.something_new = lambda: 1
    stops = []
    try:
        assert saved.check({PID: actor}, {PID: texts}, rest=lambda: stops.append(1)) is None
        assert not stops
        assert saved.check({PID: actor}, {PID: texts}) == {PID: before}
    finally:
        del actor.population.something_new


def test_reads_on_own_units_leave_the_brain_its_kept_latencies(kept):
    """F 2026-12-28: only the last two populations' are kept: the next lesson needs the brain's."""
    actor, texts, *_ = kept
    g.add_units(actor.population, 5, ("another",))
    actor.held_output(texts)
    was = list(grown_code._QUIET), list(grown_code._CHECKED)
    got, differ, cold = sr._read(actor, texts, list(range(len(texts))), [], None)
    assert len(got) == len(texts) and not differ and cold
    now = list(grown_code._QUIET), list(grown_code._CHECKED)
    assert [[id(x) for x in memo] for memo in now] == [[id(x) for x in memo] for memo in was]


def test_what_moves_at_every_stop_is_read_without_a_stop_in_the_end(monkeypatch):
    with _port_brain() as (brain, _):
        _two(brain)
        brain.saved_reads_on()
        stops = []

        def rest(long=False):
            stops.append(1)
            neuron = brain._g9_actors[PID].reader.learner.neurons[0]
            neuron.w = [w + 1e-9 for w in neuron.w]

        brain._practice_rest = rest
        out = brain._g9_saved_outputs(None, [PID], full=True)
        brain._practice_rest = None
        (epoch,) = PROBLEMS[PID].teach_epochs(brain._g9_actors[PID].factory["seed"], 1)
        texts = [[[t.text, t.role, None] for t in ep] for ep in epoch]
        assert out[PID][0] == brain._g9_actors[PID].held_output(texts)
        assert len(stops) == 2 * len(texts)


def test_practice_in_pieces_ends_the_same_with_the_limited_check(monkeypatch):
    """Two problems taught at night, seven lessons a tick; every check stops after each text."""
    _small(monkeypatch)
    _exams(monkeypatch, PASSES)
    ends = []
    for saved in (False, True):
        with home.throwaway_home():
            night = shared_home.night_practice([ONE, TWO], SEED, piece=7, saved=saved, **OLD)
            brain = _made(night)
            inside, real = [], sr.SavedReads.check

            def check(self, *a, _real=real, _inside=inside, **k):
                _inside.append(k.get("rest") is not None)
                return _real(self, *a, **k)

            try:
                with monkeypatch.context() as m:
                    m.setattr(sr.SavedReads, "check", check)
                    for _ in range(6000):
                        ledger = brain.grower.ledger
                        done = [p for p in (ONE, TWO) if p in ledger.problem_ids()]
                        done = [p for p in done if ledger.ledger(p).state == "SOLVED"]
                        if len(done) == 2 and not night.running:
                            break
                        brain.tick()
                        assert brain._practice_fault is None
                assert len(done) == 2 and bool(inside) is saved and all(inside)
                ends.append([_result(brain, p) for p in (ONE, TWO)])
            finally:
                brain.close()
    assert ends[0] == ends[1]


def test_beside_a_group_the_plain_problems_stay_limited(monkeypatch):
    """A problem made of others has a check of its own; the rest stays limited beside it."""
    last = SimpleNamespace(last={"full": "asked"})
    owner = SimpleNamespace(_g9_saved=last, _g9_actors={}, _practice_rest=None)
    for pid, more in ((ONE, {}), (TWO, {}), ("group", {"composite": {}})):
        owner._g9_actors[pid] = SimpleNamespace(factory={"seed": 1, **more})
    asked = []
    owner._g9_saved_outputs = lambda actors, pids, full: (
        asked.append((pids, full)) or {p: ([], (True,)) for p in pids}
    )
    owner._g9_group_outputs = lambda actors, pids, full, own: asked.append((pids, full, own)) or {}
    adapter = SimpleNamespace(
        _require_engine=lambda: ({"owner": owner}, None), _registry=lambda o: {}
    )
    many = growth_loop.CanonicalGrowthAdapter.held_items_many
    held = [(ONE, 1), ("group", 1), (TWO, 1)]
    assert many(adapter, held, True) == {ONE: (True,), TWO: (True,)}
    assert asked == [([ONE, TWO], True), (["group"], True, True)]


def test_the_live_home_refuses_the_limited_check(monkeypatch):
    with _port_brain() as (brain, _):
        monkeypatch.setattr(brain, "_g9_on_live_home", lambda: True)
        with pytest.raises(PosedRefused, match="SAVED_READS: never on the live home"):
            brain.saved_reads_on()
        assert brain._g9_saved is None


def test_a_problem_with_a_changed_path_is_always_read_in_full(placed):
    """D 2026-12-28: the pool removed, each line is one unit's firing, also out of scope."""
    actor, texts, _ = placed
    pop, port, bound = actor.population, actor.population.learned, actor.factory
    held = (pop.units, [r[:] for r in pop.feed], dict(pop.scopes), pop.equal_pulse, port.factory)
    saved = sr.SavedReads(beside=0)
    try:
        actor.factory = {**bound, "path": {"hook": "reservoir", "change": "removed"}}
        before = actor.held_output(texts)
        assert saved.check({PID: actor}, {PID: texts}) == {PID: before}
        g.add_units(pop, 1, ("another",))
        pop.units = (*pop.units[:-1], replace(pop.units[-1], threshold=1e-6))
        born = dict(port.factory["birth_rows"])
        born[pop.units[-1].unit_id] = {**born[pop.units[-1].unit_id], "threshold": 1e-6}
        port.factory = {**port.factory, "birth_rows": [list(b) for b in born.items()]}
        after = actor.held_output(texts)
        assert after != before
        assert saved.check({PID: actor}, {PID: texts}) == {PID: after}
        assert saved.last["read"] == len(texts)
    finally:
        actor.factory = bound
        pop.units, pop.feed, pop.scopes, pop.equal_pulse, port.factory = held


def test_a_commit_is_read_in_full_when_anything_but_a_lesson_happened(placed):
    """A and B 2026-12-28: since the last full read that was committed."""
    actor, texts, _ = placed
    pop, port = actor.population, actor.population.learned
    held = (pop.units, [r[:] for r in pop.feed], dict(pop.scopes), pop.equal_pulse, port.factory)
    saved, weight = sr.SavedReads(always=1, beside=0), port.weights[0]

    def commit():
        saved.check({PID: actor}, {PID: texts}, full="commit")
        return saved.last["full"], saved.last["read"], saved.committed({PID: actor})

    try:
        assert commit() == ("nothing kept", len(texts), True)
        assert commit() == ("", 1, False)  # lessons only
        port.weights[0] = float(np.nextafter(weight, np.inf))
        assert commit() == ("the return port", len(texts), True)
        assert commit() == ("", 1, False)
        g.add_units(pop, 1, ("another",))  # a batch that comes and is refused
        saved.check({PID: actor}, {PID: texts})
        pop.units, pop.feed, pop.scopes, pop.equal_pulse, port.factory = held
        saved.check({PID: actor}, {PID: texts})
        saved.check({PID: actor}, {PID: texts}, full="commit")  # its commit fails
        assert saved.last["full"] == "1 units"
        assert commit() == ("1 units", len(texts), True)
        assert commit() == ("", 1, False)
    finally:
        port.weights[0] = weight
        pop.units, pop.feed, pop.scopes, pop.equal_pulse, port.factory = held


@pytest.mark.parametrize("compared, saved", [(True, True), (True, False), (False, True)])
def test_an_answer_that_moved_before_a_stop_is_found_at_the_next_start(
    monkeypatch, compared, saved
):
    """B 2026-12-28. PLANTED: the stop, right after a commit that was not read in full, and a
    new process that reads one old problem otherwise. Without the row that is the new `before`.
    C: also when the next start turns the check off."""
    _small(monkeypatch)
    with home.throwaway_home():
        brain = growth_confirm.make(9900)
        shared_home.mark(brain.grower.ledger)
        _exams(monkeypatch, {ONE: 9, TWO: 10**6})
        shared_home.teach(brain, ONE, 9900, saved=True)
        brain._g9_saved.beside = 0
        full, committed = [], type(brain).saved_reads_committed

        def stop(self):
            full.append(self._g9_saved.passed)
            committed(self)
            if len(full) == 2:
                raise Stop

        with monkeypatch.context() as m, pytest.raises(Stop):
            m.setattr(type(brain), "saved_reads_committed", stop)
            shared_home.teach(brain, TWO, 9900, saved=True)
        assert full == [True, False]  # the second commit held lessons only
        brain = _restarted(brain)
        try:
            read = PosedActor.held_output

            def moved(self, episodes, *a):
                out = read(self, episodes, *a)
                return [["wrong", d] for _, d in out] if self.factory["problem_id"] == ONE else out

            monkeypatch.setattr(PosedActor, "held_output", moved)
            if compared:
                with pytest.raises(sr.SavedReadsMissed):
                    shared_home.teach(brain, TWO, 9900, saved=saved)
                assert ONE in json.loads(brain._g9_saved_report().read_text())
            else:
                brain.saved_reads_on()
                rows = brain.grower.ledger.events
                kept = [r for r in rows() if r.get("kind") != "saved_full_read"]
                monkeypatch.setattr(brain.grower.ledger, "events", lambda: kept)
                brain.saved_reads_settle()  # lets it through
        finally:
            brain.close()


def test_side_by_side_goes_on_over_a_restart(monkeypatch):
    """A and B 2026-12-28 10:04Z: the last row carries what is left, for the same code only."""
    _small(monkeypatch)
    monkeypatch.setattr(sr.SavedReads.__init__, "__defaults__", (1, 6))
    check, seen = sr.SavedReads.check, []

    def noted(self, *a, **k):
        out = check(self, *a, **k)
        seen.append((self.last["full"], self.last["read"], self.beside))
        return out

    monkeypatch.setattr(sr.SavedReads, "check", noted)
    with home.throwaway_home():
        brain = growth_confirm.make(9900)
        shared_home.mark(brain.grower.ledger)
        _exams(monkeypatch, {ONE: 9, TWO: 27})
        shared_home.teach(brain, ONE, 9900, saved=True)
        committed = type(brain).saved_reads_committed

        def stop(self):  # the stop between two rows: the first counts are not in one yet
            if self._g9_saved.beside == 4:
                raise Stop
            committed(self)
            if self._g9_saved.beside == 3:
                raise Stop

        with monkeypatch.context() as m, pytest.raises(Stop):
            m.setattr(type(brain), "saved_reads_committed", stop)
            shared_home.teach(brain, TWO, 9900, saved=True)
        assert brain._g9_saved_rows()[-1]["beside"] == 3
        brain = _restarted(brain)
        seen.clear()
        shared_home.teach(brain, TWO, 9900, saved=True)
        first = next(k for k, (_, _, left) in enumerate(seen) if left == 0)
        assert seen[0] == ("asked", 8, 3)
        assert all(read == 8 for _, read, _ in seen[: first + 1])
        assert ("", 1, 0) in seen[first + 1 :]  # 3 and 3: from here only what (e) reads

        def left(source, on=True):
            brain._g9_saved = None
            brain._g9_saved_started = False
            if on:
                brain.saved_reads_on()
            brain.saved_reads_settle(start={"source": source, "core": None})
            assert on == (brain._g9_saved is not None)
            return brain._g9_saved_rows()[-1]["beside"]

        source, rows = shared_home._loaded(), len(brain._g9_saved_rows())
        try:
            assert left(source) == left(source, on=False) == left(source) == 0
            assert left("other") == 6  # one byte of code
            assert left(source) == 6  # the last row counts, never an older one that fits
            brain._g9_saved.beside = 2
            brain._g9_saved_started, brain._g9_saved.passed = True, True
            brain.saved_reads_committed()
            assert left(source, on=False) == 2 and left("other", on=False) == 6
            assert len(brain._g9_saved_rows()) == rows + 8  # one full read at each start
        finally:
            brain.close()


def test_a_start_reads_everything_though_no_commit_came_after_the_row(monkeypatch):
    """B 2026-12-28 10:04Z. PLANTED: an old answer moves over a stop, no commit behind the
    row. With the report taken away it goes on, held against no row up to the miss, from 25."""
    _small(monkeypatch)
    start = {"source": "one", "core": None}
    with home.throwaway_home():
        brain = growth_confirm.make(9900)
        shared_home.mark(brain.grower.ledger)
        _exams(monkeypatch, {ONE: 9})
        shared_home.teach(brain, ONE, 9900, saved=True)
        brain._g9_saved_started = False
        brain.saved_reads_settle(start=start)
        brain._g9_saved.beside, brain._g9_saved.passed = 2, True
        brain.saved_reads_committed()
        brain = _restarted(brain)
        read = PosedActor.held_output
        with monkeypatch.context() as m:
            m.setattr(PosedActor, "held_output", lambda *a: [["wrong", d] for _, d in read(*a)])
            brain.saved_reads_on()
            write = Path.write_text

            def stop(self, *a, **k):  # D: the process ends inside the report of a miss
                if self.suffix == ".rows":
                    raise Stop
                return write(self, *a, **k)

            with monkeypatch.context() as n, pytest.raises(Stop):
                n.setattr(Path, "write_text", stop)
                brain.saved_reads_settle(start=start)
            brain = _restarted(brain)
            with pytest.raises(PosedRefused, match="SAVED_READS_HOLD"):
                brain.saved_reads_on()
            with pytest.raises(sr.SavedReadsMissed):  # with the check off it is found again
                brain.saved_reads_settle(start=start)
        said = brain._g9_saved_report().read_text().splitlines()  # both misses are kept
        assert len(said) == 2 and all(ONE in json.loads(line) for line in said)
        assert brain._g9_saved_rows()[-1]["beside"] == 2  # a miss writes no row
        with pytest.raises(PosedRefused, match="SAVED_READS_HOLD"):
            brain.saved_reads_on()
        brain = _restarted(brain)
        try:
            brain._g9_saved_report().unlink()  # A's and B's word
            brain.saved_reads_on()
            brain.saved_reads_settle(start=start)
            assert brain._g9_saved.beside == brain._g9_saved_rows()[-1]["beside"] == 25
        finally:
            brain.close()
