"""GA / GB (plan rows T143 / T144): the brain reads a colour grid and answers with a grid.

Design: specs/022-unified-brain-arc/evidence/grid-io-DESIGN-1215.md (r2, lenses folded).

READ (GA). A grid is rows of ints 0-9, rectangular, 1..30 x 1..30. The brain reads it one percept per cell,
row-major. A cell's frame is a one-hot over 5 places (the cell, up, down, left, right) x 11 symbols
(colours 0-9, 10 = outside the grid): 55 lines, then 9 zero lines, so the frame is the reservoir's 64-wide
input exactly. GridInputMap is the input-map hook's shape (apply / reset / record) under a new schema; it
holds no learned content. Named limit (the bottleneck): diagonals, anything two or more cells away and
absolute position are not in the frame.

ANSWER (GB). GridReader: ten readout neurons (colours 0-9) over the cell's features, trained by the
brain's surviving readout rule OnlineReadout.learn (the normalised delta rule). phi is the
reservoir's response to the frame with its carriers reset before every cell. Ground (design r2, an
engine property, not a benchmark pick): a cell's answer must not depend on the order the cells are
scanned or on which grid was read before (scan-order invariance, red R11); so phi depends only on
the frame and is computed once per distinct frame. What the frame cannot see, carried state cannot
supply either. Arm "reservoir" (the engine claim; design grid-reading-DESIGN-1221.md) reads the
echo-state readout input [1; u/|u|; c/|c|], u the frame and c = phi - mean(phi): a bias line, the
frame and the centred phi, each at unit norm. Arm "percept" is a control that reads the frame
itself; arm "phi" is a control that reads phi alone (the reservoir arm before 1221). Teaching stops
at the first pass that reproduces every demo output ("solved"), else once the count of reproduced
demo cells has not risen above its own best for PATIENCE passes ("plateau"), else at MAX_PASSES
("cap", a resource cap). Answering never learns.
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
MAX_PASSES = 40  # a resource cap, not the budget (design 1221 s3); P1 debt where it binds
PATIENCE = 2  # flat passes before the plateau stop: one re-teach per broken cell (design 1221 s3)
ARMS = ("reservoir", "percept", "phi")
#: The reservoir arm's reader input, part of the binding a held reader is read under (design 1221).
FEATURE_SCHEMA = "grid.read.bias-frame-cphi.unit.v1"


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


def _width(pool, arm):
    """The reader's width on `arm`: 64 (percept), n (phi) or 1 + 64 + n (reservoir)."""
    return WIDTH if arm == "percept" else pool.n + (1 + WIDTH if arm == "reservoir" else 0)


def _features(pool, arm, frame, cache):
    """The reader's input for one frame: the frame itself (percept arm), the reservoir's phi with
    its carriers reset first (phi arm; cached by frame because phi then depends on the frame only),
    or [1; u/|u|; c/|c|] with c = phi - mean(phi) (reservoir arm; a silent c stays zero)."""
    u = np.asarray(frame, dtype=np.float64)
    if arm == "percept":
        return u
    key = tuple(frame)
    if key not in cache:
        pool.reset_carriers()
        cache[key] = np.asarray(pool.percept(u), dtype=np.float64)
    phi = cache[key]
    if arm == "phi":
        return phi
    c = phi - phi.mean()
    norm = float(np.linalg.norm(c))
    return np.concatenate(([1.0], u / np.linalg.norm(u), c / norm if norm else c))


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
    """Pass by pass until every row is reproduced ("solved"), the count has not risen above its best
    for PATIENCE passes ("plateau"), or MAX_PASSES ("cap"). Returns (passes run, stop)."""
    best, flat = -1, 0  # the first pass always rises: there is no count before it
    for p in range(1, MAX_PASSES + 1):
        for s, colour in rows:
            reader.learn(s, colour)
        count = _reproduced(reader, rows)
        if count == len(rows):
            return p, "solved"
        best, flat = (count, 0) if count > best else (best, flat + 1)
        if flat == PATIENCE:
            return p, "plateau"
    return MAX_PASSES, "cap"


def teach(reader, pool, demos, arm, cache, rule=SAME):
    """Teach the demos (read through `rule`'s map) until every demo output is reproduced, the
    plateau, or MAX_PASSES. Returns (passes run, stop: "solved" / "plateau" / "cap")."""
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


