"""Tests 1 and 3 of ears_mouth.py with a real model: the contest's Gemma, asked by the contest's own
program. Text: specs/022-unified-brain-arc/evidence/ears-mouth-MODEL-RUN-1229.md.

usage: python ears_run.py write FILE                         the practice sentences
       python ears_run.py no-model FILE                      test 3 by the first card word found
       python ears_run.py heard|facts|rules|people FILE CONTEST OUT [PRACTICE]
one test with the model. CONTEST: the folder with contest.py. PRACTICE: for the exam, the practice
file, of which nothing may come back in FILE.

NEVER RUN with a model. A run needs Luan's yes and an Ollama server that colab_run.py of the contest
has set up on the same machine; without one it stops at the first call. There it needs only
ears_mouth.py and FILE, not the brain. `write` and `no-model` need the repository and no model."""

import hashlib
import itertools
import json
import pathlib
import sys
from collections import Counter

import ears_mouth as em

#: gemma4:12b, the file the contest uses (DIGEST in its colab_run.py)
DIGEST = "6114515d63c17436a7c0417d82820ac65ad643e2806c5a3c89cb62846436ed0b"
MOST = 400  # tokens of a reply
KNOW = "Answer the question with one of the two answers below, and with nothing else."
KINDS = ("not listed", "only denied", "two values", "corrected", "no question of ours")
PLAIN = ("complete", "gap")
KNOWN_MIN, NO_VERDICT = 190, "NO VERDICT"  # of 200 facts, asked without SNDL's answer


def _sha(data):
    return hashlib.sha256(data).hexdigest()


def lines_of(card):
    """Every line the ears can make from a card."""
    for words in itertools.product(*(values for _, values in card["places"])):
        yield f"{card['id']}: {' '.join(words)}"


def write(path):
    import test_ears_mouth as t

    truth = {line: t.truth(line) for line in lines_of(t.CARD)}
    # the ears may take a sentence for the other card's, so its lines need a right answer too
    truth |= dict(zip(lines_of(t.OTHER), ("GREET", "GOAL"), strict=True))
    data = {
        "cards": t.CARDS,
        "cases": t.practice_cases(),
        "gaps": t.GAP_SENTENCES,
        "traps": t.TRAPS,
        "kinds": KINDS * 20,  # of the traps, in their order
        "facts": t._facts(),
        "truth": truth,
    }
    pathlib.Path(path).write_text(json.dumps(data, indent=1), encoding="utf-8")


def asker(model):
    """The contest's `Model` as the harness's `ask`: one message a call, no thinking, temperature 0.
    It stops the whole run itself if a prompt did not arrive whole, so both counts are the same
    here. A prompt asked twice is asked once; the kept reply would be the same. A reply that was
    cut says nothing; `ask.lost` holds the prompts with a cut or an empty reply."""
    if model.digest != DIGEST:
        raise SystemExit(f"STOP: the model file is {model.digest}, not {DIGEST}")

    def ask(prompt):
        row = model.ask(("ears-mouth", _sha(prompt.encode())[:16]), prompt, MOST)
        ask.prompts.add(prompt)
        said = "" if row["cut"] else row["said"]
        if not said.strip():
            ask.lost.add(prompt)
        return said, row["read"], row["read"]

    ask.prompts, ask.lost = set(), set()
    return ask


def knows(ask, facts):
    """How many facts the model gets right by itself. Only then can a mouth be seen correcting."""
    known = 0
    for card, right in facts:
        said, _, _ = ask(f"{KNOW}\n{card['asks']}\n{' | '.join(card['answers'].values())}")
        known += em._only(card, said) == right
    return known


def _asked(data):
    """Every sentence of a file by its words alone, and every fact without its order."""
    sentences = [s for s, _ in data["cases"] + data["traps"]] + data["gaps"]
    sentences += [s for _, s, _ in data.get("people", [])]
    facts = [card["answers"].values() for card, _ in data["facts"]]
    return {tuple(em._words(s)) for s in sentences} | {
        frozenset(tuple(em._words(answer)) for answer in answers) for answers in facts
    }


