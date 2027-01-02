"""The brain grows the group that hears two answers: born whole, paid for, then joined.

Design: specs/022-unified-brain-arc/evidence/pairs-group-born-DESIGN-1227.md. Scratch homes only,
and only night practice's `combine` calls `grow_pairs`, off by default.
"""

import copy
import itertools
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest
import test_g3_shared_home as small
import test_web_group as stated
from test_g9_posed_actor import _bind
from test_g10_alpha_route import PARTS, Q, _q_factory
from test_r2_replay_hydration import _private_brain
from test_two_answers import RULES, ask, learned, teach, texts
from test_web_records import BORN, HEIGHT
from test_web_think import RULE, SENTENCE, WEB, fact, teach_at_the_door, teach_stated, think

from snn_data_lake.gates.unit_label_gate import AdmissionTicket, UnitLabelRefused
from snn_data_lake.growth import growth_loop, pairs_group
from snn_data_lake.growth.growth_loop import BudgetValues, Ledger, LedgerError
from snn_data_lake.growth.pairs_group import PAIRS_UNITS, grow_pairs
from snn_data_lake.instruments import curiosity_pick as cp
from snn_data_lake.readout import posed_problem
from snn_data_lake.readout.posed_problem import PosedActor, PosedRefused, composite_sources
from snn_data_lake.readout.taught_problems import (
    EXAM_PROBLEMS,
    LABELS,
    PROBLEMS,
    Problem,
    Turn,
    growth_problem,
)
from snn_data_lake.sensorimotor import web_records
from snn_data_lake.sensorimotor.web_inbox import folder
from snn_data_lake.sensorimotor.web_think import work_out
from snn_data_lake.substrate import home

OTHER = "aii"  # another problem over the same two parts
GROUP, SECOND, AFTER = "gs.t2.p4.2", "gs.t3.q4.3", "gs.t4.p5.4"  # on the shared population
NEW = "gs.q.x3.2"  # the block that is the last one of a home
FIRST_RULE, SECOND_RULE = list(RULES)[:2]


def ledger(first=52):
    """A ledger that opens problems with a budget of `first`. The brain's own one reads its rows."""
    return Ledger(home.knowledge_path(), BudgetValues(first, None))


def births(brain):
    return brain.grower.ledger.birth_records()


def start(brain, problem=Q, web=None):
    f = _q_factory(brain)
    composite = {**f["composite"], **({"web": web} if web else {})}
    return {**f, "problem_id": problem, "composite": composite}


def grow(brain, problem=Q, web=None):
    return grow_pairs(brain, start(brain, problem, web), 9900)


def ready(brain, solved=True):
    """Both parts bound and marked solved by hand, and the problem open on the ledger."""
    for part, first in zip(PARTS, (0, 10), strict=True):
        _bind(brain, problem_id=part, first=first, origin="constructed")
        if solved:
            brain._g9_apply_source({"op": "solved", "problem_id": part})
    ledger().open_problem(Q, 32)


@pytest.fixture
def brain():
    with _private_brain() as (brain, _):
        ready(brain)
        yield brain


@pytest.fixture(scope="module")
def grown():
    """A web group: its parts are questions, so they needn't be solved."""
    with _private_brain() as (brain, _):
        ready(brain, solved=False)
        grow(brain, web=WEB)
        yield brain


def lake(brain):
    return Path(brain._g9_store._bin.path).read_bytes()


def whole(brain):
    """Everything a refused try may not change: every file at home, and what the brain holds of the
    posed problems, the shared population, the chat and the counts of refused joinings."""
    root = Path(brain._g9_store._bin.path).parent
    files = {str(p): p.read_bytes() for p in sorted(root.rglob("*")) if p.is_file()}
    population = brain._g9_population
    held = {
        "population": None if population is None else population.state(),
        "actors": {pid: actor.state_dict() for pid, actor in brain._g9_actors.items()},
        "frozen": {pid: actor.population.state() for pid, actor in brain._g9_actors.items()},
        "chat": brain.brain._ixn._snapshot(),
        "counts": brain._g9_port_counts,
        "percepts": brain._r2_pseq,
    }
    return files, json.dumps(held, sort_keys=True, default=_plain)


def _plain(value):
    return (
        value.tolist()
        if hasattr(value, "tolist")
        else sorted(value)
        if isinstance(value, set)
        else vars(value)
    )


# ---- a born group is the hand-placed one, with births ----


def test_the_group_is_born_paid_for_and_joined(grown):
    actor, book, born = grown._g9_actors[Q], grown.grower.ledger, births(grown)
    assert grown._r2_fault is None and len(actor.units) == PAIRS_UNITS == len(born)
    assert {u.unit_id for u in actor.units} == set(born)
    assert min(born) > max(u.unit_id for p in PARTS for u in grown._g9_actors[p].units)
    assert {(r["problem_id"], r["batch_id"]) for r in born.values()} == {(Q, 0)}
    assert book.ledger(Q).spend_units == PAIRS_UNITS and book.unsettled(Q) == 0


def copy_of(brain):
    """The born group, in an actor of its own, untaught."""
    factory = copy.deepcopy(brain._g9_actors[Q].factory)
    return PosedActor(factory, brain._g9_birth_records(), brain._reservoir_of)


