"""GC (plan row T145): seeded synthetic ARC tasks for the A-track levels A1-A2, held by the SCORER only.

Design: specs/022-unified-brain-arc/evidence/arc-task-generator-DESIGN-1215.md r2 (sections 9-10 govern), lenses A+B
two rounds. Tasks are ARC JSON ({"train": [{"input", "output"}...], "test": [{"input", "output"}]}, the shape
`reasoning/arc_bench.score_task` reads). Each task's program stays in the scorer's report; the examinee is handed
demos and test inputs only (A0/A1 pre-registration section 6).

Families: A1 = one injective colour map on the colours present (>= 2 changed), 2x2-3x3; A2 = one of 10 programs
(rot90, rot180, rot270, flip_h, flip_v, transpose, and four unit shifts with fill 0) on 3x3 with >= 30% background,
drawn round-robin in seeded shuffled blocks of 10 so n = 20 gives 2 per program.

Acceptance (order 1, 2, 3, 5, 4, 6):
  1 determinacy within C = map o word o (fill colour): word = up to 3 of 16 moves (identity, the 7 other symmetries of
    the square, 4 fill shifts, 4 WRAP shifts); the fill colour of a shift is free (map_before), the colour map is
    fitted cell-wise on all demos (map_after). Every fitting candidate must give the same test output; a fitted map
    undefined on a test colour = ambiguous. A1 also: every test colour appears in a demo input.
  2 no identity + visibility: test out != test in, != every demo out; every demo out != its in; the program's effect
    is visible in every demo (shift: a non-background cell leaves the grid; symmetry: input not invariant; map: every
    changed colour present in a demo input).
  3 memorisation guard: the test input holds a (position, colour) pair absent from every demo input.
  5 canonical program id on 16 probe grids (reporting only; n counts task instances).
  4 baselines at pass@2 (echo, constant, random-from-palette seeded per task); a task a non-ceiling baseline solves is
    dropped; the in-family baseline (A1's demo colour map) is a CEILING, never a drop reason.
  6 redraw cap 10,000 per task -> GenRefused.
Leakage: no scored test input or output equals any grid in `learned` (grids presented with learning on before the
read).

`_shift`, the wrap shift and the anti-transpose are scorer-side checker primitives, never a solving vocabulary and
never added to `arc_solver._BASE` (that would move its search under the node budget; design section 9 B-1).
"""

import json
import random
import zlib

from snn_data_lake.reasoning.arc_solver import (
    _apply_map,
    _flip_h,
    _flip_v,
    _rot90,
    _rot180,
    _rot270,
    _transpose,
    _tup,
)

#: Read statically by `gates/gradient_claim_gate.py`; never imported by it.
GRADIENT_CLAIM = {
    "_fit": (
        "NOT_A_RULE",
        "tabulates the demos' cell map for the fixed scorer-side baselines and task checks; "
        "a lookup, not a learning rule: it updates no weight",
    ),
}

LEVELS = ("A1", "A2")
DEMOS = 3
REDRAW_CAP = 10_000
PROBES = 16
BG_FLOOR = 0.3
SHIFTS = ((0, 1), (0, -1), (1, 0), (-1, 0))
GEOMETRIC = {
    "rot90": _rot90,
    "rot180": _rot180,
    "rot270": _rot270,
    "flip_h": _flip_h,
    "flip_v": _flip_v,
    "transpose": _transpose,
}
A2_PROGRAMS = tuple(GEOMETRIC) + tuple(f"shift{dr:+d}{dc:+d}" for dr, dc in SHIFTS)
_FILL = -1  # the free fill symbol of a shift inside the checker (its colour is fitted, map_before)


class GenRefused(RuntimeError):
    pass


def _shift(g, dr, dc, fill=0, wrap=False):
    """Shift every cell by (dr, dc); vacated cells take `fill`, or wrap around when `wrap`."""
    h, w = len(g), len(g[0])
    out = []
    for r in range(h):
        row = []
        for c in range(w):
            sr, sc = r - dr, c - dc
            if wrap:
                row.append(g[sr % h][sc % w])
            else:
                row.append(g[sr][sc] if 0 <= sr < h and 0 <= sc < w else fill)
        out.append(tuple(row))
    return tuple(out)


