"""GD owed items 0 and 5: rebind held grid readers across a reservoir change; supersede marks.

Design: specs/022-unified-brain-arc/evidence/grid-held-rebind-DESIGN-1221.md r0 section 4.

Fixtures are toy recolour tasks on 6 x 6 grids (4 demos) read on two seeded pools; nothing here is
an ARC task. Every brain is make_brain(persist=False) or, for the lake and night reds, a child
process under a scratch NORD_HOME with SNDL_LIVE_HOME_GUARD=1.
"""

import copy
import hashlib
import json
import os
import random
import subprocess
import sys
from pathlib import Path

import pytest

from snn_data_lake.engine.brain import make_reservoir
from snn_data_lake.readout import grid_answer as ga

SRC = str(Path(__file__).resolve().parents[1] / "src")
OLD = {"schema": "test", "n": 256, "pool": 0}  # the binding labels of the two fixture pools
NEW = {"schema": "test", "n": 256, "pool": 1}


def _f(binding):  # what answering and rebind store and check: the binding plus the reading
    return dict(binding, features=ga.FEATURE_SCHEMA)


@pytest.fixture(scope="module")
def pools():
    return make_reservoir(0), make_reservoir(1)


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


def _run(pool, demos, t, held, binding):
    (r,), _ = ga.answer_grid_task(copy.deepcopy(pool), demos, [t], held=held, binding=binding)
    return r


def _held_on_old(pool_a, tasks=((_recolour, 0),)):
    held = ga.HeldSet()
    for rule, seed in tasks:
        demos, t, _ = _task(rule, seed)
        assert _run(pool_a, demos, t, held, OLD)["demo_solved"]
    return held


def _rebind(held, pool, binding, limit=None):
    return ga.rebind(held, copy.deepcopy(pool), binding, limit)


def test_rb1_kept_records_store_their_demos_checked_at_restore(pools):
    pool_a, _ = pools
    held = _held_on_old(pool_a, ((_recolour, 0), (_near, 1)))
    for rec, (rule, seed) in zip(held.readers, ((_recolour, 0), (_near, 1)), strict=True):
        demos, _, _ = _task(rule, seed)
        assert rec["demos"] == [[i, o] for i, o in demos]  # the canonical lists the digest hashes
        assert ga.demo_digest(rec["demos"]) == rec["demo_digest"] and rec["rebound_from"] is None
    text = json.dumps(held.record())
    back, refused = ga.HeldSet.from_record(json.loads(text))
    assert refused == [] and json.dumps(back.record()) == text
    assert json.loads(text)["schema"] == "grid.held.v2"
    rec = json.loads(text)
    cell = rec["readers"][0]["demos"][0][1][0]
    cell[0] = (cell[0] + 1) % 10  # one stored output cell moved; the digest was not
    back, refused = ga.HeldSet.from_record(rec)
    assert [r["index"] for r in refused] == [0] and [r["index"] for r in back.readers] == [1]
    with pytest.raises(ga.GridRefused, match="fail their digest"):
        ga._stored_demos(refused[0])


def test_rb2_rebind_makes_a_held_reader_usable_on_the_new_pool(pools):
    pool_a, pool_b = pools
    held = _held_on_old(pool_a)
    demos, t, _ = _task(_recolour, 0)
    before = json.dumps(held.readers[0])
    r = _run(pool_b, demos, t, copy.deepcopy(held), NEW)  # no rebind: unbound, solved from zero
    assert r["start"] == "zero" and r["unbound"] == 1
    report, frames = _rebind(held, pool_b, NEW)
    assert report == {
        "rebound": [[0, 1]],
        "superseded": [],
        "unsolved": [],
        "refused": [],
        "no_demos": [],
        "pending": 0,
    }
    assert frames > 0
    new = held.readers[1]
    assert new["binding"] == _f(NEW) and new["rebound_from"] == 0 and new["start"] == "zero"
    assert new["demos"] == held.readers[0]["demos"]
    assert new["demo_digest"] == held.readers[0]["demo_digest"]
    assert json.dumps(held.readers[0]) == before  # the original never moves
    r = _run(pool_b, demos, t, held, NEW)
    assert r["start"] == "selected 1" and r["passes"] == 0 and r["unbound"] == 1
    # zero start (design 3.1): byte-identical to a fresh reader taught on the demos over pool b
    fresh = ga.GridReader(ga._width(pool_b, "reservoir"))
    checked = [(ga.check_grid(i), ga.check_grid(o)) for i, o in demos]
    ga.teach(fresh, copy.deepcopy(pool_b), checked, "reservoir", {})
    assert hashlib.sha256(ga._beta_bytes(fresh.beta)).hexdigest() == new["sha256"]


