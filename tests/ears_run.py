"""Tests 1 and 3 of ears_mouth.py with a real model: the contest's Gemma, asked by the contest's own
program. Text: specs/022-unified-brain-arc/evidence/ears-mouth-MODEL-RUN-1229.md.

usage: python ears_run.py write FILE                         the practice sentences
       python ears_run.py no-model FILE                      test 3 by the first card word found
       python ears_run.py heard|facts|rules FILE CONTEST OUT  one test with the model
CONTEST is the folder with contest.py.

NEVER RUN with a model. A run needs Luan's yes and an Ollama server that colab_run.py of the contest
has set up on the same machine; without one it stops at the first call. There it needs only
ears_mouth.py and FILE, not the brain. `write` and `no-model` need the repository and no model."""

import hashlib
import itertools
import json
import pathlib
import sys

import ears_mouth as em

#: gemma4:12b, the file the contest uses (DIGEST in its colab_run.py)
DIGEST = "6114515d63c17436a7c0417d82820ac65ad643e2806c5a3c89cb62846436ed0b"
MOST = 400  # tokens of a reply
KNOW = "Answer the question with one of the two answers below, and with nothing else."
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
        "cases": t.CASES,
        "gaps": t.GAP_SENTENCES,
        "traps": t.TRAPS,
        "facts": t._facts(),
        "truth": truth,
    }
    pathlib.Path(path).write_text(json.dumps(data, indent=1), encoding="utf-8")


def asker(model):
    """The contest's `Model` as the harness's `ask`: one message a call, no thinking, temperature 0.
    It stops the whole run itself if a prompt did not arrive whole, so both counts are the same
    here. A prompt asked twice is asked once; the kept reply would be the same. A reply that was
    cut says nothing."""
    if model.digest != DIGEST:
        raise SystemExit(f"STOP: the model file is {model.digest}, not {DIGEST}")

    def ask(prompt):
        row = model.ask(("ears-mouth", _sha(prompt.encode())[:16]), prompt, MOST)
        ask.prompts.add(prompt)
        return "" if row["cut"] else row["said"], row["read"], row["read"]

    ask.prompts = set()
    return ask


def knows(ask, facts):
    """How many facts the model gets right by itself. Only then can a mouth be seen correcting."""
    known = 0
    for card, right in facts:
        said, _, _ = ask(f"{KNOW}\n{card['asks']}\n{' | '.join(card['answers'].values())}")
        known += em._only(card, said) == right
    return known


def run(test, data, ask):
    missing = {line for card in data["cards"] for line in lines_of(card)} - data["truth"].keys()
    if missing:
        raise SystemExit(f"STOP: {len(missing)} lines have no right answer, one is {min(missing)}")
    truth = data["truth"].__getitem__
    if test == "rules":
        out = em.swapped(ask, data["cards"], data["cases"], truth)
        return out | {"about": "the wiring only: see different_prompts"}
    if test == "facts":
        out = em.swapped_facts(ask, data["facts"]) | {"known": knows(ask, data["facts"])}
        return out if out["known"] >= KNOWN_MIN else out | {"verdict": NO_VERDICT}
    if test == "heard":
        parts = (data[k] for k in ("cases", "gaps", "traps"))
        return em.heard(ask, data["cards"], *parts, truth)
    raise SystemExit(f"STOP: no test {test}")


def main(test, path, contest_folder=None, out=None):
    if test == "write":
        return write(path)
    body = pathlib.Path(path).read_bytes()
    if test == "no-model":
        import test_ears_mouth as t

        return print(json.dumps(run("heard", json.loads(body), t.WordFinder()), indent=1))
    sys.path.insert(0, contest_folder)
    import contest

    ask = asker(contest.Model(out))
    result = run(test, json.loads(body), ask)
    result |= {
        "test": test,
        "different_prompts": len(ask.prompts),
        "model": DIGEST,
        "sentences": _sha(body),
        "harness": _sha(pathlib.Path(em.__file__).read_bytes()),
        "program": _sha(pathlib.Path(__file__).read_bytes()),
        "contest": _sha(pathlib.Path(contest.__file__).read_bytes()),
    }
    text = json.dumps(result, indent=1)
    pathlib.Path(out, f"{test}.json").write_text(text, encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main(*sys.argv[1:])
