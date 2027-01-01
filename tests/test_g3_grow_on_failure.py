"""The brain grows only when its existing neurons fail (row and design r3:
specs/022-unified-brain-arc/evidence/g3-grow-on-failure-ROW-1223.md, signed by reviewers A and B).

Three test-only problems in the five-word form, and the exam check that decides growth. Exposed
fixture seed 9900 and throwaway homes only; nothing here is measured."""

# ruff: noqa: F811 -- `brain` is the imported fixture
import ast
import copy
import errno
import hashlib
import inspect
import io
import json
import os
import pathlib
import subprocess
import sys
import zlib
from types import SimpleNamespace
from unittest import mock

import pytest
from test_g3_growth_fix import (  # noqa: F401
    FIX,
    _brain,
    _pose,
    _weights,
    brain,
    release_brain_cycles,
)

from snn_data_lake.growth import growth_loop as gl
from snn_data_lake.instruments import grow_on_failure as gof
from snn_data_lake.readout import posed_problem as pp
from snn_data_lake.readout import taught_problems as tp

SEED = 9900
RULES = {
    "gf.easy": lambda p, q, a, b, c: p,
    "gf.hard": lambda p, q, a, b, c: (p & q) ^ (a & 1),
    "gf.mid": lambda p, q, a, b, c: p ^ q,
}
SPLITS = ("teach", "validation", "future")
GF_DIGEST = "d81fc1b485cc5fca2050857e9a83155dc52a87932388bc6f9b858cd1ae9f710e"


# ---- the three problems --------------------------------------------------------------------------


@pytest.mark.parametrize("pid", sorted(RULES))
def test_a_problem_labels_by_its_own_rule_over_all_five_words(pid):
    problem = tp.GF_PROBLEMS[pid]
    for split in SPLITS:
        for item in problem.items(SEED, split):
            (turn,) = problem._episode(item, problem.label(SEED, item))
            assert turn.text == tp.combo_text(tp.C1DW, item) and len(turn.text.split()) == 5
            assert turn.label == tp.LABELS[RULES[pid](*item)]
    odd = {w for i, w in enumerate(tp.C1DW_WORDS["R1"]) if i % 2}
    assert odd == {"ark", "ash", "bag", "bed"}


@pytest.mark.parametrize("seed", [9900, 9907, 8000])
def test_the_split_is_its_own_and_holds_no_reserved_texts(seed):
    parts = {n: tp.gf_partition(seed, n) for n in (16, 32, 64)}
    for n, p in parts.items():
        assert {k: len(v) for k, v in p.items()} == {"validation": 32, "future": 24, "teach": n}
        groups = [g for part in p.values() for g in part]
        assert len(set(groups)) == len(groups)
        # the exam and the held-out texts are the same at every taught size, and the sizes nest
        assert (p["validation"], p["future"]) == (parts[16]["validation"], parts[16]["future"])
        assert p["teach"][:16] == parts[16]["teach"]
        for k, size in enumerate((8, 8, 3)):  # no exam ever holds an untaught word
            assert {g[k] for g in p["teach"]} == set(range(size))
    assert parts[16]["validation"] != tp.c1dw_partition(seed, 64)[0]["validation"]
    with pytest.raises(ValueError):
        tp.gf_partition(seed, 17)


def test_the_labels_and_the_split_are_the_pinned_ones():
    """These ids are outside the registry's digest, so they carry their own (reviewer B)."""
    rows = [
        (pid, seed, split, item, problem.label(seed, item))
        for pid, problem in tp.GF_PROBLEMS.items()
        for seed in range(9900, 9908)
        for split, groups in tp.gf_partition(seed, 64).items()
        for item in tp.combo_items(groups)
    ]
    assert hashlib.sha256(repr(rows).encode()).hexdigest() == GF_DIGEST


@pytest.mark.parametrize("pid", sorted(RULES))
def test_the_problems_share_one_split_and_none_can_be_read_past_it(pid):
    problem, easy = tp.GF_PROBLEMS[pid], tp.GF_PROBLEMS["gf.easy"]
    for split in SPLITS:
        assert problem.items(SEED, split) == easy.items(SEED, split)
    assert [len(problem.items(SEED, s)) for s in SPLITS] == [4 * tp.GF_TEACH, 128, 96]
    for read in (problem.items, problem.episodes):
        with pytest.raises(PermissionError):
            read(SEED, "future_d")
    with pytest.raises(KeyError):
        problem.construction_episodes(SEED, "future_d")


def test_the_ids_are_posable_for_growth_but_not_registered():
    assert tuple(tp.GF_PROBLEMS) == ("gf.easy", "gf.hard", "gf.mid")
    assert not set(tp.GF_PROBLEMS) & (set(tp.PROBLEMS) | set(tp.DEV_PROBLEMS))
    for pid, problem in tp.GF_PROBLEMS.items():
        assert tp.growth_refusal(pid) is None and tp.growth_problem(pid) is problem
        assert tp.is_growth_problem(problem) and tp.resolve(pid) is problem
        copy = tp.Problem(pid, "combo", family=tp.GF, labelling=problem.labelling)
        assert not tp.is_growth_problem(copy)
    assert tp.growth_refusal("c1dw.t64") is not None
    assert not set(tp.GF_PROBLEMS) & set((*gl.CANONICAL_PROBLEMS, *gl.CONFIRM_PROBLEMS))


@pytest.mark.parametrize("other", ["c1d", "c1dw.t64", "gc.easy", "gf.mid"])
def test_a_problem_never_shares_a_home(other):
    assert "SOLO_HOME" in tp.solo_home([other], "gf.easy")
    assert "SOLO_HOME" in tp.solo_home(["gf.easy"], other)
    assert tp.solo_home(["gf.easy"], "gf.easy") is None


