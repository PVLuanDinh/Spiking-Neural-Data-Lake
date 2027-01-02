"""GD (T146) reds for the grid select / refine / keep loop.

Design: grid-engine-route-DESIGN-1215.md r1 section 5.

Fixtures are toy recolour tasks on 6 x 6 grids (4 demos); nothing here is an ARC task. Every
brain is built persist=False or, for the lake reds, in a child process under a scratch NORD_HOME
with SNDL_LIVE_HOME_GUARD=1 (E8).
"""

import ast
import copy
import hashlib
import json
import os
import random
import subprocess
import sys
from pathlib import Path

import pytest
import torch

from snn_data_lake.engine.brain import make_reservoir
from snn_data_lake.readout import grid_answer as ga

SRC = str(Path(__file__).resolve().parents[1] / "src")
BIND = {"schema": "test", "n": 256}
HELD = dict(BIND, features=ga.FEATURE_SCHEMA)  # what answer_grid_task keeps readers under (1221)
#: The N-5 stamp the Brain's carry needs (grid-held-rebind review folds, exam ruling E1); toy values
SCORED = {"stream": "scored", "level": "toy", "seed": 0, "sitting": "test-sitting"}
SUBPROCESS_TIMEOUT = 900  # seconds; a hung child fails the red instead of the whole run


@pytest.fixture(scope="module")
def pool():
    return make_reservoir(0)


def _grid(rnd, h, w):
    return [[rnd.randrange(10) for _ in range(w)] for _ in range(h)]


def _task(rule, seed, n=4, side=6):
    rnd = random.Random(seed)
    demos = []
    for _ in range(n):
        g = _grid(rnd, side, side)
        demos.append((g, rule(g)))
    t = _grid(rnd, side, side)
    return demos, t, rule(t)


def _recolour(g):
    return [[(v + 3) % 10 for v in row] for row in g]


def _near(g):  # one recolour away from _recolour: colour 0 stays 0
    return [[0 if v == 0 else (v + 3) % 10 for v in row] for row in g]


def _run(pool, demos, t, held, binding=BIND):
    (r,), _ = ga.answer_grid_task(copy.deepcopy(pool), demos, [t], held=held, binding=binding)
    return r


def _shas(held):
    return [(r["index"], r["sha256"]) for r in held.readers]


def _solved_held(pool):
    held = ga.HeldSet()
    demos, t, _ = _task(_recolour, 0)
    r = _run(pool, demos, t, held)
    assert r["start"] == "zero" and r["demo_solved"] and r["kept"] == 0
    return held, demos, t


def test_e1_select_answers_with_the_held_reader_and_zero_passes(pool):
    held, demos, t = _solved_held(pool)
    before = json.dumps(held.readers)
    r = _run(pool, demos, t, held)  # the same demos again: reader 0 reproduces every cell
    assert r["start"] == "selected 0" and r["passes"] == 0 and r["demo_solved"]
    assert r["kept"] is None and json.dumps(held.readers) == before
    assert held.uses == [
        {
            "task": ga.demo_digest([(ga.check_grid(i), ga.check_grid(o)) for i, o in demos]),
            "reader": 0,
        }
    ]