@pytest.mark.parametrize("rule", RULES)
def test_a_born_group_learns_as_the_hand_placed_one_does(grown, rule):
    by_hand, wrong = learned(grown, RULES[rule])
    born, (taught, others) = copy_of(grown), texts()
    for n, (k, (text, pair)) in itertools.product(range(12), enumerate(taught)):
        teach(born, f"{n}-{k}", text, pair, RULES[rule](*pair))
    assert [ask(born, *row) for row in others] == [ask(by_hand, *row) for row in others]
    assert wrong <= 1, wrong


def test_the_web_read_works_with_a_born_group(grown, tmp_path, monkeypatch):
    actor = grown._g9_actors[Q]
    for n, (k, (text, pair)) in itertools.product(range(12), enumerate(texts()[0])):
        teach(actor, f"{n}-{k}", text, pair, RULES[RULE](*pair))
    actor.reader.solved = actor.reader.line_stamp()
    monkeypatch.setenv("NORD_HOME", str(tmp_path))
    (folder() / "ON").touch()
    fact("K2", HEIGHT, "yes"), fact("Ada", BORN, "no")
    assert think(grown)["answer"] == "yes"


AGAIN = r"""
import json, sys
sys.path.insert(0, sys.argv[1])
import test_pairs_group as t
from snn_data_lake.engine.brain import make_brain
b = make_brain(seed=0, persist=True)
print("SAW " + json.dumps(t.seen(b)))
b.close()
"""


def seen(brain):
    actor = brain._g9_actors[Q]
    said = [ask(actor, *row) for row in texts()[1]]
    return [said, actor.held_digest(), [u.unit_id for u in actor.units], str(brain._r2_fault)]


@pytest.mark.pool  # D-176: spawns a brain child python (>= 1.5 GB); never beside xdist
def test_a_restart_keeps_the_group_and_what_it_learned():
    with _private_brain() as (brain, private):
        ready(brain)
        grow(brain)
        teach_at_the_door(brain)
        before = seen(brain)
        brain.close()
        brain._r2_draft_closed = True
        env = {**os.environ, "NORD_HOME": str(private), "PYTHONUTF8": "1"}
        args = [sys.executable, "-c", AGAIN, str(Path(__file__).parent)]
        child = subprocess.run(args, env=env, capture_output=True, text=True, timeout=300)
        assert child.returncode == 0, child.stderr[-3000:]
        (line,) = [x for x in child.stdout.splitlines() if x.startswith("SAW ")]
        assert json.loads(line[4:]) == before
        wrong = sum(
            said != LABELS[RULES[RULE](*pair)]
            for said, (_, pair) in zip(before[0], texts()[1], strict=True)
        )
        assert wrong <= 1


# ---- what refuses, refuses before the first birth ----


def refused(brain, match, problem=Q, web=None):
    before, actors = whole(brain), dict(brain._g9_actors)
    with pytest.raises(PosedRefused, match=match):
        grow(brain, problem, web)
    assert whole(brain) == before and brain._g9_actors == actors and brain._r2_fault is None


def test_the_living_brain_refuses_and_nothing_is_written(brain, monkeypatch):
    monkeypatch.setattr(brain, "_g9_on_live_home", lambda: True)
    refused(brain, "PAIRS_LIVE")


def test_a_stopped_brain_grows_nothing(brain, monkeypatch):
    before = lake(brain)
    with monkeypatch.context() as m:
        m.setattr(brain, "_r2_fault", "stopped")
        with pytest.raises(PosedRefused, match="PAIRS_STOPPED"):
            grow(brain)
    assert lake(brain) == before


BUSY = {
    "_g9_refused": {"other": {"reason": "set by the test"}},
    "_g9_unabandoned": {"bracket": PARTS[0]},
    "_g9_bracket": "bracket",
    "_g9_trial": None,  # a real one, opened by the brain
}


@pytest.mark.parametrize("field", BUSY)
def test_a_busy_brain_grows_nothing(brain, monkeypatch, field):
    with monkeypatch.context() as m:
        if BUSY[field]:
            m.setattr(brain, field, BUSY[field])
        else:
            brain._g9_trial_open(PARTS[0])
        refused(brain, "PAIRS_BUSY")


def test_a_problem_that_is_not_open_is_refused(brain):
    refused(brain, "PAIRS_CLOSED", problem=OTHER)


def test_a_part_that_is_not_bound_is_refused():
    with _private_brain() as (brain, _):
        _bind(brain, problem_id=PARTS[0], first=0, origin="constructed")
        ledger().open_problem(Q, 32)
        refused(brain, "PAIRS_PARTS.*ii.twin.*not bound")


def test_a_part_that_is_not_solved_is_refused():
    with _private_brain() as (brain, _):
        ready(brain, solved=False)
        refused(brain, "PAIRS_PARTS.*ii.xor.*ii.twin.*not solved")


def test_a_web_group_is_not_born_for_a_question_that_is_not_ready(brain, monkeypatch):
    with monkeypatch.context() as m:
        m.setattr(web_records, "READER", "0" * 64)
        refused(brain, f"PAIRS_PARTS.*{HEIGHT}.*not solved", web=WEB)


