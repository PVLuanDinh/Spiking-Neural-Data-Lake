"""A problem of the owner's own, taught by rules that the owner says (readout/own_lessons.py).

The lines' tests need no brain. The brain tests use eight taught and eight exam texts per problem,
exposed seed 9900 and scripted exam verdicts: bookkeeping, not a measure of learning. Throwaway
homes only."""

import json
import threading
from types import SimpleNamespace

import pytest
import test_g3_shared_home as small
from test_g3_shared_home import ONE, SEED
from test_g10_set_steps import _smaller
from test_hidden_step import Ledger
from test_night_practice import OLD, _made, _night
from test_r2_replay_hydration import _close_for_restart

from snn_data_lake.instruments import combined_skill as cs
from snn_data_lake.instruments import curiosity_pick as cp
from snn_data_lake.instruments import hidden_step as hs
from snn_data_lake.instruments import shared_home as sh
from snn_data_lake.readout import corrections
from snn_data_lake.readout import own_lessons as own
from snn_data_lake.readout import taught_problems as tp
from snn_data_lake.readout.posed_problem import PosedRefused
from snn_data_lake.substrate import home, learner_events

OWN = "gs.t7.own"
SAME = "gs.t7.p3.0"  # the listed problem whose rule the lines below say
RULE = [f"every ace {w} = GOAL" for w in ("arc", "ark", "art")]
RULE += [f"every act {w} = GOAL" for w in ("ash", "axe", "bag")]
REST = "the rest = GREET"
V2 = {**OLD, "exam": "exam.v2"}


@pytest.fixture(autouse=True)
def no_answers():
    """A new process knows no owner's answers."""
    tp.OWN_ANSWERS.clear()
    yield
    tp.OWN_ANSWERS.clear()


class Brain:
    """What `own_lessons` asks of a brain, with a list for a ledger."""

    def __init__(self, states=(), listed=(), rows=(), seed=SEED):
        self.states = dict(states)
        ledger = Ledger(self.states)
        ledger.rows = list(rows)
        ledger.ledger = lambda pid: SimpleNamespace(state=self.states[pid])
        ledger.run_ended = lambda pid: True
        self.grower = SimpleNamespace(ledger=ledger, solo_refusal=lambda brain, pid: None)
        self._night_practice = SimpleNamespace(listed=listed, own=seed)
        self._r2_lock, self._g9_port_mode, self._closed = threading.RLock(), True, False
        self._g9_actors, self.said = {}, 0

    def say(self, text, pid=OWN):
        self.said += 1
        line = f"lesson {pid}: {text}"
        held = {"line": line, "at": f"t{self.said}", "teacher": corrections.TEACHERS[0]}
        name, said = own.parse(line)
        return own.take(self, name, said, held)

    @property
    def rows(self):
        return self.grower.ledger.rows

    def now(self, pid=OWN):
        return {i: y for i, (y, _) in own.answers(self.rows, pid).items()}


def told(rule, pid=OWN, **more):
    brain = Brain(**more)
    for text in rule:
        brain.say(text, pid)
    return brain


def as_listed(pid):
    return {i: tp.GS_PROBLEMS[pid].labelling(*i) for i in own.ITEMS}


# ---- the lines -------------------------------------------------------------------------
def test_the_lines_answer_every_text_as_the_rule_does():
    brain = told([*RULE, REST])
    assert brain.now() == as_listed(SAME) and len(own.ITEMS) == 864
    assert told([REST, *RULE]).now() == brain.now()  # "the rest" stands under all others
    assert [r["line"] for r in own.lines(brain.rows, OWN)] == [
        f"lesson {OWN}: {t}" for t in [*RULE, REST]
    ]


def test_the_newest_line_counts_and_an_undo_takes_it_back():
    brain = told([*RULE, REST])
    before = brain.now()
    brain.say("every ace = GREET")
    after = brain.now()
    assert all(y == (0 if i[0] == 0 else before[i]) for i, y in after.items())
    assert "I took back: lesson gs.t7.own: every ace = GREET" in brain.say("undo")
    assert brain.now() == before
    brain.say("the rest = GOAL")  # the newest of these
    assert set(brain.now().values()) == {1}


