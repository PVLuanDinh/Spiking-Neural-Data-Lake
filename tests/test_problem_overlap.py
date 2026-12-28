"""The guard across problems (row P5b; evidence/overlap-guard-PLAN-1228.md): several solved problems
that share sentences with a new one are read before and after it is taught.

The brain here is real but small: two word groups per split, one epoch per attempt and exams passed
by script, so these tests check the guard, not learning. Exposed seed 9900, throwaway homes only."""

import copy
import errno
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
            first = og.read(brain, OLD, NEW, SEED)
            assert sh.teach(brain, NEW, SEED).state == "SOLVED"
            yield brain, first
        finally:
            brain.close()


def _changes(brain, first):
    now = og.read(brain, OLD, NEW, SEED)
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
            assert leaked[p]["lines"] and not leaked[p]["reader"]

    def test_a_solved_reader_taught_the_new_answers_is_seen(self, held):
        brain, first = held
        actor = brain._g9_actors[OLD[0]]
        before, solved = actor.snapshot(), actor.reader.solved
        og.retaught(brain, OLD, NEW, SEED)
        taught = _changes(brain, first)
        actor.rollback(before)
        actor.reader.solved = solved
        assert taught[OLD[0]]["reader"] and taught[OLD[0]]["answers"]
        assert not any(any(taught[p].values()) for p in OLD[1:])
        assert not any(any(c.values()) for c in _changes(brain, first).values())

    def test_one_weight_moved_by_a_hair_is_seen_though_no_answer_changes(self, held):
        brain, first = held
        w = brain._g9_actors[OLD[1]].reader.learner.neurons[0].w
        was, w[0] = w[0], w[0] + 2.0**-40
        moved = _changes(brain, first)
        w[0] = was
        rows = brain._g9_actors[OLD[2]].port.weights
        row = rows[0]
        rows[0] = json.loads(json.dumps(row).replace("0.2", "0.21", 1))
        assert rows[0] != row
        port = _changes(brain, first)
        rows[0] = row
        assert all(
            port[p]["reader"] for p in OLD
        )  # one table of return weights for the whole brain
        assert moved[OLD[1]] == {"lost": 0, "answers": 0, "lines": 0, "reader": True}
        assert not any(any(moved[p].values()) for p in (OLD[0], OLD[2]))

    def test_the_new_problems_own_sentences_are_read_too(self, held):
        _, first = held
        own = og.sentences(OLD[0], SEED).keys()
        assert og.sentences(NEW, SEED).keys() - own
        assert first[OLD[0]]["answers"].keys() == own | og.sentences(NEW, SEED).keys()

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
            og.read(brain, OLD[:1], NEW, SEED)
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
    """A whole run on `five` in which nothing changed and both plants were seen."""
    first = {
        pid: {
            "answers": og.sentences(pid, SEED),
            "lines": dict.fromkeys(og.sentences(pid, SEED), "0"),
            "reader": "w",
            "port": ["p"],
        }
        for pid in OLD
    }
    rows = {name: {"code": "c", "failed": 0, "read": copy.deepcopy(first)} for name in og.PHASES}
    rows["old"]["overlap"] = {pid: [64, 32] for pid in OLD}
    rows["new"]["taught"] = {NEW: {"solved": True, "units": 99, "result": "passed"}}
    rows["new"]["breadth"] = {pid: [99, 99, 352, 352] for pid in OLD}
    rows["old"]["taught"] = {pid: {"solved": True, "units": 99, "result": "passed"} for pid in OLD}
    for x in rows["leak"]["read"].values():
        x["lines"] = dict.fromkeys(x["lines"], "leaked")
    _lose_one(rows, "retaught")
    return rows


def _lose_one(rows, name, pid=OLD[0]):
    answers = rows[name]["read"][pid]["answers"]
    text = next(iter(answers))
    answers[text] = "GOAL" if answers[text] == "GREET" else "GREET"


def test_an_unchanged_run_is_held():
    word = og.verdict(_rows(), SEED)[0]
    assert word.startswith("HELD: 3 solved problems") and f"0 of {OLD[0]}, 0 of {OLD[1]}" in word