def test_the_grower_and_the_binder_refuse_a_shared_home():
    from test_c1dw_large_item_kind import _grower

    from snn_data_lake.growth.grower import AdmissionRefused
    from snn_data_lake.instruments.g10_engine_binder import BinderRefused, EngineBinder

    for held, pid in ((["c1d"], "gf.easy"), (["gf.easy"], "c1d")):
        with pytest.raises(AdmissionRefused, match="SOLO_HOME"):
            _grower(held)(pid)
        fake = SimpleNamespace(
            _problems={"train": lambda g, pid=pid: [pid]}, _used={held[0]: ("train", 0)}
        )
        with pytest.raises(BinderRefused, match="SOLO_HOME"):
            EngineBinder._ids(fake, "train", 0)


@pytest.mark.parametrize("pid", sorted(RULES))
def test_the_sealed_exam_never_scores_one(tmp_path, pid):
    from snn_data_lake.instruments import sealed_exam as se

    store, home = tmp_path / "store", tmp_path / "home"
    home.mkdir()
    job = {"tag": "t", "problem": pid, "seed": SEED, "split": "future", "cap": 10**6}
    with pytest.raises(se.Unsealed, match="never sat"):
        se.serve(store, home, io.StringIO(json.dumps(job) + "\n"), io.StringIO())
    assert se.read_scores(store) == []


# ---- the exam check ------------------------------------------------------------------------------

EXAM = {"source": "column.random.v1", "check": "exam.v1", "fit_epochs": 1}
WRONG = {"exam": 8, "wrong": [["a text", "GREET", "GOAL"]]}
RIGHT = {"exam": 8, "wrong": []}


def _posed(brain, fix=EXAM, **kw):
    """c1d posed under `fix` and opened, with nothing taught. Returns its loop and actor."""
    problem, kw = _pose(brain, fix=fix, **kw)
    loop = brain.grower.pose_taught(brain, problem, **kw)
    loop.ledger.open_problem("c1d", loop.n_codes)
    return loop, brain._g9_actors["c1d"]


def _rows(loop, *ops):
    return [r for r in loop.ledger._store.events() if r.get("op") in ops]


def _script(monkeypatch, loop, answers):
    """The attempts' exam records, one per attempt, in place of teaching and reading."""
    left = list(answers)

    def attempt(self, epochs):
        self.last_check = left.pop(0)
        return not self.last_check["wrong"]

    monkeypatch.setattr(type(loop.learner), "attempt", attempt)
    return left


def test_a_full_exam_solves_and_adds_no_unit_whatever_a_refit_would_say(brain, monkeypatch):
    def never(*a, **k):
        raise AssertionError("no refit runs under the exam")

    monkeypatch.setattr(gl.CanonicalGrowthAdapter, "four_refits", never)
    loop, actor = _posed(brain)
    truth = dict(zip(*_exam(SEED), strict=True))
    monkeypatch.setattr(
        pp.PosedActor, "read_held", lambda self, turns, **k: truth.get(turns[-1][0], tp.GREET)
    )
    rec = brain.grower.run("c1d")
    assert (rec.state, rec.attempts, len(actor.units)) == ("SOLVED", 1, 0)
    assert _rows(loop, "attempt")[-1]["check"] == {"exam": 8, "wrong": []}


def _exam(seed, pid="c1d"):
    problem = tp.resolve(pid)
    items = problem.items(seed, "validation")
    return (
        [tp.combo_text(problem.family, i) for i in items],
        [problem.label(seed, i) for i in items],
    )


def test_an_attempt_records_each_wrong_text_with_its_answer_and_its_label(brain, monkeypatch):
    loop, _ = _posed(brain)
    texts, labels = _exam(SEED)
    monkeypatch.setattr(pp.PosedActor, "read_held", lambda self, turns, **k: tp.GOAL)
    assert not loop._attempt()
    wrong = [[t, tp.GOAL, y] for t, y in zip(texts, labels, strict=True) if y != tp.GOAL]
    assert wrong and _rows(loop, "attempt")[-1]["check"] == {"exam": 8, "wrong": wrong}


def test_the_first_units_come_after_four_failed_exams(brain, monkeypatch):
    loop, _ = _posed(brain)
    left = _script(monkeypatch, loop, [WRONG] * 4 + [RIGHT])
    rec = brain.grower.run("c1d")
    assert not left and rec.state == "SOLVED"
    assert [r["op"] for r in _rows(loop, "attempt", "spend")] == ["attempt"] * 4 + [
        "spend",
        "attempt",
    ]


def test_every_later_batch_also_needs_four_failed_exams_of_its_own(brain, monkeypatch):
    loop, _ = _posed(brain)
    _script(monkeypatch, loop, [WRONG] * 24)
    rec = brain.grower.run("c1d")  # budget 52 holds five batches of 9
    ops = [r["op"] for r in _rows(loop, "attempt", "spend")]
    assert rec.state == "UNSOLVED" and ops == (["attempt"] * 4 + ["spend"]) * 5 + ["attempt"] * 4


@pytest.mark.parametrize("last", ["three", "no record", "all right", "spent on a batch"])
def test_growth_without_four_recorded_failures_is_refused(brain, monkeypatch, last):
    loop, actor = _posed(brain)
    bad = {"no record": None, "all right": RIGHT}.get(last, WRONG)
    _script(monkeypatch, loop, [WRONG] * 4)
    for i in range(3 if last == "three" else 4):
        loop.learner.last_check = None
        check = bad if i == 3 else WRONG
        loop.ledger.record_attempt("c1d", False, 1, **({} if check is None else {"check": check}))
    if last == "spent on a batch":
        assert loop._grow()
    units = len(actor.units)
    with pytest.raises(gl.LedgerError, match="EXAM_NO_FAILURE"):
        loop._grow()
    assert len(brain._g9_actors["c1d"].units) == (9 if last == "spent on a batch" else units)