def _antitranspose(g):
    return _rot180(_transpose(g))


def run_program(program, g):
    """The true program on grid g, normalised with arc_solver._tup (_flip_v returns a list slice)."""
    g = _tup(g)
    if isinstance(program, dict):
        return _tup(_apply_map(g, program))
    if program in GEOMETRIC:
        return _tup(GEOMETRIC[program](g))
    for dr, dc in SHIFTS:
        if program == f"shift{dr:+d}{dc:+d}":
            return _shift(g, dr, dc)
    raise GenRefused(f"REFUSED: unknown program {program!r}")


# ---- checker candidate set C (as position maps over a labelled grid) ---------------------------------------------

_MOVES = (
    (
        ("id", lambda g: g),
        ("rot90", _rot90),
        ("rot180", _rot180),
        ("rot270", _rot270),
        ("flip_h", _flip_h),
        ("flip_v", _flip_v),
        ("transpose", _transpose),
        ("antitranspose", _antitranspose),
    )
    + tuple((f"fill{d}", (lambda g, d=d: _shift(g, d[0], d[1], fill=_FILL))) for d in SHIFTS)
    + tuple((f"wrap{d}", (lambda g, d=d: _shift(g, d[0], d[1], wrap=True))) for d in SHIFTS)
)
_WORDS = {}  # shape -> tuple of distinct position maps (out_shape, flat source index or _FILL)


def _words(shape):
    """Distinct effects of every word of up to 3 moves on a grid of `shape` (cached)."""
    if shape not in _WORDS:
        h, w = shape
        label = tuple(tuple(r * w + c for c in range(w)) for r in range(h))
        seen = set()
        frontier = [label]
        for _ in range(3):
            nxt = []
            for g in frontier:
                for _, mv in _MOVES:
                    out = _tup(mv(g))
                    if out not in seen:
                        seen.add(out)
                        nxt.append(out)
            frontier = nxt
        _WORDS[shape] = tuple(
            sorted(((len(g), len(g[0])), tuple(v for row in g for v in row)) for g in seen)
        )
    return _WORDS[shape]


def candidate_count(shape):
    return len(_words(shape))


def _apply_word(word, g):
    (oh, ow), idx = word
    flat = [v for row in g for v in row]
    vals = [flat[i] if i != _FILL else _FILL for i in idx]
    return tuple(tuple(vals[r * ow : (r + 1) * ow]) for r in range(oh))


def _fit(preds, wants):
    m = {}
    for p, y in zip(preds, wants):
        if (len(p), len(p[0])) != (len(y), len(y[0])):
            return None
        for rp, ry in zip(p, y):
            for a, b in zip(rp, ry):
                if m.setdefault(a, b) != b:
                    return None
    return m


def test_outputs(demos, test_in):
    """Every distinct test output C predicts from the demos; None stands for 'map undefined on a test colour'."""
    shape = (len(test_in), len(test_in[0]))
    if any((len(i), len(i[0])) != shape for i, _ in demos):
        raise GenRefused("REFUSED: demo and test inputs differ in shape")
    outs = set()
    for word in _words(shape):
        m = _fit([_apply_word(word, i) for i, _ in demos], [o for _, o in demos])
        if m is None:
            continue
        pred = _apply_word(word, test_in)
        outs.add(
            None
            if any(v not in m for row in pred for v in row)
            else tuple(tuple(m[v] for v in row) for row in pred)
        )
    return outs


# ---- drawing ------------------------------------------------------------------------------------------------------


def _grid(rng, shape, palette, bg_floor):
    while True:
        g = tuple(tuple(rng.choice(palette) for _ in range(shape[1])) for _ in range(shape[0]))
        cells = [v for row in g for v in row]
        if bg_floor is None or cells.count(0) >= bg_floor * len(cells):
            return g


