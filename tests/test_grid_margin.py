"""Reds for the margin solved predicate and the margin-deficit plateau.

Design: specs/022-unified-brain-arc/evidence/grid-margin-DESIGN-1221.md section 7. A demo cell is
reproduced when its taught colour leads every other colour by MARGIN = ln(COLOURS - 1) (at float32);
select, refine, keep, short, the rebind and the views read that one predicate; the plateau reads the
summed shortfall below MARGIN (the margin deficit) against its own running best, PATIENCE
unchanged.

Fixtures are toy recolour and identity tasks, a one-row XOR and grid-io's R3 bottleneck; nothing
here is an ARC task. The leads and the deficit are recomputed here, independently of the module.
"""

import copy
import json
import math
import random

import numpy as np
import pytest
import torch

from snn_data_lake.engine.brain import make_reservoir
from snn_data_lake.readout import grid_answer as ga

BIND = {"schema": "test", "n": 256}
OLD = {"schema": "test", "n": 256, "pool": 0}  # the binding labels of the two fixture pools
NEW = {"schema": "test", "n": 256, "pool": 1}
#: The N-5 stamp a carried task gives (grid-held-rebind-DESIGN-1221.md review folds, exam ruling
#: E3: a rebind restores only records stamped from the scored stream). Toy values, not a draw.
SCORED = {"stream": "scored", "level": "toy", "seed": 0, "sitting": "test-sitting"}
R3_IN = [[7, 1, 1, 1, 1, 1, 8, 1, 1, 1, 1, 1]]
R3 = [(R3_IN, [[7, 1, 7, 1, 1, 1, 1, 1, 8, 1, 1, 1]])]  # cells 3 and 8 share a frame
BAD = [([[1, 7, 1, 1, 1, 1, 1, 7, 1, 1, 1, 1]], [[1, 2, 1, 1, 1, 1, 1, 3, 1, 1, 1, 1]])]
XOR = [([[3, 3, 4, 4, 3, 3]], [[5, 1, 2, 1, 2, 1]])]  # no map refuted, no additive reader


@pytest.fixture(scope="module")
def pools():
    return make_reservoir(0), make_reservoir(1)


def _grid(rnd, h, w):
    return [[rnd.randrange(10) for _ in range(w)] for _ in range(h)]


def _task(n_demos, seed, side=3, rule=lambda g: [[(v + 3) % 10 for v in row] for row in g]):
    rnd = random.Random(seed)
    demos = [(g, rule(g)) for g in (_grid(rnd, side, side) for _ in range(n_demos))]
    return demos, _grid(rnd, side, side)


def _checked(demos):
    return [(ga.check_grid(i), ga.check_grid(o)) for i, o in demos]


def _f(binding):
    return dict(binding, features=ga.FEATURE_SCHEMA)


def _rows(pool, arm, demos):
    return ga._demo_rows(copy.deepcopy(pool), _checked(demos), arm, {})


def _leads(reader, rows):
    """Each row's lead: its taught colour's score minus the best other colour's (float64)."""
    out = []
    for s, colour in rows:
        z = reader.scores(s).double().tolist()
        out.append(z[colour] - max(z[:colour] + z[colour + 1 :]))
    return out


def _argmax_count(
    reader, rows
):  # the predicate before this design: the taught colour is the argmax
    return sum(int(torch.argmax(reader.scores(s))) == colour for s, colour in rows)


def _replay(pool, arm, demos, passes):
    """Per pass, retaught from zero by hand: (cells at the margin, deficit, cells at the argmax)."""
    rows = _rows(pool, arm, demos)
    reader, out = ga.GridReader(ga._width(pool, arm)), []
    for _ in range(passes):
        for s, colour in rows:
            reader.learn(s, colour)
        leads = _leads(reader, rows)
        deficit = math.fsum(ga.MARGIN - m for m in leads if m < ga.MARGIN)
        out.append((sum(m >= ga.MARGIN for m in leads), deficit, _argmax_count(reader, rows)))
    return out, len(rows)


def _first_stop(values, higher_is_better):
    """The first pass after which `values` has set no new best for PATIENCE passes."""
    for p in range(ga.PATIENCE + 1, len(values) + 1):
        head, tail = values[: p - ga.PATIENCE], values[p - ga.PATIENCE : p]
        if max(tail) <= max(head) if higher_is_better else min(tail) >= min(head):
            return p
    return None


