"""G3 memory units (design r4, docs/handoff/g3-memory-units-1228/, signed by A and B 2026-12-28):
grown units that keep something across the turns of an episode, as test arms, off by default.

Exposed fixture seed 9900 and throwaway homes only; nothing here is a measurement."""

import copy
import hashlib
import json
from dataclasses import replace
from types import SimpleNamespace

import pytest
import test_g3_growth_fix as plain
from test_g3_growth_fix import SEED, V1, V3, _brain, release_brain_cycles  # noqa: F401
from test_one_grower_t6b import _admission

from snn_data_lake.growth import feed_readout as fr
from snn_data_lake.growth import grower as gr
from snn_data_lake.growth import grown_cascade as cascade
from snn_data_lake.growth import grown_code as gc
from snn_data_lake.growth import growth_loop as gl
from snn_data_lake.growth import neuron_zoo as nz
from snn_data_lake.growth.grown_cascade import Link, check_snapshot, unit_from_birth_row
from snn_data_lake.instruments.shared_home import mark_mixed
from snn_data_lake.readout import inseparable_problem as ip
from snn_data_lake.readout import posed_problem as pp
from snn_data_lake.readout import taught_problems as tp
from snn_data_lake.substrate import home
from snn_data_lake.substrate.binlog import unpack_episode

PID = "i.S1C0.f64"
JAR = [("jar", "context"), ("elm", "context"), ("fig", "context"), ("which kept", "probe")]


@pytest.fixture
def brain():
    with home.throwaway_home():
        b = _brain()
        try:
            yield b
        finally:
            if not getattr(b, "_r2_draft_closed", False):
                b.close()


def _pose(brain, kind="alif", pid=PID, law=V3, fix=None, **loop):
    problem, labels = tp.resolve(pid), list(brain.brain._ixn.responses)
    factory = {
        "problem_id": pid,
        "labels": labels,
        "seed": SEED,
        "arm": "RSTDP_D",
        "population_origin": "born",
        "units": [],
        "birth_rows": [],
        "w_feed": [[] for _ in range(256)],
        "t_post_g": 13.0,
        "source_signs": dict.fromkeys(labels, 1),
        "attachments": [],
        "out_eligible": [],
        "reader_code": pp.READER_CODE_VRLS,
    }
    back = [{"source": labels[-1], "sign": 1, "weight": 0.2, "delay": 0}]
    projections = {str(i): {"feed": [0.0] * 256, "return": back} for i in range(135)}
    projections, block = fr.apply_feed_law(
        brain.reservoir, SEED, pid, 9, projections, **({} if law == V1 else {"name": law})
    )
    return problem, {
        "factory": factory,
        "teach_schedule": tuple(
            tuple(tuple(e) for e in epoch) for epoch in problem.teach_epochs(SEED, 4)
        ),
        "projections": projections,
        "unit_arm": "BATCH9",
        "k": 8,
        "diagnosis": False,
        "epochs": 1,
        "attempt_first": True,
        "admission": _admission(SEED),
        "feed_law": block,
        "growth_fix": {"source": f"memory.{kind}.v2", "restart": "start_weights.v1"}
        if fix is None
        else fix,
        **loop,
    }


def _teach(brain, pid, episodes):
    actor = brain._g9_actors[pid]
    for episode in episodes:
        brain.learn_part_d_episode(
            pid,
            episode,
            neuron_mask=[True] * len(actor.reader.learner.neurons),
            return_mask=[True] * (0 if actor.port is None else len(actor.port.rows)),
            return_neutered=False,
        )


def _grown(brain, kind="alif", pid=PID, before=8):
    """`pid` posed, `before` episodes taught without units, then one batch grown."""
    problem, kw = _pose(brain, kind, pid)
    loop = brain.grower.pose_taught(brain, problem, **kw)
    loop._ran = True
    loop.ledger.open_problem(pid, loop.n_codes)
    lessons = [e for epoch in kw["teach_schedule"] for e in epoch]
    _teach(brain, pid, lessons[:before])
    assert loop._grow()
    return loop, brain._g9_actors[pid], lessons[before:]


def _asked(episode):
    return [[t.text, t.role, None] for t in episode]


def _rows(pid=PID):
    """The posed teach and read rows of `pid`, as the lake holds them."""
    log = [unpack_episode(r[1:]) for r in home._log().replay() if r[:1] == home._T_EPISODE]
    rows = [json.loads(e["source"]) for e in log if e.get("kind") == "posed_problem"]
    return [r for r in rows if r.get("op") in ("teach", "read") and r.get("problem_id") == pid]


# ---- what the units do ---------------------------------------------------------------------------


@pytest.mark.parametrize("kind", ["alif", "lif"])
def test_the_posed_brain_holds_the_cue_with_each_kind_and_not_with_its_partner(brain, kind):
    _, actor, lessons = _grown(brain, kind)
    assert [u.cell for u in actor.units] == [kind] * 9
    assert [u.sign for u in actor.units] == [1] * 8 + [-1]
    _teach(brain, PID, lessons[:16])
    episodes = tuple(tp.resolve(PID).episodes(SEED, "future"))[:16]
    right = sum(actor.read_held(_asked(e)) == e[-1].label for e in episodes)
    assert right == 16 if kind == "alif" else right <= 12


def test_the_state_starts_with_the_episode_and_steps_once_per_turn(brain, monkeypatch):
    _, actor, lessons = _grown(brain)
    made, real = [], nz.MemoryCells

    class Spy(real):
        def __init__(self, units):
            super().__init__(units)
            self.steps = []
            made.append(self)

        def step(self, text, role):
            self.steps.append((text, role))
            return super().step(text, role)

    monkeypatch.setattr(nz, "MemoryCells", Spy)
    turns = _asked(lessons[0])
    others = _asked(lessons[1])
    answers = [actor.read_held(t) for t in (turns, others, turns, others)]
    assert answers[:2] == answers[2:]
    # a lesson asked again needs no cells: who spiked is a function of its turns (`memory_spikes`)
    assert [cells.steps for cells in made] == [[(t, r) for t, r, _ in x] for x in (turns, others)]
    assert made[0].state() != made[-1].state()


