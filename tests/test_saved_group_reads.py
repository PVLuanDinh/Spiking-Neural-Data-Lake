"""The limited saved-answer check for groups that hear two answers (`SavedReads.check_groups`, G11).

Each planted change is held against the full read. One small shared population with two grown
problems and a group on them; throwaway homes only."""

from dataclasses import replace
from types import SimpleNamespace

import numpy as np
import pytest
import test_g3_shared_home as small
import test_pairs_group as pairs
from test_pairs_group import AFTER, GROUP

from snn_data_lake.growth import grown_code, growth_loop
from snn_data_lake.readout import saved_reads as sr
from snn_data_lake.readout.posed_problem import PosedActor, stated_answers
from snn_data_lake.readout.taught_problems import LABELS, growth_problem

shared, marked, web_marked = pairs.shared, pairs.marked, pairs.web_marked


def _texts(brain, pid=GROUP):
    return [[[t.text, t.role, None] for t in ep] for ep in brain._g9_actors[pid].first_round()]


def _said(brain):
    return [list(s) for s in brain._g9_parts_say(GROUP, brain._g9_actors, len(_texts(brain)))]


@pytest.fixture
def reads(monkeypatch):
    """[(units the group had there, texts)] of every read of a group."""
    out, real = [], PosedActor.held_output

    def counted(self, episodes, parts_list=None):
        if parts_list is not None:
            out.append((len(self.population.units), len(episodes)))
        return real(self, episodes, parts_list)

    monkeypatch.setattr(PosedActor, "held_output", counted)
    return out


def _change_unit(pop, unit_id, **new):
    with pop.judging():  # PLANTED past the out-of-trial guard
        pop.units = tuple(replace(u, **new) if u.unit_id == unit_id else u for u in pop.units)


def test_a_group_is_read_again_only_where_something_it_uses_moved(marked, reads):
    brain, actor = marked, marked._g9_actors[GROUP]
    pop, texts, said = actor.population, _texts(brain), _said(brain)
    own = [u.unit_id for u in pop.units if GROUP in (pop.scopes.get(u.unit_id) or ())]
    saved, n = sr.SavedReads(beside=0), len(texts)
    assert 0 < len(own) < len(pop.units) and len({tuple(s) for s in said}) > 1

    def alarm(said=said):  # one text of each pair of answers, on all units
        return (len(pop.units), len({tuple(s) for s in said}))

    def check(said=said):
        reads.clear()
        out = saved.check_groups({GROUP: actor}, {GROUP: texts}, {GROUP: said})[GROUP]
        took = list(reads)
        full = actor.held_output(texts, said)
        assert out == full
        return full, took

    before, took = check()
    assert took == [(len(own), n), alarm()]  # all on its own units, a few texts on all
    assert saved.heard[GROUP][0] is not None  # its mark can be taken
    assert check() == (before, [alarm()])  # nothing moved: the alarm only

    # another answer of a part: that text alone
    k = next(k for k, s in enumerate(said) if said.count(s) < n)
    other = [list(s) for s in said]
    other[k][0] = LABELS[LABELS.index(said[k][0]) ^ 1]
    _, took = check(other)
    assert took in ([alarm(other)], [(len(own), 1), alarm(other)])
    # (none, where the same text with these two answers was read before)
    fresh = [[LABELS[LABELS.index(a) ^ 1] for a in s] for s in said]
    assert sum(t for units, t in check(fresh)[1] if units == len(own)) > 0

    # each thing that a read uses, moved by itself: everything is read, and it is the full read
    unit = next(u for u in pop.units if u.unit_id == own[0])
    port, feed = pop.learned, [row[:] for row in pop.feed]
    row = next(k for k, r in enumerate(port.rows) if r["target"] in own)
    held, units = port.weights[row], pop.units

    def put_back():
        with pop.judging():
            pop.units, port.weights[row] = units, held
        for line, old in zip(pop.feed, feed, strict=True):
            line[:] = old

    def louder():
        for line in pop.feed:
            line[pop.units.index(unit)] += 0.5

    changes = {
        "a vote": lambda: _change_unit(pop, own[0], out=tuple(w + 0.5 for w in unit.out)),
        "a feed column": louder,
        "a return weight": lambda: port.weights.__setitem__(row, held * 0.5),
    }
    for name, change in changes.items():
        assert check()[0] == before
        change()
        _, took = check()
        assert took == [(len(own), n), alarm()], name
        put_back()
    assert check()[0] == before
    _change_unit(pop, own[0], threshold=unit.threshold * 2)  # fixed at birth
    with pytest.raises(ValueError, match="frozen target semantics changed"):
        check()
    put_back()
    assert check()[0] == before

    weights = actor.reader.reservoir_of().w_in
    kept = weights.copy()
    weights *= 3
    try:
        assert check()[1] == [(len(own), n), alarm()]
    finally:
        weights[:] = kept
    assert np.array_equal(actor.reader.reservoir_of().w_in, kept) and check()[0] == before


