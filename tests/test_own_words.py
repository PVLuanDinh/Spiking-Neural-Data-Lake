"""The owner's own words for a problem of their own (readout/own_lessons.py). A program swaps them
for the practice words at both ends, and the neurons hear what they always heard.

Most tests need no brain. The brain tests use eight taught and eight exam texts per problem,
exposed seed 9900 and scripted exam verdicts: bookkeeping, not a measure of learning. Throwaway
homes only."""

import json
import unicodedata
from types import SimpleNamespace

import pytest
from test_g3_shared_home import ONE, SEED
from test_night_practice import _night
from test_own_lessons import (  # noqa: F401
    HERE,
    OWN,
    REST,
    RULE,
    SAME,
    Brain,
    as_listed,
    chat,
    corrected,
    fine,
    no_answers,
    opened,
    reports,
    solved,
    state,
    told,
)
from test_pairs_group import GROUP, marked, shared  # noqa: F401

from snn_data_lake.readout import corrections
from snn_data_lake.readout import own_lessons as own
from snn_data_lake.readout import taught_problems as tp
from snn_data_lake.readout.posed_problem import PosedRefused
from snn_data_lake.substrate import learner_events

WORDS = "words ace = dog, act = cat, arc = rain, ark = snow, GOAL = walk, GREET = stay"
NAMES = {"ace": "dog", "act": "cat", "arc": "rain", "ark": "snow", "GOAL": "walk", "GREET": "stay"}
#: `RULE` in these words
SAID = ["every dog rain = walk", "every dog snow = walk", "every art dog = walk"]
SAID += [f"every cat {w} = walk" for w in ("ash", "axe", "bag")]
STAY = "the rest = stay"


def knows(brain, *rows, monkeypatch, pid=OWN, factory=()):
    """The same brain with `pid` solved, and these corrections of it on record."""
    brain.states[pid] = "SOLVED"
    reader = SimpleNamespace(solved=object())
    brain._g9_actors[pid] = SimpleNamespace(reader=reader, factory=dict(factory))
    _, scan = solved(pid, rows=rows)
    monkeypatch.setattr(learner_events, "scan_learner_events", scan)
    return brain


# ---- the words line --------------------------------------------------------------------
def test_lines_in_own_words_say_the_same_as_in_practice_words():
    brain = told([WORDS, *SAID, STAY])
    assert brain.now() == as_listed(SAME) == told([*RULE, REST]).now()
    assert own.names(brain.rows, OWN) == NAMES
    first, second = brain.rows[:2]
    assert first["said"] == {"names": NAMES} and first["line"] == f"lesson {OWN}: {WORDS}"
    assert second["said"] == {"words": ["ace", "arc"], "new": "GOAL"}
    assert second["line"] == f"lesson {OWN}: {SAID[0]}"
    assert own.tonight(brain, SEED) == [OWN]


def test_a_problem_without_own_words_writes_the_same_rows_as_before(monkeypatch):
    brain = knows(told([RULE[0], REST]), monkeypatch=monkeypatch)
    brain.say(f"as {OWN}", HERE)
    more = {"kind": "own_line", "teacher": corrections.TEACHERS[0]}
    one = {"words": ["ace", "arc"], "new": "GOAL"}
    assert brain.rows == [
        more | {"problem_id": pid, "said": said, "line": f"lesson {pid}: {line}", "time": time}
        for pid, said, line, time in (
            (OWN, one, RULE[0], "t1"),
            (OWN, {"words": [], "new": "GREET"}, REST, "t2"),
            (HERE, {"as": OWN, "rules": []}, f"as {OWN}", "t3"),
        )
    ]


def test_the_reply_shows_the_five_places_in_these_words():
    said = told([]).say(WORDS)
    assert "dog or cat; add or ape; rain, snow, art, ash, axe or bag; beg, bet, big, bin" in said
    assert "walk or stay" in said and "no text has two" in said


