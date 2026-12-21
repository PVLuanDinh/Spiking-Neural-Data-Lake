"""Reds for the grid reader's input and teach budget: design grid-reading-DESIGN-1221.md section 5
and its lens folds (Dec 21).

Fixtures are toy recolour tasks, a one-row XOR and grid-io's R3 bottleneck; nothing here is an ARC
task. Every brain is built with make_brain(..., persist=False).
"""

import copy
import hashlib
import json
import math
import random

import numpy as np
import pytest

from snn_data_lake.engine.brain import make_reservoir
from snn_data_lake.readout import grid_answer as ga

BIND = {"schema": "test", "n": 256}
# grid-io R3: cells 3 and 8 share a frame and need 1 and 8 (out[c] = in[c-2]); no reader gets both
R3_IN = [[7, 1, 1, 1, 1, 1, 8, 1, 1, 1, 1, 1]]
R3 = [(R3_IN, [[7, 1, 7, 1, 1, 1, 1, 1, 8, 1, 1, 1]])]
# grid-engine-route E3: cells 1 and 7 share a frame and need 2 and 3
BAD = [([[1, 7, 1, 1, 1, 1, 1, 7, 1, 1, 1, 1]], [[1, 2, 1, 1, 1, 1, 1, 3, 1, 1, 1, 1]])]
# lens fold: an XOR of the cell and its left neighbour (1 equal, 2 not). Every frame is distinct, so
# the demos refute no map, but a reader additive over the places cannot answer it: the percept arm
# can never solve it, and the plateau stops it
XOR = [([[3, 3, 4, 4, 3, 3]], [[5, 1, 2, 1, 2, 1]])]


@pytest.fixture(scope="module")
def pool():
    return make_reservoir(0)


def _grid(rnd, h, w):
    return [[rnd.randrange(10) for _ in range(w)] for _ in range(h)]


def _task(n_demos, seed, side=3):
    rnd = random.Random(seed)
    demos = []
    for _ in range(n_demos):
        g = _grid(rnd, side, side)
        demos.append((g, [[(v + 3) % 10 for v in row] for row in g]))
    return demos, _grid(rnd, side, side)


def _checked(demos):
    return [(ga.check_grid(i), ga.check_grid(o)) for i, o in demos]


def _taught(pool, arm, demos):
    reader, cache = ga.GridReader(ga._width(pool, arm)), {}
    ga.teach(reader, pool, _checked(demos), arm, cache)
    return reader, cache


def _replay(pool, arm, demos, passes):
    """The reproduced-cell count after each of `passes` passes, retaught from zero by hand, and
    the margin deficit (grid-margin-DESIGN-1221.md: the summed shortfalls) after each."""
    rows = ga._demo_rows(pool, _checked(demos), arm, {})
    reader, counts, deficits = ga.GridReader(ga._width(pool, arm)), [], []
    for _ in range(passes):
        for s, colour in rows:
            reader.learn(s, colour)
        counts.append(ga._reproduced(reader, rows))
        deficits.append(math.fsum(ga._shortfalls(reader, rows)))
    return counts, len(rows), deficits


def _first_flat_run(deficits):
    """The first pass after which the margin deficit has not fallen below its best for PATIENCE
    passes (grid-margin-DESIGN-1221.md; before it, the count not risen above its best)."""
    for p in range(ga.PATIENCE + 1, len(deficits) + 1):
        if min(deficits[: p - ga.PATIENCE]) <= min(deficits[p - ga.PATIENCE : p]):
            return p
    return None


def test_d1_reservoir_arm_reads_the_frame_lines(pool):
    demos, t = _task(3, 6)
    reader, cache = _taught(pool, "reservoir", demos)
    frame = slice(1, 1 + ga.WIDTH)
    assert float(reader.beta[frame].abs().sum()) > 0.0  # the frame synapses learned
    a = ga.answer(reader, pool, ga.check_grid(t), (3, 3), "reservoir", cache)
    cut = ga.GridReader(reader.beta.shape[0])
    cut.beta = reader.beta.clone()
    cut.beta[frame] = 0.0  # the frame lines neutered, phi and the bias kept
    b = ga.answer(cut, pool, ga.check_grid(t), (3, 3), "reservoir", cache)
    assert (a["attempts"], a["confidence"]) != (b["attempts"], b["confidence"])


