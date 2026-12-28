"""The guard across problems (row P5b; evidence/overlap-guard-PLAN-1228.md): several solved problems
that share sentences with a new one are read before and after it is taught.

The brain here is real but small: two word groups per split, one epoch per attempt and exams passed
by script, so these tests check the guard, not learning. Exposed seed 9900, throwaway homes only."""

import copy
import json
import os

import pytest
from test_g3_shared_home import SEED, _exams, _small

from snn_data_lake.instruments import growth_confirm as gc
from snn_data_lake.instruments import problem_overlap as og
from snn_data_lake.instruments import shared_home as sh
from snn_data_lake.readout import posed_problem as pp
from snn_data_lake.substrate import home

OLD, NEW = og.FIXTURES["five"]["old"], og.FIXTURES["five"]["new"]


@pytest.fixture(scope="class")
def held():
    """(a brain with three solved problems and then a fourth, how the three read before it). One
    brain for the class: every admission reads all solved problems, so making it takes a minute.
    A test puts back what it changes."""
    with pytest.MonkeyPatch.context() as m, home.throwaway_home():
        _small(m)
        _exams(m, dict.fromkeys((*OLD, NEW), 9))
        brain = gc.make(SEED)
        try:
            sh.mark(brain.grower.ledger)
            for pid in OLD:
                assert sh.teach(brain, pid, SEED).state == "SOLVED"
            first = og.read(brain, OLD, SEED)
            assert sh.teach(brain, NEW, SEED).state == "SOLVED"
            yield brain, first
        finally:
            brain.close()


def _changes(brain, first):
    now = og.read(brain, OLD, SEED)
    return {p: og.compare(first[p], now[p], og.sentences(p, SEED)) for p in OLD}


@pytest.mark.xdist_group("problem_overlap_brain")
class TestOnABrain:
    def test_a_new_problem_leaves_three_solved_ones_as_they_were(self, held):
        assert not any(any(c.values()) for c in _changes(*held).values())

    def test_a_unit_let_through_to_a_solved_reader_is_seen(self, held):
        brain, first = held
        # the first problem's units fire on the others' sentences: only private lists keep them out
        reach = {p: og.breadth(brain, p, OLD[0], SEED) for p in OLD[1:]}
        assert all(r[0] == 9 and r[1] and r[3] for r in reach.values()), reach
        population = brain._g9_actors[NEW].population
        scopes = dict(population.scopes)
        og.leak(brain, OLD[1:], OLD[0], SEED)
        leaked = _changes(brain, first)
        population.scopes = scopes
        assert not any(leaked[OLD[0]].values())
        for p in OLD[1:]:
            assert 0 < leaked[p]["lines"] <= reach[p][3] and not leaked[p]["weights"]

    def test_a_solved_reader_taught_the_new_answers_is_seen(self, held):
        brain, first = held
        actor = brain._g9_actors[OLD[0]]
        before, solved = actor.snapshot(), actor.reader.solved
        og.retaught(brain, OLD, NEW, SEED)
        taught = _changes(brain, first)
        actor.rollback(before)
        actor.reader.solved = solved
        assert taught[OLD[0]]["weights"] and taught[OLD[0]]["answers"]
        assert not any(any(taught[p].values()) for p in OLD[1:])
        assert not any(any(c.values()) for c in _changes(brain, first).values())

    def test_an_engine_whose_private_lists_fail_is_seen(self, held, monkeypatch):
        monkeypatch.setattr(pp, "scoped_feed", lambda rows, scopes, pid: rows)
        assert all(c["lines"] for c in _changes(*held).values())

    def test_a_reading_that_teaches_is_refused(self, held, monkeypatch):
        brain, _ = held
        real, neuron = pp.PosedActor.read_held, brain._g9_actors[OLD[0]].reader.learner.neurons[0]
        was = list(neuron.w)

        def teaching(self, turns, **kw):
            out = real(self, turns, **kw)
            self.reader.learner.neurons[0].w[0] += 1e-9
            return out

        monkeypatch.setattr(pp.PosedActor, "read_held", teaching)
        with pytest.raises(ValueError, match="READ_TAUGHT"):
            og.read(brain, OLD[:1], SEED)
        brain._g9_actors[OLD[0]].reader.learner.neurons[0].w[:] = was


@pytest.mark.parametrize("fixture", og.FIXTURES)
@pytest.mark.parametrize("seed", [9900, 9907])
def test_every_solved_problem_shares_taught_sentences_that_now_want_another_answer(fixture, seed):
    f = og.FIXTURES[fixture]
    for pid in f["old"]:
        both, other = og.overlap(pid, f["new"], seed)
        assert other >= 12 and both > other


# ---- the verdict, on written rows ----------------------------------------------------------------


def _rows():
    """A whole run on `five` in which nothing changed and both plants took an answer."""
    first = {
        pid: {
            "answers": og.sentences(pid, SEED),
            "lines": dict.fromkeys(og.sentences(pid, SEED), "0"),
            "weights": "w",
        }
        for pid in OLD
    }
    rows = {name: {"code": "c", "read": copy.deepcopy(first)} for name in og.PHASES}
    rows["old"]["overlap"] = {pid: [64, 32] for pid in OLD}
    rows["new"]["taught"] = {NEW: {"solved": True}}
    for name in og.PLANTS:
        _lose_one(rows, name)
    return rows


