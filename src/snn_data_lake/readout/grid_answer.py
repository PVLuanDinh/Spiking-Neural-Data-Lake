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
frame and the centred phi, each at unit norm. Controls: "frame" reads [1; u/|u|], the reservoir
arm with phi cut (the matched control: reservoir minus frame is what the reservoir adds),
"percept" reads the frame itself and "phi" reads phi alone (the reservoir arm before 1221).
A demo cell is reproduced when its taught colour's score leads every other colour's by MARGIN =
ln(COLOURS - 1), the least lead at which it holds half the softmax whatever the other scores
(grid-margin-DESIGN-1221.md); select, keep, the rebind and the views read that one predicate.
Teaching stops at the first pass that reproduces every demo output ("solved"), else once the margin
deficit (the summed shortfall of the leads below MARGIN, zero exactly when solved) has not fallen
below its own best for PATIENCE passes ("plateau"), else at MAX_PASSES ("cap", a resource cap). When
the demos refute the size rule's map (two demo cells read one frame and need two colours) no reader
can reproduce both: the stop is "conflict" whatever pass it came at, and the reader is still taught
for the answer, to the plateau or the cap (lens folds 2, M1: the proof says only that the demos
cannot all be reproduced). "short" counts the demo cells not reproduced at the stop. Answering
never learns.
Attempt 2 = attempt 1 with its least-confident cell set to that cell's second-ranked colour (first such
cell in row-major order on a tie; a colour tie goes to the lower colour). Shape v3
(grid-size-DESIGN-1221.md and its lens folds): of an ordered list of size rules (same, constant,
transpose, scale_up, tile, scale_down), the first that gives every demo output its shape and whose
cell map the demos do not refute (if they refute every such map, the first that gives the shape),
else refused; the reader is taught and answers through that rule's cell map (the input cell each
output cell reads).