def test_the_exam_is_refused_beside_held_problems(brain):
    """A discarded trial writes no attempt row, so four failures could never be on record (D)."""
    problem, kw = _pose(brain, fix=EXAM)
    with pytest.raises(RuntimeError, match="EXAM_HELD"):
        brain.grower.pose_taught(brain, problem, held={"other": object()}, **kw)
    assert "c1d" not in brain._g9_actors


def test_the_exam_is_refused_on_a_fixed_schedule(brain, monkeypatch):
    """There a passed exam ends nothing, so the next batch would find too few failures (D)."""
    problem, kw = _pose(brain, fix=EXAM)
    with pytest.raises(RuntimeError, match="EXAM_FIXED_SCHEDULE"):
        brain.grower.pose_taught(brain, problem, fixed_schedule=True, **kw)
    assert "c1d" not in brain._g9_actors  # refused before anything is bound
    real = gl.GrowthLoop.__init__

    def switched(self, *a, **k):  # the loop's own refusal, past the grower's
        real(self, *a, **{**k, "fixed_schedule": True})

    monkeypatch.setattr(gl.GrowthLoop, "__init__", switched)
    with pytest.raises(ValueError, match="EXAM_FIXED_SCHEDULE"):
        brain.grower.pose_taught(brain, problem, **kw)


def test_no_exam_text_is_taught_or_reaches_the_unit_source():
    for pid, problem in tp.GF_PROBLEMS.items():
        split = {s: {tp.combo_text(tp.GF, i) for i in problem.items(SEED, s)} for s in SPLITS}
        taught = {e[-1].text for epoch in problem.teach_epochs(SEED, 3) for e in epoch}
        assert taught == split["teach"], pid
        assert not split["validation"] & (split["teach"] | split["future"])
        assert not split["future"] & split["teach"]
    learner = tp.canonical_incumbent(SEED)
    adapter = gl.ExamGrowthAdapter(learner, tp.GF_PROBLEMS["gf.hard"], seed=SEED)
    assert set(adapter._texts) == {
        tp.combo_text(tp.GF, i) for i in tp.GF_PROBLEMS["gf.hard"].items(SEED, "teach")
    }  # what `grown_source` draws from


def test_each_attempt_is_a_new_fit_from_the_start_weights(brain):
    """Plants: the reader keeps its weights into the next attempt; it restarts inside an attempt."""
    loop, actor = _posed(brain, fix={**EXAM, "fit_epochs": 2}, epochs=2)
    schedule = loop.learner._require_engine()[0]["schedule"]
    learned = []
    for n in range(2):
        loop.learner.attempt(2)
        learned.append(_weights(actor))
        twin = pp.PosedActor(copy.deepcopy(actor.factory), {}, brain._reservoir_of)
        for i, episode in enumerate([e for ep in schedule[2 * n : 2 * n + 2] for e in ep]):
            twin.effect(
                {
                    "op": "teach",
                    "problem_id": "c1d",
                    "turns": [list(t) for t in episode],
                    "shifted_label": None,
                    "neuron_mask": [True] * len(twin.reader.learner.neurons),
                    "return_mask": [],
                    "return_neutered": False,
                },
                event_id=f"t{i}",
            )
        assert learned[n] == _weights(twin)
    assert learned[0] != learned[1]


def test_a_new_fit_keeps_the_readers_band_and_rate(brain):
    """Reviewer C, L1: each was lost in a plant that no test saw."""
    _, actor = _posed(brain)
    actor.factory["reader_lr"] = 0.125
    learner = actor._start_learner()
    assert learner._g9_reader_band == actor.factory["reader_band"]["w_max"]
    assert {learner.lr, *(n.lr for n in learner.neurons)} == {0.125}


def test_no_new_fit_starts_after_a_solve(brain):
    loop, actor = _posed(brain)
    loop.learner.attempt(1)
    learner = actor.reader.learner
    actor.reader.solved = {"solved": True}
    actor._new_fit()
    assert actor.reader.learner is learner
    actor.reader.solved = None
    actor._new_fit()  # the same call, unsolved, does start over
    assert actor.reader.learner is not learner


def test_the_exam_is_refused_with_a_presize(brain):
    problem, kw = _pose(brain, fix=EXAM)
    with pytest.raises(ValueError, match="without a presize"):
        brain.grower.pose_taught(brain, problem, presize=9, **kw)


def test_a_restarted_brain_comes_back_with_the_same_fit():
    """The new start is a function of the teach count, so a replayed journal reproduces it."""
    from snn_data_lake.substrate import home

    with home.throwaway_home():
        b = _brain()
        try:
            loop, actor = _posed(b)
            for _ in range(2):
                loop.learner.attempt(1)
            learned = _weights(actor)
            b.close()
            b = _brain()
            assert _weights(b._g9_actors["c1d"]) == learned
        finally:
            b.close()


def test_a_solved_problem_that_later_fails_is_recorded_and_left_alone(brain, monkeypatch):
    loop, actor = _posed(brain)
    _script(monkeypatch, loop, [RIGHT])
    assert brain.grower.run("c1d").state == "SOLVED"
    before = json.dumps(actor.reader.learner._snapshot(), sort_keys=True, default=str)
    rows = _rows(loop, "attempt", "spend", "state")
    monkeypatch.setattr(pp.PosedActor, "read_held", lambda self, turns, **k: tp.GOAL)
    assert brain.grower.run("c1d").state == "SOLVED"
    (late,) = [r for r in loop.ledger._store.events() if r.get("kind") == "solved_exam"]
    assert late["problem_id"] == "c1d" and late["wrong"] and late["exam"] == 8
    assert _rows(loop, "attempt", "spend", "state") == rows and not actor.units
    now = brain._g9_actors["c1d"].reader.learner._snapshot()
    assert json.dumps(now, sort_keys=True, default=str) == before


