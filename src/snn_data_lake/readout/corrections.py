r"""corrections -- what the owner says about an answer the brain gives, and how it reaches the brain.

One line, the same in the cockpit's chat and at the PC's command line:

  correct c1d: awl bun cab dip = GOAL        this saved text has another answer
  correct c1d: every awl bun = GOAL          every text with these words has another answer (the rule)
  correct both: every yes no = yes           a group of two questions: when the first says yes, the second no
  correct c1d: undo                          take the newest rule back: one that still waits, else exactly the last corrected one
  lift void: the core is repaired, go on     after a fault of the training core ended all learning here: once, and only
                                             if every solved problem still has its answers (`growth_loop.lift_void`)
  set aside c1d: I know it may stay lost     a problem lost at a restart, which could not be learned again, no longer
                                             holds up new ones (`Brain.set_aside`). Without these words: what it costs

A line that begins with "lesson" teaches a new problem of the owner's own: `readout/own_lessons.py`.

" / " stands between two lines of a text, as in chat. Each line becomes one file in <home>/corrections. `step`
is the brain's side: it takes the files, oldest first, one text at once, a rule only while the brain sleeps and
one a call, and hands them to `Brain.correct_posed`, `Brain.correct_rule`, `Brain.undo_rule`, `Brain.set_aside` and `lift_void`, the only ways in. What came of each line is
one line in told.jsonl, for a person to read. The journal keeps what was changed.

From the phone: the owner says the line in the project chat, and the session on the PC runs the command. The
cockpit stays on this machine. The command never opens the lake and never talks to the brain: it leaves a file.

Only a person's line counts: `Brain.respond(human=True)` or this command. A line that comes from a page, a
transcript or a model's answer changes nothing.

OFF: on the live home `step` takes nothing (CORRECT_LIVE); the first live use is the owner's own yes.
Design: docs/handoff/rule-correction-1228/DESIGN-1228-r2.md.

  PYTHONUTF8=1 PYTHONPATH=src python -m snn_data_lake.readout.corrections "correct c1d: every awl bun = GOAL"
  PYTHONUTF8=1 PYTHONPATH=src python -m snn_data_lake.readout.corrections --show
"""

import json
import re
import sys
import time
import uuid
from pathlib import Path

from snn_data_lake.substrate import home as _home

LINE = re.compile(r"[Cc]orrect (\S+): (?:(every )?(.+) = (\S+)|undo)")
VOID = re.compile(r"[Ll]ift void: (.+)")
ASIDE = re.compile(r"[Ss]et aside ([^\s:]+)(?:: (.*))?")
#: meant as one of these lines, but not in its form: no talk either, for its words could move the arm
MEANT = re.compile(
    r"(?i)(?:correct|lesson) \S+(?:\s*:.*)?|(?:correct|lesson)\b.* = .*|(?:lift void|set aside [^:]+:).*"
)
HOW = (
    'a correction is "correct <problem>: <text> = <answer>", "every <words> = <answer>" or "undo"; '
    'after a void end also "lift void: <why>"; a lesson is "lesson gs.t7.own: every <words> = <answer>"'
)
#: what the owner has to say with it, so that nobody sets a problem aside without having read `_aside_cost`
KNOWN = "i know it may stay lost"
#: and, where the save of an earlier night still has its answers (`Brain._ask_kept_save` says so)
UNUSED = f"{KNOWN}, and the kept save stays unused"
#: who said it and how: the row names both
TEACHERS = ("person:owner by chat", "person:owner by command")
#: refusals that pass by themselves: the line waits
LATER = ("G9_TRIAL_OPEN", "VOID_NOT_READY: _g9_trial", "VOID_NOT_READY: _g9_bracket")


def folder():
    path = Path(_home.home()) / "corrections"
    path.mkdir(parents=True, exist_ok=True)
    return path


def parse(line):
    """{problem, new, words or lines} of a correction line, {problem} of an undo, {problem: None, why} of a
    void end to lift (it concerns the whole home), {problem, aside} of a lost problem to set aside, {problem, lesson}
    of a rule of the owner's own problem, or None if
    it is none of them."""
    line = " ".join(str(line).split())
    if line[:7].lower() == "lesson ":
        from snn_data_lake.readout.own_lessons import parse as own

        return (found := own(line)) and {"problem": found[0], "lesson": found[1]}
    if void := VOID.fullmatch(line):
        return {"problem": None, "why": void[1]}
    if (aside := ASIDE.fullmatch(line)) and (aside[2] or "").lower().rstrip(".") in (
        KNOWN,
        UNUSED,
    ):
        return {"problem": aside[1], "aside": True}
    found = LINE.fullmatch(line)
    if found is None:
        return None
    problem, every, text, new = found.groups()
    if new is None:
        return {"problem": problem}
    said = {"words": text.split()} if every else {"lines": text.split(" / ")}
    return {"problem": problem, "new": new, **said}


