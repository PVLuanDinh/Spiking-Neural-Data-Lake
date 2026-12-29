"""When a group that hears looked-up facts counts as learned. Its lessons state both facts, its mark
asks whether the question's line and the page reader are the signed ones, and none of its checks
ever asks the web.

Text: web-group-ready-DESIGN-1228.md (for reviewers A and B). Off by default.
"""

import hashlib
import inspect
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest
from test_g10_alpha_route import PARTS, Q
from test_r2_replay_hydration import _private_brain
from test_two_answers import RULES, texts
from test_web_think import BORN, HEIGHT, RULE, SENTENCE, WEB, bind, fact, folder, teach_stated

from snn_data_lake.growth.growth_loop import held_items
from snn_data_lake.readout.posed_problem import PosedRefused
from snn_data_lake.readout.taught_problems import EXAM_PROBLEMS, LABELS, Problem, Turn
from snn_data_lake.sensorimotor import web_fetch, web_inbox, web_lookup, web_records, web_think
from snn_data_lake.sensorimotor.web_records import Known, save_guess, withdraw
from snn_data_lake.sensorimotor.web_think import look_again, work_out
from snn_data_lake.substrate import home
from snn_data_lake.substrate.binlog import unpack_episode

GROUP = "web.first-yes-second-no"
SAYS = ["no", "yes"]


def lesson(text, pair):
    return text, *(SAYS[a] for a in pair), LABELS[RULES[RULE](*pair)]


EXAM_PROBLEMS[GROUP] = Problem(GROUP, "stated", lessons=[lesson(*row) for row in texts()[0]])


def tell(brain, text="jar pen cup", said=("yes", "no"), label=LABELS[1], problem=GROUP, **more):
    actor = brain._g9_actors[problem]
    return brain.learn_part_d_episode(
        problem,
        [Turn(text, "probe", label)],
        neuron_mask=[True] * len(actor.reader.learner.neurons),
        return_mask=[True] * len(actor.port.rows),
        return_neutered=False,
        **({} if said is None else {"part_said": said}),
        **more,
    )


def mark(brain):
    return brain._g9_apply_source({"op": "solved", "problem_id": GROUP})


def think(brain):
    names = ["K2", "Ada"]
    return work_out(brain, GROUP, SENTENCE.format(*names), names)


def lake(brain):
    return Path(brain._g9_store._bin.path).read_bytes()


def checks(brain):
    """What the three checks of a solved group read."""
    problem = EXAM_PROBLEMS[GROUP]
    seed = brain._g9_actors[GROUP].factory["seed"]
    record = brain.held_output_record(GROUP)
    return brain._g9_composite_probe(GROUP, {}), record, held_items(brain, problem, seed)


@pytest.fixture(scope="module")
def learned():
    """A brain whose web group was taught at its own door. Its two parts have no recipe, no mark."""
    with _private_brain() as (brain, _):
        bind(brain, problem=GROUP)
        teach_stated(brain, GROUP)
        yield brain


@pytest.fixture
def mind(learned, tmp_path, monkeypatch):
    """That brain, marked for one test, with the lookup on. Web rows go to the test's own lake."""
    reader = learned._g9_actors[GROUP].reader
    monkeypatch.setattr(reader, "solved", reader.line_stamp())
    monkeypatch.setenv("NORD_HOME", str(tmp_path))
    (folder() / "ON").touch()
    (folder() / "titles.txt").write_bytes(b"Ada\nK2\n")
    return learned


# ---- taught by stated facts, marked, asked, and the same after a restart ----