The work runs on a pool the caller hands in; Brain.answer_grid_task hands in a copy of its own reservoir,
so answering leaves the live brain unchanged (no trace in the lake: test-time scratch, P4b owed).
"""

import hashlib
import json
import math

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
#: The solved predicate (grid-margin-DESIGN-1221.md section 2): a demo cell is reproduced when its
#: taught colour's score leads every other colour's by at least ln(COLOURS - 1) nats, the least lead
#: at which it holds half the softmax however the other scores fall (argmax at two colours). Held at
#: the scores' float32 precision (rounded up), so each shortfall below it is exact in float64.
MARGIN = float(np.float32(math.log(COLOURS - 1)))
#: The predicate's name: a rebind's logged verdicts count only under it (design section 4).
SOLVED = "grid.solved.margin-ln9.v1"
ARMS = ("reservoir", "percept", "phi", "frame")
#: The reservoir arm's reader input, part of the binding a held reader is read under (design 1221);
#: pinned to what `_features` computes by tests/test_grid_reading.py D11 (lens fold L2).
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
    """The reader's width on `arm`: 64 (percept), 1 + 64 (frame), n (phi) or 1 + 64 + n
    (reservoir); the percept and frame arms read no pool."""
    if arm in ("percept", "frame"):
        return WIDTH + (arm == "frame")
    return pool.n + (1 + WIDTH if arm == "reservoir" else 0)


def _features(pool, arm, frame, cache):
    """The reader's input for one frame: the frame itself (percept arm), [1; u/|u|] (frame arm:
    the reservoir arm's bias line and frame block, no phi), the reservoir's phi with its carriers
    reset first (phi arm; cached by frame because phi then depends on the frame only), or
    [1; u/|u|; c/|c|] with c = phi - mean(phi) (reservoir arm; a silent c stays zero)."""
    u = np.asarray(frame, dtype=np.float64)
    if arm == "percept":
        return u
    if arm == "frame":
        return np.concatenate(([1.0], u / np.linalg.norm(u)))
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


#: GB's size rules, tried in this order (grid-size-DESIGN-1221.md section 2). A rule is named by
#: its cell map; scale_up and tile give every input one shape, so only the demos' contents choose.
SIZE_RULES = ("same", "constant", "transpose", "scale_up", "tile", "scale_down")
#: The list, its order, the choosing step and the maps, as one version: an unsolved rebind is
#: retried when it changes (lens fold H2); pinned by tests/test_grid_size.py S12. v3 = v2's list,
#: chosen by refutation across every rule that gives the demos their shapes (lens fold, ruling 1).
SIZE_RULES_VERSION = "grid.size.v3"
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


def _shape_rules(demos):
    """The rules of SIZE_RULES, in order, with a, b read off demo 1, that give every demo output
    its shape (integers >= 1)."""
    rules = [(name, *_integers(name, *demos[0])) for name in SIZE_RULES]
    return [
        rule
        for rule in rules
        if min(rule[1:]) >= 1
        and all(_out_shape(rule, len(i), len(i[0])) == (len(o), len(o[0])) for i, o in demos)
    ]


def size_rule(demos):
    """GB's size rule v3: (map, a, b) of the first rule in SIZE_RULES that gives every demo output
    its shape and whose map the demos do not refute; if they refute every such map, the first that
    gives the shapes (a reader then fails its demos and says so). None: GridRefused('shape not
    supported')."""
    fits = _shape_rules(demos)
    if not fits:
        raise GridRefused("REFUSED: shape not supported")
    return next((rule for rule in fits if not _refuted(rule, demos)), fits[0])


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


def _shortfalls(reader, rows):
    """The solved predicate, read with learning off: for each of `rows` the reader does not
    reproduce, how far its lead (the taught colour's score minus the best other colour's, a
    log-odds of the softmax; float64 from the float32 scores) falls short of MARGIN."""
    out = []
    for s, colour in rows:
        z = reader.scores(s).double()
        lead = float(z[colour])
        z[colour] = -math.inf
        short = MARGIN - (lead - float(z.max()))
        if short > 0.0:
            out.append(short)
    return out


def _reproduced(reader, rows):
    """How many of `rows` the reader reproduces (learning off; `_shortfalls` names the rest)."""
    return len(rows) - len(_shortfalls(reader, rows))


def _teach_rows(reader, rows, plateau=True):
    """Pass by pass until every row is reproduced ("solved"), the margin deficit (the summed
    `_shortfalls`, exactly rounded) has not fallen below its best for PATIENCE passes ("plateau";
    not with plateau=False, a rebind's teach), or MAX_PASSES ("cap"). Returns (passes run, stop)."""
    best, flat = math.inf, 0  # the first pass always falls: there is no deficit before it
    for p in range(1, MAX_PASSES + 1):
        for s, colour in rows:
            reader.learn(s, colour)
        short = _shortfalls(reader, rows)
        if not short:
            return p, "solved"
        deficit = math.fsum(short)
        best, flat = (deficit, 0) if deficit < best else (best, flat + 1)
        if plateau and flat == PATIENCE:
            return p, "plateau"
    return MAX_PASSES, "cap"


def _teach_task(reader, rows, demos, rule):
    """`_teach_rows`. When the demos refute `rule`'s map no reader can reproduce them (its features
    are a function of the frame alone; lens fold, ruling 2), so the stop is "conflict"; the reader
    is still taught, to the plateau or the cap, since it answers the tests (lens folds 2, M1)."""
    passes, stop = _teach_rows(reader, rows)
    return (passes, "conflict") if _refuted(rule, demos) else (passes, stop)


def teach(reader, pool, demos, arm, cache, rule=SAME):
    """Teach the demos (read through `rule`'s map) until every demo output is reproduced, the
    plateau, or MAX_PASSES; the stop is "conflict" when they refute the map. Returns (passes run,
    stop: "solved" / "plateau" / "cap" / "conflict")."""
    return _teach_task(reader, _demo_rows(pool, demos, arm, cache, rule), demos, rule)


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


HELD_SCHEMA = "grid.held.v5"  # v5: v4 + a covered entry names the solved predicate (grid-margin)
HELD_SCHEMA_V4 = "grid.held.v4"  # + source per reader (the N-5 stamp, review folds Dec 21)
HELD_SCHEMA_V3 = "grid.held.v3"  # + size_rule per reader, + rebind_covered, keyed unsolved log
HELD_SCHEMA_V2 = "grid.held.v2"  # + demos, rebound_from per reader; + superseded, rebind_unsolved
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
_READER_KEYS_V2 = _READER_KEYS_V1 | {"demos", "rebound_from"}
_READER_KEYS_V3 = _READER_KEYS_V2 | {"size_rule"}
_READER_KEYS = _READER_KEYS_V3 | {"source"}
#: The N-5 stamp a kept record carries (exam ruling on the re-cut design sections 20-21, folded in
#: grid-held-rebind-DESIGN-1221.md "Review folds"): the stream, level and seed the task was drawn
#: from, and the sitting (or its ledger row id) it was answered in. A record without one (kept
#: before stamps, or by a direct module call) is unstamped: held, never rebound.
SOURCE_KEYS = frozenset({"stream", "level", "seed", "sitting"})
SCORED = "scored"  # the one stream a carried task may come from (N-5 (b))
#: owed 0 (grid-held-rebind-DESIGN-1221.md 3.5): one rebind is one task solve's grid work (select,
#: teach, leave-one-out), the one grid unit a synchronous brain call already does; the night block runs
#: inside one tick, so it does at most that. Sleep's share only: a step that changes the reservoir
#: (a G3 join, an encoder swap) calls Brain.rebind_grid_held(None) itself (lens fold, ruling 3).
REBIND_PER_SLEEP = 1
#: The held set's two logs (lens folds H2, L1): an unsolved rebind {reader, binding, teach, stop,
#: passes} (v2's entries: reader and binding only), a covered one {reader, binding, by, solved}
#: (v3's and v4's: without solved, the predicate its select read; grid-margin-DESIGN-1221.md 4).
_LOG_KEYS = {
    "rebind_unsolved": ({"reader", "binding"}, {"reader", "binding", "teach", "stop", "passes"}),
    "rebind_covered": ({"reader", "binding", "by"}, {"reader", "binding", "by", "solved"}),
}


def _beta_bytes(beta):
    return np.ascontiguousarray(beta.numpy(), dtype="<f4").tobytes()


def _canon(demos):
    """The demo pairs as plain nested lists: what a held record stores and `demo_digest` hashes."""
    return [[[list(row) for row in i], [list(row) for row in o]] for i, o in demos]


def demo_digest(demos):
    """sha256 of the canonical JSON of the demo pairs (what a held reader was solved on)."""
    return hashlib.sha256(json.dumps(_canon(demos), separators=(",", ":")).encode()).hexdigest()


def _held_binding(binding):
    """The binding a held reader is kept and read under: the reservoir's plus the reading it was
    taught on (FEATURE_SCHEMA). Answering and rebind both read it here (lens B L1)."""
    return dict(binding, features=FEATURE_SCHEMA)


def _stamp(source):
    """The N-5 stamp as a held record stores it: a JSON-plain copy of a dict with exactly
    SOURCE_KEYS (so the caller's dict moving later moves no held record), or GridRefused."""
    refused = GridRefused(
        f"REFUSED: a task's source is a JSON-plain dict with exactly the keys {sorted(SOURCE_KEYS)}"
    )
    if type(source) is not dict or set(source) != SOURCE_KEYS:
        raise refused
    try:  # the lake writes the record as JSON: a value it cannot write is refused here, not there
        return json.loads(json.dumps(source, allow_nan=False))
    except (TypeError, ValueError):
        raise refused from None


def _scored(rec):
    """True when a held record is stamped from the scored stream: the only records a rebind
    restores (N-5 upkeep; exam ruling E3)."""
    return rec.get("source") is not None and rec["source"]["stream"] == SCORED


def _teach_key():
    """The teach rule an unsolved rebind was tried under: a change of any of these retries it on
    its binding (lens fold H2). The size rules and the solved predicate (where the teach stops,
    grid-margin-DESIGN-1221.md section 4) ride here, never in the binding."""
    return {
        "features": FEATURE_SCHEMA,
        "patience": PATIENCE,
        "max_passes": MAX_PASSES,
        "size_rules": SIZE_RULES_VERSION,
        "solved": SOLVED,
    }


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


def _stored_rule(rec, demos):
    """The size rule a held record was taught through: its stored label read back as the rule of
    SIZE_RULES (a, b off its demo 1) that gives every stored demo its shape; a record kept before
    labels were stored is read by size_rule(demos). GridRefused when neither gives a rule."""
    label = rec.get("size_rule")
    if label is None:
        return size_rule(demos)
    rule = next((r for r in _shape_rules(demos) if _label(r) == label), None)
    if rule is None:
        raise GridRefused(
            f"REFUSED: held reader {rec['index']} size rule {label!r} is not a rule of "
            f"{SIZE_RULES_VERSION}"
        )
    return rule


def _reader_from(rec, width=None):
    """The GridReader a held record carries, or GridRefused naming what is wrong (sha, shape, keys,
    a stamp that is not SOURCE_KEYS, or, given `width`, a width the binding does not read: lens B
    L5). A record with grid.held.v1's, v2's or v3's keys (kept before demos, size rules or source
    stamps were stored) is valid; it reads as unstamped."""
    source = rec.get("source") if type(rec) is dict else None
    if (
        type(rec) is not dict
        or set(rec) not in (_READER_KEYS, _READER_KEYS_V3, _READER_KEYS_V2, _READER_KEYS_V1)
        or type(rec["binding"]) is not dict
        or type(rec.get("rebound_from")) not in (int, type(None))
        or type(rec.get("size_rule")) not in (str, type(None))
        or not (source is None or (type(source) is dict and set(source) == SOURCE_KEYS))
    ):
        raise GridRefused("REFUSED: malformed held reader record")
    w, m = rec["shape"]
    if width is not None and w != width:
        raise GridRefused(
            f"REFUSED: held reader {rec['index']} is {w} wide; its binding reads {width}"
        )
    raw = bytes.fromhex(rec["beta_hex"])
    if m != COLOURS or len(raw) != w * m * 4:
        raise GridRefused(f"REFUSED: held reader {rec['index']} has the wrong shape")
    if hashlib.sha256(raw).hexdigest() != rec["sha256"]:
        raise GridRefused(f"REFUSED: held reader {rec['index']} sha256 mismatch")
    reader = GridReader(w)
    reader.beta = torch.from_numpy(np.frombuffer(raw, dtype="<f4").reshape(w, m).astype(np.float32))
    return reader


def _entry_ok(key, e, marks):
    """True when `e` is a well-formed entry of the held set's `key` list (marks so far: `marks`)."""
    if key == "superseded":  # [index, by]: one mark per reader, naming an earlier one
        return (
            type(e) is list
            and len(e) == 2
            and {type(x) for x in e} == {int}
            and (e[1] < e[0] and e[0] not in marks)
        )
    return (
        type(e) is dict
        and set(e) in _LOG_KEYS[key]
        and all(type(e.get(k, 0)) is int for k in ("reader", "passes", "by"))
        and type(e["binding"]) is dict
        and type(e.get("teach", {})) is dict
        and type(e.get("stop", "")) is str
        and type(e.get("solved", "")) is str
    )


class HeldSet:
    """GD (T146): the readers of grid tasks the brain solved, in the order it solved them, and the use
    records of select hits. A record is never moved: select reads it, a warm start clones it, and the
    readers list only grows. `sham_seed` (the SHAM control arm only) replaces each kept beta by a seeded
    random beta of the same norm. Owed 0 and 5 (grid-held-rebind-DESIGN-1221.md and its lens folds): a
    kept record stores its demos and size rule, so `rebind` can re-fit it on a changed reservoir;
    `rebind_covered` logs a held task a live reader on a binding already reproduces (nothing kept),
    `rebind_unsolved` one whose re-fit kept nothing; `superseded` marks (made before the select-first
    fold) are kept, read and honoured: the record stays. Review folds (Dec 21, exam ruling E1): a
    record kept with a source stores its N-5 stamp (`source`), and a rebind copies its original's."""

    def __init__(self, sham_seed=None):
        self.readers = []  # records (dicts), index order
        self.uses = []  # {"task": demo digest, "reader": index}
        self.superseded = {}  # index -> the earlier index that reproduces its stored demos
        self.rebind_unsolved = []  # {"reader", "binding", "teach", "stop", "passes"}
        self.rebind_covered = []  # {"reader", "binding", "by": the live reader that covers it}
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
            "rebind_covered": self.rebind_covered,
        }

    @classmethod
    def from_record(cls, rec):
        """(held, refused records). A record that is not a held set raises GridRefused. A reader
        whose bytes or stored demos fail is refused by itself, like a sha mismatch; so is a
        malformed mark or log entry (lens B L3), carried as {"entry": its list, "value": it}."""
        if type(rec) is not dict or rec.get("schema") not in (
            HELD_SCHEMA,
            HELD_SCHEMA_V4,
            HELD_SCHEMA_V3,
            HELD_SCHEMA_V2,
            HELD_SCHEMA_V1,
        ):
            raise GridRefused("REFUSED: not a held grid reader record")
        lists = {key: rec.get(key, []) for key in ("superseded", *_LOG_KEYS)}
        if (
            type(rec.get("readers")) is not list
            or type(rec.get("uses")) is not list
            or any(type(v) is not list for v in lists.values())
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
        for key, entries in lists.items():
            for e in entries:  # a mark naming a refused reader is inert (bound): kept as it was
                if not _entry_ok(key, e, held.superseded):
                    refused.append({"entry": key, "value": e})
                elif key == "superseded":
                    held.superseded[e[0]] = e[1]
                else:
                    getattr(held, key).append(e)
        indexes = [  # refused readers' indexes too, so no new reader reuses one
            r["index"]
            for r in held.readers + refused
            if type(r) is dict and type(r.get("index")) is int
        ]
        held.next_index = max([int(rec.get("next_index", 0))] + [i + 1 for i in indexes])
        return held, refused

    def bound(self, binding, width):
        """([(index, reader)] learned on this binding, count of held readers that are not listed
        for being on another binding or refused by `_reader_from` at `width`, the width this
        binding reads: lens B L5). A reader marked superseded is left out while the reader that
        supersedes it is in the list; with that one refused or left out itself, the marked reader
        is used again (a mark never strands a task)."""
        on, out, live = [r for r in self.readers if r["binding"] == binding], [], set()
        unbound = len(self.readers) - len(on)
        for r in on:  # index order: a mark names an earlier reader, so that one is decided first
            if self.superseded.get(r["index"]) in live:
                continue
            try:
                reader = _reader_from(r, width)
            except GridRefused:
                unbound += 1
                continue
            live.add(r["index"])
            out.append((r["index"], reader))
        return out, unbound

    def keep(
        self,
        reader,
        binding,
        digest,
        passes,
        start,
        loo,
        demos=None,
        rebound_from=None,
        rule=None,
        source=None,
    ):
        """Append `reader` as a new record and return its index. `demos`, the pairs it reproduces, are
        stored so it can be rebound; they must hash to `digest`. `rebound_from`: the original a rebind
        re-fits. `rule`: the size rule it was taught through, stored by its label. `source`: the
        task's N-5 stamp (`_stamp`; None: unstamped)."""
        if demos is not None and demo_digest(demos) != digest:
            raise GridRefused("REFUSED: the demos do not hash to the digest kept with them")
        source = None if source is None else _stamp(source)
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
                "size_rule": None if rule is None else _label(rule),
                "source": source,
            }
        )
        self.next_index += 1
        return index