def _draw(level, rng, index):
    """One raw draw: (program, demos, test_in, test_out, palette)."""
    if level == "A1":
        shape = (rng.randint(2, 3), rng.randint(2, 3))
        palette = rng.sample(range(10), rng.randint(3, 4))
        while True:
            image = rng.sample(range(10), len(palette))
            program = dict(zip(palette, image))
            if sum(k != v for k, v in program.items()) >= 2:
                break
        bg = None
    else:
        shape = (3, 3)
        program = A2_PROGRAMS[index]
        palette = [0] * 5 + rng.sample(range(1, 10), 3)
        bg = BG_FLOOR
    grids = [_grid(rng, shape, palette, bg) for _ in range(DEMOS + 1)]
    demos = [(g, run_program(program, g)) for g in grids[:DEMOS]]
    return program, demos, grids[DEMOS], run_program(program, grids[DEMOS]), sorted(set(palette))


def _exiting_edge(g, dr, dc):
    if dc:
        return [row[-1 if dc > 0 else 0] for row in g]
    return g[-1 if dr > 0 else 0]


def _visible(program, demos):
    if isinstance(program, dict):
        present = {v for i, _ in demos for row in i for v in row}
        return all(k in present for k, v in program.items() if k != v)
    for dr, dc in SHIFTS:
        if program == f"shift{dr:+d}{dc:+d}":
            return all(any(v != 0 for v in _exiting_edge(i, dr, dc)) for i, _ in demos)
    return all(run_program(program, i) != i for i, _ in demos)


def rule_1(program, demos, test_in, test_out):
    if isinstance(program, dict):
        seen = {v for i, _ in demos for row in i for v in row}
        if any(v not in seen for row in test_in for v in row):
            return False
    return test_outputs(demos, test_in) == {test_out}


def rule_2(program, demos, test_in, test_out):
    if test_out == test_in or any(test_out == o for _, o in demos) or any(o == i for i, o in demos):
        return False
    return _visible(program, demos)


def rule_3(demos, test_in):
    seen = {(r, c, v) for i, _ in demos for r, row in enumerate(i) for c, v in enumerate(row)}
    return any((r, c, v) not in seen for r, row in enumerate(test_in) for c, v in enumerate(row))


def _probes():
    rng = random.Random("arc.gen.probe")
    return [_grid(rng, (3, 3), list(range(10)), None) for _ in range(PROBES)]


def canonical_id(program):
    """Rule 5 (reporting only): the program's outputs on the fixed probe grids, hashed."""
    outs = [run_program(program, p) for p in _probes()]
    return f"{zlib.crc32(json.dumps(outs).encode()):08x}"


def baselines(demos, test_in, rng):
    """name -> two attempts. 'demo_colour_map' is A1's in-family ceiling. Random draws from the demo output colours."""
    m = _fit([i for i, _ in demos], [o for _, o in demos])
    cmap = (
        None
        if m is None or any(v not in m for row in test_in for v in row)
        else _apply_map(test_in, m)
    )
    h, w = len(test_in), len(test_in[0])
    colours = [v for _, o in demos for row in o for v in row]
    palette = sorted(set(colours))
    common = max(palette, key=lambda v: (colours.count(v), -v))
    rand = [tuple(tuple(rng.choice(palette) for _ in range(w)) for _ in range(h)) for _ in range(2)]
    fill = tuple(tuple(common for _ in range(w)) for _ in range(h))
    return {
        "echo": [test_in, test_in],
        "constant": [demos[0][1], demos[0][1]],
        "most_common_fill": [fill, fill],
        "random_palette": rand,
        "demo_colour_map": [cmap, cmap],
    }


CEILINGS = {"A1": ("demo_colour_map",), "A2": ()}


STREAMS = ("scored", "predrop", "selfcheck", "dev")  # re-cut N-1: no stream is a teaching source
# "dev" (dated 2026-12-21, R3 lens A fold): development reads only, so a DEV read never exposes a scored draw.


def _check_stream(stream, allow_teach=False):
    if stream in STREAMS or (allow_teach and stream == "teach"):
        return
    raise GenRefused(
        f"REFUSED: stream {stream!r} not in {STREAMS}; no teach stream (re-cut N-1: never train the "
        "brain for the benchmark)"
    )


