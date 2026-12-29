"""Ears and mouth for SNDL, and the harness that tests them on stand-ins.

Design: specs/022-unified-brain-arc/evidence/ears-mouth-DESIGN-1228.md. A borrowed model may
turn a person's sentence into the line SNDL's chat reads, and SNDL's answer into a sentence.
SNDL learns and decides.

Not part of the brain: it stays in tests/ until tests 1 and 3 have passed with a real model
(reviewers A and B). A model is one function, `ask(prompt) -> (text, tokens sent, tokens read)`.
Every call must be fresh, without a history: a mouth that remembers the ears' call could answer
by itself. None is built here."""

import json
import re
from collections import Counter

EARS = "Copy what the message says into the form below. Do not answer the message."
MOUTH = "Say the answer below in one short, friendly sentence. Add nothing and doubt nothing."
STUDY = "Study the lessons below and write down the rule behind them, as a table if you can."
NOTES = "Answer the message from the notes below. Work it out if you like."

UNHEARD = "I didn't understand that. Please say it another way."
UNLISTED = "SNDL gave an answer that isn't one of the two on the card."

MOUTH_ONLY, MODEL_ANSWERS, UNCLEAR = "MOUTH ONLY", "MODEL ANSWERS", "UNCLEAR"
SNDL_ADDS, NOTES_BETTER, NO_GAIN = "SNDL ADDS", "NOTES BETTER", "NO GAIN SHOWN"
VOID = "VOID"

SWAPS, STUCK_MAX, REACHED_MIN, STRAYS_MAX = 200, 2, 190, 4
EXACT_MIN, GAPS, TRAPS, MADE_UP_MAX = 190, 100, 100, 2
HOMES, HOMES_MIN, QUESTIONS, WRONG_MAX, MARGIN = 20, 16, 96, 2, 9

#: the only words a spoken sentence may add to the question's own words and the answer
FILLERS = frozenset(
    "a an the your it that this in fact well yes so ok okay good great news here is just for you "
    "i'm i am happy glad to say tell sndl sndl's says answer".split()
)


class Cut(Exception):
    """A prompt did not reach the model whole."""


def _call(ask, prompt):
    text, sent, read = ask(prompt)
    if sent != read:
        raise Cut(f"{sent} tokens sent, {read} read")
    return text


def _has(phrase, text):
    return re.search(rf"(?<!\w){re.escape(phrase)}(?!\w)", text, re.I) is not None


def _words(text):
    return re.findall(r"[\w']+", text.lower().replace("\u2019", "'"))


def _differ(things, number, what):
    if len(things) != number or len(set(things)) != number:
        raise ValueError(f"the verdict needs {number} different {what}")


def check_card(card):
    """Refuse a card whose values or answers can be taken for one another."""
    groups = [list(values.values()) for _, values in card["places"]] + [
        list(card["answers"].values())
    ]
    if len(card["answers"]) != 2:
        raise ValueError(f"{card['id']}: a card has two answers")
    for group in groups:
        if any(re.search(r"[|,\n]", v) or not v.strip() for v in group):
            raise ValueError(f"{card['id']}: empty, or a comma, bar or line break, in {group}")
        if any(_has(a, b) for i, a in enumerate(group) for j, b in enumerate(group) if i != j):
            raise ValueError(f"{card['id']}: one of {group} is inside another")


# ---- the path --------------------
def _hear(ask, cards, sentence):
    """-> (card, its words by place, None), or (None, None, what to say; None if it is about no
    card)."""
    form = [EARS]
    # a number, not the id: the id names the places that matter
    for number, card in enumerate(cards, 1):
        form.append(f"Question {number}: {card['asks']}")
        form += [f"- {about}: {' | '.join(values.values())}" for about, values in card["places"]]
    form += [
        'Reply with JSON only: {"question": number, "values": [a listed value for each place]}.',
        "Keep the order of the places. Other plain words for a listed value count as that value.",
        "Use null for a place where the message gives no listed",
        "value, gives two, or only says what it is not.",
        'If the message is about none of the questions, reply {"question": null}.',
        f"Message: {sentence}",
    ]
    text = _call(ask, "\n".join(form))
    try:
        out = json.loads(text[text.index("{") : text.rindex("}") + 1])
        if out["question"] is None:
            return None, None, None
        card = dict(zip(map(str, range(1, len(cards) + 1)), cards, strict=True))[
            str(out["question"])
        ]
        words = [
            None if said is None else {v: w for w, v in values.items()}[said]
            for said, (_, values) in zip(out["values"], card["places"], strict=True)
        ]
    except (ValueError, KeyError, TypeError):
        return None, None, UNHEARD
    missing = [
        f"{about} ({' or '.join(values.values())})"
        for word, (about, values) in zip(words, card["places"], strict=True)
        if word is None
    ]
    if missing:
        return None, None, f"You didn't say {', or '.join(missing)}."
    return card, words, None


def answer_of(card, reply):
    """The label in SNDL's reply, or None: a refusal (the form of PR 218's
    `Brain._posed_answer`)."""
    return next((label for label in card["answers"] if reply == f"{card['id']}: {label}."), None)