def test_a_group_and_parts_taught_under_different_keys_are_refused(brain, monkeypatch):
    monkeypatch.setitem(brain._g9_actors[PARTS[1]].factory, "teach_key", "cold_v1")
    refused(brain, "PAIRS_TEACH_KEY")


def test_a_form_that_is_not_valid_is_refused(brain):
    refused(brain, "COMPOSITE_PAIRS", web={"lines": [HEIGHT], "yes": LABELS[1]})


@pytest.mark.parametrize("spent", [0, 17])
def test_too_little_budget_is_refused(spent):
    with _private_brain() as (brain, _):
        ledger(first=52 if spent else 35).open_problem(Q, 32)
        ready(brain)  # it is open already
        if spent:
            ledger().record_spend(Q, spent, 0)
        refused(brain, "PAIRS_BUDGET: 35")


def test_no_group_is_born_beside_a_solved_filler_problem(brain):
    """Its neurons are plain ones, judged on that problem's first epoch only (reviewer D)."""
    book, pid = ledger(), "i.S1C0.f16"
    book.open_problem(pid, 4)
    book.record_attempt(pid, True)
    book.set_state(pid, "SOLVED")
    refused(brain, "HELD_FILLERS")


def test_a_second_call_is_refused(brain):
    grow(brain)
    refused(brain, "PAIRS_BOUND")


def test_the_ticket_is_spent_against_the_rows_in_the_lake(brain, monkeypatch):
    spend, spent = AdmissionTicket.consume, []

    def spy(ticket, rows):
        spent.append((ticket, copy.deepcopy(rows)))
        return spend(ticket, rows)

    monkeypatch.setattr(AdmissionTicket, "consume", spy)
    grow(brain)
    ((ticket, rows),) = spent
    assert rows == list(births(brain).values())
    with pytest.raises(UnitLabelRefused):
        spend(ticket, rows)


# ---- stopped in between ----


class Stop(Exception):
    pass


def stop(*a, **k):
    raise Stop


def test_stopped_before_the_joining_the_next_call_uses_the_same_births(brain, monkeypatch):
    with monkeypatch.context() as m, pytest.raises(Stop):
        m.setattr(brain, "bind_part_d_reader", stop)
        grow(brain)
    born = births(brain)
    assert len(born) == PAIRS_UNITS and Q not in brain._g9_actors
    actor = grow(brain)
    assert {u.unit_id for u in actor.units} == set(born) == set(births(brain))
    assert brain.grower.ledger.ledger(Q).spend_units == PAIRS_UNITS


def test_stopped_before_it_was_paid_for_it_is_refused_by_name(brain, monkeypatch):
    with monkeypatch.context() as m, pytest.raises(Stop):
        m.setattr(growth_loop.Ledger, "record_spend", stop)
        grow(brain)
    before = lake(brain)
    with pytest.raises(LedgerError, match="restart refused"):
        grow(brain)
    assert lake(brain) == before and Q not in brain._g9_actors and brain._r2_fault is None


def test_stopped_in_the_middle_of_the_births_it_is_refused_by_name(brain, monkeypatch):
    write, left = growth_loop.Ledger._append_raw, iter(range(10))
    with monkeypatch.context() as m, pytest.raises(Stop):
        m.setattr(
            growth_loop.Ledger,
            "_append_raw",
            lambda self, row: write(self, row) if next(left, None) is not None else stop(),
        )
        grow(brain)
    before = lake(brain)
    assert len(births(brain)) == 10
    with pytest.raises(LedgerError, match="restart refused"):
        grow(brain)
    assert lake(brain) == before and Q not in brain._g9_actors


@pytest.mark.parametrize("change", [{"threshold": 1.0}, {"problem_id": OTHER}])
def test_a_birth_row_that_was_changed_does_not_join(brain, monkeypatch, change):
    bind, given = brain.bind_part_d_reader, []
    with monkeypatch.context() as m:
        m.setattr(brain, "bind_part_d_reader", given.append)
        with pytest.raises(KeyError):  # nothing was bound
            grow(brain)
    (factory,) = given
    factory["birth_rows"][0] = {**factory["birth_rows"][0], **change}
    with pytest.raises(PosedRefused, match="IMMORTAL birth rows"):
        bind(factory)
    assert Q not in brain._g9_actors


# ---- more than one group ----


def test_a_second_group_changes_no_answer_of_the_first(brain):
    ledger().open_problem(OTHER, 32)
    first, (taught, others) = grow(brain), texts()
    for n, (k, (text, pair)) in itertools.product(range(12), enumerate(taught)):
        teach(first, f"{n}-{k}", text, pair, RULES[RULE](*pair))
    before = [ask(first, *row) for row in others], first.held_digest()
    second = grow(brain, OTHER)
    assert ([ask(first, *row) for row in others], first.held_digest()) == before
    assert not {u.unit_id for u in first.units} & {u.unit_id for u in second.units}
    assert len(births(brain)) == 2 * PAIRS_UNITS


