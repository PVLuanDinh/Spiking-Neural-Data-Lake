"""Own-demo views reds (V1-V7, M1-M4, L1-L4, B1): design grid-augment-DESIGN-1221.md section 9.

Fixtures are toy grids that only test that the code does what it says; nothing here is an ARC task.
Every brain is built with make_brain(..., persist=False), in this process or in a child under a
scratch NORD_HOME with SNDL_LIVE_HOME_GUARD=1.
"""

import copy
import json
import os
import random
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest

from snn_data_lake.engine.brain import make_reservoir
from snn_data_lake.readout import grid_answer as ga

SRC = str(Path(__file__).resolve().parents[1] / "src")
BIND = {"schema": "test", "n": 256}
NAMES = (
    "identity",
    "rot90",
    "rot180",
    "rot270",
    "flip_lr",
    "flip_ud",
    "transpose",
    "anti_transpose",
)
SWAP = {"rot90", "rot270", "transpose", "anti_transpose"}  # views that exchange rows and columns
ARMS = ("percept", "reservoir")


@pytest.fixture(scope="module")
def pool():
    return make_reservoir(0)


def _p(pool, arm):
    """The pool a call drives: a fresh copy on the reservoir arm, none on the percept arm."""
    return copy.deepcopy(pool) if arm == "reservoir" else None


def _checked(demos):
    return [(ga.check_grid(i), ga.check_grid(o)) for i, o in demos]


def _crop(blocks):
    """4 x 4 grids, background 0 but a bottom-right 2 x 2 block, answered by that block. The
    identity map (size rule constant 2x2) reads the top-left cells, whose frames are background."""
    pairs = []
    for a, b, c, d in blocks:
        g = [[0] * 4 for _ in range(4)]
        g[2][2], g[2][3], g[3][2], g[3][3] = a, b, c, d
        pairs.append((g, [[a, b], [c, d]]))
    return pairs


# 9 demos, a Latin square: each block cell shows each colour 1-9 once, so a reader that reproduces
# them cannot lean on the cell's position alone (with 4 demos the views' readers fit their demos at
# pass 1 and answer the last demo's colours: their generalisation, not the views', is then read)
CROP = _crop([tuple((k + j) % 9 + 1 for j in range(4)) for k in range(9)])
((CROP_TEST, CROP_TRUTH),) = _crop([(8, 3, 6, 1)])
# grid-io R3: cells 3 and 8 share a frame and need 1 and 8 (out[c] = in[c-2]); no reader gets both
R3_IN = [[7, 1, 1, 1, 1, 1, 8, 1, 1, 1, 1, 1]]
R3 = [(R3_IN, [[7, 1, 7, 1, 1, 1, 1, 1, 8, 1, 1, 1]])]


def _grid(rnd, h, w):
    return [[rnd.randrange(10) for _ in range(w)] for _ in range(h)]


def _recolour(g):
    return [[(v + 3) % 10 for v in row] for row in g]


def _copy(g):
    return [list(row) for row in g]


def _task(rule, seed, n=3, side=3, tests=3):
    rnd = random.Random(seed)
    demos = []
    for _ in range(n):
        g = _grid(rnd, side, side)
        demos.append((g, rule(g)))
    ts = [_grid(rnd, side, side) for _ in range(tests)]
    return demos, ts, [rule(t) for t in ts]


def _copier():
    """A planted percept-arm reader that answers the colour of the cell it reads (no learning)."""
    reader = ga.GridReader(ga.WIDTH)
    for k in range(ga.COLOURS):
        reader.beta[k, k] = 1.0
    return reader


def _plain(x):
    """A result as JSON reads it back (tuples become lists): what a child process prints."""
    return json.loads(json.dumps(x))


# ---------------------------------------------------------------------------------------------- V


