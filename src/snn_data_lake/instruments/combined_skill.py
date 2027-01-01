"""combined_skill -- a night builds a new skill out of two old ones.

When the answers of exactly one pair of solved problems explain every lesson of a new problem, the brain gets
the group of neurons that hears those two answers (growth/pairs_group.py) and not new neurons that hear words.
Order: the pair is looked for, the group is tried beside the brain on hand-placed neurons, and only a try that
passes the new problem's exam is born, taught the same lessons, examined again, marked and called solved. So a
failed try leaves one row and no neuron, and the problem is grown as before. One that failed on part of the lessons
(`Picker(apart=48)`) is made once more when the problem has all of them.

A counting program finds the pair, not the neurons: say so in every claim. Practice rules used here: 25 rounds
of lessons once, at most 2 exam texts wrong (old-answers-PRACTICE-PLAN-1227-r2.md, signed by A and B).

A build that was stopped is finished by the next night: the row written before the first birth holds what
`grow_pairs` needs. One that `grow_pairs` refuses by name stops practice.

Off by default, throwaway homes only: `shared_home.night_practice(..., combine=True)`. Ends: dormancy_gate.py."""

import copy
import itertools
from types import SimpleNamespace

from snn_data_lake.growth.growth_loop import SEED_BLOCK, held_items, practice_rest
from snn_data_lake.growth.pairs_group import grow_pairs, pairs_factory
from snn_data_lake.readout import own_lessons
from snn_data_lake.readout import posed_problem as pp
from snn_data_lake.readout import taught_problems as tp
from snn_data_lake.readout.posed_problem import retention_digest

TRY_KIND = "combined_try"  # nothing to build: the pair, or none, and its wrong exam answers
BUILD_KIND, WRONG = pp.COMBINED_BUILD_KIND, pp.COMBINED_WRONG  # the brain reads them too
FOUND_KIND = own_lessons.STEPS_KIND  # the steps to learn first (`hidden_step`), then a second look


def pair_of(said, labels):
    """The one pair of `said` ({problem: its answers to the lessons}) that explains all `labels`, or None:
    no case of two answers has two labels, no other pair is left, and all four cases were seen. Of old problems that
    answer every lesson alike only the first counts. One that explains all labels alone goes with the first
    other that shows all four cases: nothing is grown for what the brain knows (dated 2026-12-29)."""
    old, left = {}, []
    for p in sorted(said):
        old.setdefault(tuple(said[p]), p)
    for one, two in itertools.combinations(old, 2):
        if cases := _explains(zip(one, two, strict=True), labels):
            left.append(((old[one], old[two]), cases))
    full = [pair for pair, cases in left if cases == 4]
    if alone := [p for heard, p in old.items() if _explains(heard, labels) == len({*labels})]:
        return next((pair for pair in full if alone[0] in pair), None)
    return full[0] if len(left) == len(full) == 1 else None


def _explains(cases, labels):
    """How many cases there are, when none of them has two labels."""
    table = {}
    fits = all(table.setdefault(c, y) == y for c, y in zip(cases, labels, strict=True))
    return fits and len(table)


def _bare(text):
    return [[text, "probe", None]]


def _masks(actor):
    return {
        "neuron_mask": [True] * len(actor.reader.learner.neurons),
        "return_mask": [True] * len(actor.port.rows),
        "return_neutered": False,
    }


def _problem(start):
    """The problem of a group with the lessons it was picked with, whatever this process holds of it."""
    problem, kept = (
        copy.copy(tp.GS_PROBLEMS[start["problem_id"]]),
        start["composite"].get("lessons"),
    )
    vars(problem).pop("_items", None)  # what a picker narrowed
    if kept:
        texts, every = {ep[0][0] for ep in kept}, problem._items
        problem._items = lambda seed, split, *more: tuple(
            i
            for i in every(seed, split, *more)
            if split != "teach" or tp.combo_text(tp.GS, i) in texts
        )
    return problem


def _lessons(start):
    epochs = _problem(start).teach_epochs(start["seed"], tp.GS_FIT_EPOCHS)
    return [turn for epoch in epochs for (turn,) in epoch]


def _first(problem_id, seed):
    (epoch,) = tp.GS_PROBLEMS[problem_id].teach_epochs(seed, 1)
    return epoch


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
    first, kept = _first(problem_id, seed), {}
    if len(first) < len(tp.Problem._items(tp.GS_PROBLEMS[problem_id], seed, "teach")):
        # picked with part of its lessons: a new process knows only from here which
        kept["lessons"] = [[[turn.text, turn.role, turn.label]] for (turn,) in first]
    return factory | {
        "composite": {"parts": list(parts), "offsets": list(pp.COMPOSITE_OFFSETS), **kept},
        "source_signs": dict.fromkeys(sources, 1),
    }