def _leave_one_out(start_beta, demo_rows, plateau=True):
    """Refit from the same start on all demos but one, read the left-out one: {"exact", "of"} or None.
    Each refit runs the teach that made the reader (plateau=False: a rebind's)."""
    if len(demo_rows) < 2:
        return None
    exact = 0
    for j, left in enumerate(demo_rows):
        reader = GridReader(start_beta.shape[0])
        reader.beta = start_beta.clone()
        _teach_rows(
            reader, [row for k, rows in enumerate(demo_rows) if k != j for row in rows], plateau
        )
        exact += _reproduced(reader, left) == len(left)
    return {"exact": exact, "of": len(demo_rows)}


def _solve(pool, demos, arm, cache, width, held, binding, rule=SAME, source=None):
    """GD's loop (select, refine, keep) or, with no held set, a fresh reader taught from zero, on
    the demos read through `rule`'s map; a kept reader stores `source`, the task's N-5 stamp.
    Returns (reader, passes, stop, info); info["short"]: the demo cells the reader does not
    reproduce at the stop."""
    demo_rows = [_demo_rows(pool, [d], arm, cache, rule) for d in demos]
    rows = [row for rs in demo_rows for row in rs]
    if held is None:
        reader = GridReader(width)
        passes, stop = _teach_task(reader, rows, demos, rule)
        return (
            reader,
            passes,
            stop,
            {"start": "zero", "short": len(rows) - _reproduced(reader, rows)},
        )
    bound, unbound = held.bound(binding, width)
    info = {"held": len(held.readers), "unbound": unbound, "kept": None}
    digest = demo_digest(demos)
    counts = [(_reproduced(r, rows), i, r) for i, r in bound]  # index order
    for count, i, r in counts:  # SELECT: the earliest held reader that reproduces every demo cell
        if count == len(rows):
            held.uses.append({"task": digest, "reader": i})
            info.update(start=f"selected {i}", demo_cells=len(rows), short=0)
            return r, 0, "solved", info
    best = max(counts, key=lambda t: (t[0], -t[1]), default=None)  # REFINE: best count, earliest
    reader = GridReader(width)
    start = "zero"
    if best is not None and best[0] > 0:
        reader.beta = best[
            2
        ].beta.clone()  # a copy: learn moves beta in place, H's reader never moves
        start = f"refined from {best[1]}"
    start_beta = reader.beta.clone()
    passes, stop = _teach_task(reader, rows, demos, rule)
    if stop == "solved":  # KEEP: only a reader that reproduces the demos (the brain's check)
        loo = _leave_one_out(start_beta, demo_rows)
        info["kept"] = held.keep(
            reader, binding, digest, passes, start, loo, demos, rule=rule, source=source
        )
    short = len(rows) - _reproduced(reader, rows)
    return reader, passes, stop, dict(info, start=start, demo_cells=len(rows), short=short)


