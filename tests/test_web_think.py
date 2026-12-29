"""The brain thinks with what it looked up: two web facts go through a rule that a group learned.

Signed text: specs/022-unified-brain-arc/evidence/web-lookup-ROW-1227.md, section 3, points 9 to 11,
two-answers-group-DESIGN-1227.md and web-again-and-corrections-DESIGN-1227.md beside it (A and B,
2026-12-27). Off by default.
"""

import itertools
import json
import os
import subprocess
import sys
import threading
from datetime import UTC, datetime, timedelta
from types import SimpleNamespace

import pytest
from test_g9_posed_actor import _bind
from test_g10_alpha_route import PARTS, Q
from test_r2_replay_hydration import _private_brain
from test_two_answers import RULES, pairs_factory, teach, texts
from test_web_records import BORN, HEIGHT, library, own_texts, satellite, wikipedia

from snn_data_lake.readout.posed_problem import PosedRefused, teach_cap_for
from snn_data_lake.readout.taught_problems import LABELS, Turn
from snn_data_lake.sensorimotor import web_fetch, web_inbox, web_lookup, web_records, web_think
from snn_data_lake.sensorimotor.web_inbox import folder
from snn_data_lake.sensorimotor.web_records import (
    Known,
    WebRecordRefused,
    make_web_record,
    owner_says,
    read_web_records,
    record_id,
    save_web_record,
    withdraw,
)
from snn_data_lake.sensorimotor.web_think import look_again, reply, work_out
from snn_data_lake.substrate import home
from snn_data_lake.substrate.binlog import WRITES_OFF, BinLog

WEB = {"lines": [HEIGHT, BORN], "yes": LABELS[1]}
RULE = "first yes, second no"
SENTENCE = "first true, second not? {} is higher than 4,000 m; {} was born before 1850"


def record(name, line, first, second=None, day=27):
    """A web record: what Wikipedia says and, if given, what the second source says."""
    second_source = satellite if line == HEIGHT else library
    sources = [wikipedia(first, "raw")] + ([second_source(second, "raw")] if second else [])
    for source in sources:
        for page in source["pages"]:
            page["fetched"] = f"2026-12-{day}T08:19:00Z"
    return make_web_record(name, line, sources)


def fact(name, line, says, day=27):
    held = record(name, line, says, says, day)
    assert save_web_record(held)
    return record_id(held)


def bind(brain, web=WEB, problem=Q, parts=True, first=40):
    """The group for `problem`, and its two parts unless they are there already."""
    if parts:
        for part, at in zip(PARTS, (0, 10), strict=True):
            _bind(brain, problem_id=part, first=at, origin="constructed")
    f = pairs_factory(brain, first=first) | {"problem_id": problem}
    f["teach_cap"] = teach_cap_for(problem, f["seed"])
    if web:
        f["composite"] = {**f["composite"], "web": web}
    brain.bind_part_d_reader(f)
    return brain._g9_actors[problem]


@pytest.fixture(scope="module")
def taught():
    """One brain whose group learned "first yes, second no" from lessons."""
    with _private_brain() as (brain, _):
        actor = bind(brain)
        for n, (k, (text, pair)) in itertools.product(range(12), enumerate(texts()[0])):
            teach(actor, f"{n}-{k}", text, pair, RULES[RULE](*pair))
        actor.reader.solved = actor.reader.line_stamp()
        yield brain


@pytest.fixture
def mind(taught, tmp_path, monkeypatch):
    """That brain with the lookup on and a lake and a title list of the test's own."""
    monkeypatch.setenv("NORD_HOME", str(tmp_path))
    (folder() / "ON").touch()
    (folder() / "titles.txt").write_bytes(b"Ada\nK2\n")
    return taught


def teach_at_the_door(brain):
    """A group of recipes: the same lessons through the brain's own door, so that a restart keeps
    them. The two parts say what the lesson says they do."""
    actor, parts = brain._g9_actors[Q], [brain._g9_actors[p] for p in PARTS]
    for _, (text, pair) in itertools.product(range(12), texts()[0]):
        for part, said in zip(parts, pair, strict=True):
            part.read_held = lambda turns, said=said: LABELS[said]
        brain.learn_part_d_episode(
            Q,
            [Turn(text, "probe", LABELS[RULES[RULE](*pair)])],
            part_turns=[[Turn(text, "probe", None)]] * 2,
            neuron_mask=[True] * len(actor.reader.learner.neurons),
            return_mask=[True] * len(actor.port.rows),
            return_neutered=False,
        )
    for part in parts:
        del part.read_held


def teach_stated(brain, problem=Q):
    """The same lessons for a web group: each states both facts."""
    actor = brain._g9_actors[problem]
    for _, (text, pair) in itertools.product(range(12), texts()[0]):
        brain.learn_part_d_episode(
            problem,
            [Turn(text, "probe", LABELS[RULES[RULE](*pair)])],
            part_said=[["no", "yes"][a] for a in pair],
            neuron_mask=[True] * len(actor.reader.learner.neurons),
            return_mask=[True] * len(actor.port.rows),
            return_neutered=False,
        )


def think(brain, first="K2", second="Ada"):
    return work_out(brain, Q, SENTENCE.format(first, second), [first, second])


def open_answers():
    return Known().open()


def outbox():
    return sorted(json.loads(p.read_text())["name"] for p in folder("outbox").iterdir())


# ---- the answer ----


@pytest.mark.parametrize("a, b", itertools.product((0, 1), (0, 1)))
def test_two_facts_go_through_the_learned_rule_and_change_nothing_in_the_brain(mind, a, b):
    says = ["no", "yes"]
    ids = [fact("K2", HEIGHT, says[a]), fact("Ada", BORN, says[b])]
    before = json.dumps(mind._g9_actors[Q].state_dict(), sort_keys=True)
    digests = {pid: actor.held_digest() for pid, actor in mind._g9_actors.items()}
    rest = [p for p in BinLog(home.knowledge_path()).replay() if p[:1] != home._T_WEB]
    got = think(mind)
    assert got["answer"] == says[RULES[RULE](a, b)]
    # the mark: where each fact came from, which question fed which part, which label is yes
    web = {"by": "the web", "look": 0}  # these two came without a look of the brain's
    assert got["heard"] == [
        {"part": PARTS[0], "name": "K2", "line": HEIGHT, "says": says[a], "record": ids[0]} | web,
        {"part": PARTS[1], "name": "Ada", "line": BORN, "says": says[b], "record": ids[1]} | web,
    ]
    assert got["yes"] == LABELS[1] and got["trust"] == "untrusted-data"
    assert got["recipe"] == digests[Q] and got["sentence"] == SENTENCE.format("K2", "Ada")
    assert json.dumps(mind._g9_actors[Q].state_dict(), sort_keys=True) == before
    assert {pid: actor.held_digest() for pid, actor in mind._g9_actors.items()} == digests
    assert [p for p in BinLog(home.knowledge_path()).replay() if p[:1] != home._T_WEB] == rest
    assert outbox() == []


