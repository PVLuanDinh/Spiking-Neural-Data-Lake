r"""own_lessons -- a problem of the owner's own, taught by rules that the owner says.

The same way in as a correction (`readout/corrections.py`): the cockpit's chat or the command, a person's line only.

  lesson gs.t7.own: every ace arc = GOAL     every text with these words
  lesson gs.t7.own: the rest = GREET         every text that no other line names
  lesson gs.t9.own: as gs.t3.p4.2            every text as the rule of that solved problem has it, corrections included
  lesson gs.t7.own: undo                     takes the newest line back
  lesson gs.t7.own: words ace = dog, arc = rain, GOAL = walk     from here on these words may be said, and are answered

A program swaps the owner's words for the practice words, in a line, a question and a correction, and back in every
reply. The neurons hear the practice words alone.

The newest line counts. "the rest" and "as" stand under all others. A program writes the lessons and the exam's right
answers out of the lines; the exam's texts are never taught. The program could answer every text itself: the neurons
learn, store and answer.

Every line is one row on the ledger, and after a restart the answers are worked out again from the rows. The first
night that finds a problem whole closes it (`tonight`); from then on it is taught like any other of the list.

OFF: `shared_home.night_practice(..., own=True)`, throwaway homes only, and on the live home no line is taken. P3
DISPOSITION: no live caller; owner: the architecture thread; asked about by 2027-05-15 and ends like
`curiosity_pick` (dormancy_gate.py).
Design: practice-list-from-luan-DESIGN-1229-r2-signed.md, own-words-DESIGN-1229-r2-signed.md (A + B 2026-12-29).
"""

import collections
import hashlib
import json
import re
import time
import unicodedata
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
NAMES = re.compile(r"lesson (\S+\.own): words (.+)", re.IGNORECASE)
RESERVED = {"every", "the", "rest", "as", "undo", "words"}


def _word(text):
    """A word as it is kept: small letters, and an accent in one piece with its letter."""
    return unicodedata.normalize("NFC", text).lower()


def parse(line):
    """(the problem, what the line says) or None. An undo says None."""
    line = " ".join(str(line).split())
    if found := NAMES.fullmatch(line):  # it could be a rule for one text too
        pairs = [[w.strip() for w in part.split("=")] for part in found[2].split(",")]
        return found[1], {"pairs": pairs}
    found = LINE.fullmatch(line)
    if found is None:
        return None
    pid, old, every, text, new = found.groups()
    if old:
        return pid, {"as": old}
    if text is None:
        return pid, None
    words = [] if text.lower() == "the rest" else _word(text).split()
    said = {"words": words, "new": new.upper() if new.upper() in tp.LABELS else new}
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


def _rule(said):
    """Whether a line says answers, not only words."""
    return "as" in said or "words" in said


def names(events, pid):
    """{practice word or answer: the owner's word for it}."""
    out = {}
    for row in lines(events, pid):
        out |= row["said"].get("names", {})
    return out


def _practice(mine, words):
    """These words as practice words. One without a name stays as it is."""
    back = {own: w for w, own in mine.items()}
    return [
        back.get(_word(w)) or (w.upper() if w.upper() in tp.LABELS else _word(w)) for w in words
    ]


def _own(mine, words):
    return [mine.get(w, w) for w in words]


def _own_text(mine, text):
    """A sentence with practice words and answers in it, in the owner's words."""
    return re.sub(r"[\w-]+", lambda w: mine.get(w[0], w[0]), text) if mine else text


def _own_line(mine, row):
    """A line as the owner would say it now: it may be older than a name."""
    if not _rule(row["said"]):
        return row["line"]
    return " ".join(mine.get(_practice({}, [w])[0], w) for w in row["line"].split(" "))


def _either(words, last="or"):
    *some, end = words
    return f"{', '.join(some)} {last} {end}" if some else end


def _place(mine, n):
    return _either(_own(mine, list(tp.GS_WORDS.values())[n]))