def _rebind_work(held, binding, live, report):
    """Lens folds L1, L4, M2: [(task, record, demos, rule)] a rebind on `binding` still owes, in
    index order, with refused records in report["refused"], demo-less ones in report["no_demos"]
    and, of the rest, those not stamped from the scored stream in report["unstamped"] (review
    folds, exam ruling E3: a rebind is N-5 upkeep for scored records only; the others stay held,
    never taught, logged or deleted). A task is an original's index; its record is the original,
    or, when the original is not loaded (refused at restore), its earliest loaded rebound record
    (same demos, digest and stamp). A task is done on `binding` when a record of it is on
    `binding`, an unsolved rebind of it is logged there under this teach rule (`_teach_key`), or a
    covered one is logged there under this solved predicate (SOLVED) whose covering reader is live
    (in `live`, `bound`'s list; while it is missing the entry stops counting, like a mark). Reads
    no frame and teaches nothing."""
    loaded, live, key = {r["index"] for r in held.readers}, {i for i, _ in live}, _teach_key()
    done = {
        r["index"] if r.get("rebound_from") is None else r["rebound_from"]
        for r in held.readers
        if r["binding"] == binding
    }
    done |= {
        e["reader"]
        for e in held.rebind_unsolved
        if e["binding"] == binding and e.get("teach") == key
    }
    done |= {
        e["reader"]
        for e in held.rebind_covered
        if e["binding"] == binding and e.get("solved") == SOLVED and e["by"] in live
    }
    work = []
    for rec in held.readers:
        task = rec.get("rebound_from")
        if task is None:
            task = rec["index"]
        elif task in loaded:  # the original is loaded: it is the task's record
            continue
        if task in done:
            continue
        done.add(task)  # one record per task: the first in index order
        try:
            demos = _stored_demos(rec)
            rule = None if demos is None else _stored_rule(rec, demos)
        except GridRefused as exc:  # refused: no teach, no log, not counted, never raised
            report["refused"].append([rec["index"], str(exc)])
            continue
        if demos is None:
            report["no_demos"].append(rec["index"])
            continue
        if not _scored(rec):
            report["unstamped"].append(rec["index"])
            continue
        work.append((task, rec, demos, rule))
    return work