def test_a_stored_answer_is_never_given_again(mind, monkeypatch):
    fact("K2", HEIGHT, "yes"), fact("Ada", BORN, "no")
    assert think(mind)["answer"] == "yes"
    monkeypatch.setattr(mind._g9_actors[Q], "read_held", lambda turns, parts: LABELS[0])
    assert think(mind)["answer"] == "no"


def test_a_stopped_brain_gives_no_answer_keeps_none_and_asks_nothing(mind, monkeypatch):
    k2 = fact("K2", HEIGHT, "yes")
    fact("Ada", BORN, "no")
    held = think(mind)
    withdraw(k2, "wrong page")
    fact("K2", HEIGHT, "no", day=28)
    monkeypatch.setattr(mind, "_r2_fault", {"phase": "commit", "cause": "x"})
    assert think(mind) is None and open_answers() == [held]
    assert think(mind, "K1", "Bob") is None and outbox() == []
    monkeypatch.setattr(mind, "_r2_fault", None)
    assert think(mind) and open_answers() == []


def test_the_read_runs_under_the_brains_lock(mind, monkeypatch):
    fact("K2", HEIGHT, "yes"), fact("Ada", BORN, "no")
    held = []

    def ask():
        free = mind._r2_lock.acquire(timeout=0.1)
        held.append(not free)
        if free:
            mind._r2_lock.release()

    def read(turns, parts):
        other = threading.Thread(target=ask)
        other.start(), other.join()
        return LABELS[1]

    monkeypatch.setattr(mind._g9_actors[Q], "read_held", read)
    assert think(mind)["answer"] == "yes" and held == [True]


def test_without_both_facts_there_is_no_answer_and_the_missing_one_is_asked_for(mind):
    assert think(mind) is None and outbox() == ["Ada", "K2"]
    guesses = web_records.read_guesses()
    assert [(g["name"], g["guess"]) for g in guesses] == [
        ("K2", "don't know"),
        ("Ada", "don't know"),
    ]
    fact("K2", HEIGHT, "yes")
    assert think(mind) is None and len(web_records.read_guesses()) == 2


def test_switched_off_it_answers_nothing_and_asks_nothing(mind):
    fact("K2", HEIGHT, "yes")
    (folder() / "ON").unlink()
    assert think(mind) is None and outbox() == [] and web_records.read_guesses() == []
    fact("Ada", BORN, "no")
    assert think(mind) is None  # both facts are there


def test_when_the_lake_takes_no_writes_there_is_no_answer_that_could_not_be_found_again(mind):
    fact("K2", HEIGHT, "yes"), fact("Ada", BORN, "no")
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(web_records, "_write", lambda held, path: False)
        assert think(mind) is None
    assert think(mind)["answer"] == "yes"


def test_an_answer_that_is_neither_yes_nor_no_is_no_answer(mind, monkeypatch):
    fact("K2", HEIGHT, "yes"), fact("Ada", BORN, "no")
    monkeypatch.setattr(mind._g9_actors[Q], "read_held", lambda turns, parts: "ARM")
    assert think(mind) is None


def test_only_a_learned_group_that_is_made_for_web_facts_takes_them(mind, monkeypatch):
    for problem in ("no such problem", PARTS[0]):
        with pytest.raises(WebRecordRefused, match="no group"):
            work_out(mind, problem, "?", ["K2", "Ada"])
    monkeypatch.setattr(mind._g9_actors[Q].reader, "solved", None)
    with pytest.raises(WebRecordRefused, match="isn't learned"):
        think(mind)
    with _private_brain() as (brain, _):
        bind(brain, web=None)
        (folder() / "ON").touch()
        with pytest.raises(WebRecordRefused, match="no group"):
            think(brain)


@pytest.mark.parametrize(
    "web",
    [
        {"lines": [HEIGHT], "yes": LABELS[1]},
        {"lines": [HEIGHT, BORN], "yes": "ARM"},
        {"lines": [HEIGHT, BORN]},
        {"lines": [HEIGHT, 1850], "yes": LABELS[1]},
        [HEIGHT, BORN],
    ],
)
def test_a_group_with_a_broken_web_field_does_not_bind(web):
    with _private_brain() as (brain, _), pytest.raises(PosedRefused, match="COMPOSITE_PAIRS: web"):
        bind(brain, web)


def test_a_line_outside_the_signed_table_is_refused(mind, monkeypatch):
    web = {"lines": [HEIGHT, "is red"], "yes": LABELS[1]}
    monkeypatch.setitem(mind._g9_actors[Q].factory["composite"], "web", web)
    with pytest.raises(WebRecordRefused, match="signed table"):
        think(mind)


# ---- which record answers ----


@pytest.fixture
def lake(tmp_path, monkeypatch):
    monkeypatch.setenv("NORD_HOME", str(tmp_path))


def now(name="K2", line=HEIGHT):
    fact = Known().now.get((name, line), {"says": None, "why": "never looked up"})
    return fact["says"] or fact["why"]


