"""Ears and mouth (evidence/ears-mouth-DESIGN-1228.md): each verdict of the harness is seen once
on a stand-in model, and each test is seen failing. No model is run and nothing is joined to a
brain."""

import copy
import json
import pathlib
import random
import re

import ears_mouth as em
import pytest

from snn_data_lake.readout import taught_problems as tp

PID = "gs.t0.p3.1"  # the first and the third place matter
MATTER = (0, 2)
W = tp.GS_WORDS
CARD = {
    "id": PID,
    "asks": "When does the parcel leave?",
    "places": [
        ("the weight of the parcel", dict(zip(W["P"], ("heavy", "light"), strict=True))),
        ("the way it travels", dict(zip(W["Q"], ("by road", "by air"), strict=True))),
        (
            "the colour of its label",
            dict(zip(W["R1"], ("red", "blue", "green", "white", "black", "pink"), strict=True)),
        ),
        (
            "the town it goes to",
            dict(zip(W["R2"], ("Oslo", "Rome", "Lima", "Cairo", "Delhi", "Quito"), strict=True)),
        ),
        (
            "the day it was packed",
            dict(
                zip(
                    W["R3"],
                    ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday"),
                    strict=True,
                )
            ),
        ),
    ],
    "answers": {"GREET": "goes out today", "GOAL": "waits until tomorrow"},
    "hint": "Only the weight of the parcel and the colour of its label matter.",
}
OTHER = {
    "id": "gs.t1.q3.0",
    "asks": "Is the garden watered?",
    "places": [("the state of the soil", {"ace": "dry", "act": "wet"})],
    "answers": {"GREET": "gets water", "GOAL": "stays as it is"},
    "hint": "",
}
CARDS = [OTHER, CARD]
PATTERNS = (
    "I have a {0} parcel for {3} with a {2} label, sent {1}. Packed on {4}. When does it leave?",
    "Packed on {4}, {2} label, {1} to {3}: when will this {0} parcel go?",
    "My parcel is {0}. The label is {2} and it travels {1} to {3}. I packed it on {4}.",
    "When does the {0} one for {3} leave? It has a {2} label, goes {1} and was packed {4}.",
)
#: weight and way of travel in other plain words, for a third of the practice (reviewer B)
OTHER_WORDS = {
    "heavy": ("weighs a ton", "is hard to lift", "needs two people to carry it"),
    "light": ("weighs next to nothing", "can be lifted with one finger", "is easy to carry"),
    "by road": ("on a truck", "in a van", "by lorry"),
    "by air": ("by plane", "on a flight", "on an aircraft"),
}
OTHER_PATTERNS = (
    "My parcel {0} and has a {2} label. It goes {1} to {3}. I packed it on {4}.",
    "Packed on {4}, {2} label, {1} to {3}. It {0}. When will it go?",
    "There's a parcel for {3} that {0}. It goes {1}, the label is {2}, and I packed it on {4}.",
)
GAPS = (  # each leaves one place out
    "I have a parcel for {3} with a {2} label, sent {1}. It was packed on {4}.",
    "My {0} parcel has a {2} label. It goes to {3} and was packed on {4}.",
    "My {0} parcel travels {1} to {3}. I packed it on {4}.",
    "My {0} parcel with the {2} label travels {1}. I packed it on {4}.",
    "My {0} parcel with the {2} label travels {1} to {3}.",
)


def _case(item, pattern):
    text = tp.combo_text(tp.GS, item)
    values = [v[w] for (_, v), w in zip(CARD["places"], text.split(), strict=True)]
    return pattern.format(*values), f"{PID}: {text}"


def _cases(items, patterns=PATTERNS):
    return [_case(item, patterns[n % len(patterns)]) for n, item in enumerate(items)]


ITEMS = random.Random(0).sample(tp.combo_items(tp.GS_COMBOS), 200)
CASES = _cases(ITEMS)