@pytest.mark.parametrize(
    "fix",
    [
        {"check": "exam.v1"},
        {"fit_epochs": 1},
        {"check": "four_refits.v1", "fit_epochs": 1},
        {"check": "exam.v1", "fit_epochs": 0},
        {"check": "exam.v1", "fit_epochs": True},
        {"check": "exam.v1", "fit_epochs": 1.0},
        {"check": "exam.v1", "fit_epochs": 2},  # the loop's attempts are one epoch long
    ],
)
def test_the_setting_is_whole_or_refused(brain, fix):
    problem, kw = _pose(brain, fix=fix)
    with pytest.raises((ValueError, RuntimeError), match="GROWTH_FIX|EXAM_FIT"):
        brain.grower.pose_taught(brain, problem, **kw)


#: one attempt, one batch, one attempt on c1d, seed 9900, on the code before this check existed
OFF = {
    "four_refits.v1": "6da3ab5797f45c8f3b5c7a39941b8efd830ccfce4037889e51a682967bc35688",
    None: "6d192d70c20dc6589a3e6892d34f76f3887fea1692affce27b6a286340a6a680",
}


@pytest.mark.parametrize("check", list(OFF))
def test_with_the_setting_off_every_record_is_todays(brain, check):
    loop, actor = _posed(brain, fix=None if check is None else FIX, attempt_first=True)
    assert [loop._attempt(), loop._grow(), loop._attempt()] == [False, True, True]
    assert _digest([loop.ledger._store.events(), _weights(brain._g9_actors["c1d"])]) == OFF[check]


def _digest(value):
    """Floats to nine figures, so that another machine's last bit is no difference."""

    def plain(v):
        if type(v) is float:
            return float(f"{v:.9g}")
        if type(v) is dict:
            return {k: plain(x) for k, x in v.items() if k != "digest"}
        return [plain(x) for x in v] if type(v) in (list, tuple) else v

    return hashlib.sha256(json.dumps(plain(value), sort_keys=True).encode()).hexdigest()


# ---- the test's driver ---------------------------------------------------------------------------


def _stubbed(monkeypatch, wrong_until, held):
    """Attempts that fail `wrong_until` times and then pass, answers from `held`; returns
    the order of what the run writes and of its held-out reads. The solve's own snapshot reads
    taught texts, which are left out."""
    log, n = [], [0]
    items = tp.GF_PROBLEMS["gf.easy"].items(SEED, "future")
    held_out = {tp.combo_text(tp.GF, i) for i in items}

    def attempt(self, epochs):
        n[0] += 1
        bad = n[0] <= wrong_until
        self.last_check = {"exam": 128, "wrong": [["t", "GREET", "GOAL"]] if bad else []}
        return not bad

    write = gl.Ledger._write

    def spy(self, problem_id, op, **k):
        log.append(op)
        return write(self, problem_id, op, **k)

    def read(self, turns, **k):
        if turns[-1][0] in held_out:
            log.append("held-out read")
        return held(turns[-1][0])

    monkeypatch.setattr(gl.CanonicalGrowthAdapter, "attempt", attempt)
    monkeypatch.setattr(gl.Ledger, "_write", spy)
    monkeypatch.setattr(pp.PosedActor, "read_held", read)
    return log


def test_a_run_that_grows_reads_the_held_out_texts_between_its_record_and_its_batch(monkeypatch):
    log = _stubbed(monkeypatch, 4, lambda text: "nothing")
    row = gof.run(SEED, "gf.hard")
    reads = [i for i, x in enumerate(log) if x == "held-out read"]
    assert len(reads) == 96 and log[reads[0] - 1] == "attempt" and log[reads[-1] + 1] == "spend"
    assert log.count("attempt") == 4 and log.count("spend") == 1  # one batch, and it ends
    assert (row["said_solved"], row["attempts"], row["units"]) == (False, 4, 9)
    assert len(row["held_wrong"]) == 96 and row["audit"] and len(row["exams"]) == 4


def test_a_run_that_solves_reads_the_held_out_texts_after_its_record(monkeypatch):
    problem = tp.GF_PROBLEMS["gf.easy"]
    truth = {tp.combo_text(tp.GF, i): problem.label(SEED, i) for i in problem.items(SEED, "future")}
    log = _stubbed(monkeypatch, 2, truth.get)
    row = gof.run(SEED, "gf.easy")
    assert log.count("attempt") == 3 and "spend" not in log
    assert log.index("held-out read") > len(log) - 1 - log[::-1].index("attempt")
    assert (row["said_solved"], row["attempts"], row["units"]) == (True, 3, 0)
    assert row["held_wrong"] == [] and row["audit"]


def test_a_run_says_that_the_budget_floor_was_set_aside(monkeypatch):
    """The ledger's opening row holds the budget's own 52; the true count stands beside it."""
    events = []
    record = gl.Ledger.record_event
    monkeypatch.setattr(
        gl.Ledger, "record_event", lambda self, row: (events.append(row), record(self, row))[1]
    )
    _stubbed(monkeypatch, 4, lambda text: "nothing")
    row = gof.run(SEED, "gf.hard")
    want = {
        "problem_id": "gf.hard",
        "taught_texts": 128,
        "first_budget": 52,
        "rule": "budget floor set aside for this test (amendment of 2026-12-23)",
    }
    assert {"kind": gof.FLOOR_KIND, **want} in events and row["floor"] == want