def test_the_later_lookup_rule(lake):
    assert now() == "never looked up"
    save_web_record(record("K2", HEIGHT, "yes"))
    assert now() == web_records.UNSETTLED  # one source
    fact("K2", HEIGHT, "yes", day=1)
    assert now() == "yes"
    save_web_record(record("K2", HEIGHT, "can't tell", "can't tell", day=2))
    save_web_record(record("K2", HEIGHT, "yes", "can't tell", day=3))
    assert now() == "yes"  # a later "can't tell" changes nothing
    save_web_record(record("K2", HEIGHT, "yes", "no", day=4))
    assert now() == web_records.UNSETTLED  # one later source says the opposite
    save_web_record(record("K2", HEIGHT, "yes", "can't tell", day=5))
    assert now() == web_records.UNSETTLED
    fact("K2", HEIGHT, "yes", day=6)
    assert now() == "yes"  # looked up again, and settled again


@pytest.mark.parametrize("which", (0, 1))
def test_two_settled_records_that_contradict_give_no_answer_until_one_is_withdrawn(lake, which):
    ids = [fact("K2", HEIGHT, "yes", day=1), fact("K2", HEIGHT, "no", day=2)]
    assert now() == web_records.DISAGREE
    withdraw(ids[which], "wrong")
    assert now() == ["no", "yes"][which]


def test_only_a_known_record_can_be_withdrawn(lake):
    held = fact("K2", HEIGHT, "yes")
    for wrong in ("0" * 64, held[:12], ""):
        with pytest.raises(WebRecordRefused, match="sha256"):
            withdraw(wrong, "?")
    assert now() == "yes"


def test_nothing_that_handles_pages_can_take_a_fact_back_or_open_a_question():
    for module in (web_inbox, web_fetch, web_lookup, web_think):
        assert not {"withdraw", "owner_says", "tell"} & set(vars(module)), module


def test_the_owners_correction_wins_over_every_later_lookup(lake):
    fact("K2", HEIGHT, "no", day=1)
    fact("Ada", HEIGHT, "yes", day=1)
    owner_says("K2", HEIGHT, "leave it", "that page is wrong")
    assert now() == web_records.LEFT
    fact("K2", HEIGHT, "no", day=2)
    assert now() == web_records.LEFT  # the wrong fact came back, and still answers nothing
    assert now("Ada") == "yes"  # that question alone
    owner_says("K2", HEIGHT, "yes", "it is 8,611 m")
    assert now() == "yes"
    fact("K2", HEIGHT, "no", day=3)
    assert now() == "yes"
    owner_says("K2", HEIGHT, "look it up", "the page is right now")
    assert now() == "no"
    for line, says, match in (("is red", "yes", "signed table"), (HEIGHT, "maybe", "one of")):
        with pytest.raises(WebRecordRefused, match=match):
            owner_says("K2", line, says, "?")


def test_a_question_left_alone_that_was_never_looked_up_is_not_asked(mind):
    owner_says("K2", HEIGHT, "leave it", "")
    assert think(mind) is None and outbox() == ["Ada"]


# ---- taking a fact back ----


def test_a_withdrawn_question_is_not_asked_again_by_itself(mind):
    withdraw(fact("K2", HEIGHT, "yes"), "wrong page")  # its only record
    fact("Ada", BORN, "no")
    assert now() == web_records.TAKEN_BACK and think(mind) is None and outbox() == []
    fact("K2", HEIGHT, "no", day=28)
    assert think(mind)["heard"][0]["says"] == "no"


@pytest.mark.parametrize("name", ["K2 ", "k2", "", " ", None, "K3"])
def test_a_correction_with_a_name_nothing_has_is_refused(mind, name):
    fact("K2", HEIGHT, "yes")
    with pytest.raises(WebRecordRefused, match="letter for letter"):
        owner_says(name, HEIGHT, "leave it", "?")
    assert now() == "yes"


def test_a_correction_may_name_a_record_or_a_listed_article(mind):
    fact("Bob", BORN, "yes")  # no longer in the list
    for name, line in (("Bob", BORN), ("K2", HEIGHT)):
        assert owner_says(name, line, "leave it", "?")
    assert now("Bob", BORN) == now() == web_records.LEFT


def test_working_one_sentence_out_again_closes_no_other_sentence_about_the_same_two(mind):
    k2 = fact("K2", HEIGHT, "yes")
    fact("Ada", BORN, "no")
    other = "tell me: " + SENTENCE.format("K2", "Ada")
    first, second = think(mind), work_out(mind, Q, other, ["K2", "Ada"])
    withdraw(k2, "wrong page")
    fact("K2", HEIGHT, "no", day=28)
    assert open_answers() == [first, second]
    assert work_out(mind, Q, other, ["K2", "Ada"]) and open_answers() == [first]
    assert think(mind) and open_answers() == []


def test_a_withdrawn_record_opens_every_answer_that_names_it_and_no_other(mind):
    k2, ada = fact("K2", HEIGHT, "yes"), fact("Ada", BORN, "no")
    fact("K1", HEIGHT, "no"), fact("Bob", BORN, "yes")
    first, second, third = think(mind), think(mind, "K1", "Ada"), think(mind, "K1", "Bob")
    assert open_answers() == []
    withdraw(k2, "wrong page")
    assert open_answers() == [first]
    withdraw(ada, "wrong person")
    assert open_answers() == [first, second]
    assert think(mind) is None and open_answers() == [first, second]
    fact("K2", HEIGHT, "no", day=28), fact("Ada", BORN, "no", day=28)
    assert open_answers() == [first, second]  # a new fact alone closes nothing
    assert think(mind)["answer"] == "no"
    assert open_answers() == [second]
    assert think(mind, "K1", "Ada")["answer"] == "no" and open_answers() == []
    assert third["answer"] == "no"


def test_an_answer_opens_too_when_its_fact_no_longer_stands(mind):
    fact("K2", HEIGHT, "yes"), fact("Ada", BORN, "no")
    held = think(mind)
    fact("K2", HEIGHT, "yes", day=28)
    assert open_answers() == []  # another record that says the same
    owner_says("Ada", BORN, "leave it", "?")
    assert open_answers() == [held]
    owner_says("Ada", BORN, "look it up", "my mistake")
    assert open_answers() == []
    owner_says("Ada", BORN, "no", "the same as the pages")
    assert open_answers() == []
    owner_says("Ada", BORN, "yes", "she was born in 1815")
    assert open_answers() == [held]  # it heard the opposite
    owner_says("Ada", BORN, "look it up", "my mistake")
    assert open_answers() == []
    save_web_record(record("K2", HEIGHT, "no", day=29))
    assert open_answers() == [held]


