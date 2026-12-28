r"""corrections -- what the owner says about an answer the brain gives, and how it reaches the brain.

One line, the same in the cockpit's chat and at the PC's command line:

  correct c1d: awl bun cab dip = GOAL        this saved text has another answer
  correct c1d: every awl bun = GOAL          every text with these words has another answer (the rule)
  correct c1d: undo                          take the newest corrected rule back, exactly

" / " stands between two lines of a text, as in chat. Each line becomes one file in <home>/corrections. `step`
is the brain's side: it takes the files, oldest first, one text at once, a rule only while the brain sleeps, and
hands them to `Brain.correct_posed`, `Brain.correct_rule` and `Brain.undo_rule`, the only ways in. What came of each line is
one line in told.jsonl, for a person to read. The journal keeps what was changed.

From the phone: the owner says the line in the project chat, and the session on the PC runs the command. The
cockpit stays on this machine. The command never opens the lake and never talks to the brain: it leaves a file.

Only a person's line counts: `Brain.respond(human=True)` or this command. A line that comes from a page, a
transcript or a model's answer changes nothing.

OFF: on the live home `step` takes nothing (CORRECT_LIVE); the first live use is the owner's own yes.
Design: docs/handoff/rule-correction-1228/DESIGN-1228.md.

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
TEACHER = "person:owner"
#: refusals that pass by themselves, or by the owner's yes: the line waits
LATER = ("G9_TRIAL_OPEN", "CORRECT_LIVE")


def folder():
    path = Path(_home.home()) / "corrections"
    path.mkdir(parents=True, exist_ok=True)
    return path


def parse(line):
    """{problem, new, words or lines} of a correction line, {problem} of an undo, or None if it is neither."""
    found = LINE.fullmatch(" ".join(str(line).split()))
    if found is None:
        return None
    problem, every, text, new = found.groups()
    if new is None:
        return {"problem": problem}
    said = {"words": text.split()} if every else {"lines": text.split(" / ")}
    return {"problem": problem, "new": new, **said}


def say(line):
    """Leave one line for the brain. Returns its file."""
    if parse(line) is None:
        raise ValueError(
            'a correction is "correct <problem>: <text> = <answer>", "every <words> = <answer>" or "undo"'
        )
    at = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    path = folder() / f"{time.time_ns()}-{uuid.uuid4().hex[:8]}.json"
    part = path.with_suffix(".part")  # the brain never sees half a file
    part.write_text(json.dumps({"line": line, "at": at}), encoding="utf-8")
    part.replace(path)
    return path


def _try(brain, said, at):
    """What came of one correction, in one sentence."""
    who, pid, new = {"teacher": TEACHER, "time": at}, said["problem"], said.get("new")
    if new is None:
        brain.undo_rule(pid, **who)
        return f"done: {pid} is exactly as it was before the last corrected rule."
    if "words" in said:
        row = brain.correct_rule(pid, said["words"], new, **who)
        n, (follow, read), rest = len(row["texts"]), row["case"], row["rest"]
        if row["op"] == "correct_rule":
            return (
                f"done: {n} saved answers of {pid} are {new} now, and so are all {read} texts of this kind "
                f"that I was never taught. No other saved answer changed. Of {rest['read']} other new "
                f"texts, {len(rest['changed'])} changed."
            )
        return (
            f"not changed: I tried it on a copy of {pid}. {len(row['missed'])} of {n} saved answers did "
            f"not take it, {len(row['moved'])} others moved, {follow} of {read} new texts of this kind "
            f"followed, and {len(rest['changed'])} of {rest['read']} other new texts changed."
        )
    actor = (brain._g9_actors or {}).get(pid)
    saved = [] if actor is None else actor.saved_episodes()
    turns = [ep for ep in saved if [text for text, _, _ in ep] == said["lines"]]
    row = brain.correct_posed(
        pid, turns[0] if turns else [[t, "probe", None] for t in said["lines"]], new, **who
    )
    if row["op"] == "correct":
        return f"done: {pid} answers {new} to it now. No other saved answer changed."
    return f"not changed: I tried it on a copy of {pid}, and {len(row['moved'])} other saved answers moved."


def step(brain):
    """Take the lines that wait. Returns {file name: what came of it} for those that are settled."""
    from snn_data_lake.readout.posed_problem import PosedRefused

    told = {}
    if brain._r2_fault is not None or brain._practising:
        return told
    for path in sorted(folder().glob("*.json")):
        try:
            held = json.loads(path.read_text(encoding="utf-8"))
            line, at = held["line"], held["at"]
            said = parse(line)
            if said is None or type(at) is not str:
                raise ValueError("no correction")
        except (ValueError, TypeError, KeyError) as exc:
            line, at, came = path.name, None, f"thrown away, a broken file: {exc}"
        else:
            if "words" in said and not brain._asleep:
                continue
            try:
                came = _try(brain, said, at)
            except PosedRefused as exc:
                if str(exc).startswith(LATER):
                    continue
                came = f"not changed: {exc}"
        told[path.name] = came
        with open(folder() / "told.jsonl", "a", encoding="utf-8") as log:
            log.write(json.dumps({"line": line, "at": at, "came": came}) + "\n")
        path.unlink()
    return told


def chat(brain, message):
    """The chat's answer to a person's correction line, or None if it is none."""
    from snn_data_lake.readout.posed_problem import PosedRefused

    said = parse(message)
    if said is None:
        return None
    try:
        brain._correct_copy(said["problem"], TEACHER)  # what every correction asks first
    except PosedRefused as exc:
        if not str(exc).startswith("G9_TRIAL_OPEN"):
            return f"not changed: {exc}"
    name = say(message).name
    return step(brain).get(name) or (
        "I will try this rule on a copy when I sleep."
        if "words" in said
        else "I cannot take this up right now; it waits, and I will try it later."
    )


def show():
    """What waits and what came of the last ten lines."""
    lines = [
        f"waits: {json.loads(path.read_text(encoding='utf-8'))['line']}"
        for path in sorted(folder().glob("*.json"))
    ]
    told = folder() / "told.jsonl"
    if told.exists():
        for row in map(json.loads, told.read_text(encoding="utf-8").splitlines()[-10:]):
            lines.append(f"{row['at']} {row['line']} -> {row['came']}")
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
            say("correct c1d: every awl bun = GOAL")
            assert show() == ["waits: correct c1d: every awl bun = GOAL"]
        print("self-check OK: a correction line is read, left as one file, and shown.")


if __name__ == "__main__":
    main()