@pytest.mark.parametrize(
    "text, pid, why",
    (
        ("the rest = GREET", "gs.q.own", "OWN_NAME"),
        ("undo", OWN, "OWN_EMPTY"),
        ("the rest = GREET", "gs.t3.own", "OWN_TAKEN"),  # a problem that the brain holds
        ("the rest = GREET", "gs.t4.own", "OWN_TAKEN"),  # one of the night's list
        ("the rest = GREET", "gs.t5.own", "OWN_TAKEN"),  # a hidden step
        ("every cat = GOAL", OWN, "OWN_WORDS: I don't know cat"),
        ("every ace act = GOAL", OWN, "OWN_WORDS: no text has two"),
        ("every arc beg = GOAL", OWN, "OWN_NARROW"),
        ("ace add arc beg cue = GOAL", OWN, "OWN_SINGLE"),
        ("every arc = YES", OWN, "OWN_ANSWER"),
        ("as gs.t9.p3.0", OWN, "OWN_AS: gs.t9.p3.0 is no problem that I solved"),
    ),
)
def test_what_is_refused_by_name_and_leaves_no_row(text, pid, why):
    steps = {"kind": own.STEPS_KIND, "problem_id": SAME, "steps": ["gs.t5.q3.1"]}
    brain = Brain({"percept": "OPEN", "gs.t3.p4.2": "OPEN"}, ["gs.t4.p3.0"], [steps])
    with pytest.raises(PosedRefused, match=why):
        brain.say(text, pid)
    assert brain.rows == [steps]


def test_a_place_that_the_grower_refuses_is_refused():
    brain = Brain()
    brain.grower.solo_refusal = lambda brain, pid: "GS_LAST: the last problem is there"
    with pytest.raises(PosedRefused, match="GS_LAST"):
        brain.say(REST)
    assert not brain.rows


def test_every_line_that_may_be_said_names_36_texts_or_more():
    brain = Brain()
    for text in ("every ace ape arc = GOAL", "every ace ape = GOAL", "every cue ace = GOAL"):
        assert "I keep it" in brain.say(text)
    assert [sum(i[0] == 0 and i[1] == 1 and i[2] == 0 for i in own.ITEMS)] == [36]


def test_what_is_no_lesson_stays_talk():
    for line in ("lesson learned: it is = 5", "a lesson for you", "Lesson one: every day = GOAL"):
        assert corrections.parse(line) is None
    assert corrections.parse(f"  LESSON {OWN}:  the  rest = goal") == {
        "problem": OWN,
        "lesson": {"words": [], "new": "GOAL"},
    }


# ---- when the brain begins -------------------------------------------------------------
def test_a_problem_waits_until_it_is_whole_and_says_why():
    brain = told(RULE)
    assert own.tonight(brain, SEED) == [] and not tp.OWN_ANSWERS
    assert "432 of 864 texts have an answer" in brain.say(RULE[0])
    assert "All 864 texts" in brain.say(REST)
    few = told(["every ace arc = GOAL"])
    assert "only 72 texts have the rarer answer" in few.say(REST)
    assert own.tonight(few, SEED) == []


def test_a_line_that_decides_only_six_texts_is_named_and_the_problem_waits():
    """Reviewer A: no lesson may be there for what is left of a line."""
    narrow = "every act ape arc = GOAL"
    over = [f"every {w} = GREET" for w in ("beg", "bet", "big", "bin", "bit")]
    brain = told([narrow, *over, *RULE])
    said = brain.say(REST)
    assert sum(who[0] == 0 for _, who in own.answers(brain.rows, OWN).values()) == 6
    assert f'"lesson {OWN}: {narrow}" still decides some texts, but only' in said
    assert own.tonight(brain, SEED) == []


def test_the_first_night_closes_it_and_no_later_line_changes_it():
    brain = told([*RULE, REST])
    assert own.tonight(brain, SEED) == [OWN] == own.tonight(brain, SEED)
    closed = [r for r in brain.rows if r["kind"] == own.CLOSED_KIND]
    assert len(closed) == 1 and closed[0]["seed"] == SEED
    for text in ("every ace = GREET", "undo"):
        with pytest.raises(PosedRefused, match="OWN_CLOSED"):
            brain.say(text)
    with pytest.raises(PosedRefused, match="OWN_SEED"):
        own.tonight(brain, SEED + 1)
    problem = tp.GS_PROBLEMS[OWN]
    assert {i: tp.LABELS.index(problem.label(SEED, i)) for i in own.ITEMS} == as_listed(SAME)