LIFE = r"""
import json, sys
sys.path.insert(0, sys.argv[1])
import test_web_group as t
from test_two_answers import ask
from snn_data_lake.engine.brain import make_brain
if sys.argv[2] == "learn":
    b = make_brain(seed=0, persist=True)
    t.bind(b, problem=t.GROUP)
    t.teach_stated(b, t.GROUP)
    t.mark(b)
else:
    b = make_brain(seed=0, persist=True)
assert b._r2_fault is None, b._r2_fault
actor = b._g9_actors[t.GROUP]
said = [ask(actor, *row) for row in t.texts()[1]]
probe, record, items = t.checks(b)
(t.folder() / "ON").touch()
if sys.argv[2] == "learn":
    t.fact("K2", t.HEIGHT, "yes"), t.fact("Ada", t.BORN, "no")
answer = t.think(b)
print("SAW " + json.dumps({
    "said": said, "digest": actor.held_digest(), "solved": actor.reader.solved is not None,
    "mark": actor.factory["composite_solved"], "probe": probe, "record": record["digest"],
    "items": items, "answer": answer["answer"],
    "parts_solved": [b._g9_actors[p].reader.solved is not None for p in t.PARTS],
    "lesson": [t.saved_lessons()[0][k] for k in ("part_said", "part_solved")]}))
b.close()
"""


def saved_lessons():
    rows = (r[1:] for r in home._log().replay() if r[:1] == home._T_EPISODE)
    events = [e for e in map(unpack_episode, rows) if e["kind"] == "posed_problem"]
    return [v for v in (json.loads(e["source"]) for e in events) if v["op"] == "teach"]


@pytest.mark.pool  # D-176: spawns a brain child python (>= 1.5 GB); never beside xdist
def test_a_web_group_is_taught_marked_and_asked_and_a_restart_changes_nothing(tmp_path):
    saw = []
    for step in ("learn", "again"):
        env = {**os.environ, "NORD_HOME": str(tmp_path), "PYTHONUTF8": "1"}
        args = [sys.executable, "-c", LIFE, str(Path(__file__).parent), step]
        child = subprocess.run(args, env=env, capture_output=True, text=True, timeout=300)
        assert child.returncode == 0, child.stderr[-3000:]
        (line,) = [x for x in child.stdout.splitlines() if x.startswith("SAW ")]
        saw.append(json.loads(line[4:]))
    first, second = saw
    assert first == second
    right = [LABELS[RULES[RULE](*pair)] for _, pair in texts()[1]]
    assert sum(a != b for a, b in zip(first["said"], right, strict=True)) <= 1
    assert first["solved"] and first["parts_solved"] == [False, False] and first["answer"] == "yes"
    assert first["mark"]["parts"] == {
        part: {"ready": "web-line", "line": line, "reader": web_records.READER}
        for part, line in zip(PARTS, WEB["lines"], strict=True)
    }
    listed = json.dumps([list(row) for row in EXAM_PROBLEMS[GROUP].items(0, "teach")])
    assert first["mark"]["lessons"] == hashlib.sha256(listed.encode()).hexdigest()
    assert first["lesson"] == [[SAYS[a] for a in texts()[0][0][1]], [True, True]]


# ---- what is refused, by name and with nothing written ----


@pytest.mark.parametrize(
    "how",
    [
        {"said": None},
        {"said": ["yes"]},
        {"said": ["yes", "perhaps"]},
        {"said": ["yes", LABELS[0]]},
        {"part_turns": [[Turn("jar", "probe", None)]] * 2},
        {"said": None, "part_turns": [[Turn("jar", "probe", None)]] * 2},
        {"said": None, "part_events": ["a", "b"]},
    ],
)
def test_a_web_group_takes_only_lessons_that_state_both_facts(learned, how):
    before = lake(learned)
    with pytest.raises(PosedRefused, match="WEB_LESSON"):
        tell(learned, **how)
    assert lake(learned) == before and learned._r2_fault is None


def test_a_group_of_recipes_is_never_told_its_parts_answers(learned):
    bind(learned, web=None, parts=False, first=80)
    before = lake(learned)
    with pytest.raises(PosedRefused, match="WEB_LESSON"):
        tell(learned, problem=Q)
    assert lake(learned) == before