def _aside_cost(problem, brain=None):
    """What the owner reads before `set aside` is taken: the first fact is reviewer A's, and so is the one about a
    skill that is still here. The command doesn't know the brain, so it says that one with an if."""
    untried = "has not been learned again yet. I won't try that by myself: the session on the PC does it once, right after. "
    group = f"If {problem} still answers, but not as it did when I solved it, it {untried}"
    if brain is not None:
        actor = (getattr(brain, "_g9_actors", None) or {}).get(problem)
        parts = [] if actor is None else (actor.factory.get("composite") or {}).get("parts", [])
        if parts and all(p in brain._g9_actors for p in parts):
            group = f"{problem} {untried}"
        elif parts or actor is None:
            group = ""
    return group + (
        f"The more I learn while {problem} is set aside, the likelier it stays lost. It counts as lost from then on, "
        "and nothing in this home counts for a measured claim any more. My other problems keep their answers, and I "
        f'learn new ones again. If you want that, say: "set aside {problem}: I know it may stay lost"'
    )


def say(line, teacher=TEACHERS[1]):
    """Leave one line for the brain. Returns its file."""
    if parse(line) is None:
        if aside := ASIDE.fullmatch(" ".join(str(line).split())):
            raise ValueError(_aside_cost(aside[1]))
        raise ValueError(HOW)
    ns = (
        time.time_ns()
    )  # `at` to the nanosecond: it is how `step` knows its own line in the brain's record
    at = f"{time.strftime('%Y-%m-%dT%H:%M:%S', time.gmtime(ns // 10**9))}.{ns % 10**9:09}Z"
    path = folder() / f"{ns}-{uuid.uuid4().hex[:8]}.json"
    _write(path, {"line": line, "at": at, "teacher": teacher})
    return path


def _write(path, held):
    part = path.with_suffix(".part")  # the brain never sees half a file
    part.write_text(json.dumps(held), encoding="utf-8")
    part.replace(path)


def _web_group(brain, problem):
    """The group with this name if it hears facts of the web, else None."""
    actor = (brain._g9_actors or {}).get(problem)
    web = actor is not None and "web" in (actor.factory.get("composite") or {})
    return actor if web else None


def _labels(brain, said):
    """The case and the answer as the brain's labels: for a group that hears facts of the web, yes and no."""
    from snn_data_lake.readout.posed_problem import web_labels

    group = _web_group(brain, said["problem"])
    facts = [word.lower() for word in [*said["words"], said["new"]]]  # a phone writes "Yes"
    if group is None or not set(facts) <= {"yes", "no"}:
        return said["words"], said["new"]
    *words, new = web_labels(group.factory, facts)
    return words, new


def _spoken(brain, problem, label):
    """An answer as the owner says it: yes or no for a group that hears facts of the web, and in a problem of the
    owner's own the word that they gave it."""
    from snn_data_lake.readout.own_lessons import spoken
    from snn_data_lake.readout.posed_problem import web_labels

    group = _web_group(brain, problem)
    if group is None:
        return spoken(brain, problem, label)
    words = dict(zip(web_labels(group.factory, ["yes", "no"]), ("yes", "no"), strict=True))
    return words.get(label, label)


def _said_words(held):
    """What the ledger or the journal keeps of the owner's line: `_ran` knows it again by this."""
    return f"{held['line']} ({held['teacher']}, {held['at']})"


def _lift(brain, held):
    """What came of `lift void`, in one sentence."""
    from snn_data_lake.growth.growth_loop import LedgerError, lift_void
    from snn_data_lake.readout.posed_problem import PosedRefused

    try:
        right = lift_void(brain, _said_words(held))["still_right"]
    except LedgerError as exc:
        if str(exc).startswith("VOID_"):  # its own refusals: nothing was written
            raise PosedRefused(str(exc)) from exc
        raise
    off = " Practice was stopped in this run, so it begins again after my next start."
    return (
        f"done: this home may learn again. I checked {len(right)} solved problems, and each still has every answer "
        f"it had and passes its exam again. A problem that had begun stays ended, and nothing here counts for a "
        "measured claim any more." + (off if brain._practice_fault else "")
    )