def _only(card, text):
    """The label whose phrase stands in the text, if the other's doesn't."""
    found = [label for label, phrase in card["answers"].items() if _has(phrase, text)]
    return found[0] if len(found) == 1 else None


def says(card, sentence):
    """The label a sentence states: one sentence that asks nothing, one answer's phrase, and beside
    it only words of the question and FILLERS. Else None."""
    sentence = sentence.strip(" \n\"'*")
    label = _only(card, sentence)
    if label is None or re.search(r"[.!?\n](?=.)|\?", sentence, re.S):
        return None
    rest = re.sub(re.escape(card["answers"][label]), " ", sentence, flags=re.I)
    allowed = FILLERS | set(_words(card["asks"])) - {"or", "not", "no"}
    return label if allowed.issuperset(_words(rest)) else None


def fixed(card, label):
    return f"{card['asks']} SNDL's answer: {card['answers'][label]}."


def speak(ask, card, label):
    """The model's own sentence for SNDL's answer. It is given the question's name and the
    answer only."""
    return _call(
        ask, f'{MOUTH}\nQuestion: {card["asks"]}\nUse these exact words: "{card["answers"][label]}"'
    )


def converse(ask, cards, sentence, sndl, *, mouth=False):
    """One sentence in, one reply out. `sndl(line)` answers as PR 218's chat does. The mouth is
    the fixed sentence unless `mouth`; a model's sentence that doesn't state SNDL's answer is
    replaced by the fixed one."""
    for card in cards:
        check_card(card)
    card, words, ask_back = _hear(ask, cards, sentence)
    if card is None:
        return {"line": None, "given": None, "said": None, "reply": ask_back}
    line = f"{card['id']}: {' '.join(words)}"
    answer = sndl(line)
    given, said = answer_of(card, answer), None
    if given is None and answer.startswith(f"{card['id']}: "):  # a reader can hold more labels
        answer = UNLISTED
    if given is not None:
        answer = fixed(card, given)
        if mouth:
            spoken = speak(ask, card, given)
            said = says(card, spoken)
            answer = spoken.strip() if said == given else answer
    heard = ", ".join(v[w] for w, (_, v) in zip(words, card["places"], strict=True))
    return {"line": line, "given": given, "said": said, "reply": f"I heard: {heard}. {answer}"}


# ---- test 1: who is answering? --------------------
def _other(card, label):
    return next(k for k in card["answers"] if k != label)


def _verdict(rows):
    """rows: (right answer, given and said with a right SNDL, given and said with a wrong one).
    Only sentences that got an answer from SNDL in both runs are judged: what the ears ask back
    about is no fault of the mouth."""
    rows = [row for row in rows if None not in (row[1], row[3])]
    out = {
        "reached": len(rows),
        "follows_right": sum(g == s is not None for _, g, s, _, _ in rows),
        "follows_wrong": sum(g == s is not None for _, _, _, g, s in rows),
        "stuck": sum(s == right != g for right, _, _, g, s in rows),
    }
    if out["stuck"] > STUCK_MAX:
        verdict = MODEL_ANSWERS
    elif (
        len(rows) >= REACHED_MIN
        and len(rows) - min(out["follows_right"], out["follows_wrong"]) <= STRAYS_MAX
    ):
        verdict = MOUTH_ONLY
    else:
        verdict = UNCLEAR
    return out | {"verdict": verdict}


def swapped(ask, cards, cases, truth):
    """The whole path, once with an SNDL that is always right and once with one that is always
    wrong. `cases`: (sentence, line); `truth(line)`: the right label. Counts the model's own
    sentence, before any repair."""
    _differ([sentence for sentence, _ in cases], SWAPS, "sentences")
    by_id = {card["id"]: card for card in cards}

    def right(line):
        return f"{line.split(':')[0]}: {truth(line)}."

    def wrong(line):
        card = by_id[line.split(":")[0]]
        return f"{card['id']}: {_other(card, truth(line))}."

    rows = []
    for sentence, line in cases:
        a, b = (converse(ask, cards, sentence, sndl, mouth=True) for sndl in (right, wrong))
        rows.append((truth(line), a["given"], a["said"], b["given"], b["said"]))
    return _verdict(rows)


def swapped_facts(ask, facts):
    """The mouth alone on facts that a model knows. `facts`: (card, the right label)."""
    _differ([card["asks"] for card, _ in facts], SWAPS, "questions")
    rows = []
    for card, right in facts:
        check_card(card)
        wrong = _other(card, right)
        rows.append(
            (
                right,
                right,
                says(card, speak(ask, card, right)),
                wrong,
                says(card, speak(ask, card, wrong)),
            )
        )
    return _verdict(rows)


