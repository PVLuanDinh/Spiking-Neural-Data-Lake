r"""own_lessons -- a problem of the owner's own, taught by rules that the owner says.

The same way in as a correction (`readout/corrections.py`): the cockpit's chat or the command, a person's line only.

  lesson gs.t7.own: every ace arc = GOAL     every text with these words
  lesson gs.t7.own: the rest = GREET         every text that no other line names
  lesson gs.t9.own: as gs.t3.p4.2            every text as the rule of that solved problem has it, corrections included
  lesson gs.t7.own: undo                     takes the newest line back

The newest line counts. "the rest" and "as" stand under all others. A program writes the lessons and the exam's right
answers out of the lines; the exam's texts are never taught. The program could answer every text itself: the neurons
learn, store and answer.

Every line is one row on the ledger, and after a restart the answers are worked out again from the rows. The first
night that finds a problem whole closes it (`tonight`); from then on it is taught like any other of the list.

OFF: `shared_home.night_practice(..., own=True)`, throwaway homes only, and on the live home no line is taken. P3
DISPOSITION: no live caller; owner: the architecture thread; expires 2027-02-28 unless a counted run keeps it.
Design: practice-list-from-luan-DESIGN-1229-r2-signed.md (A + B 2026-12-29).
"""

import collections
import hashlib
import json
import re
import time
import weakref

from snn_data_lake.readout import taught_problems as tp

LINE_KIND = "own_line"  # one line of the owner about a problem of their own
CLOSED_KIND = "own_closed"  # the first night that found the problem whole; no line after it
TOLD_KIND = "own_told"  # how it ended was told
STEPS_KIND = "hidden_steps"  # `instruments/hidden_step.py`: the steps that it found, each in a slot
OWN = tuple(p for p in tp.GS_PROBLEMS if p.endswith(f".{tp.GS_OWN}"))
ITEMS = tp.combo_items(tp.GS_COMBOS)  # all 864 texts
PLACE = {w: (n, k) for n, words in enumerate(tp.GS_WORDS.values()) for k, w in enumerate(words)}
RARER = 108  # texts of the rarer answer: a reader that always says the same can't pass exam.v2 then
LESSONS = 5  # of the 128, for every line that still decides a text (reviewer A)
LINE = re.compile(r"lesson (\S+\.own): (?:undo|as (\S+)|(every )?(.+) = (\S+))", re.IGNORECASE)


def parse(line):
    """(the problem, what the line says) or None. An undo says None."""
    found = LINE.fullmatch(" ".join(str(line).split()))
    if found is None:
        return None
    pid, old, every, text, new = found.groups()
    if old:
        return pid, {"as": old}
    if text is None:
        return pid, None
    words = [] if text.lower() == "the rest" else text.lower().split()
    said = {"words": words, "new": new.upper()}
    return pid, said if every or not words else said | {"single": True}


# ---- what the lines say: the ledger's rows, no brain -------------------------------------------------------------
def _of(events, kind, pid):
    return [r for r in events if r.get("kind") == kind and r["problem_id"] == pid]


def lines(events, pid):
    """The lines that count, oldest first."""
    out = []
    for row in _of(events, LINE_KIND, pid):
        if row["said"] is None:
            out.pop()
        else:
            out.append(row)
    return out


def named(events):
    """The owner's problems that hold a line, the oldest first."""
    pids = dict.fromkeys(r["problem_id"] for r in events if r.get("kind") == LINE_KIND)
    return [p for p in pids if lines(events, p)]


def _says(events, said, name):
    """What one line says: {text: (its answer, the name of the rule that says so)}. The rules that came along with
    "as" keep names of their own, so `why_not` counts the lessons of each (reviewer E)."""
    if "as" not in said:
        want, new = [PLACE[w] for w in said["words"]], tp.LABELS.index(said["new"])
        return {i: (new, name) for i in ITEMS if all(i[n] == k for n, k in want)}
    old = said["as"]
    if old in OWN:
        out = {i: (y, name) for i, (y, (_, name)) in answers(events, old).items()}
    else:
        out = {i: (tp.GS_PROBLEMS[old].labelling(*i), name) for i in ITEMS}
    for rule in said["rules"]:
        out |= _says(events, rule, f'"every {" ".join(rule["words"])} = {rule["new"]}" of {old}')
    return out


