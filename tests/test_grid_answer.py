"""GA/GB (T143/T144) reds for readout/grid_answer.py: design grid-io-DESIGN-1215.md r1 section 5."""

import copy
import random

import numpy as np
import pytest

from snn_data_lake.engine.brain import make_reservoir
from snn_data_lake.readout import grid_answer as ga


@pytest.fixture(scope="module")
def pool():
    return make_reservoir(0)


def _grid(rnd, h, w):
    return [[rnd.randrange(10) for _ in range(w)] for _ in range(h)]


def _task(rule, n_demos, seed, h=3, w=3):
    rnd = random.Random(seed)
    demos = []
    for _ in range(n_demos):
        g = _grid(rnd, h, w)
        demos.append((g, rule(g)))
    t = _grid(rnd, h, w)
    return demos, t, rule(t)


def _recolour(g):
    return [[(v + 3) % 10 for v in row] for row in g]


@pytest.mark.parametrize(
    "bad",
    [
        [],
        [[]],
        [[1, 2], [3]],
        [[0] * 31],
        [[0]] * 31,
        [[10]],
        [[-1]],
        [[True]],
        [[1.0]],
        "1|2",
        [[1], 2],
    ],
)
def test_r1_malformed_grid_refused(bad):
    with pytest.raises(ga.GridRefused):
        ga.check_grid(bad)


def test_r1_largest_and_smallest_grids_accepted():
    assert ga.check_grid([[9]]) == ((9,),)
    assert len(ga.check_grid([[0] * 30] * 30)) == 30


def test_r2_lossless_frame_every_cell():
    g = _grid(random.Random(1), 5, 7)
    enc = ga.GridInputMap()
    assert enc.record() == {"schema": "grid.cell5.v1"}
    for r in range(5):
        for c in range(7):
            u = enc.apply(g, r, c)
            assert len(u) == 64 and sum(u) == 5.0 and not any(u[55:])
            want = tuple(
                g[r + dr][c + dc] if 0 <= r + dr < 5 and 0 <= c + dc < 7 else ga.OUTSIDE
                for dr, dc in ga.PLACES
            )
            assert ga.decode_frame(u) == want
    with pytest.raises(ga.GridRefused):
        ga.decode_frame([0.0] * 64)


def test_r3_bottleneck_two_cells_away_is_not_representable():
    """out[r][c] = in[r][c-2] needs a cell two away. Cells 3 and 8 of this one-row grid have
    identical frames (cell 1, left 1, right 1, up/down outside) but answers 1 and 8, so no reader on
    the percept arm can answer both: the answer misses at least one. Since the 1221 lens folds
    (grid-reading-DESIGN-1221.md, ruling 2) the demos refute the map, so the stop is "conflict";
    since lens folds 2 (M1) the reader is still taught for the answer, to the plateau (between the
    two folds it was left untaught at 0 passes; before 1221 it ran 40 passes)."""

    def rule(g):
        return [[row[c - 2] if c >= 2 else row[c] for c in range(len(row))] for row in g]

    g = [[7, 1, 1, 1, 1, 1, 8, 1, 1, 1, 1, 1]]
    out = rule(g)
    enc = ga.GridInputMap()
    assert enc.apply(g, 0, 3) == enc.apply(g, 0, 8) and out[0][3] != out[0][8]
    results, _ = ga.answer_grid_task(None, [(g, out)], [g], arm="percept")
    got = results[0]["attempts"][0][0]
    assert got[3] != out[0][3] or got[8] != out[0][8]
    # proved unsolvable (the stop says so), and still taught to the plateau for the answer
    assert 0 < results[0]["passes"] < ga.MAX_PASSES
    assert results[0]["stop"] == "conflict" and results[0]["demo_solved"] is False


def test_r4_planted_reader_reads_identity_on_both_arms(pool):
    """beta fitted by the same delta rule on many random cells reads a held-out grid exactly."""
    rnd = random.Random(2)
    for arm in ga.ARMS:
        reader = ga.GridReader(ga._width(pool, arm))
        cache = {}
        demos = [(g, g) for g in (_grid(rnd, 6, 6) for _ in range(12))]
        rows = []
        for i, o in demos:
            for r in range(6):
                for c in range(6):
                    rows.append(
                        (ga._features(pool, arm, ga.GridInputMap().apply(i, r, c), cache), o[r][c])
                    )
        for _ in range(60):
            for s, y in rows:
                reader.learn(s, y)
        held = _grid(rnd, 4, 5)
        out = ga.answer(reader, pool, held, (4, 5), arm, cache)
        assert out["attempts"][0] == held, arm