def test_a_group_s_answer_that_moved_unseen_is_loud(marked):
    actor, texts, said = marked._g9_actors[GROUP], _texts(marked), _said(marked)
    ask = ({GROUP: actor}, {GROUP: texts}, {GROUP: said})
    saved = sr.SavedReads(beside=0)
    saved.check_groups(*ask)
    items = saved.heard[GROUP][1]
    for item in items.values():
        item[1][0] = (float.fromhex(item[1][0]) + 1.0).hex()
    with pytest.raises(sr.SavedReadsMissed, match=GROUP):  # the alarm: one text on all units
        saved.check_groups(*ask)
    assert not saved.heard and not saved.kept
    saved.check_groups(*ask)
    _, items, *_ = saved.heard[GROUP]
    first = next(iter(items))
    items[first][0] = next(a for a in LABELS if a != items[first][0])
    with pytest.raises(sr.SavedReadsMissed, match=GROUP):  # a full read holds all against them
        saved.check_groups(*ask, full=True)


def test_side_by_side_and_a_full_read_take_every_text_once(marked, reads):
    actor, texts, said = marked._g9_actors[GROUP], _texts(marked), _said(marked)
    ask, n = ({GROUP: actor}, {GROUP: texts}, {GROUP: said}), len(texts)
    alarm = len({tuple(s) for s in said})
    saved = sr.SavedReads(beside=1)
    for _ in range(2):
        reads.clear()
        saved.check_groups(*ask)
        assert sum(t for _, t in reads) == n + alarm
    saved.beside_groups, saved.fulls = 0, 1
    for took in (n + alarm, alarm):  # asked twice within one full read of the problems: read once
        reads.clear()
        saved.check_groups(*ask, full=True)
        assert sum(t for _, t in reads) == took
    saved.fulls += 1
    reads.clear()
    saved.check_groups(*ask, full=True)
    assert sum(t for _, t in reads) == n + alarm


def test_the_alarm_asks_every_group_with_every_pair_of_answers_at_each_call(marked, monkeypatch):
    """2026-12-29 (four reviewers): an admission asks twice, live and then staged. A
    turn by the call gave half of the groups their live state only."""
    actor, texts, said = marked._g9_actors[GROUP], _texts(marked), _said(marked)
    ask = [dict.fromkeys((GROUP, "another"), x) for x in (actor, texts, said)]
    saved, pairs = sr.SavedReads(beside=0), sorted({tuple(s) for s in said})
    saved.check_groups(*ask)
    asked, real = [], PosedActor.held_output

    def seen(self, episodes, parts_list=None):
        if parts_list is not None:
            asked.append((len(self.population.units), sorted(tuple(s) for s in parts_list)))
        return real(self, episodes, parts_list)

    monkeypatch.setattr(PosedActor, "held_output", seen)
    for _ in ("live", "staged"):
        asked.clear()
        saved.check_groups(*ask)
        assert asked == [(len(actor.population.units), pairs)] * 2