@pytest.mark.parametrize(
    "text, why",
    (
        ("words ace = dog, act = dog", "OWN_LIST: two of my words would be called dog"),
        ("words ace = dog, ace = cat", "OWN_LIST: ace stands twice"),
        ("words ace = cue", "OWN_LIST: cue is one of my own words"),
        ("words ace = goal", "OWN_LIST: goal is one of my own words"),
        ("words ace = Rest", "OWN_LIST: rest has a meaning in your lines"),
        ("words horse = ace", "OWN_LIST: I don't know horse"),
        ("words ace = big dog", "OWN_LIST: write it like this"),
        ("words ace dog, act = cat", "OWN_LIST: write it like this"),
        ("words ace = dog,", "OWN_LIST: write it like this"),
        ("words ace = d!g", "OWN_LIST: a word has 1 to 20 letters"),
        ("words ace = -", "OWN_LIST: a word has 1 to 20 letters"),
        (f"words ace = {'x' * 21}", "OWN_LIST: a word has 1 to 20 letters"),
    ),
)
def test_a_words_line_that_is_refused_leaves_no_row(text, why):
    brain = told([])
    with pytest.raises(PosedRefused, match=why):
        brain.say(text)
    assert not brain.rows


def test_letters_of_any_language_and_capitals_of_a_phone():
    split = unicodedata.normalize("NFD", "Été")  # a keyboard may send the accent by itself
    brain = told([f"Words Ace = Đi, act={split}, arc = कुत्ता, goal = Straße, greet = 7-up"])
    names = {"ace": "đi", "act": "été", "arc": "कुत्ता", "GOAL": "straße", "GREET": "7-up"}
    assert own.names(brain.rows, OWN) == names
    brain.say("every ĐI कुत्ता = Straße")
    brain.say(f"every {split} = 7-UP")
    assert [r["said"] for r in own.lines(brain.rows, OWN)[1:]] == [
        {"words": ["ace", "arc"], "new": "GOAL"},
        {"words": ["act"], "new": "GREET"},
    ]


def test_a_forgotten_word_may_get_its_name_later_and_no_name_changes():
    brain = told([WORDS, *SAID, STAY])
    own.tonight(brain, SEED)
    before = brain.now()
    assert "done: I keep it." in brain.say("words art = hail, ace = dog")
    assert own.names(brain.rows, OWN) == NAMES | {"art": "hail"} and brain.now() == before
    with pytest.raises(PosedRefused, match="OWN_LIST: dog has its name already"):
        brain.say("words ace = wolf")
    with pytest.raises(PosedRefused, match="OWN_CLOSED"):
        brain.say("every hail = stay")
    assert "I took back: lesson gs.t7.own: words art = hail, ace = dog" in brain.say("undo")
    assert own.names(brain.rows, OWN) == NAMES
    with pytest.raises(PosedRefused, match="OWN_CLOSED"):  # the newest line is a rule again
        brain.say("undo")
    assert own.tonight(brain, SEED) == [OWN] and brain.now() == before


# ---- every reply in these words ----------------------------------------------------------
@pytest.mark.parametrize(
    "text, why",
    (
        ("every horse = walk", "I don't know horse. My words are dog cat add ape rain snow art"),
        ("every snow beg = walk", "the words from rain on"),
        ("every dog = GONE", "an answer is walk or stay"),
        ("every dog = rain", "an answer is walk or stay"),
        ("every walk = stay", "I don't know walk"),
    ),
)
def test_a_rule_is_refused_in_these_words(text, why):
    with pytest.raises(PosedRefused, match=why):
        told([WORDS]).say(text)


def test_the_line_that_keeps_a_problem_waiting_is_named_in_these_words():
    narrow = "every act ape arc = GOAL"  # said before the words had names
    brain = told(
        [narrow, WORDS, *(f"every {w} = stay" for w in ("beg", "bet", "big", "bin", "bit"))]
    )
    said = brain.say(f"every {'dog'} = walk") + brain.say(STAY)
    assert '"lesson gs.t7.own: every cat ape rain = walk" still decides some texts' in said
    for _ in range(8):
        said = brain.say("undo")
    assert said.startswith(f"done: I took back: lesson {OWN}: {WORDS}.")
    assert f"I took back: lesson {OWN}: {narrow}." in brain.say("undo")