def _set_aside(brain, held, pid):
    """What came of `set aside`, in a few sentences: of one that is still here also what changed."""
    broke = brain.set_aside(pid, _said_words(held)).get("broke")
    wait = sorted(brain._g9_waiting())
    if brain._practice_fault and not wait:
        came = "Practice was stopped in this run, so it begins again after my next start."
    elif wait:
        came = f"{', '.join(wait)} still holds up new problems."
    else:
        came = "I can learn new problems again."
    return f"done: {pid} is set aside. {came}" + (_broke(broke) if broke else "")


def _broke(broke):
    """What a combined skill that broke answers now, and whether its parts are damaged too. Of a single skill how many
    answers it lost."""
    untried = "It has not been learned again yet, and I won't try that by myself: the session on the PC does it once now."
    if not broke["shown"]:
        return f" It lost {len(broke['changed'])} of its own saved answers. {untried}"
    asked = "; ".join(
        f'"{text}" ({", ".join(map(str, said))}): was {was}, is {now}'
        for text, said, was, now in broke["shown"]
    )
    parts = "".join(
        f" I have no record of what its part {p} could do, so I can't tell whether it is damaged."
        if gone is None
        else f" Its part {p} is damaged too: it lost {len(gone)} of its own saved answers."
        for p, gone in broke["parts"].items()
        if gone != ()
    )
    return (
        f" {len(broke['changed'])} of its check questions have another answer now, first: {asked}."
        f"{parts or ' Its parts keep all their own saved answers.'} {untried}"
    )


def _try(brain, said, at, teacher):
    """What came of one correction, in one sentence."""
    from snn_data_lake.readout import own_lessons

    said = own_lessons.correction(brain, said)
    who, pid, new = {"teacher": teacher, "time": at}, said["problem"], said.get("new")
    if new is None:
        brain.undo_rule(pid, **who)
        return f"done: {pid} is exactly as it was before the last corrected rule."
    if "words" in said:
        row = brain.correct_rule(pid, *_labels(brain, said), **who)
        n, (follow, read), rest = len(row["texts"]), row["case"], row["rest"]
        mark = row.get("probe")  # a group of recipes: the questions its later checks ask
        if row["op"] == "correct_rule":
            harmed = len(mark["harmed"]) if mark else 0
            also = (
                f" {harmed} of my own check questions outside it answer wrong now."
                if harmed
                else ""
            )
            return (
                f"done: {n} saved answers of {pid} are {_spoken(brain, pid, row['new'])} now, and so are all {read} "
                f"{'texts' if mark or 'said' not in row else 'new questions'} of this kind that I was never taught. No other "
                f"saved answer changed. Of {rest['read']} other new ones, {len(rest['changed'])} changed.{also}"
            )
        return (
            f"not changed: I tried it on a copy of {pid}. {len(row['missed'])} of {n} saved answers did "
            f"not take it, {len(row['moved'])} others moved, {follow} of {read} new texts of this kind "
            f"followed, and {len(rest['changed'])} of {rest['read']} other new texts changed."
            + own_lessons.offer(brain, pid, said["words"])
            + (
                f" Of my own check questions {mark['case'][0]} of {mark['case'][1]} followed, {len(mark['changed'])} "
                f"of {mark['read']} others changed and {len(mark['harmed'])} would be wrong."
                if mark
                else ""
            )
        )
    actor = (brain._g9_actors or {}).get(pid)
    saved = [] if actor is None else actor.saved_episodes()
    turns = [ep for ep in saved if [text for text, _, _ in ep] == said["lines"]]
    row = brain.correct_posed(
        pid, turns[0] if turns else [[t, "probe", None] for t in said["lines"]], new, **who
    )
    if row["op"] == "correct":
        return f"done: {pid} answers {_spoken(brain, pid, new)} to it now. No other saved answer changed."
    return f"not changed: I tried it on a copy of {pid}, and {len(row['moved'])} other saved answers moved."


def _read(path):
    """One waiting file: {line, at, teacher} and what the line says."""
    held = json.loads(path.read_text(encoding="utf-8"))
    said = parse(held["line"])
    if said is None or type(held["at"]) is not str or held["teacher"] not in TEACHERS:
        raise ValueError("no correction")
    return held, said


