"""The brain thinks with what it looked up: two web facts go through a rule that a group learned.

Signed text: specs/022-unified-brain-arc/evidence/web-lookup-ROW-1227.md, section 3, points 9 to 11,
and two-answers-group-DESIGN-1227.md beside it (A and B, 2026-12-27). Off by default.
"""

import itertools
import json
import os
import subprocess
import sys
import threading

import pytest
from test_g9_posed_actor import _bind
from test_g10_alpha_route import PARTS, Q
from test_r2_replay_hydration import _private_brain
from test_two_answers import RULES, pairs_factory, teach, texts
from test_web_records import BORN, HEIGHT, library, satellite, wikipedia

from snn_data_lake.readout.posed_problem import PosedRefused
from snn_data_lake.readout.taught_problems import LABELS, Turn
from snn_data_lake.sensorimotor import web_fetch, web_inbox, web_lookup, web_records, web_think
from snn_data_lake.sensorimotor.web_inbox import folder
from snn_data_lake.sensorimotor.web_records import (
    WebRecordRefused,
    close_question,
    make_web_record,
    open_answers,
    open_question,
    read_web_records,
    record_id,
    save_web_record,
    standing,
    withdraw,
)
from snn_data_lake.sensorimotor.web_think import work_out
from snn_data_lake.substrate import home
from snn_data_lake.substrate.binlog import BinLog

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


def bind(brain, web=WEB):
    for part, first in zip(PARTS, (0, 10), strict=True):
        _bind(brain, problem_id=part, first=first, origin="constructed")
    f = pairs_factory(brain)
    f["units"] = [{**u, "unit_id": u["unit_id"] + 40} for u in f["units"]]
    f["attachments"] = [{**r, "target": r["target"] + 40} for r in f["attachments"]]
    if web:
        f["composite"] = {**f["composite"], "web": web}
    brain.bind_part_d_reader(f)
    return brain._g9_actors[Q]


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
    """The same lessons through the brain's own door, so that a restart keeps them. The two parts
    say what the lesson says they do."""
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