def _tried(brain, start, seed, heard):
    """Wrong exam answers of the group, built and taught beside the brain. Nothing is written."""
    problem_id, parts = start["problem_id"], start["composite"]["parts"]
    actor = pp.PosedActor(pairs_factory(brain, start), {}, brain._reservoir_of)
    for n, turn in enumerate(_lessons(start)):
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


def recipes(brain):
    """The solved problems whose answers a group can hear."""
    return [
        p
        for p, actor in brain._g9_actors.items()
        if p in tp.GS_PROBLEMS
        and actor.reader.solved is not None
        and "composite" not in actor.factory  # it needs its parts' answers
    ]


def late(ledger, steps):
    """Which of `steps` are a second try: the same step was missed before in another slot, and both are asked the
    same exam texts. Said wherever such a step is used (reviewer B, 2026-12-30)."""
    opened = {p: n for n, p in enumerate(ledger.problem_ids())}
    # ever, not now: a fresh budget sets a missed problem back to OPEN (reviewer D)
    ended = lambda p: {r["state"] for r in ledger._problem_rows(p) if r["op"] == "state"}  # noqa: E731
    missed = [
        p
        for p in opened
        if ended(p) - {"SOLVED", "OPEN"}
        and p not in own_lessons.OWN  # their names don't say the rule
    ]
    rule = lambda step: step.split(".")[2:]  # noqa: E731
    out = []
    for step in steps or ():
        before = opened.get(step, len(opened))  # one that was missed after it says nothing about it
        if any(opened[m] < before and rule(m) == rule(step) for m in missed):
            out.append(step)
    return {"second_try": out} if out else {}


def _look(brain, problem_id, seed):
    """Try a group for `problem_id`. The row that says what was found: a BUILD_KIND one, with the group's start,
    when it is worth building."""
    old = recipes(brain)
    right = {turn.text: turn.label for (turn,) in _first(problem_id, seed)}
    heard = {p: _heard(brain, p, right) for p in old} if len(old) > 1 else {}
    parts = pair_of({p: list(h.values()) for p, h in heard.items()}, list(right.values()))
    start = parts and _start(brain, problem_id, seed, parts)
    wrong = _tried(brain, start, seed, heard) if start else None
    row = {
        "kind": TRY_KIND,
        "problem_id": problem_id,
        "parts": parts and list(parts),
        "lessons": len(right),
        "wrong": wrong,
        **late(brain.grower.ledger, parts),
    }
    if start and wrong <= WRONG:  # one row, so no stop can lose a passed try
        row |= {"kind": BUILD_KIND, "start": start}
    brain.grower.ledger.record_event(row)
    return row


def _open(ledger, start):
    from snn_data_lake.growth.grower import taught_values

    before = ledger.values
    ledger.values = (
        taught_values()
    )  # as pose_taught sets it: a shared problem opens at the first budget
    try:
        n_codes = _problem(start).n_teach_codes(start["seed"])
        ledger.open_problem(start["problem_id"], n_codes, exam=True)
    finally:
        ledger.values = before


def _teach(brain, start):
    """The lessons that are not taught yet. Each part reads a text once and the lessons name those answers."""
    problem_id = start["problem_id"]
    actor = brain._g9_actors[problem_id]
    parts, events = actor.factory["composite"]["parts"], {}
    for turn in _lessons(start)[actor.teaches :]:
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
    from snn_data_lake.instruments.shared_home import old_whole

    ledger = brain.grower.ledger
    rows = [r for r in ledger.events() if r.get("problem_id") == problem_id]
    if problem_id in ledger.problem_ids() and (
        ledger.ledger(problem_id).state == "SOLVED" or ledger.run_ended(problem_id)
    ):
        return False
    looks = [r for r in rows if r.get("kind") in (TRY_KIND, BUILD_KIND, FOUND_KIND)]
    look = looks[-1] if looks else None
    if (
        look is None
        or (
            look["kind"] == FOUND_KIND
            and look["steps"]
            and all(
                p in brain._g9_actors and ledger.ledger(p).state == "SOLVED" for p in look["steps"]
            )
        )
        # it failed on fewer lessons than the problem has now: once more before it is grown whole
        or (look["kind"] == TRY_KIND and look["lessons"] < len(_first(problem_id, seed)))
    ):
        if brain.grower.solo_refusal(brain, problem_id):  # growth refuses it by name
            return False
        old_whole(brain, recipes(brain))  # the look asks them, and its row is final (D 2026-12-29)
        look = _look(brain, problem_id, seed)
    if look["kind"] != BUILD_KIND:
        return False
    start = look["start"]
    if problem_id not in brain._g9_actors:
        if problem_id not in ledger.problem_ids():
            _open(ledger, start)
        low, high = (
            SEED_BLOCK  # `grow_pairs` adds the batch's number; the place is this brain's own seed
        )
        grow_pairs(brain, start, low + (seed - low - ledger.next_batch_id()) % (high - low))
        practice_rest(brain, long=True)
    actor = brain._g9_actors[problem_id]
    if actor.reader.solved is None:
        _teach(brain, start)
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