def test_the_groups_count_their_own_checks_side_by_side(marked, reads):
    """A and B 2026-12-29: the problems' count may be used up before the first group is born."""
    actor, texts, said = marked._g9_actors[GROUP], _texts(marked), _said(marked)
    ask, n, pop = ({GROUP: actor}, {GROUP: texts}, {GROUP: said}), len(texts), actor.population
    alarm, saved = len({tuple(s) for s in said}), sr.SavedReads(beside=2)
    saved.beside = 0
    deaf = next(
        k for k, u in enumerate(pop.units) if GROUP not in (pop.scopes.get(u.unit_id) or (GROUP,))
    )

    def louder(by):
        for line in pop.feed:
            line[deaf] += by

    def check():
        reads.clear()
        saved.check_groups(*ask)
        return sum(t for _, t in reads), saved.beside_groups

    assert check() == check() == (n + alarm, 2)  # nothing changed in between: it shows nothing
    for left in (1, 0):
        louder(0.5)
        assert check() == (n + alarm, left)
    louder(-1.0)
    assert check() == (alarm, 0)


def test_the_whole_read_takes_every_text_of_a_group_on_all_units(marked, reads):
    actor, texts, said = marked._g9_actors[GROUP], _texts(marked), _said(marked)
    sr.SavedReads(beside=0).check_groups(
        {GROUP: actor}, {GROUP: texts}, {GROUP: said}, full="whole"
    )
    assert [t for _, t in reads] == [len(texts)] * 2
    assert reads[0][0] < reads[1][0] == len(actor.population.units)


def test_the_whole_read_of_a_group_goes_without_the_word_index(marked, monkeypatch):
    """Reviewer D: the last read of a counted run rests on no shortcut, a group's neither."""
    actor, texts, said = marked._g9_actors[GROUP], _texts(marked), _said(marked)
    monkeypatch.setattr(grown_code, "WORD_INDEX", True)
    monkeypatch.setattr(grown_code, "_QUIET", [])
    asked, real = [], grown_code._within_reach
    monkeypatch.setattr(grown_code, "_within_reach", lambda *a: asked.append(1) or real(*a))
    saved = sr.SavedReads(beside=0)
    whole = saved.check_groups({GROUP: actor}, {GROUP: texts}, {GROUP: said}, full="whole")
    assert not asked and grown_code.WORD_INDEX is True
    assert saved.check_groups({GROUP: actor}, {GROUP: texts}, {GROUP: said}, full=True) == whole
    assert asked


def test_a_brain_of_groups_alone_has_its_full_reads_too(web_marked, reads):
    """A 2026-12-29: no plain problem counted the full reads, so the second one read nothing."""
    brain = web_marked
    brain.saved_reads_on()
    brain._g9_saved.beside = brain._g9_saved.beside_groups = 0
    adapter = SimpleNamespace(
        _require_engine=lambda: ({"owner": brain}, None), _registry=lambda owner: {}
    )
    many, asked = growth_loop.CanonicalGrowthAdapter.held_items_many, []
    for full in ("commit", "commit", False):
        reads.clear()
        many(adapter, [(GROUP, brain._g9_actors[GROUP].factory["seed"])], full)
        asked.append(sum(t for _, t in reads))
    assert asked[0] == asked[1] > asked[2] > 0


def test_the_row_holds_the_groups_and_a_start_is_held_against_it(marked, monkeypatch):
    """A 2026-12-29: the first read of a process and the last one of a run read no group."""
    brain, start = marked, {"source": "one", "core": None}

    def begin():
        brain._g9_saved, brain._g9_saved_started = None, False
        brain.saved_reads_on()
        brain.saved_reads_settle(start=start)
        return brain._g9_saved_rows()[-1]

    row = begin()
    assert row["held"][GROUP] == brain.held_output_record(GROUP)["digest"]
    assert row["beside_groups"] == 25 and row["corrected"] == {}
    brain._g9_saved.beside_groups = 3
    brain.saved_reads_settle(whole=True)
    assert begin()["beside_groups"] == 3  # carried over a restart
    real = PosedActor.held_output

    def moved(self, episodes, parts_list=None):
        items = real(self, episodes, parts_list)
        return items if parts_list is None else [["wrong", drives] for _, drives in items]

    monkeypatch.setattr(PosedActor, "held_output", moved)
    brain._g9_saved, brain._g9_saved_started = None, False
    brain.saved_reads_on()
    brain._g9_group_outputs(None, [GROUP])  # a look before the first problem hides nothing (F)
    assert brain._g9_saved.kept
    with pytest.raises(sr.SavedReadsMissed, match=GROUP):
        brain.saved_reads_settle(start=start)