def test_d2_reservoir_input_is_bias_unit_frame_unit_centred_phi(pool):
    g, enc, cache = _grid(random.Random(9), 3, 3), ga.GridInputMap(), {}
    assert ga._width(pool, "reservoir") == 1 + ga.WIDTH + pool.n
    for r, c in ((0, 0), (1, 1), (2, 1)):
        u = enc.apply(g, r, c)
        s = ga._features(pool, "reservoir", u, cache)
        phi = cache[tuple(u)]  # the cache keeps the reservoir's phi itself (R8, R11 read it)
        centred = phi - phi.mean()
        assert s.shape == (1 + ga.WIDTH + pool.n,) and s[0] == 1.0
        assert np.allclose(s[1 : 1 + ga.WIDTH], np.asarray(u) / np.sqrt(5.0))
        assert np.allclose(s[1 + ga.WIDTH :], centred / np.linalg.norm(centred))
        assert abs(float(s[1 + ga.WIDTH :].sum())) < 1e-9
        assert np.isclose(np.linalg.norm(s[1 + ga.WIDTH :]), 1.0)
    silent = ga._features(pool, "reservoir", u, {tuple(u): np.zeros(pool.n)})
    assert np.all(np.isfinite(silent)) and not silent[1 + ga.WIDTH :].any()


def test_d3_phi_arm_reads_phi_only(pool):
    assert ga.ARMS == ("reservoir", "percept", "phi", "frame") and ga._width(pool, "phi") == pool.n
    u = ga.GridInputMap().apply(_grid(random.Random(10), 3, 3), 1, 1)
    p = copy.deepcopy(pool)
    p.reset_carriers()
    want = np.asarray(p.percept(np.asarray(u, dtype=np.float64)), dtype=np.float64)
    assert np.array_equal(ga._features(pool, "phi", u, {}), want)  # bit for bit, width n
    demos, t = _task(3, 6)
    reader, cache = _taught(pool, "phi", demos)
    t = ga.check_grid(t)
    ga.answer(reader, pool, t, (3, 3), "phi", cache)  # caches the test grid's frames too
    zero = {k: np.zeros_like(v) for k, v in cache.items()}
    out = ga.answer(reader, pool, t, (3, 3), "phi", zero)
    assert out["attempts"][0] == [[0, 0, 0]] * 3  # no bias, no frame line: nothing left to read
    assert all(c == pytest.approx(0.1) for row in out["confidence"] for c in row)


def test_d4_feature_schema_unbinds_old_held_readers(pool):
    demos, t = _task(2, 11)
    first = ga.HeldSet()
    (r0,), _ = ga.answer_grid_task(copy.deepcopy(pool), demos, [t], held=first, binding=BIND)
    assert r0["demo_solved"]
    assert first.readers[0]["binding"] == dict(BIND, features=ga.FEATURE_SCHEMA)
    solved = ga._reader_from(first.readers[0])  # reproduces every demo cell of this task
    # positive control: under the reader's own schema it is selected
    ok = ga.HeldSet()
    ok.keep(solved, dict(BIND, features=ga.FEATURE_SCHEMA), "d", 1, "zero", None)
    (r1,), _ = ga.answer_grid_task(copy.deepcopy(pool), demos, [t], held=ok, binding=BIND)
    assert r1["start"] == "selected 0" and r1["passes"] == 0 and r1["stop"] == "solved"
    # the old kind (phi only, width n, no schema) and the same bytes under another schema: unbound
    held = ga.HeldSet()
    old = ga.GridReader(pool.n)
    old.beta[:, 4] = 1.0
    held.keep(old, BIND, "old", 1, "zero", None)
    held.keep(solved, dict(BIND, features="grid.read.other.v0"), "d", 1, "zero", None)
    before = json.dumps(held.readers)
    (r,), _ = ga.answer_grid_task(copy.deepcopy(pool), demos, [t], held=held, binding=BIND)
    assert r["held"] == 2 and r["unbound"] == 2 and r["start"] == "zero"
    assert json.dumps(held.readers[:2]) == before and r["kept"] == 2  # never moved, never deleted
    assert held.readers[2]["binding"] == dict(BIND, features=ga.FEATURE_SCHEMA)