def named(events):
    """The owner's problems that hold a line, the oldest first."""
    pids = dict.fromkeys(r["problem_id"] for r in events if r.get("kind") == LINE_KIND)
    return [p for p in pids if lines(events, p)]


def _says(events, said, name, mine):
    """What one line says: {text: (its answer, the name of the rule that says so, in the words `mine`)}. The rules
    that came along with "as" keep names of their own, so `why_not` counts the lessons of each (reviewer E)."""
    if "as" not in said:
        want, new = [PLACE[w] for w in said["words"]], tp.LABELS.index(said["new"])
        return {i: (new, name) for i in ITEMS if all(i[n] == k for n, k in want)}
    old = said["as"]
    if old in OWN:
        out = {i: (y, name) for i, (y, (_, name)) in answers(events, old).items()}
    else:
        out = {i: (tp.GS_PROBLEMS[old].labelling(*i), name) for i in ITEMS}
    for rule in said["rules"]:
        *words, new = _own(mine, [*rule["words"], rule["new"]])
        out |= _says(events, rule, f'"every {" ".join(words)} = {new}" of {old}', mine)
    return out


def _everywhere(said):
    return "as" in said or not said["words"]


def answers(events, pid):
    """{text: (its answer, (the line that says so by its place in `lines`, the rule's name))}."""
    mine = names(events, pid)
    said = [(n, row) for n, row in enumerate(lines(events, pid)) if _rule(row["said"])]
    under = [s for s in said if _everywhere(s[1]["said"])][-1:]
    out = {}
    for n, row in (*under, *(s for s in said if not _everywhere(s[1]["said"]))):
        says = _says(events, row["said"], f'"{_own_line(mine, row)}"', mine)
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


def _why_not_these(words, mine):
    """Why a line may not name these words, or None."""
    if why := _why_no_text(words, mine):
        return why
    if sum(PLACE[w][0] > 1 for w in dict.fromkeys(words)) > 1:
        return (
            f"OWN_NARROW: a line may name one of the words from {_own(mine, ['arc'])[0]} on, not two: "
            "it could be that none of my lessons has both"
        )
    return None


def _why_no_text(words, mine):
    """Why no text has all these words, or None."""
    if strange := [w for w in words if w not in PLACE]:
        return (
            f"OWN_WORDS: I don't know {' '.join(_own(mine, strange))}. "
            f"My words are {' '.join(_own(mine, PLACE))}"
        )
    at = {}
    for word in words:
        if at.setdefault(PLACE[word][0], word) != word:
            both = _either(_own(mine, [at[PLACE[word][0]], word]), "and")
            return f"OWN_WORDS: no text has two of these words, {both} stand in one place"
    return None


def _why_not_names(mine, pairs):
    """Why the owner's words can't be these, or None."""
    say = "OWN_LIST: write it like this: words ace = dog, act = cat. My places are: "
    say += "; ".join(_place(mine, n) for n in range(len(tp.GS_WORDS)))
    if any(len(pair) != 2 or not all(pair) or " " in "".join(pair) for pair in pairs):
        return say
    olds, news = _practice({}, [old for old, _ in pairs]), [_word(new) for _, new in pairs]
    for old, new in zip(olds, news, strict=True):
        if old not in PLACE and old not in tp.LABELS:
            return f"OWN_LIST: I don't know {old}. {say.removeprefix('OWN_LIST: ')}"
        if olds.count(old) > 1:
            return f"OWN_LIST: {old} stands twice in this line"
        letters = all(c == "-" or unicodedata.category(c)[0] in "LMN" for c in new)
        if not (letters and len(new) <= 20 and any(c != "-" for c in new)):
            return "OWN_LIST: a word has 1 to 20 letters of any language, digits or hyphens"
        if new in RESERVED:
            return f"OWN_LIST: {new} has a meaning in your lines"
        if new in PLACE or new.upper() in tp.LABELS:
            return f"OWN_LIST: {new} is one of my own words"
        if mine.get(old, new) != new:
            return f"OWN_LIST: {mine[old]} has its name already, and I change none"
    whole = [*(mine | dict(zip(olds, news, strict=True))).values()]
    for new in news:
        if whole.count(new) > 1:
            return f"OWN_LIST: two of my words would be called {new}"
    return None