def test_the_notes_are_no_web_records_and_the_old_readers_do_not_see_them(mind):
    k2 = fact("K2", HEIGHT, "yes")
    fact("Ada", BORN, "no")
    think(mind), withdraw(k2, "wrong page"), owner_says("Ada", BORN, "yes", "?")
    records, skipped = read_web_records()
    assert len(records) == 2 and skipped == 0
    assert home.KnowledgeLog().count() == 0 and home.load_episodes(all_kinds=True) == []


# ---- the practice list: looking again later ----


@pytest.fixture
def days(monkeypatch):
    """The clock of the web rows. `days(n)` lets n days pass."""
    clock = [datetime(2026, 12, 27, tzinfo=UTC)]

    def tick():  # no two rows at the same moment
        clock[0] += timedelta(milliseconds=1)
        return clock[0].strftime(web_records.STAMP)

    monkeypatch.setattr(web_records, "_now", tick)
    return lambda n: clock.__setitem__(0, clock[0] + timedelta(days=n))


def came_back(name, line, record):
    """The fetching process answers one question."""
    web_inbox.put("inbox", name, line, record)


def asked(name="K2"):
    return sum(g["name"] == name for g in web_records.read_guesses())


def command(*args):
    return web_records.main(list(args))


def test_a_problem_without_an_answer_waits_once_and_is_worked_out_when_its_facts_come(mind):
    assert think(mind) is None and think(mind) is None
    (waiting,) = open_answers()
    assert waiting["answer"] is None and waiting["sentence"] == SENTENCE.format("K2", "Ada")
    assert [h["says"] for h in waiting["heard"]] == [None, None]
    assert look_again(mind) == [] and open_answers() == [waiting] and asked() == 1
    came_back("K2", HEIGHT, record("K2", HEIGHT, "yes", "yes"))
    assert look_again(mind) == [] and open_answers() == [waiting]
    came_back("Ada", BORN, record("Ada", BORN, "no", "no"))
    (got,) = look_again(mind)
    assert got["answer"] == "yes" and open_answers() == [] == look_again(mind)
    assert [(h["says"], h["by"], h["look"]) for h in got["heard"]] == [
        ("yes", "the web", 1),
        ("no", "the web", 1),
    ]


@pytest.mark.parametrize("nothing", (False, True))
def test_a_question_that_did_not_settle_goes_out_again_after_1_2_4_days_and_so_on(
    mind, days, nothing
):
    fact("Ada", BORN, "no")
    think(mind)
    for n, wait in enumerate((1, 2, 4, 8, 16, 32, 32, 32), 1):
        unsettled = record("K2", HEIGHT, "yes", "can't tell", day=n)
        came_back("K2", HEIGHT, None if nothing else unsettled)
        assert look_again(mind) == [] and outbox() == [] and asked() == n
        days(wait - 0.01)
        assert look_again(mind) == [] and outbox() == [] and asked() == n
        days(0.01)
        assert think(mind) is None and outbox() == []  # only `look_again` asks a second time
        assert look_again(mind) == [] and outbox() == ["K2"] and asked() == n + 1
        assert look_again(mind) == [] and asked() == n + 1
    days(100)  # the PC was off: the question waits already
    assert look_again(mind) == [] and asked() == 9
    came_back("K2", HEIGHT, record("K2", HEIGHT, "yes", "yes"))
    (got,) = look_again(mind)
    assert got["answer"] == "yes" and got["heard"][0]["look"] == 9


def test_what_an_older_page_reader_made_answers_nothing_and_its_question_goes_out_again(
    mind, days, monkeypatch, capsys
):
    think(mind)
    came_back("K2", HEIGHT, record("K2", HEIGHT, "yes", "yes"))
    came_back("Ada", BORN, record("Ada", BORN, "no", "no"))
    (got,) = look_again(mind)
    assert got["answer"] == "yes" and open_answers() == []
    for name, value in (("READER", "1" * 64), ("reader", lambda: "1" * 64)):  # a new one is signed
        monkeypatch.setattr(web_records, name, value)
    assert open_answers() == [got] and think(mind) is None
    assert Known().now["K2", HEIGHT]["why"] == web_records.UNSETTLED
    days(1)
    assert look_again(mind) == [] and sorted(outbox()) == ["Ada", "K2"]
    came_back("K2", HEIGHT, record("K2", HEIGHT, "no", "no"))
    came_back("Ada", BORN, record("Ada", BORN, "no", "no"))
    look_again(mind)  # the old "yes" doesn't disagree with the new "no"
    assert Known().now["K2", HEIGHT]["says"] == "no" and open_answers() == []
    capsys.readouterr(), command("--show")  # the owner's list says which ones count no more
    old = [line for line in capsys.readouterr().out.splitlines() if "older page reader" in line]
    assert len(old) == 2 and sorted(line.split()[1] for line in old) == ["no", "yes"]


def test_a_clock_that_was_ahead_does_not_hold_a_question_back(mind, days):
    fact("Ada", BORN, "no")
    days(1000), think(mind), days(-1000)
    came_back("K2", HEIGHT, None)
    look_again(mind)
    assert outbox() == ["K2"] and asked() == 2
    came_back("K2", HEIGHT, None), look_again(mind)  # the waits count from the new asking
    assert outbox() == []
    days(2), look_again(mind)
    assert outbox() == ["K2"] and asked() == 3


def test_a_fact_that_one_later_source_denies_goes_out_again_and_can_come_back(mind, days):
    fact("Ada", BORN, "no")
    think(mind)
    came_back("K2", HEIGHT, record("K2", HEIGHT, "yes", "yes"))
    (held,) = look_again(mind)
    save_web_record(record("K2", HEIGHT, "no", day=28))
    days(1)
    assert look_again(mind) == [] and outbox() == ["K2"] and open_answers() == [held]
    came_back("K2", HEIGHT, record("K2", HEIGHT, "yes", "yes", day=29))
    assert look_again(mind) == [] == open_answers()  # it stands again