def test_d4_brain_carry_skips_a_reader_of_the_old_kind():
    from snn_data_lake.engine.brain import _reservoir_binding, make_brain

    brain = make_brain(seed=0, persist=False, device="cpu")
    res = brain.reservoir
    reservoir_only = json.loads(json.dumps(dict(_reservoir_binding(res, brain._seed), n=res.n)))
    brain._grid_held = ga.HeldSet()
    old = ga.GridReader(res.n)
    old.beta[:, 4] = 1.0
    brain._grid_held.keep(old, reservoir_only, "old", 1, "zero", None)  # as kept before 1221
    before = json.dumps(brain._grid_held.readers)
    demos, t = _task(2, 11)
    src = {"stream": "scored", "level": "toy", "seed": 0, "sitting": "test-sitting"}  # E1
    (r,) = brain.answer_grid_task(demos, [t], carry=True, source=src)
    assert r["unbound"] == 1 and r["start"] == "zero" and r["kept"] == 1
    assert json.dumps(brain._grid_held.readers[:1]) == before
    assert brain._grid_held.readers[1]["binding"] == dict(
        reservoir_only, features=ga.FEATURE_SCHEMA
    )


@pytest.mark.parametrize("arm, demos", [("percept", XOR)])
def test_d5_plateau_stops_a_task_the_reader_does_not_separate_before_the_cap(pool, arm, demos):
    """Lens fold: the plateau's fixtures are demos no map refutes (R3 and BAD now stop on the
    conflict, D9). Changed on purpose by grid-margin-DESIGN-1221.md: the plateau reads the margin
    deficit, and the reservoir arm's fixture here (the toy read's recolour task 6, stopped at pass 4
    one cell short) now runs on to its solve: the near-solve the count lost, read by
    test_grid_margin.py G3. No toy task (500 searched) stops the reservoir arm on the deficit
    plateau unless its demos refute the map (D9)."""
    assert not ga._refuted(ga.SAME, _checked(demos))
    (r,), _ = ga.answer_grid_task(copy.deepcopy(pool), demos, [demos[0][0]], arm=arm)
    assert r["stop"] == "plateau" and not r["demo_solved"]
    assert r["passes"] < ga.MAX_PASSES
    counts, cells, deficits = _replay(copy.deepcopy(pool), arm, demos, r["passes"])
    assert max(counts) < cells and _first_flat_run(deficits) == r["passes"]
    assert r["short"] == cells - counts[-1] > 0  # how many demo cells short it stopped


# the frame arm (lens fold H1) stopped task 0 on the plateau at pass 6, one cell short (counts 29,
# 33, 34, 35, 35, 35 of 36; taught on, it solves at pass 8: the cost design section 3 discloses), so
# its solved case is task 2. Since grid-margin-DESIGN-1221.md the plateau reads the margin deficit
# and task 0 runs on to its solve at the margin (test_grid_margin.py G3 reads it)
@pytest.mark.parametrize("arm, seed", [(arm, 2 if arm == "frame" else 0) for arm in ga.ARMS])
def test_d6_solved_stop_unchanged(pool, arm, seed):
    demos, t = _task(4, seed)
    (r,), _ = ga.answer_grid_task(copy.deepcopy(pool), demos, [t], arm=arm)
    counts, cells, deficits = _replay(copy.deepcopy(pool), arm, demos, r["passes"])
    assert r["stop"] == "solved" and r["demo_solved"] and r["short"] == 0
    assert counts.index(cells) + 1 == r["passes"]  # the first pass that reproduces every demo cell
    assert _first_flat_run(deficits) is None  # no plateau came first