@pytest.fixture
def shared(monkeypatch):
    """One population, with two problems that are grown and solved on it, the two parts without
    units, and two problems open for groups. Its limits: the texts are small, the test sets the
    exam's verdict, and the parts are marked solved by hand."""
    small._small(monkeypatch)
    passes = {small.ONE: 9, small.TWO: 18, AFTER: 9, NEW: 9}
    with home.throwaway_home():
        brain = small.gc.make(small.SEED)
        try:
            small.sh.mark(brain.grower.ledger)
            small._exams(monkeypatch, passes)
            for problem in (small.ONE, small.TWO):
                assert small.sh.teach(brain, problem, small.SEED).state == "SOLVED"
            empty = {**start(brain), "units": [], "attachments": [], "out_eligible": []}
            empty |= {"w_feed": [[] for _ in range(256)]}
            empty["source_signs"] = dict.fromkeys(empty["labels"], 1)
            del empty["composite"]
            for part in PARTS:
                brain.bind_part_d_reader({**empty, "problem_id": part})
                actor = brain._g9_actors[part]
                for episode in next(iter(PROBLEMS[part].teach_epochs(0, 1))):  # it gets some right
                    brain.learn_part_d_episode(
                        part,
                        episode,
                        neuron_mask=[True] * len(actor.reader.learner.neurons),
                        return_mask=[True] * len(actor.port.rows),
                        return_neutered=False,
                    )
                brain._g9_apply_source({"op": "solved", "problem_id": part})
            for problem in (GROUP, SECOND):
                brain.grower.ledger.open_problem(problem, 32, exam=True)
            yield brain
        finally:
            brain.close()


def test_births_that_another_problem_grew_past_never_join_a_shared_population(shared, monkeypatch):
    brain = shared
    with monkeypatch.context() as m, pytest.raises(Stop):
        m.setattr(brain, "bind_part_d_reader", stop)
        grow(brain, GROUP)
    assert brain.grower.ledger.unsettled(GROUP) == 0  # all born and paid for
    assert small.sh.teach(brain, AFTER, small.SEED).state == "SOLVED"
    refused(brain, "new unit ids must exceed every held id", problem=GROUP)


def test_on_a_shared_population_one_group_joins_and_no_solved_problem_answers_differently(
    shared, monkeypatch
):
    brain, solved = shared, (small.ONE, small.TWO)
    before = [brain.held_output_record(p) for p in solved]
    answers = [small._answers(brain, p) for p in solved]

    # the try before the births joins for a moment: when it fails after that, nothing of it is left
    join, tried, held = brain._g9_port_join, [], len(brain._g9_population.units)

    def fails_late(actors, factory, rows):
        tried.append((copy.deepcopy(factory), copy.deepcopy(rows)))
        join(actors, factory, rows)
        assert len(brain._g9_population.units) == held + PAIRS_UNITS
        stop()

    state, actors = whole(brain), dict(brain._g9_actors)
    with monkeypatch.context() as m, pytest.raises(Stop):
        m.setattr(brain, "_g9_port_join", fails_late)
        grow(brain, GROUP)
    assert whole(brain) == state and brain._g9_actors == actors and brain._r2_fault is None

    with monkeypatch.context() as m:
        m.setattr(
            brain, "_g9_port_join", lambda *a: (tried.append(copy.deepcopy(a[1:])), join(*a))[1]
        )
        actor = grow(brain, GROUP)
    born = [r for r in births(brain).values() if r["problem_id"] == GROUP]
    # it was tried with the same units, feed, scope and birth rows as the bind then joined
    assert len(tried) == 3 and tried[0] == tried[1] == tried[2]
    assert tried[0][1] == births(brain)
    assert {tuple(r["scope"]) for r in born} == {(GROUP,)} and len(born) == PAIRS_UNITS
    assert [brain.held_output_record(p) for p in solved] == before
    assert [small._answers(brain, p) for p in solved] == answers

    # an ordinary problem still grows here, batch by batch, through `admit`
    said = [ask(actor, *row) for row in texts()[1]]
    assert small.sh.teach(brain, AFTER, small.SEED).state == "SOLVED"
    assert brain.grower.ledger.ledger(AFTER).spend_units == 9
    assert [ask(actor, *row) for row in texts()[1]] == said
    assert [brain.held_output_record(p) for p in solved] == before


def lessons(brain, problem, rule, rounds=12):
    """16 texts, 12 times or `rounds`, by the brain's own door. The parts say what the lesson says,
    and the digest that a lesson's row keeps of each part is left out (it re-reads its texts)."""
    actor, parts = brain._g9_actors[problem], [brain._g9_actors[p] for p in PARTS]
    brain.held_output_record = lambda part: {"digest": "0" * 16}
    for _, (text, pair) in itertools.product(range(rounds), texts()[0]):
        for part, said in zip(parts, pair, strict=True):
            part.read_held = lambda turns, said=said: LABELS[said]
        brain.learn_part_d_episode(
            problem,
            [Turn(text, "probe", LABELS[RULES[rule](*pair)])],
            part_turns=[[Turn(text, "probe", None)]] * 2,
            neuron_mask=[True] * len(actor.reader.learner.neurons),
            return_mask=[True] * len(actor.port.rows),
            return_neutered=False,
        )
    for held in (*parts, brain):
        del held.__dict__["read_held" if held in parts else "held_output_record"]


