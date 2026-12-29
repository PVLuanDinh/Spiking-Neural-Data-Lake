"""hidden_step -- a night takes a hard problem apart into two simple ones.

When no idea of the picker's explains a new problem (`curiosity_pick.beyond_luck`: one step, a held recipe with one
step, two held recipes), its lessons may still hide two simple steps that the brain has not learned yet: one letter
word with an even split of one place's six words. If exactly one rule made of two such steps explains every lesson,
the steps are taught first, one a night, each as an ordinary problem in a free slot of the closed list with that
slot's own lessons. Then the pair look is made again and the group that hears both answers is built
(`combined_skill`). When a step isn't learned, or none is found, the problem is grown whole, as before.

A counting program finds the steps, not the neurons: say so in every claim, with that program's own number beside
it. It is told which steps can exist (`STEPS`). It never reads an exam text. The steps' lessons are the brain's own:
nobody gave their answers, they follow from the rule that was found, and the ledger's FOUND_KIND row names them. So a
step's exam shows only that its neurons learned that step; only the problem's own exam says that the step was right.
A step is never counted as a solved problem of a list.

Off by default, throwaway homes only: `shared_home.night_practice(..., combine=True, hidden=True)`.
Expires 2027-02-28 (hidden-step-DESIGN-1229.md)."""

import itertools

from snn_data_lake.instruments.combined_skill import FOUND_KIND, _heard, recipes
from snn_data_lake.instruments.curiosity_pick import beyond_luck
from snn_data_lake.readout import taught_problems as tp

#: every one-step rule of the closed list: p or q, a place, a split
STEPS = tuple(itertools.product("pq", range(3), range(len(tp.GS_SPLITS))))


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
    pairs, names = [] if known else find(lessons), []
    if pairs:
        rows = [r for r in ledger.events() if r.get("kind") == FOUND_KIND]
        taken = {*listed, *ledger.problem_ids(), problem_id, *(s for r in rows for s in r["steps"])}
        taken = {p.split(".")[1] for p in taken if p.startswith(f"{tp.GS}.")}  # not "percept"
        # from the last slot down: a later list begins at the first
        free = iter([f"t{n}" for n in reversed(range(tp.GS_TRIES)) if f"t{n}" not in taken])
        for step in pairs[0]:
            answers = [says(step, i) for i in items]
            name = next((p for p, h in held.items() if h == answers), None)
            if name is None and (slot := next(free, None)) is not None:
                kind, place, split = step
                name = f"{tp.GS}.{slot}.{kind}{place + 3}.{split}"
            names.append(name)
    row = {
        "kind": FOUND_KIND,
        "problem_id": problem_id,
        "steps": names if None not in names else [],  # no free slot: nothing to teach
        "lessons": len(lessons),
        "pairs": len(pairs),
    }
    ledger.record_event(row)
    return row


def next_step(brain, problem_id, seed, listed):
    """The step to teach before `problem_id`, or None: no step was found, one was not learned, or both are."""
    ledger = brain.grower.ledger
    rows = [r for r in ledger.events() if r.get("kind") == FOUND_KIND]
    row = next((r for r in rows if r["problem_id"] == problem_id), None)
    if row is None:
        if brain.grower.solo_refusal(brain, problem_id):  # growth refuses it by name
            return None
        row = _look(brain, problem_id, seed, listed)
    known = ledger.problem_ids()
    if any(s in known and ledger.ledger(s).state != "SOLVED" for s in row["steps"]):
        return None
    step = next((s for s in row["steps"] if s not in known), None)
    if step is None or brain.grower.solo_refusal(brain, step):  # as for the problem itself
        return None
    # another brain's picker in this process may have left it with few lessons
    vars(tp.GS_PROBLEMS[step]).pop("_items", None)
    return step


def main():
    texts = tp.combo_items(tp.GS_COMBOS)
    one, two = ("p", 0, 3), ("q", 2, 7)
    for joined in (min, max, int.__xor__):
        pairs = find([(i, joined(says(one, i), says(two, i))) for i in texts])
        assert (one, two) in pairs and len(pairs) == (2 if joined is int.__xor__ else 1)
    assert not find([(i, sum(i) % 2) for i in texts])
    print("self-check OK: two hidden steps are found when one rule explains every lesson")


if __name__ == "__main__":
    main()