def test_as_brings_the_words_along(monkeypatch):
    text = "act ape bag bow dry"
    rows = [corrected("correct_rule", words=["act", "ape", "arc"], new="GOAL")]
    rows += [corrected("correct", turns=[[text, "probe", None]], new="GREET")]
    brain = knows(told([WORDS, *SAID, STAY]), *rows, monkeypatch=monkeypatch)
    brain.say("words bag = hail", HERE)
    said = brain.say(f"as {OWN}", HERE)
    assert own.names(brain.rows, HERE) == NAMES | {"bag": "hail"}
    assert brain.rows[-1]["said"]["names"] == NAMES
    assert "don't come along: cat ape hail bow dry." in said
    for word in ("beg", "bet", "big", "bin", "bit"):
        said = brain.say(f"every cat {word} = stay", HERE)
    assert f'"every cat ape rain = walk" of {OWN} still decides some texts' in said
    for _ in range(6):
        brain.say("undo", HERE)
    assert own.names(brain.rows, HERE) == {"bag": "hail"}


@pytest.mark.parametrize(
    "name, why", (("ace = wolf", "wolf has its name"), ("bag = dog", "called dog"))
)
def test_as_an_old_problem_with_other_names_is_refused(monkeypatch, name, why):
    brain = knows(told([WORDS, *SAID, STAY]), monkeypatch=monkeypatch)
    brain.say(f"words {name}", HERE)
    before = list(brain.rows)
    with pytest.raises(PosedRefused, match=f"OWN_AS: {OWN} has other words: .*{why}"):
        brain.say(f"as {OWN}", HERE)
    assert brain.rows == before


def test_the_report_names_each_line_in_these_words(monkeypatch, tmp_path):
    monkeypatch.setattr(corrections, "folder", lambda: tmp_path)
    brain = told([RULE[0], WORDS, *SAID[1:], "words art = hail", STAY])
    own.tonight(brain, SEED)
    now = {tp.combo_text(tp.GS, i): tp.LABELS[y] for i, y in brain.now().items()}
    reader = {"factory": {}, "saved_episodes": list, "reader": SimpleNamespace(solved=1)}
    reader["read_held"] = lambda turns, parts: now[turns[0][0]]
    brain.states[OWN], brain._g9_actors[OWN] = "SOLVED", SimpleNamespace(**reader)
    own.tell(brain)
    (line,) = (tmp_path / "told.jsonl").read_text(encoding="utf-8").splitlines()
    each = [(SAID[0], 72), (SAID[1], 72), ("every hail dog = walk", 72)]
    each += [(text, 72) for text in SAID[3:]] + [(STAY, 432)]
    want = "; ".join(f'"lesson {OWN}: {text}" {n} of {n}' for text, n in each)
    assert json.loads(line)["came"].endswith(f"have right: {want}")


# ---- a question --------------------------------------------------------------------------
@pytest.fixture
def asked(monkeypatch):
    """How a question to the solved problem is heard, with these corrections on record."""

    def ask(text, *rows, lines=(WORDS, *SAID, STAY), factory=()):
        brain = knows(told(lines), *rows, monkeypatch=monkeypatch, factory=factory)
        return own.question(brain, OWN, text)

    return ask


def test_a_question_may_take_any_order_and_the_practice_words(asked):
    assert asked("cue Snow beg CAT ape") == ("act ape ark beg cue", "")
    assert asked("ace ape ark beg cue") == ("ace ape ark beg cue", "")
    assert asked("whatever", lines=RULE) == ("whatever", "")  # no words of the owner's: as before


def test_a_place_that_makes_no_difference_is_filled(asked):
    assert asked("rain dog") == ("ace add arc beg cue", "")
    both = [WORDS, "every rain = walk", STAY]
    text, note = asked("rain", lines=both)
    assert text == "ace add arc beg cue"
    assert (
        note
        == " You left out dog or cat: I took dog. By your lines the answer is the same for all."
    )


def test_a_question_mark_is_no_word(asked):
    assert asked("rain dog?") == asked("rain dog ?") == asked("rain dog")  # reviewer F
    assert asked("ace add arc beg cue?", lines=RULE)[0] == "ace add arc beg cue"