def wrong_by(actor, rule):
    return sum(ask(actor, *row) != LABELS[RULES[rule](*row[1])] for row in texts()[1])


@pytest.mark.parametrize("places", [None, "text.v1"])
def test_two_groups_of_one_brain_get_different_places_only_with_the_text_key(shared, places):
    """Night practice takes the batch's number off the seed before it is added again
    (combined_skill.py), so without the key every group of one brain lands on the same places."""
    brain, drawn = shared, {}
    kw = {} if places is None else {"places": places}
    for problem in (GROUP, SECOND):
        grow_pairs(brain, start(brain, problem), 9900 - ledger().next_batch_id(), **kw)
        rows = [r for r in births(brain).values() if r["problem_id"] == problem]
        drawn[problem] = [(*r["position"][2:], r["layer"]) for r in rows]
        assert len(rows) == PAIRS_UNITS
    same = [a == b for a, b in zip(drawn[GROUP], drawn[SECOND], strict=True)]
    assert all(same) if places is None else not any(same)


def test_two_groups_on_the_same_parts_learn_two_rules_and_neither_moves_the_other(shared):
    brain, held = shared, (small.ONE, small.TWO, *PARTS, GROUP)
    grow(brain, GROUP)
    lessons(brain, GROUP, FIRST_RULE)
    assert wrong_by(brain._g9_actors[GROUP], FIRST_RULE) <= 1
    before = [brain.held_output_record(p) for p in held]

    second = grow_pairs(brain, start(brain, SECOND), 9915)
    born = [r for r in births(brain).values() if r["problem_id"] == SECOND]
    assert {tuple(r["scope"]) for r in born} == {(SECOND,)} and len(born) == PAIRS_UNITS
    receipt = brain.posed_port_report()["last_scoped_join_session_only"]
    assert receipt == {
        "problem_id": SECOND,
        "records_compared": sorted(held),
        "tripwire_only": [],
    }
    assert [brain.held_output_record(p) for p in held] == before

    lessons(brain, SECOND, SECOND_RULE)
    assert wrong_by(second, SECOND_RULE) <= 1
    assert wrong_by(brain._g9_actors[GROUP], FIRST_RULE) <= 1
    assert [brain.held_output_record(p) for p in held] == before

    every = [brain.held_output_record(p) for p in (*held, SECOND)]
    again = small._restarted(brain)
    try:
        assert [again.held_output_record(p) for p in (*held, SECOND)] == every
        assert wrong_by(again._g9_actors[SECOND], SECOND_RULE) <= 1
    finally:
        again.close()


def test_a_taught_group_that_nobody_marked_is_protected_too(shared, monkeypatch):
    brain, read, seen = shared, shared.held_output_record, []
    grow(brain, GROUP)
    lessons(brain, GROUP, FIRST_RULE, rounds=1)

    def moved(problem):
        record = read(problem)
        seen.append(problem)
        if problem == GROUP and seen.count(GROUP) == 2:  # its read after the joining
            record["items"][0][0] = "another answer"
        return record

    with monkeypatch.context() as m:
        m.setattr(brain, "held_output_record", moved)
        refused(brain, rf"moved the answers of \['{GROUP}'\]", problem=SECOND)
    assert seen.count(GROUP) == 2


def test_a_second_group_whose_neurons_could_reach_another_problem_is_refused(shared, monkeypatch):
    brain = shared
    grow(brain, GROUP)
    with monkeypatch.context() as m:  # neurons without a scope reach every problem
        m.setattr(posed_problem, "scope_of", lambda row: None)
        refused(brain, f"fire on composite {GROUP}", problem=SECOND)
    with monkeypatch.context() as m:  # a scope that doesn't hold is noticed after the joining
        m.setattr(posed_problem, "scoped_feed", lambda feed, scopes, actor: feed)
        refused(brain, "G9_SCOPE_LEAK", problem=SECOND)


# ---- parts from the closed list of the shared population (the old-answers practice, T9) ----