def test_the_kept_spikes_are_bounded_by_their_turns(monkeypatch):
    units = (_unit(words=("jar",)), _unit(uid=7, words=("pen",)))
    episodes = [[["jar", "context", None], [word, "probe", None]] for word in ("elm", "pen", "ash")]
    monkeypatch.setattr(gc, "_SPIKES", [])
    monkeypatch.setattr(gc, "_SPIKE_TURNS", 4)
    for turns, kept in zip(episodes, (2, 4, 2), strict=True):
        cells = nz.MemoryCells(units)
        steps = [cells.step(text, role) for text, role, _ in turns]
        said = gc.memory_spikes(units, turns)
        assert [{k: k in now for k in (0, 7)} for now in said] == steps
        assert gc._SPIKES[0][1]["turns"] == kept
    assert gc.memory_spikes(units, episodes[2]) is said


@pytest.mark.parametrize("kind", nz.MEMORY_KINDS)
def test_a_cell_is_its_neuron_zoo_class_stepped_by_the_words_of_the_turn(kind):
    """Three of its words at the first turn, then none, then one at the probe."""
    unit = _unit(kind, words=("jar", "pen", "which"))
    turns = [("jar pen which", "context"), ("elm", "context"), ("which kept", "probe")]
    cells, alone = nz.MemoryCells((unit,)), nz.MEMORY_KINDS[kind]()
    for (text, role), current in zip(turns, (3.0, 0.0, 1.0), strict=True):
        assert cells.step(text, role) == {0: bool(alone.step(current))}
    silent = nz.MemoryCells((_unit(kind, words=("jar",), active=False),))
    assert not any(silent.step("jar", "probe")[0] for _ in range(3))


def _unit(cell="alif", uid=0, words=("jar",), **kw):
    on = {ip._bucket(w) for w in words}
    fields = {"threshold": 1.0, "window": 1, "sign": 1, "out": (0.0,), "depth": 1, "chain": 1}
    w_in = tuple(float(i in on) for i in range(ip.N_IN))
    return gc.GrownUnit(unit_id=uid, w_in=w_in, **{**fields, "pre": (gc.MemoryCell(cell),), **kw})


# ---- the source ----------------------------------------------------------------------------------


def _taught(n=16):
    lessons = [e for epoch in tp.resolve(PID).teach_epochs(SEED, 2) for e in epoch][:n]
    return [[(t.text, t.role) for t in e] for e in lessons], [e[-1].label for e in lessons]


def test_the_source_reads_the_taught_episodes_and_their_labels_only():
    episodes, labels = _taught()
    kept, evals = gl.memory_batch(episodes, labels, SEED, PID, 0, 9, "memory.alif.v2", 9, 5)
    assert [u.unit_id for u in kept] == list(range(5, 14)) and evals
    assert gl.memory_batch(episodes, labels, SEED, PID, 0, 9, "memory.alif.v2", 9, 5)[0] == kept
    met = {ip._bucket(w) for e in episodes for t, _ in e for w in t.split()}
    for u in kept:
        on = {i for i, w in enumerate(u.w_in) if w}
        assert (
            1 <= len(on) <= gl.MEMORY_WORDS
            and on <= met
            and set(u.w_in) <= {0.0, gl.MEMORY_DRIVE_V2}
        )
    flipped = [labels[0] if y != labels[0] else "other" for y in labels]

    def sets(kind, y):
        return [u.w_in for u in gl.memory_batch(episodes, y, SEED, PID, 0, 9, kind, 9)[0]]

    assert sets("memory.alif.v2", labels) != sets("memory.alif.shuffled.v2", labels)
    assert sets("memory.alif.v2", labels) == sets("memory.alif.v2", flipped)


def test_every_arm_gives_nine_units_of_its_cell():
    episodes, labels = _taught(8)
    for kind, (cell, _) in gl.MEMORY_SOURCES.items():
        units, _ = gl.memory_batch(episodes, labels, SEED, PID, 0, 9, kind, 9)
        assert len(units) == 9 and {u.cell for u in units} == {cell}


@pytest.mark.parametrize("name", ["alif", "alif.shuffled", "lif"])
def test_a_v2_unit_is_driven_a_tenth_over_its_threshold_and_v1_stays(name):
    episodes, labels = _taught()
    units, _ = gl.memory_batch(episodes, labels, SEED, PID, 0, 9, f"memory.{name}.v2", 9)
    assert {w for u in units for w in u.w_in} == {0.0, 1.1}
    old, _ = gl.memory_batch(episodes, labels, SEED, PID, 0, 9, "memory.alif.v1", 9)
    assert {w for u in old for w in u.w_in} == {0.0, 1.0}
    alone = nz.MEMORY_KINDS[units[0].cell]()
    assert alone.v_threshold == 1.0 and alone.step(1.1) == 1


def _mixed_texts(part):
    return [" ".join(t.text for t in e) for e in part]


def test_the_mixed_problem_draws_the_looks_own_texts():
    """The same lessons and questions as the cue_texts.py that both looks used."""
    import types
    from pathlib import Path

    root = Path(__file__).parents[1]
    look = types.ModuleType("cue_texts")
    source = root / "docs/handoff/d2/slow_quarter_1229/cue_texts.py.txt"
    exec(source.read_text(encoding="utf-8"), look.__dict__)
    problem = tp.resolve("i.S1C0.mixed")
    texts, ys = look.texts(SEED, 1, (16, 64), 32, 64)
    mine = [e for epoch in problem.teach_epochs(SEED, 4) for e in epoch]
    mine += problem.episodes(SEED, "future")
    assert _mixed_texts(mine) == [" ".join(t for t in e if t is not None) for e in texts]
    assert [e[-1].label for e in mine] == [tp.LABELS[y] for y in ys["cue"]]


