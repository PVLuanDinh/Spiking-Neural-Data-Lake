"""hidden_step -- a night takes a hard problem apart into two simple ones.

When no idea of the picker's explains a new problem (`curiosity_pick.beyond_luck`: one step, a held recipe with one
step, two held recipes), its lessons may still hide two simple steps that the brain has not learned yet: one letter
word with an even split of one place's six words. If exactly one rule made of two such steps explains every lesson,
the steps are taught first, one a night, each as an ordinary problem in a free slot of the closed list with that
slot's own lessons. Then the pair look is made again and the group that hears both answers is built
(`combined_skill`). A step that was missed is taught once more in the next free slot, once for each problem
(second-chance-LINE-1230.md). When that is missed too, or no step is found, the problem is grown whole, as before.

A counting program finds the steps, not the neurons: say so in every claim, with that program's own number beside
it. It is told which steps can exist (`STEPS`). It never reads an exam text. The steps' lessons are the brain's own:
nobody gave their answers, they follow from the rule that was found, and the ledger's FOUND_KIND row names them. So a
step's exam shows only that its neurons learned that step; only the problem's own exam says that the step was right.
A step is never counted as a solved problem of a list. A later list must leave out the slots that the ledger
holds: one slot, one problem.

`Picker(apart=48)`: a listed problem is taken apart from so many lessons on (`early`), when neither step is known yet.
It stays on the list meanwhile and gets more lessons; its group is built like any pair of old answers, on the lessons
that came by then. When a step or the group fails, it waits for all its lessons and is grown whole then.
`Picker(apart=48, one_new=True)`: also when an old answer is one of the two steps, instead of growing the whole. Then
only the other step is learned.

Off by default, throwaway homes only: `shared_home.night_practice(..., combine=True, hidden=True)`.
Ends: dormancy_gate.py. Design: hidden-step-DESIGN-1229.md."""

import itertools
import math

from snn_data_lake.instruments.combined_skill import (
    BUILD_KIND,
    FOUND_KIND,
    TRY_KIND,
    _heard,
    late,
    recipes,
)
from snn_data_lake.instruments.curiosity_pick import _all_lessons, beyond_luck
from snn_data_lake.readout import own_lessons
from snn_data_lake.readout import taught_problems as tp

#: every one-step rule of the closed list: p or q, a place, a split
STEPS = tuple(itertools.product("pq", range(3), range(len(tp.GS_SPLITS))))
#: what two of them and their table cost, in lessons (`beyond_luck`)
COST = 4 + math.log2(math.comb(len(STEPS), 2))


def says(step, item):
    return tp._gs_label(*step)(*item)


def find(lessons):
    """The pairs of STEPS that explain all `lessons` ((item, 0 or 1), ...) with all four cases seen, when they are one
    rule: all say the same about every text. Else none. "Exactly one of the two" has two such pairs, both right.
    None either where a single step explains them: beside it any other would do."""
    said = {step: [says(step, item) for item, _ in lessons] for step in STEPS}
    left, rules, labels = [], set(), [y for _, y in lessons]
    if any(len(set(zip(h, labels, strict=True))) < 3 for h in said.values()):
        return []
    for pair in itertools.combinations(STEPS, 2):
        table, cells = {}, zip(*(said[step] for step in pair), strict=True)
        if all(table.setdefault(c, y) == y for c, (_, y) in zip(cells, lessons, strict=True)):
            if len(table) == 4:
                left.append(pair)
                one, two = (tp._gs_label(*step) for step in pair)
                rules.add(tuple(table[one(*i), two(*i)] for i in tp.combo_items(tp.GS_COMBOS)))
    return left if len(rules) == 1 else []


def _slots(problems):
    """The slots that `problems` take: one slot, one problem."""
    return {p.split(".")[1] for p in problems if p.startswith(f"{tp.GS}.")}  # not "percept"


def _found(ledger):
    return [r for r in ledger.events() if r.get("kind") == FOUND_KIND]


def free_slots(ledger, problem_id, listed):
    """From the last down: a later list begins at the first."""
    taken = _slots({*listed, *ledger.problem_ids(), problem_id})
    taken |= _slots({s for r in _found(ledger) for s in r["steps"]})
    taken |= _slots(own_lessons.named(ledger.events()))  # also one that isn't whole yet (B)
    return [f"t{n}" for n in reversed(range(tp.GS_TRIES)) if f"t{n}" not in taken]


