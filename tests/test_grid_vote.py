"""Vote reds (W1-W13): design grid-vote-DESIGN-1221.md section 5 and "Merge onto 3be1d7fc".

A report-only vote of the bound held readers and the task's own reader, each weighted by its demo
cells not reproduced on THIS task (Hedge, rate sqrt(8 ln N / T)). Since the merge onto 3be1d7fc
(grid-vote-DESIGN-1221.md "Merge onto 3be1d7fc"), "reproduced" is grid-margin's predicate (a lead
of MARGIN), the vote reproduces a demo cell where the candidates that reproduce it hold more than
half the weight, and held candidates not stamped from the scored stream are named. Fixtures are
toy grids (grid-engine-route's 6 x 6 recolour tasks, grid-io R3's bottleneck, grid-augment's crop)
that only test that the code does what it says; nothing here is an ARC task. Every brain is built
with make_brain(..., persist=False).
"""

import copy
import hashlib
import json
import math
import random

import numpy as np
import pytest
import torch

from snn_data_lake.engine.brain import make_reservoir
from snn_data_lake.readout import grid_answer as ga

BIND = {"schema": "test", "n": 256}
HELD = dict(BIND, features=ga.FEATURE_SCHEMA)  # the binding a held reader is read under (1221)
#: The N-5 stamp the Brain's carry needs since 3be1d7fc (exam ruling E1): a scored draw. Toy
#: values; the fixtures are toy tasks, not draws of any stream.
SCORED = {"stream": "scored", "level": "toy", "seed": 0, "sitting": "test-sitting"}


@pytest.fixture(scope="module")
def pool():
    return make_reservoir(0)


def _grid(rnd, h, w):
    return [[rnd.randrange(10) for _ in range(w)] for _ in range(h)]


def _task(rule, seed, n=4, side=6):
    rnd = random.Random(seed)
    demos = []
    for _ in range(n):
        g = _grid(rnd, side, side)
        demos.append((g, rule(g)))
    t = _grid(rnd, side, side)
    return demos, t, rule(t)


def _recolour(g):
    return [[(v + 3) % 10 for v in row] for row in g]


def _near(g):  # one recolour away from _recolour: colour 0 stays 0
    return [[0 if v == 0 else (v + 3) % 10 for v in row] for row in g]