def test_the_driver_alone_names_its_own_count_of_taught_texts():
    """Whoever puts its own `n_codes` in a pose sets the ledger's floor aside (D)."""
    root = pathlib.Path(tp.__file__).parents[1]

    def names_it(node):
        if isinstance(node, ast.Call):  # pose_taught(..., n_codes=...)
            called = getattr(node.func, "attr", getattr(node.func, "id", None))
            return called == "pose_taught" and any(k.arg == "n_codes" for k in node.keywords)
        if isinstance(node, ast.Assign):  # kw["n_codes"] = ...
            held = [t.slice for t in node.targets if isinstance(t, ast.Subscript)]
            return any(isinstance(k, ast.Constant) and k.value == "n_codes" for k in held)
        return False

    named = [
        p.relative_to(root).as_posix()
        for p in sorted(root.rglob("*.py"))
        if any(map(names_it, ast.walk(ast.parse(p.read_text("utf-8")))))
    ]
    assert named == ["instruments/grow_on_failure.py"]


def test_only_the_exposed_seeds_and_the_three_problems_run():
    for seed, pid in ((9908, "gf.easy"), (12000, "gf.easy"), (9900, "c1d")):
        with pytest.raises(gof.Refused):
            gof.run(seed, pid)
        with pytest.raises(gof.Refused):
            gof.fits(seed, pid, 1)


def test_the_driver_never_names_the_reserved_split():
    assert "future_d" not in inspect.getsource(gof)
    assert "construction_episodes" not in inspect.getsource(gof)


def test_the_audit_finds_a_batch_without_four_failures():
    bad = {"kind": "problem", "op": "attempt", "solved": False, "check": {"wrong": [1]}}
    good = {**bad, "check": {"wrong": []}}
    batch = {"kind": "problem", "op": "spend", "units": 9}
    assert gof.audit([bad] * 4 + [batch])
    assert gof.audit([]) and gof.audit([bad, {**bad, "solved": True, "check": {"wrong": []}}])
    assert not gof.audit([bad] * 3 + [batch])
    assert not gof.audit([bad, bad, good, bad, batch])
    assert not gof.audit([bad] * 4 + [batch, batch])
    assert not gof.audit([bad] * 3 + [{**bad, "check": None}, batch])


# (the check said solved, the held-out answers are all right) -> (usable, passed)
CASES = {
    "gf.easy": {(1, 1): (1, 1), (1, 0): (1, 0), (0, 1): (1, 0), (0, 0): (0, 0)},
    "gf.hard": {(1, 1): (0, 0), (1, 0): (1, 0), (0, 1): (1, 0), (0, 0): (1, 1)},
    "gf.mid": {(1, 1): (1, 1), (1, 0): (1, 0), (0, 1): (1, 1), (0, 0): (1, 1)},
}


def _count(rows, claimed):
    with mock.patch.object(gof, "SEEDS", tuple(claimed)):
        return gof.count(rows)


_RIGHT, _WRONG = {"exam": 128, "wrong": []}, {"exam": 128, "wrong": [["t", "a", "b"]]}


def _row(pid, seed, said, right):
    return {
        "problem": pid,
        "seed": seed,
        "said_solved": bool(said),
        "held_wrong": [] if right else [["t", "a", "b"]],
        "audit": True,
        "units": 0 if said else 9,
        "attempts": 1 if said else 4,
        "exams": [_RIGHT] if said else [_WRONG] * 4,
        "taught": 128,
        "code": {"commit": "abc", "clean": True},
    }


@pytest.mark.parametrize("pid", sorted(CASES))
def test_a_check_that_disagrees_with_the_truth_always_counts(pid):
    for (said, right), (usable, passed) in CASES[pid].items():
        row = _row(pid, 0, said, right)
        assert (gof.usable(row), gof.passed(row)) == (bool(usable), bool(passed))
        if said != right:  # never lost, whatever the problem
            assert gof.usable(row)
    crash = {"problem": pid, "seed": 0, "crashed_twice": "why"}
    assert gof.usable(crash) and not gof.passed(crash)


def test_the_count_takes_the_first_64_usable_seeds_in_order():
    rows = [_row("gf.easy", s, s % 10 != 0, s % 10 != 0) for s in range(80)]  # 8 lost
    claimed = range(80)
    got = _count(rows[::-1], claimed)
    assert (got["judged"], got["passed"], got["of_first_64_claimed"]) == (64, 64, 57)
    assert [r["seed"] for r in got["lost"]] == list(range(0, 80, 10))
    late = [_row("gf.easy", 79, 0, 1) if r["seed"] == 79 else r for r in rows]
    assert _count(late, claimed)["passed"] == 64  # seed 79 is past the 64th usable one
    assert _count(rows[:60], range(60))["judged"] == 54
    assert got["verdict"] == "PASS"
    assert _count(rows[:60], range(60))["verdict"] == "INCONCLUSIVE"
    wrong = [_row("gf.easy", r["seed"], 0, 1) if r["seed"] in (1, 2, 3) else r for r in rows]
    assert _count(wrong, claimed)["verdict"] == "FAIL"
    with pytest.raises(gof.Refused, match="SEED"):  # 61 of 64 would read 62 without its row
        _count(wrong[:1] + wrong[2:], claimed)
    crash = {k: rows[1][k] for k in ("problem", "seed", "taught", "code")} | {"crashed_twice": "x"}
    assert _count([rows[0], crash, *rows[2:]], claimed)["passed"] == 63


@pytest.mark.parametrize("seed", [5, 79])
def test_one_batch_without_its_four_failures_fails_the_whole_arm(seed):
    """Seed 79 is not among the first 64 usable ones: the audit covers every run (B, D)."""
    rows = [_row("gf.hard", s, 0, 0) for s in range(80)]
    assert _count(rows, range(80))["verdict"] == "PASS"
    rows[seed]["audit"] = False
    assert _count(rows, range(80))["verdict"] == "FAIL" and _count(rows, range(80))[
        "audit_failed"
    ] == [seed]