def rebind(held, pool, binding, limit=None):
    """Owed item 0 (grid-held-rebind-DESIGN-1221.md and its lens folds): re-fit over `pool` (hand in
    a copy), from their stored demos read through their stored size rule, the held tasks that hold
    no reader on `binding` (`_rebind_work`), at most `limit` (None: all), in index order. Each first
    runs a SELECT over the live readers on `binding`: one that reproduces every stored demo cell
    covers the task, logged in `rebind_covered` under SOLVED, nothing taught or kept. Else a reader
    is taught from zero until solved or MAX_PASSES (no plateau stop; none when the demos refute the
    rule's map), kept with `rebound_from` = the task's original index only if it reproduces every
    stored demo cell (the original is never touched; the new record copies its N-5 stamp), else
    logged in `rebind_unsolved` with its stop, passes and teach rule. Only records stamped from the
    scored stream are rebound; the rest are reported in `unstamped` (review folds, exam ruling E3).
    Answering never calls this. Returns (report, distinct frames read)."""
    binding = _held_binding(binding)  # the same binding answering checks
    width = _width(pool, "reservoir")
    report = dict(
        rebound=[], covered=[], unsolved=[], refused=[], no_demos=[], unstamped=[], pending=0
    )
    live = held.bound(binding, width)[0]  # a rebind kept below joins it: it covers what follows
    work = _rebind_work(held, binding, live, report)
    if limit is not None:
        work, report["pending"] = work[:limit], max(0, len(work) - limit)
    cache = {}
    for task, rec, demos, rule in work:
        if _refuted(rule, demos):  # proved unsolvable: no frame read, no pass run
            passes, stop = 0, "conflict"
        else:
            demo_rows = [_demo_rows(pool, [d], "reservoir", cache, rule) for d in demos]
            rows = [row for rs in demo_rows for row in rs]
            by = next((i for i, r in live if _reproduced(r, rows) == len(rows)), None)  # SELECT
            if by is not None:
                entry = {"reader": task, "binding": binding, "by": by, "solved": SOLVED}
                held.rebind_covered.append(entry)
                report["covered"].append([task, by])
                continue
            reader = GridReader(width)
            passes, stop = _teach_rows(reader, rows, plateau=False)
        if stop != "solved":  # KEEP only what reproduces the demos; logged under this teach rule
            entry = {"reader": task, "binding": binding, "teach": _teach_key()}
            held.rebind_unsolved.append(dict(entry, stop=stop, passes=passes))
            report["unsolved"].append(task)
            continue
        loo = _leave_one_out(torch.zeros_like(reader.beta), demo_rows, plateau=False)
        digest, source = rec["demo_digest"], rec["source"]  # the original's stamp (E1)
        new = held.keep(reader, binding, digest, passes, "zero", loo, demos, task, rule, source)
        live.append((new, _reader_from(held.readers[-1], width)))
        report["rebound"].append([task, new])
    return report, len(cache)