def _corrected(old):
    """The corrections in effect of a solved problem, in their order: {words, new}, and `text` for a single one."""
    from snn_data_lake.substrate.learner_events import scan_learner_events

    out = []
    for row in (json.loads(e["source"]) for e in scan_learner_events(("posed_problem",))[0]):
        if row["problem_id"] != old:
            continue
        if row["op"] == "correct_rule":
            out.append({"words": row["words"], "new": row["new"]})
        elif row["op"] == "correct_rule_undo":
            out.pop()  # nothing was corrected since that rule, else it is refused
        elif row["op"] == "correct":
            text = row["turns"][-1][0]
            out.append({"words": text.split(), "new": row["new"], "text": text})
    return out


def _taught(brain, old):
    """What was taught to a solved problem: {as, rules}, and the texts that were corrected one by one."""
    actor = (brain._g9_actors or {}).get(old)
    _need(
        old in tp.GS_PROBLEMS and actor is not None and actor.reader.solved is not None,
        f"OWN_AS: {old} is no problem that I solved",
    )
    rows = _corrected(old)
    rules = [row for row in rows if "text" not in row]
    _need(
        not (rules and "composite" in actor.factory),
        f"OWN_AS: a rule of {old} was corrected, and it hears two answers and no words",
    )
    mine = names(brain.grower.ledger.events(), old)
    for rule in rules:
        why = _why_not_these(rule["words"], mine)
        _need(
            why is None,
            f"OWN_AS: the corrected rule {_own(mine, rule['words'])} can't be a line here: {why}",
        )
    said = {"as": old, "rules": rules} | ({"names": mine} if mine else {})
    return said, list(dict.fromkeys(row["text"] for row in rows if "text" in row))


def take(brain, pid, said, held):
    """One line of the owner. What came of it, in a sentence; refused by name otherwise, and nothing is written."""
    _need(brain.grower is not None and brain._g9_port_mode, "OWN_PORT: I hold no problems")
    ledger, more = brain.grower.ledger, ""
    with brain._r2_lock:
        events = ledger.events()
        _need(pid in OWN, f"OWN_NAME: a problem of your own is called {OWN[0]} to {OWN[-1]}")
        have, free, mine = lines(events, pid), free_slots(brain), names(events, pid)
        _need(
            not _lost(brain, pid),
            f"OWN_ENDED: I could not learn {pid}. Say your lines again in another place: "
            f"{' '.join(free) or 'none is free now'}",
        )
        closed = _of(events, CLOSED_KIND, pid)
        # the neurons never hear the owner's words, so these may still come and go
        words = "pairs" in said if said else bool(have) and not _rule(have[-1]["said"])
        _need(
            words or not closed,
            f"OWN_CLOSED: I began with {pid} already. Once it is solved, say: correct {pid}: ...",
        )
        if said is None:
            _need(have, f"OWN_EMPTY: {pid} has no line")
            back = _own_line(mine, have[-1])
        else:
            if not have:
                _need(
                    pid in free,
                    f"OWN_TAKEN: that place is in use. Free: {' '.join(free) or 'none'}",
                )
                why = brain.grower.solo_refusal(brain, pid)
                _need(why is None, why)
            if "pairs" in said:
                why = _why_not_names(mine, said["pairs"])
                _need(why is None, why)
                new = {_practice({}, [old])[0]: _word(new) for old, new in said["pairs"]}
                said, mine = {"names": new}, mine | new
                more = (
                    f" Your words stand in five places, and no text has two of one place: "
                    f"{'; '.join(_place(mine, n) for n in range(len(tp.GS_WORDS)))}. "
                    f"The answers are {_either(_own(mine, reversed(tp.LABELS)))}."
                )
            elif "as" in said:
                old = said["as"]
                said, singles = _taught(brain, old)
                why = _why_not_names(mine, list(said.get("names", {}).items()))
                _need(why is None, f"OWN_AS: {old} has other words: {why}")
                mine |= said.get("names", {})
                more = f" {old} keeps its old answers. Ask {pid} for the new ones."
                if singles:
                    texts = "; ".join(" ".join(_own(mine, text.split())) for text in singles)
                    more += f" Texts you corrected one by one don't come along: {texts}."
            else:
                _need(
                    "single" not in said,
                    'OWN_SINGLE: one text can\'t be learned from others. Say a rule ("every ..."), and correct '
                    "the one text once the problem is solved",
                )
                said = _heard(mine, said)
                why = _why_not_these(said["words"], mine)
                _need(why is None, why)
        row = {"kind": LINE_KIND, "problem_id": pid, "said": said, "line": held["line"]}
        ledger.record_event(row | {"time": held["at"], "teacher": held["teacher"]})
        events = ledger.events()
    done = f"done: I took back: {back}." if said is None else "done: I keep it."
    return f"{done}{more}" + ("" if closed else f" {_state(brain, events, pid)}")