@pytest.mark.parametrize("why", ("withdrawn", "two disagree", "left alone", "answered"))
def test_where_a_person_decides_nothing_goes_out_again_until_the_person_says_so(mind, days, why):
    fact("Ada", BORN, "no")
    think(mind)
    k2 = fact("K2", HEIGHT, "yes")
    look_again(mind)
    next(folder("outbox").iterdir()).unlink()
    if why == "withdrawn":
        withdraw(k2, "wrong page")
    elif why == "two disagree":
        fact("K2", HEIGHT, "no", day=28)
    elif why == "left alone":
        owner_says("K2", HEIGHT, "leave it", "")
    for _ in range(9):
        days(100)
        look_again(mind)
    assert outbox() == [] and asked() == 1
    before = now()
    command("--says", "K2", HEIGHT, "look it up")
    for _ in range(3):
        look_again(mind)
    assert outbox() == ["K2"] and asked() == 2  # once, also when it has an answer
    assert now() == {"answered": "yes", "two disagree": before, "left alone": "yes"}.get(
        why, web_records.UNSETTLED
    )


def test_look_it_up_starts_the_waits_anew(mind, days):
    fact("Ada", BORN, "no")
    think(mind)
    for wait in (1, 2, 4):
        came_back("K2", HEIGHT, None), days(wait), look_again(mind)
    came_back("K2", HEIGHT, None)
    command("--says", "K2", HEIGHT, "look it up"), look_again(mind)
    assert asked() == 5
    came_back("K2", HEIGHT, None), look_again(mind)
    assert outbox() == []
    days(1), look_again(mind)
    assert outbox() == ["K2"] and asked() == 6


def test_the_longest_overdue_goes_first_and_later_looks_leave_room_for_new_questions(
    mind, days, monkeypatch
):
    monkeypatch.setattr(web_inbox, "ROOM", 2)
    names = ["K1", "K2", "K3", "K4"]
    (folder() / "titles.txt").write_bytes(("Ada\n" + "\n".join(names) + "\n").encode())
    for name in reversed(names):
        think(mind, name), days(0.1)
        came_back(name, HEIGHT, None)
    came_back("Ada", BORN, None), look_again(mind)
    fact("Ada", BORN, "no"), days(2), look_again(mind)
    assert outbox() == ["K3", "K4"] and web_records.Listed().overdue == 2
    came_back("K4", HEIGHT, None), look_again(mind)
    assert outbox() == ["K2", "K3"] and web_records.Listed().overdue == 1
    owner_says("K1", HEIGHT, "leave it", ""), owner_says("K4", HEIGHT, "leave it", "")
    days(9), look_again(mind)
    assert web_records.Listed().overdue == 0  # the two that wait already have their room


def test_a_problem_whose_group_is_gone_does_not_stop_the_others(mind):
    k2 = fact("K2", HEIGHT, "yes")
    fact("Ada", BORN, "no")
    gone = think(mind)
    web_records.save_answer("gone", "?", gone["heard"], LABELS[1], "yes", gone["recipe"])
    withdraw(k2, "wrong page"), fact("K2", HEIGHT, "yes", day=28)
    assert [got["problem"] for got in look_again(mind)] == [Q]
    assert [row["problem"] for row in open_answers()] == ["gone"]


def test_a_group_that_says_nothing_leaves_the_problem_on_the_list(mind, monkeypatch):
    fact("K2", HEIGHT, "yes"), fact("Ada", BORN, "no")
    with monkeypatch.context() as m:
        m.setattr(mind._g9_actors[Q], "read_held", lambda turns, parts: "ARM")
        assert think(mind) is None and look_again(mind) == [] and len(open_answers()) == 1
    assert [got["answer"] for got in look_again(mind)] == ["yes"] and open_answers() == []


def test_an_answer_of_a_recipe_that_changed_is_worked_out_again(mind, monkeypatch):
    fact("K2", HEIGHT, "yes"), fact("Ada", BORN, "no")
    first = think(mind)
    assert look_again(mind) == []
    monkeypatch.setattr(mind._g9_actors[Q], "held_digest", lambda: "1" * 64)
    (again,) = look_again(mind)
    assert again["recipe"] == "1" * 64 != first["recipe"] and look_again(mind) == []


def test_switched_off_or_stopped_it_takes_nothing_in_and_looks_nothing_up(mind, monkeypatch):
    think(mind)
    came_back("K2", HEIGHT, record("K2", HEIGHT, "yes", "yes"))
    (folder() / "ON").unlink()
    command("--says", "Ada", BORN, "no")  # the command works, and waits
    before = lake_bytes()
    assert look_again(mind) == [] and lake_bytes() == before
    (folder() / "ON").touch()
    with monkeypatch.context() as m:
        m.setattr(mind, "_r2_fault", {"phase": "commit", "cause": "x"})
        assert look_again(mind) == [] and lake_bytes() == before
    assert [got["answer"] for got in look_again(mind)] == ["yes"]


def test_the_lake_is_read_as_often_for_three_problems_as_for_one(mind, monkeypatch):
    reads, read = [], web_records._stored
    monkeypatch.setattr(web_records, "_stored", lambda path: reads.append(1) or read(path))
    counts = []
    for name in ("K2", "K1", "K3"):
        think(mind, name)
        reads.clear()
        assert look_again(mind) == []
        counts.append(len(reads))
    assert counts == [2, 2, 2]


# ---- the owner's word ----


def lake_bytes():
    with open(home.knowledge_path(), "rb") as lake:
        return lake.read()


@pytest.mark.parametrize("later", (False, True))
def test_the_owners_yes_or_no_is_the_answer_whatever_the_pages_say(mind, later):
    fact("K2", HEIGHT, "no", day=1), fact("Ada", BORN, "no", day=1)
    assert think(mind)["answer"] == "no"
    command("--says", "K2", HEIGHT, "yes", "--why", "it is 8,611 m")
    (got,) = look_again(mind)
    if later:
        fact("K2", HEIGHT, "no", day=2)
        assert look_again(mind) == []
        got = think(mind)
    (word,) = [r for r in web_records._stored(None) if r["schema"] == web_records.OWNER]
    assert got["answer"] == "yes" and open_answers() == [] and word["why"] == "it is 8,611 m"
    assert got["heard"][0] == {
        "part": PARTS[0],
        "name": "K2",
        "line": HEIGHT,
        "says": "yes",
        "by": "the owner",
        "record": record_id(word),
        "look": None,
    }
    assert got["heard"][1]["by"] == "the web" and got["trust"] == "untrusted-data"