def test_a_restart_works_the_answers_out_again_and_names_a_change():
    brain = told([*RULE, REST])
    with pytest.raises(KeyError, match="OWN_UNSAID"):
        tp.GS_PROBLEMS[OWN].labelling(*own.ITEMS[0])
    own.tonight(brain, SEED)
    tp.OWN_ANSWERS.clear()
    again = Brain(rows=brain.rows)
    own.open_home(again, again.rows)
    holders, said = tp.OWN_ANSWERS[OWN]
    assert said == as_listed(SAME) and [ref() for ref in holders] == [again]
    tp.OWN_ANSWERS.clear()
    del again.rows[0]
    with pytest.raises(PosedRefused, match="OWN_CHANGED"):
        own.open_home(again, again.rows)
    assert not tp.OWN_ANSWERS


def test_two_brains_of_one_process_never_hear_each_other_s_lines():
    """Reviewer A: also when the first is stopped and opened again."""
    one, other = told([*RULE, REST]), told([*RULE[:4], REST])
    own.tonight(one, SEED)
    with pytest.raises(PosedRefused, match="OWN_TWO_BRAINS"):
        own.tonight(other, SEED)
    assert not [r for r in other.rows if r["kind"] == own.CLOSED_KIND]
    same = told([*RULE, REST])
    assert own.tonight(same, SEED) == [OWN]  # the same answers do no harm
    same._closed = one._closed = True
    assert own.tonight(other, SEED) == [OWN]
    again = Brain(rows=one.rows)
    with pytest.raises(PosedRefused, match="OWN_TWO_BRAINS"):
        own.open_home(again, again.rows)
    assert tp.OWN_ANSWERS[OWN][1] == other.now()


def test_a_closed_brain_leaves_the_others_that_hold_the_same_lines():
    """Reviewer E: the slot remembered the last holder only."""
    one, same, other = told([*RULE, REST]), told([*RULE, REST]), told([*RULE[:4], REST])
    own.tonight(one, SEED)
    own.tonight(same, SEED)
    own.tonight(same, SEED)  # a second night counts it once
    assert [ref() for ref in tp.OWN_ANSWERS[OWN][0]] == [one, same]
    same._closed = True
    with pytest.raises(PosedRefused, match="OWN_TWO_BRAINS"):
        own.tonight(other, SEED)
    assert tp.OWN_ANSWERS[OWN][1] == one.now()
    one._closed = True
    assert own.tonight(other, SEED) == [OWN]
    assert [ref() for ref in tp.OWN_ANSWERS[OWN][0]] == [other]


def test_the_lessons_are_the_lines_answers_and_no_exam_text_is_among_them():
    own.tonight(told([*RULE, REST]), SEED)
    problem, seen = tp.GS_PROBLEMS[OWN], {}
    splits = ("teach", "validation", "future")
    for split in splits:
        seen[split] = set(problem.items(SEED, split))
        for item in seen[split]:
            assert problem.label(SEED, item) == tp.LABELS[as_listed(SAME)[item]]
    assert len(seen["teach"]) == 128 and len(set.union(*seen.values())) == sum(
        map(len, seen.values())
    )


# ---- "as" an old problem ---------------------------------------------------------------
def solved(old=SAME, factory=(), rows=()):
    """A brain that solved `old`, with these rows of corrections."""
    brain = Brain({old: "SOLVED"})
    reader = SimpleNamespace(solved=object())
    brain._g9_actors[old] = SimpleNamespace(reader=reader, factory=dict(factory))
    events = [{"source": json.dumps({"problem_id": old} | r)} for r in rows]
    return brain, lambda ops: (events, None)


def corrected(op, **more):
    return {"op": op, **more}


HERE = "gs.t9.own"


def test_as_an_old_problem_and_one_new_rule(monkeypatch):
    text = "act ape bag bow dry"
    rows = [
        corrected("correct_rule", words=["cue"], new="GOAL"),
        corrected("correct_rule_held", words=["dam"], new="GOAL"),
        corrected("correct_rule", words=["den"], new="GOAL"),
        corrected("correct_rule_undo"),
        corrected("correct", turns=[[text, "probe", None]], new="GREET"),
    ]
    brain, scan = solved(rows=rows)
    monkeypatch.setattr(learner_events, "scan_learner_events", scan)
    said = brain.say(f"as {SAME}", HERE)
    assert f"{SAME} keeps its old answers. Ask {HERE} for the new ones." in said
    assert f"don't come along: {text}." in said
    want = as_listed(SAME) | {i: 1 for i in own.ITEMS if i[4] == 0}  # with its corrected rule
    assert brain.now(HERE) == want
    brain.say("every ace arc = GREET", HERE)
    here = {i for i in own.ITEMS if i[0] == 0 and i[2] == 0}
    assert brain.now(HERE) == want | dict.fromkeys(here, 0) and len(here) == 72