def test_the_mixed_problem_gives_its_answer_by_the_cue_alone_and_new_words_last():
    problem = tp.resolve("i.S1C0.mixed")
    lessons = [e for epoch in problem.teach_epochs(SEED, 60) for e in epoch]
    exam, asked = problem.episodes(SEED, "validation"), problem.episodes(SEED, "future")
    assert (len(lessons), len(exam), len(asked)) == (480, 32, 128)
    assert [problem.presentations(SEED, s) for s in ("validation", "future")] == [32, 128]
    for part in (lessons, exam, asked[:64], asked[64:]):
        by = {}
        for e in part:
            by.setdefault(tuple(t.text for t in e[1:]), []).append((e[0].text, e[-1].label))
            assert 18 <= len(e) <= 66 and [t.role for t in e[:-1]] == ["context"] * (len(e) - 1)
        assert all(len(set(v)) == 2 and len({y for _, y in v}) == 2 for v in by.values())
    words = [{t.text for e in p for t in e[1:-1]} for p in (lessons, exam, asked[:64], asked[64:])]
    assert len(words[0]) == tp.MIXED_TAUGHT and words[1] <= words[0] and words[2] <= words[0]
    assert 6 <= len(words[3] - words[0]) <= tp.MIXED_NEW
    assert not set(_mixed_texts(exam)) & set(_mixed_texts(asked))


def test_the_mixed_problem_grows_v2_units_in_a_brain(brain):
    fix = {"source": "memory.alif.v2", "restart": "start_weights.v1"}
    problem, kw = _pose(brain, pid="i.S1C0.mixed", fix=fix)
    loop = brain.grower.pose_taught(brain, problem, **kw)
    loop._ran = True
    loop.ledger.open_problem(problem.id, loop.n_codes)
    _teach(brain, problem.id, [e for epoch in kw["teach_schedule"] for e in epoch][:3])
    assert loop._grow()
    units = brain._g9_actors[problem.id].units
    assert len(units) == 9 and {u.cell for u in units} == {"alif"}
    assert {w for u in units for w in u.w_in} == {0.0, 1.1}
    (right,) = brain._g9_actors[problem.id].held_output(
        [_asked(problem.episodes(SEED, "future")[0])]
    )
    assert right[0] in tp.LABELS


def test_the_source_reads_no_more_than_was_taught(brain, monkeypatch):
    seen, real = [], gl.memory_batch
    monkeypatch.setattr(
        gl, "memory_batch", lambda eps, y, *a, **k: seen.append((eps, y)) or real(eps, y, *a, **k)
    )
    _, _, _ = _grown(brain, before=3)
    lessons = [e for epoch in tp.resolve(PID).teach_epochs(SEED, 1) for e in epoch][:3]
    assert seen == [
        ([[(t.text, t.role) for t in e] for e in lessons], [e[-1].label for e in lessons])
    ]


def test_nothing_grows_before_a_lesson(brain):
    with pytest.raises(gl.LedgerError, match="MEMORY_UNTAUGHT"):
        _grown(brain, before=0)


# ---- the journal, the rebuild, the restart -------------------------------------------------------


def _live_state(monkeypatch, brain, episode):
    """The memory state at the end of `episode`, taken from the engine's own teach."""
    got, real = [], nz.MemoryCells

    class Spy(real):
        def __init__(self, units):
            super().__init__(units)
            got.append(self)

    with monkeypatch.context() as m:
        m.setattr(nz, "MemoryCells", Spy)
        _teach(brain, PID, [episode])
    return got[-1].state()


def test_the_state_is_rebuilt_from_its_row_alone_also_after_a_restart(monkeypatch):
    with home.throwaway_home():
        b = _brain()
        _, actor, lessons = _grown(b)
        assert all("memory" not in r for r in _rows())  # taught before a memory unit was there
        live = _live_state(monkeypatch, b, lessons[0])
        turns = _asked(lessons[1])
        saved, answer = pp.unit_rows(actor.units), actor.read_held(turns)
        b.close()
        b = _brain()
        try:
            again = b._g9_actors[PID]
            assert pp.unit_rows(again.units) == saved and again.read_held(turns) == answer
            row = _rows()[-1]
            assert gc.reconstruct_state(again.units, row["turns"], row["memory"]) == live
            dropped = row["turns"][:5] + row["turns"][6:]
            swapped = [*row["turns"][:5], row["turns"][6], row["turns"][5], *row["turns"][7:]]
            changed = copy.deepcopy(row["turns"])
            changed[5][0] = "zzz"
            for red in (dropped, swapped, changed):
                with pytest.raises(ValueError, match="stale_state"):
                    gc.reconstruct_state(again.units, red, row["memory"])
        finally:
            b.close()


def test_turns_that_leave_the_state_the_same_are_still_refused():
    """The unit hears no filler, so only the digest can see that two of them were swapped."""
    units, swapped = (_unit(words=("jar",)),), [JAR[0], JAR[2], JAR[1], JAR[3]]
    digest = gc.turns_digest(JAR)
    same = gc.reconstruct_state(units, swapped, gc.turns_digest(swapped))
    assert gc.reconstruct_state(units, JAR, digest) == same
    with pytest.raises(ValueError, match="stale_state"):
        gc.reconstruct_state(units, swapped, digest)


def test_a_row_without_its_digest_or_with_another_is_refused(brain):
    _, actor, lessons = _grown(brain)
    _teach(brain, PID, lessons[:1])
    row = _rows()[-1]
    assert row["memory"] == gc.turns_digest(row["turns"])
    actor.validate_effect(row)
    bare = {k: v for k, v in row.items() if k != "memory"}
    with pytest.raises(pp.PosedRefused, match="MEMORY_ROW"):
        actor.validate_effect(bare)
    with pytest.raises(pp.PosedRefused, match="stale_state"):
        actor.validate_effect({**row, "turns": row["turns"][1:]})