@pytest.mark.parametrize(
    "name, text, held",
    [
        ("Ben Nevis", "first yes, second no? ben nevis is high", True),
        ("Elbrus", "Elbrus's top", True),
        ("Ur", "is it during the day", False),
        ("Eton", "is it older than Eton?", True),
        ("Mont Blanc", "is Mont  Blanc high", True),
        ("Mont Ventoux", "is Mont-Ventoux high", True),
        ("Zürich", "is Zu\u0308rich high", True),  # the same letter written as u and two dots
        ("\u0130zmir", "is izmir high", True),  # folded, the dotted capital leaves a loose dot
    ],
)
def test_a_lesson_that_names_something_with_a_web_row_is_refused(learned, name, text, held):
    tell(learned, text)  # nothing was looked up under that name yet, or the words don't hold it
    save_guess(name, HEIGHT, "don't know", learned._g9_store._bin.path)
    before = lake(learned)
    if held:
        with pytest.raises(PosedRefused, match=f"WEB_FACT_IN_LESSON: .*{name}"):
            tell(learned, text)
        assert lake(learned) == before
    else:
        tell(learned, text)


def test_the_mark_waits_until_both_questions_are_ready(learned, monkeypatch):
    before = lake(learned)
    with monkeypatch.context() as m, pytest.raises(PosedRefused, match="COMPOSITE_PARTS_UNSOLVED"):
        m.setattr(web_records, "READER", "0" * 64)
        mark(learned)
    with monkeypatch.context() as m, pytest.raises(PosedRefused, match="COMPOSITE_PARTS_UNSOLVED"):
        m.delitem(web_records.LINES, BORN)
        mark(learned)
    assert lake(learned) == before and learned._g9_actors[GROUP].reader.solved is None


def test_a_group_whose_problem_does_not_state_its_facts_is_not_marked(learned, monkeypatch):
    plain = Problem(GROUP, "ii", labelling=lambda *item: 0)
    monkeypatch.setitem(EXAM_PROBLEMS, GROUP, plain)
    with pytest.raises(PosedRefused, match="WEB_FACTS_UNSTATED"):
        mark(learned)


def test_a_group_whose_lessons_never_state_one_of_the_four_pairs_is_not_marked(
    learned, monkeypatch
):
    before = lake(learned)
    rows = [lesson(*row) for row in texts()[0] if row[1] != (1, 0)]
    monkeypatch.setitem(EXAM_PROBLEMS, GROUP, Problem(GROUP, "stated", lessons=rows))
    with pytest.raises(PosedRefused, match="WEB_PAIRS_UNSTATED: .*yes, no"):
        mark(learned)
    assert lake(learned) == before and learned._g9_actors[GROUP].reader.solved is None


@pytest.mark.parametrize("change", ["a word", "a label", "the order", "one lesson less"])
def test_every_check_of_a_marked_group_refuses_another_list_of_lessons(mind, monkeypatch, change):
    actor, rows = mind._g9_actors[GROUP], [lesson(*row) for row in texts()[0]]
    monkeypatch.setattr(actor.reader, "solved", None)
    marked = mind._g9_composite_solved({"op": "solved", "problem_id": GROUP})["composite_solved"]
    monkeypatch.setitem(actor.factory, "composite_solved", marked)
    monkeypatch.setattr(actor.reader, "solved", actor.reader.line_stamp())
    before = checks(mind)
    text, *said, label = rows[0]
    other = {
        "a word": [(f"{text} too", *said, label), *rows[1:]],
        "a label": [(text, *said, LABELS[LABELS.index(label) ^ 1]), *rows[1:]],
        "the order": rows[::-1],
        "one lesson less": rows[1:],
    }[change]
    with monkeypatch.context() as m:
        m.setitem(EXAM_PROBLEMS, GROUP, Problem(GROUP, "stated", lessons=other))
        for check in (
            lambda: mind._g9_composite_probe(GROUP, {}),
            lambda: mind.held_output_record(GROUP),
            lambda: held_items(mind, EXAM_PROBLEMS[GROUP], actor.factory["seed"]),
        ):
            with pytest.raises(PosedRefused, match=f"WEB_LESSONS_CHANGED: {GROUP}"):
                check()
    assert checks(mind) == before