def test_a_place_that_makes_a_difference_is_asked_for(asked):
    with pytest.raises(PosedRefused, match="OWN_OPEN: .* tell me also: dog or cat$"):
        asked("rain")
    with pytest.raises(
        PosedRefused, match="also: dog or cat, and rain, snow, art, ash, axe or bag$"
    ):
        asked("ape")


def test_a_corrected_text_makes_a_difference(asked):
    one = corrected("correct", turns=[["ace add arc beg cue", "probe", None]], new="GREET")
    with pytest.raises(PosedRefused, match="also: add or ape, and beg, .* and cue, "):
        asked("rain dog", one)
    assert asked("rain dog ape", one)[0] == "ace ape arc beg cue"


def test_a_corrected_rule_counts_until_it_is_taken_back(asked):
    rule = corrected("correct_rule", words=["ace", "cue"], new="GREET")
    with pytest.raises(PosedRefused, match="also: cue, "):
        asked("rain dog", rule)
    assert asked("rain dog", rule, corrected("correct_rule_undo"))[0] == "ace add arc beg cue"
    held = corrected("correct_rule_held", words=["ace", "cue"], new="GREET")
    assert asked("rain dog", held)[0] == "ace add arc beg cue"


def test_a_line_that_newer_ones_overrule_asks_for_nothing(asked):
    lines = (WORDS, "every dog cue = stay", *SAID, STAY)
    assert asked("rain dog", lines=lines)[0] == "ace add arc beg cue"


@pytest.mark.parametrize(
    "text, why",
    (
        ("rain dog cat", "dog and cat stand in one place"),
        ("rain horse", "I don't know horse. My words are dog cat"),
        ("", "OWN_OPEN"),
    ),
)
def test_a_question_that_no_text_fits_is_refused(asked, text, why):
    with pytest.raises(PosedRefused, match=why):
        asked(text)


def test_a_group_with_a_corrected_rule_needs_all_five_words(asked):
    """Its rule names two answers, so no table can say which texts it changed."""
    rule = corrected("correct_rule", words=["GOAL", "GOAL"], new="GREET")
    with pytest.raises(PosedRefused, match="OWN_OPEN: .*: add or ape, and beg"):
        asked("rain dog", rule)
    assert asked("rain dog add beg cue", rule)[0] == "ace add arc beg cue"


# ---- a correction ------------------------------------------------------------------------
def swapped(monkeypatch, line, factory=(), lines=(WORDS, *SAID, STAY)):
    brain = knows(told(lines), monkeypatch=monkeypatch, factory=factory)
    return own.correction(brain, corrections.parse(f"correct {line}"))


def test_a_correction_is_heard_in_these_words(monkeypatch):
    rule = swapped(monkeypatch, f"{OWN}: every Dog snow = Stay")
    assert rule == {"problem": OWN, "words": ["ace", "ark"], "new": "GREET"}
    one = swapped(monkeypatch, f"{OWN}: cue dog snow beg ape = stay")
    assert one == {"problem": OWN, "lines": ["ace ape ark beg cue"], "new": "GREET"}
    assert swapped(monkeypatch, f"{OWN}: undo") == {"problem": OWN}
    plain = {"problem": OWN, "words": ["Dog"], "new": "Stay"}  # no words of the owner's: as before
    assert swapped(monkeypatch, f"{OWN}: every Dog = Stay", lines=[*RULE, REST]) == plain


@pytest.mark.parametrize(
    "text, factory, why",
    (
        (  # reviewer A: a text that the owner didn't name is never corrected
            "dog rain = stay",
            {},
            f"OWN_SINGLE: .* all five .* say: correct {OWN}: every dog rain = stay",
        ),
        ("dog cat rain beg cue = stay", {}, "dog and cat stand in one place"),
        ("every dog horse = stay", {}, "I don't know horse"),
        ("every dog rain = horse", {}, "an answer is walk or stay"),
        (
            "every dog rain = stay",
            {"composite": {"form": "pairs.v1", "parts": [SAME, ONE]}},
            f"OWN_GROUP: .*Say: lesson gs.t29.own: as {OWN}",
        ),
        ("dog add rain beg cue = stay", {"composite": {"form": "pairs.v1"}}, "OWN_GROUP"),
    ),
)
def test_a_correction_that_is_refused_by_name(monkeypatch, text, factory, why):
    with pytest.raises(PosedRefused, match=why):
        swapped(monkeypatch, f"{OWN}: {text}", factory)