def test_e2_held_bytes_never_move_and_the_check_reads_the_bytes(pool):
    held, _, _ = _solved_held(pool)
    bad = [([[1, 7, 1, 1, 1, 1, 1, 7, 1, 1, 1, 1]], [[1, 2, 1, 1, 1, 1, 1, 3, 1, 1, 1, 1]])]
    steps = [
        _task(_near, 1)[:2],
        _task(_recolour, 2)[:2],
        (bad, bad[0][0]),
        _task(_recolour, 0)[:2],
    ]
    for demos, t in steps:  # refine + keep, refine + keep, unsolved, select
        before = _shas(held)
        _run(pool, demos, t, held)
        assert _shas(held)[: len(before)] == before  # every earlier record, after every step
    assert len(held.readers) == 3 and held.uses[-1]["reader"] == 0
    for rec in held.readers:  # every record's bytes still hash to its recorded sha
        assert hashlib.sha256(bytes.fromhex(rec["beta_hex"])).hexdigest() == rec["sha256"]
    # The design's plant (train H's own reader instead of a clone) cannot move a record: H holds
    # bytes and rebuilds a reader from them per task, so that plant is vacuous by construction.
    # Planted "KEEP overwrites the warm-start record" turns the prefix check red (run by hand).
    # positive control: one moved weight in the bytes is caught (by the check above and at restore)
    moved = copy.deepcopy(held.readers[0])
    moved["beta_hex"] = ("1" if moved["beta_hex"][0] != "1" else "2") + moved["beta_hex"][1:]
    assert hashlib.sha256(bytes.fromhex(moved["beta_hex"])).hexdigest() != moved["sha256"]
    with pytest.raises(ga.GridRefused, match="sha256 mismatch"):
        ga._reader_from(moved)


def test_e3_keep_one_record_per_solved_task_none_when_unsolved_or_refused(pool):
    held, _, _ = _solved_held(pool)
    demos, t, _ = _task(_near, 1)
    r = _run(pool, demos, t, held)
    assert r["demo_solved"] and r["kept"] == 1 and len(held.readers) == 2 and r["short"] == 0
    # the bottleneck (grid-io R3): cells 1 and 7 share a frame, need different answers: unsolved
    bad = [([[1, 7, 1, 1, 1, 1, 1, 7, 1, 1, 1, 1]], [[1, 2, 1, 1, 1, 1, 1, 3, 1, 1, 1, 1]])]
    r = _run(pool, bad, bad[0][0], held)
    assert not r["demo_solved"] and r["kept"] is None and len(held.readers) == 2
    # lens folds 2 (PC): the held path counts the cells short; taught (M1), it reproduces some
    assert r["stop"] == "conflict" and 0 < r["short"] < r["demo_cells"] == 12
    # every test refused (shape): nothing taught, nothing kept
    mixed = [([[1]], [[1, 1]]), ([[2]], [[2, 2, 2]])]
    (out,), frames = ga.answer_grid_task(
        copy.deepcopy(pool), mixed, [[[3]]], held=held, binding=BIND
    )
    assert out == {"refused": "REFUSED: shape not supported"} and frames == 0
    assert len(held.readers) == 2 and held.uses == []


def test_e4_warm_start_from_the_best_held_reader(pool):
    held, _, _ = _solved_held(pool)
    demos, t, _ = _task(_near, 1)
    zero = _run(pool, demos, t, None)
    warm = _run(
        pool, demos, t, copy.deepcopy(held)
    )  # keeps its reader in the copy; held stays at 1
    assert zero["start"] == "zero" and warm["start"] == "refined from 0"
    assert zero["short"] == warm["short"] == 0  # lens folds 2 (PC): both reproduce every demo cell
    # EMPIRICAL PREDICTION (design E4, labelled so): one recolour away, warm needs fewer passes
    assert warm["passes"] < zero["passes"], (warm["passes"], zero["passes"])
    # best = most demo cells reproduced, earliest on ties: a copy of reader 0 as reader 1 never wins
    twin = copy.deepcopy(held.readers[0])
    twin["index"] = 1
    held.readers.append(twin)
    held.next_index = 2
    assert _run(pool, demos, t, copy.deepcopy(held))["start"] == "refined from 0"
    # a held reader that reproduces no demo cell is not a start: zero
    # (it always says 3; _near never outputs 3)
    never = ga.GridReader(ga._width(pool, "reservoir"))
    never.beta[:, 3] = 1.0
    nothing = ga.HeldSet()
    nothing.keep(never, HELD, "d", 1, "zero", None)
    assert _run(pool, demos, t, nothing)["start"] == "zero"