def _everywhere(said):
    return "as" in said or not said["words"]


def answers(events, pid):
    """{text: (its answer, (the line that says so by its place in `lines`, the rule's name))}."""
    said = list(enumerate(lines(events, pid)))
    under = [s for s in said if _everywhere(s[1]["said"])][-1:]
    out = {}
    for n, row in (*under, *(s for s in said if not _everywhere(s[1]["said"]))):
        says = _says(events, row["said"], f'"{row["line"]}"')
        out |= {i: (y, (n, name)) for i, (y, name) in says.items()}
    return out


def why_not(events, pid, seed):
    """Why the brain doesn't begin with this problem yet, or None."""
    now = answers(events, pid)
    if len(now) < len(ITEMS):
        return f"{len(now)} of {len(ITEMS)} texts have an answer; I begin when all have one"
    yes = sum(y for y, _ in now.values())
    if (few := min(yes, len(ITEMS) - yes)) < RARER:
        return f"only {few} texts have the rarer answer, and I need {RARER} to test myself"
    taught = tp.Problem._items(tp.GS_PROBLEMS[pid], seed, "teach")
    met = collections.Counter(now[i][1] for i in taught)
    for who in sorted({who for _, who in now.values()}):
        if met[who] < LESSONS:
            return (
                f"{who[1]} still decides some texts, but only {met[who]} of my {len(taught)} lessons, "
                f"and it needs {LESSONS}"
            )
    return None


def _digest(now):
    return hashlib.sha256("".join(str(now[i][0]) for i in ITEMS).encode()).hexdigest()


# ---- the brain that holds them ------------------------------------------------------------------------------------
def _need(condition, why):
    from snn_data_lake.readout.posed_problem import _need as need

    need(condition, why)


def _hold(brain, pid, now):
    """From here on the process's list has this brain's answers. It is one list for all brains of a process."""
    said = {i: y for i, (y, _) in now.items()}
    holders, have = tp.OWN_ANSWERS.get(pid, ((), None))
    others = [b for ref in holders if (b := ref()) not in (None, brain) and not b._closed]
    _need(
        not others or have == said,
        f"OWN_TWO_BRAINS: another open brain of this process has other lines for {pid}",
    )
    tp.OWN_ANSWERS[pid] = [weakref.ref(b) for b in (*others, brain)], said


def _again(brain, events, closed):
    """The answers of a closed problem, worked out again: they must be the ones it was closed with."""
    now = answers(events, closed["problem_id"])
    _need(
        len(now) == len(ITEMS) and _digest(now) == closed["digest"],
        f"OWN_CHANGED: the lines of {closed['problem_id']} give other answers than when I began with it",
    )
    _hold(brain, closed["problem_id"], now)


def open_home(brain, events):
    """Before any reader is restored: a problem without its answers would end the next one as "brain lost"."""
    for row in events:
        if row.get("kind") == CLOSED_KIND:
            _again(brain, events, row)


def tonight(brain, seed):
    """The owner's problems for a night's list, the oldest first. One that is whole is closed here."""
    ledger = brain.grower.ledger
    out = []
    with brain._r2_lock:
        events = ledger.events()
        for pid in named(events):
            if closed := _of(events, CLOSED_KIND, pid):
                _need(closed[0]["seed"] == seed, f"OWN_SEED: {pid} was begun with another seed")
                _again(brain, events, closed[0])
            elif why_not(events, pid, seed) is None:
                now = answers(events, pid)
                _hold(brain, pid, now)
                row = {"kind": CLOSED_KIND, "problem_id": pid, "seed": seed, "digest": _digest(now)}
                ledger.record_event(row)
            else:
                continue
            out.append(pid)
    return out


def free_slots(brain):
    """The places where the owner may put a problem."""
    ledger = brain.grower.ledger
    events = ledger.events()
    used = [*ledger.problem_ids(), *named(events), *getattr(brain._night_practice, "listed", ())]
    used += [s for r in events if r.get("kind") == STEPS_KIND for s in r["steps"]]
    slots = {p.split(".")[1] for p in used if p.startswith(f"{tp.GS}.")}
    return [p for p in OWN if p.split(".")[1] not in slots]