HELD_SCHEMA = "grid.held.v2"  # v2: + demos, rebound_from per reader; + superseded, rebind_unsolved
HELD_SCHEMA_V1 = "grid.held.v1"  # PR 108's, read as it is: no marks, no log, readers without demos
_READER_KEYS_V1 = {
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
_READER_KEYS = _READER_KEYS_V1 | {"demos", "rebound_from"}
#: owed 0 (grid-held-rebind-DESIGN-1221.md 3.5): one rebind is one task solve's grid work (select,
#: teach, leave-one-out), the one grid unit a synchronous brain call already does; the night block runs
#: inside one tick, so it does at most that
REBIND_PER_SLEEP = 1


def _beta_bytes(beta):
    return np.ascontiguousarray(beta.numpy(), dtype="<f4").tobytes()


def _canon(demos):
    """The demo pairs as plain nested lists: what a held record stores and `demo_digest` hashes."""
    return [[[list(row) for row in i], [list(row) for row in o]] for i, o in demos]


def demo_digest(demos):
    """sha256 of the canonical JSON of the demo pairs (what a held reader was solved on)."""
    return hashlib.sha256(json.dumps(_canon(demos), separators=(",", ":")).encode()).hexdigest()


def _stored_demos(rec):
    """The demo pairs a held record stores, as checked grids that hash to its demo digest, or
    GridRefused; None when it stores none (kept before demos were stored, or given none): such a
    reader stays valid and cannot be rebound."""
    if rec.get("demos") is None:
        return None
    try:
        demos = [(check_grid(i), check_grid(o)) for i, o in rec["demos"]]
    except (TypeError, ValueError) as exc:  # GridRefused is a ValueError
        raise GridRefused(f"REFUSED: held reader {rec['index']} stores malformed demos") from exc
    if not demos or demo_digest(demos) != rec["demo_digest"]:
        raise GridRefused(f"REFUSED: held reader {rec['index']} demos fail their digest")
    return demos


def _reader_from(rec):
    """The GridReader a held record carries, or GridRefused naming what is wrong (sha, shape, keys).
    A record with grid.held.v1's keys (kept before demos were stored) is valid."""
    if (
        type(rec) is not dict
        or set(rec) not in (_READER_KEYS, _READER_KEYS_V1)
        or type(rec["binding"]) is not dict
        or type(rec.get("rebound_from")) not in (int, type(None))
    ):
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
    random beta of the same norm. Owed 0 and 5 (grid-held-rebind-DESIGN-1221.md): a kept record stores
    its demos, so `rebind` can re-fit it on a changed reservoir; `superseded` marks a rebind an earlier
    live reader already covers (the record stays); `rebind_unsolved` logs rebinds that kept nothing."""

    def __init__(self, sham_seed=None):
        self.readers = []  # records (dicts), index order
        self.uses = []  # {"task": demo digest, "reader": index}
        self.superseded = {}  # index -> the earlier index that reproduces its stored demos
        self.rebind_unsolved = []  # {"reader": index, "binding": the binding it was tried on}
        self.next_index = 0
        self.sham_seed = sham_seed

    def record(self):
        return {
            "schema": HELD_SCHEMA,
            "next_index": self.next_index,
            "readers": self.readers,
            "uses": self.uses,
            "superseded": [[i, by] for i, by in sorted(self.superseded.items())],
            "rebind_unsolved": self.rebind_unsolved,
        }

    @classmethod
    def from_record(cls, rec):
        """(held, refused reader records). A record that is not a held set raises GridRefused. A
        reader whose stored demos fail its digest is refused by itself, like a sha mismatch."""
        if type(rec) is not dict or rec.get("schema") not in (HELD_SCHEMA, HELD_SCHEMA_V1):
            raise GridRefused("REFUSED: not a held grid reader record")
        marks, unsolved = rec.get("superseded", []), rec.get("rebind_unsolved", [])
        if (
            type(rec.get("readers")) is not list
            or type(rec.get("uses")) is not list
            or type(marks) is not list
            or any(
                type(m) is not list or len(m) != 2 or {type(x) for x in m} != {int} for m in marks
            )
            or type(unsolved) is not list
            or any(type(e) is not dict for e in unsolved)
        ):
            raise GridRefused("REFUSED: malformed held grid reader record")
        held, refused = cls(), []
        for r in rec["readers"]:
            try:
                _reader_from(r)
                _stored_demos(r)
                held.readers.append(r)
            except Exception:  # one bad reader is refused by itself; the rest of H loads
                refused.append(r)
        held.uses = list(rec["uses"])
        # every mark kept: one naming a refused reader is inert (bound) and is written back as it was
        held.superseded = {i: by for i, by in marks}
        held.rebind_unsolved = list(unsolved)
        indexes = [  # refused readers' indexes too, so no new reader reuses one
            r["index"]
            for r in held.readers + refused
            if type(r) is dict and type(r.get("index")) is int
        ]
        held.next_index = max([int(rec.get("next_index", 0))] + [i + 1 for i in indexes])
        return held, refused

    def bound(self, binding):
        """([(index, reader)] learned on this reservoir binding, count of held readers that are not).
        A reader marked superseded is left out while the reader that supersedes it is in the list; with
        that one refused or left out itself, the marked reader is used again (a mark never strands a
        task)."""
        on, out, live = [r for r in self.readers if r["binding"] == binding], [], set()
        for r in on:  # index order: a mark names an earlier reader, so that one is decided first
            if self.superseded.get(r["index"]) in live:
                continue
            live.add(r["index"])
            out.append((r["index"], _reader_from(r)))
        return out, len(self.readers) - len(on)

    def keep(self, reader, binding, digest, passes, start, loo, demos=None, rebound_from=None):
        """Append `reader` as a new record and return its index. `demos`, the pairs it reproduces, are
        stored so it can be rebound; they must hash to `digest`. `rebound_from`: the original a rebind
        re-fits."""
        if demos is not None and demo_digest(demos) != digest:
            raise GridRefused("REFUSED: the demos do not hash to the digest kept with them")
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
                "demos": None if demos is None else _canon(demos),
                "rebound_from": rebound_from,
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
    the demos read through `rule`'s map. Returns (reader, passes, stop, info)."""
    demo_rows = [_demo_rows(pool, [d], arm, cache, rule) for d in demos]
    rows = [row for rs in demo_rows for row in rs]
    if held is None:
        reader = GridReader(width)
        passes, stop = _teach_rows(reader, rows)
        return reader, passes, stop, {"start": "zero"}
    bound, unbound = held.bound(binding)
    info = {"held": len(held.readers), "unbound": unbound, "kept": None}
    digest = demo_digest(demos)
    counts = [(_reproduced(r, rows), i, r) for i, r in bound]  # index order
    for count, i, r in counts:  # SELECT: the earliest held reader that reproduces every demo cell
        if count == len(rows):
            held.uses.append({"task": digest, "reader": i})
            return r, 0, "solved", dict(info, start=f"selected {i}", demo_cells=len(rows))
    best = max(counts, key=lambda t: (t[0], -t[1]), default=None)  # REFINE: best count, earliest
    reader = GridReader(width)
    start = "zero"
    if best is not None and best[0] > 0:
        reader.beta = best[
            2
        ].beta.clone()  # a copy: learn moves beta in place, H's reader never moves
        start = f"refined from {best[1]}"
    start_beta = reader.beta.clone()
    passes, stop = _teach_rows(reader, rows)
    if stop == "solved":  # KEEP: only a reader that reproduces the demos (the brain's check)
        loo = _leave_one_out(start_beta, demo_rows)
        info["kept"] = held.keep(reader, binding, digest, passes, start, loo, demos)
    return reader, passes, stop, dict(info, start=start, demo_cells=len(rows))


def rebind(held, pool, binding, limit=None):
    """Owed item 0 (grid-held-rebind-DESIGN-1221.md): re-fit over `pool` (hand in a copy), from their
    stored demos, the held readers kept from a task on another binding, at most `limit` (None: all), in
    index order. A candidate has no rebind on `binding` and no unsolved rebind logged there. Each is
    taught from zero (a fresh reader's path); one that reproduces every stored demo cell is kept with
    `rebound_from` (the original is never touched) and, owed item 5, marked superseded by the earliest
    live reader on `binding` that already reproduces those demos. An unsolved one keeps nothing and is
    logged, never retried on that binding; a refused one (demos fail their digest) costs no teach and
    is not counted. Answering never calls this. Returns (report, distinct frames read)."""
    binding = dict(binding, features=FEATURE_SCHEMA)  # the same binding answering checks
    report = dict(rebound=[], superseded=[], unsolved=[], refused=[], no_demos=[], pending=0)
    done = {r.get("rebound_from") for r in held.readers if r["binding"] == binding}
    done |= {e.get("reader") for e in held.rebind_unsolved if e.get("binding") == binding}
    cache, tried = {}, 0
    for rec in [r for r in held.readers if r.get("rebound_from") is None]:
        if rec["binding"] == binding or rec["index"] in done:
            continue
        try:
            demos = _stored_demos(rec)
        except GridRefused as exc:
            report["refused"].append([rec["index"], str(exc)])
            continue
        if demos is None:
            report["no_demos"].append(rec["index"])
            continue
        if limit is not None and tried >= limit:
            report["pending"] += 1
            continue
        tried += 1
        rule = size_rule(demos)  # the stored task's own size rule, as answering chose it
        demo_rows = [_demo_rows(pool, [d], "reservoir", cache, rule) for d in demos]
        rows = [row for rs in demo_rows for row in rs]
        reader = GridReader(len(rows[0][0]))
        passes, stop = _teach_rows(reader, rows)
        if (
            stop != "solved"
        ):  # KEEP only what reproduces the demos; logged so no night retries it here
            held.rebind_unsolved.append({"reader": rec["index"], "binding": binding})
            report["unsolved"].append(rec["index"])
            continue
        loo = _leave_one_out(torch.zeros_like(reader.beta), demo_rows)
        live = held.bound(binding)[0]  # every live reader on `binding` is earlier than the new one
        new = held.keep(
            reader, binding, rec["demo_digest"], passes, "zero", loo, demos, rec["index"]
        )
        report["rebound"].append([rec["index"], new])
        by = next((i for i, r in live if _reproduced(r, rows) == len(rows)), None)  # a SELECT
        if by is not None:
            held.superseded[new] = by
            report["superseded"].append([new, by])
    return report, len(cache)


def answer_grid_task(pool, demos, tests, arm="reservoir", held=None, binding=None, augment=False):
    """Answer each grid in `tests` from `demos` [(in, out), ...].

    `augment` (default off; grid-augment-DESIGN-1221.md): a task whose own reader does not reproduce
    its demos is answered by the product of its admitted symmetric views (`_answer_with_views`).

    With no held set: a fresh reader taught from zero (FRESH / CLEAN). With `held` (a HeldSet; reservoir arm
    only) and `binding` (the reservoir binding the readers are learned on): GD's select / refine / keep loop
    (design grid-engine-route-DESIGN-1215.md r1); readers are read and kept under the binding plus
    FEATURE_SCHEMA, so a reader learned on another feature is unbound (skipped, counted, never
    deleted). Returns (results, frames): one dict per test input ({"attempts", "confidence",
    "shape", "size_rule", "passes", "demo_solved", "stop", "start", ...} or {"refused": reason})
    and the number of distinct frames read. Drives `pool` (hand in a copy). If every test is
    refused, nothing is taught and nothing is kept."""
    if augment:
        return _answer_with_views(pool, demos, tests, arm, held, binding)
    if arm not in ARMS:
        raise GridRefused(f"REFUSED: unknown arm {arm!r}")
    if held is not None and (arm != "reservoir" or type(binding) is not dict):
        raise GridRefused("REFUSED: a held set needs the reservoir arm and its binding")
    if held is not None:  # the one place a held reader's binding names the feature it reads
        binding = dict(binding, features=FEATURE_SCHEMA)
    if type(demos) not in (list, tuple) or not demos:
        raise GridRefused("REFUSED: at least one demo pair")
    demos = [(check_grid(i), check_grid(o)) for i, o in demos]
    tests = [check_grid(t) for t in tests]
    cache = {}
    width = _width(pool, arm)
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
        reader, passes, stop, info = solved_by
        out = answer(reader, pool, t, shape, arm, cache, rule)
        out.update(
            info,
            shape=shape,
            size_rule=_label(rule),
            passes=passes,
            demo_solved=stop == "solved",
            stop=stop,
        )
        results.append(out)
    return results, len(cache)


# Own-demo views (grid-augment-DESIGN-1221.md): a task read through its 8 symmetric copies, one fresh
# reader each, mapped back and combined by a product of experts; taught only when the task as given
# does not fit its demos (the smallest description first), never kept in the held set.

#: The 8 symmetries of the square (design 3.1: they carry every four-neighbourhood onto one), fixed
#: order. Each maps a grid (rows of anything) to its view; view _INVERSE[v] undoes view v.
VIEWS = (
    ("identity", lambda g: tuple(g)),
    ("rot90", lambda g: tuple(zip(*g[::-1]))),  # clockwise
    ("rot180", lambda g: tuple(tuple(row[::-1]) for row in g[::-1])),
    ("rot270", lambda g: tuple(zip(*g))[::-1]),
    ("flip_lr", lambda g: tuple(tuple(row[::-1]) for row in g)),
    ("flip_ud", lambda g: tuple(g[::-1])),
    ("transpose", lambda g: tuple(zip(*g))),
    ("anti_transpose", lambda g: tuple(zip(*g[::-1]))[::-1]),
)
_INVERSE = (0, 3, 2, 1, 4, 5, 6, 7)


def _view(v, grid):
    return VIEWS[v][1](grid)


def _unview(v, grid):
    return VIEWS[_INVERSE[v]][1](grid)


def _view_readers(pool, demos, arm, cache, views):
    """For each view in `views`: a reader taught from zero (`teach`) on the view's demos, read through
    the view's own size rule (design 3.4). Returns [(view, reader, rule, passes, stop)]."""
    out = []
    for v in views:
        seen = [(_view(v, i), _view(v, o)) for i, o in demos]
        rule = size_rule(seen)
        reader = GridReader(_width(pool, arm))
        out.append((v, reader, rule, *teach(reader, pool, seen, arm, cache, rule)))
    return out


def _log_probs(reader, pool, grid, shape, arm, cache, rule):
    """The reader's log-softmax per output cell (float64 from its float32 scores), learning off."""
    enc = GridInputMap()
    return [
        [
            torch.log_softmax(
                reader.scores(
                    _features(pool, arm, enc.apply(grid, *_reads(rule, grid, r, c)), cache)
                ).double(),
                0,
            ).tolist()
            for c in range(shape[1])
        ]
        for r in range(shape[0])
    ]


def _combine(grids):
    """Product of experts (Hinton 2002): per cell the experts' log-probabilities are summed. Attempt 1 =
    the argmax (a colour tie to the lower colour); confidence = the normalised product's top
    probability; attempt 2 = attempt 1 with its least-confident cell (row-major on ties) set to that
    cell's second colour (`answer`'s rules on the combined ranking)."""
    total = np.sum([np.asarray(g, dtype=np.float64) for g in grids], axis=0)
    shape = total.shape[:2]
    g1 = [[0] * shape[1] for _ in range(shape[0])]
    conf = [[0.0] * shape[1] for _ in range(shape[0])]
    second, weakest = {}, None
    for r, c in _cells(shape):
        s = total[r, c]
        rank = sorted(range(COLOURS), key=lambda k: (-s[k], k))
        g1[r][c], second[r, c] = rank[0], rank[1]
        conf[r][c] = float(1.0 / np.exp(s - s[rank[0]]).sum())
        if weakest is None or conf[r][c] < conf[weakest[0]][weakest[1]]:
            weakest = (r, c)
    g2 = [row[:] for row in g1]
    g2[weakest[0]][weakest[1]] = second[weakest]
    return {"attempts": [g1, g2], "confidence": conf}


def _poe(experts, pool, test_input, arm, cache):
    """Each expert (view, reader, rule) answers its view of `test_input`, learning off; its
    log-probabilities are mapped back onto the task's own canvas, then combined (`_combine`)."""
    grids = []
    for v, reader, rule in experts:
        seen = _view(v, test_input)
        shape = _out_shape(rule, len(seen), len(seen[0]))
        grids.append(_unview(v, _log_probs(reader, pool, seen, shape, arm, cache, rule)))
    return _combine(grids)


def _answer_with_views(pool, demos, tests, arm, held, binding):
    """`answer_grid_task` with `augment` (design sections 1, 5, 6). The task as given is answered as
    without views (GD's loop with a held set). Only if its reader does not reproduce every demo cell
    are the 7 other views taught, each from zero; the admitted ones (their readers reproduce their
    own demos) answer as one product, so `demo_solved` is True (design 4a); none is ever kept. Every
    answered result carries "augment": the candidate chosen, the admitted views, the excluded ones."""
    tests = list(tests)
    results, frames = answer_grid_task(pool, demos, tests, arm, held, binding)
    live = [r for r in results if "refused" not in r]
    chosen, views, excluded = "original", [VIEWS[0][0]], []
    if live and not live[0]["demo_solved"]:  # the smallest description does not fit
        demos, cache = [(check_grid(i), check_grid(o)) for i, o in demos], {}
        taught = _view_readers(pool, demos, arm, cache, range(1, len(VIEWS)))
        experts = [(v, reader, rule) for v, reader, rule, _, stop in taught if stop == "solved"]
        chosen = "views" if experts else "original"
        views = [VIEWS[v][0] for v, _, _ in experts]
        excluded = [VIEWS[0][0]] + [VIEWS[v][0] for v, _, _, _, s in taught if s != "solved"]
        for t, r in zip(tests, results, strict=True):
            if experts and "refused" not in r:
                r.update(_poe(experts, pool, check_grid(t), arm, cache), demo_solved=True)
        frames += len(cache)
    for r in live:
        r["augment"] = {"chosen": chosen, "views": list(views), "excluded": list(excluded)}
    return results, frames


def _views_self_check():
    """One computed verdict (design section 9): a bottom-right crop, which the identity map cannot
    read, is answered by the views that carry the block to the top-left."""
    crop = []  # 9 demos, a Latin square (each block cell shows each colour 1-9 once), then the test
    for a, b, c, d in [tuple((k + j) % 9 + 1 for j in range(4)) for k in range(9)] + [(8, 3, 6, 1)]:
        g = [[0] * 4 for _ in range(4)]
        g[2][2], g[2][3], g[3][2], g[3][3] = a, b, c, d
        crop.append((g, [[a, b], [c, d]]))
    test, truth = crop.pop()
    (off,), _ = answer_grid_task(None, crop, [test], arm="percept")
    (on,), _ = answer_grid_task(None, crop, [test], arm="percept", augment=True)
    assert not off["demo_solved"] and off["attempts"][0] != truth, "the crop fits as given"
    assert on["augment"]["views"] == ["rot180", "anti_transpose"], on["augment"]
    assert on["demo_solved"] and on["attempts"][0] == truth, on["attempts"][0]
    return on["augment"]["views"]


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
    # learning off on tests; the reservoir arm reads phi and the frame (each neuter differs)
    pool = make_reservoir(0)
    demos = [([[v for v in row] for row in g], [[(v + 3) % 10 for v in row] for row in g])]
    reader = GridReader(_width(pool, "reservoir"))
    cache = {}
    teach(reader, copy.deepcopy(pool), demos, "reservoir", cache)
    before = reader.sha()
    a = answer(reader, copy.deepcopy(pool), g, (3, 4), "reservoir", cache)
    assert reader.sha() == before, "answering moved the reader"
    zero = {k: np.zeros_like(v) for k, v in cache.items()}
    b = answer(reader, pool, g, (3, 4), "reservoir", zero)
    assert (a["attempts"], a["confidence"]) != (b["attempts"], b["confidence"]), (
        "phi neuter: no change"
    )
    reader.beta[1 : 1 + WIDTH] = 0.0
    f = answer(reader, pool, g, (3, 4), "reservoir", cache)
    assert (a["attempts"], a["confidence"]) != (f["attempts"], f["confidence"]), (
        "frame neuter: no change"
    )
    # the bottleneck (two cells, one frame, two answers) stops on the plateau, before the cap
    row = [7, 1, 1, 1, 1, 1, 8, 1, 1, 1, 1, 1]
    (r,), _ = answer_grid_task(None, [([row], [row[:2] + row[:-2]])], [[row]], arm="percept")
    assert r["stop"] == "plateau" and r["passes"] < MAX_PASSES, r["stop"]
    # owed 0: a reader kept on one pool is re-fit from its stored demos on another, selected there
    held, other = HeldSet(), make_reservoir(1)
    answer_grid_task(copy.deepcopy(pool), demos, [g], held=held, binding={"pool": 0})
    report, _ = rebind(held, copy.deepcopy(other), {"pool": 1})
    (hit,), _ = answer_grid_task(copy.deepcopy(other), demos, [g], held=held, binding={"pool": 1})
    assert report["rebound"] == [[0, 1]] and hit["start"] == "selected 1", (report, hit["start"])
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
        f"beta {before[:12]} unchanged, zeroed phi and cut frame lines each changed the answer, "
        f"the bottleneck stopped on the plateau at pass {r['passes']}, a held reader rebound on "
        f"another pool was selected there, a tile task read through the {_label(rule)} map"
    )
    views = _views_self_check()
    print(
        f"grid_answer views self-check OK: a crop the identity map cannot read answered by {views}"
    )


if __name__ == "__main__":
    main()