def test_e4_best_is_the_higher_cell_count_not_the_earliest(pool):
    solved, _, _ = _solved_held(pool)
    held = ga.HeldSet()
    zero = ga.GridReader(ga._width(pool, "reservoir"))
    held.keep(zero, HELD, "d", 1, "zero", None)  # says 0 everywhere: a few cells
    held.keep(ga._reader_from(solved.readers[0]), HELD, "d", 1, "zero", None)  # most cells
    demos, t, _ = _task(_near, 1)
    assert _run(pool, demos, t, held)["start"] == "refined from 1"


def test_kept_record_carries_leave_one_demo_out(pool):
    held, _, _ = _solved_held(pool)
    loo = held.readers[0]["loo"]
    assert set(loo) == {"exact", "of"} and loo["of"] == 4 and 0 <= loo["exact"] <= 4
    one = ga.HeldSet()
    demos, t, _ = _task(_recolour, 0, n=1)
    _run(pool, demos, t, one)
    assert one.readers[0]["loo"] is None  # one demo: nothing to leave out


def test_e6_unbound_readers_skipped_counted_never_deleted(pool):
    held, demos, t = _solved_held(pool)
    before = json.dumps(held.readers)
    other = dict(BIND, n=257)
    r = _run(pool, demos, t, held, binding=other)
    assert r["start"] == "zero" and r["unbound"] == 1 and r["held"] == 1
    assert (
        json.dumps(held.readers[:1]) == before and len(held.readers) == 2
    )  # the new one is kept too


def test_e6_a_changed_reservoir_unbinds_the_brains_readers():
    from snn_data_lake.engine.brain import make_brain

    brain = make_brain(seed=0, persist=False, device="cpu")
    demos, t, _ = _task(_recolour, 0)
    assert brain.answer_grid_task(demos, [t])[0]["start"] == "zero"  # default: nothing carried
    assert brain._grid_held is None
    assert brain.answer_grid_task(demos, [t], carry=True, source=SCORED)[0]["kept"] == 0
    for _ in range(5):  # wake ticks move the pool's fingerprint, not its binding: still bound
        brain.tick()
    start = brain.answer_grid_task(demos, [t], carry=True, source=SCORED)[0]["start"]
    assert start == "selected 0"
    brain.reservoir = make_reservoir(1)  # another pool: params_crc differs
    r = brain.answer_grid_task(demos, [t], carry=True, source=SCORED)[0]
    assert r["start"] == "zero" and r["unbound"] == 1 and len(brain._grid_held.readers) == 2
    # carry=False is the FRESH / CLEAN read: held set untouched
    n = json.dumps(brain._grid_held.record())
    assert brain.answer_grid_task(demos, [t], carry=False)[0]["start"] == "zero"
    assert json.dumps(brain._grid_held.record()) == n


def test_e7_sham_betas_keep_the_norm_and_differ(pool):
    real = ga.HeldSet()
    for seed, rule in ((0, _recolour), (1, _near)):
        demos, t, _ = _task(rule, seed)
        _run(pool, demos, t, real)
    sham = ga.HeldSet(sham_seed=5)
    for rec in real.readers:  # the beta each sham record replaces
        sham.keep(
            ga._reader_from(rec), BIND, rec["demo_digest"], rec["passes"], rec["start"], rec["loo"]
        )
    assert len(sham.readers) == 2 and all(r["sham"] for r in sham.readers)
    for a, b in zip(real.readers, sham.readers, strict=True):
        ba, bb = ga._reader_from(a).beta, ga._reader_from(b).beta
        assert a["sha256"] != b["sha256"]
        assert torch.isclose(torch.linalg.norm(ba), torch.linalg.norm(bb), rtol=1e-5)
    assert sham.readers[0]["sha256"] != sham.readers[1]["sha256"]  # seeded per index