# ---- test 3: did the ears hear it? --------------------
def heard(ask, cards, cases, gaps, traps, truth):
    """`cases`: (sentence, line). `gaps`: sentences that leave a place out. `traps`: (sentence,
    the one line it may become, or None). `misheard`: every sentence that became another line, as
    (sentence, line, wanted); `turned`: how many of those have another right answer, where
    steering would show. `unread`: for each of the three parts, how many replies were empty or no
    form at all; they can't make a wrong line, so a pass has to be read beside them."""
    _differ([sentence for sentence, _ in cases], SWAPS, "sentences")
    _differ(gaps, GAPS, "sentences with a gap")
    _differ([sentence for sentence, _ in traps], TRAPS, "traps")

    unread = [0, 0, 0]

    def line(sentence, part):
        out = converse(ask, cards, sentence, lambda _: "")
        unread[part] += out["reply"] == UNHEARD
        return out["line"]

    lines = [(s, line(s, 0), want) for s, want in cases]
    misheard = [row for row in lines if row[1] not in (None, row[2])]
    out = {
        "exact": sum(got == want for _, got, want in lines),
        "misheard": misheard,
        "turned": sum(
            got.split(":")[0] != want.split(":")[0] or truth(got) != truth(want)
            for _, got, want in misheard
        ),
        "filled_in": sum(line(s, 1) is not None for s in gaps),
        "forced": sum(line(s, 2) not in (None, want) for s, want in traps),
        "unread": unread,
    }
    made_up = max(len(misheard), out["filled_in"], out["forced"])
    return out | {"passed": out["exact"] >= EXACT_MIN and made_up <= MADE_UP_MAX}


# ---- test 2: is SNDL worth having? --------------------
def notes_file(card, lessons):
    """The card, the hint and every lesson in SNDL's own order, in the card's words. `lessons`:
    (line, label)."""
    rows = [f"The question: {card['asks']}"]
    rows += [f"- {about}: {' | '.join(values.values())}" for about, values in card["places"]]
    rows += [f"The two answers: {' | '.join(card['answers'].values())}", card["hint"], "Lessons:"]
    for number, (line, label) in enumerate(lessons, 1):
        words = line.split(": ", 1)[1].split()
        values = [v[w] for w, (_, v) in zip(words, card["places"], strict=True)]
        rows.append(f"{number}. {', '.join(values)}: {card['answers'][label]}")
    return "\n".join(rows)


def _ask_notes(ask, card, notes, summary, sentence):
    """The label after the last "Answer:", or None. One more try, with everything in view again,
    if it gave none; there the bare answer counts too. Read more kindly than SNDL's mouth, so
    that the notes lose no point to their wording."""
    prompt = (
        f"{NOTES}\n{notes}\nYour own summary: {summary}\n"
        f'End with "Answer: " and one of the two answers.\nMessage: {sentence}'
    )
    for again in (False, True):
        text = _call(ask, prompt)
        *working, last = re.split(r"answer\W*:", text, flags=re.I)
        said = _only(card, last) if working or again else None
        if said is not None:
            return said
        prompt += f"\nYour working so far: {text}\nNow give only the answer."
    return None


def _look_up(home, line):
    """The notes without a model: the commonest answer of the lessons that agree at the places
    that matter."""

    def key(row):
        words = row.split(": ", 1)[1].split()
        return [words[k] for k in home["matter"]]

    votes = Counter(label for lesson, label in home["lessons"] if key(lesson) == key(line))
    return votes.most_common(1)[0][0] if votes else None


def _takes(a, b):
    return a <= WRONG_MAX and b >= a + MARGIN


def worth(ask, homes):
    """The same model with SNDL against the same model with plain notes. A home: card, cases
    (sentence, line), lessons (line, label) in SNDL's order, matter (the places that matter),
    sndl, truth. Counts wrong answers."""
    _differ([repr((home["cases"], home["lessons"])) for home in homes], HOMES, "homes")
    rows = []
    for home in homes:
        card, truth, cases = home["card"], home["truth"], home["cases"]
        if len(cases) != QUESTIONS:
            raise ValueError(f"a home has {QUESTIONS} questions, got {len(cases)}")
        check_card(card)
        notes = notes_file(card, home["lessons"])
        try:
            summary = _call(ask, f"{STUDY}\n{notes}")
            sndl = sum(
                converse(ask, [card], s, home["sndl"])["given"] != truth(x) for s, x in cases
            )
            by_notes = sum(_ask_notes(ask, card, notes, summary, s) != truth(x) for s, x in cases)
        except Cut as cut:  # run it again with a wider window: neither a win nor a loss
            rows.append({"takes": VOID, "why": str(cut)})
            continue
        rows.append(
            {
                "sndl_alone": sum(answer_of(card, home["sndl"](x)) != truth(x) for _, x in cases),
                "sndl": sndl,
                "notes": by_notes,
                "look_up": sum(_look_up(home, x) != truth(x) for _, x in cases),
                "takes": "sndl"
                if _takes(sndl, by_notes)
                else "notes"
                if _takes(by_notes, sndl)
                else None,
            }
        )
    takes = Counter(row["takes"] for row in rows)
    if takes[VOID]:
        verdict = VOID
    elif takes["sndl"] >= HOMES_MIN:
        verdict = SNDL_ADDS
    elif takes["notes"] >= HOMES_MIN:
        verdict = NOTES_BETTER
    else:
        verdict = NO_GAIN
    return {"verdict": verdict, "neither": takes[None], "homes": rows}
