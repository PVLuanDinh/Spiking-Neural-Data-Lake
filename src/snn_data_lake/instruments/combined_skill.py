"""combined_skill -- a night builds a new skill out of two old ones.

When the answers of exactly one pair of solved problems explain every lesson of a new problem, the brain gets
the group of neurons that hears those two answers (growth/pairs_group.py) and not new neurons that hear words.
Order: the pair is looked for, the group is tried beside the brain on hand-placed neurons, and only a try that
passes the new problem's exam is born, taught the same lessons, examined again, marked and called solved. So a
failed try leaves one row and no neuron, and the problem is grown as before.

A counting program finds the pair, not the neurons: say so in every claim. Practice rules used here: 25 rounds
of lessons once, at most 2 exam texts wrong (old-answers-PRACTICE-PLAN-1227-r2.md, signed by A and B).

A build that was stopped is finished by the next night: the row written before the first birth holds what
`grow_pairs` needs. One that `grow_pairs` refuses by name stops practice.

Off by default, throwaway homes only: `shared_home.night_practice(..., combine=True)`. Expires 2027-02-28."""

import copy
import itertools
from types import SimpleNamespace

from snn_data_lake.growth.growth_loop import SEED_BLOCK, held_items, practice_rest
from snn_data_lake.growth.pairs_group import grow_pairs, pairs_factory
from snn_data_lake.readout import posed_problem as pp
from snn_data_lake.readout import taught_problems as tp
from snn_data_lake.readout.posed_problem import retention_digest

TRY_KIND = "combined_try"  # nothing to build: the pair, or none, and its wrong exam answers
BUILD_KIND, WRONG = pp.COMBINED_BUILD_KIND, pp.COMBINED_WRONG  # the brain reads them too


def pair_of(said, labels):
    """The one pair of `said` ({problem: its answers to the lessons}) that explains all `labels`, or None:
    no case of two answers has two labels, no other pair is left, and all four cases were seen."""
    left = []
    for pair in itertools.combinations(sorted(said), 2):
        table = {}
        cases = zip(*(said[p] for p in pair), strict=True)
        if all(table.setdefault(c, y) == y for c, y in zip(cases, labels, strict=True)):
            left.append((pair, len(table)))
    return left[0][0] if len(left) == 1 and left[0][1] == 4 else None


def _bare(text):
    return [[text, "probe", None]]


def _masks(actor):
    return {
        "neuron_mask": [True] * len(actor.reader.learner.neurons),
        "return_mask": [True] * len(actor.port.rows),
        "return_neutered": False,
    }


def _lessons(problem_id, seed):
    return [turn for epoch in _epochs(problem_id, seed) for (turn,) in epoch]


def _epochs(problem_id, seed):
    return tp.GS_PROBLEMS[problem_id].teach_epochs(seed, tp.GS_FIT_EPOCHS)


def _exam(problem_id, seed):
    """[(text, right answer)]"""
    problem = tp.GS_PROBLEMS[problem_id]
    return [
        (tp.combo_text(tp.GS, i), problem.label(seed, i)) for i in problem.items(seed, "validation")
    ]


def _heard(brain, part, texts):
    """{text: the solved problem's own answer}, learning off."""
    out = {}
    for text in texts:
        with brain._r2_lock:
            out[text] = brain._g9_actors[part].read_held(_bare(text))
        practice_rest(brain)
    return out


def _start(brain, problem_id, seed, parts):
    """What `grow_pairs` is given: the group's reader without neurons, with the fields that the brain's own
    readers carry (one brain, one reader rate and one trace rule)."""
    from snn_data_lake.instruments.shared_home import _start_factory

    bound, later = brain._g9_actors[parts[0]].factory, ("engine_binding", *pp.POST_BIND_MARKS)
    factory = {k: copy.deepcopy(v) for k, v in bound.items() if k not in later}
    factory |= _start_factory(brain, problem_id, seed)[0]
    sources = [*factory["labels"], *pp.composite_sources(parts, factory["labels"])]
    return factory | {
        "composite": {"parts": list(parts), "offsets": list(pp.COMPOSITE_OFFSETS)},
        "source_signs": dict.fromkeys(sources, 1),
    }


def _tried(brain, start, seed, heard):
    """Wrong exam answers of the group, built and taught beside the brain. Nothing is written."""
    problem_id, parts = start["problem_id"], start["composite"]["parts"]
    actor = pp.PosedActor(pairs_factory(brain, start), {}, brain._reservoir_of)
    for n, turn in enumerate(_lessons(problem_id, seed)):
        arrive = zip(parts, pp.COMPOSITE_OFFSETS, strict=True)
        actor.effect(
            {
                "op": "teach",
                "problem_id": problem_id,
                "turns": [[turn.text, turn.role, turn.label]],
                "shifted_label": None,
                **_masks(actor),
                "delivered": [[f"{p}:{heard[p][turn.text]}", at] for p, at in arrive],
                "part_events": ["a", "b"],
                "part_solved": [True, True],
            },
            event_id=f"0-{n}",
        )
        practice_rest(brain)
    exam = _exam(problem_id, seed)
    said = [_heard(brain, p, [text for text, _ in exam]) for p in parts]
    wrong = 0
    for text, right in exam:
        wrong += actor.read_held(_bare(text), parts=[s[text] for s in said]) != right
        practice_rest(brain)
    return wrong


