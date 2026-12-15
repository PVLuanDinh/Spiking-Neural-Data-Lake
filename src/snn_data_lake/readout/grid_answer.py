"""GA / GB (plan rows T143 / T144): the brain reads a colour grid and answers with a grid.

Design: specs/022-unified-brain-arc/evidence/grid-io-DESIGN-1215.md (r1, lenses A + B folded).

READ (GA). A grid is rows of ints 0-9, rectangular, 1..30 x 1..30. The brain reads it one percept per cell,
row-major. A cell's frame is a one-hot over 5 places (the cell, up, down, left, right) x 11 symbols
(colours 0-9, 10 = outside the grid): 55 lines, then 9 zero lines, so the frame is the reservoir's 64-wide
input exactly. GridInputMap is the input-map hook's shape (apply / reset / record) under a new schema; it
holds no learned content. Named limit (the bottleneck): diagonals, anything two or more cells away and
absolute position are not in the frame.

ANSWER (GB). GridReader: ten readout neurons (colours 0-9) over the cell's features, trained by the brain's
surviving readout rule OnlineReadout.learn (the normalised delta rule). Arm "reservoir" (the engine claim)
reads phi, the reservoir's response to the frame with its carriers reset before every cell. Ground (design
r2, an engine property, not a benchmark pick): a cell's answer must not depend on the order the cells are
scanned or on which grid was read before (scan-order invariance, red R11); so phi depends only on the frame
and is computed once per distinct frame. What the frame cannot see, carried state cannot supply either. Arm "percept" is a
control that reads the frame itself. Teaching stops at the first pass that reproduces every demo output,
else at MAX_PASSES (a named P1 debt, owed to P4d's running-baseline budget). Answering never learns.
Attempt 2 = attempt 1 with its least-confident cell set to that cell's second-ranked colour (first such
cell in row-major order on a tie; a colour tie goes to the lower colour). Shape: every demo keeps its
shape -> the test input's shape; else one shared demo output shape -> that shape; else refused.

The work runs on a pool the caller hands in; Brain.answer_grid_task hands in a copy of its own reservoir,
so answering leaves the live brain unchanged (no trace in the lake: test-time scratch, P4b owed).
"""

import hashlib

import numpy as np
import torch

from snn_data_lake.readout.online_readout import OnlineReadout

#: Read statically by `gates/gradient_claim_gate.py`; never imported by it.
GRADIENT_CLAIM = {
    "GridReader.learn": (
        "LOCAL",
        "one cell's update of the grid reader's own ten output synapses from that cell's features and its "
        "taught colour: delegates to OnlineReadout.learn (the delta rule), no hidden error, no transpose.",
    ),
}

SCHEMA = "grid.cell5.v1"
COLOURS = 10
OUTSIDE = 10  # the eleventh symbol: the neighbour lies outside the grid
PLACES = ((0, 0), (-1, 0), (1, 0), (0, -1), (0, 1))  # cell, up, down, left, right
WIDTH = 64  # the reservoir's input width (recurrent_pool.N_IN)
MAX_SIDE = 30
MAX_PASSES = 40  # P1 DEBT (named, not an exception): to become P4d's running-baseline teach budget
ARMS = ("reservoir", "percept")


class GridRefused(ValueError):
    pass


# distinct-from: reasoning/arc_solver.py::_ok -- int-casts every cell, so a bool or a float passes it
def check_grid(grid):
    """Return grid as a tuple of tuples, or raise GridRefused naming what is wrong."""
    if type(grid) not in (list, tuple) or not grid:
        raise GridRefused("REFUSED: a grid is a non-empty list of rows")
    if len(grid) > MAX_SIDE:
        raise GridRefused(f"REFUSED: {len(grid)} rows, at most {MAX_SIDE}")
    rows = []
    for row in grid:
        if type(row) not in (list, tuple) or not row or len(row) > MAX_SIDE:
            raise GridRefused(f"REFUSED: a row is a list of 1..{MAX_SIDE} cells")
        if any(type(v) is not int or not 0 <= v < COLOURS for v in row):
            raise GridRefused("REFUSED: a cell is an int colour 0-9")
        rows.append(tuple(row))
    if any(len(r) != len(rows[0]) for r in rows):
        raise GridRefused("REFUSED: ragged grid")
    return tuple(rows)


