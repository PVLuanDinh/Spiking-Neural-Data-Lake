"""The limited saved-answer check gives what the full one gives, for every planted change (G11).

Text: specs/022-unified-brain-arc/evidence/g11-cost/SAVED-CHECK-DESIGN-1228.md. Each case also says
whether the full check itself moves, so a case that changes nothing cannot pass for a catch.
Hand-placed units and throwaway homes only."""

import collections
import random
from dataclasses import replace

import numpy as np
import pytest
from test_g9_posed_actor import _bind
from test_r2_replay_hydration import _private_brain

from snn_data_lake.instruments import g11_cost as g
from snn_data_lake.readout.taught_problems import PROBLEMS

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
    saved = g.SavedReads(always=0)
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
    assert reads == [1, 1] and saved.last["touched"] == 0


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
        g.content(thing)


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
    assert g.content(make(1)) == g.content(make(1)) != g.content(make(2))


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
        for name in sorted(g.NOT_IN_MARK[f"{kind.__module__}.{kind.__qualname__}"] - apart):
            if name in vars(thing):
                yield vars(thing), name
    for name in g.PER_UNIT:
        if name in actor.port.factory:
            yield actor.port.factory, name


def test_what_only_teaching_reads_moves_no_answer(kept, monkeypatch):
    actor, texts, before, _ = kept
    bound = dict(actor.factory.get("engine_binding") or {})
    for name in g.TEACH_ONLY:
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


def test_red_a_check_that_reads_everything_after_each_birth_is_flagged(kept, monkeypatch):
    actor, texts, _, _ = kept
    monkeypatch.setattr(g, "_fork_content", lambda pool: object())  # the pool never looks the same
    (row,) = g.saved_cost({PID: actor}, {PID: texts[:2]}, (1,), reps=1)
    assert [f[0] for f in g.saved_findings([row])] == ["SAVED_READ_AGAIN"]