def test_the_taught_size_is_the_one_the_practice_chose(monkeypatch):
    """A forgotten --groups would else run at another size, and a whole arm of it be counted (A)."""
    assert tp.GF_TEACH == 32 and {p.teach_combos for p in tp.GF_PROBLEMS.values()} == {32}
    sizes = []
    monkeypatch.setattr(gof, "set_size", sizes.append)
    monkeypatch.setattr(gof, "run", lambda *a: {})
    monkeypatch.setattr(gof.gc, "code_identity", lambda: {})
    gof.main(["--seed", "9900", "--problem", "gf.easy", "--out", os.devnull])
    assert sizes == [32]
    small = [{**_row("gf.hard", s, 0, 0), "taught": 64} for s in range(80)]
    with pytest.raises(gof.Refused, match="SIZE"):
        _count(small, range(80))


def test_the_in_between_arm_is_judged_at_the_same_bar():
    """Row section 9: 62 of 64 in every arm. Its claim: a reader that is still wrong is refused."""
    rows = [_row("gf.mid", s, 0, 0) for s in range(80)]
    rows[10]["held_wrong"] *= 5  # one too many for a near-miss
    got = _count(rows, range(80))
    assert (got["verdict"], got["passed"], got["near_misses"]) == ("PASS", 64, 63)
    rows[3]["held_wrong"] = []  # refused by the exam, yet every held-out text is right (A)
    got = _count(rows, range(80))
    assert (got["passed"], got["refused_but_held_out_right"], got["near_misses"]) == (64, 1, 62)
    rows[:2] = [_row("gf.mid", s, 1, 0) for s in range(2)]
    assert _count(rows, range(80))["verdict"] == "PASS"  # 62 of 64
    rows[2] = _row("gf.mid", 2, 1, 0)
    assert _count(rows, range(80))["verdict"] == "FAIL"


def test_a_count_refuses_another_exam_size():
    rows = [_row("gf.mid", s, 0, 0) for s in range(80)]
    rows[79]["exams"] = [{"exam": 128, "wrong": []}] * 3 + [{"exam": 64, "wrong": []}]
    with pytest.raises(gof.Refused, match="SIZE"):
        _count(rows, range(80))


@pytest.mark.parametrize(
    "change",
    [
        {"seed": 4},
        {"problem": "gf.easy"},
        {"taught": 64},
        {"code": {"commit": "def", "clean": True}},
        {"units": 18},
    ],
)
def test_a_count_refuses_rows_that_do_not_belong_together(change):
    rows = [_row("gf.hard", s, 0, 0) for s in range(80)]
    rows[5] = {**rows[5], **change}
    with pytest.raises(gof.Refused):
        _count(rows, range(80))


@pytest.mark.parametrize(
    ("pid", "said", "change"),
    [
        ("gf.hard", 0, {"units": 0, "attempts": 1}),  # paused early: it never grew
        ("gf.hard", 0, {"units": 0}),
        ("gf.hard", 0, {"attempts": 5}),
        ("gf.easy", 1, {"units": 9}),  # solved, and grew
        ("gf.easy", 1, {"attempts": 5}),
        ("gf.easy", 1, {"attempts": 0}),
    ],
)
def test_a_count_refuses_a_run_that_did_not_do_what_it_says(pid, said, change):
    """Reviewer C, C1: solved in 1 to 4 attempts, no unit; or 4 failed, one batch."""
    rows = [_row(pid, s, said, said) for s in range(80)]
    assert _count(rows, range(80))["verdict"] == "PASS"
    rows[79].update(change)
    with pytest.raises(gof.Refused, match="RUN"):
        _count(rows, range(80))


@pytest.mark.parametrize(
    ("pid", "said", "change"),
    [
        ("gf.easy", 1, {"exams": [_WRONG]}),  # solved, and its last exam failed
        ("gf.easy", 1, {"attempts": 3}),  # one exam on record for three attempts
        ("gf.easy", 1, {"attempts": 2, "exams": [_RIGHT, _RIGHT]}),  # went on after a pass
        ("gf.hard", 0, {"exams": None}),
        ("gf.hard", 0, {"exams": [_RIGHT] * 4}),
        ("gf.hard", 0, {"exams": [_WRONG] * 3 + [_RIGHT]}),
    ],
)
def test_a_count_refuses_exams_that_contradict_the_answer(pid, said, change):
    """Reviewer D: one exam per attempt; only the last may pass, and only when solved."""
    rows = [_row(pid, s, said, said) for s in range(80)]
    rows[79].update(change)
    if rows[79]["exams"] is None:
        del rows[79]["exams"]
    with pytest.raises(gof.Refused, match="EXAMS"):
        _count(rows, range(80))


def test_a_count_reports_each_seeds_redraws():
    """Row section 9, item 2. The practice seeds took 4, 11, 6, 3, 3, 5, 2, 4 draws."""
    rows = [_row("gf.easy", s, 1, 1) for s in range(9900, 9908)]
    got = _count(rows, range(9900, 9908))["redraws"]
    assert got == dict(zip(range(9900, 9908), (3, 10, 5, 2, 2, 4, 1, 3), strict=True))


def test_a_count_refuses_uncommitted_code():
    rows = [_row("gf.hard", s, 0, 0) for s in range(80)]
    for row in rows:
        row["code"] = {"commit": "abc", "clean": False}
    with pytest.raises(gof.Refused, match="CODE"):
        _count(rows, range(80))


# ---- the sweep: every claimed seed in its own process -------------------------------------------


TRIAL = 9900  # the exposed seed a sweep runs first