def test_v1_the_views_are_the_squares_eight_symmetries():
    g = ((1, 2, 3), (4, 5, 6))
    assert tuple(name for name, _ in ga.VIEWS) == NAMES
    seen = [ga._view(v, g) for v in range(len(NAMES))]
    assert len(set(seen)) == 8  # the whole group, no view twice
    assert seen[1] == ((4, 1), (5, 2), (6, 3))  # rot90 is clockwise
    assert seen[7] == ((6, 3), (5, 2), (4, 1))  # anti_transpose: the anti-diagonal mirror
    for v, s in enumerate(seen):
        assert ga._unview(v, s) == g, NAMES[v]
        assert (len(s), len(s[0])) == ((3, 2) if NAMES[v] in SWAP else (2, 3)), NAMES[v]
    cells = [[[r, c] for c in range(3)] for r in range(2)]  # rows of anything (log-probabilities)
    for v in range(len(NAMES)):
        assert [list(row) for row in ga._unview(v, ga._view(v, cells))] == cells, NAMES[v]


def _up(a, b):
    return lambda g: [[g[r // a][c // b] for c in range(b * len(g[0]))] for r in range(a * len(g))]


def _tile(a, b):
    return lambda g: [
        [g[r % len(g)][c % len(g[0])] for c in range(b * len(g[0]))] for r in range(a * len(g))
    ]


def _down(a, b):
    return lambda g: [[g[r * a][c * b] for c in range(len(g[0]) // b)] for r in range(len(g) // a)]


IN = [[[1, 2], [3, 4]], [[5, 6, 7]]]  # two demo inputs of different shapes
TEST = [[8, 9], [1, 2], [3, 4]]
# map name -> (demo inputs, test input, the rule); integers chosen unequal so an exchange shows
SIZE = {
    "same": (IN, TEST, _copy),
    "constant": ([[[1, 2, 3], [4, 5, 6]], [[7, 8], [9, 1], [2, 3]]], TEST, lambda g: [g[0][:2]]),
    "transpose": (
        [[[1, 2, 3], [4, 5, 6]], [[7, 8, 9]]],
        TEST,
        lambda g: _copy(zip(*g, strict=True)),
    ),
    "scale_up": (IN, TEST, _up(2, 3)),
    "tile": (IN, TEST, _tile(2, 3)),
    "scale_down": ([_up(1, 2)(g) for g in IN], TEST, _down(1, 2)),
}


@pytest.mark.parametrize("name", list(SIZE))
def test_v2_each_views_size_rule_is_the_original_map_and_maps_back(name):
    ins, test, rule = SIZE[name]
    demos = _checked([(i, rule(i)) for i in ins])
    t = ga.check_grid(test)
    orig = ga.size_rule(demos)
    assert orig[0] == name
    shape = ga.answer_shape(demos, t, orig)
    want = []
    for v in range(len(NAMES)):
        seen = [(ga._view(v, i), ga._view(v, o)) for i, o in demos]
        got = ga.size_rule(seen)
        want.append((name, orig[2], orig[1]) if NAMES[v] in SWAP else orig)
        assert got == want[-1], (NAMES[v], got)
        vshape = ga.answer_shape(seen, ga._view(v, t), got)
        assert (vshape[::-1] if NAMES[v] in SWAP else vshape) == shape, NAMES[v]
    # the readers the views are taught through carry those rules
    taught = ga._view_readers(None, demos, "percept", {}, range(len(NAMES)))
    assert [rule for _, _, rule, _, _ in taught] == want


def test_v3_map_back_is_exact():
    """A planted copy reader answers each view of a test input with that view of it; mapped back,
    every view, and the product of all eight, gives the test input itself."""
    t = ga.check_grid([[1, 2, 3], [4, 5, 6]])
    copier = _copier()
    for v in range(len(NAMES)):
        got = ga._poe([(v, copier, ga.SAME)], None, t, "percept", {})["attempts"][0]
        assert got == _copy(t), NAMES[v]
    every = [(v, copier, ga.SAME) for v in range(len(NAMES))]
    assert ga._poe(every, None, t, "percept", {})["attempts"][0] == _copy(t)


def _lp(*cells):
    """A one-row grid of log-probability vectors, one per {colour: probability} dict; the
    probability left over is shared by the other colours."""
    row = []
    for cell in cells:
        rest = (1.0 - sum(cell.values())) / (ga.COLOURS - len(cell))
        row.append([float(np.log(cell.get(k, rest))) for k in range(ga.COLOURS)])
    return [row]


def test_v4_a_product_not_a_mixture():
    """Two experts: one sure of colour 1, one torn between 2 and 3. The product picks the colour
    both give weight (2); a mixture (summed probabilities) would pick the lone expert's 1."""
    a, b = _lp({1: 0.85, 2: 0.14}), _lp({1: 0.05, 2: 0.45, 3: 0.49})
    assert ga._combine([a, b])["attempts"][0] == [[2]]
    mixture = np.exp(np.asarray(a)) + np.exp(np.asarray(b))
    assert int(np.argmax(mixture[0, 0])) == 1  # the fixture separates product from mixture


def test_v4_attempt_two_reads_the_combined_ranking():
    """Each expert's least-confident cell is cell 0; the product's is cell 1 (the experts agree on
    cell 0 and disagree on cell 1), so attempt 2 moves cell 1 to its second combined colour."""
    a = _lp({2: 0.5}, {3: 0.9})
    b = _lp({2: 0.5}, {4: 0.9, 3: 0.05})
    out = ga._combine([a, b])
    assert out["attempts"] == [[[2, 3]], [[2, 4]]]
    c0, c1 = out["confidence"][0]
    assert c1 < c0 and abs(c0 - 0.25 / (0.25 + 9 * (0.5 / 9) ** 2)) < 1e-9
    for one in (a, b):  # one expert alone moves cell 0
        assert ga._combine([one])["attempts"][1][0][0] != 2


def test_v4_one_expert_ranks_as_answer_ranks():
    demos, ts, _ = _task(_recolour, 1)
    demos = _checked(demos)
    reader = ga.GridReader(ga.WIDTH)
    ga.teach(reader, None, demos, "percept", {})
    for t in ts:
        t = ga.check_grid(t)
        one = ga._poe([(0, reader, ga.SAME)], None, t, "percept", {})
        ref = ga.answer(reader, None, t, (3, 3), "percept", {})
        assert one["attempts"] == ref["attempts"]
        assert np.allclose(one["confidence"], ref["confidence"], rtol=1e-6)


@pytest.mark.parametrize("arm", ARMS)
def test_v5_admits_exactly_the_views_whose_readers_reproduce_their_demos(pool, arm):
    taught = ga._view_readers(_p(pool, arm), _checked(CROP), arm, {}, range(len(NAMES)))
    stops = {NAMES[v]: stop for v, _, _, _, stop in taught}
    assert [n for n in NAMES if stops[n] == "solved"] == ["rot180", "anti_transpose"], stops
    (r,), _ = ga.answer_grid_task(_p(pool, arm), CROP, [CROP_TEST], arm=arm, augment=True)
    assert r["augment"] == {
        "chosen": "views",
        "views": ["rot180", "anti_transpose"],
        "excluded": ["identity", "rot90", "rot270", "flip_lr", "flip_ud", "transpose"],
    }


@pytest.mark.parametrize("arm", ARMS)
def test_v6_no_view_invents_what_the_frame_lacks(pool, arm):
    demos = _checked(R3)
    for v in range(len(NAMES)):  # one frame, two colours, in every view (frames map one to one)
        seen = [(ga._view(v, i), ga._view(v, o)) for i, o in demos]
        assert ga._refuted(ga.size_rule(seen), seen), NAMES[v]
    (off,), _ = ga.answer_grid_task(_p(pool, arm), R3, [R3_IN], arm=arm)
    (on,), _ = ga.answer_grid_task(_p(pool, arm), R3, [R3_IN], arm=arm, augment=True)
    assert on.pop("augment") == {"chosen": "original", "views": [], "excluded": list(NAMES)}
    assert on == off and on["demo_solved"] is False


def _full_product(pool, demos, test, arm):
    """The product over every admitted view of all 8 (the identity's fresh reader among them)."""
    cache = {}
    taught = ga._view_readers(pool, demos, arm, cache, range(len(NAMES)))
    experts = [(v, reader, rule) for v, reader, rule, _, stop in taught if stop == "solved"]
    return ga._poe(experts, pool, test, arm, cache), len(experts)


def test_v7_the_full_product_is_equivariant(pool):
    demos, ts, _ = _task(_recolour, 2, n=3)
    demos, t = _checked(demos), ga.check_grid(ts[0])
    base, admitted = _full_product(copy.deepcopy(pool), demos, t, "reservoir")
    assert admitted >= 2
    moved_original = False
    for g in (1, 4):  # rot90, flip_lr
        seen = [(ga._view(g, i), ga._view(g, o)) for i, o in demos]
        got, _ = _full_product(copy.deepcopy(pool), seen, ga._view(g, t), "reservoir")
        assert got["attempts"][0] == [list(r) for r in ga._view(g, base["attempts"][0])], NAMES[g]
        carried = np.asarray(ga._view(g, base["confidence"]))
        assert np.allclose(np.asarray(got["confidence"]), carried, rtol=1e-12, atol=0)
        (o_t,), _ = ga.answer_grid_task(copy.deepcopy(pool), demos, [t])
        (o_g,), _ = ga.answer_grid_task(copy.deepcopy(pool), seen, [ga._view(g, t)])
        moved_original |= o_g["confidence"] != [list(r) for r in ga._view(g, o_t["confidence"])]
    assert moved_original  # the original reader alone is not so carried: the red is not vacuous


# ---------------------------------------------------------------------------------------------- M


@pytest.mark.parametrize("arm", ARMS)
def test_m1_a_task_the_original_fits_is_answered_as_without_views(pool, arm):
    demos, ts, _ = _task(_recolour, 3)
    off, f_off = ga.answer_grid_task(_p(pool, arm), demos, ts, arm=arm)
    on, f_on = ga.answer_grid_task(_p(pool, arm), demos, ts, arm=arm, augment=True)
    assert off[0]["demo_solved"] is True
    for a, b in zip(on, off, strict=True):
        assert a.pop("augment") == {"chosen": "original", "views": ["identity"], "excluded": []}
        assert a == b
    assert f_on == f_off  # no view was taught: no extra frame read


@pytest.mark.parametrize("arm", ARMS)
def test_m2_the_views_answer_when_the_original_cannot(pool, arm):
    (off,), _ = ga.answer_grid_task(_p(pool, arm), CROP, [CROP_TEST], arm=arm)
    assert (
        off["demo_solved"] is False and off["stop"] == "conflict"
    )  # refuted by proof (lens fold ruling 2)
    assert off["attempts"][0] != CROP_TRUTH and "augment" not in off
    (on,), _ = ga.answer_grid_task(_p(pool, arm), CROP, [CROP_TEST], arm=arm, augment=True)
    assert on["augment"]["chosen"] == "views" and on["demo_solved"] is True
    assert on["stop"] == "conflict" and on["passes"] == off["passes"]  # the original reader's
    # the answer is the admitted readers' product, and (4a) that product reproduces every demo
    p, cache = _p(pool, arm), {}
    taught = ga._view_readers(p, _checked(CROP), arm, cache, range(1, len(NAMES)))
    experts = [(v, reader, rule) for v, reader, rule, _, stop in taught if stop == "solved"]
    want = ga._poe(experts, p, ga.check_grid(CROP_TEST), arm, cache)
    assert (on["attempts"], on["confidence"]) == (want["attempts"], want["confidence"])
    for i, o in _checked(CROP):
        assert ga._poe(experts, p, i, arm, cache)["attempts"][0] == _copy(o)
    if (
        arm == "percept"
    ):  # the copy readers read the unseen test block; the reservoir arm's few-shot
        assert on["attempts"][0] == CROP_TRUTH  # gap (grid-reading section 7) is not the views'


def test_m3_the_views_never_change_the_held_set(pool):
    a, b = _task(_recolour, 3), _task(_copy, 4)
    seq = [
        (a[0], a[1][0]),
        (CROP, CROP_TEST),
        (R3, R3_IN),
        (b[0], b[1][0]),
        (a[0], a[1][1]),  # a select hit
        (CROP, CROP_TEST),
    ]

    def run(augment):
        held, out = ga.HeldSet(), []
        for demos, t in seq:
            (r,), _ = ga.answer_grid_task(
                copy.deepcopy(pool), demos, [t], held=held, binding=BIND, augment=augment
            )
            out.append(r)
        return json.dumps(held.record()), out

    (h_off, o_off), (h_on, o_on) = run(False), run(True)
    assert h_on == h_off
    assert [r["kept"] for r in o_on] == [r["kept"] for r in o_off] == [0, None, None, 1, None, None]
    chosen = ["original", "views", "original", "original", "original", "views"]
    assert [r["augment"]["chosen"] for r in o_on] == chosen
    assert o_on[4]["start"] == "selected 0" and o_on[4]["augment"]["views"] == ["identity"]


def test_m4_determinism(pool):
    demos, ts, _ = _task(_recolour, 5)
    for d, t in ((CROP, [CROP_TEST]), (demos, ts)):
        a = ga.answer_grid_task(copy.deepcopy(pool), d, t, augment=True)
        b = ga.answer_grid_task(copy.deepcopy(pool), d, t, augment=True)
        assert a == b


# ---------------------------------------------------------------------------------------------- L


def _arc(demos, test, truth):
    return {
        "train": [{"input": i, "output": o} for i, o in demos],
        "test": [{"input": test, "output": truth}],
    }


def test_l1_answers_and_the_held_set_never_see_the_truth():
    """A carried sequence scored by arc_bench.score_task. The truths are scrambled, or permuted
    among the tasks: every answer and the held record stay byte-identical while the scores move.
    Positive control: a planted runner that hands each scored truth to the next task as a demo is
    caught. The crop's test input is one of its demo inputs, so the views answer it exactly (4a)."""
    from snn_data_lake.engine.brain import make_brain
    from snn_data_lake.reasoning.arc_bench import score_task

    a, b, c = _task(_recolour, 6), _task(_copy, 7), _task(_recolour, 8)
    tasks = [_arc(a[0], a[1][0], a[2][0]), _arc(b[0], b[1][0], b[2][0])]
    tasks += [_arc(c[0], c[1][0], c[2][0]), _arc(CROP, *CROP[4])]
    truths = [t["test"][0]["output"] for t in tasks]

    def run(given, leak=False):
        brain, answers, scores, extra = make_brain(seed=0, persist=False, device="cpu"), [], [], []

        def solver(train, test_input, attempts=2):
            (res,) = brain.answer_grid_task(train + extra, [test_input], carry=True, augment=True)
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


@pytest.mark.parametrize("which", ["crop", "recolour"])
def test_l2_each_answer_depends_on_its_own_test_input_only(pool, which):
    if which == "crop":
        demos = CROP
        tests = [t for t, _ in _crop([(8, 3, 6, 1), (2, 4, 6, 8), (7, 5, 3, 1)])]
    else:
        demos, tests, _ = _task(_recolour, 9)
    together, _ = ga.answer_grid_task(copy.deepcopy(pool), demos, tests, augment=True)
    reverse, _ = ga.answer_grid_task(copy.deepcopy(pool), demos, tests[::-1], augment=True)
    for k, t in enumerate(tests):
        (alone,), _ = ga.answer_grid_task(copy.deepcopy(pool), demos, [t], augment=True)
        assert together[k] == alone == reverse[len(tests) - 1 - k], k


CHILD = r"""
import json, sys
from snn_data_lake.engine.brain import make_brain
demos, test = json.loads(sys.argv[1])
(r,) = make_brain(seed=0, persist=False, device="cpu").answer_grid_task(demos, [test], augment=True)
print("@@" + json.dumps(r))
"""


def _child(home, demos, test):
    env = dict(
        os.environ, NORD_HOME=str(home), SNDL_LIVE_HOME_GUARD="1", PYTHONPATH=SRC, PYTHONUTF8="1"
    )
    out = subprocess.run(  # noqa: S603 - our interpreter, our literal source
        [sys.executable, "-c", CHILD, json.dumps([demos, test])],
        capture_output=True,
        text=True,
        env=env,
    )
    assert out.returncode == 0, out.stderr[-2000:]
    return json.loads([x for x in out.stdout.splitlines() if x.startswith("@@")][-1][2:])


@pytest.mark.slow
@pytest.mark.pool
def test_l3_a_swapped_pair_is_answered_as_a_fresh_brain_in_a_fresh_process_answers_it(tmp_path):
    """Task A's demos with task B's test input, asked after a brain has answered A, B and the crop
    (carry off): the answer a brain that never saw anything gives the same pair, in another process
    (so no state of this one can reach it). It follows A's rule, not B's."""
    from snn_data_lake.engine.brain import make_brain

    a, b = _task(_copy, 10), _task(_recolour, 11)
    brain = make_brain(seed=0, persist=False, device="cpu")
    own = [brain.answer_grid_task(d, [t[0]], augment=True)[0] for d, t, _ in (a, b)]
    brain.answer_grid_task(CROP, [CROP_TEST], augment=True)
    (swapped,) = brain.answer_grid_task(a[0], [b[1][0]], augment=True)
    assert _plain(swapped) == _child(tmp_path, a[0], b[1][0])
    assert swapped["attempts"][0] != own[1]["attempts"][0] and swapped["attempts"][0] != b[2][0]
    assert brain._grid_held is None  # carry off: nothing held


def test_l4_what_is_kept_depends_on_the_demos_only(pool):
    a, b = _task(_recolour, 12), _task(_copy, 13)
    kept = []
    for t in (a[1][0], b[1][0]):
        held = ga.HeldSet()
        (r,), _ = ga.answer_grid_task(
            copy.deepcopy(pool), a[0], [t], held=held, binding=BIND, augment=True
        )
        kept.append((r["kept"], json.dumps(held.record())))
    assert kept[0] == kept[1] and kept[0][0] == 0


# ---------------------------------------------------------------------------------------------- B


def test_b1_the_brain_passes_the_keyword_and_its_reservoir_is_untouched():
    from snn_data_lake.engine.brain import make_brain

    brain = make_brain(seed=0, persist=False, device="cpu")
    res = brain.reservoir
    before = (res.fingerprint(), res.count, brain._reservoir_ticks, brain._reservoir_fp)
    carriers = {k: np.array(v).copy() for k, v in res.carriers().items()}
    n0 = brain._grid_percepts
    (off,) = brain.answer_grid_task(CROP, [CROP_TEST])
    n1 = brain._grid_percepts
    (on,) = brain.answer_grid_task(CROP, [CROP_TEST], augment=True)
    n2 = brain._grid_percepts
    assert "augment" not in off and off["demo_solved"] is False
    assert on["augment"]["chosen"] == "views" and on["demo_solved"] is True
    assert n2 - n1 > n1 - n0  # the views' frames are counted with the original's
    assert (res.fingerprint(), res.count, brain._reservoir_ticks, brain._reservoir_fp) == before
    for k, v in res.carriers().items():
        assert np.array_equal(np.array(v), carriers[k]), k
    assert brain._grid_held is None