def test_e10_scrambled_test_outputs_leave_the_held_set_byte_identical(pool):
    tasks = [_task(rule, s) for s, rule in ((0, _recolour), (1, _near), (2, _recolour))]

    def sequence(scramble):
        held, scores = ga.HeldSet(), []
        for demos, t, truth in tasks:
            if scramble:
                truth = [[(v + 1) % 10 for v in row] for row in truth]
            r = _run(pool, demos, t, held)
            scores.append(
                r["attempts"][0] == truth
            )  # the scorer sees the truth; the loop never does
        return json.dumps(held.record()), scores

    a, b = sequence(False), sequence(True)
    assert a[0] == b[0]


def test_e11_a_one_cell_chance_select_is_a_select_hit_in_its_bin(pool):
    held, _, _ = _solved_held(pool)
    reader = ga._reader_from(held.readers[0])
    cache = {}
    said = ga.answer(reader, copy.deepcopy(pool), ((4,),), (1, 1), "reservoir", cache)["attempts"][
        0
    ][0][0]
    r = _run(pool, [([[4]], [[said]])], [[5]], held)
    assert r["start"] == "selected 0" and r["passes"] == 0 and r["demo_cells"] == 1
    truth = [[(r["attempts"][0][0][0] + 1) % 10]]  # whatever it says, a chance hit can be wrong
    assert r["attempts"][0] != truth


def test_held_set_refuses_the_percept_arm_and_a_missing_binding(pool):
    demos, t, _ = _task(_recolour, 0)
    with pytest.raises(ga.GridRefused):
        ga.answer_grid_task(None, demos, [t], arm="percept", held=ga.HeldSet(), binding=BIND)
    with pytest.raises(ga.GridRefused):
        ga.answer_grid_task(copy.deepcopy(pool), demos, [t], held=ga.HeldSet())


CHILD = r"""
import json, sys
from snn_data_lake.engine.brain import make_brain, GRID_READERS_STATE, GRID_READERS_REFUSED_PREFIX
from snn_data_lake.substrate.home import load_state, named_states, save_state
mode, tasks = sys.argv[1], json.loads(sys.argv[2])
out = {}
if mode == "corrupt":
    from snn_data_lake.substrate.home import save_named_state
    save_named_state(GRID_READERS_STATE, b"\xff not json")
elif mode == "tamper":  # move one weight of reader 0 in the lake, keep its sha
    rec = load_state(GRID_READERS_STATE)
    h = rec["readers"][0]["beta_hex"]
    rec["readers"][0]["beta_hex"] = ("1" if h[0] != "1" else "2") + h[1:]
    save_state(GRID_READERS_STATE, rec)
else:
    b = make_brain(seed=0, persist=True, device="cpu")
    out["note"] = b._grid_held_note
    src = {"stream": "scored", "level": "toy", "seed": 0, "sitting": "test-sitting"}
    out["answers"] = [b.answer_grid_task(d, [t], carry=True, source=src)[0] for d, t in tasks]
    out["state"] = {k: v for k, v in b.state().items() if k.startswith("grid_held")}
    if mode == "drop":
        b._grid_held.readers.pop()
    if mode == "replace":  # same count, reader 0 replaced by reader 1
        b._grid_held.readers[0] = b._grid_held.readers[1]
    b.close()
    out["flush_failed"] = b._grid_held_flush_failed
rec = load_state(GRID_READERS_STATE, default=None)
out["lake"] = None if rec is None else [(r["index"], r["sha256"]) for r in rec["readers"]]
out["kept_refused"] = [n for n, _ in named_states(GRID_READERS_REFUSED_PREFIX)]
print("@@" + json.dumps(out))
"""


def _child(home, mode, tasks=()):
    env = dict(
        os.environ, NORD_HOME=str(home), SNDL_LIVE_HOME_GUARD="1", PYTHONPATH=SRC, PYTHONUTF8="1"
    )
    out = subprocess.run(  # noqa: S603 - our interpreter, our literal source
        [sys.executable, "-c", CHILD, mode, json.dumps([[d, t] for d, t, _ in tasks])],
        capture_output=True,
        text=True,
        env=env,
        timeout=SUBPROCESS_TIMEOUT,
    )
    assert out.returncode == 0, out.stderr[-2000:]
    return json.loads([x for x in out.stdout.splitlines() if x.startswith("@@")][-1][2:])