def rebind_pending(held, binding, width):
    """How many held tasks a rebind on `binding` (the reservoir's; `width` the reader width it
    reads) still owes, refused, demo-less and unstamped ones left out: `_rebind_work`, no frame
    read."""
    binding = _held_binding(binding)
    live = held.bound(binding, width)[0]
    return len(_rebind_work(held, binding, live, dict(refused=[], no_demos=[], unstamped=[])))


def answer_grid_task(
    pool,
    demos,
    tests,
    arm="reservoir",
    held=None,
    binding=None,
    augment=False,
    source=None,
    vote=False,
):
    """Answer each grid in `tests` from `demos` [(in, out), ...].

    `augment` (default off; grid-augment-DESIGN-1221.md): a task whose own reader does not reproduce
    its demos is answered, test by test, by the product of its admitted symmetric views whose size
    rules give that test the original's shape (`_answer_with_views`).

    `vote` (default off; grid-vote-DESIGN-1221.md): report only. Every answered result gains "vote",
    the Hedge-weighted vote of the held readers `HeldSet.bound` lists (unstamped ones too, named)
    and the task's own reader, each once, weighted by its demo cells not reproduced (at MARGIN) on
    THIS task's demos (`_add_votes`). The answer's keys and the held set are unchanged and no frame
    is read that the answer did not read.

    With no held set: a fresh reader taught from zero (FRESH / CLEAN). With `held` (a HeldSet; reservoir arm
    only) and `binding` (the reservoir binding the readers are learned on): GD's select / refine / keep loop
    (design grid-engine-route-DESIGN-1215.md r1); readers are read and kept under the binding plus
    FEATURE_SCHEMA, so a reader learned on another feature is unbound (skipped, counted, never
    deleted). `source`, with a held set: the task's N-5 stamp (`_stamp`, refused before any frame
    is read when malformed), stored on the record the task keeps; None keeps it unstamped (review
    folds, exam ruling E1; the Brain's carry always stamps). Returns (results, frames): one dict per
    test input ({"attempts", "confidence", "shape", "size_rule", "passes", "demo_solved", "stop",
    "short", "start", ...} or {"refused": reason}) and the number of distinct frames read. Drives
    `pool` (hand in a copy). If every test is refused, nothing is taught and nothing is kept."""
    if augment:
        return _answer_with_views(pool, demos, tests, arm, held, binding, source, vote)
    if arm not in ARMS:
        raise GridRefused(f"REFUSED: unknown arm {arm!r}")
    if held is not None and (arm != "reservoir" or type(binding) is not dict):
        raise GridRefused("REFUSED: a held set needs the reservoir arm and its binding")
    if held is not None:  # the one place answering names the reading a held reader is bound to
        binding = _held_binding(binding)
        source = None if source is None else _stamp(source)
    if type(demos) not in (list, tuple) or not demos:
        raise GridRefused("REFUSED: at least one demo pair")
    demos = [(check_grid(i), check_grid(o)) for i, o in demos]
    tests = [check_grid(t) for t in tests]
    try:
        rule = size_rule(demos)  # from the demos alone: one rule for every test (lens B L8)
    except GridRefused as exc:
        return [{"refused": str(exc)} for _ in tests], 0
    cache = {}
    width = _width(pool, arm)
    solved_by = None
    results = []
    for t in tests:
        try:
            shape = answer_shape(demos, t, rule)
        except GridRefused as exc:
            results.append({"refused": str(exc)})
            continue
        if solved_by is None:
            solved_by = _solve(pool, demos, arm, cache, width, held, binding, rule, source)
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
    if vote and solved_by is not None:  # read beside the answers, never in them
        _add_votes(results, tests, pool, demos, arm, cache, rule, held, binding, width, solved_by)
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
    log-probabilities are mapped back onto the task's own canvas, then combined (`_combine`). Every
    expert's rule must give the test one canvas (`_same_shape`)."""
    grids = []
    for v, reader, rule in experts:
        seen = _view(v, test_input)
        shape = _out_shape(rule, len(seen), len(seen[0]))
        grids.append(_unview(v, _log_probs(reader, pool, seen, shape, arm, cache, rule)))
    return _combine(grids)


def _same_shape(experts, test_input, shape):
    """Lens folds 2, H1: the experts (view, reader, rule) whose own size rule gives their view of
    `test_input` a shape that maps back to `shape`, the original's answer shape. A view's rule is
    chosen on the view's demos, and size rule v3 reads refutation, which a view can change (design
    3.4): on a test of a shape no demo input has, such a rule can give another shape or refuse."""
    shaped = []
    for v, reader, rule in experts:
        try:
            h, w = answer_shape(None, _view(v, test_input), rule)
        except GridRefused:
            continue
        back = _unview(v, [[0] * w] * h)
        if (len(back), len(back[0])) == tuple(shape):
            shaped.append((v, reader, rule))
    return shaped