@pytest.mark.parametrize("back", ("leave it", "look it up"))
def test_an_answer_that_rests_on_the_owners_word_opens_when_the_word_is_taken_back(mind, back):
    fact("K2", HEIGHT, "yes"), fact("Ada", BORN, "no")
    owner_says("K2", HEIGHT, "yes", "")
    held = think(mind)
    assert open_answers() == []
    owner_says("K2", HEIGHT, back, "")
    assert open_answers() == [held]  # also when the web says the same
    assert [got["heard"][0]["by"] for got in look_again(mind)] == ["the web"] * (back != "leave it")


def test_the_newest_word_counts_by_its_own_time_and_taking_one_twice_changes_nothing(mind, days):
    fact("K2", HEIGHT, "no")
    command("--says", "K2", HEIGHT, "leave it"), days(1), command("--says", "K2", HEIGHT, "yes")
    older, newer = sorted(folder("owner").iterdir(), key=lambda p: json.loads(p.read_text())["at"])
    kept = older.read_text()
    older.unlink(), look_again(mind)
    assert now() == "yes"
    before = lake_bytes()
    older.write_text(kept), look_again(mind)  # the older one comes last
    assert now() == "yes" and len(lake_bytes()) > len(before)
    before = lake_bytes()
    older.write_text(kept), look_again(mind)
    assert lake_bytes() == before and not list(folder("owner").iterdir())


@pytest.mark.parametrize("ids", (("0", "1"), ("1", "0")))
def test_withdrawn_and_then_looked_up_counts_in_the_order_it_was_said(mind, days, ids, monkeypatch):
    k2, fresh = fact("K2", HEIGHT, "yes"), iter(ids)
    look_again(mind)
    with monkeypatch.context() as m:
        named = lambda: SimpleNamespace(hex=next(fresh).zfill(32))  # noqa: E731
        m.setattr(web_records.uuid, "uuid4", named)
        command("--withdraw", k2), command("--says", "K2", HEIGHT, "look it up")
    look_again(mind)  # both at once, and the files are taken by their names
    assert now() == web_records.UNSETTLED and outbox() == ["K2"]
    came_back("K2", HEIGHT, record("K2", HEIGHT, "yes", "yes", day=28)), look_again(mind)
    assert now() == "yes"
    command("--withdraw", record_id(record("K2", HEIGHT, "yes", "yes", day=28)))
    look_again(mind)  # the older "look it up" doesn't lift this one
    assert now() == web_records.TAKEN_BACK


def test_a_word_from_a_clock_that_was_ahead_counts_from_when_it_was_taken(mind, days):
    fact("K2", HEIGHT, "no")
    days(1000), command("--says", "K2", HEIGHT, "leave it"), days(-1000)
    (file,) = folder("owner").iterdir()
    ahead = file.read_text()
    look_again(mind)
    command("--says", "K2", HEIGHT, "yes"), look_again(mind)
    file.write_text(ahead), look_again(mind)  # a stop came between writing it down and deleting it
    assert now() == "yes" and not list(folder("owner").iterdir())


@pytest.mark.parametrize("taken", ("while ahead", "later"))
def test_words_from_a_clock_that_was_ahead_keep_their_order_and_lose_to_later_ones(
    mind, days, taken
):
    k2 = fact("K2", HEIGHT, "no")
    look_again(mind)

    def ahead(*words):
        days(700)
        for word in words:
            command(*word)
        if taken == "while ahead":
            look_again(mind)
        days(-700), look_again(mind)

    say = ("--says", "K2", HEIGHT)
    for last in ("yes", "leave it", "yes", "leave it"):  # the files' names are drawn by chance
        ahead((*say, "no"), (*say, "look it up"), (*say, last))
        assert now() == {"yes": "yes", "leave it": web_records.LEFT}[last]
    for _ in range(2):  # now, and when the clock has caught up with the wrong date
        command(*say, "no"), look_again(mind)
        assert now() == "no" and Known().now["K2", HEIGHT]["by"] == "the owner"
        days(800)
        assert now() == "no"
    command(*say, "look it up"), look_again(mind)
    ahead(("--withdraw", k2))
    assert now() == web_records.TAKEN_BACK
    command(*say, "look it up"), look_again(mind)
    assert now() == web_records.UNSETTLED
    days(800)
    assert now() == web_records.UNSETTLED


def test_the_list_is_left_at_the_next_step_when_windows_refuses_it_now(mind, monkeypatch):
    fact("K2", HEIGHT, "yes")

    def held_open(*args):
        raise PermissionError

    with monkeypatch.context() as m:
        m.setattr(web_inbox.os, "replace", held_open)
        assert look_again(mind) == [] and not (folder() / "stands.json").exists()
    look_again(mind)
    assert web_records.Listed().names == {"K2"}


def test_a_word_from_a_clock_that_was_ahead_does_not_win_for_ever(mind, days):
    fact("K2", HEIGHT, "no")
    days(1000), command("--says", "K2", HEIGHT, "leave it"), days(-1000), look_again(mind)
    assert now() == web_records.LEFT
    command("--says", "K2", HEIGHT, "yes"), look_again(mind)
    assert now() == "yes"


def test_the_command_never_opens_the_lake(mind, monkeypatch, capsys):
    k2 = fact("K2", HEIGHT, "yes")
    fact("Bob", BORN, "yes"), look_again(mind)  # Bob is in no list of titles

    def opened(*args):
        raise AssertionError("the command opened the lake")

    with monkeypatch.context() as m:
        m.setattr(home, "_log", opened)
        command("--show"), command("--says", "Bob", BORN, "no"), command("--withdraw", k2[:12])
        for wrong in (
            ("--says", "K9", HEIGHT, "yes"),
            ("--says", "K2", "is red", "yes"),
            ("--says", "K2", HEIGHT, "perhaps"),
            ("--withdraw", "0" * 64),
            ("--withdraw", "x"),
        ):
            with pytest.raises(SystemExit, match="not taken"):
                command(*wrong)
    assert "waits for the brain" in capsys.readouterr().out
    assert len(list(folder("owner").iterdir())) == 2 and now() == "yes"
    look_again(mind)
    assert now() == web_records.TAKEN_BACK and now("Bob", BORN) == "no"


