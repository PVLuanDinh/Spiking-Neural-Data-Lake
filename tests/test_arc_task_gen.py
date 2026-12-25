"""Reds for instruments/arc_task_gen.py (arc-task-generator-DESIGN-1215.md r2 section 6, 9, 10).

Red (b) re-checks with a SECOND implementation of the primitives written here on plain
nested lists, so a shared bug cannot pass both.
"""

import ast
import json
import pathlib
import random

import pytest

from snn_data_lake.instruments import arc_task_gen as G

# ---- second, independent implementation (plain lists, from the definitions) ----


def _l(g):
    return [list(r) for r in g]


def r90(g):
    h, w = len(g), len(g[0])
    return [[g[h - 1 - r][c] for r in range(h)] for c in range(w)]


def fh(g):
    return [list(reversed(r)) for r in g]


def tr(g):
    return [[g[r][c] for r in range(len(g))] for c in range(len(g[0]))]


def sh(g, dr, dc, fill, wrap):
    h, w = len(g), len(g[0])
    out = [[fill] * w for _ in range(h)]
    for r in range(h):
        for c in range(w):
            nr, nc = r + dr, c + dc
            if wrap:
                out[nr % h][nc % w] = g[r][c]
            elif 0 <= nr < h and 0 <= nc < w:
                out[nr][nc] = g[r][c]
    return out


FILL = "F"
MOVES = [
    lambda g: g,
    r90,
    lambda g: r90(r90(g)),
    lambda g: r90(r90(r90(g))),
    fh,
    lambda g: list(reversed(g)),
    tr,
    lambda g: r90(r90(tr(g))),
] + [
    (lambda g, d=d, wr=wr: sh(g, d[0], d[1], FILL, wr))
    for d in ((0, 1), (0, -1), (1, 0), (-1, 0))
    for wr in (False, True)
]


def outputs_2(demos, test_in):
    outs = set()
    words = [[]] + [[a] for a in MOVES] + [[a, b] for a in MOVES for b in MOVES]
    words += [[a, b, c] for a in MOVES for b in MOVES for c in MOVES]
    for word in words:

        def run(g, word=word):
            for mv in word:
                g = mv(g)
            return g

        m, ok = {}, True
        for i, o in demos:
            p = run(_l(i))
            if (len(p), len(p[0])) != (len(o), len(o[0])):
                ok = False
                break
            for rp, ro in zip(p, o, strict=True):
                for a, b in zip(rp, ro, strict=True):
                    if m.setdefault(a, b) != b:
                        ok = False
        if not ok:
            continue
        p = run(_l(test_in))
        outs.add(
            None
            if any(v not in m for r in p for v in r)
            else tuple(tuple(m[v] for v in r) for r in p)
        )
    return outs


def _task(t):
    demos = [(G._tup(d["input"]), G._tup(d["output"])) for d in t["train"]]
    return demos, G._tup(t["test"][0]["input"]), G._tup(t["test"][0]["output"])


# ---- reds ----


def test_a_determinism():
    for lv in G.LEVELS:
        one = json.dumps(G.generate(lv, "scored", 7, 6), sort_keys=True).encode()
        assert one == json.dumps(G.generate(lv, "scored", 7, 6), sort_keys=True).encode()
    assert G.generate("A1", "scored", 7, 4)[0] != G.generate("A1", "predrop", 7, 4)[0]


@pytest.mark.parametrize("level", G.LEVELS)
def test_b_independent_recheck(level):
    tasks, _ = G.generate(level, "scored", 3, 10)
    for t in tasks:
        demos, ti, to = _task(t)
        assert outputs_2(demos, ti) == {to}  # rule 1 by the second implementation
        assert to != ti and all(o != to and o != i for i, o in demos)  # rule 2
        cells = [
            {(r, c): v for r, row in enumerate(i) for c, v in enumerate(row)} for i, _ in demos
        ]
        assert any(
            all(d.get((r, c)) != v for d in cells)
            for r, row in enumerate(ti)
            for c, v in enumerate(row)
        )


@pytest.mark.parametrize("level", G.LEVELS)
def test_b_checker_agrees_on_raw_draws(level):
    """C's outputs equal the second implementation's on raw draws (accepted or refused)."""
    rng = random.Random("test.raw")
    for k in range(12):
        _p, demos, ti, _to, _pal = G._draw(level, rng, k % len(G.A2_PROGRAMS))
        assert G.test_outputs(demos, ti) == outputs_2(demos, ti)


def test_c_ambiguous_refused():
    # flip_v vs rot180: demo rows are palindromic in the demos but not in the test
    demos = [(((1, 0, 1), (0, 0, 0), (2, 0, 2)), None)]
    demos = [(i, G.run_program("flip_v", i)) for i, _ in demos]
    ti = ((1, 2, 0), (0, 0, 0), (0, 0, 1))
    assert len(G.test_outputs(demos, ti)) > 1
    assert not G.rule_1("flip_v", demos, ti, G.run_program("flip_v", ti))


def test_c_fill_vs_wrap_refused():
    # exiting edge all background in every demo: fill and wrap look the same (ambiguous)
    ins = [((1, 2, 0), (3, 0, 0), (0, 4, 0)), ((0, 5, 0), (6, 0, 0), (7, 8, 0))]
    demos = [(i, G.run_program("shift+0+1", i)) for i in ins]
    ti = ((1, 0, 2), (0, 3, 4), (5, 0, 0))
    assert not G.rule_1("shift+0+1", demos, ti, G.run_program("shift+0+1", ti))
    assert not G._visible("shift+0+1", demos)