def _ran(brain, held, said):
    """Whether this line is in the brain's record already: the process stopped before its file was removed."""
    if "why" in said:
        rows = () if brain.grower is None else brain.grower.ledger.events()
        return any(r.get("said") == _said_words(held) for r in rows)
    if "lesson" in said:
        from snn_data_lake.readout.own_lessons import ran

        return brain.grower is not None and ran(brain.grower.ledger.events(), held)
    if "aside" in said:
        note = brain._g9_laid_aside.get(said["problem"])
        return note is not None and note["said"] == _said_words(held)
    actor = (brain._g9_actors or {}).get(said["problem"])
    rows = () if actor is None else actor.factory.get("corrections", ())
    return any(r["time"] == held["at"] and r["teacher"] == held["teacher"] for r in rows)


def log(held, came):
    """One line for a person to read."""
    with open(folder() / "told.jsonl", "a", encoding="utf-8") as told:
        told.write(json.dumps({"line": held["line"], "at": held["at"], "came": came}) + "\n")


def step(brain):
    """Take the lines that wait. Returns {file name: what came of it} for those that are settled."""
    from snn_data_lake.readout import own_lessons
    from snn_data_lake.readout.posed_problem import PosedRefused

    told, rules = {}, {}  # rules: the rules still waiting, by problem
    if brain.corrections_off() or brain._r2_fault is not None or brain._practising:
        return told
    if getattr(brain._night_practice, "running", False):
        return told  # practice in pieces, also between two of them: a trial may rest on a solved problem

    def settle(path, held, came):
        told[path.name] = came
        log(held, came)
        path.unlink()

    lines = []
    for path in sorted(folder().glob("*.json")):
        try:
            held, said = _read(path)
        except (ValueError, TypeError, KeyError) as exc:
            settle(path, {"line": path.name, "at": None}, f"thrown away, a broken file: {exc}")
            continue
        if _ran(brain, held, said):  # so an undo after it takes back what is in effect
            settle(path, held, "done: it was in effect already when I stopped")
            continue
        waiting = rules.setdefault(said["problem"], [])
        undo = said.keys() == {"problem"}
        if undo and (waiting or "takes" in held):
            # an undo takes back first a rule that was not tried yet. Its file names that rule before anything is
            # removed, so that after a stop halfway the second try ends the same pair and touches no older rule.
            if "takes" not in held:
                held["takes"] = [waiting[-1][0].name, waiting[-1][1]["line"]]
                _write(path, held)
            name, line = held["takes"]
            for rule in [r for r in waiting if r[0].name == name]:
                waiting.remove(rule)
                lines.remove(rule)
                settle(rule[0], rule[1], "taken back before it was tried")
            settle(path, held, f"done: I will not try: {line}")
            continue
        lines.append((path, held, said))
        if "words" in said:
            waiting.append(lines[-1])
    waits = set()  # problems with a line that waits: a later line about one waits too, so the newest counts last
    ruled = False  # one rule a call: a full-size one takes over a minute, and the brain ticks in between
    for path, held, said in lines:
        if said["problem"] in waits or ("words" in said and (ruled or not brain._asleep)):
            waits.add(said["problem"])
            continue
        if "new" in said and brain.correct_full():  # the limit never stops an undo
            waits.add(said["problem"])
            continue
        try:
            if "why" in said:
                came = _lift(brain, held)
            elif "lesson" in said:
                came = own_lessons.take(brain, said["problem"], said["lesson"], held)
            elif "aside" in said:
                came = _set_aside(brain, held, said["problem"])
            else:
                came = _try(brain, said, held["at"], held["teacher"])
        except PosedRefused as exc:
            if str(exc).startswith(LATER):
                waits.add(said["problem"])
                continue
            why = (
                str(exc)
                if "new" not in said
                else own_lessons.spoken(brain, said["problem"], str(exc))
            )
            came = f"not changed: {why}"
        except Exception as exc:  # set aside: it would stop every later line, each cycle again
            came = (
                f"an error, look at the journal before saying it again: {type(exc).__name__}: {exc}"
            )
        ruled = ruled or "words" in said
        settle(path, held, came)
    return told


def _void_chat(brain, message):
    """`lift void` in chat only leaves the line: the check reads every solved problem, and the daemon's `step`
    serves an emergency stop meanwhile."""
    from snn_data_lake.growth.growth_loop import void_row

    if brain.corrections_off():
        return "not changed: CORRECT_LIVE: no void end is lifted on the live home"
    if brain.grower is None or (void := void_row(brain.grower.ledger)) is None:
        return "not changed: no void end stands against this home"
    say(message, TEACHERS[0])
    return (
        f"{void['problem_id']} ended void. "
        + ("Restart me first; your line waits. Then " if brain._r2_fault is not None else "Next ")
        + "I check that every solved problem still has its answers, and only then I go on learning."
    )