def _answer_with_views(pool, demos, tests, arm, held, binding, source=None, vote=False):
    """`answer_grid_task` with `augment` (design sections 1, 5, 6 and lens folds 2). The task as
    given is answered as without views (GD's loop with a held set). Only if its reader does not
    reproduce every demo cell are the 7 other views taught, each from zero; per test, the admitted
    ones (their readers reproduce their own demos) whose rule gives the test the original's shape
    (`_same_shape`) answer as one product, so `demo_solved` is True and `short` 0 (design 4a); with
    none, the original's answer stands. None is ever kept. Every answered result carries "augment":
    the candidate chosen, the views that answered, the excluded ones (not admitted), the admitted
    ones the test's shape left out ("off_shape") and each view's size rule ("rules"). With `vote`,
    the vote (grid-vote-DESIGN-1221.md) is read against the answer the result ends with."""
    tests = list(tests)
    results, frames = answer_grid_task(
        pool, demos, tests, arm, held, binding, source=source, vote=vote
    )
    live = [r for r in results if "refused" not in r]
    if not live or live[0]["demo_solved"]:  # the smallest description fits: no view is taught
        for r in live:
            r["augment"] = {
                "chosen": "original",
                "views": [VIEWS[0][0]],
                "excluded": [],
                "off_shape": [],
                "rules": {VIEWS[0][0]: r["size_rule"]},
            }
        return results, frames
    demos, cache = [(check_grid(i), check_grid(o)) for i, o in demos], {}
    taught = _view_readers(pool, demos, arm, cache, range(1, len(VIEWS)))
    experts = [(v, reader, rule) for v, reader, rule, _, stop in taught if stop == "solved"]
    excluded = [VIEWS[0][0]] + [VIEWS[v][0] for v, _, _, _, s in taught if s != "solved"]
    rules = {VIEWS[0][0]: live[0]["size_rule"]}
    rules.update((VIEWS[v][0], _label(rule)) for v, _, rule, _, _ in taught)
    for t, r in zip(tests, results, strict=True):
        if "refused" in r:
            continue
        shaped = _same_shape(experts, check_grid(t), r["shape"])
        if shaped:  # the product reproduces every demo (4a): `short` reads with demo_solved
            r.update(_poe(shaped, pool, check_grid(t), arm, cache), demo_solved=True, short=0)
            if vote:
                r["vote"]["differs"] = _vote_differs(r)
        views = [VIEWS[v][0] for v, _, _ in shaped]
        r["augment"] = {
            "chosen": "views" if shaped else "original",
            "views": views,
            "excluded": list(excluded),
            "off_shape": [VIEWS[v][0] for v, _, _ in experts if VIEWS[v][0] not in views],
            "rules": dict(rules),
        }
    return results, frames + len(cache)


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


# The vote (grid-vote-DESIGN-1221.md): the held readers select could pick and the task's own reader,
# each weighted by its demo cells not reproduced on this task (Hedge), read beside the answer as a
# report; it answers nothing, keeps nothing and moves no held reader. Whether a vote may answer is
# G10 rung C's gate.


def _voters(held, binding, width, solved_by):
    """(candidates, unstamped). The vote's candidates [(label, reader)], each once (design 3.1):
    the held readers `HeldSet.bound` lists (on this binding, read at this width, marks honoured),
    in index order, less the one this task kept; then the task's own reader, "own", unless it is
    a held reader (a select hit). No held set (a carry-off call): the own reader alone. A held
    record not stamped from the scored stream (`_scored`) is a candidate, as select reads it, and
    its label is in `unstamped` (design, merge onto 3be1d7fc: only a rebind skips it)."""
    reader, _, _, info = solved_by
    voters, unstamped = [], []
    if held is not None:
        records = {r["index"]: r for r in held.readers}
        for i, r in held.bound(binding, width)[0]:
            if i != info["kept"]:
                voters.append((f"held {i}", r))
                if not _scored(records[i]):
                    unstamped.append(f"held {i}")
    if not info["start"].startswith("selected"):
        voters.append(("own", reader))
    return voters, unstamped


def _vote_weights(voters, rows):
    """Hedge weights (design 3.2): a candidate's count m is the demo cells of `rows` it does not
    reproduce, read by `_shortfalls` (the brain's own check, a lead of MARGIN; merge onto
    3be1d7fc); its weight exp(-rate (m - min m)), normalised; rate = sqrt(8 ln N / T), N
    candidates, T demo cells: the rate that makes the regret bound of the exponentially weighted
    forecaster least (Cesa-Bianchi & Lugosi 2006, Theorem 2.2). Returns (weights, counts, rate,
    hits), hits[k][j] True when candidate k reproduces row j. Precondition: `rows` is not empty (a
    task has at least one demo cell; `answer_grid_task` refuses a task with no demos)."""
    hits = [[not _shortfalls(r, [row]) for row in rows] for _, r in voters]
    counts = [len(rows) - sum(h) for h in hits]
    rate = math.sqrt(8 * math.log(len(voters)) / len(rows))
    raw = [math.exp(-rate * (m - min(counts))) for m in counts]
    total = sum(raw)
    return [w / total for w in raw], counts, rate, hits