def test_a_group_takes_the_answer_of_an_own_part_in_the_owner_s_word(monkeypatch):
    """Reviewer A: its rules name the answers of its two parts."""
    brain = knows(told([WORDS, *SAID, STAY]), monkeypatch=monkeypatch)
    comp = {"composite": {"form": "pairs.v1", "parts": [OWN, SAME]}}
    brain._g9_actors["gs.t9.p1.0"] = SimpleNamespace(factory=comp)
    said = corrections.parse("correct gs.t9.p1.0: every walk GREET = GREET")
    assert own.correction(brain, said)["words"] == ["GOAL", "GREET"]


# ---- a small brain -----------------------------------------------------------------------
def ask(brain, text, pid=OWN):
    return brain._posed_answer(f"{pid}: {text}", human=True)[0]


def test_a_night_learns_it_and_it_answers_in_these_words(opened):  # noqa: F811
    brain = opened()
    for text in (WORDS, *SAID, STAY):
        assert "done: I keep it." in chat(brain, text)
    _night(brain)
    assert fine(brain) and state(brain, OWN) == "SOLVED"
    (came,) = reports()
    assert f'"lesson {OWN}: {SAID[0]}" ' in came
    taught = brain._g9_actors[OWN].first_round()[0][-1]
    own_words = " ".join(NAMES.get(w, w) for w in reversed(taught.text.split()))
    heard = brain._g9_actors[OWN].read_held([[taught.text, "probe", None]])
    assert ask(brain, own_words) == f"{OWN}: {NAMES[heard]}."
    assert ask(brain, own_words).upper() == ask(brain, own_words.upper()).upper()
    phone = brain.respond(f"G{OWN[1:]}: {own_words}", human=True)["reply"]
    assert phone.startswith(f"{OWN}: {NAMES[heard]}.")  # a phone's capital at the start
    assert "OWN_OPEN" in ask(brain, "add") and "I don't know horse" in ask(brain, "horse")
    refused = brain.respond(f"correct {OWN}: dog rain = stay", human=True)["reply"]
    assert refused.startswith("not changed: OWN_SINGLE") and not list(
        corrections.folder().glob("*.json")
    )
    third = taught.text.split()[2]
    if third not in NAMES:
        assert "done" in chat(brain, f"words {third} = hail")
        own_words = own_words.replace(third, "hail")
    brain = opened()
    assert ask(brain, own_words) == f"{OWN}: {NAMES[heard]}."


def test_a_correction_in_these_words_changes_the_answer(opened):  # noqa: F811
    brain = opened()
    for text in (WORDS, *SAID, STAY):
        chat(brain, text)
    _night(brain)
    actor = brain._g9_actors[OWN]
    text = actor.first_round()[0][-1].text
    was = actor.read_held([[text, "probe", None]])
    new = {"GOAL": "stay", "GREET": "walk"}[was]
    mine = " ".join(NAMES.get(w, w) for w in reversed(text.split()))
    reply = brain.respond(f"correct {OWN}: {mine} = {new}", human=True)["reply"]
    assert f"done: {OWN} answers {new} to it now." in reply
    assert ask(brain, mine) == f"{OWN}: {new}."
    same = brain.respond(f"correct {OWN}: every dog cat = stay", human=True)["reply"]
    assert "dog and cat stand in one place" in same
    brain._asleep = False  # a rule waits for the night, and the reply says what it would change
    said = " ".join(
        brain.respond(f"correct {OWN}: every {w} = {y}", human=True)["reply"]
        for w in ("dog", "cat")
        for y in ("walk", "stay")
    )
    assert "GOAL" not in said and "GREET" not in said
    assert "would change" in said and (" from walk. " in said or " from stay. " in said)
    for path in corrections.folder().glob("*.json"):
        path.unlink()
    path = corrections.say(f"correct {OWN}: every horse = {new}")  # by the command, asleep or not
    brain._asleep = True
    assert "I don't know horse. My words are dog cat" in corrections.step(brain)[path.name]