def test_a_new_problem_that_spent_its_whole_budget_is_read_and_named():
    rows = _rows()
    spent = {"solved": False, "units": 135, "result": "not solved within 135 units"}
    rows["new"]["taught"][NEW] = spent
    word = og.verdict(rows, SEED)[0]
    assert word.startswith("HELD") and "NOT learned" in word
    rows["new"]["breadth"] = {pid: [135, 0, 352, 0] for pid in OLD}  # no new unit fires on them
    assert og.verdict(rows, SEED)[0].startswith("NOT READ")


@pytest.mark.parametrize(
    "end",
    [
        *(sh.CRASHED_TWICE, sh.REFUSED, sh.BRAIN_LOST, sh.NO_PROGRESS),
        *(sh.FLOOR_UNDONE, sh.FLOOR_STOPPED, "not ended", "lesson limit reached"),
        "not solved, 9 of its units lost to stops",
        "not solved within 126 units",
    ],
)
def test_no_other_end_counts_as_a_spent_budget(end):
    rows = _rows()
    rows["new"]["taught"][NEW] = {"solved": False, "units": 135, "result": end}
    assert "neither learned nor taught to the end" in og.verdict(rows, SEED)[0]


def test_a_change_is_told_beside_a_fault_of_the_training_core():
    rows = _rows()
    _lose_one(rows, "new")
    rows["new"]["taught"][NEW]["result"] = sh.CORE_VOID
    word = og.verdict(rows, SEED)[0]
    assert word.startswith("DISTURBED") and "VOID" in word


@pytest.mark.parametrize("name", ["new", "restart"])
@pytest.mark.parametrize("part", ["answers", "lines", "reader", "port"])
def test_any_change_is_a_disturbance_whatever_else_is_missing(name, part):
    rows = _rows()
    read = rows[name]["read"][OLD[2]]
    if part == "answers":
        _lose_one(rows, name, OLD[2])
    elif part == "lines":
        read["lines"][next(iter(read["lines"]))] = "1"
    else:
        read[part] = ["v"]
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
        (lambda r: r["new"]["taught"][NEW].update(result=sh.CORE_VOID), f"training core on {NEW}"),
        (lambda r: r["old"]["taught"][OLD[2]].update(result=sh.CORE_VOID), f"core on {OLD[2]}"),
        (
            lambda r: r["leak"]["read"].update({OLD[1]: r["old"]["read"][OLD[1]]}),
            "`leak` moved no line pattern of a solved",
        ),
        (lambda r: r["retaught"].update(read=r["restart"]["read"]), "`retaught` took no right"),
        (lambda r: r["new"].update(code="other"), "different code"),
    ],
)
def test_a_run_that_shows_nothing_is_not_read(change, why):
    rows = _rows()
    change(rows)
    word = og.verdict(rows, SEED)[0]
    assert word.startswith("NOT READ") and why in word


@pytest.mark.parametrize("name", ["new", "restart"])
def test_a_brain_that_fails_twice_after_the_new_problem_is_a_disturbance(name):
    rows = _rows()
    rows[name] = {"code": "c", "failed": 2, "why": "RuntimeError('will not open')"}
    word = og.verdict(rows, SEED)[0]
    assert word.startswith("DISTURBED") and f"{name} failed 2 times" in word and "open" in word
    rows[name]["failed"] = 1
    assert og.verdict(rows, SEED)[0] == f"NOT READ: not run: {name}"


@pytest.mark.parametrize("name", ["old", *og.PLANTS])
def test_a_failure_elsewhere_says_nothing_and_is_named(name):
    rows = _rows()
    rows[name] = {"code": "c", "failed": 2, "why": "RuntimeError('x')"}
    word = og.verdict(rows, SEED)[0]
    assert word.startswith("NOT READ") and f"{name} failed 2 times" in word


def test_a_first_failure_that_goes_away_is_still_named(tmp_path):
    path = tmp_path / "x.jsonl"
    lines = [{"phase": "new", "why": "E('x')"}, {"phase": "new", "read": {}}]
    path.write_text("".join(json.dumps(line) + "\n" for line in lines))
    row = og.load(str(path))["new"]
    assert row["failed"] == 1 and row["read"] == {}
    rows = _rows()
    rows["new"].update(failed=1, why=row["why"])
    word = og.verdict(rows, SEED)[0]
    assert word.startswith("HELD") and "FIRST TRY FAILED" in word and "new: E('x')" in word