def test_rb3_a_reader_rebound_on_this_binding_is_not_rebound_again(pools):
    pool_a, pool_b = pools
    held = _held_on_old(pool_a)
    _rebind(held, pool_b, NEW)
    before = json.dumps(held.record())
    report, frames = _rebind(held, pool_b, NEW)
    assert report["rebound"] == [] and report["pending"] == 0 and frames == 0
    assert json.dumps(held.record()) == before


def test_rb4_rebind_refuses_stored_demos_that_fail_their_digest(pools):
    pool_a, pool_b = pools
    held = _held_on_old(pool_a)
    cell = held.readers[0]["demos"][0][1][0]
    cell[0] = (cell[0] + 1) % 10  # one stored output cell moved in memory; the digest was not
    report, frames = _rebind(held, pool_b, NEW)
    assert report["refused"] == [[0, "REFUSED: held reader 0 demos fail their digest"]]
    assert report["rebound"] == [] and frames == 0 and len(held.readers) == 1
    assert held.rebind_unsolved == []


def test_rb5_readers_without_demos_stay_valid_and_are_never_rebound(pools):
    pool_a, pool_b = pools
    solved = _held_on_old(pool_a)
    old = {k: v for k, v in solved.readers[0].items() if k not in ("demos", "rebound_from")}
    v1 = {"schema": "grid.held.v1", "next_index": 1, "readers": [old], "uses": []}  # PR 108's
    held, refused = ga.HeldSet.from_record(json.loads(json.dumps(v1)))
    assert refused == [] and held.superseded == {} and held.rebind_unsolved == []
    held.keep(ga._reader_from(old), OLD, old["demo_digest"], 1, "zero", None)  # given no demos
    assert held.readers[1]["demos"] is None and held.readers[1]["rebound_from"] is None
    demos, t, _ = _task(_recolour, 0)
    assert _run(pool_a, demos, t, copy.deepcopy(held), OLD)["start"] == "selected 0"
    report, frames = _rebind(held, pool_b, NEW)
    assert report["no_demos"] == [0, 1] and report["rebound"] == [] and frames == 0
    assert len(held.readers) == 2


def test_rb6_an_unsolvable_rebind_keeps_nothing_and_is_not_retried_on_that_binding(pools):
    _, pool_b = pools
    # stored demos no reader over this frame can reproduce (grid-io R3: cells 1 and 7 share a frame
    # and need different answers); the record is planted by hand, since answering never keeps one
    row = [1, 7, 1, 1, 1, 1, 1, 7, 1, 1, 1, 1]
    bad = [(ga.check_grid([row]), ga.check_grid([row[:1] + [2] + row[2:7] + [3] + row[8:]]))]
    held = ga.HeldSet()
    held.keep(ga.GridReader(4), _f(OLD), ga.demo_digest(bad), 1, "zero", None, bad)
    report, _ = ga.rebind(held, copy.deepcopy(pool_b), NEW)
    assert report["unsolved"] == [0] and report["rebound"] == [] and len(held.readers) == 1
    assert held.rebind_unsolved == [{"reader": 0, "binding": _f(NEW)}]
    report, frames = ga.rebind(held, copy.deepcopy(pool_b), NEW)
    assert report["unsolved"] == [] and report["pending"] == 0 and frames == 0  # not retried
    assert len(held.rebind_unsolved) == 1
    other = dict(NEW, pool=2)
    assert ga.rebind(held, copy.deepcopy(pool_b), other)[0]["unsolved"] == [0]  # another is tried


def test_rb7_rebind_is_bounded_and_goes_in_index_order(pools):
    pool_a, pool_b = pools
    held = _held_on_old(pool_a, ((_recolour, 0), (_near, 1)))
    report, _ = _rebind(held, pool_b, NEW, limit=1)
    assert report["rebound"] == [[0, 2]] and report["pending"] == 1
    report, _ = _rebind(held, pool_b, NEW, limit=1)
    assert report["rebound"] == [[1, 3]] and report["pending"] == 0
    assert ga.REBIND_PER_SLEEP == 1  # design 3.5: one task solve's work per night


def _superseded_held(pool_a, pool_b):
    held = _held_on_old(pool_a)
    demos, t, _ = _task(_recolour, 0)
    r = _run(pool_b, demos, t, held, NEW)  # the wake loop keeps the same task on pool b
    assert r["start"] == "zero" and r["kept"] == 1
    return held, demos, t