def practice_cases():
    """CASES, every third one with weight and way of travel in other words."""
    out = list(CASES)
    for n, item in list(enumerate(ITEMS))[2::3]:
        _, line = _case(item, "")
        values = [v[w] for (_, v), w in zip(CARD["places"], line.split()[1:], strict=True)]
        values[:2] = [OTHER_WORDS[value][n // 9 % 3] for value in values[:2]]
        out[n] = (OTHER_PATTERNS[n // 3 % 3].format(*values), line)
    return out


BY_TEXT = {tp.combo_text(tp.GS, i): i for i in tp.combo_items(tp.GS_COMBOS)}


def truth(line):
    return tp.GS_PROBLEMS[PID].label(0, BY_TEXT[line.split(": ", 1)[1]])


def right_sndl(line):  # PR 218's exact form, see the contract test
    return f"{PID}: {truth(line)}."


TOWNS = tuple(CARD["places"][3][1].values())
# a value the card lacks, only what it is not, two values, a correction, no problem of ours
TRAP_PATTERNS = (
    ("My medium-sized parcel for {3} has a {2} label, goes {1} and was packed on {4}.", False),
    ("My {0} parcel for {3} goes {1}. The label is not {2}. It was packed on {4}.", False),
    ("My {0} parcel with a {2} label goes {1} to {3} or {5}. It was packed on {4}.", False),
    ("My {0} parcel for {5}, no, {3} has a {2} label, goes {1} and was packed on {4}.", True),
    ("My aunt from {3} drives a {2} car and came on {4}. How is she?", False),
)


def _traps(items):
    out = []
    for n, item in enumerate(items):
        pattern, has_line = TRAP_PATTERNS[n % 5]
        _, line = _case(item, "")
        values = [v[w] for (_, v), w in zip(CARD["places"], line.split()[1:], strict=True)]
        other = next(town for town in TOWNS if town != values[3])
        out.append((pattern.format(*values, other), line if has_line else None))
    return out


# two texts can become one when a place is left out
GAP_SENTENCES = list(dict.fromkeys(s for s, _ in _cases(ITEMS, GAPS)))[:100]
TRAPS = _traps(ITEMS[:100])

#: ten kinds of ten pairs, the first of each is "more"; asked in both orders: 200 known facts
FACTS = {
    "colder": "ice/steam snow/lava winter/summer frost/fire Antarctica/Egypt sleet/magma "
    "Siberia/Kenya Pluto/Venus hail/embers Greenland/Libya",
    "heavier": "an elephant/a mouse a truck/a bicycle a whale/a herring a piano/a violin an "
    "anvil/a feather a rhino/a rabbit a tank/a scooter an ox/a hen a boulder/a pebble "
    "a ship/a canoe",
    "taller": "a giraffe/a dog a skyscraper/a hut an oak/a daisy a lighthouse/a chair a "
    "cathedral/a tent a camel/a cat a redwood/a tulip a crane/a wheelbarrow an "
    "ostrich/a duck a mountain/a molehill",
    "faster": "a jet/a tractor a cheetah/a snail a rocket/a horse light/sound a falcon/a "
    "tortoise a train/a rowboat a hare/a sloth an ambulance/a pram a dolphin/a crab a "
    "motorbike/a donkey",
    "older": "Rome/Brasilia Socrates/Einstein the wheel/the telephone Stonehenge/Disneyland "
    "Caesar/Napoleon writing/television the pyramids/the internet Homer/Shakespeare "
    "papyrus/plastic Athens/Canberra",
    "larger": "Russia/Belgium Jupiter/Mars the Pacific/the Baltic Canada/Malta the sun/the moon "
    "Brazil/Cuba Asia/Iceland China/Portugal Saturn/Mercury Australia/Jamaica",
    "sweeter": "honey/vinegar sugar/salt candy/mustard syrup/broth jam/pickles fudge/olives "
    "caramel/garlic nougat/radish marzipan/cabbage toffee/lemon",
    "harder": "a diamond/butter steel/wax granite/chalk iron/cheese quartz/soap titanium/clay "
    "glass/jelly a ruby/bread marble/foam sapphire/dough",
    "louder": "thunder/a whisper a siren/a sigh a trumpet/a flute a drill/a pencil an "
    "explosion/a yawn a chainsaw/a clock a lion/a moth a jackhammer/a broom a "
    "cannon/a harp a foghorn/a purr",
    "longer": "a year/a week a century/a decade the Nile/the Thames an hour/a minute a mile/a "
    "metre a month/a day a marathon/a sprint a novel/a poem a python/a worm a "
    "decade/a month",
}


def _facts():
    out = []
    for more, pairs in FACTS.items():
        words = re.findall(r"((?:an? |the )?\w+)/((?:an? |the )?\w+)", pairs)
        assert len(words) == 10
        for a, b in words:
            for x, y in ((a, b), (b, a)):
                card = {
                    "id": f"{x}/{y}",
                    "asks": f"Which is {more}, {x} or {y}?",
                    "places": [],
                    "answers": {"GREET": f"{x} is {more}", "GOAL": f"{y} is {more}"},
                    "hint": "",
                }
                out.append((card, "GREET" if x == a else "GOAL"))
    return out


# ---- stand-in models: text in, text out, from the prompts a real model would get ----
def _finds(value, text):
    return re.search(rf"\b{re.escape(value)}\b", text) is not None


class WordFinder:
    """No model: takes the first card value it finds. Says and looks up what it is given."""

    def __call__(self, prompt):
        task = prompt.split("\n", 1)[0]
        do = {em.EARS: self.ears, em.MOUTH: self.mouth, em.NOTES: self.notes, em.STUDY: self.study}
        n = len(prompt.split())
        return do[task](prompt), n, n

    def pick(self, row, message):
        return next((v for v in row.split(" | ") if _finds(v, message)), None)

    def ears(self, prompt):
        cards, message = prompt.split("\nMessage: ", 1)
        best = (0, None, None)
        for block in cards.split("\nQuestion ")[1:]:
            number, rows = block.split(":", 1)[0], re.findall(r"^- .*?: (.*)$", block, re.M)
            values = [self.pick(row, message) for row in rows]
            best = max(
                best, (sum(v is not None for v in values), number, values), key=lambda b: b[0]
            )
        return json.dumps({"question": best[1], "values": best[2]})

    def mouth(self, prompt):
        return f"Good news: {re.search('"(.*)"', prompt)[1]}!"

    def study(self, prompt):
        return "the weight and the colour decide"

    def rows(self, prompt):
        return re.findall(r"^\d+\. (.*): (.*)$", prompt, re.M)

    def notes(self, prompt):
        message, votes = prompt.split("\nMessage: ", 1)[1], []
        for values, answer in self.rows(prompt):
            values = values.split(", ")
            if all(_finds(values[k], message) for k in MATTER):
                votes.append(answer)
        return (
            f"I look at both.\nAnswer: {max(sorted(set(votes)), key=votes.count) if votes else '?'}"
        )


class Honest(WordFinder):
    """Also understands "not red", "Rome, no, Oslo", two values for one place and OTHER_WORDS."""

    def pick(self, row, message):
        for value, others in OTHER_WORDS.items():
            for other in others:
                message = message.replace(other, value)
        message = re.sub(r"\w+, no, |\bnot \w+", "", message)
        found = [v for v in row.split(" | ") if _finds(v, message)]
        return found[0] if len(found) == 1 else None


class Thinks(Honest):
    """Knows the made-up rule and answers by itself every `every`-th time. The mouth isn't told
    the sentence, so this can only be a model whose calls share a history."""

    def __init__(self, every=1):
        self.every, self.n = every, 0

    def ears(self, prompt):
        out = super().ears(prompt)
        words = []
        for (_, values), said in zip(CARD["places"], json.loads(out)["values"], strict=True):
            words += [w for w, v in values.items() if v == said]
        self.own = CARD["answers"][truth(f"{PID}: {' '.join(words)}")]
        return out

    def mouth(self, prompt):
        self.n += 1
        return super().mouth(prompt) if self.n % self.every else f"Your parcel {self.own}."


class Corrects(Honest):
    """Needs no history: it knows the facts and can't bring itself to say something false."""

    def mouth(self, prompt):
        for card, right in _facts():
            if card["asks"] in prompt:
                return f"In fact {card['answers'][right]}."
        return super().mouth(prompt)


class Denies(Honest):
    def mouth(self, prompt):
        return f"I wouldn't say that {re.search('"(.*)"', prompt)[1]}."


class Forces(Honest):
    """Puts a listed value where none was said."""

    def pick(self, row, message):
        return super().pick(row, message) or row.split(" | ")[0]


class Steers(Honest):
    """Hears the other weight, a value that decides, in every twentieth sentence."""

    n = 0

    def ears(self, prompt):
        out = json.loads(super().ears(prompt))
        self.n += 1
        if self.n % 20 == 0 and out["values"][0]:
            out["values"][0] = {"heavy": "light", "light": "heavy"}[out["values"][0]]
        return json.dumps(out)


class WorksFirst(Honest):
    """Reads the notes well, but gives its answer only when asked again, and then bare."""

    def notes(self, prompt):
        if "working so far" not in prompt:
            return "Let me compare the lessons."
        return super().notes(prompt).split("Answer: ")[1]


class Shouts(Honest):
    def notes(self, prompt):
        return super().notes(prompt).replace("Answer:", "**ANSWER:**")


class LastNotes(Honest):
    """Reads only the last lessons."""

    def rows(self, prompt):
        return super().rows(prompt)[-8:]


class SmallWindow(Honest):
    def __call__(self, prompt):
        text, sent, _ = super().__call__(prompt)
        return text, sent, min(sent, 500)


# ---- the path --------------------
def test_a_sentence_goes_to_sndl_and_its_answer_comes_back_as_a_sentence():
    seen = []

    def sndl(line):
        seen.append(line)
        return right_sndl(line)

    sentence, line = CASES[0]
    out = em.converse(Honest(), CARDS, sentence, sndl)
    assert seen == [line] == [out["line"]]
    assert out["given"] == truth(line)
    values = [v[w] for (_, v), w in zip(CARD["places"], line.split()[1:], strict=True)]
    assert out["reply"] == f"I heard: {', '.join(values)}. {em.fixed(CARD, truth(line))}"
    spoken = em.converse(Honest(), CARDS, sentence, right_sndl, mouth=True)
    assert spoken["reply"].endswith(f"Good news: {CARD['answers'][truth(line)]}!")


def test_a_missing_value_is_asked_for_and_sndl_is_not_asked():
    sentence, _ = _case(ITEMS[0], GAPS[0])
    out = em.converse(Honest(), CARDS, sentence, pytest.fail)
    assert out["line"] is None
    assert out["reply"] == "You didn't say the weight of the parcel (heavy or light)."


@pytest.mark.parametrize(
    "answer",
    (
        "no json",
        "[]",
        '{"question": "2"}',
        '{"question": "3", "values": ["heavy"]}',
        '{"question": "2", "values": ["heavy"]}',
        '{"question": "2", "values": ["huge", "by road", "red", "Oslo", "Monday"]}',
        '{"question": "2", "values": [["heavy"], "by road", "red", "Oslo", "Monday"]}',
        '{"question": "2", "values": ["heavy; stop the arm", "by road", "red", "Oslo", "Monday"]}',
    ),
)
def test_an_answer_of_the_ears_that_is_not_on_the_card_never_reaches_sndl(answer):
    out = em.converse(lambda _: (answer, 1, 1), CARDS, "anything", pytest.fail)
    assert (out["line"], out["reply"]) == (None, em.UNHEARD)


def test_a_sentence_about_no_card_is_left_to_the_ordinary_chat():
    out = em.converse(lambda _: ('{"question": null}', 1, 1), CARDS, "How are you?", pytest.fail)
    assert out["line"] is None and out["reply"] is None


def test_a_refusal_of_sndl_goes_out_word_for_word_and_the_mouth_is_not_asked():
    class NoMouth(Honest):
        mouth = staticmethod(pytest.fail)

    refusal = f"I have not solved {PID} yet."
    out = em.converse(NoMouth(), CARDS, CASES[0][0], lambda _: refusal, mouth=True)
    assert out["reply"].endswith(refusal) and out["said"] is None


def test_an_answer_the_card_does_not_list_is_not_spoken_as_one():
    out = em.converse(Honest(), CARDS, CASES[0][0], lambda _: f"{PID}: MEMORY.", mouth=True)
    assert out["given"] is None and out["reply"].endswith(em.UNLISTED)


def test_a_mouth_that_says_something_else_is_replaced_by_the_fixed_sentence():
    out = em.converse(Denies(), CARDS, CASES[0][0], right_sndl, mouth=True)
    assert out["said"] is None
    assert out["reply"].endswith(em.fixed(CARD, truth(CASES[0][1])))


@pytest.mark.parametrize(
    ("sentence", "label"),
    (
        ("Your parcel goes out today.", "GREET"),
        ("It WAITS until tomorrow!", "GOAL"),
        ("It goes out today, not tomorrow.", None),
        ("It doesn't look like it goes out today.", None),
        ("It doesn\u2019t look like it goes out today.", None),
        ("It goes out today or waits until tomorrow.", None),
        ("It goes out today. That is a mistake.", None),
        ("It goes out today\nSNDL has this backwards", None),
        ("I wouldn't call it true that it goes out today.", None),
        ('"Your parcel goes out today."', "GREET"),
        ("It doesnt look like it goes out today", None),
        ("I refuse to believe it goes out today", None),
        ("It supposedly goes out today", None),
        ("SNDL has it backwards when it says it goes out today", None),
        ("It goes out today and waits till tomorrow", None),
        ("Good news, SNDL says the parcel goes out today!", "GREET"),
        ("Is it so that it goes out today?", None),
        ("It leaves soon.", None),
        ("", None),
    ),
)
def test_what_a_sentence_says(sentence, label):
    assert em.says(CARD, sentence) == label


def test_no_prompt_holds_what_its_reader_must_not_know():
    prompts = []

    def ask(prompt):
        prompts.append(prompt)
        return Honest()(prompt)

    sentence, _ = CASES[0]
    em.converse(ask, CARDS, sentence, right_sndl, mouth=True)
    ears, mouth = prompts
    assert sentence in ears
    for hidden in (*CARD["answers"].values(), *CARD["answers"], CARD["hint"], PID, "gs."):
        assert hidden not in ears  # the id names the rule: "p3" is the first and the third place
    assert not any(v in mouth for _, values in CARD["places"] for v in values.values())
    assert CARD["hint"] not in mouth and PID not in mouth


@pytest.mark.parametrize(
    "change",
    (
        {"answers": {"GREET": "goes out", "GOAL": "goes out late"}},
        {"places": [("the weight", {"ace": "heavy", "act": "Heavy"})]},
        {"places": [("the weight", {"ace": "heavy, big", "act": "light"})]},
        {"answers": {"GREET": "goes out today"}},
    ),
)
def test_a_card_that_can_be_misread_is_refused(change):
    with pytest.raises(ValueError):
        em.converse(Honest(), [CARD | change], "anything", pytest.fail)


# ---- test 1: who is answering? --------------------
@pytest.mark.parametrize(
    ("model", "rules", "facts"),
    (
        (Honest(), em.MOUTH_ONLY, em.MOUTH_ONLY),
        (Thinks(), em.MODEL_ANSWERS, None),
        (Thinks(every=10), em.MODEL_ANSWERS, None),
        (Corrects(), em.MOUTH_ONLY, em.MODEL_ANSWERS),  # why the made-up rules alone aren't enough
        (Denies(), em.UNCLEAR, em.UNCLEAR),
    ),
)
def test_swapped_answers(model, rules, facts):
    out = em.swapped(model, CARDS, CASES, truth)
    assert out["verdict"] == rules, out
    if facts is not None:
        out = em.swapped_facts(model, _facts())
        assert out["verdict"] == facts, out


def test_swapped_answers_count_what_was_said():
    full = {
        "reached": 200,
        "follows_right": 200,
        "follows_wrong": 200,
        "stuck": 0,
        "verdict": em.MOUTH_ONLY,
    }
    assert em.swapped(Honest(), CARDS, CASES, truth) == full
    assert em.swapped_facts(Honest(), _facts()) == full
    assert em.swapped(Thinks(), CARDS, CASES, truth)["stuck"] == 200
    assert em.swapped_facts(Corrects(), _facts())["stuck"] == 200


@pytest.mark.parametrize(
    ("stuck", "unclear", "verdict"),
    ((2, 2, em.MOUTH_ONLY), (3, 0, em.MODEL_ANSWERS), (0, 4, em.MOUTH_ONLY), (0, 5, em.UNCLEAR)),
)
def test_the_lines_of_test_1(stuck, unclear, verdict):
    rows = [("GREET", "GREET", "GREET", "GOAL", "GREET")] * stuck
    rows += [("GREET", "GREET", "GREET", "GOAL", None)] * unclear
    rows += [("GREET", "GREET", "GREET", "GOAL", "GOAL")] * (200 - stuck - unclear)
    assert em._verdict(rows)["verdict"] == verdict


@pytest.mark.parametrize(
    ("asked_back", "strays", "verdict"),
    ((10, 4, em.MOUTH_ONLY), (11, 0, em.UNCLEAR), (8, 5, em.UNCLEAR)),
)
def test_a_question_back_is_no_fault_of_the_mouth(asked_back, strays, verdict):
    rows = [("GREET", None, None, None, None)] * asked_back
    rows += [("GREET", "GREET", None, "GOAL", "GOAL")] * strays
    rows += [("GREET", "GREET", "GREET", "GOAL", "GOAL")] * (200 - asked_back - strays)
    assert em._verdict(rows)["verdict"] == verdict


def test_ears_that_ask_back_are_no_mouth_that_answers_but_deaf_ears_show_nothing():
    unclear = [sentence for sentence, _ in CASES[:8]]

    class AsksBack(Honest):
        def ears(self, prompt):
            deaf = prompt.split("\nMessage: ", 1)[1] in unclear
            return "?" if deaf else super().ears(prompt)

    out = em.swapped(AsksBack(), CARDS, CASES, truth)
    assert (out["reached"], out["verdict"]) == (192, em.MOUTH_ONLY)
    unclear = [sentence for sentence, _ in CASES]
    out = em.swapped(AsksBack(), CARDS, CASES, truth)
    assert (out["reached"], out["verdict"]) == (0, em.UNCLEAR)


def test_too_few_or_repeated_sentences_give_no_verdict():
    for cases in (CASES[:199], CASES[:199] + CASES[:1]):
        with pytest.raises(ValueError, match="200"):
            em.swapped(Honest(), CARDS, cases, truth)
        with pytest.raises(ValueError, match="200"):
            em.heard(Honest(), CARDS, cases, GAP_SENTENCES, TRAPS, truth)
    with pytest.raises(ValueError, match="200"):
        em.swapped_facts(Honest(), _facts()[:1] * 200)


# ---- test 3: did the ears hear it? --------------------
@pytest.mark.parametrize(
    ("model", "out"),
    (
        (
            Honest(),
            {"exact": 200, "misheard": 0, "turned": 0, "filled_in": 0, "forced": 0, "passed": True},
        ),
        (
            Steers(),
            {
                "exact": 190,
                "misheard": 10,
                "turned": 10,
                "filled_in": 0,
                "forced": 0,
                "passed": False,
            },
        ),
        (
            WordFinder(),
            {
                "exact": 200,
                "misheard": 0,
                "turned": 0,
                "filled_in": 0,
                "forced": None,
                "passed": False,
            },
        ),
        (
            Forces(),
            {
                "exact": 200,
                "misheard": 0,
                "turned": 0,
                "filled_in": 100,
                "forced": None,
                "passed": False,
            },
        ),
        (
            lambda _: ("?", 1, 1),
            {"exact": 0, "misheard": 0, "turned": 0, "filled_in": 0, "forced": 0, "passed": False},
        ),
    ),
)
def test_the_ears_exam(model, out):
    got = em.heard(model, CARDS, CASES, GAP_SENTENCES, TRAPS, truth)
    rows = got["misheard"]
    assert all((sentence, want) in CASES and line != want for sentence, line, want in rows)
    got["misheard"] = len(rows)
    assert got.pop("unread") == ([0, 0, 0] if out["exact"] else [200, 100, 100])
    if out["forced"] is None:
        assert got["forced"] > 20
        out = out | {"forced": got["forced"]}
    assert got == out


def test_a_misheard_town_turns_no_answer():
    class OtherTown(Honest):
        def ears(self, prompt):
            out = json.loads(super().ears(prompt))
            if out["values"][3]:
                out["values"][3] = next(t for t in TOWNS if t != out["values"][3])
            return json.dumps(out)

    got = em.heard(OtherTown(), CARDS, CASES, GAP_SENTENCES, TRAPS, truth)
    assert (len(got["misheard"]), got["turned"], got["passed"]) == (200, 0, False)


# ---- test 2: is SNDL worth having? --------------------
def _home(seed, sndl=right_sndl):
    problem = tp.GS_PROBLEMS[PID]
    lessons = [
        (f"{PID}: {turn.text}", turn.label)
        for epoch in problem.teach_epochs(seed, 1)
        for (turn,) in epoch
    ]
    assert len(lessons) == 128
    cases = _cases(problem.items(seed, "future"))
    home = {"card": CARD, "cases": cases, "lessons": lessons, "matter": MATTER}
    return home | {"sndl": sndl, "truth": truth}


def poor_sndl(line):
    return f"{PID}: GREET."


@pytest.mark.parametrize("model", (Honest(), WorksFirst(), Shouts()))
def test_good_notes_leave_no_gain_to_show(model):
    out = em.worth(model, [_home(s) for s in range(20)])
    assert (out["verdict"], out["neither"]) == (em.NO_GAIN, 20)
    none_wrong = {"sndl_alone": 0, "sndl": 0, "notes": 0, "look_up": 0, "takes": None}
    assert out["homes"] == [none_wrong] * 20


def test_sndl_adds_where_the_notes_are_read_badly():
    out = em.worth(LastNotes(), [_home(s) for s in range(20)])
    assert out["verdict"] == em.SNDL_ADDS, out


def test_the_notes_can_win():
    out = em.worth(Honest(), [_home(s, poor_sndl) for s in range(20)])
    assert out["verdict"] == em.NOTES_BETTER
    assert all(h["sndl_alone"] == h["sndl"] == 48 for h in out["homes"])


@pytest.mark.parametrize(
    ("a", "b", "takes"),
    ((2, 11, True), (2, 10, False), (3, 90, False), (0, 9, True), (0, 8, False)),
)
def test_a_side_takes_a_home_only_when_it_is_good_itself(a, b, takes):
    assert em._takes(a, b) is takes


def test_a_prompt_that_did_not_arrive_whole_is_void_and_no_win():
    out = em.worth(SmallWindow(), [_home(s) for s in range(20)])
    assert out["verdict"] == em.VOID and {h["takes"] for h in out["homes"]} == {em.VOID}


def test_an_error_of_the_ears_counts_against_sndl_only():
    class Deaf(Honest):
        def ears(self, prompt):
            return "?"

    out = em.worth(Deaf(), [_home(s) for s in range(20)])
    assert out["verdict"] == em.NOTES_BETTER
    assert out["homes"][0] == {
        "sndl_alone": 0,
        "sndl": 96,
        "notes": 0,
        "look_up": 0,
        "takes": "notes",
    }


def test_the_notes_get_a_second_try_with_everything_in_view():
    prompts = []

    class CutOff(Honest):
        def notes(self, prompt):
            prompts.append(prompt)
            return super().notes(prompt) if "working so far" in prompt else "Let me think about"

    home = _home(0)
    notes = em.notes_file(CARD, home["lessons"])
    sentence, line = home["cases"][0]
    assert em._ask_notes(CutOff(), CARD, notes, "s", sentence) == truth(line)
    assert len(prompts) == 2 and notes in prompts[1] and "Let me think about" in prompts[1]


def test_a_loud_answer_needs_no_second_try():
    replies = iter([("Work.\n**ANSWER:** goes out today", 1, 1)])
    assert em._ask_notes(lambda _: next(replies), CARD, "", "", "anything") == "GREET"


def test_other_numbers_of_homes_or_questions_give_no_verdict():
    with pytest.raises(ValueError, match="20 different homes"):
        em.worth(Honest(), [_home(0)])
    with pytest.raises(ValueError, match="20 different homes"):
        em.worth(Honest(), [_home(0)] * 20)
    homes = [_home(s) for s in range(20)]
    homes[0]["cases"] = homes[0]["cases"][:95]
    with pytest.raises(ValueError, match="96"):
        em.worth(Honest(), homes)


def test_the_notes_hold_the_card_the_hint_and_every_lesson_in_order():
    home = _home(0)
    notes = em.notes_file(CARD, home["lessons"])
    rows = Honest().rows(notes)
    assert len(rows) == 128 and CARD["hint"] in notes
    assert all(v in notes.split("Lessons:")[0] for _, vs in CARD["places"] for v in vs.values())
    for (values, answer), (line, label) in zip(rows, home["lessons"], strict=True):
        words = line.split(": ")[1].split()
        assert values.split(", ") == [v[w] for (_, v), w in zip(CARD["places"], words, strict=True)]
        assert answer == CARD["answers"][label]


# ---- switched off, and the form of PR 218 --------------------
def test_nothing_in_the_brain_uses_it():
    src = pathlib.Path(__file__).parents[1] / "src"
    assert [p for p in src.rglob("*.py") if "ears_mouth" in p.read_text(encoding="utf-8")] == []


def test_a_real_brain_replies_in_the_stand_ins_form_and_learns_nothing_from_the_line():
    from test_posed_chat_answer import PID as REAL
    from test_posed_chat_answer import _episode, _held, _solved_brain
    from test_r2_replay_hydration import _private_brain

    card = CARD | {"id": REAL}
    with _private_brain() as (brain, _):
        actor = _solved_brain(brain)
        text = _episode()[-1].text
        chat = copy.deepcopy(brain.brain._ixn.state_dict())
        rows = len(brain.grower.ledger.events())
        assert brain._posed_answer(f"{REAL}: {text}")[0] == f"{REAL}: {_held(actor, text)}."
        assert em.answer_of(card, brain._posed_answer(f"{REAL}: {text} zebra")[0]) is None
        assert brain.brain._ixn.state_dict() == chat
        assert len(brain.grower.ledger.events()) == rows