def test_the_retention_read_names_its_turns_and_leaves_no_trace(brain):
    """Learning off on a solved problem: this read goes past the door that adds the key."""
    loop, actor, lessons = _grown(brain, pid="i.S1C0.f16")
    before = actor.held_output([_asked(lessons[0])])
    ((answer, label),) = loop.learner._retention_read("i.S1C0.f16", lessons[0])
    assert answer in actor.reader.labels and label == lessons[0][-1].label
    assert actor.held_output([_asked(lessons[0])]) == before


def test_the_chat_write_back_refuses_another_memory(brain):
    _loop, actor, _lessons = _grown(brain, pid="i.S1C0.f16")
    rows = pp.unit_rows(actor.segment_units())
    context = {"problem_id": "i.S1C0.f16", "units": rows}
    ixn = SimpleNamespace(_g9_context=context, responses=actor.reader.labels)
    pp.sync_actor_context(ixn, brain._g9_actors)
    context["units"] = json.loads(json.dumps(rows).replace('"alif"', '"lif"'))
    assert context["units"] != rows
    with pytest.raises(pp.PosedRefused, match="chat changed immutable population"):
        pp.sync_actor_context(ixn, brain._g9_actors)


def test_another_problem_on_the_shared_pool_and_a_restart():
    """Reviewer E's probe: c1d grows plain units, then f16 memory units beside them. c1d's rows name
    their digest from that admission on; both answer the same after a restart, and rows rebuild."""
    pid = "i.S1C0.f16"
    with home.throwaway_home():
        b = _brain(port=True)
        problem, kw = plain._pose(b, "c1d", t_post_g=15.0)
        first = b.grower.pose_taught(b, problem, **kw)
        first._ran = True
        first.ledger.open_problem("c1d", first.n_codes)
        assert first._grow()
        other = [e for epoch in kw["teach_schedule"] for e in epoch]
        _teach(b, "c1d", other[:4])
        problem, kw = _pose(b, pid=pid)
        kw["factory"]["t_post_g"] = 15.0
        loop = b.grower.pose_taught(b, problem, **kw)
        loop._ran = True
        loop.ledger.open_problem(pid, loop.n_codes)
        lessons = [e for epoch in kw["teach_schedule"] for e in epoch]
        _teach(b, pid, lessons[:8])
        assert loop._grow()
        _teach(b, pid, lessons[8:10])
        _teach(b, "c1d", other[4:6])
        assert ["memory" in r for r in _rows("c1d")] == [False] * 4 + [True] * 2
        asked = {pid: [_asked(e) for e in lessons[:4]], "c1d": [_asked(e) for e in other[:8]]}
        answers = {p: b._g9_actors[p].held_output(t) for p, t in asked.items()}
        b.close()
        b = _brain(port=True)
        try:
            assert {p: b._g9_actors[p].held_output(t) for p, t in asked.items()} == answers
            _teach(b, "c1d", other[6:7])
            for row in _rows(pid)[8:] + _rows("c1d")[4:]:
                gc.reconstruct_state(b._g9_actors[pid].units, row["turns"], row["memory"])
        finally:
            b.close()


def test_what_fires_on_the_taught_texts_is_read_with_the_memory(brain):
    """The cue word fires a unit; a word of no episode never does; no bound changes it."""
    _, actor, _ = _grown(brain)
    cue = next(iter(tp.resolve(PID).teach_epochs(SEED, 1)))[0][0].text.split()[0]
    units = [_unit("alif", 90, (cue,)), _unit("alif", 91, ("zzz",))]
    assert actor.fires_on_taught(units) == [90]
    assert actor.may_fire_on_taught(units, {90: 5.0, 91: 5.0}) == [90]


def test_a_memory_unit_is_judged_on_every_lesson_a_problem_was_taught(brain):
    """This unit fires when one filler comes back soon: in no lesson of the first epoch, in two
    of the second. It is loud once those lessons were taught."""
    pid = "i.S1C0.f16"
    problem, kw = _pose(brain, pid=pid)
    brain.grower.pose_taught(brain, problem, **kw)
    actor, unit = brain._g9_actors[pid], _unit("alif", 90, ("axe",))
    unit = replace(unit, w_in=tuple(0.3 * w for w in unit.w_in))
    first, second = kw["teach_schedule"][:2]
    _teach(brain, pid, first)
    assert actor.fires_on_taught([unit]) == []
    _teach(brain, pid, second[:1])
    assert actor.fires_on_taught([unit]) == [90]


# ---- in a brain that has already solved something ------------------------------------------------


def _beside_solved(b, plant, kind, verdicts=(False, True)):
    """ii.xor solved by the grower with nine plain units, then f16 posed holding it. PLANTED: the
    attempts' verdicts (ii.xor passes, f16 as named). The ledger carries amendment (r)'s marker.
    Lessons, growth, both silence checks and all reads are real."""
    from test_posed_trial_grower import _args

    plant.setattr(tp, "solved", lambda *a, **k: True)
    mark_mixed(b.grower.ledger)
    problem, kw = _args(b, "ii.xor")
    b.grower.pose_taught(b, problem, **kw)
    assert b.grower.run("ii.xor").state == "SOLVED"
    verdicts = iter(verdicts)
    plant.setattr(tp, "solved", lambda *a, **k: next(verdicts))
    return _pose_holding(b, kind)


def _pose_holding(b, kind):
    problem, kw = _pose(b, kind, "i.S1C0.f16")
    kw["factory"]["t_post_g"] = 15.0
    if problem.id in b._g9_actors:  # a restart: a re-pose names the restored factory
        kw["factory"] = b._g9_actors[problem.id].factory
    held = {"ii.xor": gl.held_problem(tp.resolve("ii.xor"), SEED)}
    b.grower.pose_taught(b, problem, **kw, held=held, report=lambda: {"n": 1})
    return kw["teach_schedule"]