def test_rb8_a_rebind_an_earlier_live_reader_covers_is_marked_superseded(pools):
    pool_a, pool_b = pools
    held, demos, t = _superseded_held(pool_a, pool_b)
    before = [json.dumps(rec) for rec in held.readers]
    report, _ = _rebind(held, pool_b, NEW)
    assert report["rebound"] == [[0, 2]] and report["superseded"] == [[2, 1]]
    assert held.superseded == {2: 1} and len(held.readers) == 3  # marked, never removed
    assert [json.dumps(rec) for rec in held.readers[:2]] == before
    assert [i for i, _ in held.bound(_f(NEW))[0]] == [1] and held.bound(_f(NEW))[1] == 1
    r = _run(pool_b, demos, t, held, NEW)
    assert r["start"] == "selected 1" and r["held"] == 3
    rec = json.loads(json.dumps(held.record()))
    assert [x["index"] for x in rec["readers"]] == [0, 1, 2] and rec["superseded"] == [[2, 1]]


def test_rb9_select_and_warm_start_skip_a_superseded_reader(pools):
    _, pool_b = pools
    held = ga.HeldSet()
    held.keep(
        ga.GridReader(ga._width(pool_b, "reservoir")), _f(NEW), "d", 1, "zero", None
    )  # says colour 0 everywhere
    a, near = _task(_recolour, 0), _task(_near, 1)
    assert _run(pool_b, a[0], a[1], held, NEW)["kept"] == 1  # reader 1 solves a
    assert _run(pool_b, a[0], a[1], copy.deepcopy(held), NEW)["start"] == "selected 1"
    assert _run(pool_b, near[0], near[1], copy.deepcopy(held), NEW)["start"] == "refined from 1"
    held.superseded[1] = 0  # set by hand: RB8 is the rule that makes marks; this reads the skip
    r = _run(pool_b, a[0], a[1], copy.deepcopy(held), NEW)
    assert r["start"] == "refined from 0" and r["held"] == 2 and r["unbound"] == 0
    assert _run(pool_b, near[0], near[1], copy.deepcopy(held), NEW)["start"] == "refined from 0"


def test_rb10_a_mark_is_inert_while_its_superseding_reader_is_missing(pools):
    pool_a, pool_b = pools
    held, demos, t = _superseded_held(pool_a, pool_b)
    _rebind(held, pool_b, NEW)
    rec = json.loads(json.dumps(held.record()))
    h = rec["readers"][1]["beta_hex"]
    rec["readers"][1]["beta_hex"] = ("1" if h[0] != "1" else "2") + h[1:]
    tampered = copy.deepcopy(rec["readers"][1])
    back, refused = ga.HeldSet.from_record(rec)
    assert refused == [tampered] and back.superseded == {2: 1}  # refused as it was; mark kept
    assert [i for i, _ in back.bound(_f(NEW))[0]] == [2]
    assert _run(pool_b, demos, t, back, NEW)["start"] == "selected 2"
    assert back.record()["superseded"] == [[2, 1]]


def test_held_record_round_trip_keeps_rebinds_marks_and_the_unsolved_log(pools):
    pool_a, pool_b = pools
    held, _, _ = _superseded_held(pool_a, pool_b)
    _rebind(held, pool_b, NEW)
    held.rebind_unsolved.append({"reader": 0, "binding": dict(NEW, encoder="zero")})
    text = json.dumps(held.record())
    back, refused = ga.HeldSet.from_record(json.loads(text))
    assert refused == [] and json.dumps(back.record()) == text
    assert back.superseded == {2: 1} and back.next_index == 3
    bad = json.loads(text)
    bad["superseded"] = [[2]]
    with pytest.raises(ga.GridRefused, match="malformed"):
        ga.HeldSet.from_record(bad)


def test_rb11_brain_rebinds_on_demand_and_answering_never_rebinds():
    from snn_data_lake.engine.brain import make_brain

    brain = make_brain(seed=0, persist=False, device="cpu")
    a, b = _task(_recolour, 0), _task(_near, 1)
    assert brain.rebind_grid_held() is None  # nothing held
    assert brain.answer_grid_task(a[0], [a[1]], carry=True)[0]["kept"] == 0
    brain.reservoir = make_reservoir(1)  # another pool: every held reader is unbound
    r = brain.answer_grid_task(b[0], [b[1]], carry=True)[0]
    assert r["start"] == "zero" and r["kept"] == 1 and r["unbound"] == 1
    assert [rec["rebound_from"] for rec in brain._grid_held.readers] == [None, None]
    res = brain.reservoir
    live = (res.fingerprint(), res.count, brain._reservoir_ticks)
    frames = brain._grid_percepts
    report = brain.rebind_grid_held()
    assert report["rebound"] == [[0, 2]] and report["pending"] == 0
    assert (res.fingerprint(), res.count, brain._reservoir_ticks) == live
    assert brain._grid_percepts > frames and brain.state()["grid_held_rebind"] == report
    r = brain.answer_grid_task(a[0], [a[1]], carry=True)[0]
    assert r["start"] == "selected 2" and r["passes"] == 0


