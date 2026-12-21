"""GA / GB (plan rows T143 / T144): the brain reads a colour grid and answers with a grid.

Design: specs/022-unified-brain-arc/evidence/grid-io-DESIGN-1215.md (r2, lenses folded).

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
cell in row-major order on a tie; a colour tie goes to the lower colour). Shape v2
(grid-size-DESIGN-1221.md): the first of an ordered list of size rules (same, constant,
transpose, scale_up, tile, scale_down) that gives every demo output its shape, else refused; the
reader is taught and answers through that rule's cell map (the input cell each output cell reads).
scale_up and tile share one shape, so the demos' contents choose between them.

The work runs on a pool the caller hands in; Brain.answer_grid_task hands in a copy of its own reservoir,
so answering leaves the live brain unchanged (no trace in the lake: test-time scratch, P4b owed).
"""

import hashlib
import json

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


#: GB's size rules v2, tried in this order (grid-size-DESIGN-1221.md section 2). A rule is named
#: by its cell map; the two in one group give every input one shape: the demos' contents choose.
SIZE_RULES = (("same",), ("constant",), ("transpose",), ("scale_up", "tile"), ("scale_down",))
SAME = ("same", 1, 1)  # (map, a, b); v1's map: output cell (r, c) reads input cell (r, c)


def _label(rule):
    name, a, b = rule
    return name if name in ("same", "transpose") else f"{name} {a}x{b}"


def _integers(name, i, o):
    """The rule's a, b read off one demo (in, out); 0 where a side does not divide."""
    if name == "constant":
        return len(o), len(o[0])
    if name in ("scale_up", "tile"):
        return len(o) // len(i), len(o[0]) // len(i[0])
    if name == "scale_down":
        return len(i) // len(o), len(i[0]) // len(o[0])
    return 1, 1