def test_memory_units_grow_in_a_brain_that_solved_another_problem(monkeypatch):
    """The first attempt runs without units, the second with nine memory units, all through
    `Grower.run` while ii.xor is held: each of its answers keeps its bits, also after a restart."""
    pid = "i.S1C0.f16"
    xor = [_asked(e) for epoch in tp.resolve("ii.xor").teach_epochs(SEED, 1) for e in epoch]
    with home.throwaway_home():
        b = _brain(port=True)
        lessons = _beside_solved(b, monkeypatch, "alif")
        kept = b._g9_actors["ii.xor"].held_output(xor)
        rec = b.grower.run(pid)
        assert (rec.state, rec.attempts, rec.spend_units) == ("SOLVED", 2, 9)
        assert [u.cell for u in b._g9_actors[pid].segment_units()] == ["alif"] * 9
        commits = [r for r in b.grower.ledger.events() if r.get("kind") == gr.COMMIT_KIND]
        assert [len(r["unit_ids"]) for r in commits] == [0, 9]
        assert b._g9_actors["ii.xor"].held_output(xor) == kept
        own = [_asked(e) for e in lessons[0]]
        answers = b._g9_actors[pid].held_output(own)
        b.close()
        b = _brain(port=True)
        try:
            assert b._g9_actors["ii.xor"].held_output(xor) == kept
            assert b._g9_actors[pid].held_output(own) == answers
        finally:
            b.close()


def test_a_memory_unit_that_fires_on_a_solved_problem_is_refused(monkeypatch):
    """The grower's own check, before any birth row: a unit on a word of ii.xor's lessons."""
    word = next(iter(tp.resolve("ii.xor").teach_epochs(SEED, 1)))[0][-1].text.split()[0]
    draw = gl.memory_batch

    def loud(*args, first_id, **kw):
        units, evals = draw(*args, first_id=first_id, **kw)
        return [replace(units[0], w_in=_unit(words=(word,)).w_in), *units[1:]], evals

    with home.throwaway_home():
        b = _brain(port=True)
        try:
            _beside_solved(b, monkeypatch, "alif")
            monkeypatch.setattr(gl, "memory_batch", loud)
            with pytest.raises(gr.TaughtRefused, match="'ii.xor''s lessons .the grower's backstop"):
                b.grower.run("i.S1C0.f16")
            (row,) = [r for r in b.grower.ledger.events() if r.get("kind") == gr.BACKSTOP_KIND]
            assert (row["held"], row["text"], row["unit_id"]) == ("ii.xor", None, 9)
            assert len(b.grower.ledger.units()) == 9  # ii.xor's own
        finally:
            b.close()


def test_a_discarded_first_attempt_pauses_and_the_next_run_tries_it_again(monkeypatch):
    """Reviewers E and F: the discard takes the lessons back, so the source has none to read."""
    pid = "i.S1C0.f16"
    with home.throwaway_home():
        b = _brain(port=True)
        try:
            _beside_solved(b, monkeypatch, "alif", (False, False, True))
            learner = b.grower.problems[pid].learner
            with monkeypatch.context() as m:
                m.setattr(learner, "trial_fault", lambda: ("concurrent", "planted"))
                rec = b.grower.run(pid)
            assert (rec.state, rec.reason) == ("UNSOLVED", gl.FIRST_DISCARDED)
            assert (rec.attempts, rec.spend_units, b._g9_actors[pid].teaches) == (0, 0, 0)
            rec = b.grower.run(pid)
            assert (rec.state, rec.attempts, rec.spend_units) == ("SOLVED", 2, 9)
        finally:
            b.close()


def test_three_first_attempts_that_lose_a_held_item_end_the_problem(monkeypatch):
    """Reviewers E and B: the same lessons would lose it again. Another cause doesn't count."""
    pid = "i.S1C0.f16"
    with home.throwaway_home():
        b = _brain(port=True)
        try:
            _beside_solved(b, monkeypatch, "alif", (False,) * 4)
            with monkeypatch.context() as m:
                m.setattr(
                    b.grower.problems[pid].learner, "trial_fault", lambda: ("concurrent", "x")
                )
                assert b.grower.run(pid).reason == gl.FIRST_DISCARDED
            monkeypatch.setattr(b.grower, "_retention_loss", lambda _: {"ii.xor": [0]})
            reasons = [b.grower.run(pid).reason for _ in range(4)]  # the fourth tries nothing
            assert reasons == [gl.FIRST_DISCARDED] * 2 + [gl.FIRST_REFUSED] * 2
            trials = [r for r in b.grower.ledger.events() if r.get("kind") == gr.TRIAL_KIND]
            assert [bool(r["lost"]) for r in trials] == [False, True, True, True]
            assert b._g9_actors[pid].teaches == 0
        finally:
            b.close()


def test_a_pose_beside_lessons_that_silence_cannot_judge_is_refused_by_name(brain):
    """A and B, 2026-12-28: plain units beside fillers, and a held problem's own schedule."""
    from test_posed_trial_grower import _args

    ledger = brain.grower.ledger
    fix = {"source": "memory.alif.v1"}
    xor, f16, f64 = (tp.resolve(p) for p in ("ii.xor", "i.S1C0.f16", "i.S1C0.f64"))
    ask = lambda *a: gr._held_lessons_refusal(ledger, brain, *a)  # noqa: E731
    assert "HELD_FILLERS" in ask(xor, None, {f16.id: None})
    assert "HELD_FILLERS" in ask(f64, None, {f16.id: None})
    assert ask(f64, None, {xor.id: None}) is None
    problem, kw = _args(brain, "ii.xor")
    with pytest.raises(gr.AdmissionRefused, match="HELD_FILLERS"):
        brain.grower.pose_taught(brain, problem, **kw, held={f16.id: None})
    brain.grower.pose_taught(brain, problem, **kw)
    assert ask(f16, fix, {xor.id: None}) is None
    bound = brain._g9_actors["ii.xor"].factory["engine_binding"]
    first, *rest = bound["schedule"]
    bound["schedule"] = [first[::-1], *rest]
    assert "HELD_SCHEDULE" in ask(f16, fix, {xor.id: None})
    bound["schedule"] = []
    assert "HELD_SCHEDULE" in ask(f16, fix, {xor.id: None})