def test_as_a_problem_of_the_owner_s_own(monkeypatch):
    brain, scan = solved(OWN)
    monkeypatch.setattr(learner_events, "scan_learner_events", scan)
    brain.states.clear()
    for text in (*RULE, REST):
        brain.say(text)
    brain.states[OWN] = "SOLVED"
    brain.say(f"as {OWN}", HERE)
    assert brain.now(HERE) == brain.now(OWN) == as_listed(SAME)


FIVE = ("beg", "bet", "big", "bin", "bit")  # of the six words of their place


def left(now, said):
    """The texts that this rule still decides, by its own words in the reason that names it."""
    return sum(said in who[1] for _, who in now.values())


def test_a_corrected_rule_that_came_along_is_counted_by_itself(monkeypatch):
    """Reviewer E: six texts of it are left, against the old rule, and maybe no lesson."""
    row = corrected("correct_rule", words=["act", "ape", "arc"], new="GOAL")
    brain, scan = solved(rows=[row])
    monkeypatch.setattr(learner_events, "scan_learner_events", scan)
    assert "On a coming night" in brain.say(f"as {SAME}", HERE)
    for word in FIVE:
        said = brain.say(f"every act {word} = GREET", HERE)
    assert left(own.answers(brain.rows, HERE), "act ape arc = GOAL") == 6
    assert f'"every act ape arc = GOAL" of {SAME} still decides some texts, but only' in said
    assert own.tonight(brain, SEED) == []


def test_an_old_line_that_came_along_is_counted_by_itself(monkeypatch):
    """The same with a line of the owner's own older problem: it has other lessons here."""
    brain, scan = solved(OWN)
    monkeypatch.setattr(learner_events, "scan_learner_events", scan)
    brain.states.clear()
    narrow = "every act ape arc = GOAL"
    for text in (*RULE, REST, narrow):
        brain.say(text)
    brain.states[OWN] = "SOLVED"
    assert "On a coming night" in brain.say(f"as {OWN}", HERE)
    for word in FIVE:
        said = brain.say(f"every act {word} = GREET", HERE)
    assert left(own.answers(brain.rows, HERE), narrow) == 6
    assert f'"lesson {OWN}: {narrow}" still decides some texts, but only' in said


@pytest.mark.parametrize(
    "factory, words, why",
    (
        ({"composite": {}}, ["cue"], "hears two answers and no words"),
        ({}, ["arc", "beg"], "can't be a line here: OWN_NARROW"),
    ),
)
def test_a_corrected_rule_that_no_line_can_say_is_named(monkeypatch, factory, words, why):
    row = corrected("correct_rule", words=words, new="GOAL")
    brain, scan = solved(factory=factory, rows=[row])
    monkeypatch.setattr(learner_events, "scan_learner_events", scan)
    with pytest.raises(PosedRefused, match=why):
        brain.say(f"as {SAME}", HERE)
    assert not brain.rows


def test_after_a_rule_that_did_not_hold_the_way_out_is_offered():
    brain = Brain({SAME: "SOLVED"}, listed=["gs.t29.p3.0"])
    said = own.offer(brain, SAME, ["ace", "arc"])
    assert f"Say: lesson gs.t28.own: as {SAME} and then your line again" in said
    assert own.offer(brain, SAME, ["arc", "beg"]) == ""  # no line could say it
    assert own.offer(brain, "c1d", ["ace"]) == ""
    brain._night_practice.own = None  # practice takes no problems of the owner's own
    assert own.offer(brain, SAME, ["ace", "arc"]) == ""


# ---- beside the night's list and the hidden steps --------------------------------------
def test_a_place_is_taken_from_its_first_line_on():
    brain = told([RULE[0]])
    ledger = brain.grower.ledger
    assert "t7" not in hs.free_slots(ledger, "gs.t0.p3.0", [])
    assert hs.slot_taken(ledger, ["gs.t7.q3.1"]).startswith("LIST_SLOT: gs.t7.q3.1")
    assert hs.slot_taken(ledger, [OWN, "gs.t8.q3.1"]) is None
    brain.say("undo")
    assert "t7" in hs.free_slots(ledger, "gs.t0.p3.0", [])


