"""Curiosity picks which unsolved problem the brain practises tonight, for a list of `gs.` problems whose
lessons arrive over time (curiosity-pick-DESIGN-1228-r3.md sections 2 and 3, signed by A and B). Off by
default, throwaway homes only: `shared_home.night_practice(..., picker=Picker())`.

A problem is READY when one idea misses no lesson so far, all its table cells were seen, and it explains
more than luck would. Growth starts for a READY problem that holds enough lessons, else for one that holds
all of them, else not at all that night. So the picker orders and waits. It never answers, writes no weight,
lesson or recipe, never reads an exam text, and the learner is told nothing of what it found.

Web questions go first, before the look (section 4): they have no lessons, so nothing makes one READY, and
they keep their own signed dates and limits (`web_think.look_again`). While the lookup is off, nothing happens.

A counting program does the looking, no neuron: any claim that a brain with it solves more must give that
program's own number beside it."""

import itertools
import math

from snn_data_lake.growth.growth_loop import practice_rest
from snn_data_lake.readout import taught_problems as tp
from snn_data_lake.sensorimotor import web_think

LESSON_KIND = "list_lesson"  # a problem's lessons that arrived together, in their order
LOOK_KIND = "curiosity_look"  # an evening's look: what it found, and the problem it named
#: Lessons a grown step waits for. Measured on eight practice brains with one-step problems (A and B, 2026-12-28): 7 of 8
#: right at 96, 6 of 8 at 64, 8 of 8 at 128. 96 met the bar set before; nobody showed that it is enough, and for two-step
#: problems and fuller brains it is an assumption. Back to 128 if 3 of the first 8 one-step tries at 96 to 127 lessons fail.
GROWN = 96
#: the word pairs one simple step can hear: p or q with one of the three six-word places
STEPS = tuple(itertools.product((0, 1), (2, 3, 4)))


def _table(rows, cells):
    """True when no cell of `rows` (cell, label) has two labels and all `cells` of them were seen."""
    seen = {}
    return all(seen.setdefault(c, y) == y for c, y in rows) and len(seen) == cells


def _one_step(lessons):
    return any(_table([((i[w], i[r]), y) for i, y in lessons], 12) for w, r in STEPS)


def beyond_luck(lessons, recipes, grown=GROWN, combined=None):
    """How many of `lessons` ((item, 0 or 1), ...) the best idea explains beyond luck, or None when no idea
    fits them all or none that fits has enough. `recipes`: for each held recipe its answers to the lessons.
    `combined`: the lessons two held recipes need; None: as many as a grown step, since growth is all that
    `shared_home.teach` has."""
    n, held, ideas = len(lessons), len(recipes), []
    if n >= grown:
        if _one_step(lessons):
            ideas.append(12 + math.log2(6))
        for said in recipes:
            both = [(i, y, a) for (i, y), a in zip(lessons, said, strict=True)]
            one_of_them = _one_step([(i, y ^ a) for i, y, a in both])
            if one_of_them or (
                not any(y for _, y, a in both if not a)
                and _one_step([(i, y) for i, y, a in both if a])
            ):
                ideas.append(12 + math.log2(12 * held))
                break  # each costs the same
    if n >= (grown if combined is None else combined):
        labels = [y for _, y in lessons]
        for a, b in itertools.combinations(recipes, 2):
            if _table(zip(zip(a, b, strict=True), labels, strict=True), 4):
                ideas.append(4 + math.log2(held * (held - 1) / 2))
                break
    return n - min(ideas) if ideas else None


def choose(looks):
    """(the place on the list, why) of the problem to grow for, or None. `looks`: (lessons beyond luck or
    None, holds all its lessons) for each problem not yet tried, by its place."""
    ready = [(bits, -place) for place, (bits, _) in looks.items() if bits is not None and bits > 0]
    if ready:
        return -max(ready)[1], "ready"
    full = [place for place, (_, every) in looks.items() if every]
    return (min(full), "all lessons") if full else None


def _rows(ledger, kind):
    return [r for r in ledger.events() if r.get("kind") == kind]


def _arrived(ledger):
    """{problem: its lessons' items so far, in the order they came}."""
    out = {}
    for row in _rows(ledger, LESSON_KIND):
        out.setdefault(row["problem_id"], []).extend(map(tuple, row["items"]))
    return out


def _all_lessons(problem_id, seed):
    """Every lesson the problem can get. Read past `Picker.hold`, which narrows the problem's own."""
    return tp.Problem._items(tp.GS_PROBLEMS[problem_id], seed, "teach")