def test_a_mark_that_does_not_name_its_lessons_is_refused(mind, monkeypatch):
    """Without the field a changed list would pass unseen (reviewer E)."""
    actor = mind._g9_actors[GROUP]
    monkeypatch.setattr(actor.reader, "solved", None)
    marked = mind._g9_composite_solved({"op": "solved", "problem_id": GROUP})["composite_solved"]
    del marked["lessons"]
    monkeypatch.setitem(actor.factory, "composite_solved", marked)
    with pytest.raises(PosedRefused, match=f"WEB_LESSONS_CHANGED: {GROUP}"):
        mind._g9_composite_probe(GROUP, {})


def test_the_living_brain_teaches_it_only_while_its_questions_are_ready(learned, monkeypatch):
    monkeypatch.setattr(learned, "_g9_on_live_home", lambda: True)
    monkeypatch.setattr(web_records, "READER", "0" * 64)
    with pytest.raises(PosedRefused, match="PART_UNSOLVED"):
        tell(learned)


# ---- the reader that A, B, C and D signed ----


def test_the_page_reader_is_the_signed_one_whatever_the_line_ends():
    assert web_records.READER.startswith("14bdc3f68cdb")
    assert web_records.reader() == web_records.READER
    assert web_records.ready(HEIGHT) and not web_records.ready("older than 100")
    assert Path(web_lookup.__file__).name == "web_lookup.py"


def test_with_another_page_reader_a_question_waits_until_that_one_is_signed(mind, monkeypatch):
    fact("K2", HEIGHT, "yes"), fact("Ada", BORN, "no")
    with monkeypatch.context() as m:
        m.setattr(web_records, "READER", "0" * 64)
        assert think(mind) is None and think(mind) is None
        (waits,) = Known().open()
        assert waits["answer"] is None
        assert {Known().now[q]["why"] for q in (("K2", HEIGHT), ("Ada", BORN))} == {
            web_records.UNREADY
        }
        web_records.owner_says("K2", HEIGHT, "yes", "I know it")
        web_records.owner_says("Ada", BORN, "no", "I know it")
        assert think(mind)["answer"] == "yes"  # the owner's own word needs no page reader
        web_records.owner_says("Ada", BORN, "look it up", "after all")
        assert think(mind) is None
    (again,) = look_again(mind)
    assert again["answer"] == "yes" and Known().open() == []


# ---- the checks never ask the web ----


def test_the_checks_say_the_same_without_a_web_row_with_a_contrary_one_and_with_no_network(
    mind, monkeypatch
):
    before = checks(mind)
    assert len(before[0]) == len(before[2]) == len(texts()[0]) and all(before[2])
    k2 = fact("K2", HEIGHT, "no")
    fact("Ada", BORN, "yes")
    withdraw(k2, "wrong page")

    def asked(*a, **k):
        raise AssertionError("a check asked a part, the web or a record")

    for part in PARTS:
        monkeypatch.setattr(mind._g9_actors[part], "read_held", asked)
    monkeypatch.setattr("socket.socket.connect", asked)
    monkeypatch.setattr(web_records, "_stored", asked)
    monkeypatch.setattr(web_records, "READER", "0" * 64)
    assert checks(mind) == before


def test_what_handles_pages_and_facts_never_teaches():
    for module in (web_inbox, web_fetch, web_lookup, web_think, web_records):
        source = inspect.getsource(module)
        assert not [w for w in ("learn_part_d", '"teach"', "part_said", "_g9_apply") if w in source]


def test_a_problem_that_states_its_facts_gives_them_in_its_lessons_order():
    problem = EXAM_PROBLEMS[GROUP]
    (first_round,) = problem.teach_epochs(3, 1)
    told = problem.items_in_order(3, "teach", 1)
    assert [e[0].text for e in first_round] == [text for text, *_ in told]
    assert [e[0].label for e in first_round] == [label for *_, label in told]
    assert sorted(told) == sorted(problem.items(3, "teach")) and problem.n_teach_codes() == 16