def test_plain_units_wait_while_a_filler_problem_is_solved_in_every_order(monkeypatch):
    """Reviewer E: c1d is posed while f16 is open and grows after its solve: refused before any
    birth; ii.xor, solved before, is posed again after a restart and stays solved."""
    from test_posed_trial_grower import _args

    with home.throwaway_home():
        b = _brain(port=True)
        _beside_solved(b, monkeypatch, "alif")
        problem, kw = _args(b, "c1d")
        kw["factory"]["t_post_g"] = 15.0
        b.grower.pose_taught(b, problem, **kw)
        assert b.grower.run("i.S1C0.f16").state == "SOLVED"
        born = b.grower.ledger.units()
        monkeypatch.setattr(tp, "solved", lambda *a, **k: False)
        with pytest.raises(gr.TaughtRefused, match="HELD_FILLERS: 'c1d'"):
            b.grower.run("c1d")
        assert b.grower.ledger.units() == born
        assert b._g9_actors["c1d"].segment_units() == ()
        b.close()
        b = _brain(port=True)
        try:
            problem, kw = _args(b, "ii.xor")
            kw["factory"] = b._g9_actors["ii.xor"].factory
            b.grower.pose_taught(b, problem, **kw)
            assert b.grower.run("ii.xor").state == "SOLVED"
        finally:
            b.close()


def test_a_stop_between_the_two_attempts_leaves_no_growth_to_the_next_run(monkeypatch):
    """The old retry rule, named here because growth comes second: one attempt, no units."""
    pid = "i.S1C0.f16"
    with home.throwaway_home():
        b = _brain(port=True)
        _beside_solved(b, monkeypatch, "alif", (False, False))
        with monkeypatch.context() as m, pytest.raises(RuntimeError, match="planted stop"):
            m.setattr(gl, "memory_batch", lambda *a, **k: _stop())
            b.grower.run(pid)
        b.close()
        b = _brain(port=True)
        try:
            _pose_holding(b, "alif")
            rec = b.grower.run(pid)
            assert (rec.state, rec.attempts, rec.spend_units) == ("UNSOLVED", 2, 0)
        finally:
            b.close()


def _stop():
    raise RuntimeError("planted stop")


def _ledger(tmp_path, name="lake.bin"):
    return gl.Ledger(str(tmp_path / name), gr.taught_values())


def _solved_with_units(ledger, pid="ii.xor"):
    ledger.open_problem(pid, 4)
    ledger.record_spend(pid, 9, 1)
    ledger.record_attempt(pid, True)
    ledger.set_state(pid, "SOLVED")


def test_a_marked_ledger_opens_the_closed_list_at_the_first_budget_and_draws_once(tmp_path):
    """Amendment (r), points 1 and 2, for the kinds that amendment (q) opened."""
    ledger = _ledger(tmp_path)
    mark_mixed(ledger)
    _solved_with_units(ledger)
    for pid, n in (*((p, 8) for p in gl.MEMORY_GROWTH_PROBLEMS[:3]), ("c1d", 32)):
        rec = ledger.open_problem(pid, n)
        assert (rec.budget, rec.baseline_at_open) == (tp.FIRST_BUDGET, None)
    opened = [r for r in ledger.rows() if r.get("op") == "open"]
    assert {r["budget_rule"] for r in opened} == {"flat budget (r), not beta"} and len(opened) == 5
    before = list(ledger.rows())
    with pytest.raises(gl.LedgerError, match="FLAT_ONE_DRAW"):
        ledger.new_teaching(PID)
    for pid in ("i.S1C0.mixed", "ii.twin", "gen.cap4d.v1.w0.i0", "gf.easy"):
        with pytest.raises(gl.LedgerError, match="FLAT_FIRST_SCOPE"):
            ledger.open_problem(pid, 8, exam=True)
    with pytest.raises(gl.LedgerError, match="FLAT_FIRST_NOT_A_G3_READ"):
        ledger.baseline()
    assert list(ledger.rows()) == before


def test_a_budget_below_the_taught_texts_is_still_refused_under_the_marker(tmp_path):
    ledger = _ledger(tmp_path)
    mark_mixed(ledger)
    with pytest.raises(gl.LedgerError, match="starved"):
        ledger.open_problem("c1d", tp.FIRST_BUDGET + 1)


def test_an_unmarked_ledger_still_stops_at_beta(tmp_path):
    ledger = _ledger(tmp_path)
    _solved_with_units(ledger)
    with pytest.raises(ValueError, match="BETA is unset"):
        ledger.open_problem(PID, 8)
    assert tp.BETA is None


def test_the_marker_is_first_alone_and_never_on_the_live_home(tmp_path, monkeypatch):
    from snn_data_lake.instruments import engine_generation, shared_home
    from snn_data_lake.instruments.growth_confirm import BUDGET_KIND

    ledger = _ledger(tmp_path)
    with pytest.raises(gl.LedgerError, match="FLAT_FIRST_WRITER"):
        ledger.mark_flat_mixed()
    mark_mixed(ledger)
    for again in (mark_mixed, shared_home.mark, engine_generation.mark_flat_first):
        with pytest.raises(gl.LedgerError, match="FLAT_FIRST_ORDER"):
            again(ledger)
    ledger._append_raw({"kind": gl.BUDGET_RULE_KIND, "rule": gl.FLAT_MIXED_RULE})  # forced in
    with pytest.raises(gl.LedgerError, match="FLAT_FIRST_LATE"):
        ledger.flat_rule()
    late = _ledger(tmp_path, "late.bin")
    late.open_problem("ii.xor", 4)
    confirm = _ledger(tmp_path, "confirm.bin")
    confirm.record_event({"kind": BUDGET_KIND})
    for taken in (late, confirm):
        with pytest.raises(gl.LedgerError, match="FLAT_FIRST_ORDER"):
            mark_mixed(taken)

    def live(_path):
        raise home.LiveHomeRefused("planted")

    fresh = _ledger(tmp_path, "fresh.bin")
    monkeypatch.setattr(home, "assert_not_live_home", live)
    with pytest.raises(home.LiveHomeRefused, match="planted"):
        mark_mixed(fresh)
    assert not list(fresh.rows())