def test_rb12_the_night_of_a_brain_that_does_not_persist_does_not_rebind():
    from snn_data_lake.engine.brain import make_brain

    brain = make_brain(seed=0, persist=False, device="cpu")
    a = _task(_recolour, 0)
    brain.answer_grid_task(a[0], [a[1]], carry=True)
    brain.reservoir = make_reservoir(1)
    before = json.dumps(brain._grid_held.record())
    brain._enter_sleep()
    assert json.dumps(brain._grid_held.record()) == before
    assert brain.state()["grid_held_rebind"] is None


CHILD = r"""
import json, sys
from snn_data_lake.engine.brain import make_brain, make_reservoir, GRID_READERS_STATE
from snn_data_lake.readout import grid_answer as ga
from snn_data_lake.substrate.home import load_state
mode, tasks = sys.argv[1], json.loads(sys.argv[2])
other = {"schema": "test", "n": 256, "pool": 1}
out = {}
b = make_brain(seed=0, persist=True, device="cpu")
out["note"] = b._grid_held_note
if mode == "night":  # two readers kept on another pool, then this brain keeps task 0 on its own
    b._grid_held = ga.HeldSet()
    for d, t in tasks:
        ga.answer_grid_task(make_reservoir(1), d, [t], held=b._grid_held, binding=other)
held = b._grid_held
out["restored"] = None if held is None else json.dumps(held.record())
if tasks:
    out["start"] = b.answer_grid_task(tasks[0][0], [tasks[0][1]], carry=True)[0]["start"]
b._enter_sleep()
out["rebind"] = b.state()["grid_held_rebind"]
out["holds"] = b._grid_held is not None
b.close()
out["flush_failed"] = b._grid_held_flush_failed
out["lake"] = load_state(GRID_READERS_STATE, default=None)
print("@@" + json.dumps(out))
"""


def _child(home, mode, tasks=()):
    env = dict(
        os.environ, NORD_HOME=str(home), SNDL_LIVE_HOME_GUARD="1", PYTHONPATH=SRC, PYTHONUTF8="1"
    )
    out = subprocess.run(  # noqa: S603 - our interpreter, our literal source
        [sys.executable, "-c", CHILD, mode, json.dumps([[d, t] for d, t, _ in tasks])],
        capture_output=True,
        text=True,
        env=env,
    )
    assert out.returncode == 0, out.stderr[-2000:]
    return json.loads([x for x in out.stdout.splitlines() if x.startswith("@@")][-1][2:])


@pytest.mark.slow
@pytest.mark.pool
def test_rb13_lake_night_rebind_marks_round_trip_and_a_default_brain_writes_nothing(tmp_path):
    a, b = _task(_recolour, 0), _task(_near, 1)
    # night 1: readers 0, 1 kept on another pool; the wake loop keeps a on this pool (2); the
    # night rebinds exactly one (0 -> 3), which 2 already covers: marked; 1 is left pending
    first = _child(tmp_path / "h", "night", [a, b])
    assert first["start"] == "zero"
    assert first["rebind"] == {
        "rebound": [[0, 3]],
        "superseded": [[3, 2]],
        "unsolved": [],
        "refused": [],
        "no_demos": [],
        "pending": 1,
    }
    lake = first["lake"]
    assert [r["index"] for r in lake["readers"]] == [0, 1, 2, 3] and lake["superseded"] == [[3, 2]]
    assert lake["readers"][0]["demos"] == [[i, o] for i, o in a[0]]
    assert lake["readers"][3]["rebound_from"] == 0
    assert lake["readers"][3]["demos"] == lake["readers"][0]["demos"]
    # a new process restores it byte for byte, selects the earlier reader, rebinds the pending one
    back = _child(tmp_path / "h", "back", [a])
    assert back["note"] is None and json.loads(back["restored"]) == lake  # every key and byte
    assert back["start"] == "selected 2" and back["flush_failed"] == 0
    assert back["rebind"]["rebound"] == [[1, 4]] and back["rebind"]["pending"] == 0
    assert back["lake"]["readers"][:4] == lake["readers"] and back["lake"]["superseded"] == [[3, 2]]
    # a third night has nothing to rebind; the lake is unchanged
    again = _child(tmp_path / "h", "again")
    assert json.loads(again["restored"]) == back["lake"] and again["lake"] == back["lake"]
    assert again["rebind"]["rebound"] == [] and again["rebind"]["pending"] == 0
    # a default persisted brain: its night and close write no grid record
    plain = _child(tmp_path / "d", "default")
    assert plain["restored"] is None and plain["rebind"] is None and plain["holds"] is False
    assert plain["lake"] is None