def test_the_runs_seeds_and_those_that_place_its_units_are_all_spent():
    from snn_data_lake.instruments.grow_on_failure import SEEDS

    assert len(og.SEEDS) == len(set(og.SEEDS)) == 16
    assert {s + i for s in og.SEEDS for i in range(15)} <= set(SEEDS)


def test_the_new_problems_kept_lessons_are_the_engines_own(monkeypatch):
    from types import SimpleNamespace

    cores = {}

    def teach(brain, pid, seed, core, **setting):
        cores[pid] = core
        return SimpleNamespace(state="SOLVED", attempts=1, spend_units=99)

    monkeypatch.setattr(sh, "teach", teach)
    monkeypatch.setattr(sh, "outcome", lambda brain, pid: {"result": "passed", "restarts": []})
    checks = [{}, {"taught_by": "core"}, {"taught_by": "core"}]
    rows = [{"op": "attempt", "check": c} for c in checks] + [{"op": "spend"}]
    ledger = SimpleNamespace(_problem_rows=lambda pid: rows)
    brain = SimpleNamespace(grower=SimpleNamespace(ledger=ledger))
    for pid in (*OLD, NEW):
        out = og.teach(brain, pid, SEED, "five")
        assert out["solved"] and out["taught_by"] == {"core": 2, "engine": 1}
    assert cores == {**dict.fromkeys(OLD, "many_brains.v2"), NEW: "many_brains.v1"}


def test_a_four_word_problem_names_its_end(monkeypatch):
    from types import SimpleNamespace

    ledger = SimpleNamespace(_problem_rows=lambda pid: [])
    brain = SimpleNamespace(grower=SimpleNamespace(ledger=ledger))
    for state, reason, end in (
        ("SOLVED", None, "passed"),
        ("UNSOLVED", None, "not solved within 135 units"),
        ("UNSOLVED", "trial fork", "trial fork"),
    ):
        rec = SimpleNamespace(state=state, reason=reason, attempts=16, spend_units=135)
        monkeypatch.setattr(gc, "teach", lambda *a, rec=rec: (None, rec))
        assert og.teach(brain, "gc.u", SEED, "four")["result"] == end


# ---- running -------------------------------------------------------------------------------------


def test_a_seed_nobody_claimed_is_refused_before_anything_is_made(tmp_path):
    with pytest.raises(ValueError, match="SEED"):
        og.run(9100, "five", str(tmp_path / "out"))
    assert not os.path.exists(tmp_path / "out")


def test_each_phase_starts_from_the_right_home_and_a_written_one_is_not_repeated(
    tmp_path, monkeypatch
):
    path, seen = tmp_path / "five-9900.jsonl", []

    def fake(cmd, env):
        name, own = cmd[-1], env["NORD_HOME"]
        mark = os.path.join(own, "mark")
        before = open(mark).read() if os.path.exists(mark) else ""
        seen.append((name, before))
        if len(seen) in (1, 3):  # stopped half way
            with open(mark, "a") as f:
                f.write("half-")
            raise KeyboardInterrupt
        with open(mark, "a") as f:
            f.write(name + "-")
        with open(path, "a") as f:
            f.write(json.dumps({"phase": name, "read": {}}) + "\n")
        return og.subprocess.CompletedProcess(cmd, 0)

    monkeypatch.setattr(og.subprocess, "run", fake)
    monkeypatch.setattr(og, "__spec__", type("S", (), {"name": "x"}))
    monkeypatch.setattr(gc, "code_identity", lambda: {"commit": "c", "machine": "m"})
    for _ in range(2):
        with pytest.raises(KeyboardInterrupt):
            og.run(9900, "five", str(tmp_path))
    og.run(9900, "five", str(tmp_path))
    assert og.stops(og.load(str(path))) == {"old": 1, "new": 1}
    assert seen == [
        ("old", ""),
        ("old", ""),  # a stopped phase starts again, from the finished home before it
        ("new", "old-"),
        ("new", "old-"),
        ("restart", "old-new-"),
        ("leak", "old-new-restart-"),
        ("retaught", "old-new-restart-"),  # not from the leak's home
    ]