def _symbol(grid, r, c):
    return grid[r][c] if 0 <= r < len(grid) and 0 <= c < len(grid[0]) else OUTSIDE


# distinct-from: sensorimotor/eprop_shd.py::EncoderInput -- maps a 700-channel audio frame through a
#   trained or projected matrix; this is a fixed one-hot code with no weights
class GridInputMap:
    """The grid's input map: apply(grid, r, c) -> the 64-wide frame of cell (r, c). The cell may lie
    outside the grid (an output cell the input lacks): every place then reads its symbol, OUTSIDE where
    there is no cell."""

    def reset(self):
        """No state: each frame depends only on the grid and the cell."""

    def record(self):
        return {"schema": SCHEMA}

    def apply(self, grid, r, c):
        u = [0.0] * WIDTH
        for k, (dr, dc) in enumerate(PLACES):
            u[k * (OUTSIDE + 1) + _symbol(grid, r + dr, c + dc)] = 1.0
        return u


def decode_frame(u):
    """Invert apply: the 5 symbols (cell, up, down, left, right). Refuses a frame that is not the code."""
    u = [float(v) for v in u]
    n = len(PLACES) * (OUTSIDE + 1)
    if len(u) != WIDTH or any(v not in (0.0, 1.0) for v in u) or any(u[n:]):
        raise GridRefused("REFUSED: not a grid frame")
    out = []
    for k in range(len(PLACES)):
        block = u[k * (OUTSIDE + 1) : (k + 1) * (OUTSIDE + 1)]
        if sum(block) != 1.0:
            raise GridRefused("REFUSED: not a grid frame")
        out.append(block.index(1.0))
    return tuple(out)


class GridReader:
    """Ten readout neurons over `width` features; beta (width x 10, float32) moves only by learn()."""

    def __init__(self, width):
        self.beta = torch.zeros(int(width), COLOURS, dtype=torch.float32)
        self.m = COLOURS
        self._rule = OnlineReadout("delta")

    def learn(self, s, colour):
        return self._rule.learn(self, s, colour)

    def scores(self, s):
        return torch.as_tensor(np.asarray(s), dtype=torch.float32) @ self.beta

    def sha(self):
        return hashlib.sha256(self.beta.numpy().tobytes()).hexdigest()


def _features(pool, arm, frame, cache):
    """The reader's input for one frame: the frame itself (percept arm) or the reservoir's phi with its
    carriers reset first (reservoir arm), cached by frame because phi then depends on the frame only."""
    if arm == "percept":
        return np.asarray(frame, dtype=np.float64)
    key = tuple(frame)
    if key not in cache:
        pool.reset_carriers()
        cache[key] = np.asarray(pool.percept(np.asarray(frame, dtype=np.float64)), dtype=np.float64)
    return cache[key]


def answer_shape(demos, test_input):
    """GB's shape rule v1, or GridRefused('shape not supported')."""
    if all(len(o) == len(i) and len(o[0]) == len(i[0]) for i, o in demos):
        return len(test_input), len(test_input[0])
    shapes = {(len(o), len(o[0])) for _, o in demos}
    if len(shapes) == 1:
        return shapes.pop()
    raise GridRefused("REFUSED: shape not supported")


def _cells(shape):
    return [(r, c) for r in range(shape[0]) for c in range(shape[1])]


def teach(reader, pool, demos, arm, cache):
    """Teach the demos until every demo output is reproduced, else MAX_PASSES.
    Returns (passes run, whether every demo output is reproduced)."""
    enc = GridInputMap()
    rows = [
        (_features(pool, arm, enc.apply(i, r, c), cache), o[r][c])
        for i, o in demos
        for r, c in _cells((len(o), len(o[0])))
    ]
    for p in range(1, MAX_PASSES + 1):
        for s, colour in rows:
            reader.learn(s, colour)
        if all(int(torch.argmax(reader.scores(s))) == colour for s, colour in rows):
            return p, True
    return MAX_PASSES, False