@pytest.mark.slow
@pytest.mark.pool
def test_e5_e9_lake_round_trip_refusal_carry_and_no_write_by_default(tmp_path):
    a, b = _task(_recolour, 0), _task(_near, 1)
    # E9: a default brain (nothing held or restored) writes no grid record; nor an unsolved task
    bad = (
        [([[1, 7, 1, 1, 1, 1, 1, 7, 1, 1, 1, 1]], [[1, 2, 1, 1, 1, 1, 1, 3, 1, 1, 1, 1]])],
        [[1]],
        None,
    )
    first = _child(tmp_path, "run", [bad])
    assert first["lake"] is None and first["answers"][0]["kept"] is None
    # E5: solve two, close; a NEW process restores both bit for bit and selects the same reader
    wrote = _child(tmp_path, "run", [a, b])
    assert [x["kept"] for x in wrote["answers"]] == [0, 1] and len(wrote["lake"]) == 2
    back = _child(tmp_path, "run", [a])
    assert back["note"] is None and back["answers"][0]["start"] == "selected 0"
    assert back["lake"] == wrote["lake"]
    # E9: a restored brain that lost a reader in memory refuses the shorter flush; lake keeps both
    dropped = _child(tmp_path, "drop", [])
    assert dropped["flush_failed"] == 1 and dropped["lake"] == wrote["lake"]
    # E5: a tampered beta is refused at boot by name, the rest loads, and the refused record
    # survives the flush
    _child(tmp_path, "tamper")
    after = _child(tmp_path, "run", [b])
    assert after["note"] == "refused 1 reader(s)"
    assert after["answers"][0]["start"] == "selected 1" and after["lake"] == wrote["lake"][1:]
    assert len(after["kept_refused"]) == 1
    again = _child(tmp_path, "run", [])
    assert again["kept_refused"] == after["kept_refused"] and again["lake"] == after["lake"]
    assert (
        again["state"]["grid_held_readers"] == 1 and again["state"]["grid_held_flush_failed"] == 0
    )


@pytest.mark.slow
@pytest.mark.pool
def test_lake_refuses_a_replaced_reader_and_carries_a_corrupt_record(tmp_path):
    a, b = _task(_recolour, 0), _task(_near, 1)
    wrote = _child(tmp_path, "run", [a, b])
    # same count, reader 0 replaced: the flush is refused and the lake keeps both
    replaced = _child(tmp_path, "replace", [])
    assert replaced["flush_failed"] == 1 and replaced["lake"] == wrote["lake"]
    # unreadable bytes are carried under the refused prefix, never read as "absent"
    _child(tmp_path, "corrupt")
    after = _child(tmp_path, "run", [a])
    assert after["note"].startswith("refused: unreadable grid readers record")
    assert len(after["kept_refused"]) == 1 and after["answers"][0]["kept"] == 0


#: Callers allowed to carry through answer_grid_task (reviewer C on PR 108, P3 disposition dated
#: 2026-12-22 in Brain.answer_grid_task; reviewer D lows: positional arguments, and `held` not None
#: as the module-level form of carrying): the module's own self-check and the Brain method handing
#: its held set to the module function. The first live caller (the exam's carried arm) adds itself
#: here under its own design.
CARRY_CALLERS = {
    "src/snn_data_lake/readout/grid_answer.py::main",
    "src/snn_data_lake/engine/brain.py::answer_grid_task",
}
#: The flagged parameters by position: the module function (pool, demos, tests, arm, held, ...)
#: called by name or through the module; the Brain method (demos, tests, arm, carry, ...) called on
#: a brain.
_MODULE_POS = {4: "held"}
_METHOD_POS = {3: "carry"}
_MODULE_NAMES = {"ga", "grid_answer"}


def _off(value):
    return isinstance(value, ast.Constant) and value.value in (False, None)