def test_a_restart_that_refuses_is_tried_once_more_and_then_ends_the_seed(tmp_path, monkeypatch):
    path = tmp_path / "five-9900.jsonl"
    path.write_text("".join(json.dumps({"phase": p, "read": {}}) + "\n" for p in ("old", "new")))
    os.makedirs(tmp_path / "homes" / "five-9900" / "new")
    seen = []

    def real_phase(cmd, env):  # the child's own code, in this process
        seen.append(cmd[-1])
        return og.subprocess.CompletedProcess(cmd, og.main(cmd[3:]))

    def refuse(seed):
        raise RuntimeError("the brain will not open")

    monkeypatch.setattr(gc, "make", refuse)
    monkeypatch.setattr(gc, "code_identity", lambda: {"commit": "c", "machine": "m"})
    monkeypatch.setattr(gc, "_same_code", lambda code: None)
    monkeypatch.setattr(og.subprocess, "run", real_phase)
    monkeypatch.setattr(og, "__spec__", type("S", (), {"name": "x"}))
    rows = og.run(9900, "five", str(tmp_path))
    assert seen == ["restart", "restart"]
    assert rows["restart"]["failed"] == 2 and "will not open" in rows["restart"]["why"]
    assert og.run(9900, "five", str(tmp_path)) == rows and len(seen) == 2


@pytest.mark.parametrize("code", [-11, -6, -7, -4, -8, 1, 0])  # 0: it ended and wrote nothing
def test_a_restart_that_dies_in_compiled_code_twice_is_a_disturbance(tmp_path, monkeypatch, code):
    path = tmp_path / "five-9900.jsonl"
    rows = {name: row for name, row in _rows().items() if name in ("old", "new")}
    lines = [{**row, "phase": name, "code": {"commit": "c"}} for name, row in rows.items()]
    path.write_text("".join(json.dumps(line) + "\n" for line in lines))
    monkeypatch.setattr(
        og.subprocess, "run", lambda cmd, env: og.subprocess.CompletedProcess(cmd, code)
    )
    monkeypatch.setattr(og, "__spec__", type("S", (), {"name": "x"}))
    monkeypatch.setattr(gc, "code_identity", lambda: {"commit": "c", "machine": "m"})
    os.makedirs(tmp_path / "homes" / "five-9900" / "new")
    rows = og.run(9900, "five", str(tmp_path))
    word = og.verdict(rows, SEED)[0]
    assert word == f"DISTURBED: restart failed 2 times: exit {code}" and not og.stops(rows)


@pytest.mark.parametrize("code", og.OUTSIDE)
def test_a_phase_stopped_from_outside_is_no_failure_but_is_listed(tmp_path, monkeypatch, code):
    stopped = lambda cmd, env: og.subprocess.CompletedProcess(cmd, code)  # noqa: E731
    monkeypatch.setattr(og.subprocess, "run", stopped)
    monkeypatch.setattr(og, "__spec__", type("S", (), {"name": "x"}))
    with pytest.raises(og.subprocess.CalledProcessError):
        og.run(9900, "five", str(tmp_path))
    rows = og.load(str(tmp_path / "five-9900.jsonl"))
    assert rows == {"old": {"starts": 1, "failed": 0}} and og.stops(rows) == {"old": 1}


def test_a_full_disk_is_not_a_failure_of_the_brain(tmp_path, monkeypatch):
    def full(*a):
        raise OSError(errno.ENOSPC, "no space")

    monkeypatch.setattr(gc, "make", full)
    monkeypatch.setattr(gc, "code_identity", lambda: {"commit": "c", "machine": "m"})
    args = ["--seed", "9900", "--fixture", "five", "--out", str(tmp_path), "--phase", "old"]
    assert og.main(args) in og.OUTSIDE
    assert not os.path.exists(tmp_path / "five-9900.jsonl")


def test_a_line_cut_by_a_stop_is_left_out(tmp_path):
    path = tmp_path / "x.jsonl"
    path.write_text('{"phase": "old"}\n\n{"phase": "new", "re')
    assert list(og.load(str(path))) == ["old"]