def chat(brain, message):
    """The chat's answer to a person's correction line, or None if it is none."""
    from snn_data_lake.infra.cockpit import reads_as_stop
    from snn_data_lake.readout.own_lessons import correction, spoken
    from snn_data_lake.readout.posed_problem import PosedRefused

    said = parse(message)
    if said is None:
        line = " ".join(str(message).split())
        mine = {
            *(getattr(brain, "_g9_actors", None) or {}),
            *(getattr(brain, "_g9_refused", None) or {}),
        }
        if (aside := ASIDE.fullmatch(line)) and aside[1] in mine:
            return _aside_cost(aside[1], brain)
        if MEANT.fullmatch(line) is None:  # talk
            return None
        if reads_as_stop(brain, line):
            return None  # a stop is always obeyed
        return f"not changed: I could not read this line, so I did nothing. Say it again: {HOW}"
    if "why" in said:
        return _void_chat(brain, message)
    if "lesson" in said:
        if brain.corrections_off():
            return "not changed: CORRECT_LIVE: no lesson is taken on the live home"
        name = say(message, TEACHERS[0]).name
        return (
            step(brain).get(name)
            or "I cannot take this up right now; it waits, and I will take it later."
        )
    if "aside" in said:
        if brain.corrections_off():
            return "not changed: CORRECT_LIVE: no problem is set aside on the live home"
        name = say(message, TEACHERS[0]).name
        return (
            step(brain).get(name) or "I cannot do this right now; it waits, and I will do it later."
        )
    try:
        with brain._r2_lock:  # no lesson or tick stands in the middle of these reads
            # what every correction asks first
            actor, _ = brain._correct_copy(said["problem"], TEACHERS[0])
            said = correction(brain, said)
            texts, old = [], ""
            if "words" in said:
                texts, old = actor.rule_check(
                    *_labels(brain, said), brain.rule_said(said["problem"])
                )
                old = _spoken(brain, said["problem"], old)
    except PosedRefused as exc:
        if not str(exc).startswith("G9_TRIAL_OPEN"):
            return f"not changed: {spoken(brain, said['problem'], str(exc))}"
        texts = None
    name = say(message, TEACHERS[0]).name
    came = step(brain).get(name)
    full = "new" in said and brain.correct_full()  # the limit never stops an undo
    if came is None and full and (brain._asleep or "words" not in said):
        came = "Corrections wrote all they may for this night. It waits, and I will try it when my next night begins."
    return came or (
        f"This would change {len(texts)} saved answers of {said['problem']} from {old}. I will try it on a copy when I "
        f"sleep. If that is too many, say: correct {said['problem']}: undo"
        if texts
        else "I cannot take this up right now; it waits, and I will try it later."
    )


def show():
    """What waits and what came of the last ten lines. A file or a row that can't be read is named as such."""
    lines = []
    for path in sorted(folder().glob("*.json")):
        try:
            lines.append(f"waits: {_read(path)[0]['line']}")
        except (ValueError, TypeError, KeyError):
            lines.append(f"broken: {path.name}")
    told = folder() / "told.jsonl"
    for text in told.read_text(encoding="utf-8").splitlines()[-10:] if told.exists() else ():
        try:
            row = json.loads(text)
            lines.append(f"{row['at']} {row['line']} -> {row['came']}")
        except (ValueError, TypeError, KeyError):
            lines.append(f"broken row: {text[:80]}")
    return lines or ["nothing was said"]


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if argv == ["--show"]:
        print("\n".join(show()))
    elif argv:
        say(" ".join(argv))
        print("It waits for the brain. --show tells what came of it.")
    else:  # the self-check
        with _home.throwaway_home():
            assert parse("correct c1d: every awl bun = GOAL")["words"] == ["awl", "bun"]
            assert parse("correct i.S0C0: jar / box / oak fox = GOAL")["lines"][2] == "oak fox"
            assert parse("c1d: awl bun") is None and parse("you are correct: it is = 5 x") is None
            assert parse("lift void: go on")["why"] == "go on" and parse("lift void") is None
            assert parse("Set aside c1d: I know it may stay lost.") == {
                "problem": "c1d",
                "aside": True,
            }
            assert parse("set aside c1d") is None and parse("set aside c1d: do it") is None
            say("correct c1d: every awl bun = GOAL")
            assert show() == ["waits: correct c1d: every awl bun = GOAL"]
        print("self-check OK: a correction line is read, left as one file, and shown.")


if __name__ == "__main__":
    main()