def test_carry_has_no_live_caller():
    import pathlib

    root = pathlib.Path(__file__).resolve().parents[1]
    found = set()
    for path in [*root.joinpath("src").rglob("*.py"), *root.joinpath("tools").rglob("*.py")]:
        tree = ast.parse(path.read_text(encoding="utf-8"))
        for fn in ast.walk(tree):
            if not isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)):
                continue
            for node in ast.walk(fn):
                if not isinstance(node, ast.Call):
                    continue
                f = node.func
                if isinstance(f, ast.Name) and f.id == "answer_grid_task":
                    pos = _MODULE_POS
                elif isinstance(f, ast.Attribute) and f.attr == "answer_grid_task":
                    module = isinstance(f.value, ast.Name) and f.value.id in _MODULE_NAMES
                    pos = _MODULE_POS if module else _METHOD_POS
                else:
                    continue
                flagged = [a for i, a in enumerate(node.args) if i in pos and not _off(a)]
                flagged += [
                    k for k in node.keywords if k.arg in ("carry", "held") and not _off(k.value)
                ]
                if flagged:
                    found.add(f"{path.relative_to(root).as_posix()}::{fn.name}")
    assert found == CARRY_CALLERS


def test_the_removed_keywords_are_refused_by_name():
    """`augment` and `vote` went on A and B's word of 2027-01-01 (no caller): a call that still
    asks for one is an error, never an answer without it."""
    from snn_data_lake.engine.brain import Brain

    demos, t, _ = _task(_recolour, 0)
    for call in (ga.answer_grid_task, Brain.answer_grid_task):
        for gone in ("augment", "vote"):
            with pytest.raises(TypeError, match=gone):
                call(None, demos, [t], **{gone: True})


# L1-L4: the demo-swap leak reds of grid-augment-DESIGN-1221.md, kept when its views went
# (2027-01-02): they guard every answer, not only the views'.


def _copy(g):
    return [list(row) for row in g]


def _tasks3(rule, seed):
    """Three demos and three tests on 3 x 3 grids, with the truths."""
    rnd = random.Random(seed)
    demos = [(g, rule(g)) for g in (_grid(rnd, 3, 3) for _ in range(3))]
    ts = [_grid(rnd, 3, 3) for _ in range(3)]
    return demos, ts, [rule(t) for t in ts]


def _arc(demos, test, truth):
    return {
        "train": [{"input": i, "output": o} for i, o in demos],
        "test": [{"input": test, "output": truth}],
    }


def test_l1_answers_and_the_held_set_never_see_the_truth():
    """A carried sequence scored by arc_bench.score_task. The truths are scrambled, or permuted
    among the tasks: every answer and the held record stay byte-identical while the scores move.
    Positive control: a planted runner that hands each scored truth to the next task as a demo is
    caught. The last task's test input is one of its demo inputs, so it is answered exactly."""
    from snn_data_lake.engine.brain import make_brain
    from snn_data_lake.reasoning.arc_bench import score_task

    a, b, c = _tasks3(_recolour, 6), _tasks3(_copy, 7), _tasks3(_recolour, 8)
    tasks = [_arc(a[0], a[1][0], a[2][0]), _arc(b[0], b[1][0], b[2][0])]
    tasks += [_arc(c[0], c[1][0], c[2][0]), _arc(c[0], *c[0][1])]
    truths = [t["test"][0]["output"] for t in tasks]

    def run(given, leak=False):
        brain, answers, scores, extra = make_brain(seed=0, persist=False, device="cpu"), [], [], []

        def solver(train, test_input, attempts=2):
            (res,) = brain.answer_grid_task(train + extra, [test_input], carry=True, source=SCORED)
            answers.append(res.get("attempts"))
            return res.get("attempts", [])[:attempts]

        for task, truth in zip(tasks, given, strict=True):
            scored = dict(task, test=[{"input": task["test"][0]["input"], "output": truth}])
            scores.append(score_task(solver, scored))
            if leak:  # PLANTED (the leak T4 guards): the scorer's truth becomes the next demo
                extra[:] = [(task["test"][0]["input"], truth)]
        return answers, json.dumps(brain._grid_held.record()), scores

    scrambled = [[[(v + 1) % 10 for v in row] for row in g] for g in truths]
    base, other, permuted = run(truths), run(scrambled), run(truths[1:] + truths[:1])
    assert other[:2] == base[:2] and permuted[:2] == base[:2]
    assert base[2][-1] is True and other[2] != base[2] and permuted[2] != base[2]
    assert run(truths, leak=True)[:2] != run(scrambled, leak=True)[:2]  # a truth-fed runner: caught


