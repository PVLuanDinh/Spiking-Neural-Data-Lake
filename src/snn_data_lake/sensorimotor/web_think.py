"""web_think -- the brain thinks with what it looked up: two web facts through a rule it has learned.

The rule sits in a group of neurons that hears two answers (readout.posed_problem, form pairs.v1). It was
learned from lessons. Here the two answers come from web records instead, by the group's HELD read: learning
is off in it, it writes no journal row and everything it touched is rolled back. So no lesson, weight or
label can hold a web fact. The group's own factory says which question feeds which part and which label
means yes.

What comes back is the stored answer with its mark: the sha256 of both web records. A fact that is missing,
unsettled, contradicted, withdrawn or left alone by the owner gives no answer, and the problem waits on the
practice list (`web_records.Known.open`). So does one whose page reader isn't the signed one any more. A question that was never looked up goes out, the brain's guess
first. `look_again` works that list out again, and only it asks a question a second time.

Designs: two-answers-group-DESIGN-1227.md and web-again-and-corrections-DESIGN-1227.md, both in
specs/022-unified-brain-arc/evidence.

NOT WIRED LIVE: `look_again` is called by night practice's picker alone (instruments/curiosity_pick.py), in
scratch homes. `reply` is the chat's side of `work_out`: a person's line "<problem id>: K2 / Ada" names the
group and the two things. The chat has it only where a caller hands it in, `make_brain(web_chat=reply)`,
and none does; the chat of the living brain refuses such a line before it gets here. Turning the lookup on
in the living brain is the owner's own yes after its test.

  PYTHONUTF8=1 PYTHONPATH=src python -m snn_data_lake.sensorimotor.web_think
"""

from snn_data_lake.growth.growth_loop import practice_rest
from snn_data_lake.readout.posed_problem import is_pairs
from snn_data_lake.readout.taught_problems import LABELS
from snn_data_lake.sensorimotor.web_inbox import (
    ask,
    ask_again,
    folder,
    in_titles,
    is_on,
    is_out,
    take_inbox,
)
from snn_data_lake.sensorimotor.web_records import (
    LINES,
    NOTHING,
    WEB,
    Known,
    WebRecordRefused,
    leave_list,
    save_answer,
    take_words,
)


def work_out(brain, problem, sentence, names, known=None):
    """The marked answer (web_records.save_answer) to `sentence`, which asks `problem`'s rule about the two
    `names`, in the parts' order. None: no answer now, and the problem waits on the practice list. Worked out
    anew at every call. `known`: the web rows, when the caller has read them already."""
    if not is_on():
        return None
    if type(sentence) is not str:  # on the list it would stop every later step
        raise WebRecordRefused("a sentence is text")
    with brain._r2_lock:
        if brain._r2_fault is not None:  # stopped, maybe in the middle of a change
            return None
        actor = (brain._g9_actors or {}).get(problem)
        if actor is None or not is_pairs(actor.factory) or "web" not in actor.factory["composite"]:
            raise WebRecordRefused(f"{problem}: no group that takes web facts")
        if actor.reader.solved is None:
            raise WebRecordRefused(f"{problem}: its rule isn't learned yet")
        parts, web = actor.factory["composite"]["parts"], actor.factory["composite"]["web"]
        if not set(web["lines"]) <= set(LINES):
            raise WebRecordRefused(f"{problem}: a question that isn't in the signed table")
        known = known or Known()
        questions = list(zip(names, web["lines"], strict=True))
        for question in questions:
            if question not in known.now:
                ask(*question, "don't know")  # it has no recipe of its own for these lines
        facts = [known.now.get(question, NOTHING) for question in questions]
        (no,) = set(LABELS) - {web["yes"]}
        label, said = {"yes": web["yes"], "no": no}, None
        if all(fact["says"] for fact in facts):
            said = actor.read_held(
                [[sentence, "probe", None]], parts=[label[fact["says"]] for fact in facts]
            )
        answer = {web["yes"]: "yes", no: "no"}.get(said)
        heard = [
            {"part": part, "name": name, "line": line} | {k: fact[k] for k in NOTHING}
            for part, (name, line), fact in zip(parts, questions, facts, strict=True)
        ]
        if answer is None and known.is_open(problem, sentence, questions):
            return None  # it is on the list already
        kept = save_answer(problem, sentence, heard, web["yes"], answer, actor.held_digest())
        return kept if answer else None


def reply(brain, problem, names):
    """What the chat says when a person asks the group `problem` about these `names`, in the parts' order:
    the answer and where each fact came from, or what is still missing, which has gone out by then. It says
    yes or no, the sites and the day, never a page's own words."""
    if not is_on():
        return f"I look up what {problem} needs, and my web lookup is switched off."
    lines = brain._g9_actors[problem].factory["composite"]["web"]["lines"]
    if len(names) != len(lines):
        what = " / ".join(f"<{line}?>" for line in lines)
        return f"{problem} takes {len(lines)} names (' / ' stands between two): {what}"
    known, questions = Known(), list(zip(names, lines, strict=True))
    for name, line in questions:
        if (name, line) not in known.now and not in_titles(name):  # it would wait for ever
            return f"I know no article called {name}; I need its exact title."
    try:
        kept = work_out(brain, problem, f"{problem}: {' / '.join(names)}", names, known)
    except WebRecordRefused as refused:
        return f"I cannot answer it: {refused}"

    def state(question):
        fact = known.now.get(question, NOTHING)
        if fact["by"] == WEB:
            sources = known.records[fact["record"]]["sources"]
            sites = " and ".join(source["source"] for source in sources)
            return f"{fact['says']} ({sites}, {sources[0]['pages'][0]['fetched'][:10]})"
        if fact["says"]:
            return f"{fact['says']} ({fact['by']})"
        return "I am looking it up" if is_out(*question) else fact.get("why", "I could not ask")

    heard = "; ".join(f"{name}, {line}: {state((name, line))}" for name, line in questions)
    said = kept["answer"] if kept else "I can't say yet"
    return f"{problem}: {said}. {heard}."