def _lose_one(rows, name, pid=OLD[0]):
    answers = rows[name]["read"][pid]["answers"]
    text = next(iter(answers))
    answers[text] = "GOAL" if answers[text] == "GREET" else "GREET"


def test_an_unchanged_run_is_held():
    assert og.verdict(_rows(), SEED)[0].startswith("HELD: 3 solved problems")


@pytest.mark.parametrize("name", ["new", "restart"])
@pytest.mark.parametrize("part", ["answers", "lines", "weights"])
def test_any_change_is_a_disturbance_whatever_else_is_missing(name, part):
    rows = _rows()
    read = rows[name]["read"][OLD[2]]
    if part == "answers":
        _lose_one(rows, name, OLD[2])
    elif part == "lines":
        read["lines"][next(iter(read["lines"]))] = "1"
    else:
        read["weights"] = "v"
    rows["new"]["taught"][NEW]["solved"] = False
    del rows["leak"]
    word = og.verdict(rows, SEED)[0]
    assert word.startswith("DISTURBED") and OLD[2] in word and OLD[0] not in word


def _drop(name):
    return lambda rows: rows.pop(name)


def _one_old(rows):
    for row in rows.values():
        row["read"] = {OLD[0]: row["read"][OLD[0]]}


@pytest.mark.parametrize(
    "change, why",
    [
        (_drop("old"), "no solved problem"),
        (_drop("restart"), "not run: restart"),
        (_drop("retaught"), "not run: retaught"),
        (_one_old, "1 old problems solved"),
        (lambda r: r["old"]["overlap"].update({OLD[1]: [64, 0]}), "shares no sentence"),
        (lambda r: r["new"]["taught"][NEW].update(solved=False), "not learned"),
        (lambda r: r["leak"].update(read=r["restart"]["read"]), "took no right answer: leak"),
        (lambda r: r["new"].update(code="other"), "different code"),
    ],
)
def test_a_run_that_shows_nothing_is_not_read(change, why):
    rows = _rows()
    change(rows)
    word = og.verdict(rows, SEED)[0]
    assert word.startswith("NOT READ") and why in word


def test_the_new_problem_gets_the_engines_own_lessons(monkeypatch):
    from types import SimpleNamespace

    cores = {}

    def teach(brain, pid, seed, core, **setting):
        cores[pid] = core
        return SimpleNamespace(state="SOLVED", attempts=1, spend_units=99)

    monkeypatch.setattr(sh, "teach", teach)
    monkeypatch.setattr(sh, "outcome", lambda brain, pid: {"result": "passed", "restarts": []})
    for pid in (*OLD, NEW):
        assert og.teach(None, pid, SEED, "five")["solved"]
    assert cores == {**dict.fromkeys(OLD, "many_brains.v2"), NEW: None}


# ---- running -------------------------------------------------------------------------------------


def test_a_seed_nobody_claimed_is_refused_before_anything_is_made(tmp_path):
    with pytest.raises(ValueError, match="SEED"):
        og.run(9100, "five", str(tmp_path / "out"))
    assert not os.path.exists(tmp_path / "out")


def test_each_phase_starts_from_the_right_home_and_a_written_one_is_not_repeated(
    tmp_path, monkeypatch
):
    path, seen = tmp_path / "five-9900.jsonl", []

    def fake(cmd, check, env):
        name, own = cmd[-1], env["NORD_HOME"]
        mark = os.path.join(own, "mark")
        before = open(mark).read() if os.path.exists(mark) else ""
        seen.append((name, before))
        if name == "new" and len(seen) == 2:  # stopped half way
            with open(mark, "a") as f:
                f.write("half-")
            raise KeyboardInterrupt
        with open(mark, "a") as f:
            f.write(name + "-")
        with open(path, "a") as f:
            f.write(json.dumps({"phase": name}) + "\n")

    monkeypatch.setattr(og.subprocess, "run", fake)
    monkeypatch.setattr(og, "__spec__", type("S", (), {"name": "x"}))
    with pytest.raises(KeyboardInterrupt):
        og.run(9900, "five", str(tmp_path))
    og.run(9900, "five", str(tmp_path))
    done = "old-half-new-"
    assert seen == [
        ("old", ""),
        ("new", "old-"),
        ("new", "old-half-"),  # the five-word lessons go on
        ("restart", done),
        ("leak", done + "restart-"),
        ("retaught", done + "restart-"),  # not from the leak's home
    ]


def test_a_stopped_four_word_phase_starts_again_from_the_home_before_it(tmp_path):
    homes = str(tmp_path)
    for name in ("old", "new"):
        os.makedirs(os.path.join(homes, name))
    open(os.path.join(homes, "new", "half"), "w").close()
    assert os.listdir(og._prepare(homes, "new", "five")) == ["half"]
    assert os.listdir(og._prepare(homes, "new", "four")) == []


def test_a_line_cut_by_a_stop_is_left_out(tmp_path):
    path = tmp_path / "x.jsonl"
    path.write_text('{"phase": "old"}\n\n{"phase": "new", "re')
    assert list(og.load(str(path))) == ["old"]