def test_the_table_never_answers(opened, monkeypatch):  # noqa: F811
    """Reviewer A: what is shown is what the neurons say, also against the lines."""
    brain = opened()
    for text in (WORDS, *SAID, STAY):
        chat(brain, text)
    _night(brain)
    monkeypatch.setattr(brain, "_untaught", lambda *a: None)
    actor = brain._g9_actors[OWN]
    for says, shown in (("GOAL", "walk"), ("GREET", "stay")):
        monkeypatch.setattr(actor, "read_held", lambda turns, parts=None, a=says: a)
        assert ask(brain, "rain dog") == f"{OWN}: {shown}."


def test_a_problem_that_a_group_solved_answers_too(marked, monkeypatch):  # noqa: F811
    """A real group on two grown problems, that has names and no lines."""
    monkeypatch.setattr(own, "OWN", (*own.OWN, GROUP))
    brain, actor = marked, marked._g9_actors[GROUP]
    called = NAMES | {label: f"it-{n}" for n, label in enumerate(actor.factory["labels"])}
    row = {"kind": own.LINE_KIND, "problem_id": GROUP, "said": {"names": called}, "line": WORDS}
    brain.grower.ledger.record_event(row | {"time": "t", "teacher": corrections.TEACHERS[0]})
    monkeypatch.setattr(brain, "_untaught", lambda *a: None)
    pairs = set()
    for item in tp.combo_items(tp.GS_COMBOS)[::7]:
        text = tp.combo_text(tp.GS, item)
        turns = [[text, "probe", None]]
        pair = brain._rule_pair(actor, turns)
        if tuple(pair) in pairs:
            continue
        pairs.add(tuple(pair))
        mine = " ".join(called.get(w, w) for w in text.split())
        want = actor.read_held(turns, parts=pair)
        assert ask(brain, mine, GROUP) == f"{GROUP}: {called[want]}."
    assert len(pairs) > 1
    del brain._g9_actors[actor.factory["composite"]["parts"][0]]
    assert "is not here" in ask(brain, mine, GROUP)


def test_the_ending_of_a_group_waits_for_the_reader_of_its_part(monkeypatch, tmp_path):
    monkeypatch.setattr(corrections, "folder", lambda: tmp_path)
    brain = told([*RULE, REST])
    own.tonight(brain, SEED)
    comp = {"composite": {"form": "pairs.v1", "parts": [SAME, ONE]}}
    group = SimpleNamespace(factory=comp, saved_episodes=list, read_held=lambda t, parts: parts)
    brain.states[OWN], brain._rule_pair = "SOLVED", lambda actor, turns: "GOAL"
    brain._g9_actors |= {OWN: group, SAME: group}
    own.tell(brain)
    assert not (tmp_path / "told.jsonl").exists()
    brain._g9_actors[ONE] = group
    own.tell(brain)
    assert "solved." in (tmp_path / "told.jsonl").read_text()


# ---- between two budget draws ------------------------------------------------------------
def test_a_problem_that_may_still_get_units_is_not_told_as_lost(monkeypatch, tmp_path):
    """Reviewer E: `run_ended` is true there too; `teach` goes on with the next draw."""
    monkeypatch.setattr(corrections, "folder", lambda: tmp_path)
    brain, more = told([*RULE, REST]), [True]
    brain._night_practice.over = lambda ledger, pid: not more[0]
    own.tonight(brain, SEED)
    brain.states[OWN] = "UNSOLVED"
    own.tell(brain)
    assert not (tmp_path / "told.jsonl").exists()
    with pytest.raises(PosedRefused, match="OWN_CLOSED"):
        brain.say("every ace = GREET")
    more.clear()
    more.append(False)
    own.tell(brain)
    assert "I could not learn it" in (tmp_path / "told.jsonl").read_text()
    with pytest.raises(PosedRefused, match="OWN_ENDED"):
        brain.say("every ace = GREET")