def test_a_group_hears_two_problems_that_were_grown_on_the_shared_population(shared):
    brain, parts = shared, [small.ONE, small.TWO]
    f = start(brain, GROUP)
    signs = dict.fromkeys(composite_sources(parts, f["labels"]), 1)
    actor = grow_pairs(
        brain,
        {
            **f,
            "composite": {**f["composite"], "parts": parts},
            "source_signs": {**dict.fromkeys(f["labels"], 1), **signs},
        },
        9900,
    )
    turns = [["ace add arc beg cue", "probe", None]]
    said = [brain._g9_actors[p].read_held(turns) for p in parts]
    assert brain.compose_held_read(GROUP, [turns, turns], turns) == actor.read_held(
        turns, parts=said
    )

    # it can be marked solved: each question of its own is paired with one text of each part's own
    brain._g9_apply_source({"op": "solved", "problem_id": GROUP})
    mark = actor.factory["composite_solved"]
    (questions,) = growth_problem(GROUP).teach_epochs(actor.factory["seed"], 1)
    texts_of = [
        next(iter(growth_problem(p).teach_epochs(brain._g9_actors[p].factory["seed"], 1)))
        for p in parts
    ]
    bare = [[[t.text, t.role, None] for t in q] for q in questions]
    heard = [
        [[[t.text, t.role, None] for t in own[i % len(own)]] for own in texts_of]
        for i in range(len(questions))
    ]
    assert mark["probe"] == [
        brain.compose_held_read(GROUP, h, q) for h, q in zip(heard, bare, strict=True)
    ]
    assert mark["parts"] == {
        p: {
            "solved": True,
            "digest": brain._g9_actors[p].held_digest(),
            "held_out": brain.held_output_record(p)["digest"],
        }
        for p in parts
    }
    assert brain._g9_composite_retire_check(GROUP, {}) == (len(questions), None)
    # the solve row itself shows which pairs of part answers its probe covers: all four
    own = [mark["held_out_records"][mark["parts"][p]["held_out"]]["items"] for p in parts]
    seen_pairs = {tuple(o[i % len(o)][0] for o in own) for i in range(len(questions))}
    assert seen_pairs == set(itertools.product(LABELS, repeat=2))
    # until the ledger holds the group as solved, growth wouldn't check it: nothing else is taught
    before = brain.grower.ledger.events()
    with pytest.raises(LedgerError, match="SHARED_MARKED_GROUP"):
        small.sh.teach(brain, AFTER, small.SEED)
    assert AFTER not in brain.grower.ledger.problem_ids()
    assert brain.grower.ledger.events() == before and AFTER not in brain._g9_actors
    done = brain.grower.ledger.ledger(small.ONE)
    assert small.sh.teach(brain, small.ONE, small.SEED) == done  # a finished one is told as before
    # and a restart keeps the mark
    records = [brain.held_output_record(p) for p in (*parts, GROUP)]
    again = small._restarted(brain)
    try:
        assert again._g9_actors[GROUP].factory["composite_solved"] == mark
        assert [again.held_output_record(p) for p in (*parts, GROUP)] == records
        assert again._g9_composite_retire_check(GROUP, {}) == (len(questions), None)
    finally:
        again.close()


def grow_shared(brain, group):
    """A group on the two problems that the shared population grew."""
    parts = [small.ONE, small.TWO]
    f = start(brain, group)
    signs = dict.fromkeys(composite_sources(parts, f["labels"]), 1)
    f |= {"composite": {**f["composite"], "parts": parts}}
    grow_pairs(brain, {**f, "source_signs": {**dict.fromkeys(f["labels"], 1), **signs}}, 9900)


@pytest.fixture
def marked(shared):
    """The shared population with a group on its two grown problems, solved on the ledger too."""
    grow_shared(shared, GROUP)
    shared._g9_apply_source({"op": "solved", "problem_id": GROUP})
    shared.grower.ledger.set_state(GROUP, "SOLVED")
    return shared


def group_state(brain, group=GROUP):
    """What later learning may not move: each answer of the group and its parts, with the drives."""
    problems = (small.ONE, small.TWO, group)
    held = growth_loop.held_items(brain, growth_problem(group), small.SEED)
    return [brain.held_output_record(p) for p in problems], held


def test_a_later_problem_is_learned_beside_a_marked_group_and_the_group_answers_as_before(marked):
    brain, seen = marked, []
    before, judge = group_state(brain), brain._g9_shared_admit_judge

    def judged(value, born):
        staged, trial = judge(value, born)
        seen.append(trial["judged"])
        return staged, trial

    brain._g9_shared_admit_judge = judged
    record = small.sh.teach(brain, AFTER, small.SEED)
    del brain._g9_shared_admit_judge
    assert (record.state, record.spend_units) == ("SOLVED", 9)
    assert seen and all(GROUP in names for names in seen)  # each batch was judged on it
    posed = [r for r in brain.grower.ledger.events() if r.get("held_assert") is not None][-1]
    assert GROUP in posed["held_assert"]  # and the grower holds it as an earlier problem
    assert group_state(brain) == before
    assert brain._g9_composite_retire_check(GROUP, {})[1] is None
    again = small._restarted(brain)
    try:
        assert group_state(again) == before
        assert again._g9_actors[AFTER].reader.solved is not None
    finally:
        again.close()


def refused_after_new(brain, pid):
    """`pid` can't be posed: NEW holds the home's last block."""
    assert small.sh.teach(brain, pid, small.SEED).state == "UNSOLVED"
    (why,) = [r["refusal"] for r in brain.grower.ledger._problem_rows(pid) if "refusal" in r]
    assert why.startswith("AdmissionRefused: SOLO_HOME: ") and NEW in why


def test_a_problem_after_a_group_in_the_new_problem_s_block_waits_for_the_group_s_mark(shared):
    """The block of the new problem is the last one of a home, unless a marked group holds it."""
    brain, ledger_ = shared, shared.grower.ledger
    ledger_.open_problem(NEW, 32, exam=True)
    grow_shared(brain, NEW)
    refused_after_new(brain, "gs.t5.p5.4")
    brain._g9_apply_source({"op": "solved", "problem_id": NEW})
    ledger_.set_state(NEW, "SOLVED")
    before = group_state(brain, NEW)
    assert small.sh.teach(brain, AFTER, small.SEED).state == "SOLVED"
    assert group_state(brain, NEW) == before