NAMES = ("echo", "constant", "most_common_fill", "random_palette", "demo_colour_map")


def _order(level, stream, seed, n):
    """A1: task index; A2: the 10 programs in seeded shuffled blocks of 10 (round-robin, not given by position)."""
    if level == "A1":
        return list(range(n))
    rng = random.Random(f"arc.gen.order:{stream}:{level}:{seed}")
    out = []
    while len(out) < n:
        block = list(range(len(A2_PROGRAMS)))
        rng.shuffle(block)
        out += block
    return out[:n]


def _passes_1_3(level, rng, index):
    """Draw until rules 1-3 pass (order 1, 2, 3); returns (draw, redraws by rule) or raises at the cap."""
    redraws = dict.fromkeys(("rule1", "rule2", "rule3"), 0)
    for _ in range(REDRAW_CAP):
        program, demos, test_in, test_out, _palette = _draw(level, rng, index)
        if not rule_1(program, demos, test_in, test_out):
            redraws["rule1"] += 1
        elif not rule_2(program, demos, test_in, test_out):
            redraws["rule2"] += 1
        elif not rule_3(demos, test_in):
            redraws["rule3"] += 1
        else:
            return (program, demos, test_in, test_out), redraws
    raise GenRefused(f"REFUSED: redraw cap {REDRAW_CAP} hit at {level} index {index}")


def _baseline_hits(level, stream, seed, draw_no, demos, test_in, test_out):
    bseed = f"arc.gen.baseline:{stream}:{level}:{seed}:{draw_no}"
    hits = {k: test_out in v for k, v in baselines(demos, test_in, random.Random(bseed)).items()}
    return bseed, hits


def generate(level, stream, seed, n, learned=(), _allow_teach=False):
    """n accepted tasks for `level` from stream f"arc.gen.{stream}:{level}:{seed}". Returns (tasks, report).

    `tasks` = ARC JSON dicts with an "id"; `report` (scorer side) holds programs, canonical ids, baseline hits on
    the draws that passed rules 1-3 (before the leak check), baseline seeds, ceilings, redraws per rule and |C|.
    No stream is a teaching source (re-cut section 16, N-1): "teach" is refused unless `_allow_teach` (the leakage red
    only, which needs plant grids). `learned` = grids presented with learning on before this read; each accepted task's demo grids are added to it
    as the call proceeds, so a later task's test grid never repeats an earlier task's demo (design section 10)."""
    if level not in LEVELS:
        raise GenRefused(f"REFUSED: level {level!r} not in {LEVELS}")
    _check_stream(stream, _allow_teach)
    learned = {_tup(g) for g in learned}
    rng = random.Random(f"arc.gen.{stream}:{level}:{seed}")
    pre = dict.fromkeys(NAMES, 0)
    pre_n = 0
    redraws = dict.fromkeys(("rule1", "rule2", "rule3", "leak", "baseline"), 0)
    tasks, programs = [], []
    for t, index in enumerate(_order(level, stream, seed, n)):
        for _ in range(REDRAW_CAP):
            (program, demos, test_in, test_out), r13 = _passes_1_3(level, rng, index)
            for k, v in r13.items():
                redraws[k] += v
            bseed, hits = _baseline_hits(level, stream, seed, pre_n, demos, test_in, test_out)
            pre_n += 1
            for k, hit in hits.items():
                pre[k] += hit
            if test_in in learned or test_out in learned:
                redraws["leak"] += 1
                continue
            if any(hit for k, hit in hits.items() if k not in CEILINGS[level]):
                redraws["baseline"] += 1
                continue
            break
        else:
            raise GenRefused(f"REFUSED: redraw cap {REDRAW_CAP} hit at {level} task {t}")
        learned.update(g for pair in demos for g in pair)
        tid = f"{stream}-{level}-{seed}-{t:03d}"
        tasks.append(
            {
                "id": tid,
                "train": [
                    {"input": [list(r) for r in i], "output": [list(r) for r in o]}
                    for i, o in demos
                ],
                "test": [
                    {"input": [list(r) for r in test_in], "output": [list(r) for r in test_out]}
                ],
            }
        )
        programs.append(
            {
                "id": tid,
                "program": program if isinstance(program, str) else sorted(program.items()),
                "canonical": canonical_id(program),
                "baseline_seed": bseed,
            }
        )
    report = {
        "level": level,
        "stream": stream,
        "seed": seed,
        "n": n,
        "programs": programs,
        "pre_drop_draws": pre_n,
        "pre_drop_hits": pre,
        "ceilings": list(CEILINGS[level]),
        "redraws": redraws,
        "candidates": {f"{h}x{w}": candidate_count((h, w)) for h in (2, 3) for w in (2, 3)},
    }
    return tasks, report