def test_d_baseline_solvable_dropped(monkeypatch):
    """A non-ceiling baseline hit drops the task (planted hit on the first draw only)."""
    truth, calls = {}, []
    real_hits = G._baseline_hits

    def planted(level, stream, seed, draw_no, demos, ti, to):
        bseed, hits = real_hits(level, stream, seed, draw_no, demos, ti, to)
        calls.append(draw_no)
        truth["first"] = truth.get("first", to)
        if draw_no == 0:
            hits["random_palette"] = True
        return bseed, hits

    monkeypatch.setattr(G, "_baseline_hits", planted)
    tasks, rep = G.generate("A2", "scored", 1, 1)
    assert rep["redraws"]["baseline"] == 1 and calls == [0, 1]
    assert G._tup(tasks[0]["test"][0]["output"]) != truth["first"]


def test_h_a1_ceiling_never_drops():
    _, report = G.generate("A1", "scored", 5, 20)
    assert report["ceilings"] == ["demo_colour_map"]
    assert report["pre_drop_hits"]["demo_colour_map"] == report["pre_drop_draws"]
    assert report["redraws"]["baseline"] == 0


def test_e_leakage_refused():
    tasks, _ = G.generate("A2", "scored", 9, 5)
    teach, _ = G.generate("A2", "teach", 9, 3, _allow_teach=True)
    lower, _ = G.generate("A1", "scored", 9, 3)
    fixture = [[1, 2], [3, 4]]
    learned = [t["test"][0]["input"] for t in tasks] + [t["test"][0]["output"] for t in tasks]
    learned += [d[k] for t in teach + lower for d in t["train"] for k in ("input", "output")]
    learned.append(fixture)
    again, rep = G.generate("A2", "scored", 9, 5, learned=learned)
    assert rep["redraws"]["leak"] > 0
    bad = {G._tup(g) for g in learned}
    for t in again:
        assert (
            G._tup(t["test"][0]["input"]) not in bad and G._tup(t["test"][0]["output"]) not in bad
        )


def test_e_within_call_demos_are_learned():
    """A later task's test grid never repeats an earlier task's demo grid (design section 10)."""
    for level in G.LEVELS:
        for seed in range(30):
            tasks, _ = G.generate(level, "scored", seed, 20)
            seen = set()
            for t in tasks:
                for g in (t["test"][0]["input"], t["test"][0]["output"]):
                    assert G._tup(g) not in seen, (level, seed, t["id"])
                seen.update(G._tup(d[k]) for d in t["train"] for k in ("input", "output"))


def test_f_examinee_paths_do_not_import_generator():
    """No module outside instruments/ imports the generator."""
    src = pathlib.Path(G.__file__).resolve().parents[1]
    offenders = []
    for p in src.rglob("*.py"):
        if p.parent.name == "instruments":
            continue
        for node in ast.walk(ast.parse(p.read_text(encoding="utf-8"))):
            names = []
            if isinstance(node, ast.Import):
                names = [a.name for a in node.names]
            elif isinstance(node, ast.ImportFrom):
                names = [node.module or ""] + [a.name for a in node.names]
            if any("arc_task_gen" in n for n in names):
                offenders.append(str(p))
    assert not offenders


def test_f_examinee_view_strips_outputs():
    t = G.generate("A1", "scored", 2, 1)[0][0]
    v = G.examinee_view(t)
    assert "output" not in v["test"][0] and v["train"] == t["train"]
    assert v["id"].startswith("task-") and "A1" not in v["id"]


def test_predrop_counts_rule_1_3_draws():
    rep = G.predrop_rate("A1", "predrop", 0, 30)
    assert rep["draws"] == 30 and rep["hits"]["demo_colour_map"] == 30
    assert rep == G.predrop_rate("A1", "predrop", 0, 30)


def test_g_shift_round_trip_and_fill():
    g = ((1, 2, 3), (4, 5, 6), (7, 8, 9))
    assert G._shift(g, 0, 1) == ((0, 1, 2), (0, 4, 5), (0, 7, 8))
    assert G._shift(g, -1, 0) == ((4, 5, 6), (7, 8, 9), (0, 0, 0))
    assert G._shift(G._shift(g, 1, 0, wrap=True), -1, 0, wrap=True) == g
    assert [list(r) for r in G._shift(g, 1, 0)] == sh(_l(g), 1, 0, 0, False)


def test_i_flip_v_identity_refused():
    sym = ((1, 2, 1), (3, 0, 3), (1, 2, 1))  # flip_v-invariant
    demos = [(sym, G.run_program("flip_v", sym))]
    assert isinstance(G.run_program("flip_v", sym), tuple)  # normalised _flip_v slice
    assert not G.rule_2("flip_v", demos, sym, G.run_program("flip_v", sym))


def test_a2_round_robin():
    _, rep = G.generate("A2", "scored", 4, 20)
    names = [p["program"] for p in rep["programs"]]
    assert all(names.count(p) == 2 for p in G.A2_PROGRAMS)


@pytest.mark.parametrize("stream", ["teach", "Teach", "teach ", "train", "Dev"])
def test_n1_teach_stream_refused(stream):
    with pytest.raises(G.GenRefused, match="no teach stream"):
        G.generate("A1", stream, 0, 1)
    with pytest.raises(G.GenRefused, match="no teach stream"):
        G.predrop_rate("A1", stream, 0, 1)


def test_dev_stream_is_not_the_scored_stream():
    """R3 lens A: a DEV read draws "dev", never "scored", so no counted task is exposed."""
    for seed in (0, 7):
        dev = G.generate("A1", "dev", seed, 20)[0]
        scored = G.generate("A1", "scored", seed, 20)[0]
        key = [repr((t["train"], t["test"])) for t in dev]
        assert not set(key) & {
            repr((t["train"], t["test"])) for t in scored
        }  # no shared task at all
        assert all(t["id"].startswith("dev-A1-") for t in dev)