def test_r5_determinism(pool):
    demos, t, _ = _task(_recolour, 4, 3)
    a, _ = ga.answer_grid_task(copy.deepcopy(pool), demos, [t])
    b, _ = ga.answer_grid_task(copy.deepcopy(pool), demos, [t])
    assert a == b


def test_r6_learning_off_on_tests(pool):
    demos, t, _ = _task(_recolour, 3, 4)
    reader = ga.GridReader(ga._width(pool, "reservoir"))
    cache = {}
    ga.teach(
        reader, pool, [(ga.check_grid(i), ga.check_grid(o)) for i, o in demos], "reservoir", cache
    )
    before = reader.sha()
    ga.answer(reader, pool, ga.check_grid(t), (3, 3), "reservoir", cache)
    assert reader.sha() == before


def test_r7_live_reservoir_untouched_and_r9_shape():
    """R7 guards answering on the live pool (no copy); a shallow copy would also pass this test
    because reset_carriers rebuilds the copy's kernel (lens B read the deep copy directly)."""
    from snn_data_lake.engine.brain import make_brain

    brain = make_brain(seed=0, persist=False, device="cpu")
    res = brain.reservoir
    before = (res.fingerprint(), res.count, brain._reservoir_ticks, brain._reservoir_fp)
    carriers = {k: np.array(v).copy() for k, v in res.carriers().items()}
    demos, t, _ = _task(_recolour, 2, 5)
    (out,) = brain.answer_grid_task(demos, [t])
    assert out["shape"] == (3, 3) and len(out["attempts"]) == 2
    assert (res.fingerprint(), res.count, brain._reservoir_ticks, brain._reservoir_fp) == before
    for k, v in res.carriers().items():
        assert np.array_equal(np.array(v), carriers[k]), k
    assert brain._grid_percepts > 0
    # R9: one shared output shape (2 x 1) is answered at that shape; mixed shapes are refused
    shared = [([[1, 2], [3, 4]], [[1], [3]]), ([[5, 6, 7]], [[5], [6]])]
    (s,) = brain.answer_grid_task(shared, [[[1, 1, 1]]])
    assert s["shape"] == (2, 1) and len(s["attempts"][0]) == 2
    # same-shape demos, a test of another size: answered at the test's size
    (z,) = brain.answer_grid_task(demos, [[[1, 2, 3, 4]]])
    assert z["shape"] == (1, 4) and len(z["attempts"][0][0]) == 4
    # a shared output larger than the input: the extra cells read outside symbols, demo reproduced
    (w,) = brain.answer_grid_task([([[4]], [[4, 0]])], [[[4]]])
    assert w["shape"] == (1, 2) and w["passes"] < ga.MAX_PASSES
    mixed = [([[1]], [[1, 1]]), ([[2]], [[2, 2, 2]])]
    assert brain.answer_grid_task(mixed, [[[3]]]) == [{"refused": "REFUSED: shape not supported"}]


def test_r8_neuter_changes_the_reservoir_arm(pool):
    demos, t, _ = _task(_recolour, 3, 6)
    reader = ga.GridReader(ga._width(pool, "reservoir"))
    cache = {}
    ga.teach(
        reader, pool, [(ga.check_grid(i), ga.check_grid(o)) for i, o in demos], "reservoir", cache
    )
    a = ga.answer(reader, pool, ga.check_grid(t), (3, 3), "reservoir", cache)
    zero = {k: np.zeros_like(v) for k, v in cache.items()}
    b = ga.answer(reader, pool, ga.check_grid(t), (3, 3), "reservoir", zero)
    assert (a["attempts"], a["confidence"]) != (b["attempts"], b["confidence"])


def test_r11_scan_order_invariance(pool):
    """A cell's reservoir features do not depend on the scan order or on the grid read before: the
    frames of a grid read row-major and in reverse give the same phi per frame. Reachable red: the
    same read without the per-cell carrier reset (the carried form) does depend on the order."""
    g = _grid(random.Random(8), 4, 4)
    enc = ga.GridInputMap()
    frames = [tuple(enc.apply(g, r, c)) for r in range(4) for c in range(4)]

    def read(order, reset):
        p, out = copy.deepcopy(pool), {}
        for f in order:
            if reset:
                p.reset_carriers()
            out[f] = np.asarray(p.percept(np.asarray(f, dtype=np.float64)))
        return out

    fwd, rev = read(frames, True), read(frames[::-1], True)
    assert all(np.array_equal(fwd[f], rev[f]) for f in frames)
    shared, cache = copy.deepcopy(pool), {}  # one pool for the whole reversed scan binds the code
    for f in frames[::-1]:
        ga._features(shared, "reservoir", f, cache)
    assert all(np.array_equal(cache[f], fwd[f]) for f in frames)
    cf, cr = read(frames, False), read(frames[::-1], False)
    assert not all(np.array_equal(cf[f], cr[f]) for f in frames)