def _out_shape(rule, h, w):
    """The output shape `rule` gives an h x w input, or None (scale_down: a side not divisible)."""
    name, a, b = rule
    if name == "same":
        return h, w
    if name == "constant":
        return a, b
    if name == "transpose":
        return w, h
    if name in ("scale_up", "tile"):
        return a * h, b * w
    return (h // a, w // b) if h % a == 0 and w % b == 0 else None  # scale_down


def _reads(rule, grid, r, c):
    """The input cell that output cell (r, c) reads through `rule`'s cell map."""
    name, a, b = rule
    if name == "transpose":
        return c, r
    if name == "scale_up":
        return r // a, c // b
    if name == "tile":
        return r % len(grid), c % len(grid[0])
    if name == "scale_down":
        return r * a, c * b  # the top-left cell of its a x b block
    return r, c  # same, constant: past the input's edge every place reads OUTSIDE


def _refuted(rule, demos):
    """True when two demo output cells read one frame through `rule`'s map but are taught different
    colours: no reader can answer both, its features being a function of the frame alone (R11)."""
    enc, taught = GridInputMap(), {}
    for i, o in demos:
        for r, c in _cells((len(o), len(o[0]))):
            if taught.setdefault(tuple(enc.apply(i, *_reads(rule, i, r, c))), o[r][c]) != o[r][c]:
                return True
    return False


def size_rule(demos):
    """GB's size rule v2: (map, a, b) of the first group in SIZE_RULES whose shape, with a, b read
    off demo 1, is every demo output's shape; in that group, the first map the demos do not refute
    (else its first). No group: GridRefused('shape not supported')."""
    for group in SIZE_RULES:
        a, b = _integers(group[0], *demos[0])
        if min(a, b) < 1 or any(
            _out_shape((group[0], a, b), len(i), len(i[0])) != (len(o), len(o[0])) for i, o in demos
        ):
            continue
        rules = [(name, a, b) for name in group]
        if len(rules) > 1:  # one shape, two maps: the demos' contents choose
            rules = [rule for rule in rules if not _refuted(rule, demos)] or rules
        return rules[0]
    raise GridRefused("REFUSED: shape not supported")


def answer_shape(demos, test_input, rule=None):
    """The shape the task's size rule (size_rule(demos) unless given) gives `test_input`; a shape
    that is not whole or is past MAX_SIDE a side is GridRefused('shape not supported')."""
    rule = size_rule(demos) if rule is None else rule
    shape = _out_shape(rule, len(test_input), len(test_input[0]))
    if shape is None or max(shape) > MAX_SIDE:
        raise GridRefused("REFUSED: shape not supported")
    return shape


def _cells(shape):
    return [(r, c) for r in range(shape[0]) for c in range(shape[1])]


def _demo_rows(pool, demos, arm, cache, rule=SAME):
    """[(features, taught colour)] for every demo output cell, row-major, demo by demo, each read at
    the input cell `rule`'s map names."""
    enc = GridInputMap()
    return [
        (_features(pool, arm, enc.apply(i, *_reads(rule, i, r, c)), cache), o[r][c])
        for i, o in demos
        for r, c in _cells((len(o), len(o[0])))
    ]


def _reproduced(reader, rows):
    """How many of `rows` the reader answers with the taught colour (learning off)."""
    return sum(int(torch.argmax(reader.scores(s))) == colour for s, colour in rows)


def _teach_rows(reader, rows):
    for p in range(1, MAX_PASSES + 1):
        for s, colour in rows:
            reader.learn(s, colour)
        if _reproduced(reader, rows) == len(rows):
            return p, True
    return MAX_PASSES, False


def teach(reader, pool, demos, arm, cache, rule=SAME):
    """Teach the demos (read through `rule`'s map) until every demo output is reproduced, else
    MAX_PASSES. Returns (passes run, whether every demo output is reproduced)."""
    return _teach_rows(reader, _demo_rows(pool, demos, arm, cache, rule))


def answer(reader, pool, test_input, shape, arm, cache, rule=SAME):
    """Read one test input through `rule`'s map with learning off: {"attempts": [g1, g2],
    "confidence": rows of floats}."""
    enc = GridInputMap()
    g1 = [[0] * shape[1] for _ in range(shape[0])]
    conf = [[0.0] * shape[1] for _ in range(shape[0])]
    second, weakest = {}, None
    for r, c in _cells(shape):
        frame = enc.apply(test_input, *_reads(rule, test_input, r, c))
        p = torch.softmax(reader.scores(_features(pool, arm, frame, cache)), 0)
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


HELD_SCHEMA = "grid.held.v1"
_READER_KEYS = {
    "index",
    "shape",
    "beta_hex",
    "sha256",
    "binding",
    "demo_digest",
    "passes",
    "start",
    "loo",
    "sham",
}


def _beta_bytes(beta):
    return np.ascontiguousarray(beta.numpy(), dtype="<f4").tobytes()


def demo_digest(demos):
    """sha256 of the canonical JSON of the demo pairs (what a held reader was solved on)."""
    canon = [[[list(row) for row in i], [list(row) for row in o]] for i, o in demos]
    return hashlib.sha256(json.dumps(canon, separators=(",", ":")).encode()).hexdigest()


def _reader_from(rec):
    """The GridReader a held record carries, or GridRefused naming what is wrong (sha, shape, keys)."""
    if type(rec) is not dict or set(rec) != _READER_KEYS or type(rec["binding"]) is not dict:
        raise GridRefused("REFUSED: malformed held reader record")
    w, m = rec["shape"]
    raw = bytes.fromhex(rec["beta_hex"])
    if m != COLOURS or len(raw) != w * m * 4:
        raise GridRefused(f"REFUSED: held reader {rec['index']} has the wrong shape")
    if hashlib.sha256(raw).hexdigest() != rec["sha256"]:
        raise GridRefused(f"REFUSED: held reader {rec['index']} sha256 mismatch")
    reader = GridReader(w)
    reader.beta = torch.from_numpy(np.frombuffer(raw, dtype="<f4").reshape(w, m).astype(np.float32))
    return reader


class HeldSet:
    """GD (T146): the readers of grid tasks the brain solved, in the order it solved them, and the use
    records of select hits. A record is never moved: select reads it, a warm start clones it, and the
    readers list only grows. `sham_seed` (the SHAM control arm only) replaces each kept beta by a seeded
    random beta of the same norm."""

    def __init__(self, sham_seed=None):
        self.readers = []  # records (dicts), index order
        self.uses = []  # {"task": demo digest, "reader": index}
        self.next_index = 0
        self.sham_seed = sham_seed

    def record(self):
        return {
            "schema": HELD_SCHEMA,
            "next_index": self.next_index,
            "readers": self.readers,
            "uses": self.uses,
        }

    @classmethod
    def from_record(cls, rec):
        """(held, refused reader records). A record that is not a held set raises GridRefused."""
        if type(rec) is not dict or rec.get("schema") != HELD_SCHEMA:
            raise GridRefused("REFUSED: not a held grid reader record")
        if type(rec.get("readers")) is not list or type(rec.get("uses")) is not list:
            raise GridRefused("REFUSED: malformed held grid reader record")
        held, refused = cls(), []
        for r in rec["readers"]:
            try:
                _reader_from(r)
                held.readers.append(r)
            except Exception:  # one bad reader is refused by itself; the rest of H loads
                refused.append(r)
        held.uses = list(rec["uses"])
        indexes = [  # refused readers' indexes too, so no new reader reuses one
            r["index"]
            for r in held.readers + refused
            if type(r) is dict and type(r.get("index")) is int
        ]
        held.next_index = max([int(rec.get("next_index", 0))] + [i + 1 for i in indexes])
        return held, refused

    def bound(self, binding):
        """([(index, reader)] learned on this reservoir binding, count of held readers that are not)."""
        out = [(r["index"], _reader_from(r)) for r in self.readers if r["binding"] == binding]
        return out, len(self.readers) - len(out)

    def keep(self, reader, binding, digest, passes, start, loo):
        index = self.next_index
        beta = reader.beta
        if self.sham_seed is not None:
            rng = np.random.default_rng([int(self.sham_seed), index])
            fake = torch.from_numpy(rng.standard_normal(tuple(beta.shape)).astype(np.float32))
            norm = float(torch.linalg.norm(beta))
            beta = (
                fake * (norm / float(torch.linalg.norm(fake))) if norm else torch.zeros_like(beta)
            )
        raw = _beta_bytes(beta)
        self.readers.append(
            {
                "index": index,
                "shape": list(beta.shape),
                "beta_hex": raw.hex(),
                "sha256": hashlib.sha256(raw).hexdigest(),
                "binding": binding,
                "demo_digest": digest,
                "passes": passes,
                "start": start,
                "loo": loo,
                "sham": self.sham_seed is not None,
            }
        )
        self.next_index += 1
        return index


def _leave_one_out(start_beta, demo_rows):
    """Refit from the same start on all demos but one, read the left-out one: {"exact", "of"} or None."""
    if len(demo_rows) < 2:
        return None
    exact = 0
    for j, left in enumerate(demo_rows):
        reader = GridReader(start_beta.shape[0])
        reader.beta = start_beta.clone()
        _teach_rows(reader, [row for k, rows in enumerate(demo_rows) if k != j for row in rows])
        exact += _reproduced(reader, left) == len(left)
    return {"exact": exact, "of": len(demo_rows)}


def _solve(pool, demos, arm, cache, width, held, binding, rule=SAME):
    """GD's loop (select, refine, keep) or, with no held set, a fresh reader taught from zero, on
    the demos read through `rule`'s map. Returns (reader, passes, solved, info)."""
    demo_rows = [_demo_rows(pool, [d], arm, cache, rule) for d in demos]
    rows = [row for rs in demo_rows for row in rs]
    if held is None:
        reader = GridReader(width)
        passes, solved = _teach_rows(reader, rows)
        return reader, passes, solved, {"start": "zero"}
    bound, unbound = held.bound(binding)
    info = {"held": len(held.readers), "unbound": unbound, "kept": None}
    digest = demo_digest(demos)
    counts = [(_reproduced(r, rows), i, r) for i, r in bound]  # index order
    for count, i, r in counts:  # SELECT: the earliest held reader that reproduces every demo cell
        if count == len(rows):
            held.uses.append({"task": digest, "reader": i})
            return r, 0, True, dict(info, start=f"selected {i}", demo_cells=len(rows))
    best = max(counts, key=lambda t: (t[0], -t[1]), default=None)  # REFINE: best count, earliest
    reader = GridReader(width)
    start = "zero"
    if best is not None and best[0] > 0:
        reader.beta = best[
            2
        ].beta.clone()  # a copy: learn moves beta in place, H's reader never moves
        start = f"refined from {best[1]}"
    start_beta = reader.beta.clone()
    passes, solved = _teach_rows(reader, rows)
    if solved:  # KEEP: only a reader that reproduces the demos, chosen by the brain's own check
        loo = _leave_one_out(start_beta, demo_rows)
        info["kept"] = held.keep(reader, binding, digest, passes, start, loo)
    return reader, passes, solved, dict(info, start=start, demo_cells=len(rows))


def answer_grid_task(pool, demos, tests, arm="reservoir", held=None, binding=None):
    """Answer each grid in `tests` from `demos` [(in, out), ...].

    With no held set: a fresh reader taught from zero (FRESH / CLEAN). With `held` (a HeldSet; reservoir arm
    only) and `binding` (the reservoir binding the readers are learned on): GD's select / refine / keep loop
    (design grid-engine-route-DESIGN-1215.md r1). Returns (results, frames): one dict per test input
    ({"attempts", "confidence", "shape", "size_rule", "passes", "demo_solved", "start", ...} or
    {"refused": reason}) and the number of distinct frames read. Drives `pool` (hand in a copy).
    If every test is refused, nothing is taught and nothing is kept."""
    if arm not in ARMS:
        raise GridRefused(f"REFUSED: unknown arm {arm!r}")
    if held is not None and (arm != "reservoir" or type(binding) is not dict):
        raise GridRefused("REFUSED: a held set needs the reservoir arm and its binding")
    if type(demos) not in (list, tuple) or not demos:
        raise GridRefused("REFUSED: at least one demo pair")
    demos = [(check_grid(i), check_grid(o)) for i, o in demos]
    tests = [check_grid(t) for t in tests]
    cache = {}
    width = WIDTH if arm == "percept" else pool.n
    solved_by = None
    results = []
    for t in tests:
        try:
            rule = size_rule(demos)  # from the demos alone: the same rule for every test
            shape = answer_shape(demos, t, rule)
        except GridRefused as exc:
            results.append({"refused": str(exc)})
            continue
        if solved_by is None:
            solved_by = _solve(pool, demos, arm, cache, width, held, binding, rule)
        reader, passes, solved, info = solved_by
        out = answer(reader, pool, t, shape, arm, cache, rule)
        out.update(info, shape=shape, size_rule=_label(rule), passes=passes, demo_solved=solved)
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
    # size rule v2: the demos refute scale_up's map, so a tile task is read through tile's map
    tiled = [(((1, 2),), ((1, 2, 1, 2),)), (((3,), (4,)), ((3, 3), (4, 4)))]
    rule = size_rule(tiled)
    copier = GridReader(WIDTH)
    for k in range(COLOURS):
        copier.beta[k, k] = 1.0  # answers the colour of the cell it reads
    got = answer(copier, None, ((5, 6),), (1, 4), "percept", {}, rule)["attempts"][0]
    assert rule == ("tile", 1, 2) and got == [[5, 6, 5, 6]], (rule, got)
    assert answer(copier, None, ((5, 6),), (1, 4), "percept", {})["attempts"][0] != got
    print(
        f"grid_answer self-check OK: lossless frame on 12 cells, ragged grid refused, answering left "
        f"beta {before[:12]} unchanged, zeroed reservoir changed the answer, a tile task read "
        f"through the {_label(rule)} map"
    )


if __name__ == "__main__":
    main()