def arrive(brain, problem_id, seed, items):
    """`items` are lessons of the problem from now on. One that is there already changes nothing; one that
    comes after the problem was picked is kept, and not taught. How many are new."""
    items = list(dict.fromkeys(map(tuple, items)))
    if strange := set(items) - set(_all_lessons(problem_id, seed)):
        raise ValueError(f"LIST_LESSON: not lessons of {problem_id}: {sorted(strange)}")
    ledger = brain.grower.ledger
    with brain._r2_lock:  # a chat line may bring one
        have = _arrived(ledger).get(problem_id, ())
        new = [list(i) for i in items if i not in have]
        if new:
            ledger.record_event({"kind": LESSON_KIND, "problem_id": problem_id, "items": new})
    return len(new)


class Picker:
    """One brain's picker. `grown`, `combined`: `beyond_luck`. `apart`: from how many lessons on a problem that no
    idea fits may be taken apart into two new steps (`hidden_step`, dated 2026-12-29); its group needs as many.
    None: only with all its lessons (this way goes by 2027-03-31: A and B). `one_new`, with `apart`: so is one made
    of an old recipe and one new step, also with all its lessons, and only the new step is learned (P3: off; ends
    with this module, dormancy_gate.py).
    What it keeps saves reads and is rebuilt after a restart; what counts is on the ledger."""

    def __init__(self, grown=GROWN, combined=None, apart=None, one_new=False):
        if one_new and apart is None:
            raise ValueError("ONE_NEW_ALONE: say from how many lessons on, apart=48")
        self.grown, self.combined, self.apart, self.one_new = grown, combined, apart, one_new
        self._said, self._found = {}, {}

    def hold(self, brain, problems, seed):
        """Each problem that was picked keeps the lessons it had then, also after a restart, and may be
        taught no others. The picked problems, oldest first: one whose night was cut short goes on."""
        for pid in problems:  # a list some order of which would end a problem unlearned for good
            if why := tp.solo_home([p for p in problems if p != pid], pid):
                raise ValueError(f"LIST_ORDER: {why}")
        ledger = brain.grower.ledger
        lessons = _arrived(ledger)
        picked = {
            r["problem_id"]: r["lessons"] for r in _rows(ledger, LOOK_KIND) if r["problem_id"]
        }
        if self.apart is not None:  # a group failed on part of its lessons: it waits for the rest
            for pid, on in self._taken_apart(ledger).items():
                if not on and picked.get(pid, math.inf) < len(_all_lessons(pid, seed)):
                    del picked[pid]
        for pid in {*problems, *picked}:
            vars(tp.GS_PROBLEMS[pid]).pop("_items", None)
            if pid in picked:
                self._narrow(tp.GS_PROBLEMS[pid], lessons[pid][: picked[pid]], seed)
        return list(picked)

    @staticmethod
    def _taken_apart(ledger):
        from snn_data_lake.instruments.hidden_step import taken_apart

        return taken_apart(ledger)

    @staticmethod
    def _narrow(problem, items, seed):
        every, may = problem._items, frozenset(items)
        if len(may) < len(every(seed, "teach")):  # growth takes the listed object and no other
            problem._items = lambda seed, split, *more: tuple(
                i for i in every(seed, split, *more) if split != "teach" or i in may
            )

    def pick(self, brain, problems, seed):
        """Web questions first. Then look at every problem of the list that was not tried yet, write down
        what was found, and name the one to teach tonight, or None. With `apart` that may be the first step
        of one, which is not picked then: it goes on getting lessons."""
        from snn_data_lake.instruments import hidden_step
        from snn_data_lake.instruments.shared_home import old_whole

        self.web_first(brain)
        ledger = brain.grower.ledger
        lessons, tried = _arrived(ledger), set(ledger.problem_ids())
        recipes = [  # with its corrections counted: a corrected one is asked again
            (pid, len(actor.factory.get("corrections", ())))
            for pid, actor in brain._g9_actors.items()
            if pid in tp.GS_PROBLEMS
            and actor.reader.solved is not None
            and "composite" not in actor.factory  # it needs its parts' answers
        ]
        looks, new, steps, reads = {}, {}, {}, 0
        apart = {} if self.apart is None else self._taken_apart(ledger)
        for place, pid in enumerate(problems):
            if pid in tried or not lessons.get(pid):
                continue
            items, combined = lessons[pid], self.combined
            every = len(items) == len(_all_lessons(pid, seed))
            if pid in apart:
                if not apart[pid] and not every:
                    continue
                combined = min(self.apart, self.grown if combined is None else combined)
            seen = (len(items), tuple(recipes), pid in apart)
            if self._found.get(pid, (None,))[0] != seen:  # else nothing is new since the last look
                held = {}
                for recipe in recipes if len(items) >= self._fewest() else ():
                    have = self._said.setdefault((recipe, pid), [])
                    for item in items[len(have) :]:
                        have.append(self._read(brain, recipe[0], item))
                        reads += 1
                        practice_rest(brain)
                    if None not in have:
                        held[recipe[0]] = have
                taught = [(i, tp.LABELS.index(tp.GS_PROBLEMS[pid].label(seed, i))) for i in items]
                said = list(held.values())
                bits, pair = beyond_luck(taught, said, self.grown, combined), None
                may = self.one_new or bits is None and not every
                if may and pid not in apart and self._apart(len(items)):
                    pair = hidden_step.early(taught, said, self.one_new)
                self._found[pid] = seen, bits, pair, held
                new[pid] = [len(items), len(items) - hidden_step.COST if pair else bits]
            _, bits, pair, held = self._found[pid]
            if pair:
                free = hidden_step.free_slots(ledger, pid, problems)
                names = hidden_step.names(pair, items, held, free)
                if None not in names:  # else no slot is free
                    bits, steps[pid] = len(items) - hidden_step.COST, names
            looks[place] = bits, every
        named = choose(looks)
        pid = None if named is None else problems[named[0]]
        row = {
            "kind": LOOK_KIND,
            "problem_id": pid,
            "why": named and named[1],
            "lessons": pid and len(lessons[pid]),
            "found": new,
            "held_reads": reads,
            "needs": [self.grown, self.combined],
        }
        if self.apart is not None:
            row["needs"].append(self.apart)
        if self.one_new:
            row["one_new"] = True
        if pid in steps:  # not picked: it goes on getting lessons
            # the row that names the steps is final, and a damaged old answer is named as none
            old_whole(brain, [recipe for recipe, _ in recipes])
            row |= {"problem_id": None, "why": "apart", "apart": pid}
        if new or pid:
            ledger.record_event(row)
        if pid in steps:
            return hidden_step.take_apart(brain, pid, steps[pid], len(lessons[pid]), problems)
        if pid:
            self.hold(brain, problems, seed)
        return pid

    @staticmethod
    def web_first(brain):
        """No problem is half taught and no trial is open here: `night` asks only then. An error costs the web
        step alone, but in a brain that it stopped a picked problem would end for good."""
        try:
            web_think.look_again(brain)
        except Exception as e:
            print(f"[curiosity] look-again err: {type(e).__name__}: {e}", flush=True)
        if brain._r2_fault is not None:
            raise RuntimeError(
                "NIGHT_NOT_READY: the brain stopped in the web step, none was picked"
            )

    def _apart(self, lessons):
        return self.apart is not None and lessons >= self.apart

    def _fewest(self):
        return min(n for n in (self.grown, self.combined, self.apart) if n is not None)

    @staticmethod
    def _read(brain, recipe, item):
        """A held recipe's own answer to one lesson, 0 or 1, None for any other. Learning is off."""
        text = tp.combo_text(tp.GS, item)
        with brain._r2_lock:
            said = brain._g9_actors[recipe].read_held([[text, "probe", None]])
        return tp.LABELS.index(said) if said in tp.LABELS else None


def main():
    texts = [(p, q, r, r, (r + 1) % 6) for p in (0, 1) for q in (0, 1) for r in range(6)]
    step = [(i, i[0] ^ (i[2] in (0, 1, 2))) for i in texts]
    assert beyond_luck(step, [], grown=24) == 24 - 12 - math.log2(6)
    assert beyond_luck(step, [], grown=25) is None  # too few lessons for a grown step
    assert beyond_luck(step[:-1] + [(step[-1][0], 1 - step[-1][1])], [], grown=24) is None
    assert choose({0: (None, True), 3: (2.0, False), 4: (2.0, False)}) == (3, "ready")
    assert choose({0: (None, False), 5: (-1.0, True)}) == (5, "all lessons")
    assert choose({0: (None, False)}) is None
    print("self-check OK: a problem waits until one idea fits all its lessons and it holds enough")


if __name__ == "__main__":
    main()