def test_r10_attempt_two_moves_the_least_confident_cell(pool):
    demos, t, _ = _task(_recolour, 2, 7)
    (out,), _ = ga.answer_grid_task(copy.deepcopy(pool), demos, [t])
    g1, g2 = out["attempts"]
    diff = [(r, c) for r in range(3) for c in range(3) if g1[r][c] != g2[r][c]]
    conf = out["confidence"]
    weakest = min((conf[r][c], r, c) for r in range(3) for c in range(3))[1:]
    assert diff == [weakest]


def test_tie_goes_to_first_cell_row_major():
    """An untaught reader scores every colour 0: every cell ties at confidence 0.1."""
    reader = ga.GridReader(64)
    out = ga.answer(reader, None, ((1, 2), (3, 4)), (2, 2), "percept", {})
    assert out["attempts"][0] == [[0, 0], [0, 0]]
    assert out["attempts"][1] == [[1, 0], [0, 0]]


def test_teach_stops_at_the_solved_predicate():
    demos = [([[1, 2]], [[4, 5]])]
    results, frames = ga.answer_grid_task(None, demos, [[[1, 2]]], arm="percept")
    assert results[0]["passes"] < ga.MAX_PASSES and frames == 0
    assert results[0]["demo_solved"] is True and results[0]["stop"] == "solved"
    assert results[0]["attempts"][0] == [[4, 5]]


def test_unknown_arm_and_empty_demos_refused(pool):
    with pytest.raises(ga.GridRefused):
        ga.answer_grid_task(pool, [([[1]], [[1]])], [[[1]]], arm="direct")
    with pytest.raises(ga.GridRefused):
        ga.answer_grid_task(pool, [], [[[1]]])


def test_arc_score_bare_engine_flag_refused(capsys):
    mod = _arc_score()
    assert mod.main(["evaluation", "--engine"]) == 2


def test_arc_score_engine_refuses_evaluation_without_prereg(tmp_path):
    mod = _arc_score()
    (tmp_path / "evaluation").mkdir()
    assert mod.main(["evaluation", "--engine", str(tmp_path / "h"), "--data", str(tmp_path)]) == 2
    missing = str(tmp_path / "none.md")
    argv = [
        "evaluation",
        "--engine",
        str(tmp_path / "h"),
        "--data",
        str(tmp_path),
        "--prereg",
        missing,
    ]
    assert mod.main(argv) == 2


def _arc_score():
    import importlib.util
    import pathlib

    path = pathlib.Path(__file__).resolve().parents[1] / "tools" / "arc_score.py"
    spec = importlib.util.spec_from_file_location("arc_score_under_test", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_arc_score_engine_line_names_the_feature_schema(tmp_path, monkeypatch, capsys):
    """Lens fold H1: an engine score is read under one reservoir-arm input; its line says which."""
    from snn_data_lake.engine import brain

    mod = _arc_score()
    monkeypatch.setenv("NORD_HOME", str(tmp_path / "h"))  # restored after: main sets both
    monkeypatch.setenv("SNDL_LIVE_HOME_GUARD", "1")
    monkeypatch.setattr(brain, "make_brain", lambda **kw: None)  # an empty split asks no brain
    (tmp_path / "training").mkdir()
    argv = ["training", "--engine", str(tmp_path / "h"), "--data", str(tmp_path)]
    assert mod.main(argv) == 0
    line = capsys.readouterr().out.splitlines()[0]
    assert line.startswith("engine split=training") and f"features={ga.FEATURE_SCHEMA}" in line


def test_arc_score_engine_solver_reaches_reservoir_only():
    mod = _arc_score()
    calls = []

    class _Brain:
        def answer_grid_task(self, demos, tests, arm="reservoir", carry=True):
            calls.append((arm, carry))
            return [{"refused": "REFUSED: shape not supported"}]

    assert mod.engine_solver(_Brain())([([[1]], [[1]])], [[1]]) == []
    assert calls == [("reservoir", False)]  # the CLEAN arm: nothing carried