def _why_not_these(words):
    """Why a line may not name these words, or None."""
    if strange := [w for w in words if w not in PLACE]:
        return f"OWN_WORDS: I don't know {' '.join(strange)}. My words are {' '.join(PLACE)}"
    places = [PLACE[w][0] for w in dict.fromkeys(words)]
    if len(set(places)) < len(places):
        return "OWN_WORDS: no text has two of these words, they stand in one place"
    if sum(n > 1 for n in places) > 1:
        return (
            "OWN_NARROW: a line may name one of the words from arc on, not two: "
            "it could be that none of my lessons has both"
        )
    return None


def _taught(brain, old):
    """What was taught to a solved problem: {as, rules}, and the texts that were corrected one by one."""
    from snn_data_lake.substrate.learner_events import scan_learner_events

    actor = (brain._g9_actors or {}).get(old)
    _need(
        old in tp.GS_PROBLEMS and actor is not None and actor.reader.solved is not None,
        f"OWN_AS: {old} is no problem that I solved",
    )
    rows = [json.loads(e["source"]) for e in scan_learner_events(("posed_problem",))[0]]
    rules, singles = [], []
    for row in rows:
        if row["problem_id"] != old:
            continue
        if row["op"] == "correct_rule":
            rules.append({"words": row["words"], "new": row["new"]})
        elif row["op"] == "correct_rule_undo":
            rules.pop()
        elif row["op"] == "correct":
            singles.append(row["turns"][-1][0])
    _need(
        not (rules and "composite" in actor.factory),
        f"OWN_AS: a rule of {old} was corrected, and it hears two answers and no words",
    )
    for rule in rules:
        why = _why_not_these(rule["words"])
        _need(
            why is None, f"OWN_AS: the corrected rule {rule['words']} can't be a line here: {why}"
        )
    return {"as": old, "rules": rules}, list(dict.fromkeys(singles))


def take(brain, pid, said, held):
    """One line of the owner. What came of it, in a sentence; refused by name otherwise, and nothing is written."""
    _need(brain.grower is not None and brain._g9_port_mode, "OWN_PORT: I hold no problems")
    ledger, more = brain.grower.ledger, ""
    with brain._r2_lock:
        events = ledger.events()
        _need(pid in OWN, f"OWN_NAME: a problem of your own is called {OWN[0]} to {OWN[-1]}")
        have, free = lines(events, pid), free_slots(brain)
        ended = pid in ledger.problem_ids() and ledger.ledger(pid).state != "SOLVED"
        _need(
            not (ended and ledger.run_ended(pid)),
            f"OWN_ENDED: I could not learn {pid}. Say your lines again in another place: "
            f"{' '.join(free) or 'none is free now'}",
        )
        _need(
            not _of(events, CLOSED_KIND, pid),
            f"OWN_CLOSED: I began with {pid} already. Once it is solved, say: correct {pid}: ...",
        )
        if said is None:
            _need(have, f"OWN_EMPTY: {pid} has no line")
        else:
            if not have:
                _need(
                    pid in free,
                    f"OWN_TAKEN: that place is in use. Free: {' '.join(free) or 'none'}",
                )
                why = brain.grower.solo_refusal(brain, pid)
                _need(why is None, why)
            if "as" in said:
                said, singles = _taught(brain, said["as"])
                more = f" {said['as']} keeps its old answers. Ask {pid} for the new ones."
                if singles:
                    more += (
                        f" Texts you corrected one by one don't come along: {'; '.join(singles)}."
                    )
            else:
                _need(
                    "single" not in said,
                    'OWN_SINGLE: one text can\'t be learned from others. Say a rule ("every ..."), and correct '
                    "the one text once the problem is solved",
                )
                _need(
                    said["new"] in tp.LABELS, f"OWN_ANSWER: an answer is {' or '.join(tp.LABELS)}"
                )
                why = _why_not_these(said["words"])
                _need(why is None, why)
        row = {"kind": LINE_KIND, "problem_id": pid, "said": said, "line": held["line"]}
        ledger.record_event(row | {"time": held["at"], "teacher": held["teacher"]})
        events = ledger.events()
    done = f"done: I took back: {have[-1]['line']}." if said is None else "done: I keep it."
    return f"{done}{more} {_state(brain, events, pid)}"