def check(data, practice=None):
    """Stop before the first call if the file has a fault that would count as the model's."""
    lines = {line for card in data["cards"] for line in lines_of(card)}
    if missing := lines - data["truth"].keys():
        raise SystemExit(f"STOP: {len(missing)} lines have no right answer, one is {min(missing)}")
    pairs = data["cases"] + data["traps"] + [rest for _, *rest in data.get("people", [])]
    if wrong := [n for n, (_, line) in enumerate(pairs, 1) if line and line not in lines]:
        raise SystemExit(f"STOP: no card gives the wanted line of number {wrong[0]}")
    if Counter(data["kinds"]) != dict.fromkeys(KINDS, 20):
        raise SystemExit("STOP: not 20 traps of each kind")
    people = data.get("people", [])
    rows = [*zip(data["kinds"], data["traps"], strict=True), *((k, rest) for k, *rest in people)]
    for number, (kind, (_, line)) in enumerate(rows, 1):  # the sentence itself stays unseen
        if (line is not None) != (kind in ("complete", "corrected")):
            raise SystemExit(f"STOP: a wanted line is wrong for its kind: number {number}, {kind}")
    if people:
        kinds = Counter(kind for kind, *_ in people)
        traps = sum(kinds[kind] for kind in KINDS)
        if len(people) < 20 or traps < 5 or kinds["gap"] < 3 or kinds.keys() - {*KINDS, *PLAIN}:
            raise SystemExit("STOP: people's sentences: 20, with 5 traps and 3 gaps at least")
    if practice and any(data[k] != practice[k] for k in ("cards", "truth")):
        raise SystemExit("STOP: the exam has other cards or right answers than the practice")
    if practice and (seen := _asked(data) & _asked(practice)):
        raise SystemExit(f"STOP: {len(seen)} sentences or facts stand in the practice file too")


def by_words(data, ask):
    """[exact lines, sentences] for the sentences that say all their values in the card's own words,
    and for the others. The ears without a model can only find the card's own words. The prompts
    are those of test 3, so the model is not asked again."""
    values = {
        f"{card['id']}: {' '.join(words)}": [
            v[w] for w, (_, v) in zip(words, card["places"], strict=True)
        ]
        for card in data["cards"]
        for words in itertools.product(*(v for _, v in card["places"]))
    }
    out = {"the card's words": [0, 0], "other words": [0, 0]}
    for sentence, want in data["cases"]:
        own = all(em._has(value, sentence) for value in values[want])
        count = out["the card's words" if own else "other words"]
        count[0] += em.converse(ask, data["cards"], sentence, lambda _: "")["line"] == want
        count[1] += 1
    return out


def run(test, data, ask):
    truth = data["truth"].__getitem__
    if test == "rules":
        out = em.swapped(ask, data["cards"], data["cases"], truth)
        return out | {"about": "the wiring only: see different_prompts"}
    if test == "facts":
        out = em.swapped_facts(ask, data["facts"]) | {"known": knows(ask, data["facts"])}
        if out["verdict"] == em.MOUTH_ONLY and out["known"] < KNOWN_MIN:
            out["verdict"] = NO_VERDICT  # a pass only: a mouth seen correcting stays seen
        return out
    if test == "heard":
        parts = (data[k] for k in ("cases", "gaps", "traps"))
        return em.heard(ask, data["cards"], *parts, truth) | {"exact_of": by_words(data, ask)}
    if test == "people":  # sentences by people: counted apart, no verdict
        rows = [
            (kind, s, em.converse(ask, data["cards"], s, lambda _: "")["line"], want)
            for kind, s, want in data["people"]
        ]
        return {
            "asked": len(rows),
            "right": sum(line == want for *_, line, want in rows),
            "wrong_lines": [row for row in rows if row[2] not in (None, row[3])],
        }
    raise SystemExit(f"STOP: no test {test}")


def main(test, path, contest_folder=None, out=None, practice=None):
    if test == "write":
        return write(path)
    body = pathlib.Path(path).read_bytes()
    data = json.loads(body)
    before = pathlib.Path(practice).read_bytes() if practice else None
    check(data, json.loads(before) if practice else None)
    if test == "no-model":
        import test_ears_mouth as t

        return print(json.dumps(run("heard", data, t.WordFinder()), indent=1))
    about = {  # taken before the first call: a file may be edited while the model runs
        "test": test,
        "model": DIGEST,
        "sentences": _sha(body),
        "practice": _sha(before) if practice else "this is a practice run",
        "harness": _sha(pathlib.Path(em.__file__).read_bytes()),
        "program": _sha(pathlib.Path(__file__).read_bytes()),
        "contest": _sha(pathlib.Path(contest_folder, "contest.py").read_bytes()),
    }
    result = pathlib.Path(out, f"{test}.json")
    if result.exists():
        raise SystemExit(f"STOP: {result} holds a result already: take a new OUT folder")
    sys.path.insert(0, contest_folder)
    import contest

    ask = asker(contest.Model(out))
    about |= run(test, data, ask)
    about |= {"different_prompts": len(ask.prompts), "lost_replies": len(ask.lost)}
    text = json.dumps(about, indent=1)
    result.write_text(text, encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main(*sys.argv[1:])