def test_a_group_that_only_the_ledger_calls_solved_keeps_the_last_block_shut(shared):
    shared.grower.ledger.open_problem(NEW, 32, exam=True)
    grow_shared(shared, NEW)
    shared.grower.ledger.set_state(NEW, "SOLVED")
    refused_after_new(shared, AFTER)


def test_a_new_problem_learned_alone_stays_the_last_one(shared):
    """G3's order: its new problem is a single one, and nothing comes after it."""
    assert small.sh.teach(shared, NEW, small.SEED).state == "SOLVED"
    assert shared._g9_actors[NEW].reader.solved is not None
    refused_after_new(shared, AFTER)


def test_a_group_that_lost_an_answer_ends_no_other_problem_and_it_is_learned_after_the_repair(
    marked,
):
    brain, born, rows = marked, births(marked), len(marked.grower.ledger.events())

    def mark():  # read again each time: a held read rolls the factory back to a copy
        return brain._g9_actors[GROUP].factory["composite_solved"]

    whole = mark()["probe"]
    mark()["probe"] = (LABELS[whole[0] == LABELS[0]], *whole[1:])
    why = f"SOLVED_GROUP_MOVED: composite {GROUP}: "
    with pytest.raises(LedgerError, match=f"^SHARED_GROUP_BROKEN: {why}"):
        small.sh.teach(brain, AFTER, small.SEED)
    assert len(brain.grower.ledger.events()) == rows and AFTER not in brain._g9_actors
    with pytest.raises(PosedRefused, match=f"^{why}"):  # the same look when a trial opens
        brain._g9_trial_open(small.ONE)
    assert births(brain) == born and brain._g9_trial is None
    mark()["probe"] = whole  # mended: the same call goes through
    assert small.sh.teach(brain, AFTER, small.SEED).state == "SOLVED"


def test_a_look_at_a_group_that_nothing_replaces_reads_it_once(marked, monkeypatch):
    real, reads = type(marked)._g9_composite_probe, []
    monkeypatch.setattr(
        type(marked), "_g9_composite_probe", lambda *a: reads.append(a[2]) or real(*a)
    )
    assert marked._g9_marked_groups_moved([GROUP], {}) is None and reads == [{}]
    copies = {small.ONE: marked._g9_actors[small.ONE]}
    assert marked._g9_marked_groups_moved([GROUP], copies) is None and reads == [{}, {}, copies]


def test_no_group_is_born_beside_one_that_lost_an_answer(marked):
    brain, born = marked, births(marked)

    def mark():  # read again each time: a held read rolls the factory back to a copy
        return brain._g9_actors[GROUP].factory["composite_solved"]

    whole = mark()["probe"]
    mark()["probe"] = (LABELS[whole[0] == LABELS[0]], *whole[1:])
    with pytest.raises(PosedRefused, match=f"^SOLVED_GROUP_MOVED: composite {GROUP}: "):
        grow_shared(brain, SECOND)
    assert births(brain) == born and SECOND not in brain._g9_actors
    mark()["probe"] = whole  # mended: the same call goes through
    grow_shared(brain, SECOND)
    assert len(births(brain)) == len(born) + PAIRS_UNITS and SECOND in brain._g9_actors


def test_the_grower_reads_a_group_as_it_answers_with_its_parts(marked):
    (epoch,) = growth_problem(GROUP).teach_epochs(small.SEED, 1)
    bare = [[[t.text, t.role, None] for t in ep] for ep in epoch]
    said = [marked.compose_held_read(GROUP, [turns, turns], turns) for turns in bare]
    right = tuple(a == ep[-1].label for a, ep in zip(said, epoch, strict=True))
    assert growth_loop.held_items(marked, growth_problem(GROUP), small.SEED) == right


def test_a_trial_that_changes_a_marked_group_is_dropped_before_anything_is_written(marked):
    brain = marked
    before, rows = group_state(brain), len(brain.grower.ledger.events())
    brain._g9_trial_open(small.ONE)
    assert brain._g9_trial_fault() is None
    part = brain._g9_trial["actors"][small.ONE]
    read = part.read_held
    part.read_held = lambda turns, **kw: LABELS[LABELS.index(read(turns, **kw)) ^ 1]
    kind, why = brain._g9_trial_fault()
    assert kind == "trial" and why.startswith(f"SOLVED_GROUP_MOVED: composite {GROUP}: ")
    lake_before = lake(brain)
    with pytest.raises(PosedRefused, match="G9_TRIAL_DISCARDED"):
        brain._g9_trial_commit({"state": "none"})
    assert lake(brain) == lake_before and brain._g9_trial is None and brain._r2_fault is None
    assert group_state(brain) == before and len(brain.grower.ledger.events()) == rows