def _copier(width, lead, offset):
    """A planted reader that scores `lead` on the colour of the cell it reads and 0 elsewhere: the
    cell's own symbol lines (place 0) of the frame block, which starts at `offset` and is
    u / sqrt(5) on the reservoir arm (offset 1) or u itself on the percept arm (offset 0)."""
    reader = ga.GridReader(width)
    scale = math.sqrt(5.0) if offset else 1.0
    for k in range(ga.COLOURS):
        reader.beta[offset + k, k] = lead * scale
    return reader


def _identity(seed, n=3, side=3):
    return _task(n, seed, side, rule=lambda g: [row[:] for row in g])


# --- G1: the predicate ---------------------------------------------------------------------------


def test_g1_margin_is_ln_colours_minus_one_at_float32_and_holds_the_majority():
    assert ga.MARGIN == float(np.float32(math.log(ga.COLOURS - 1))) >= math.log(ga.COLOURS - 1)
    tied = [0.0] * (ga.COLOURS - 1)  # the nine rivals tied at the runner-up: the worst case
    at = torch.softmax(torch.tensor([ga.MARGIN] + tied, dtype=torch.float64), 0)
    below = torch.softmax(torch.tensor([0.99 * ga.MARGIN] + tied, dtype=torch.float64), 0)
    assert float(at[0]) > 0.5 > float(below[0])  # the least lead that holds the majority


def test_g1_a_reader_at_zero_margin_is_not_solved():
    u = np.asarray(ga.GridInputMap().apply(((2,),), 0, 0), dtype=np.float64)
    reader = ga.GridReader(ga.WIDTH)
    reader.beta[2, 2] = reader.beta[2, 5] = 1.0  # colours 2 and 5 tie; argmax gives the lower, 2
    rows = [(u, 2)]
    assert _argmax_count(reader, rows) == 1  # the predicate before: reproduced
    assert ga._reproduced(reader, rows) == 0 and ga._shortfalls(reader, rows) == [ga.MARGIN]


def test_g1_a_copier_answers_every_cell_and_reproduces_none_below_the_margin():
    demos, _ = _identity(1, n=2)
    rows = _rows(None, "percept", demos)
    for lead, want in ((1.0, 0), (3.0, len(rows))):
        reader = _copier(ga.WIDTH, lead, 0)
        assert _argmax_count(reader, rows) == len(rows)
        assert ga._reproduced(reader, rows) == want
        assert len(ga._shortfalls(reader, rows)) == len(rows) - want
        got = ga.answer(reader, None, ga.check_grid(demos[0][0]), (3, 3), "percept", {})
        assert got["attempts"][0] == demos[0][1]  # answering is unchanged: the argmax


# --- G2 and G6: one predicate for select, keep, short, rebind, views; old readers stay bound -----


@pytest.mark.parametrize("lead, selected", [(1.0, False), (3.0, True)])
def test_g2_select_reads_the_margin_and_an_old_reader_stays_bound(pools, lead, selected):
    pool, _ = pools
    demos, t = _identity(2)
    held, width = ga.HeldSet(), ga._width(pool, "reservoir")
    held.keep(_copier(width, lead, 1), _f(BIND), "kept before", 1, "zero", None)
    rows = _rows(pool, "reservoir", demos)
    assert _argmax_count(ga._reader_from(held.readers[0]), rows) == len(rows)  # argmax: all
    before = json.dumps(held.readers[0])
    (r,), _ = ga.answer_grid_task(copy.deepcopy(pool), demos, [t], held=held, binding=BIND)
    assert r["unbound"] == 0 and json.dumps(held.readers[0]) == before  # bound, never moved
    if selected:
        assert (r["start"], r["passes"], r["stop"], r["short"]) == ("selected 0", 0, "solved", 0)
        assert len(held.readers) == 1
    else:  # no cell at the margin: neither selected nor a warm start; a new reader kept beside
        assert r["start"] == "zero" and r["passes"] > 0 and r["kept"] == 1
        assert min(_leads(ga._reader_from(held.readers[1]), rows)) >= ga.MARGIN


def test_g2_keep_reads_the_margin_past_the_first_argmax_solve(pools):
    pool, _ = pools
    demos, t = _task(4, 0)
    held = ga.HeldSet()
    (r,), _ = ga.answer_grid_task(copy.deepcopy(pool), demos, [t], held=held, binding=BIND)
    assert (r["stop"], r["kept"], r["short"], r["demo_solved"]) == ("solved", 0, 0, True)
    rows = _rows(pool, "reservoir", demos)
    assert min(_leads(ga._reader_from(held.readers[0]), rows)) >= ga.MARGIN
    trace, cells = _replay(pool, "reservoir", demos, r["passes"])
    first_argmax = [a for _, _, a in trace].index(cells) + 1
    assert first_argmax < r["passes"]  # the predicate before would have kept it earlier
    assert [c for c, _, _ in trace].index(cells) + 1 == r["passes"]  # the first margin pass