@pytest.mark.parametrize("which", ["(n)", "(r)"])
def test_night_practice_opens_no_problem_on_another_marks_home(tmp_path, which):
    """Reviewer C: its first listed problem would end "brain lost" for good."""
    from snn_data_lake.instruments import engine_generation, shared_home

    ledger = _ledger(tmp_path)
    (engine_generation.mark_flat_first if which == "(n)" else mark_mixed)(ledger)
    before = list(ledger.rows())
    brain = SimpleNamespace(
        _g9_port_mode=True,
        _append_budget=1,
        _g9_waiting=dict,  # no refused problem
        _g9_actors={},
        grower=SimpleNamespace(ledger=ledger),
    )
    with pytest.raises(RuntimeError, match="NIGHT_NOT_READY: this home is marked"):
        shared_home.night_practice(["gs.t0.p3.0"], SEED)(brain)
    assert list(ledger.rows()) == before


def test_an_attempt_reads_each_judged_episode_once(brain):
    """One row that holds every turn, not one row more for each of its beginnings."""
    problem, kw = _pose(brain, pid="i.S1C0.f16")
    loop = brain.grower.pose_taught(brain, problem, **kw)
    loop.ledger.open_problem(problem.id, loop.n_codes)
    loop._attempt()
    reads = [r for r in _rows(problem.id) if r["op"] == "read"]
    judged = tuple(problem.episodes(SEED, "validation"))
    assert [r["turns"] for r in reads] == [_asked(e) for e in judged]


# ---- nothing old moves ---------------------------------------------------------------------------

#: taken at a7c01ed0c, before a unit could name a cell
OLD = "3e796e8ab4e019856f4763400a84ec1246c33838fe0f84f9c16f0301301167a2"


def _old_bytes():
    unit = gc.GrownUnit(3, (1.0, 0.0) * 26, 0.5, 12, -1, (-0.25, 0.0))
    label = dict.fromkeys(gl.LABEL_FIELDS, 0) | {"position": (0.5, 0.5)}
    row = gl.Ledger._birth_row(None, unit, label, "p", 0)
    parts = [
        json.dumps(pp.unit_rows([unit])),
        json.dumps(row, sort_keys=True),
        str(gc.grown_version([unit])),
        repr(gr._birth_bytes(row)),
        repr(pp._unit_bits(unit)),
    ]
    return hashlib.sha256("\n".join(parts).encode()).hexdigest()


def test_an_old_units_saved_bytes_and_digests_do_not_move():
    assert _old_bytes() == OLD


def test_a_cell_is_in_every_saved_form_and_digest():
    lif, alif = _unit("lif"), _unit("alif")
    label = dict.fromkeys(gl.LABEL_FIELDS, 0) | {"position": (0.5, 0.5), "sign": 1}
    rows = [gl.Ledger._birth_row(None, u, label, "p", 0) for u in (lif, alif)]
    assert rows[0]["digest"] != rows[1]["digest"]
    assert gr._birth_bytes(rows[0]) != gr._birth_bytes(rows[1])
    assert gr._birth_bytes(rows[1]) == gr._birth_bytes(gr._unit_fields(alif))
    assert unit_from_birth_row(rows[1]) == alif
    assert pp.units_from_rows(pp.unit_rows([alif]), 1) == (alif,)
    assert gc.grown_version([lif]) != gc.grown_version([alif])
    assert pp._unit_bits(lif) != pp._unit_bits(alif)


# ---- the refusals --------------------------------------------------------------------------------


def test_a_memory_unit_has_no_one_turn_reading():
    ranks = ip.ranks("jar")
    for call in (
        lambda u: gc.latency(u, ranks, 8.0),
        lambda u: gc.latencies([u], ranks, 8.0),
        lambda u: gc.segment_psp([u], ranks, 8.0, 13.0),
    ):
        with pytest.raises(ValueError, match="MEMORY_UNIT|has links|with links"):
            call(_unit())


LINK = Link(source=0, sign=1, weight=1.0, delay=1, distance_um=1.0, um_per_step=1.0)


@pytest.mark.parametrize(
    "bad",
    [
        {"pre": (gc.MemoryCell("srm"),)},
        {"pre": (gc.MemoryCell("alif"), LINK), "uid": 1},
        {"threshold": 0.5},
        {"window": 12},
        {"depth": 2},
        "a link out of one",
    ],
)
def test_a_memory_unit_stands_alone_at_its_kinds_own_constants(bad):
    segment = gc.apply_unit_row((), {"op": "admit", "unit": _unit()})
    if bad == "a link out of one":
        unit = gc.GrownUnit(1, (0.0,) * 52, 1.0, 12, 1, (0.0,), pre=(LINK,), depth=2, chain=3)
    else:
        unit = _unit(**{"uid": 1, **bad})
    with pytest.raises(ValueError, match="MEMORY_UNIT"):
        gc.apply_unit_row(segment, {"op": "admit", "unit": unit})
    with pytest.raises((ValueError, pp.PosedRefused), match="MEMORY_UNIT"):
        check_snapshot([*segment, unit])


@pytest.mark.parametrize("kind", ["autapse", "autapse.cut", "dendritic", "dendritic.cut"])
def test_a_saved_unit_of_a_removed_kind_is_refused_by_name_with_its_commit(kind):
    with pytest.raises(pp.PosedRefused, match="MEMORY_KIND_REMOVED.*f9fccb6de"):
        pp.units_from_rows(pp.unit_rows([_unit(kind)]), 1)