@pytest.mark.parametrize("beside", [25, 0])
def test_a_later_problem_ends_the_same_beside_a_group_with_the_limited_check(
    marked, reads, beside, monkeypatch
):
    brain = marked
    before = pairs.group_state(brain)
    brain.saved_reads_on()
    brain._g9_saved.beside = brain._g9_saved.beside_groups = beside
    brain._g9_saved.code = {"source": small.sh._loaded(), "core": None}  # else 25 again
    real, full = type(brain)._g9_composite_probe, []
    monkeypatch.setattr(
        type(brain), "_g9_composite_probe", lambda *a: full.append(a[1]) or real(*a)
    )
    reads.clear()
    assert small.sh.teach(brain, AFTER, small.SEED, saved=True).state == "SOLVED"
    assert brain._g9_saved is not None and brain._g9_saved.heard[GROUP][0] is not None
    assert not full  # no look at the group went round the check
    if not beside:
        assert sum(t for _, t in reads) > 0
    brain._g9_saved = None
    assert pairs.group_state(brain) == before
    assert brain._g9_composite_retire_check(GROUP, {})[1] is None


def test_growth_s_own_read_of_a_group_is_the_full_one(marked):
    brain = marked
    texts, group = _texts(brain), growth_problem(GROUP)
    factory = brain._g9_actors[GROUP].factory
    seed, parts = factory["seed"], factory["composite"]["parts"]  # the texts it was taught
    full = growth_loop.held_items(brain, group, seed)
    said = [[brain._g9_actors[p].read_held(t) for p in parts] for t in texts]
    items = brain._g9_actors[GROUP].held_output(texts, said)
    brain.saved_reads_on()
    for whole in (True, False):
        out = brain._g9_group_outputs(None, [GROUP], full=whole, own=True)
        assert out == {GROUP: items}
        (epoch,) = group.teach_epochs(seed, 1)
        right = tuple(a == ep[-1].label for (a, _), ep in zip(items, epoch, strict=True))
        assert right == full


def test_a_group_that_changed_is_named_with_the_limited_check_too(marked):
    brain = marked
    brain.saved_reads_on()
    assert brain._g9_marked_groups_moved([GROUP], {}) is None
    mark = brain._g9_actors[GROUP].factory["composite_solved"]
    whole = mark["probe"]
    mark["probe"] = (LABELS[whole[0] == LABELS[0]], *whole[1:])
    why = brain._g9_marked_groups_moved([GROUP], {})
    assert why.startswith(f"SOLVED_GROUP_MOVED: composite {GROUP}: ")


def test_a_group_with_a_part_that_the_check_was_not_given_is_left_out(marked):
    marked.saved_reads_on()
    assert marked._g9_group_outputs(None, [GROUP], read={}) == {}
    marked._g9_saved = None
    assert marked._g9_group_outputs(None, [GROUP]) == {}


def test_a_web_group_is_read_with_the_facts_that_its_lessons_state(web_marked, reads):
    brain = web_marked
    items = brain.held_output_record(GROUP)["items"]
    brain.saved_reads_on()
    brain._g9_saved.beside_groups = 0
    assert brain._g9_group_outputs(None, [GROUP]) == {GROUP: items}
    reads.clear()
    assert brain._g9_group_outputs(None, [GROUP], own=True) == {GROUP: items}
    factory = brain._g9_actors[GROUP].factory
    said = stated_answers(factory, factory["seed"])
    assert sum(t for _, t in reads) == len({tuple(s) for s in said})