@pytest.mark.parametrize("with_held", [False, True])
def test_g2_short_and_demo_solved_read_the_margin(pools, monkeypatch, with_held):
    pool, _ = pools
    demos, _ = _task(4, 0)
    trace, cells = _replay(pool, "reservoir", demos, 10)
    first_argmax = [a for _, _, a in trace].index(cells) + 1
    monkeypatch.setattr(ga, "MAX_PASSES", first_argmax)  # stop where argmax has every cell
    held = ga.HeldSet() if with_held else None
    binding = OLD if with_held else None
    (r,), _ = ga.answer_grid_task(
        copy.deepcopy(pool), demos, [demos[0][0]], held=held, binding=binding
    )
    assert r["stop"] == "cap" and not r["demo_solved"]
    assert r["short"] == cells - trace[first_argmax - 1][0] > 0  # short of the margin
    assert r["attempts"][0] == demos[0][1]  # while the answer reads the demo right
    if with_held:  # the held path counts short the same way, and keeps nothing short of it
        assert r["kept"] is None and held.readers == []


@pytest.mark.parametrize("lead, covered", [(1.0, False), (3.0, True)])
def test_g2_rebind_covers_and_keeps_only_at_the_margin(pools, lead, covered):
    pool_a, pool_b = pools
    demos, t = _identity(3)
    held = ga.HeldSet()
    (r,), _ = ga.answer_grid_task(
        copy.deepcopy(pool_a), demos, [t], held=held, binding=OLD, source=SCORED
    )
    assert r["kept"] == 0
    width = ga._width(pool_b, "reservoir")
    held.keep(_copier(width, lead, 1), _f(NEW), "other", 1, "zero", None)  # live on NEW, no demos
    rows = _rows(pool_b, "reservoir", demos)
    assert _argmax_count(ga._reader_from(held.readers[1]), rows) == len(rows)
    report, _ = ga.rebind(held, copy.deepcopy(pool_b), NEW)
    if covered:
        assert report["covered"] == [[0, 1]] and report["rebound"] == [] and len(held.readers) == 2
    else:
        assert report["covered"] == [] and report["rebound"] == [[0, 2]]
        assert min(_leads(ga._reader_from(held.readers[2]), rows)) >= ga.MARGIN


def _crop():
    """The views self-check's crop: 9 demos (a Latin square of block colours), its test."""
    crop = []
    for a, b, c, d in [tuple((k + j) % 9 + 1 for j in range(4)) for k in range(9)]:
        g = [[0] * 4 for _ in range(4)]
        g[2][2], g[2][3], g[3][2], g[3][3] = a, b, c, d
        crop.append((g, [[a, b], [c, d]]))
    return crop


def test_g2_a_view_is_admitted_only_at_the_margin(monkeypatch):
    crop = _crop()
    (on,), _ = ga.answer_grid_task(None, crop, [crop[0][0]], arm="percept", augment=True)
    assert on["augment"]["views"] == ["rot180", "anti_transpose"]  # admitted at the margin
    taught = ga._view_readers(None, _checked(crop), "percept", {}, [2, 7])
    passes = min(p for _, _, _, p, _ in taught)
    for v, reader, rule, _, stop in taught:  # each admitted reader leads by MARGIN on its demos
        seen = [(ga._view(v, i), ga._view(v, o)) for i, o in _checked(crop)]
        assert stop == "solved"
        assert min(_leads(reader, ga._demo_rows(None, seen, "percept", {}, rule))) >= ga.MARGIN
    cut = next(
        p
        for p in range(1, passes)
        if all(
            _argmax_count(r, rows) == len(rows) > ga._reproduced(r, rows)
            for r, rows in _taught_for(crop, p)
        )
    )
    monkeypatch.setattr(ga, "MAX_PASSES", cut)  # the views' readers right at argmax, short of it
    (low,), _ = ga.answer_grid_task(None, crop, [crop[0][0]], arm="percept", augment=True)
    assert low["augment"]["views"] == [] and low["augment"]["chosen"] == "original"
    assert set(low["augment"]["excluded"]) >= {"rot180", "anti_transpose"}


def _taught_for(crop, passes):
    """rot180's and anti_transpose's readers taught `passes` passes from zero, with their rows."""
    out = []
    for v in (2, 7):
        seen = [(ga._view(v, i), ga._view(v, o)) for i, o in _checked(crop)]
        rows = ga._demo_rows(None, seen, "percept", {}, ga.size_rule(seen))
        reader = ga.GridReader(ga.WIDTH)
        for _ in range(passes):
            for s, colour in rows:
                reader.learn(s, colour)
        out.append((reader, rows))
    return out