def test_a_problem_that_disturbs_a_marked_group_ends_refused_and_grows_nothing(marked):
    brain, check = marked, marked._g9_composite_retire_check
    before, born = group_state(brain), births(brain)
    brain._g9_composite_retire_check = lambda cid, copies, probes, rest: (
        (1, ("composite held items changed", {"composite": cid})) if copies else check(cid, copies)
    )
    try:
        small.sh.teach(brain, AFTER, small.SEED)
    finally:
        del brain._g9_composite_retire_check
    assert births(brain) == born and group_state(brain) == before
    assert small.sh.outcome(brain, AFTER)["result"] == "refused"
    (row,) = [r for r in brain.grower.ledger.events() if r.get("kind") == "taught_trial_refused"]
    assert row["reason"].startswith(f"trial fork: SOLVED_GROUP_MOVED: composite {GROUP}: ")
    assert row["problem_id"] == AFTER and row["unit_ids"] == []


def test_a_part_that_is_no_problem_is_refused_at_the_bind():
    with _private_brain() as (brain, _):
        f = pairs_group.pairs_factory(brain, start(brain))
        sources = composite_sources(["gs.t0.p3.77", PARTS[1]], f["labels"])
        rename = dict(zip(composite_sources(PARTS, f["labels"]), sources, strict=True))
        f["composite"]["parts"][0] = "gs.t0.p3.77"
        f["source_signs"] = {rename.get(s, s): v for s, v in f["source_signs"].items()}
        for row in f["attachments"]:
            row["source"] = rename[row["source"]]
        with pytest.raises(PosedRefused, match="composite: registered parts"):
            PosedActor(f, {}, brain._reservoir_of)


@pytest.fixture
def web_marked(shared, monkeypatch):
    """The shared population with a marked web group. It opens only problems of its own family, so
    the web problem borrows the open name of one."""
    lessons = EXAM_PROBLEMS[stated.GROUP].lessons
    monkeypatch.setitem(EXAM_PROBLEMS, GROUP, Problem(GROUP, "stated", lessons=lessons))
    grow(shared, GROUP, WEB)
    teach_stated(shared, GROUP)
    shared._g9_apply_source({"op": "solved", "problem_id": GROUP})
    shared.grower.ledger.set_state(GROUP, "SOLVED")
    return shared


@pytest.mark.parametrize("limited", [False, True])
def test_another_list_of_lessons_under_a_marked_web_group_stops_the_next_problem_before_a_row(
    web_marked, monkeypatch, limited
):
    brain, lessons = web_marked, EXAM_PROBLEMS[GROUP].lessons
    if limited:
        brain.saved_reads_on()
    rows = len(brain.grower.ledger.events())
    with monkeypatch.context() as m:
        m.setitem(EXAM_PROBLEMS, GROUP, Problem(GROUP, "stated", lessons=lessons[1:]))
        with pytest.raises(
            LedgerError, match=f"^SHARED_GROUP_BROKEN: .*WEB_LESSONS_CHANGED: {GROUP}"
        ):
            small.sh.teach(brain, AFTER, small.SEED, saved=limited)
    assert len(brain.grower.ledger.events()) == rows and AFTER not in brain._g9_actors
    assert brain._g9_marked_groups_moved([GROUP], {}) is None  # with its own list it stands


def test_the_picker_beside_a_web_group_works_out_what_waits_and_the_brain_lives_after_each(
    web_marked,
):
    brain, stops = web_marked, []
    (folder() / "ON").touch()
    (folder() / "titles.txt").write_bytes(b"Ada\nBo\nK2\n")
    for name in ("K2", "Bo"):
        assert work_out(brain, GROUP, SENTENCE.format(name, "Ada"), [name, "Ada"]) is None
    fact("K2", HEIGHT, "yes"), fact("Bo", HEIGHT, "no"), fact("Ada", BORN, "no")
    lessons = cp._all_lessons(AFTER, small.SEED)
    cp.arrive(brain, AFTER, small.SEED, lessons)
    brain._practice_rest = lambda long=False: stops.append(len(web_records.Known().open()))
    try:
        assert cp.Picker(grown=len(lessons)).pick(brain, [AFTER], small.SEED) == AFTER
    finally:
        brain._practice_rest = None
    assert stops[:2] == [1, 0]
    assert brain._g9_marked_groups_moved([GROUP], {}) is None
    assert small.sh.teach(brain, AFTER, small.SEED).state == "SOLVED"


def test_a_later_problem_is_learned_beside_a_marked_web_group(web_marked):
    brain, held = web_marked, (small.ONE, small.TWO, GROUP)
    mark = brain._g9_actors[GROUP].factory["composite_solved"]
    assert mark["held_out_records"] == {}  # a question has no record of answers
    assert [part["ready"] for part in mark["parts"].values()] == ["web-line"] * 2

    def state(brain):
        items = growth_loop.held_items(brain, growth_problem(GROUP), small.SEED)
        said = [ask(brain._g9_actors[GROUP], *row) for row in texts()[1]]
        return [brain.held_output_record(p) for p in held], items, said

    before = state(brain)
    assert small.sh.teach(brain, AFTER, small.SEED).state == "SOLVED"
    posed = [r for r in brain.grower.ledger.events() if r.get("held_assert") is not None][-1]
    assert GROUP in posed["held_assert"]
    assert state(brain) == before and brain._g9_composite_retire_check(GROUP, {})[1] is None
    again = small._restarted(brain)
    try:
        assert again._g9_actors[GROUP].factory["composite_solved"] == mark
        assert state(again) == before
    finally:
        again.close()