def _vote_grid(voters, weights, pool, grid, shape, arm, cache, rule):
    """The vote on one grid read through `rule`'s map (design 3.3, 3.4): in every cell each
    candidate puts its weight on its colour (the argmax of `_log_probs`, ties to the lower colour:
    the colour `answer` gives; its probabilities are not read); `_combine` ranks the shares by the
    attempt rules every answer uses, so the confidence is the share behind attempt 1."""
    share = np.zeros((*shape, COLOURS))
    for (_, reader), w in zip(voters, weights, strict=True):
        lp = np.asarray(_log_probs(reader, pool, grid, shape, arm, cache, rule))
        share += w * np.eye(COLOURS)[np.argmax(lp, axis=-1)]
    return _combine([np.log(share, out=np.full(share.shape, -np.inf), where=share > 0)])


def _vote_differs(result):
    """Per attempt, whether the vote's differs from the answer's (design 3.4)."""
    return [a != b for a, b in zip(result["vote"]["attempts"], result["attempts"], strict=True)]


def _add_votes(results, tests, pool, demos, arm, cache, rule, held, binding, width, solved_by):
    """`answer_grid_task` with `vote`: on every answered result, "vote" = {"attempts", "confidence",
    "readers": {label: {"short", "weight"}}, "rate", "demo_solved", "short", "unstamped",
    "differs"}. The vote reproduces a demo cell (read through the task's size rule) when the
    candidates that reproduce it hold more than half the weight: the weighted majority of their
    verdicts under the brain's check (one candidate: its own check), so its attempt 1 is the demo
    colour there; `short` counts the cells it does not (merge onto 3be1d7fc). `unstamped`: the
    held candidates not stamped from the scored stream (`_voters`). Weights and check read this
    task's demos only; every frame read is in `cache` already (the teach or select read the demo
    frames, the answer the test frames)."""
    voters, unstamped = _voters(held, binding, width, solved_by)
    rows = _demo_rows(pool, demos, arm, cache, rule)
    weights, counts, rate, hits = _vote_weights(voters, rows)
    short = sum(
        sum(w for w, hit in zip(weights, cell, strict=True) if hit) <= 0.5
        for cell in zip(*hits, strict=True)
    )
    for t, r in zip(tests, results, strict=True):
        if "refused" in r:
            continue
        r["vote"] = _vote_grid(voters, weights, pool, t, r["shape"], arm, cache, rule)
        r["vote"].update(
            readers={
                label: {"short": m, "weight": w}
                for (label, _), m, w in zip(voters, counts, weights, strict=True)
            },
            rate=rate,
            demo_solved=short == 0,
            short=short,
            unstamped=unstamped,
        )
        r["vote"]["differs"] = _vote_differs(r)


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
    # the frame arm (the matched control) reads the reservoir arm's bias and frame blocks, no pool
    u = enc.apply(g, 1, 1)
    full = _features(copy.deepcopy(pool), "reservoir", u, {})
    assert np.array_equal(_features(None, "frame", u, {}), full[: 1 + WIDTH]), "frame arm"
    # the bottleneck (two cells, one frame, two answers) is a conflict, proved, and its reader is
    # still taught to the plateau for the answer (lens folds 2, M1); an XOR no map refutes but no
    # reader additive over the places answers stops on the plateau
    row = [7, 1, 1, 1, 1, 1, 8, 1, 1, 1, 1, 1]
    (r,), _ = answer_grid_task(None, [([row], [row[:2] + row[:-2]])], [[row]], arm="percept")
    assert r["stop"] == "conflict" and 0 < r["passes"] < MAX_PASSES and r["short"] > 0, r["stop"]
    xor = [([[3, 3, 4, 4, 3, 3]], [[5, 1, 2, 1, 2, 1]])]
    (x,), _ = answer_grid_task(None, xor, [xor[0][0]], arm="percept")
    assert x["stop"] == "plateau" and x["passes"] < MAX_PASSES and x["short"] > 0, x["stop"]
    # owed 0: a reader kept on one pool is re-fit from its stored demos on another, selected there;
    # a record not stamped from the scored stream is held and never rebound (exam ruling E3)
    held, other = HeldSet(), make_reservoir(1)
    stamp = {"stream": SCORED, "level": "self-check", "seed": 0, "sitting": "main"}
    answer_grid_task(copy.deepcopy(pool), demos, [g], held=held, binding={"pool": 0}, source=stamp)
    answer_grid_task(copy.deepcopy(pool), demos, [g], held=held, binding={"pool": 2})  # unstamped
    report, _ = rebind(held, copy.deepcopy(other), {"pool": 1})
    (hit,), _ = answer_grid_task(copy.deepcopy(other), demos, [g], held=held, binding={"pool": 1})
    assert report["rebound"] == [[0, 2]] and report["unstamped"] == [1], report
    assert hit["start"] == "selected 2" and held.readers[2]["source"] == stamp, hit["start"]
    # size rule v3: the demos refute scale_up's map, so a tile task is read through tile's map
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
        f"the frame arm read the reservoir arm's first two blocks with no pool, the bottleneck "
        f"stopped on the conflict (taught to the plateau at pass {r['passes']}, {r['short']} "
        f"short) and an XOR on the plateau at pass {x['passes']} "
        f"({x['short']} short), a held reader rebound on another pool was selected there and an "
        f"unstamped one was skipped, a tile task read through the {_label(rule)} map"
    )
    views = _views_self_check()
    print(
        f"grid_answer views self-check OK: a crop the identity map cannot read answered by {views}"
    )


if __name__ == "__main__":
    main()