def answer(reader, pool, test_input, shape, arm, cache):
    """Read one test input with learning off: {"attempts": [g1, g2], "confidence": rows of floats}."""
    enc = GridInputMap()
    g1 = [[0] * shape[1] for _ in range(shape[0])]
    conf = [[0.0] * shape[1] for _ in range(shape[0])]
    second, weakest = {}, None
    for r, c in _cells(shape):
        p = torch.softmax(
            reader.scores(_features(pool, arm, enc.apply(test_input, r, c), cache)), 0
        )
        p = p.tolist()
        rank = sorted(
            range(COLOURS), key=lambda k: (-p[k], k)
        )  # a colour tie goes to the lower colour
        g1[r][c], second[r, c] = rank[0], rank[1]
        conf[r][c] = p[rank[0]]
        if (
            weakest is None or conf[r][c] < conf[weakest[0]][weakest[1]]
        ):  # strict: row-major on ties
            weakest = (r, c)
    g2 = [row[:] for row in g1]
    g2[weakest[0]][weakest[1]] = second[weakest]
    return {"attempts": [g1, g2], "confidence": conf}


def answer_grid_task(pool, demos, tests, arm="reservoir"):
    """Teach a fresh reader on `demos` [(in, out), ...] and answer each grid in `tests`.

    Returns (results, frames): one dict per test input ({"attempts", "confidence", "shape", "passes",
    "demo_solved"} or {"refused": reason}) and the number of distinct frames read. Drives `pool` (hand
    in a copy)."""
    if arm not in ARMS:
        raise GridRefused(f"REFUSED: unknown arm {arm!r}")
    if type(demos) not in (list, tuple) or not demos:
        raise GridRefused("REFUSED: at least one demo pair")
    demos = [(check_grid(i), check_grid(o)) for i, o in demos]
    tests = [check_grid(t) for t in tests]
    cache = {}
    width = WIDTH if arm == "percept" else pool.n
    reader = GridReader(width)
    passes = None
    results = []
    for t in tests:
        try:
            shape = answer_shape(demos, t)
        except GridRefused as exc:
            results.append({"refused": str(exc)})
            continue
        if passes is None:
            passes, solved = teach(reader, pool, demos, arm, cache)
        out = answer(reader, pool, t, shape, arm, cache)
        out.update(shape=shape, passes=passes, demo_solved=solved)
        results.append(out)
    return results, len(cache)


def main():
    import copy
    import random

    from snn_data_lake.engine.brain import make_reservoir

    torch.set_num_threads(1)
    enc = GridInputMap()
    rnd = random.Random(0)
    g = [[rnd.randrange(COLOURS) for _ in range(4)] for _ in range(3)]
    # lossless: every cell's frame decodes to its 5 symbols
    for r, c in _cells((3, 4)):
        want = tuple(_symbol(g, r + dr, c + dc) for dr, dc in PLACES)
        assert decode_frame(enc.apply(g, r, c)) == want, (r, c)
    # refusal reachable
    try:
        check_grid([[1, 2], [3]])
        raise AssertionError("ragged grid accepted")
    except GridRefused:
        pass
    # learning off on tests, both arms answer, and the reservoir arm reads the reservoir (neuter differs)
    pool = make_reservoir(0)
    demos = [([[v for v in row] for row in g], [[(v + 3) % 10 for v in row] for row in g])]
    reader = GridReader(pool.n)
    cache = {}
    teach(reader, copy.deepcopy(pool), demos, "reservoir", cache)
    before = reader.sha()
    a = answer(reader, copy.deepcopy(pool), g, (3, 4), "reservoir", cache)
    assert reader.sha() == before, "answering moved the reader"
    zero = {k: np.zeros_like(v) for k, v in cache.items()}
    b = answer(reader, pool, g, (3, 4), "reservoir", zero)
    assert a["attempts"] != b["attempts"] or a["confidence"] != b["confidence"], (
        "neuter changed nothing"
    )
    print(
        f"grid_answer self-check OK: lossless frame on 12 cells, ragged grid refused, answering left "
        f"beta {before[:12]} unchanged, zeroed reservoir changed the answer"
    )


if __name__ == "__main__":
    main()