def predrop_rate(level, stream, seed, draws):
    """The p0 draw (A0/A1 prereg section 2): `draws` draws that pass rules 1-3, every baseline's pass@2 hit count on
    them. No drop, no leak check. The caller takes the best non-ceiling baseline and its upper bound."""
    _check_stream(stream)
    rng = random.Random(f"arc.gen.{stream}:{level}:{seed}")
    order = _order(level, stream, seed, draws)
    hits = dict.fromkeys(NAMES, 0)
    for d in range(draws):
        (_p, demos, test_in, test_out), _r = _passes_1_3(level, rng, order[d])
        for k, hit in _baseline_hits(level, stream, seed, d, demos, test_in, test_out)[1].items():
            hits[k] += hit
    return {
        "level": level,
        "stream": stream,
        "seed": seed,
        "draws": draws,
        "hits": hits,
        "ceilings": list(CEILINGS[level]),
    }


def symbolic_ceiling(tasks, node_budget=4000):
    """The full-DSL `arc_solver` ceiling (machine-independent: no wall-clock budget); never the engine's number."""
    from snn_data_lake.reasoning.arc_bench import score_task
    from snn_data_lake.reasoning.arc_solver import make_solver

    solver = make_solver(node_budget=node_budget, time_budget=None)
    solved = [t["id"] for t in tasks if score_task(solver, t)]
    return {"solved": len(solved), "of": len(tasks), "node_budget": node_budget, "ids": solved}


def examinee_view(task):
    """What the examinee is handed: demos and test inputs only, under an opaque id."""
    opaque = f"task-{zlib.crc32(('arc.gen.opaque:' + task['id']).encode()):08x}"
    return {
        "id": opaque,
        "train": task["train"],
        "test": [{"input": t["input"]} for t in task["test"]],
    }


def main():
    """Self-check: both levels draw 20 tasks deterministically; every task re-passes rules 1-3; A1's ceiling never
    drops a task; A2 serves 2 tasks per program; a planted flip_v-invariant task fails rule 2."""
    for level in LEVELS:
        tasks, rep = generate(level, "selfcheck", 0, 20)
        assert (tasks, rep) == generate(level, "selfcheck", 0, 20), "not deterministic"
        for t, p in zip(tasks, rep["programs"]):
            demos = [(_tup(d["input"]), _tup(d["output"])) for d in t["train"]]
            ti, to = _tup(t["test"][0]["input"]), _tup(t["test"][0]["output"])
            prog = dict(p["program"]) if isinstance(p["program"], list) else p["program"]
            assert rule_1(prog, demos, ti, to) and rule_2(prog, demos, ti, to) and rule_3(demos, ti)
        if level == "A1":
            assert rep["pre_drop_hits"]["demo_colour_map"] == rep["pre_drop_draws"]
        else:
            names = [p["program"] for p in rep["programs"]]
            assert all(names.count(p) == 2 for p in A2_PROGRAMS)
    sym = ((1, 2, 1), (3, 0, 3), (1, 2, 1))
    assert not rule_2(
        "flip_v", [(sym, run_program("flip_v", sym))], sym, run_program("flip_v", sym)
    )
    print(
        f"arc_task_gen OK: A1 and A2 x20 deterministic, rules re-checked, |C| 3x3 = {candidate_count((3, 3))}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