# --- G3: the finer plateau ------------------------------------------------------------------------


@pytest.mark.parametrize("arm, demos", [("reservoir", _task(5, 6)[0]), ("frame", _task(4, 0)[0])])
def test_g3_the_deficit_runs_past_the_count_plateau_to_the_solve(pools, arm, demos):
    """The near-solves of grid-reading-DESIGN-1221.md (the toy's recolour task 6 on the reservoir
    arm, D6's task 0 on the frame arm): the count plateau, replayed under the same predicate, stops
    them unsolved; the deficit falls at every pass the count is flat, and the build solves them."""
    pool, _ = pools
    (r,), _ = ga.answer_grid_task(copy.deepcopy(pool), demos, [demos[0][0]], arm=arm)
    assert r["stop"] == "solved" and r["demo_solved"] and r["short"] == 0
    trace, cells = _replay(pool, arm, demos, r["passes"])
    counts, deficits = [c for c, _, _ in trace], [d for _, d, _ in trace]
    count_stop = _first_stop(counts, True)
    assert count_stop is not None and count_stop < r["passes"] and counts[count_stop - 1] < cells
    assert counts.index(cells) + 1 == r["passes"] and _first_stop(deficits, False) is None
    for p in range(1, len(counts)):
        if counts[p] <= max(counts[:p]):  # a flat count: the deficit still set a new low
            assert deficits[p] < min(deficits[:p]), p


@pytest.mark.parametrize(
    "arm, demos, stop",
    [
        ("percept", R3, "conflict"),
        ("reservoir", BAD, "conflict"),
        ("frame", BAD, "conflict"),
        ("percept", XOR, "plateau"),
    ],
)
def test_g3_the_deficit_still_stops_where_no_reader_reaches_the_margin(pools, arm, demos, stop):
    pool, _ = pools
    assert ga._refuted(ga.SAME, _checked(demos)) == (stop == "conflict")
    (r,), _ = ga.answer_grid_task(copy.deepcopy(pool), demos, [demos[0][0]], arm=arm)
    assert r["stop"] == stop and not r["demo_solved"] and 0 < r["passes"] < ga.MAX_PASSES
    trace, cells = _replay(pool, arm, demos, r["passes"])
    assert _first_stop([d for _, d, _ in trace], False) == r["passes"]
    assert r["short"] == cells - trace[-1][0] > 0


def test_g3_a_conflict_pairs_deficit_is_constant_to_the_bit(pools):
    """Design 5.3: BAD's two cells read one frame; once the rest pass the margin the deficit is
    exactly the pair's 2 MARGIN, pass after pass."""
    pool, _ = pools
    trace, _ = _replay(pool, "reservoir", BAD, 12)
    tail = [d for _, d, _ in trace[-3:]]
    assert tail == [math.fsum([ga.MARGIN, ga.MARGIN])] * 3


def test_g3_a_conflict_pairs_deficit_is_2_margin_to_the_bit_at_any_lead():
    """Design 5.3: one frame taught two colours, at any float32 scores with the pair on top and
    within the margin: the shortfalls MARGIN - m and MARGIN + m are exact (MARGIN at float32), so
    D is 2 MARGIN to the bit however the pair's lead m swings (a float64 MARGIN misses it)."""
    rnd, s, checked = random.Random(0), np.ones(1, dtype=np.float32), 0
    for _ in range(200):
        top = sorted(rnd.uniform(-6.0, 6.0) for _ in range(2))
        rest = [rnd.uniform(-20.0, top[0] - 2 * ga.MARGIN - 1.0) for _ in range(8)]
        reader = ga.GridReader(1)
        reader.beta[0] = torch.tensor(rest[:3] + [top[1], rest[3], top[0]] + rest[4:])
        if float(reader.beta[0, 3]) - float(reader.beta[0, 5]) < ga.MARGIN:
            checked += 1
            assert math.fsum(ga._shortfalls(reader, [(s, 3), (s, 5)])) == 2 * ga.MARGIN
    assert checked > 50


# --- G4: determinism -----------------------------------------------------------------------------


@pytest.mark.parametrize("arm", ga.ARMS)
def test_g4_determinism(pools, arm):
    pool, _ = pools
    demos, t = _task(3, 12)
    a = ga.answer_grid_task(copy.deepcopy(pool), demos, [t, BAD[0][0]], arm=arm)
    b = ga.answer_grid_task(copy.deepcopy(pool), demos, [t, BAD[0][0]], arm=arm)
    assert a == b