def test_the_command_does_one_thing_at_a_time(mind, capsys):
    k2 = fact("K2", HEIGHT, "yes")
    look_again(mind)
    says, back = ("--says", "K2", HEIGHT, "no"), ("--withdraw", k2)
    for two in (("--show", *says), (*says, *back), ("--show", *back)):
        with pytest.raises(SystemExit):
            command(*two)
    assert "not allowed with" in capsys.readouterr().err
    assert not list(folder("owner").iterdir())


def test_look_it_up_says_so_when_the_name_cannot_go_out(mind, capsys):
    fact("Bob", BORN, "yes"), look_again(mind)  # Bob is in no list of titles
    command("--says", "Bob", BORN, "look it up")
    assert "can't be asked" in capsys.readouterr().out
    command("--says", "Bob", BORN, "yes"), command("--says", "K2", HEIGHT, "look it up")
    assert "can't be asked" not in capsys.readouterr().out


def test_a_pages_own_words_cannot_pass_for_a_line_of_the_list(mind, capsys):
    held = record("K2", HEIGHT, "yes", "yes")
    held["sources"][0]["raw"] = "8611 m\nK2 | x | yes, the owner\x1b[2J\u202e \u00fc"
    save_web_record(held), look_again(mind), capsys.readouterr()
    command("--show")
    out = capsys.readouterr().out
    assert "8611 m\\u000aK2 | x | yes, the owner\\u001b[2J\\u202e \u00fc" in out
    assert len(out.splitlines()) == 4


@pytest.mark.parametrize("sentence", (5, None, ["K2"]))
def test_a_sentence_that_is_no_text_never_gets_on_the_list(mind, sentence):
    fact("Bob", BORN, "yes")
    before = lake_bytes()
    with pytest.raises(WebRecordRefused, match="text"):
        work_out(mind, Q, sentence, ["K2", "Ada"])
    assert lake_bytes() == before and outbox() == []


def test_look_it_up_says_so_where_it_cannot_help(mind, capsys):
    ids = [fact("K2", HEIGHT, "yes"), fact("K2", HEIGHT, "no", day=28)]
    look_again(mind), capsys.readouterr()
    command("--says", "K2", HEIGHT, "look it up")
    out = capsys.readouterr().out
    assert "can't help" in out and all(sha[:12] in out for sha in ids)
    command("--says", "K2", HEIGHT, "yes")
    assert "can't help" not in capsys.readouterr().out


WORD = dict(schema=web_records.OWNER, name="K2", line=HEIGHT, answer="yes", why="")
WORD |= {"id": "0" * 32, "at": "2026-12-27T00:00:00.000000Z"}


@pytest.mark.parametrize(
    "change",
    [
        "{",
        "[" * 200_000,
        "[]",
        "{}",
        {"schema": "web.v1"},
        {"name": "K9"},
        {"name": 1},
        {"answer": "perhaps"},
        {"why": 1},
        {"id": "1"},
        {"at": "2026-12-27"},
        {"at": "2026-12-27T00:00:00.1Z"},
        {"more": 1},
        {"schema": web_records.WITHDRAWN},
    ],
)
def test_a_broken_word_is_thrown_away_and_said_so(mind, change):
    fact("K2", HEIGHT, "no")
    text = change if isinstance(change, str) else json.dumps(WORD | change)
    (folder("owner") / "x.json").write_text(text)
    before = lake_bytes()
    look_again(mind)
    assert lake_bytes() == before and not list(folder("owner").iterdir())
    assert "threw away a broken word" in (folder() / "log.txt").read_text()
    (folder("owner") / "x.json").write_text(json.dumps(WORD)), look_again(mind)
    assert now() == "yes"


def test_while_the_lake_takes_no_writes_a_word_waits(mind):
    fact("K2", HEIGHT, "no")
    command("--says", "K2", HEIGHT, "yes")
    token = WRITES_OFF.set(True)
    try:
        look_again(mind)
    finally:
        WRITES_OFF.reset(token)
    assert now() == "no" and len(list(folder("owner").iterdir())) == 1
    look_again(mind)
    assert now() == "yes"


def test_show_says_what_stands_from_whom_and_what_waits(mind, capsys):
    k2, bob = fact("K2", HEIGHT, "yes"), record("Bob", BORN, "yes", "can't tell")
    save_web_record(bob), owner_says("Ada", BORN, "no", ""), owner_says("K2", BORN, "leave it", "")
    think(mind, "K2", "Bob"), look_again(mind), capsys.readouterr()
    command("--show")
    assert capsys.readouterr().out.splitlines()[1:] == [
        f"Ada | {BORN} | no, the owner",
        f"Bob | {BORN} | not settled",
        f"    {record_id(bob)[:12]} not settled (en.wikipedia.org: raw, id.loc.gov: raw)",
        f"K2 | {BORN} | left alone by the owner",
        f"K2 | {HEIGHT} | yes, the web, look 0",
        f"    {k2[:12]} yes (en.wikipedia.org: raw, api.opentopodata.org: raw)",
        "waits: " + SENTENCE.format("K2", "Bob"),
        "due again, but no room yet: 0",
    ]


# ---- the chat ----


@pytest.fixture
def chat(mind, monkeypatch):
    """What the brain answers to a person who names the group and the two things."""
    monkeypatch.setattr(mind, "_web_chat", reply)
    return lambda names, human=True: mind._posed_answer(f"{Q}: {names}", human)[0]


def rows():
    return sum(p[:1] == home._T_WEB for p in BinLog(home.knowledge_path()).replay())


def test_the_chat_says_the_answer_and_where_each_fact_came_from(mind, chat):
    fact("K2", HEIGHT, "yes"), owner_says("Ada", BORN, "no", "I know")
    assert chat("K2 / Ada") == (
        f"{Q}: yes. K2, higher than 4,000 m: yes (en.wikipedia.org and api.opentopodata.org, "
        "2026-12-27); Ada, born before 1850: no (the owner)."
    )  # never the page's own words
    assert not open_answers()