def test_a_removed_kind_on_the_shared_pool_refuses_all_and_loses_nothing(monkeypatch):
    """Reviewers E and F: one pool's units are read as one. PLANTED: alif is called removed."""
    pid = "i.S1C0.f16"
    with home.throwaway_home():
        b = _brain(port=True)
        problem, kw = plain._pose(b, "c1d", t_post_g=15.0)
        first = b.grower.pose_taught(b, problem, **kw)
        first._ran = True
        first.ledger.open_problem("c1d", first.n_codes)
        assert first._grow()
        _teach(b, "c1d", [e for epoch in kw["teach_schedule"] for e in epoch][:4])
        problem, kw = _pose(b, pid=pid)
        kw["factory"]["t_post_g"] = 15.0
        loop = b.grower.pose_taught(b, problem, **kw)
        loop._ran = True
        loop.ledger.open_problem(pid, loop.n_codes)
        lessons = [e for epoch in kw["teach_schedule"] for e in epoch]
        _teach(b, pid, lessons[:8])
        assert loop._grow()
        asked = [_asked(e) for e in lessons[:4]]
        answers = {p: b._g9_actors[p].held_output(asked) for p in (pid, "c1d")}
        b.close()
        with monkeypatch.context() as m:
            m.setattr(cascade, "REMOVED_MEMORY_KINDS", ("alif",))
            for _ in range(2):
                b = _brain(port=True)
                try:
                    assert not b._g9_actors and set(b._g9_refused) == set(answers)
                    reasons = [e["reason"] for e in b._g9_refused.values()]
                    assert all("MEMORY_KIND_REMOVED" in r for r in reasons)
                    problem, kw = plain._pose(b, "ii.xor", t_post_g=15.0)
                    with pytest.raises(pp.PosedRefused, match="G9_POOL_REFUSED"):
                        b.grower.pose_taught(b, problem, **kw)
                finally:
                    b.close()
        b = _brain(port=True)
        try:
            assert {p: b._g9_actors[p].held_output(asked) for p in answers} == answers
        finally:
            b.close()


def test_a_new_problem_waits_while_the_only_one_is_refused(monkeypatch):
    """Bound then, with a crash before the next save, the next start closed all learning.
    PLANTED: alif is called removed."""
    with home.throwaway_home():
        b = _brain(port=True)
        problem, kw = _pose(b)
        kw["factory"]["t_post_g"] = 15.0
        loop = b.grower.pose_taught(b, problem, **kw)
        loop._ran = True
        loop.ledger.open_problem(PID, loop.n_codes)
        lessons = [e for epoch in kw["teach_schedule"] for e in epoch]
        _teach(b, PID, lessons[:8])
        assert loop._grow()
        asked = [_asked(e) for e in lessons[:4]]
        answers = b._g9_actors[PID].held_output(asked)
        b.close()
        with monkeypatch.context() as m:
            m.setattr(cascade, "REMOVED_MEMORY_KINDS", ("alif",))
            b = _brain(port=True)
            assert set(b._g9_refused) == {PID} and b._flush_interaction_learner()
            problem, kw = plain._pose(b, "ii.xor", t_post_g=15.0)
            with pytest.raises(pp.PosedRefused, match="a bind waits"):
                b.grower.pose_taught(b, problem, **kw)
            m.setattr(type(b), "_flush_interaction_learner", lambda self, *a, **k: False)  # a crash
            b.close()
        b = _brain(port=True)
        try:
            assert b._r2_fault is None and not b._g9_refused
            assert b._g9_actors[PID].held_output(asked) == answers
        finally:
            b.close()


@pytest.mark.parametrize(
    "how, name",
    [
        ("other problem", "GROWTH_FIX_MEMORY"),
        ("other source", "GROWTH_FIX_MEMORY"),
        ("no source", "GROWTH_FIX_MEMORY"),
        ("fading law", "MEMORY_POSE"),
        ("no fix", "MEMORY_POSE"),
    ],
)
def test_a_wrong_pose_is_refused_before_anything_is_bound(brain, how, name):
    pid = "c1d" if how == "other problem" else PID
    fix = {"other source": {"source": "column.v1"}, "no source": {"restart": "start_weights.v1"}}
    problem, kw = _pose(brain, pid=pid, fix=fix.get(how), law=V1 if how == "fading law" else V3)
    if how == "no fix":
        kw["growth_fix"] = None
    with pytest.raises(pp.PosedRefused, match=name):
        brain.grower.pose_taught(brain, problem, **kw)
    assert pid not in brain._g9_actors


def test_the_live_home_refuses_a_memory_source(brain, monkeypatch):
    from snn_data_lake.engine.brain import Brain

    problem, kw = _pose(brain)
    monkeypatch.setattr(Brain, "_g9_on_live_home", lambda self: True)
    monkeypatch.setattr(gl, "FEED_COLUMNS_LIVE_REFUSED", False)
    with pytest.raises(pp.PosedRefused, match="GROWTH_FIX_LIVE"):
        gl.MemoryGrowthAdapter.for_brain(
            brain,
            problem,
            **{k: kw[k] for k in ("factory", "teach_schedule", "projections", "feed_law")},
            growth_fix=kw["growth_fix"],
            lifetime_batch=9,
        )


def test_the_long_problem_is_a_closed_list_beside_the_registry():
    pid = "i.S1C0.f256"
    assert pid not in tp.PROBLEMS and tp.resolve(pid) is tp.MEMORY_PROBLEMS[pid]
    assert len(next(iter(tp.resolve(pid).episodes(SEED, "validation")))) == 258
    assert tp.growth_refusal(pid) is None and tp.is_growth_problem(tp.resolve(pid))
    assert set(tp.MEMORY_PROBLEMS) < set(gl.MEMORY_GROWTH_PROBLEMS)
    with pytest.raises(ValueError, match="memory problem required"):
        gl.MemoryGrowthAdapter._identity_check(copy.copy(tp.resolve(pid)))


def test_no_module_in_src_names_a_memory_source():
    """Off by default: growth_loop builds the names, and nothing in src asks for one."""
    from pathlib import Path

    code = [p.read_text(encoding="utf-8") for p in Path(gl.__file__).parents[1].rglob("*.py")]
    assert len(gl.MEMORY_SOURCES) == 4
    assert not [name for name in gl.MEMORY_SOURCES for text in code if name in text]