def names(pair, items, held, free):
    """The problems that teach the two steps of `pair`: one of `held` {problem: its answers to `items`} that says the
    step's answer to each, else a new one in a slot of `free`, or None where there is no more."""
    names, free = [], iter(free)
    for step in pair:
        answers = [says(step, i) for i in items]
        name = next((p for p, h in held.items() if h == answers), None)
        if name is None and (slot := next(free, None)) is not None:
            kind, place, split = step
            name = f"{tp.GS}.{slot}.{kind}{place + 3}.{split}"
        names.append(name)
    return names


def _look(brain, problem_id, seed, listed):
    """The row that names the two problems to combine for `problem_id`, or none. One that the brain holds is named
    when it says the step's answer to every lesson."""
    problem, ledger = tp.GS_PROBLEMS[problem_id], brain.grower.ledger
    items = problem.items(seed, "teach")
    lessons = [(i, tp.LABELS.index(problem.label(seed, i))) for i in items]
    texts = [tp.combo_text(tp.GS, i) for i in items]
    held = {p: list(_heard(brain, p, texts).values()) for p in recipes(brain)}
    held = {p: [tp.LABELS.index(a) for a in h] for p, h in held.items() if {*h} <= {*tp.LABELS}}
    known = beyond_luck(lessons, list(held.values()), grown=0) is not None
    pairs, steps = [] if known else find(lessons), []
    if pairs:
        steps = names(pairs[0], items, held, free_slots(ledger, problem_id, listed))
    if None in steps:  # no free slot: nothing to teach
        steps = []
    row = {
        "kind": FOUND_KIND,
        "problem_id": problem_id,
        "steps": steps,
        "lessons": len(lessons),
        "pairs": len(pairs),
        **late(ledger, steps),
    }
    ledger.record_event(row)
    return row


def _latest(ledger):
    """{problem: its last row}: a second try of a missed step has a row of its own."""
    return {r["problem_id"]: r for r in _found(ledger)}


def _second_try(ledger, row, missed, listed):
    """The row that teaches the step `missed` once more, in the next free slot: with that slot's own lessons, but
    asked the same exam texts. None: it had its second try, or no slot is free."""
    from snn_data_lake.instruments.shared_home import _over

    free = free_slots(ledger, row["problem_id"], listed)
    if "again" in row or not free or not _over(ledger, missed):
        return None
    step = ".".join([tp.GS, free[0], *missed.split(".")[2:]])
    steps = [step if s == missed else s for s in row["steps"]]
    row = {**row, "steps": steps, "again": {missed: step}, **late(ledger, steps)}
    ledger.record_event(row)
    return row


def missed(ledger):
    """What came of each second try and of its problem. Only tests call it: it goes in the first batch after 33, by
    2027-03-31 (B); the rows stay on the ledger. A share of learned steps counts first tries only (B)."""
    known = ledger.problem_ids()
    built = {r["problem_id"] for r in ledger.events() if r.get("kind") == BUILD_KIND}
    state = {p: ledger.ledger(p).state for p in known}
    return [
        {
            "problem": pid,
            "missed": first,
            "second": second,
            "learned": state.get(second) == "SOLVED",
            "group": pid in built,
            "state": state.get(pid),
        }
        for pid, row in _latest(ledger).items()
        for first, second in row.get("again", {}).items()
    ]


def _next(brain, row, listed):
    """The step of `row` to teach next, or None: one was missed twice or can't be learned, or both are."""
    ledger = brain.grower.ledger
    known = ledger.problem_ids()
    lost = [s for s in row["steps"] if s in known and ledger.ledger(s).state != "SOLVED"]
    if lost and (row := _second_try(ledger, row, lost[0], listed)) is None:
        return None
    step = next((s for s in row["steps"] if s not in known), None)
    if step is None or step not in listed and _slots([step]) & _slots(listed):
        return None  # a later list wants its slot
    if brain.grower.solo_refusal(brain, step):  # or has it
        return None
    # another brain's picker in this process may have left it with few lessons
    vars(tp.GS_PROBLEMS[step]).pop("_items", None)
    return step