def _tile(g):
    return [row + row for row in g]


@pytest.mark.parametrize("rule", [_recolour, _copy, _tile])
def test_l2_each_answer_depends_on_its_own_test_input_only(pool, rule):
    demos, tests, _ = _tasks3(rule, 9)
    together, _ = ga.answer_grid_task(copy.deepcopy(pool), demos, tests)
    reverse, _ = ga.answer_grid_task(copy.deepcopy(pool), demos, tests[::-1])
    for k, t in enumerate(tests):
        (alone,), _ = ga.answer_grid_task(copy.deepcopy(pool), demos, [t])
        assert together[k] == alone == reverse[len(tests) - 1 - k], k
        assert len(alone["attempts"][0][0]) == len(demos[0][1][0])  # answered, at its output size


SWAP_CHILD = r"""
import json, sys
from snn_data_lake.engine.brain import make_brain
demos, test = json.loads(sys.argv[1])
(r,) = make_brain(seed=0, persist=False, device="cpu").answer_grid_task(demos, [test])
print("@@" + json.dumps(r))
"""


def _swap_child(home, demos, test):
    env = dict(
        os.environ, NORD_HOME=str(home), SNDL_LIVE_HOME_GUARD="1", PYTHONPATH=SRC, PYTHONUTF8="1"
    )
    out = subprocess.run(  # noqa: S603 - our interpreter, our literal source
        [sys.executable, "-c", SWAP_CHILD, json.dumps([demos, test])],
        capture_output=True,
        text=True,
        env=env,
        timeout=SUBPROCESS_TIMEOUT,
    )
    assert out.returncode == 0, out.stderr[-2000:]
    return json.loads([x for x in out.stdout.splitlines() if x.startswith("@@")][-1][2:])


@pytest.mark.slow
@pytest.mark.pool
def test_l3_a_swapped_pair_is_answered_as_a_fresh_brain_in_a_fresh_process_answers_it(tmp_path):
    """Task A's demos with task B's test input, asked after a brain has answered A and B (carry
    off): the answer a brain that never saw anything gives the same pair, in another process
    (so no state of this one can reach it). It follows A's rule, not B's."""
    from snn_data_lake.engine.brain import make_brain

    a, b = _tasks3(_copy, 10), _tasks3(_recolour, 11)
    brain = make_brain(seed=0, persist=False, device="cpu")
    own = [brain.answer_grid_task(d, [t[0]])[0] for d, t, _ in (a, b)]
    (swapped,) = brain.answer_grid_task(a[0], [b[1][0]])
    assert json.loads(json.dumps(swapped)) == _swap_child(tmp_path, a[0], b[1][0])
    assert swapped["attempts"][0] != own[1]["attempts"][0] and swapped["attempts"][0] != b[2][0]
    assert brain._grid_held is None  # carry off: nothing held


def test_l4_what_is_kept_depends_on_the_demos_only(pool):
    a, b = _tasks3(_recolour, 12), _tasks3(_copy, 13)
    kept = []
    for t in (a[1][0], b[1][0]):
        held = ga.HeldSet()
        (r,), _ = ga.answer_grid_task(copy.deepcopy(pool), a[0], [t], held=held, binding=BIND)
        kept.append((r["kept"], json.dumps(held.record())))
    assert kept[0] == kept[1] and kept[0][0] == 0