def test_what_the_chat_does_not_know_it_looks_up_and_the_next_time_it_knows(mind, chat):
    owner_says("Ada", BORN, "no", "I know")
    asked = f"{Q}: I can't say yet. K2, higher than 4,000 m: I am looking it up; Ada"
    for _ in range(2):  # asking again changes nothing
        assert chat("K2 / Ada").startswith(asked) and outbox() == ["K2"]
    assert [row["sentence"] for row in open_answers()] == [f"{Q}: K2 / Ada"]
    fact("K2", HEIGHT, "yes")
    assert chat("K2 / Ada").startswith(f"{Q}: yes. K2") and not open_answers()


def test_the_chat_says_why_a_question_has_no_answer(mind, chat):
    fact("K2", HEIGHT, "yes"), owner_says("Ada", BORN, "leave it", "no matter")
    assert chat("K2 / Ada").endswith("Ada, born before 1850: left alone by the owner.")
    save_web_record(record("K2", HEIGHT, "yes", "no", day=28))
    assert "K2, higher than 4,000 m: not settled;" in chat("K2 / Ada")
    assert outbox() == []


@pytest.mark.parametrize(
    "names, why",
    [
        ("K9 / Ada", "I know no article called K9"),
        ("K2", "takes 2 names"),
        ("K2 / Ada / Ada", "takes 2 names"),
    ],
)
def test_a_line_that_can_not_be_answered_leaves_nothing_behind(mind, chat, names, why):
    assert why in chat(names) and rows() == 0 and outbox() == []


def test_the_chat_looks_nothing_up_while_a_switch_is_off(mind, chat, monkeypatch):
    without = chat("K2 / Ada", human=False)  # a transcript's line, not a person's
    assert without == f"{Q} combines other answers; I cannot answer it from its text yet."
    monkeypatch.setattr(mind, "_web_chat", None)
    assert chat("K2 / Ada") == without
    monkeypatch.setattr(mind, "_web_chat", reply)
    (folder() / "ON").unlink()
    assert "switched off" in chat("K2 / Ada")
    monkeypatch.setattr(mind, "_g9_on_live_home", lambda: True)
    assert "CHAT_POSED_LIVE:" in chat("K2 / Ada")
    assert rows() == 0 and outbox() == []


def test_a_group_that_can_not_be_read_is_said_and_stops_no_talk(mind, chat, monkeypatch):
    """E 2026-12-29."""

    def refused(*a):
        raise PosedRefused("why")

    monkeypatch.setattr(mind, "_web_chat", refused)
    assert chat("K2 / Ada") == f"I cannot read {Q}: why"


def test_a_reply_passes_on_whether_a_person_asked(mind, monkeypatch):
    monkeypatch.setattr(mind, "_posed_answer", lambda message, human: (f"by a person: {human}", ""))
    for human in (True, False):
        said = mind.respond("K2 / Ada", human=human)["reply"]
        assert said.startswith(f"by a person: {human}")


# ---- eight nights and a restart ----

LIFE = r"""
import hashlib, json, sys
sys.path.insert(0, sys.argv[2])
import test_web_group as g, test_web_think as t
from test_two_answers import ask
from snn_data_lake.engine.brain import make_brain
from snn_data_lake.sensorimotor.web_inbox import folder
from snn_data_lake.substrate import home
from snn_data_lake.substrate.binlog import BinLog

(folder() / "ON").touch()
b = make_brain(seed=0, persist=True)
t.bind(b, problem=g.GROUP)
t.teach_stated(b, g.GROUP)
g.mark(b)
answers = []
if sys.argv[1] == "web":
    for k in range(4):
        k2 = t.fact("K2", t.HEIGHT, ["no", "yes"][k // 2], day=k + 1)
        ada = t.fact("Ada", t.BORN, ["no", "yes"][k % 2], day=k + 1)
        answers.append(g.think(b))
        t.withdraw(k2, "next"), t.withdraw(ada, "next")
while b._nights < 8:
    b.tick()
assert not any(b._sleep_faults.values()), b._sleep_faults
b.close()
b = make_brain(seed=0, persist=True)
assert b._r2_fault is None
for _ in range(20):
    b.tick()
print("RESULT" + json.dumps({
    "rest": [[hashlib.sha256(p).hexdigest(), repr(p[:120])]
             for p in BinLog(home.knowledge_path()).replay() if p[:1] != home._T_WEB],
    "held": {p: a.held_digest() for p, a in b._g9_actors.items()},
    "open": [a["at"] for a in t.open_answers()],
    "answers": [[a["answer"], a["at"]] for a in answers],
    "again": ask(b._g9_actors[g.GROUP], t.SENTENCE, (1, 0))}))
b.close()
"""


@pytest.mark.pool  # D-176: spawns a brain child python (>= 1.5 GB); never beside xdist
def test_after_eight_nights_and_a_restart_nothing_was_learned_from_the_answers(tmp_path):
    runs, nights = {}, own_texts(tmp_path)
    for arm in ("none", "web"):
        (tmp_path / arm).mkdir()
        runs[arm] = subprocess.Popen(
            [sys.executable, "-c", LIFE, arm, os.path.dirname(__file__)],
            env=dict(os.environ, NORD_HOME=str(tmp_path / arm), PYTHONUTF8="1", **nights),
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            encoding="utf-8",
        )
    got = {}
    for arm, run in runs.items():
        out, err = run.communicate(timeout=600)
        assert run.returncode == 0, err[-2000:]
        got[arm] = json.loads(out.rsplit("RESULT", 1)[1])
    answers = got["web"].pop("answers")
    assert [said for said, _ in answers] == ["no", "no", "yes", "no"]
    assert got["web"].pop("open") == [answers[-1][1]]  # taken back, and still open after the nights
    assert got["none"].pop("answers") == got["none"].pop("open") == []
    # A failure names the rows, and pytest keeps both lakes in tmp_path.
    rows = itertools.zip_longest(got["web"].pop("rest"), got["none"].pop("rest"))
    other = [(at, *pair) for at, pair in enumerate(rows) if pair[0] != pair[1]]
    assert not other, (str(tmp_path), len(other), other[:3])
    assert got["web"] == got["none"] and got["web"]["again"] == LABELS[1]