def next_step(brain, problem_id, seed, listed):
    """The step to teach before `problem_id`, or None: no step was found, or `_next`."""
    row = _latest(brain.grower.ledger).get(problem_id)
    if row is None:
        if brain.grower.solo_refusal(brain, problem_id):  # growth refuses it by name
            return None
        from snn_data_lake.instruments.shared_home import old_whole

        old_whole(brain, recipes(brain))  # the look asks them, and its row is final (D 2026-12-29)
        row = _look(brain, problem_id, seed, listed)
    return _next(brain, row, listed)


def early(lessons, said, one_new=False):
    """The two steps to learn first for a problem that has only part of its lessons, or None. `said`: the solved problems'
    answers to them. No old answer may help to explain them, and none may be one of the steps, in any pair that
    is left. `one_new`: an old answer may be one of the steps, and then that pair is taken."""
    if beyond_luck(lessons, said, math.inf if one_new else 0, 0) is not None:
        return None
    pairs = find(lessons)
    old = [p for p in pairs if any([says(step, i) for i, _ in lessons] in said for step in p)]
    if old and not one_new:
        return None
    return next(iter(old or pairs), None)


def take_apart(brain, problem_id, steps, lessons, listed):
    """From here on the problems `steps` go first. The first of them that isn't learned."""
    row = {
        "kind": FOUND_KIND,
        "problem_id": problem_id,
        "steps": steps,
        "lessons": lessons,
        "early": True,
        **late(brain.grower.ledger, steps),
    }
    brain.grower.ledger.record_event(row)
    return _next(brain, row, listed)


def taken_apart(ledger):
    """{problem that was taken apart with part of its lessons: may its group be tried, or tried on?}. Not while a step
    isn't learned, nor after a group that failed: then it waits for all its lessons."""
    out = {}
    for pid, row in _latest(ledger).items():
        if row.get("early"):
            known = ledger.problem_ids()
            learned = all(s in known and ledger.ledger(s).state == "SOLVED" for s in row["steps"])
            out[pid] = learned and not _failed(ledger, pid)
    return out


def _failed(ledger, problem_id):
    return any(r.get("kind") == TRY_KIND and r["problem_id"] == problem_id for r in ledger.events())


def due(brain, listed):
    """The step to teach tonight for a problem of the list that was taken apart with part of its lessons, or None."""
    ledger = brain.grower.ledger
    rows = [r for p, r in _latest(ledger).items() if r.get("early") and p in listed]
    open_ = (r for r in rows if r["problem_id"] not in ledger.problem_ids())
    return next(filter(None, (_next(brain, r, listed) for r in open_)), None)


def waits(brain, problem_id, seed):
    """Did the group of a problem that was picked with part of its lessons fail? Then it isn't grown tonight."""
    ledger = brain.grower.ledger
    if problem_id not in taken_apart(ledger) or not _failed(ledger, problem_id):
        return False
    picked_with = tp.GS_PROBLEMS[problem_id].items(seed, "teach")
    return len(picked_with) < len(_all_lessons(problem_id, seed))


def slot_taken(ledger, listed):
    """Why this list can't be learned in this home, or None: a step, or a problem of the owner's own, took the slot
    of one of its problems."""
    for pid in listed:
        for own in own_lessons.named(ledger.events()):
            if own != pid and _slots([pid]) & _slots([own]):
                return f"LIST_SLOT: {pid}: the owner's own problem {own} has its slot"
    steps = {s for r in _found(ledger) for s in r["steps"]} & set(ledger.problem_ids())
    for pid in listed:
        for step in sorted(steps - {pid}):
            if _slots([pid]) & _slots([step]):
                return f"LIST_SLOT: {pid}: the step {step} was learned in its slot"
    return None


def main():
    texts = tp.combo_items(tp.GS_COMBOS)
    one, two = ("p", 0, 3), ("q", 2, 7)
    for joined in (min, max, int.__xor__):
        pairs = find([(i, joined(says(one, i), says(two, i))) for i in texts])
        assert (one, two) in pairs and len(pairs) == (2 if joined is int.__xor__ else 1)
    assert not find([(i, sum(i) % 2) for i in texts])
    assert not find([(i, says(one, i)) for i in texts])  # one step alone
    print("self-check OK: two hidden steps are found when one rule explains every lesson")


if __name__ == "__main__":
    main()