def _up(g):  # scale_up 2x2: every cell drawn as a 2 x 2 block
    return [[g[r // 2][c // 2] for c in range(2 * len(g[0]))] for r in range(2 * len(g))]


A0, N1, A2, N5 = _task(_recolour, 0), _task(_near, 1), _task(_recolour, 2), _task(_near, 5)
UP = _task(_up, 6, side=3)  # 3 x 3 -> 6 x 6: answered and voted through scale_up 2x2's map
# grid-io R3: cells 1 and 7 read one frame and are taught 2 and 3, so no reader reproduces both
R3 = [([[1, 7, 1, 1, 1, 1, 1, 7, 1, 1, 1, 1]], [[1, 2, 1, 1, 1, 1, 1, 3, 1, 1, 1, 1]])]
MIXED = [([[1]], [[1, 1]]), ([[2]], [[2, 2, 2]])]  # no size rule gives both: every test refused
# A carried sequence of (demos, tests, truths): a solve kept as 0; a select hit on 0 (its second
# test is a demo input, so a vote answers it exactly); a refine kept as 1; the bottleneck
# (conflict, nothing kept); a refused task; a refine kept as 2; a select hit on the later reader 1;
# a task read through another size rule's map.
SEQ = [
    (A0[0], [A0[1]], [A0[2]]),
    (A0[0], [N5[1], A0[0][0][0]], [_recolour(N5[1]), A0[0][0][1]]),
    (N1[0], [N1[1]], [N1[2]]),
    (R3, [R3[0][0]], [R3[0][1]]),
    (MIXED, [[[3]]], [[[3, 3]]]),
    (A2[0], [A2[1]], [A2[2]]),
    (N1[0], [N5[1]], [N5[2]]),
    (UP[0], [UP[1]], [UP[2]]),
]


def _run(pool, demos, tests, held, vote, arm="reservoir"):
    p = copy.deepcopy(pool) if arm == "reservoir" else None
    return ga.answer_grid_task(p, demos, tests, arm, held=held, binding=BIND, vote=vote)


def _shas(held):
    return [(r["index"], r["sha256"]) for r in held.readers]


def _sequence(pool, vote):
    """SEQ through one held set: (held, [(results, frames, shas before, shas after)])."""
    held, steps = ga.HeldSet(), []
    for demos, tests, _ in SEQ:
        before = _shas(held)
        results, frames = _run(pool, demos, tests, held, vote)
        steps.append((results, frames, before, _shas(held)))
    return held, steps


@pytest.fixture(scope="module")
def carried(pool):
    return {vote: _sequence(pool, vote) for vote in (False, True)}


def _plain(x):
    """The bytes JSON gives (tuples read as lists): what a child process or the lake would see."""
    return json.dumps(x)


def _off(result):
    return {k: v for k, v in result.items() if k != "vote"}


def test_w1_vote_off_is_the_answer_as_built(pool, carried, monkeypatch):
    (_, off), (_, on) = carried[False], carried[True]
    firsts = [step[0][0] for step in on]  # the fixture reaches every path of the loop
    starts = {r["start"].split()[0] for r in firsts if "start" in r}
    assert starts == {"zero", "selected", "refined"}
    assert any("refused" in r for r in firsts) and any(r.get("stop") == "conflict" for r in firsts)
    assert firsts[-1]["size_rule"] == "scale_up 2x2"
    for (r_on, f_on, *_), (r_off, f_off, *_) in zip(on, off, strict=True):
        assert f_on == f_off  # the vote reads no frame the answer did not read
        for a, b in zip(r_on, r_off, strict=True):
            assert "vote" not in b and ("vote" in a) == ("refused" not in a)
            assert _plain(_off(a)) == _plain(b)  # the answer, byte for byte

    def boom(*args, **kwargs):
        raise AssertionError("vote code ran with the keyword off")

    monkeypatch.setattr(ga, "_add_votes", boom)  # off, no vote code runs
    _, again = _sequence(pool, False)
    assert _plain([s[:2] for s in again]) == _plain([s[:2] for s in off])


def test_w2_the_vote_never_keeps_or_moves_a_held_reader(carried):
    (h_off, _), (h_on, steps) = carried[False], carried[True]
    assert "held 0" in steps[2][0][0]["vote"]["readers"]  # the vote read held readers
    assert _plain(h_on.record()) == _plain(h_off.record())  # readers, uses, marks, logs, next
    assert len(h_on.readers) == 4 and len(h_on.uses) == 2  # the loop kept 0-3; two select hits
    for _, _, before, after in steps:  # every earlier record's bytes, after every voted step
        assert after[: len(before)] == before
    for rec in h_on.readers:
        assert hashlib.sha256(bytes.fromhex(rec["beta_hex"])).hexdigest() == rec["sha256"]


def test_w3_the_weights_read_this_tasks_demos_only(pool):
    held = ga.HeldSet()
    for demos, tests, _ in SEQ[:3]:
        _run(pool, demos, tests, held, False)  # held 0 (recolour), held 1 (near)
    keys = ("readers", "rate", "short", "demo_solved")
    (a,), _ = _run(pool, A2[0], [A2[1]], copy.deepcopy(held), True)
    (b,), _ = _run(pool, A2[0], [N5[1]], copy.deepcopy(held), True)  # another test input
    assert {k: a["vote"][k] for k in keys} == {k: b["vote"][k] for k in keys}
    assert a["vote"]["attempts"] != b["vote"]["attempts"]
    (c,), _ = _run(pool, N1[0], [A2[1]], copy.deepcopy(held), True)  # positive control
    assert c["vote"]["readers"] != a["vote"]["readers"]

    def sequence(scramble):  # grid-engine-route E10's form: the scorer reads truths, the call none
        held, out, scores = ga.HeldSet(), [], []
        for demos, tests, truths in SEQ:
            results, frames = _run(pool, demos, tests, held, True)
            for r, truth in zip(results, truths, strict=True):
                if scramble:
                    truth = [[(v + 1) % 10 for v in row] for row in truth]
                scores.append("vote" in r and r["vote"]["attempts"][0] == truth)
            out.append((results, frames))
        return _plain(out), _plain(held.record()), scores

    base, scrambled = sequence(False), sequence(True)
    assert scrambled[:2] == base[:2]
    assert any(base[2]) and scrambled[2] != base[2]  # the scorer did read other truths


def test_w4_a_held_reader_that_fits_the_demos_gets_the_top_weight(carried):
    _, steps = carried[True]
    (hit,) = steps[6][0]  # N1's demos again: held 1, kept from them, reproduces every cell
    assert hit["start"] == "selected 1"
    readers = hit["vote"]["readers"]
    others = [v for k, v in readers.items() if k != "held 1"]
    assert readers["held 1"]["short"] == 0 and others and min(v["short"] for v in others) > 0
    assert all(readers["held 1"]["weight"] > v["weight"] for v in others)
    (own,) = steps[2][0]  # N1 first met: refined from 0 and solved; held 0 misses cells
    readers = own["vote"]["readers"]
    assert own["demo_solved"] and readers["own"]["short"] == 0 < readers["held 0"]["short"]
    assert readers["own"]["weight"] > readers["held 0"]["weight"]


def test_w5_unbound_and_superseded_readers_are_no_candidates(pool):
    held = ga.HeldSet()
    _run(pool, A0[0], [A0[1]], held, False)  # 0: recolour, kept on this binding
    reader, digest = ga._reader_from(held.readers[0]), held.readers[0]["demo_digest"]
    held.keep(reader, dict(HELD, n=257), digest, 1, "zero", None)  # 1: on another binding
    held.keep(ga.GridReader(4), HELD, "d", 1, "zero", None)  # 2: another width on this one
    held.keep(reader, HELD, digest, 1, "zero", None)  # 3: marked superseded by 0 (by hand)
    held.superseded[3] = 0
    _run(pool, N1[0], [N1[1]], held, False)  # 4: near, kept by the loop
    assert [r["index"] for r in held.readers] == [0, 1, 2, 3, 4]
    live = [f"held {i}" for i, _ in held.bound(HELD, ga._width(pool, "reservoir"))[0]]
    assert live == ["held 0", "held 4"]
    (r,), _ = _run(pool, A2[0], [A2[1]], copy.deepcopy(held), True)
    # grid-margin (merge): the warm start is the reader with the most cells at the margin, 4 (116
    # of A2's 144; 0 has 80, though it answers all 144 right: before the margin, a select hit)
    assert r["start"] == "refined from 4" and list(r["vote"]["readers"]) == [*live, "own"]
    # the superseding reader refused at restore (one weight moved): the mark is inert, 3 votes
    rec = json.loads(_plain(held.record()))
    h = rec["readers"][0]["beta_hex"]
    rec["readers"][0]["beta_hex"] = ("1" if h[0] != "1" else "2") + h[1:]
    back, refused = ga.HeldSet.from_record(rec)
    assert [x["index"] for x in refused] == [0] and back.superseded == {3: 0}
    (r,), _ = _run(pool, A2[0], [A2[1]], back, True)
    assert list(r["vote"]["readers"]) == ["held 3", "held 4", "own"]


def test_w6_determinism(pool, carried):
    _, steps = carried[True]
    _, again = _sequence(pool, True)
    assert _plain([s[:2] for s in again]) == _plain([s[:2] for s in steps])


@pytest.mark.parametrize("arm", ["reservoir", "frame", "percept"])
@pytest.mark.parametrize("which", ["solved", "conflict"])
def test_w7_the_vote_of_one_reader_is_its_answers_first_attempt(pool, arm, which):
    demos, tests = (A0[0], [A0[1], N5[1]]) if which == "solved" else (R3, [R3[0][0]])
    results, _ = _run(pool, demos, tests, None, True, arm=arm)  # no held set: the own reader
    assert results[0]["demo_solved"] is (which == "solved")
    for r in results:
        v = r["vote"]
        assert v["readers"] == {"own": {"short": r["short"], "weight": 1.0}} and v["rate"] == 0.0
        assert v["attempts"][0] == r["attempts"][0] and v["differs"][0] is False
        assert (v["short"], v["demo_solved"]) == (r["short"], r["demo_solved"])
        assert v["unstamped"] == []  # no held set: no held candidate
    if which == "conflict":  # the test is the demo input: the vote's check is not its attempt 1
        wrong = sum(a != b for a, b in zip(v["attempts"][0][0], R3[0][1][0], strict=True))
        assert v["short"] == 2 > wrong == 1  # the pair: one answered right, short of the margin


def test_w8_each_reader_votes_once(carried):
    _, steps = carried[True]
    first, hit, refine, hit1 = (steps[k][0][0] for k in (0, 1, 2, 6))
    assert first["kept"] == 0 and list(first["vote"]["readers"]) == ["own"]  # not also held 0
    assert hit["start"] == "selected 0" and list(hit["vote"]["readers"]) == ["held 0"]
    assert refine["kept"] == 1 and list(refine["vote"]["readers"]) == ["held 0", "own"]
    assert hit1["start"] == "selected 1"
    assert list(hit1["vote"]["readers"]) == ["held 0", "held 1", "held 2"]


def _colours(reader, pool, grid, shape):
    """Each cell's colour as the reader answers it (torch.argmax of the reader's scores)."""
    enc, cache = ga.GridInputMap(), {}
    return [
        [
            int(
                torch.argmax(
                    reader.scores(ga._features(pool, "reservoir", enc.apply(grid, r, c), cache))
                )
            )
            for c in range(shape[1])
        ]
        for r in range(shape[0])
    ]


def _lead(reader, s, colour):
    """A row's lead: its taught colour's score minus the best other colour's (float64)."""
    z = reader.scores(s).double().tolist()
    return z[colour] - max(z[:colour] + z[colour + 1 :])


def _by_hand(colours, weights):
    """Section 1's vote, cell by cell: each candidate's weight on its colour; attempt 1 the colour
    with the most weight (the lower on a tie), confidence its share, attempt 2 the least-confident
    cell (row-major first) set to its runner-up."""
    h, w = len(colours[0]), len(colours[0][0])
    g1, conf, second = [[0] * w for _ in range(h)], [[0.0] * w for _ in range(h)], {}
    for r in range(h):
        for c in range(w):
            share = [0.0] * ga.COLOURS
            for cols, weight in zip(colours, weights, strict=True):
                share[cols[r][c]] += weight
            rank = sorted(range(ga.COLOURS), key=lambda k: (-share[k], k))
            g1[r][c], second[r, c], conf[r][c] = rank[0], rank[1], share[rank[0]]
    weakest = min(((r, c) for r in range(h) for c in range(w)), key=lambda x: conf[x[0]][x[1]])
    g2 = [row[:] for row in g1]
    g2[weakest[0]][weakest[1]] = second[weakest]
    return [g1, g2], conf


def test_w9_the_vote_is_the_hedge_weighted_vote_of_section_1(pool, carried):
    held, steps = carried[True]
    (r,) = steps[2][0]  # N1 first met: the candidates are held 0 and its own reader (kept, 1)
    v = r["vote"]
    demos = [(ga.check_grid(i), ga.check_grid(o)) for i, o in N1[0]]
    p = copy.deepcopy(pool)
    readers = [ga._reader_from(held.readers[k]) for k in (0, 1)]
    rows = ga._demo_rows(p, demos, "reservoir", {})
    hits = [[_lead(x, s, c) >= ga.MARGIN for s, c in rows] for x in readers]  # grid-margin
    counts = [len(rows) - sum(h) for h in hits]
    rate = math.sqrt(8 * math.log(2) / len(rows))
    raw = [math.exp(-rate * (m - min(counts))) for m in counts]
    weights = [x / sum(raw) for x in raw]
    assert v["rate"] == pytest.approx(rate, rel=1e-12)
    assert [e["short"] for e in v["readers"].values()] == counts
    assert [e["weight"] for e in v["readers"].values()] == pytest.approx(weights, rel=1e-12)
    t = ga.check_grid(N1[1])
    attempts, conf = _by_hand([_colours(x, p, t, (6, 6)) for x in readers], weights)
    assert v["attempts"] == attempts
    assert np.allclose(v["confidence"], conf, rtol=1e-12, atol=0)
    # the vote reproduces a demo cell where the candidates that reproduce it hold more than half
    # the weight (merge onto 3be1d7fc: the weighted majority of their margin verdicts)
    missed = sum(
        sum(w for w, h in zip(weights, cell, strict=True) if h) <= 0.5
        for cell in zip(*hits, strict=True)
    )
    assert v["short"] == missed and v["demo_solved"] is (missed == 0)
    # a candidate that reproduces every demo cell with more than half the weight decides them all
    assert counts[1] == 0 and weights[1] > 0.5 and v["demo_solved"] is True


def test_w10_the_brain_passes_the_keyword_and_a_clean_call_votes_alone():
    from snn_data_lake.engine.brain import make_brain

    def run(vote):
        brain = make_brain(seed=0, persist=False, device="cpu")
        return brain, [
            brain.answer_grid_task(d, t, carry=True, vote=vote, source=SCORED)
            for d, t, _ in SEQ[:3]
        ]

    (b_on, on), (b_off, off) = run(True), run(False)
    assert list(on[2][0]["vote"]["readers"]) == ["held 0", "own"]
    assert on[2][0]["vote"]["unstamped"] == []  # the Brain's carry stamps every record it keeps
    for a, b in zip(on, off, strict=True):
        assert _plain([_off(x) for x in a]) == _plain(b) and "vote" not in b[0]
    assert _plain(b_on._grid_held.record()) == _plain(b_off._grid_held.record())
    assert b_on._grid_percepts == b_off._grid_percepts
    res = b_on.reservoir
    before = (res.fingerprint(), res.count, b_on._reservoir_ticks, b_on._reservoir_fp)
    carriers = {k: np.array(v).copy() for k, v in res.carriers().items()}
    held = _plain(b_on._grid_held.record())
    (clean,) = b_on.answer_grid_task(A2[0], [A2[1]], vote=True)  # carry off: the CLEAN read
    assert clean["start"] == "zero" and list(clean["vote"]["readers"]) == ["own"]
    assert _plain(b_on._grid_held.record()) == held
    assert (res.fingerprint(), res.count, b_on._reservoir_ticks, b_on._reservoir_fp) == before
    for k, v in res.carriers().items():
        assert np.array_equal(np.array(v), carriers[k]), k


def _crop(blocks):
    """grid-augment's crop: 4 x 4 grids, background 0 but a bottom-right 2 x 2 block, answered by
    the block; the identity map reads the top-left cells, so the task's own reader cannot fit."""
    pairs = []
    for a, b, c, d in blocks:
        g = [[0] * 4 for _ in range(4)]
        g[2][2], g[2][3], g[3][2], g[3][3] = a, b, c, d
        pairs.append((g, [[a, b], [c, d]]))
    return pairs


CROP = _crop([tuple((k + j) % 9 + 1 for j in range(4)) for k in range(9)])  # a Latin square
((CROP_TEST, CROP_TRUTH),) = _crop([(8, 3, 6, 1)])


def test_w11_with_views_the_vote_is_read_against_the_views_answer():
    (alone,), _ = ga.answer_grid_task(None, CROP, [CROP_TEST], arm="percept", vote=True)
    (views,), _ = ga.answer_grid_task(None, CROP, [CROP_TEST], arm="percept", augment=True)
    (both,), _ = ga.answer_grid_task(
        None, CROP, [CROP_TEST], arm="percept", augment=True, vote=True
    )
    assert _plain(_off(both)) == _plain(views)  # the vote moves no part of the views' answer
    assert both["augment"]["chosen"] == "views" and both["attempts"][0] == CROP_TRUTH
    assert both["vote"]["attempts"] == alone["vote"]["attempts"]  # the own reader alone votes
    assert alone["vote"]["differs"][0] is False  # against its own reader's answer
    assert both["vote"]["differs"][0] is True  # against the views' answer
    assert both["vote"]["differs"] == [
        a != b for a, b in zip(both["vote"]["attempts"], both["attempts"], strict=True)
    ]


# ---- merge onto 3be1d7fc (grid-vote-DESIGN-1221.md "Merge onto 3be1d7fc") ------------------------


def _identity(g):
    return [row[:] for row in g]


def _copier(width, lead):
    """A planted reservoir-arm reader that scores `lead` on the colour of the cell it reads, 0 on
    the rest: the cell's own symbol lines of the frame block (u / sqrt(5), after the bias line)."""
    reader = ga.GridReader(width)
    for k in range(ga.COLOURS):
        reader.beta[1 + k, k] = lead * math.sqrt(5.0)
    return reader


@pytest.mark.parametrize("lead", [1.0, 3.0])
def test_w12_the_vote_counts_read_the_margin(pool, lead):
    """grid-margin's predicate in the counts (`_shortfalls`): a held copier at a lead of 1 answers
    every demo cell of an identity task right and reproduces none, so its count is every cell and
    the own reader holds the weight; at a lead of 3 it reproduces every cell and is selected, the
    one candidate."""
    demos, t, _ = _task(_identity, 7, n=2, side=3)
    held, width = ga.HeldSet(), ga._width(pool, "reservoir")
    held.keep(_copier(width, lead), HELD, "planted", 1, "zero", None)
    rows = ga._demo_rows(
        copy.deepcopy(pool),
        [(ga.check_grid(i), ga.check_grid(o)) for i, o in demos],
        "reservoir",
        {},
    )
    copier = ga._reader_from(held.readers[0])
    assert all(int(torch.argmax(copier.scores(s))) == c for s, c in rows)  # every colour right
    (r,), _ = _run(pool, demos, [t], held, True)
    v = r["vote"]
    if lead < ga.MARGIN:
        assert r["start"] == "zero" and r["demo_solved"]  # no cell at the margin: no warm start
        assert v["readers"]["held 0"]["short"] == len(rows) and v["readers"]["own"]["short"] == 0
        assert v["readers"]["own"]["weight"] > 0.5 > v["readers"]["held 0"]["weight"]
    else:
        assert r["start"] == "selected 0"
        assert v["readers"] == {"held 0": {"short": 0, "weight": 1.0}} and v["short"] == 0


def test_w13_unstamped_held_readers_vote_and_are_named(pool):
    """The source rules (3be1d7fc, exam ruling E3): a rebind skips a held record not stamped from
    the scored stream; select reads it. The vote, a report, reads what select reads: such a record
    is a candidate, and its label is named in `unstamped` (no stamp, or another stream)."""
    held = ga.HeldSet()
    _run(pool, A0[0], [A0[1]], held, False)  # 0: kept by a direct module call, unstamped
    reader, digest = ga._reader_from(held.readers[0]), held.readers[0]["demo_digest"]
    held.keep(reader, HELD, digest, 1, "zero", None, source=dict(SCORED, stream="dev"))  # 1
    held.keep(reader, HELD, digest, 1, "zero", None, source=SCORED)  # 2: scored
    assert [r["source"] for r in held.readers] == [None, dict(SCORED, stream="dev"), SCORED]
    (r,), _ = _run(pool, N1[0], [N1[1]], held, True)
    assert list(r["vote"]["readers"])[:3] == ["held 0", "held 1", "held 2"]
    assert r["vote"]["unstamped"] == ["held 0", "held 1"]


#: The files allowed to read a result's "vote" (reviewer D, PR 152): the vote is report only, so
#: no scorer, tool or engine path may pick it up quietly. The first caller that reads it (rung C)
#: arrives as its own design and is added here with that design's name.
VOTE_READERS = {"src/snn_data_lake/readout/grid_answer.py"}


def test_w14_vote_read_only_where_listed():
    import ast
    import pathlib

    root = pathlib.Path(__file__).resolve().parents[1]
    readers = set()
    for path in [*root.joinpath("src").rglob("*.py"), *root.joinpath("tools").rglob("*.py")]:
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            sub = isinstance(node, ast.Subscript) and isinstance(node.slice, ast.Constant)
            get = (
                isinstance(node, ast.Call)
                and isinstance(node.func, ast.Attribute)
                and node.func.attr in ("get", "pop", "setdefault")
                and node.args
                and isinstance(node.args[0], ast.Constant)
            )
            key = node.slice.value if sub else node.args[0].value if get else None
            if key == "vote":
                readers.add(path.relative_to(root).as_posix())
    assert readers == VOTE_READERS