def test_off_and_with_a_small_exam_nothing_is_heard():
    assert sh.night_practice([ONE], SEED).own is None
    with pytest.raises(ValueError, match="OWN_EXAM"):
        sh.night_practice([ONE], SEED, own=True, exam="exam.v1")
    assert "takes no problems of your own now" in Brain(seed=None).say(REST)


# ---- a small brain ---------------------------------------------------------------------
@pytest.fixture
def opened(monkeypatch):
    """How a brain with nothing learned is opened, and opened again in a new process."""
    _smaller(monkeypatch)
    small._exams(monkeypatch, {ONE: 9, OWN: 9, "gs.t29.p3.3": 9, "gs.t28.q5.7": 9})
    spare = tp.gs_spare
    monkeypatch.setattr(tp, "gs_spare", lambda seed, slot: spare(seed, slot)[:2])
    monkeypatch.setattr(own, "LESSONS", 0)  # these problems have eight lessons
    held = []

    def open_with(listed=(ONE,), **switches):
        if held:
            _close_for_restart(held.pop())
            tp.OWN_ANSWERS.clear()
        switches = {"own": True, **V2, **switches}
        held.append(_made(sh.night_practice(list(listed), SEED, **switches)))
        return held[0]

    with home.throwaway_home():
        yield open_with
        held[0].close()


def chat(brain, text, pid=OWN):
    return brain.respond(f"lesson {pid}: {text}", human=True)["reply"]


def reports():
    lines = (corrections.folder() / "told.jsonl").read_text(encoding="utf-8").splitlines()
    return [r["came"] for r in map(json.loads, lines) if r["line"] == f"lesson {OWN}"]


def state(brain, pid):
    ledger = brain.grower.ledger
    return ledger.ledger(pid).state if pid in ledger.problem_ids() else None


def fine(brain):
    return brain.state()["night_practice"] == {"fault": None}


def test_lines_in_chat_become_a_problem_that_a_night_learns(opened):
    brain = opened()
    for text in RULE:
        assert "done: I keep it." in chat(brain, text)
    _night(brain)  # it isn't whole, so the night takes the list's
    assert fine(brain) and state(brain, ONE) == "SOLVED" and state(brain, OWN) is None
    assert "On a coming night" in chat(brain, REST)
    brain = opened()  # the lines are on the ledger
    _night(brain)
    assert fine(brain) and state(brain, OWN) == "SOLVED"
    assert "OWN_CLOSED" in chat(brain, "undo")
    actor, now = brain._g9_actors[OWN], as_listed(SAME)
    by_text = {tp.combo_text(tp.GS, i): tp.LABELS[y] for i, y in now.items()}
    lessons = [[t.text for t in ep][-1] for ep in actor.first_round()]
    assert len(lessons) == 8 and all(
        ep[-1].label == by_text[ep[-1].text] for ep in actor.first_round()
    )
    (came,) = reports()
    assert came.startswith("solved. Of the texts")
    counts = [part.rsplit('" ', 1)[1].split(" of ") for part in came.split("; ")]
    assert sum(int(n) for _, n in counts) == 864 - len(lessons) and len(counts) == 7
    before = [actor.read_held([[t, "probe", None]]) for t in list(by_text)[:40]]
    brain = opened()
    assert tp.OWN_ANSWERS[OWN][1] == now
    actor = brain._g9_actors[OWN]
    assert [actor.read_held([[t, "probe", None]]) for t in list(by_text)[:40]] == before
    _night(brain)  # nothing is left to do, and it is told once
    assert fine(brain) and reports() == [came]


def test_a_later_problem_is_learned_beside_it_after_a_restart(opened):
    brain = opened()
    for text in (*RULE, REST):
        chat(brain, text)
    _night(brain)
    assert fine(brain) and state(brain, OWN) == "SOLVED" and state(brain, ONE) is None
    brain = opened()
    _night(brain)
    assert fine(brain) and state(brain, ONE) == "SOLVED"
    said = brain.respond(f"correct {OWN}: every act arc = GOAL", human=True)["reply"]
    assert "OWN" not in said and "error" not in said  # it is corrected like any solved one


@pytest.mark.parametrize("why", ["this home is marked", "COMBINED_BEGUN"])
def test_a_night_that_is_refused_closes_no_problem(opened, monkeypatch, why):
    """No night would begin it there, and no line of it could be taken back (reviewers E, F)."""
    brain = opened()
    for text in (*RULE, REST):
        chat(brain, text)
    if why == "COMBINED_BEGUN":
        monkeypatch.setattr(cs, "begun", lambda ledger: ["gs.t1.p0.1"])
    else:
        sh.mark_memory(brain.grower.ledger)
    _night(brain)
    assert why in brain.state()["night_practice"]["fault"]
    assert own.CLOSED_KIND not in [r["kind"] for r in brain.grower.ledger.events()]
    assert "OWN_CLOSED" not in chat(brain, "undo")