def _look(brain, problem_id, seed):
    """Try a group for `problem_id`. The row that says what was found: a BUILD_KIND one, with the group's start,
    when it is worth building."""
    recipes = [
        p
        for p, actor in brain._g9_actors.items()
        if p in tp.GS_PROBLEMS
        and actor.reader.solved is not None
        and "composite" not in actor.factory  # it needs its parts' answers
    ]
    right = {turn.text: turn.label for (turn,) in next(iter(_epochs(problem_id, seed)))}
    heard = {p: _heard(brain, p, right) for p in recipes} if len(recipes) > 1 else {}
    parts = pair_of({p: list(h.values()) for p, h in heard.items()}, list(right.values()))
    start = parts and _start(brain, problem_id, seed, parts)
    wrong = _tried(brain, start, seed, heard) if start else None
    row = {
        "kind": TRY_KIND,
        "problem_id": problem_id,
        "parts": parts and list(parts),
        "lessons": len(right),
        "wrong": wrong,
    }
    if start and wrong <= WRONG:  # one row, so no stop can lose a passed try
        row |= {"kind": BUILD_KIND, "start": start}
    brain.grower.ledger.record_event(row)
    return row


def _open(ledger, problem_id, seed):
    from snn_data_lake.growth.grower import taught_values

    before = ledger.values
    ledger.values = (
        taught_values()
    )  # as pose_taught sets it: a shared problem opens at the first budget
    try:
        ledger.open_problem(problem_id, tp.GS_PROBLEMS[problem_id].n_teach_codes(seed), exam=True)
    finally:
        ledger.values = before


def _teach(brain, problem_id, seed):
    """The lessons that are not taught yet. Each part reads a text once and the lessons name those answers."""
    actor = brain._g9_actors[problem_id]
    parts, events = actor.factory["composite"]["parts"], {}
    for turn in _lessons(problem_id, seed)[actor.teaches :]:
        if turn.text not in events:
            events[turn.text] = []
            for part in parts:
                own = brain._g9_actors[part]
                brain.read_part_d_episode(part, [tp.Turn(turn.text, "probe", None)], **_masks(own))
                events[turn.text].append(own.last_event_id)
        said = {"part_events": events[turn.text], **_masks(actor)}
        brain.learn_part_d_episode(problem_id, [turn], **said)
        practice_rest(brain)


def _snapshot(brain, problem_id, seed):
    """The row a grown problem gets at its solve: which taught texts it has right. Later checks compare with it."""
    learner = SimpleNamespace(
        segment=brain._g9_actors[problem_id].segment_units(),
        held_digest=lambda: retention_digest(brain, problem_id),
        held_read=lambda: held_items(brain, tp.GS_PROBLEMS[problem_id], seed),
    )
    brain.grower._solve_snapshot(
        SimpleNamespace(learner=learner, problem_id=problem_id), "combined skill"
    )


def begun(ledger):
    """The problems whose group was begun, isn't solved yet and wasn't ended for good."""
    rows = [r["problem_id"] for r in ledger.events() if r.get("kind") == BUILD_KIND]
    known = ledger.problem_ids()
    return [
        p
        for p in rows
        if p not in known or not (ledger.ledger(p).state == "SOLVED" or ledger.run_ended(p))
    ]


def combine(brain, problem_id, seed):
    """Build the group for `problem_id`, or finish one. False: there is none to build, grow as before."""
    ledger = brain.grower.ledger
    rows = [r for r in ledger.events() if r.get("problem_id") == problem_id]
    if problem_id in ledger.problem_ids() and (
        ledger.ledger(problem_id).state == "SOLVED" or ledger.run_ended(problem_id)
    ):
        return False
    looked = [r for r in rows if r.get("kind") in (TRY_KIND, BUILD_KIND)]
    if not looked:
        problem = tp.GS_PROBLEMS[problem_id]
        every = tp.Problem._items(problem, seed, "teach")
        if len(problem.items(seed, "teach")) < len(every):  # picked with part of its lessons
            return False  # a group doesn't keep which ones, so a new process would read them all
        if brain.grower.solo_refusal(brain, problem_id):  # growth refuses it by name
            return False
        looked = [_look(brain, problem_id, seed)]
    if looked[0]["kind"] == TRY_KIND:
        return False
    start = looked[0]["start"]
    if problem_id not in brain._g9_actors:
        if problem_id not in ledger.problem_ids():
            _open(ledger, problem_id, seed)
        low, high = (
            SEED_BLOCK  # `grow_pairs` adds the batch's number; the place is this brain's own seed
        )
        grow_pairs(brain, start, low + (seed - low - ledger.next_batch_id()) % (high - low))
        practice_rest(brain, long=True)
    actor = brain._g9_actors[problem_id]
    if actor.reader.solved is None:
        _teach(brain, problem_id, seed)
        wrong = 0
        for text, right in _exam(problem_id, seed):
            wrong += brain.compose_held_read(problem_id, [_bare(text)] * 2, _bare(text)) != right
            practice_rest(brain)
        if wrong > WRONG:  # no unmarked group in a brain that goes on learning
            raise RuntimeError(f"COMBINED_FAILED: {problem_id} passed its try, then {wrong} wrong")
        brain._g9_apply_source({"op": "solved", "problem_id": problem_id})
    _snapshot(brain, problem_id, seed)
    ledger.set_state(problem_id, "SOLVED")
    return True


def main():
    a, b = [0, 0, 1, 1], [0, 1, 0, 1]
    assert pair_of({"a": a, "b": b}, [0, 0, 0, 1]) == ("a", "b")
    assert pair_of({"a": a, "b": a}, [0, 0, 0, 1]) is None
    print("self-check OK: one pair of old answers that explains every lesson is found, none is not")


if __name__ == "__main__":
    main()