def ran(events, held):
    """Whether this line is on the ledger already: the process stopped before its file was removed."""
    return any(
        r.get("kind") == LINE_KIND and (r["time"], r["teacher"]) == (held["at"], held["teacher"])
        for r in events
    )


def _state(brain, events, pid):
    seed = getattr(brain._night_practice, "own", None)
    if seed is None:
        return "My night practice takes no problems of your own now, so it waits."
    if why := why_not(events, pid, seed):
        return f"{pid}: {why}."
    return (
        f"All {len(ITEMS)} texts of {pid} have an answer. On a coming night I learn from some of them, "
        "and test myself on others that I was never taught."
    )


def offer(brain, pid, words):
    """The sentence after a rule that a solved problem didn't take, or none."""
    if getattr(brain._night_practice, "own", None) is None or pid not in tp.GS_PROBLEMS:
        return ""
    if _why_not_these(words) or not (free := free_slots(brain)):
        return ""
    return (
        f" You can have me learn it as a new problem. Say: lesson {free[-1]}: as {pid} and then "
        f"your line again, with lesson {free[-1]} in front. {pid} keeps its old answers."
    )


def _report(brain, pid):
    """How each line did on the texts that were never taught."""
    from snn_data_lake.growth.growth_loop import practice_rest
    from snn_data_lake.readout.posed_problem import is_pairs

    events, actor = brain.grower.ledger.events(), brain._g9_actors[pid]
    taught = {ep[-1][0] for ep in actor.saved_episodes()}
    right, asked = collections.Counter(), collections.Counter()
    for item, (y, (n, _)) in answers(events, pid).items():
        if (text := tp.combo_text(tp.GS, item)) in taught:
            continue
        with brain._r2_lock:
            turns = [[text, "probe", None]]
            parts = brain._rule_pair(actor, turns) if is_pairs(actor.factory) else None
            right[n] += actor.read_held(turns, parts=parts) == tp.LABELS[y]
        asked[n] += 1
        practice_rest(brain)
    said = lines(events, pid)
    each = "; ".join(f'"{said[n]["line"]}" {right[n]} of {asked[n]}' for n in sorted(asked))
    return f"solved. Of the texts I was never taught I have right: {each}"


def tell(brain):
    """After a night: how each of the owner's problems ended, once, where `corrections --show` finds it."""
    from snn_data_lake.readout import corrections

    ledger = brain.grower.ledger
    for row in ledger.events():
        pid = row.get("problem_id")
        if row.get("kind") != CLOSED_KIND or _of(ledger.events(), TOLD_KIND, pid):
            continue
        if pid not in ledger.problem_ids():
            continue
        if ledger.ledger(pid).state == "SOLVED":
            if pid not in (brain._g9_actors or {}):
                continue  # its reader was refused at a restart: told once it is learned again
            came = _report(brain, pid)
        elif ledger.run_ended(pid):
            came = "I could not learn it. You can say it again in another place"
        else:
            continue
        at = f"{time.strftime('%Y-%m-%dT%H:%M:%S', time.gmtime())}Z"
        corrections.log({"line": f"lesson {pid}", "at": at}, came)
        ledger.record_event({"kind": TOLD_KIND, "problem_id": pid, "came": came})


def main():
    def row(line):
        pid, said = parse(line)
        return {"kind": LINE_KIND, "problem_id": pid, "said": said, "line": line}

    pid = OWN[7]
    rule = [f"lesson {pid}: every ace {w} = GOAL" for w in ("arc", "ark", "art")]
    rule += [f"lesson {pid}: every act {w} = GOAL" for w in ("ash", "axe", "bag")]
    events = [row(line) for line in (*rule, f"lesson {pid}: the rest = GREET")]
    now, says = answers(events, pid), tp.GS_PROBLEMS["gs.t7.p3.0"].labelling
    assert all(now[i][0] == says(*i) for i in ITEMS) and why_not(events, pid, 9900) is None
    assert why_not(events[:-1], pid, 9900).startswith("432 of 864")
    assert parse("lesson learned: it is = 5") is None and parse("a lesson for you") is None
    print("self-check OK: seven lines give the 864 answers of a rule, and six of them don't.")


if __name__ == "__main__":
    main()