def test_only_a_person_in_a_throwaway_home_is_heard(opened, monkeypatch):
    brain = opened()
    brain.respond(f"lesson {OWN}: {REST}", human=False)  # a page, a transcript, a model
    assert own.named(brain.grower.ledger.events()) == []
    monkeypatch.setattr(brain, "corrections_off", lambda: True)
    assert "CORRECT_LIVE" in chat(brain, REST)
    assert own.named(brain.grower.ledger.events()) == []
    assert not list(corrections.folder().glob("*.json"))


def test_a_line_by_the_command_waits_for_the_brain(opened):
    brain = opened()
    path = corrections.say(f"lesson {OWN}: {REST}")
    assert "I keep it" in corrections.step(brain)[path.name]
    assert own.named(brain.grower.ledger.events()) == [OWN]
    held = {"line": f"lesson {OWN}: {REST}", "at": "x", "teacher": "y"}
    row = next(r for r in brain.grower.ledger.events() if r["kind"] == own.LINE_KIND)
    assert own.ran([row], {**held, "at": row["time"], "teacher": row["teacher"]})
    assert not own.ran([row], held)


def test_the_picker_takes_it_with_all_its_lessons(opened):
    brain = opened(picker=cp.Picker())
    for text in (*RULE, REST):
        chat(brain, text)
    _night(brain)
    assert fine(brain) and state(brain, OWN) == "SOLVED"
    rows = [r for r in brain.grower.ledger.events() if r.get("kind") == cp.LESSON_KIND]
    assert [(r["problem_id"], len(r["items"])) for r in rows] == [(OWN, 8)]


def test_hidden_steps_are_looked_for_in_it_too(opened, monkeypatch):
    P, Q = ("p", 0, 3), ("q", 2, 7)
    monkeypatch.setattr(hs, "find", lambda lessons: [(P, Q)])
    monkeypatch.setattr(hs, "COST", 0)
    brain = opened(combine=True, hidden=True)
    for text in (*RULE, REST):
        chat(brain, text)
    _night(brain)
    assert fine(brain) and state(brain, "gs.t29.p3.3") == "SOLVED" and state(brain, OWN) is None
    rows = [r for r in brain.grower.ledger.events() if r.get("kind") == cs.FOUND_KIND]
    assert [(r["problem_id"], r["steps"]) for r in rows] == [(OWN, ["gs.t29.p3.3", "gs.t28.q5.7"])]


def test_the_ending_is_told_when_it_could_not_be_learned(monkeypatch, tmp_path):
    monkeypatch.setattr(corrections, "folder", lambda: tmp_path)
    brain = told([*RULE, REST])
    own.tonight(brain, SEED)
    own.tell(brain)
    assert not (tmp_path / "told.jsonl").exists()  # it was not posed yet
    brain.states[OWN] = "UNSOLVED"
    own.tell(brain)
    own.tell(brain)
    (line,) = (tmp_path / "told.jsonl").read_text().splitlines()
    assert "I could not learn it" in json.loads(line)["came"]
    with pytest.raises(
        PosedRefused, match="OWN_ENDED: I could not learn .* another place: gs.t0.own"
    ):
        brain.say("every ace = GREET")


def test_the_ending_waits_for_a_reader_that_was_not_restored(monkeypatch, tmp_path):
    """Reviewer E: it was solved and not told yet, then a restart refused its reader."""
    monkeypatch.setattr(corrections, "folder", lambda: tmp_path)
    brain = told([*RULE, REST])
    own.tonight(brain, SEED)
    brain.states[OWN] = "SOLVED"
    own.tell(brain)
    assert not (tmp_path / "told.jsonl").exists()
    now = {tp.combo_text(tp.GS, i): tp.LABELS[y] for i, y in brain.now().items()}
    reader = {"factory": {}, "saved_episodes": list}
    reader["read_held"] = lambda turns, parts: now[turns[0][0]]
    brain._g9_actors[OWN] = SimpleNamespace(**reader)  # it was learned again
    own.tell(brain)
    (line,) = (tmp_path / "told.jsonl").read_text().splitlines()
    assert f'"lesson {OWN}: {REST}" 432 of 432' in json.loads(line)["came"]