@pytest.fixture
def sweep(monkeypatch, tmp_path):
    """`gof.sweep` on two claimed seeds, its processes scripted: per seed, what each one does."""
    code = {"commit": "abc", "clean": True, "machine": "one"}
    monkeypatch.setattr(gof, "SEEDS", (1, 2))
    monkeypatch.setattr(gof.gc, "code_identity", lambda: dict(code))
    script, ran = {}, []

    def process(cmd, **kw):
        seed, out = int(cmd[cmd.index("--seed") + 1]), cmd[cmd.index("--out") + 1]
        ran.append(seed)
        act = script.get(seed, ["row"]).pop(0) if script.get(seed) else "row"
        good = act == "row" or isinstance(act, dict)
        if good:
            row = _row("gf.easy", seed, 1, 1) | (act if isinstance(act, dict) else {})
            with open(out, "a", encoding="ascii") as f:
                f.write(json.dumps({**row, "code": code}) + "\n")
        failed = act if isinstance(act, int) else 0 if good else 1
        return subprocess.CompletedProcess(cmd, failed, "", f"Traceback\nValueError: {act}\n")

    monkeypatch.setattr(gof.subprocess, "run", process)

    def go():
        gof.sweep("gf.easy", tmp_path, 1)
        return [json.loads(p.read_text("ascii")) for p in sorted(tmp_path.glob("*.jsonl"))]

    return SimpleNamespace(go=go, script=script, ran=ran, code=code, folder=tmp_path)


def test_a_sweep_runs_each_claimed_seed_once_and_goes_on_where_it_stopped(sweep):
    assert [r["seed"] for r in sweep.go()] == [1, 2]
    assert sweep.ran == [TRIAL, 1, 2]
    sweep.go()
    assert sweep.ran == [TRIAL, 1, 2, TRIAL]  # the trial again, no claimed seed


def test_no_claimed_seed_runs_before_an_exposed_one_has_finished_here(sweep):
    """Reviewers C and D: a setup fault would else write every claimed seed off in seconds."""
    sweep.script[TRIAL] = ["no mujoco"]
    with pytest.raises(gof.Refused, match="SETUP.*no mujoco"):
        sweep.go()
    assert sweep.ran == [TRIAL] and not list(sweep.folder.glob("*.json*"))


def test_a_sweep_goes_on_after_the_machine_is_replaced_and_the_count_names_both(sweep):
    sweep.script[2] = [-9]
    with pytest.raises(KeyboardInterrupt):
        sweep.go()
    sweep.code["machine"] = "two"
    got = gof.count(sweep.go())
    assert (got["passed"], got["machines"]) == (2, ["one", "two"])


@pytest.mark.parametrize(
    "change",
    [{"held_wrong": [["t", "a", "b"]]}, {"exams": [_WRONG]}, {"attempts": 2}, {"units": 9}],
)
def test_a_machine_whose_trial_gives_another_answer_is_refused(sweep, change):
    """Reviewer A: each start's trial is kept and must answer as the first one did."""
    sweep.script[1] = [-9]
    with pytest.raises(KeyboardInterrupt):
        sweep.go()
    sweep.code["machine"], sweep.script[TRIAL] = "two", [{**change, "cpu_s": 5.0}]
    with pytest.raises(gof.Refused, match="TRIAL"):
        sweep.go()
    assert sweep.ran == [TRIAL, 1, TRIAL]
    sweep.script[TRIAL] = [{"cpu_s": 7.0}]  # the seconds may differ
    assert [r["seed"] for r in sweep.go()] == [1, 2]
    trials = (sweep.folder / "gf.easy-9900.trials.json").read_text("ascii").splitlines()
    assert [json.loads(t)["code"]["machine"] for t in trials] == ["one", "two", "two"]


def test_an_empty_row_file_is_no_row(sweep):
    (sweep.folder / "gf.easy-1.jsonl").touch()
    rows = sweep.go()
    assert [r["seed"] for r in rows] == [1, 2] and "crashed_twice" not in rows[0]
    with pytest.raises(TypeError):
        gof._write(sweep.folder / "new.jsonl", {"a": {1}}, {})
    assert not (sweep.folder / "new.jsonl").exists()


def test_a_crash_is_run_once_more_and_a_second_is_a_row_not_passed(sweep):
    sweep.script[1], sweep.script[2] = ["bad", "row"], ["bad", "worse"]
    rows = sweep.go()
    assert sweep.ran == [TRIAL, 1, 1, 2, 2] and "crashed_twice" not in rows[0]
    assert rows[1] == {
        "seed": 2,
        "problem": "gf.easy",
        "taught": 128,
        "crashed_twice": ["ValueError: bad", "ValueError: worse"],
        "code": sweep.code,
    }
    assert gof.usable(rows[1]) and not gof.passed(rows[1])
    assert gof.count(rows)["passed"] == 1


@pytest.mark.parametrize("stop", [-1, -2, -7, -9, -15, 0xC000013A, 75])  # 75: a machine fault
def test_a_stop_from_outside_or_a_machine_fault_is_no_crash(sweep, stop):
    sweep.script[1] = ["bad", stop]
    with pytest.raises(KeyboardInterrupt):
        sweep.go()
    assert sweep.ran == [TRIAL, 1, 1]  # no further seed
    sweep.script[1] = ["worse"]  # the crash before the stop still counts
    assert sweep.go()[0]["crashed_twice"] == ["ValueError: bad", "ValueError: worse"]


def _during(inner, exc):
    exc.__context__ = inner
    return exc


@pytest.mark.parametrize(
    "exc, code",
    [
        (MemoryError(), 75),
        (OSError(errno.ENOSPC, "full"), 75),
        (OSError(errno.EDQUOT, "quota"), 75),
        (OSError(errno.ENOMEM, "memory"), 75),
        (_during(OSError(errno.ENOSPC, "full"), ValueError("close failed")), 75),
        (OSError(errno.EIO, "io"), None),
        (_during(KeyError("k"), ValueError("bad")), None),
    ],
)
def test_a_seeds_process_ends_with_its_own_code_on_a_machine_fault(monkeypatch, capsys, exc, code):
    """Reviewer D: the closed list of amendment (p) 9, point 6. Any other error is a crash."""

    def run(*a):
        raise exc

    monkeypatch.setattr(gof, "run", run)
    with pytest.raises(SystemExit if code else type(exc)) as got:
        gof.main(["--seed", "9900", "--problem", "gf.easy", "--out", os.devnull])
    if code:
        assert got.value.code == code == gof.MACHINE_FAULT
        assert type(exc).__name__ in capsys.readouterr().err