def test_d7_stop_reason_reported(pool, monkeypatch):
    (solved,), _ = ga.answer_grid_task(None, [([[1, 2]], [[4, 5]])], [[[1, 2]]], arm="percept")
    (flat,), _ = ga.answer_grid_task(None, XOR, [XOR[0][0]], arm="percept")
    (proof,), _ = ga.answer_grid_task(None, R3, [R3_IN], arm="percept")
    assert (solved["stop"], flat["stop"], proof["stop"]) == ("solved", "plateau", "conflict")
    monkeypatch.setattr(ga, "MAX_PASSES", 1)  # the first pass is a rise: only the cap can stop it
    (cap,), _ = ga.answer_grid_task(None, XOR, [XOR[0][0]], arm="percept")
    assert cap["stop"] == "cap" and cap["passes"] == 1 and not cap["demo_solved"]


@pytest.mark.parametrize("arm", ga.ARMS)
def test_d8_determinism(pool, arm):
    demos, t = _task(3, 12)
    a, fa = ga.answer_grid_task(copy.deepcopy(pool), demos, [t, BAD[0][0]], arm=arm)
    b, fb = ga.answer_grid_task(copy.deepcopy(pool), demos, [t, BAD[0][0]], arm=arm)
    assert a == b and fa == fb


@pytest.mark.parametrize("arm, demos", [("percept", R3), ("reservoir", BAD), ("frame", BAD)])
def test_d9_demos_that_refute_the_map_stop_on_the_conflict_taught_to_the_plateau(pool, arm, demos):
    """Lens fold, ruling (2): two demo cells read one frame and need two colours, so no reader can
    reproduce them (grid-io R3, R11): the stop is "conflict", the task unsolved. Lens folds 2, M1:
    the proof says only that the demos cannot all be reproduced, so the reader is still taught for
    the answer, to the plateau (changed on purpose: this red pinned an untaught reader, colour 0
    everywhere at 0 passes)."""
    assert ga._refuted(ga.SAME, _checked(demos))
    (r,), _ = ga.answer_grid_task(copy.deepcopy(pool), demos, [demos[0][0]], arm=arm)
    assert r["stop"] == "conflict" and not r["demo_solved"]
    counts, cells, deficits = _replay(copy.deepcopy(pool), arm, demos, r["passes"])
    assert 0 < r["passes"] < ga.MAX_PASSES and _first_flat_run(deficits) == r["passes"]
    assert r["short"] == cells - counts[-1] > 0
    reader, p, cache = ga.GridReader(ga._width(pool, arm)), copy.deepcopy(pool), {}
    assert ga.teach(reader, p, _checked(demos), arm, cache) == (r["passes"], "conflict")
    t = ga.check_grid(demos[0][0])
    assert ga.answer(reader, p, t, (1, len(t[0])), arm, cache)["attempts"] == r["attempts"]
    assert r["attempts"][0] != [[0] * len(t[0])]  # not the untaught reader's colour 0