def _heard(mine, said):
    """The words and the answer of a rule or a correction, as practice words."""
    *words, new = _practice(mine, [*said["words"], said["new"]])
    _need(
        new in tp.LABELS,
        f"OWN_ANSWER: an answer is {_either(_own(mine, reversed(tp.LABELS)))}",
    )
    return said | {"words": words, "new": new}


def _lost(brain, pid):
    """Whether it ended without being learned, for good: not between two draws of its budget (reviewer E)."""
    ledger = brain.grower.ledger
    if pid not in ledger.problem_ids() or ledger.ledger(pid).state == "SOLVED":
        return False
    over = getattr(brain._night_practice, "over", None)
    return over(ledger, pid) if over else ledger.run_ended(pid)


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
    if _why_not_these(words, {}) or not (free := free_slots(brain)):
        return ""
    return (
        f" You can have me learn it as a new problem. Say: lesson {free[-1]}: as {pid} and then "
        f"your line again, with lesson {free[-1]} in front. {pid} keeps its old answers."
    )


# ---- the owner's words, both ways ---------------------------------------------------------------------------------
def spoken(brain, pid, text):
    """This text in the owner's words for this problem."""
    if pid not in OWN or brain.grower is None:
        return text
    return _own_text(names(brain.grower.ledger.events(), pid), text)


def _table(events, pid):
    """{text: its answer} by the lines and the corrections since then. None after a corrected rule of a group: that
    one names two answers and no words."""
    now = {i: y for i, (y, _) in answers(events, pid).items()}
    for row in _corrected(pid):
        if not set(row["words"]) <= PLACE.keys():
            return None
        now |= {i: y for i, (y, _) in _says(events, row, "", {}).items()}
    return now


def _in_places(mine, words):
    """{place: practice word} of the owner's words, in whatever order they came."""
    words = _practice(mine, words)
    why = _why_no_text(words, mine)
    _need(why is None, why)
    return {PLACE[w][0]: w for w in words}


def question(brain, pid, text):
    """The text that the neurons hear for this question, and what to say about a word that was left out. A place is
    filled only if the table has one answer whatever stands there (reviewer B). The table answers nothing."""
    events = brain.grower.ledger.events()
    mine, text = names(events, pid), text.rstrip("? ")
    if not mine:
        return text, ""
    at, places = _in_places(mine, text.split()), list(tp.GS_WORDS.values())
    out = [n for n in range(len(places)) if n not in at]
    if out:
        now, matter = _table(events, pid), out
        if now is not None:
            fits = [i for i in ITEMS if all(i[n] == PLACE[w][1] for n, w in at.items())]
            matter = [n for n in out if any(now[i] != now[(*i[:n], 0, *i[n + 1 :])] for i in fits)]
        _need(
            not matter,
            "OWN_OPEN: the answer depends on more words, tell me also: "
            + ", and ".join(_place(mine, n) for n in matter),
        )
    words, note = [at.get(n, place[0]) for n, place in enumerate(places)], ""
    if took := [n for n in out if words[n] in mine]:
        left = ", and ".join(_place(mine, n) for n in took)
        note = f" You left out {left}: I took {_either([mine[words[n]] for n in took], 'and')}."
        note += " By your lines the answer is the same for all."
    return " ".join(words), note