def think(brain, first="K2", second="Ada"):
    return work_out(brain, Q, SENTENCE.format(first, second), [first, second])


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
    assert got["heard"] == [
        {"part": PARTS[0], "name": "K2", "line": HEIGHT, "says": says[a], "record": ids[0]},
        {"part": PARTS[1], "name": "Ada", "line": BORN, "says": says[b], "record": ids[1]},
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
    assert think(mind) is None and open_answers() == []


def test_a_question_that_was_looked_up_and_did_not_settle_is_not_asked_again(mind):
    save_web_record(record("K2", HEIGHT, "yes", "can't tell"))
    fact("Ada", BORN, "no")
    assert think(mind) is None and outbox() == []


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


def now():
    held = standing().get(("K2", HEIGHT), "never looked up")
    return held["answer"] if isinstance(held, dict) else held


def test_the_later_lookup_rule(lake):
    assert now() == "never looked up"
    save_web_record(record("K2", HEIGHT, "yes"))
    assert now() is False  # one source
    fact("K2", HEIGHT, "yes", day=1)
    assert now() == "yes"
    save_web_record(record("K2", HEIGHT, "can't tell", "can't tell", day=2))
    save_web_record(record("K2", HEIGHT, "yes", "can't tell", day=3))
    assert now() == "yes"  # a later "can't tell" changes nothing
    save_web_record(record("K2", HEIGHT, "yes", "no", day=4))
    assert now() is False  # one later source says the opposite
    save_web_record(record("K2", HEIGHT, "yes", "can't tell", day=5))
    assert now() is False
    fact("K2", HEIGHT, "yes", day=6)
    assert now() == "yes"  # looked up again, and settled again


@pytest.mark.parametrize("which", (0, 1))
def test_two_settled_records_that_contradict_give_no_answer_until_one_is_withdrawn(lake, which):
    ids = [fact("K2", HEIGHT, "yes", day=1), fact("K2", HEIGHT, "no", day=2)]
    assert now() is False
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
        assert not {"withdraw", "close_question", "open_question"} & set(vars(module)), module


def test_the_owners_correction_wins_over_every_later_lookup(lake):
    fact("K2", HEIGHT, "no", day=1)
    fact("Ada", HEIGHT, "yes", day=1)
    close_question("K2", HEIGHT, "it is 8,611 m")
    assert now() is False
    fact("K2", HEIGHT, "no", day=2)
    assert now() is False  # the wrong fact came back, and still answers nothing
    assert standing()["Ada", HEIGHT]["answer"] == "yes"  # that question alone
    open_question("K2", HEIGHT, "the page is right now")
    assert now() == "no"
    with pytest.raises(WebRecordRefused, match="signed table"):
        close_question("K2", "is red", "?")


def test_a_closed_question_that_was_never_looked_up_is_not_asked(mind):
    close_question("K2", HEIGHT, "leave it")
    assert think(mind) is None and outbox() == ["Ada"]


# ---- taking a fact back ----


def test_a_withdrawn_question_is_not_asked_again_by_itself(mind):
    withdraw(fact("K2", HEIGHT, "yes"), "wrong page")  # its only record
    fact("Ada", BORN, "no")
    assert standing()["K2", HEIGHT] is False and think(mind) is None and outbox() == []
    fact("K2", HEIGHT, "no", day=28)
    assert think(mind)["heard"][0]["says"] == "no"


@pytest.mark.parametrize("name", ["K2 ", "k2", "", " ", None, "K3"])
@pytest.mark.parametrize("change", [close_question, open_question])
def test_a_correction_with_a_name_nothing_has_is_refused(mind, change, name):
    fact("K2", HEIGHT, "yes")
    with pytest.raises(WebRecordRefused, match="letter for letter"):
        change(name, HEIGHT, "?")
    assert standing()["K2", HEIGHT]


def test_a_correction_may_name_a_record_or_a_listed_article(mind):
    fact("Bob", BORN, "yes")  # no longer in the list
    assert close_question("Bob", BORN, "?") and close_question("K2", HEIGHT, "never looked up")
    assert standing() == {("Bob", BORN): False, ("K2", HEIGHT): False}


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
    close_question("Ada", BORN, "she was born in 1815")
    assert open_answers() == [held]
    open_question("Ada", BORN, "my mistake")
    assert open_answers() == []
    save_web_record(record("K2", HEIGHT, "no", day=29))
    assert open_answers() == [held]


def test_the_notes_are_no_web_records_and_the_old_readers_do_not_see_them(mind):
    k2 = fact("K2", HEIGHT, "yes")
    fact("Ada", BORN, "no")
    think(mind), withdraw(k2, "wrong page"), close_question("Ada", BORN, "?")
    records, skipped = read_web_records()
    assert len(records) == 2 and skipped == 0
    assert home.KnowledgeLog().count() == 0 and home.load_episodes(all_kinds=True) == []


# ---- eight nights and a restart ----

LIFE = r"""
import hashlib, json, sys
sys.path.insert(0, sys.argv[2])
import test_web_think as t
from test_two_answers import ask
from snn_data_lake.engine.brain import make_brain
from snn_data_lake.sensorimotor.web_inbox import folder
from snn_data_lake.substrate import home
from snn_data_lake.substrate.binlog import BinLog

(folder() / "ON").touch()
b = make_brain(seed=0, persist=True)
t.bind(b)
t.teach_at_the_door(b)
for problem in (*t.PARTS, t.Q):
    b._g9_apply_source({"op": "solved", "problem_id": problem})
answers = []
if sys.argv[1] == "web":
    for k in range(4):
        k2 = t.fact("K2", t.HEIGHT, ["no", "yes"][k // 2], day=k + 1)
        ada = t.fact("Ada", t.BORN, ["no", "yes"][k % 2], day=k + 1)
        answers.append(t.think(b))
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
    "rest": [hashlib.sha256(p).hexdigest() for p in BinLog(home.knowledge_path()).replay()
             if p[:1] != home._T_WEB],
    "held": {p: a.held_digest() for p, a in b._g9_actors.items()},
    "open": [a["at"] for a in t.open_answers()],
    "answers": [[a["answer"], a["at"]] for a in answers],
    "again": ask(b._g9_actors[t.Q], t.SENTENCE, (1, 0))}))
b.close()
"""


def test_after_eight_nights_and_a_restart_nothing_was_learned_from_the_answers(tmp_path):
    runs = {}
    for arm in ("none", "web"):
        (tmp_path / arm).mkdir()
        runs[arm] = subprocess.Popen(
            [sys.executable, "-c", LIFE, arm, os.path.dirname(__file__)],
            env=dict(os.environ, NORD_HOME=str(tmp_path / arm), PYTHONUTF8="1"),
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
    assert got["web"] == got["none"] and got["web"]["again"] == LABELS[1]