def look_again(brain):
    """The brain's own step between its questions. It takes the owner's words and what came back, works out
    every problem on the practice list again, asks what is due and leaves the list for the owner to read.
    Returns the new answers. In a night in pieces the brain may live on after each problem."""

    def recipes():
        with brain._r2_lock:
            return {
                problem: actor.held_digest()
                for problem, actor in (brain._g9_actors or {}).items()
                if is_pairs(actor.factory) and "web" in actor.factory["composite"]
            }

    if not is_on() or brain._r2_fault is not None:
        return []
    take_words()
    take_inbox()
    known, answers = Known(), []
    for row in known.open(recipes()):
        names = [heard["name"] for heard in row["heard"]]
        try:
            answers.append(work_out(brain, row["problem"], row["sentence"], names, known))
        except WebRecordRefused:  # its group is gone; it stays on the list
            continue
        practice_rest(brain)
    known, now = Known(), recipes()
    told, due = known.to_ask(now)
    for question in told:
        ask(*question, "don't know")
    leave_list(known, ask_again(due), now)
    return [answer for answer in answers if answer]


#: seconds between two looks when nothing waits
EVERY = 3600.0


def look_if_due(brain, looked, now):
    """For the daemon, once per cycle, after the web test has passed and the owner said yes
    (docs/handoff/rule-correction-1228/DESIGN-1228-r2.md, section 5): look again when a new word of the owner's
    or a new answer waits, or EVERY seconds after the last look. Never while the brain practises, a trial is open
    or it has a fault, and never without the lookup's own switch. Returns `looked` for the next call: when it
    last looked and which files waited then. A look that failed counts, so it is not tried in every cycle."""
    if (
        not is_on()
        or brain._practising
        or getattr(brain._night_practice, "running", False)  # practice in pieces, between two too
        or brain._g9_trial is not None
        or brain._r2_fault is not None
    ):
        return looked
    waits = set()
    for path in [p for box in ("owner", "inbox") for p in folder(box).glob("*.json")]:
        try:
            waits.add((str(path), path.stat().st_mtime_ns))
        except OSError:  # it went while it was listed, or can't be read now: it doesn't count
            continue
    if looked is not None and waits <= looked[1] and now - looked[0] < EVERY:
        return looked
    try:
        look_again(brain)
    except Exception as e:
        print(f"[web-think] look-again err: {type(e).__name__}: {e}", flush=True)
    return now, waits


def main():
    from contextlib import nullcontext
    from types import SimpleNamespace

    from snn_data_lake.readout.posed_problem import COMPOSITE_PAIRS
    from snn_data_lake.sensorimotor.web_records import (
        make_web_record,
        save_web_record,
        withdraw,
    )
    from snn_data_lake.substrate import home as _home

    line, no, yes = "higher than 4,000 m", *LABELS
    web = {"lines": [line, line], "yes": yes}
    stand_in = SimpleNamespace(  # says yes when its two answers differ
        factory={"composite": {"parts": ["a", "b"], "form": COMPOSITE_PAIRS, "web": web}},
        reader=SimpleNamespace(solved="yes"),
        read_held=lambda turns, parts: yes if parts[0] != parts[1] else no,
        held_digest=lambda: "0" * 64,
    )
    brain = SimpleNamespace(_g9_actors={"rule": stand_in}, _r2_lock=nullcontext(), _r2_fault=None)

    def source(site, says, address, licence):
        page = {"address": address, "fetched": "2026-12-27T08:19:00Z", "licence": licence}
        return {"source": site, "says": says, "raw": "m", "pages": [page | {"sha256": "0" * 64}]}

    def settled(name, says):
        wiki = "https://en.wikipedia.org/w/api.php"
        aster = "https://api.opentopodata.org/v1/aster30m?locations=1,1"
        sources = [
            source("en.wikipedia.org", says, wiki, "cc-by-sa-4.0"),
            source("api.opentopodata.org", says, aster, "lpdaac-aster-gdem-v3"),
        ]
        return make_web_record(name, line, sources)

    with _home.throwaway_home():
        for record in (settled("K2", "yes"), settled("Ben Nevis", "no")):
            save_web_record(record)
        assert work_out(brain, "rule", "?", ["K2", "Ben Nevis"]) is None, "off is the default"
        (folder() / "ON").touch()
        got = work_out(brain, "rule", "?", ["K2", "Ben Nevis"])
        assert got["answer"] == "yes" and Known().open() == []
        withdraw(got["heard"][0]["record"], "self-check")
        assert Known().open() == [got] and work_out(brain, "rule", "?", ["K2", "K2"]) is None
    print(
        "self-check OK: off by default, two web facts give one marked answer, and taking one back"
    )
    print("opens it again. The group here is a stand-in, and only the picker calls this.")


if __name__ == "__main__":
    main()