def _away(brain, pid):
    """The problem whose reader a restart refused, so that this one can't be read now, or None."""
    actors = brain._g9_actors or {}
    if pid not in actors:
        return pid
    parts = (actors[pid].factory.get("composite") or {}).get("parts", ())
    return next((p for p in parts if p not in actors), None)


def _read(brain, actor, text):
    """What it answers to one text. A group of two problems hears what they say to it."""
    from snn_data_lake.readout.posed_problem import is_pairs

    turns = [[text, "probe", None]]
    parts = brain._rule_pair(actor, turns) if is_pairs(actor.factory) else None
    return actor.read_held(turns, parts=parts)


def reply(brain, pid, text):
    """The chat's answer about a solved problem of the owner's own: always what the neurons say, also where the lines
    say otherwise (reviewer A)."""
    away, actor = _away(brain, pid), brain._g9_actors[pid]
    _need(away is None, f"what I learned of {away} is not here")
    text, note = question(brain, pid, text)
    if why := brain._untaught(pid, [text], actor.first_round()):
        return spoken(brain, pid, why)
    return f"{pid}: {spoken(brain, pid, _read(brain, actor, text))}.{note}"


def correction(brain, said):
    """What a correction says (`corrections.parse`), in practice words if its problem has words of the owner's."""
    from snn_data_lake.readout.posed_problem import is_pairs

    pid = said["problem"]
    actor = (brain._g9_actors or {}).get(pid)
    if actor is None or brain.grower is None or "new" not in said:
        return said
    events, group = brain.grower.ledger.events(), is_pairs(actor.factory)
    mine = names(events, pid)
    if not mine:
        if group and "words" in said:  # its rules name the answers of its parts, in their order
            parts = actor.factory["composite"]["parts"]
            words = [
                _practice(names(events, parts[n]), [w])[0]
                if n < len(parts) and parts[n] in OWN
                else w
                for n, w in enumerate(said["words"])
            ]
            return said | {"words": words}
        return said
    _need(
        not group,
        f"OWN_GROUP: {pid} answers out of two other problems, so I can't correct it by its words."
        + (offer(brain, pid, _practice(mine, said["words"])) if "words" in said else ""),
    )
    words = said["words"] if "words" in said else " ".join(said["lines"]).split()
    at, new = _in_places(mine, words), _heard(mine, {"words": [], "new": said["new"]})["new"]
    if "words" in said:
        return said | {"words": _practice(mine, words), "new": new}
    _need(  # nothing is filled here: a text that the owner didn't name is never corrected (reviewer A)
        len(at) == len(tp.GS_WORDS),
        f"OWN_SINGLE: one text has a word of all five places, and I correct only the one that you name. For every "
        f"text with these words say: correct {pid}: every {' '.join(words)} = {said['new']}",
    )
    return said | {"lines": [" ".join(at[n] for n in sorted(at))], "new": new}


def _report(brain, pid):
    """How each line did on the texts that were never taught."""
    from snn_data_lake.growth.growth_loop import practice_rest

    events, actor = brain.grower.ledger.events(), brain._g9_actors[pid]
    taught = {ep[-1][0] for ep in actor.saved_episodes()}
    right, asked = collections.Counter(), collections.Counter()
    for item, (y, (n, _)) in answers(events, pid).items():
        if (text := tp.combo_text(tp.GS, item)) in taught:
            continue
        with brain._r2_lock:
            right[n] += _read(brain, actor, text) == tp.LABELS[y]
        asked[n] += 1
        practice_rest(brain)
    said, mine = lines(events, pid), names(events, pid)
    each = "; ".join(
        f'"{_own_line(mine, said[n])}" {right[n]} of {asked[n]}' for n in sorted(asked)
    )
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
            if _away(brain, pid):
                continue  # told once that reader is learned again
            came = _report(brain, pid)
        elif _lost(brain, pid):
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
