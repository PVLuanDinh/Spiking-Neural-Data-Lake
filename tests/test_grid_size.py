"""Size rule v2 reds (S1-S9) for readout/grid_answer.py: design grid-size-DESIGN-1221.md section 7.

Fixtures are toy grids that only test that the code does what it says; nothing here is an ARC task.
No brain is built: the percept arm needs no pool, the reservoir arm reads a copy of one pool.
"""

import copy
import itertools
import json

import pytest

from snn_data_lake.engine.brain import make_reservoir
from snn_data_lake.readout import grid_answer as ga

BIND = {"schema": "test", "n": 256}


@pytest.fixture(scope="module")
def pool():
    return make_reservoir(0)


def _same(g):
    return [list(row) for row in g]


def _crop22(g):
    return [list(row[:2]) for row in g[:2]]


def _transpose(g):
    return [list(col) for col in zip(*g, strict=True)]


def _up(a, b):
    return lambda g: [[g[r // a][c // b] for c in range(b * len(g[0]))] for r in range(a * len(g))]


def _tile(a, b):
    return lambda g: [
        [g[r % len(g)][c % len(g[0])] for c in range(b * len(g[0]))] for r in range(a * len(g))
    ]


def _down(a, b):
    return lambda g: [[g[r * a][c * b] for c in range(len(g[0]) // b)] for r in range(len(g) // a)]


IN = [[[1, 2], [3, 4]], [[5, 6, 7]]]  # two demo inputs of different shapes (2 x 2, 1 x 3)
TEST = [[8, 9], [1, 2], [3, 4]]
BLOCKS = [
    [1, 2, 3, 4],
    [5, 6, 7, 8],
    [9, 1, 2, 3],
    [4, 5, 6, 7],
    [8, 9, 1, 2],
    [3, 4, 5, 6],
]  # 6 x 4
# label -> (demo inputs, test input, the rule read through its own map); each output copies the
# input cell the rule's map names, so a reader that copies the cell it reads answers every grid
FIXTURES = {
    "same": (IN, TEST, _same),
    "constant 2x2": ([[[1, 2, 3], [4, 5, 6]], [[7, 8], [9, 1], [2, 3]]], TEST, _crop22),
    "transpose": ([[[1, 2, 3], [4, 5, 6]], [[7, 8, 9]]], TEST, _transpose),
    "scale_up 2x3": (IN, TEST, _up(2, 3)),
    "tile 2x3": (IN, TEST, _tile(2, 3)),
    "scale_down 2x2": ([_up(2, 2)(g) for g in IN], BLOCKS, _down(2, 2)),
}
NEW = ["transpose", "scale_up 2x3", "tile 2x3", "scale_down 2x2"]


def _demos(label):
    ins, _, rule = FIXTURES[label]
    return [(ga.check_grid(i), ga.check_grid(rule(i))) for i in ins]


def _copier():
    """A planted reader on the percept arm that answers the colour of the cell it reads (no
    learning): beta maps the frame's own-cell line k to colour k."""
    reader = ga.GridReader(ga.WIDTH)
    for k in range(ga.COLOURS):
        reader.beta[k, k] = 1.0
    return reader


def _shape(g):
    return len(g), len(g[0])


def _read(reader, grid, shape, rule):
    return ga.answer(reader, None, ga.check_grid(grid), shape, "percept", {}, rule)["attempts"][0]


@pytest.mark.parametrize("label", list(FIXTURES))
def test_s1_each_rule_is_chosen_on_its_own_fixture(label):
    _, t, rule = FIXTURES[label]
    demos = _demos(label)
    assert ga._label(ga.size_rule(demos)) == label
    (out,), _ = ga.answer_grid_task(None, demos, [t], arm="percept")
    assert out["size_rule"] == label and out["shape"] == _shape(rule(t))


@pytest.mark.parametrize("label", list(FIXTURES))
def test_s2_each_rule_reads_through_its_own_map(label):
    _, t, rule = FIXTURES[label]
    demos = _demos(label)
    chosen, copier = ga.size_rule(demos), _copier()
    for i, o in demos:  # the copier reproduces every demo through the chosen map
        assert _read(copier, i, _shape(o), chosen) == [list(row) for row in o]
    shape = ga.answer_shape(demos, ga.check_grid(t), chosen)
    assert _read(copier, t, shape, chosen) == rule(t)
    if label in NEW:  # read through the identity map instead, the same reader answers wrong
        assert _read(copier, t, shape, ga.SAME) != rule(t)


S3_IN = [[[1, 2], [3, 4]], [[2, 1, 4]], [[4, 3], [2, 1], [1, 3]], [[3, 4, 1, 2]]]
S3_TEST = [[2, 4], [1, 3]]


def test_s3_a_scaled_task_is_solved_through_its_map_and_not_through_the_identity():
    rule = _up(2, 3)
    demos = [(ga.check_grid(i), ga.check_grid(rule(i))) for i in S3_IN]
    (out,), _ = ga.answer_grid_task(None, demos, [S3_TEST], arm="percept")
    assert out["size_rule"] == "scale_up 2x3" and out["demo_solved"] is True
    assert out["attempts"][0] == rule(S3_TEST)
    # the same task taught and answered through the identity map: the demos refute that map, so
    # no reader reproduces them, and the answer is wrong
    assert ga._refuted(ga.SAME, demos)
    reader = ga.GridReader(ga.WIDTH)
    passes, solved = ga.teach(reader, None, demos, "percept", {}, ga.SAME)
    assert (passes, solved) == (ga.MAX_PASSES, False)
    assert _read(reader, S3_TEST, out["shape"], ga.SAME) != rule(S3_TEST)


def test_s4_the_demos_contents_choose_between_scale_up_and_tile():
    tiled, scaled = _demos("tile 2x3"), _demos("scale_up 2x3")
    up, tile = ("scale_up", 2, 3), ("tile", 2, 3)
    assert ga._refuted(up, tiled) and not ga._refuted(tile, tiled)
    assert ga._refuted(tile, scaled) and not ga._refuted(up, scaled)
    # both refuted: the first map of the pair (the shape is still answered)
    both = tiled + [
        (ga.check_grid([[1, 2]]), ga.check_grid([[1, 2, 2, 1, 1, 2], [2, 1, 1, 2, 1, 1]]))
    ]
    assert ga._refuted(up, both) and ga._refuted(tile, both)
    assert ga.size_rule(both) == up


def test_s5_order_when_two_rules_both_fit():
    # every demo input one shape, a x2 scaled output: constant and scale_up both give every demo
    # its shape; constant is first, so a 3 x 3 test is answered 4 x 4, not 6 x 6
    one_shape = [
        (ga.check_grid(g), ga.check_grid(_up(2, 2)(g)))
        for g in ([[1, 2], [3, 4]], [[5, 6], [7, 8]])
    ]
    assert ga.size_rule(one_shape) == ("constant", 4, 4)
    assert ga.answer_shape(one_shape, ga.check_grid([[1] * 3] * 3)) == (4, 4)
    # 2 x 3 -> 3 x 2 throughout: constant and transpose both fit; constant first
    swapped = [
        (ga.check_grid(g), ga.check_grid(_transpose(g)))
        for g in ([[1, 2, 3], [4, 5, 6]], [[7, 8, 9], [1, 2, 3]])
    ]
    assert ga.size_rule(swapped) == ("constant", 3, 2)
    # one-colour inputs of two shapes: neither scale_up's nor tile's map is refuted; scale_up is
    # first, and its map is the one read
    plain = [(ga.check_grid(g), ga.check_grid(_up(2, 2)(g))) for g in ([[5, 5]], [[3], [3]], [[7]])]
    up = ("scale_up", 2, 2)
    assert not ga._refuted(up, plain) and not ga._refuted(("tile", 2, 2), plain)
    assert ga.size_rule(plain) == up
    t = [[1, 2], [3, 4]]
    assert _read(_copier(), t, (4, 4), ga.size_rule(plain)) == _up(2, 2)(t) != _tile(2, 2)(t)


def test_s6_shape_mismatch_still_refused(pool):
    refused = {"refused": "REFUSED: shape not supported"}
    mixed = [([[1]], [[1, 1]]), ([[2]], [[2, 2, 2]])]  # v1's mixed case
    two_scales = [([[1]], [[1, 1], [1, 1]]), ([[2, 3]], [[2, 2, 2, 3, 3, 3]] * 3)]  # x2, then x3
    for demos in (mixed, two_scales):
        with pytest.raises(ga.GridRefused, match="shape not supported"):
            ga.size_rule([(ga.check_grid(i), ga.check_grid(o)) for i, o in demos])
        held = ga.HeldSet()
        out, frames = ga.answer_grid_task(
            copy.deepcopy(pool), demos, [[[3]], [[4, 5]]], held=held, binding=BIND
        )
        assert out == [refused, refused] and frames == 0 and held.readers == []
    # the rule applies but one test's shape is not a grid: that test alone is refused
    up = [(i, _up(2, 2)(i)) for i in IN]
    out, _ = ga.answer_grid_task(None, up, [[[1] * 16] * 2, [[1, 2]]], arm="percept")
    assert out[0] == refused and out[1]["shape"] == (2, 4)  # 4 x 32 is past 30 a side
    down = [(_up(2, 2)(i), i) for i in IN]
    out, _ = ga.answer_grid_task(None, down, [[[1, 2, 3]] * 2, [[1, 2]] * 2], arm="percept")
    assert out[0] == refused and out[1]["shape"] == (1, 1)  # 3 wide does not halve


def _v1(demos, t):
    """Shape rule v1 as built at cc10dd56 (grid-io-DESIGN-1215.md section 3)."""
    if all(len(o) == len(i) and len(o[0]) == len(i[0]) for i, o in demos):
        return len(t), len(t[0])
    shapes = {(len(o), len(o[0])) for _, o in demos}
    return shapes.pop() if len(shapes) == 1 else None


def test_s7_r9_unchanged_wherever_v1_answered():
    """Every task of one or two demos with inputs up to 3 x 3 and outputs up to 4 x 4, and every
    test up to 3 x 3: where v1 gave a shape, v2 gives the same shape through the identity map."""

    def grid(h, w):
        return tuple((0,) * w for _ in range(h))

    ins = [grid(h, w) for h in range(1, 4) for w in range(1, 4)]
    outs = [grid(h, w) for h in range(1, 5) for w in range(1, 5)]
    pairs = list(itertools.product(ins, outs))
    answered = 0
    for n in (1, 2):
        for demos in itertools.product(pairs, repeat=n):
            want = {_shape(t): _v1(demos, t) for t in ins}
            if all(v is None for v in want.values()):
                continue
            rule = ga.size_rule(demos)
            assert rule[0] in ("same", "constant"), (demos, rule)
            for t in ins:
                assert ga.answer_shape(demos, t, rule) == want[_shape(t)], (demos, t)
                answered += 1
    assert answered > 10000


@pytest.mark.parametrize("label", NEW)
def test_s8_determinism_and_demo_order(pool, label):
    _, t, _ = FIXTURES[label]
    demos = _demos(label)
    assert ga.size_rule(demos[::-1]) == ga.size_rule(demos)  # the demos' order changes nothing
    a, fa = ga.answer_grid_task(copy.deepcopy(pool), demos, [t])
    b, fb = ga.answer_grid_task(copy.deepcopy(pool), demos, [t])
    assert (a, fa) == (b, fb) and a[0]["size_rule"] == label


def test_s9_the_held_set_loop_keeps_and_selects_a_scaled_task(pool):
    held = ga.HeldSet()
    demos, t = _demos("scale_up 2x3"), FIXTURES["scale_up 2x3"][1]
    (first,), _ = ga.answer_grid_task(copy.deepcopy(pool), demos, [t], held=held, binding=BIND)
    assert first["size_rule"] == "scale_up 2x3" and first["start"] == "zero"
    assert first["demo_solved"] is True and first["kept"] == 0
    before = json.dumps(held.readers)
    (second,), _ = ga.answer_grid_task(copy.deepcopy(pool), demos, [t], held=held, binding=BIND)
    assert second["start"] == "selected 0" and second["passes"] == 0 and second["kept"] is None
    assert second["attempts"] == first["attempts"] and json.dumps(held.readers) == before
    assert held.uses == [{"task": ga.demo_digest(demos), "reader": 0}]