def test_g4_the_held_record_and_the_deficit_are_deterministic(pools):
    pool, _ = pools
    tasks = [_task(4, s, side=6) for s in (0, 1)] + [(BAD, BAD[0][0])]

    def sequence():
        held = ga.HeldSet()
        for demos, t in tasks:
            ga.answer_grid_task(copy.deepcopy(pool), demos, [t], held=held, binding=BIND)
        return json.dumps(held.record())

    assert sequence() == sequence()
    rows = _rows(pool, "reservoir", _task(5, 6)[0])
    reader = ga.GridReader(ga._width(pool, "reservoir"))
    for s, colour in rows * 2:
        reader.learn(s, colour)
    forward = math.fsum(ga._shortfalls(reader, rows))
    assert forward == math.fsum(ga._shortfalls(reader, rows[::-1])) > 0  # row order: no effect


# --- G5: the logs name the predicate --------------------------------------------------------------


def _planted(demos, binding=OLD):
    held, demos = ga.HeldSet(), _checked(demos)
    digest = ga.demo_digest(demos)
    held.keep(ga.GridReader(1), _f(binding), digest, 1, "zero", None, demos, source=SCORED)
    return held


def test_g5_an_unsolved_entry_is_keyed_by_the_solved_predicate(pools, monkeypatch):
    pool, _ = pools
    assert ga.SOLVED == "grid.solved.margin-ln9.v1" and ga._teach_key()["solved"] == ga.SOLVED
    demos, _ = _task(5, 6)
    held = _planted(demos)
    monkeypatch.setattr(ga, "MAX_PASSES", 3)  # the cap binds before the margin
    report, _ = ga.rebind(held, copy.deepcopy(pool), NEW)
    assert report["unsolved"] == [0] and held.rebind_unsolved[0]["teach"] == ga._teach_key()
    report, frames = ga.rebind(held, copy.deepcopy(pool), NEW)
    assert report["unsolved"] == [] and frames == 0  # the same rule: not retried
    old = _planted(demos)  # an entry logged before the predicate was named in the key
    key = {k: v for k, v in ga._teach_key().items() if k != "solved"}
    old.rebind_unsolved.append(
        {"reader": 0, "binding": _f(NEW), "teach": key, "stop": "cap", "passes": 3}
    )
    report, frames = ga.rebind(old, copy.deepcopy(pool), NEW)
    assert report["unsolved"] == [0] and frames > 0 and len(old.rebind_unsolved) == 2


def test_g5_a_covered_entry_names_the_predicate_and_one_without_it_is_read_again(pools):
    pool_a, pool_b = pools
    demos, t = _task(4, 0, side=6)
    held = ga.HeldSet()
    for pool, binding in ((pool_a, OLD), (pool_b, NEW)):  # the wake loop keeps it on both
        ga.answer_grid_task(
            copy.deepcopy(pool), demos, [t], held=held, binding=binding, source=SCORED
        )
    assert [r["binding"] for r in held.readers] == [_f(OLD), _f(NEW)]
    report, _ = ga.rebind(held, copy.deepcopy(pool_b), NEW)
    entry = {"reader": 0, "binding": _f(NEW), "by": 1, "solved": ga.SOLVED}
    assert report["covered"] == [[0, 1]] and held.rebind_covered == [entry]
    assert ga.rebind(held, copy.deepcopy(pool_b), NEW)[1] == 0  # counted: no frame read
    held.rebind_covered = [{k: v for k, v in entry.items() if k != "solved"}]  # as v3, v4 logged
    readers = json.dumps(held.readers)
    report, frames = ga.rebind(held, copy.deepcopy(pool_b), NEW)
    assert report["covered"] == [[0, 1]] and report["rebound"] == [] and frames > 0
    assert held.rebind_covered[1] == entry and json.dumps(held.readers) == readers
    rec = json.loads(json.dumps(held.record()))
    assert rec["schema"] == ga.HELD_SCHEMA == "grid.held.v5"  # merged: v4's stamp + SOLVED
    back, refused = ga.HeldSet.from_record(rec)
    assert refused == [] and json.dumps(back.record()) == json.dumps(rec)
    for schema in ("grid.held.v4", "grid.held.v3"):  # PR 108's v4 and v3 logged no `solved`
        old = dict(rec, schema=schema, rebind_covered=rec["rebind_covered"][:1])
        back, refused = ga.HeldSet.from_record(old)
        assert refused == [] and back.rebind_covered == old["rebind_covered"]