def test_d9_the_held_path_stops_on_the_conflict_and_teaches_its_warm_start(pool):
    """Lens folds 2, M2 (the lens's plant PA: the held path taught refuted demos with no conflict
    stop) and M1: the held path proves the conflict too, and its warm start is taught to the
    plateau, so "refined from 0" says what ran (before M1: the held reader used as it was, labelled
    refined at 0 passes). Nothing is kept and the held record does not move."""
    held, ones = ga.HeldSet(), ga.GridReader(ga._width(pool, "reservoir"))
    # the bias line says colour 1: ten of BAD's twelve demo cells. Its lead is 3, past MARGIN
    # (grid-margin-DESIGN-1221.md; a lead of 1, as before, reproduces no cell, so no warm start)
    ones.beta[0, 1] = 3.0
    held.keep(ones, dict(BIND, features=ga.FEATURE_SCHEMA), "d", 1, "zero", None)
    before = json.dumps(held.record())
    (r,), _ = ga.answer_grid_task(copy.deepcopy(pool), BAD, [BAD[0][0]], held=held, binding=BIND)
    assert r["stop"] == "conflict" and not r["demo_solved"] and r["kept"] is None
    assert r["start"] == "refined from 0" and json.dumps(held.record()) == before
    rows = ga._demo_rows(copy.deepcopy(pool), _checked(BAD), "reservoir", {})
    warm = ga.GridReader(ones.beta.shape[0])
    warm.beta = ones.beta.clone()
    assert ga._reproduced(warm, rows) == 10
    assert ga._teach_rows(warm, rows) == (r["passes"], "plateau") and r["passes"] > 0
    assert r["short"] == len(rows) - ga._reproduced(warm, rows) > 0


def test_d10_the_frame_arm_is_the_reservoir_arms_form_with_phi_cut(pool):
    """Lens fold H1: the matched control [1; u/|u|] (the reservoir arm's bias line and frame block,
    the same scaling, no phi). It reads no reservoir: neutering phi changes nothing on it."""
    assert "frame" in ga.ARMS and ga._width(pool, "frame") == 1 + ga.WIDTH == 65
    u = ga.GridInputMap().apply(_grid(random.Random(10), 3, 3), 1, 1)
    cache = {}
    s = ga._features(pool, "frame", u, cache)
    assert cache == {} and s.shape == (65,) and s[0] == 1.0
    assert np.allclose(s[1:], np.asarray(u) / np.sqrt(5.0))
    full = ga._features(copy.deepcopy(pool), "reservoir", u, {})
    assert np.array_equal(s, full[: 1 + ga.WIDTH])  # the reservoir arm's first two blocks
    demos, t = _task(3, 6)
    reader, cache = _taught(pool, "frame", demos)
    t = ga.check_grid(t)
    a = ga.answer(reader, pool, t, (3, 3), "frame", cache)
    phi = {
        tuple(f): np.ones(pool.n)
        for f in (ga.GridInputMap().apply(t, r, c) for r in range(3) for c in range(3))
    }
    b = ga.answer(reader, pool, t, (3, 3), "frame", phi)  # every phi replaced: nothing moves
    assert (a["attempts"], a["confidence"]) == (b["attempts"], b["confidence"])
    out, frames = ga.answer_grid_task(copy.deepcopy(pool), demos, [t], arm="frame")
    assert frames == 0 and out == ga.answer_grid_task(None, demos, [t], arm="frame")[0]


#: lens fold L2: what FEATURE_SCHEMA names, pinned. A change to the reservoir arm's input that keeps
#: its width must come with a new FEATURE_SCHEMA (and a new pin here), or held readers taught on the
#: old input would be read against the new one as if bound.
FEATURE_PINS = {
    "grid.read.bias-frame-cphi.unit.v1": (
        "417c27080da3df3f6816f3792acbaea4d9a36d79109755a470aaeb280e16e078"
    ),
}


def test_d11_feature_schema_is_pinned_to_the_reservoir_arms_input(pool):
    rnd = random.Random(21)
    g, enc, h, cache = _grid(rnd, 3, 4), ga.GridInputMap(), hashlib.sha256(), {}
    p = copy.deepcopy(pool)
    for r in range(3):
        for c in range(4):
            s = ga._features(p, "reservoir", enc.apply(g, r, c), cache)
            h.update(np.round(s, 9).astype("<f8").tobytes())
    assert FEATURE_PINS.get(ga.FEATURE_SCHEMA) == h.hexdigest(), ga.FEATURE_SCHEMA