def test_a_lost_result_folder_stops_the_sweep_and_is_no_crash(sweep, monkeypatch):
    """Reviewer D: the sweep puts each row in the folder, so no seed is blamed for the mount."""
    write = gof._write

    def lost(out, *a):
        if out.name == "gf.easy-1.jsonl":
            raise OSError(errno.EIO, "mount lost")
        write(out, *a)

    monkeypatch.setattr(gof, "_write", lost)
    with pytest.raises(OSError, match="mount lost"):
        sweep.go()
    assert sweep.ran == [TRIAL, 1]
    assert [p.name for p in sweep.folder.glob("*.json*")] == ["gf.easy-9900.trials.json"]


def test_a_torn_line_is_kept_aside_and_its_seed_runs_again(sweep):
    """A line cut off while it was written, in a row, a crash list and the trials."""
    sweep.go()
    whole = (sweep.folder / "gf.easy-1.jsonl").read_bytes()
    (sweep.folder / "gf.easy-1.jsonl").write_bytes(whole[:40])
    (sweep.folder / "gf.easy-2.crashes.json").write_bytes(b'{"cra')
    with open(sweep.folder / "gf.easy-9900.trials.json", "ab") as f:
        f.write(whole[:-1])  # without its line end the next line would join it
    with pytest.raises(gof.Refused, match="TORN"):
        gof.read("gf.easy", sweep.folder)
    assert [r["seed"] for r in sweep.go()] == [1, 2]
    assert sweep.ran == [TRIAL, 1, 2, TRIAL, 1]
    assert (sweep.folder / "gf.easy-1.torn").read_bytes() == whole[:40] + b"\n"
    got = gof.read("gf.easy", sweep.folder)
    assert got["passed"] == 2
    assert got["torn"] == ["gf.easy-1.torn", "gf.easy-2.crashes.torn", "gf.easy-9900.trials.torn"]


def test_a_seeds_two_rows_count_once_if_they_agree_and_else_go_to_the_reviewers():
    rows = [_row("gf.easy", s, 1, 1) | {"cpu_s": 1.0} for s in range(80)]
    again = {**rows[3], "cpu_s": 2.0, "code": {**rows[3]["code"], "machine": "two"}}
    got = _count([*rows, again], range(80))
    assert (got["passed"], got["two_rows"]) == (64, [3])
    assert _count(rows, range(80))["two_rows"] == []
    crashed = {"seed": 3, "problem": "gf.easy", "taught": 128, "crashed_twice": ["a", "b"]}
    for other in ({**again, "attempts": 2}, {**crashed, "code": rows[3]["code"]}):
        with pytest.raises(gof.Refused, match="TWO ROWS.*3"):
            _count([*rows, other], range(80))


def test_a_trial_names_the_file_its_checksum_comes_from(sweep):
    """Reviewer D: the cloud's replacement of `zlib.crc32_combine` is recorded with each start."""
    sweep.go()
    trial = json.loads((sweep.folder / "gf.easy-9900.trials.json").read_text("ascii"))
    source = getattr(sys.modules[zlib.crc32_combine.__module__], "__file__", None)
    want = hashlib.sha256(pathlib.Path(source).read_bytes()).hexdigest() if source else "built in"
    assert trial["crc32_combine"] == want


def test_a_sweep_refuses_without_a_claim_on_uncommitted_code_or_beside_other_code(
    sweep, monkeypatch
):
    sweep.go()
    sweep.code["commit"] = "def"
    with pytest.raises(gof.Refused, match="CODE"):
        sweep.go()
    sweep.code.update(commit="abc", clean=False)
    with pytest.raises(gof.Refused, match="CODE"):
        sweep.go()
    monkeypatch.setattr(gof, "SEEDS", ())
    with pytest.raises(gof.Refused, match="SEED"):
        sweep.go()
    assert sweep.ran == [TRIAL, 1, 2]


def test_a_claimed_seed_takes_no_practice_option(monkeypatch):
    monkeypatch.setattr(gof, "SEEDS", (1,))
    monkeypatch.setattr(gof, "_brain", lambda *a: pytest.fail("a claimed seed was read"))
    for option in ("--fits", "--groups"):
        with pytest.raises(gof.Refused, match="PRACTICE"):
            gof.main(["--seed", "1", "--problem", "gf.easy", option, "16", "--out", os.devnull])


def test_the_claim_is_the_eighty_seeds_of_row_section_12_in_order():
    listed = [(9354, 9378), (9568, 9594), (9596, 9598), (9771, 9791), (9793, 9796)]
    assert gof.SEEDS == tuple(s for a, b in listed for s in range(a, b + 1))
    row = pathlib.Path(__file__).parents[1] / "specs/022-unified-brain-arc/evidence"
    text = (row / "g3-grow-on-failure-ROW-1223.md").read_text("utf-8").split("## 12.")[1]
    assert ", ".join(f"{a}-{b}" for a, b in listed) in text


def test_the_claim_is_empty_or_whole_and_never_an_exposed_seed():
    assert len(set(gof.SEEDS)) in (0, gof.CLAIMED)
    assert not set(gof.SEEDS) & set(gof.gc.EXPOSED)
    lo, hi = gl.SEED_BLOCK  # admission refuses any other seed
    assert all(lo <= seed < hi for seed in gof.SEEDS)
