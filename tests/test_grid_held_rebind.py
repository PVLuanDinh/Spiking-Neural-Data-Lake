"""GD owed items 0 and 5: rebind held grid readers across a reservoir change; supersede marks.

Design: specs/022-unified-brain-arc/evidence/grid-held-rebind-DESIGN-1221.md r0 section 4 and its
lens folds (Dec 21): a rebind selects first (a covered task keeps nothing), is taught until solved
or the cap, logs its stop under the teach rule's key, reads the stored task's size rule inside the
refusal path, and falls back to a rebound record when the original is refused.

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


def _key(**over):  # what an unsolved rebind is logged under (lens fold H2; grid-margin: solved)
    key = {
        "features": ga.FEATURE_SCHEMA,
        "patience": ga.PATIENCE,
        "max_passes": ga.MAX_PASSES,
        "size_rules": ga.SIZE_RULES_VERSION,
        "solved": ga.SOLVED,
    }
    return dict(key, **over)


def _checked(demos):
    return [(ga.check_grid(i), ga.check_grid(o)) for i, o in demos]


def _planted(demos, binding=OLD):
    """A held set whose one record (index 0, kept on `binding`) stores `demos`: for demos the wake
    loop would not keep, planted by hand as RB6 does."""
    held = ga.HeldSet()
    demos = _checked(demos)
    held.keep(ga.GridReader(1), _f(binding), ga.demo_digest(demos), 1, "zero", None, demos)
    return held


def _tamper(rec, i):  # one weight of reader i moved in a record, its sha kept
    h = rec["readers"][i]["beta_hex"]
    rec["readers"][i]["beta_hex"] = ("1" if h[0] != "1" else "2") + h[1:]
    return copy.deepcopy(rec["readers"][i])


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
    assert json.loads(text)["schema"] == "grid.held.v4"  # grid-margin: covered entries name SOLVED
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
        "covered": [],
        "unsolved": [],
        "refused": [],
        "no_demos": [],
        "pending": 0,
    }
    assert frames > 0
    new = held.readers[1]
    assert new["binding"] == _f(NEW) and new["rebound_from"] == 0 and new["start"] == "zero"
    assert new["size_rule"] == held.readers[0]["size_rule"] == "same"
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
    old = {k: v for k, v in solved.readers[0].items() if k in ga._READER_KEYS_V1}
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
    # and need different answers); the record is planted by hand, since answering never keeps one.
    # Since the lens folds the demos refute the map, so the rebind stops on the conflict, untaught
    row = [1, 7, 1, 1, 1, 1, 1, 7, 1, 1, 1, 1]
    held = _planted([([row], [row[:1] + [2] + row[2:7] + [3] + row[8:]])])
    report, frames = ga.rebind(held, copy.deepcopy(pool_b), NEW)
    assert report["unsolved"] == [0] and report["rebound"] == [] and len(held.readers) == 1
    entry = {"reader": 0, "binding": _f(NEW), "teach": _key(), "stop": "conflict", "passes": 0}
    assert held.rebind_unsolved == [entry] and frames == 0  # proved, so no frame was read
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


def test_rb8_a_task_a_live_reader_already_covers_is_logged_covered_and_keeps_nothing(pools):
    """Lens fold L1: the rebind selects first. Before the fold it taught a new record and marked
    it superseded by the earlier reader; now no teach runs and no record is added."""
    pool_a, pool_b = pools
    held, demos, t = _superseded_held(pool_a, pool_b)
    before = json.dumps(held.record()["readers"])
    report, _ = _rebind(held, pool_b, NEW)
    assert report["covered"] == [[0, 1]] and report["rebound"] == [] and report["pending"] == 0
    entry = {"reader": 0, "binding": _f(NEW), "by": 1, "solved": ga.SOLVED}  # grid-margin
    assert held.rebind_covered == [entry]
    assert json.dumps(held.record()["readers"]) == before and held.superseded == {}
    assert _rebind(held, pool_b, NEW)[0]["covered"] == []  # covered stays done while 1 is live
    r = _run(pool_b, demos, t, held, NEW)
    assert r["start"] == "selected 1" and r["held"] == 2


def test_rb9_select_and_warm_start_skip_a_superseded_reader(pools):
    _, pool_b = pools
    held, zero = ga.HeldSet(), ga.GridReader(ga._width(pool_b, "reservoir"))
    # says colour 0 everywhere, through the bias line at a lead of 3 past MARGIN (grid-margin: an
    # untaught reader says 0 only by the tie rule, a lead of 0, which reproduces no cell)
    zero.beta[0, 0] = 3.0
    held.keep(zero, _f(NEW), "d", 1, "zero", None)
    a, near = _task(_recolour, 0), _task(_near, 1)
    assert _run(pool_b, a[0], a[1], held, NEW)["kept"] == 1  # reader 1 solves a
    assert _run(pool_b, a[0], a[1], copy.deepcopy(held), NEW)["start"] == "selected 1"
    assert _run(pool_b, near[0], near[1], copy.deepcopy(held), NEW)["start"] == "refined from 1"
    held.superseded[1] = 0  # set by hand: RB8 is the rule that makes marks; this reads the skip
    r = _run(pool_b, a[0], a[1], copy.deepcopy(held), NEW)
    assert r["start"] == "refined from 0" and r["held"] == 2 and r["unbound"] == 0
    assert _run(pool_b, near[0], near[1], copy.deepcopy(held), NEW)["start"] == "refined from 0"


def test_rb10_a_mark_is_inert_while_its_superseding_reader_is_missing(pools):
    _, pool_b = pools
    held, (demos, t, _) = ga.HeldSet(), _task(_recolour, 0)
    assert _run(pool_b, demos, t, held, NEW)["kept"] == 0
    rec0 = held.readers[0]
    held.keep(ga._reader_from(rec0), _f(NEW), rec0["demo_digest"], 1, "zero", None)  # a twin
    held.superseded[1] = 0  # by hand: since the select-first fold (L1) no rebind makes a mark
    width = ga._width(pool_b, "reservoir")
    assert [i for i, _ in held.bound(_f(NEW), width)[0]] == [0]
    rec = json.loads(json.dumps(held.record()))
    tampered = _tamper(rec, 0)
    back, refused = ga.HeldSet.from_record(rec)
    assert refused == [tampered] and back.superseded == {1: 0}  # refused as it was; mark kept
    assert [i for i, _ in back.bound(_f(NEW), width)[0]] == [1]
    assert _run(pool_b, demos, t, back, NEW)["start"] == "selected 1"
    assert back.record()["superseded"] == [[1, 0]]


def test_held_record_round_trip_keeps_rebinds_marks_and_the_logs(pools):
    pool_a, pool_b = pools
    held, _, _ = _superseded_held(pool_a, pool_b)
    _rebind(held, pool_b, NEW)  # covered: 0 by 1
    held.superseded[1] = (
        0  # a mark by hand (records written before the select-first fold hold them)
    )
    held.rebind_unsolved.append({"reader": 0, "binding": dict(NEW, encoder="zero")})  # v2's form
    text = json.dumps(held.record())
    back, refused = ga.HeldSet.from_record(json.loads(text))
    assert refused == [] and json.dumps(back.record()) == text
    assert back.superseded == {1: 0} and back.next_index == 2 and len(back.rebind_covered) == 1
    assert json.loads(text)["schema"] == "grid.held.v4"
    with pytest.raises(ga.GridRefused, match="malformed"):  # the set's own shape: refused whole
        ga.HeldSet.from_record(dict(json.loads(text), superseded="[[2]]"))
    # lens fold L3: a malformed mark or log entry is refused by itself; the rest of the set loads
    bad = json.loads(text)
    bad["superseded"] += [[2], [1, 0]]  # one pair short; a second mark on reader 1
    bad["rebind_unsolved"].append({"reader": "0", "binding": {}})
    bad["rebind_covered"].append({"reader": 0, "binding": {}})
    back, refused = ga.HeldSet.from_record(bad)
    assert refused == [
        {"entry": "superseded", "value": [2]},
        {"entry": "superseded", "value": [1, 0]},
        {"entry": "rebind_unsolved", "value": {"reader": "0", "binding": {}}},
        {"entry": "rebind_covered", "value": {"reader": 0, "binding": {}}},
    ]
    assert json.dumps(back.record()) == text  # every reader, mark and entry that was well formed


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
    # night's one rebind finds 0 covered by 2 (select first, lens fold L1): logged, nothing kept;
    # 1 is left pending
    first = _child(tmp_path / "h", "night", [a, b])
    assert first["start"] == "zero"
    assert first["rebind"] == {
        "rebound": [],
        "covered": [[0, 2]],
        "unsolved": [],
        "refused": [],
        "no_demos": [],
        "pending": 1,
    }
    lake = first["lake"]
    assert [r["index"] for r in lake["readers"]] == [0, 1, 2] and lake["superseded"] == []
    assert [[e["reader"], e["by"]] for e in lake["rebind_covered"]] == [[0, 2]]
    assert lake["readers"][0]["demos"] == [[i, o] for i, o in a[0]]
    assert lake["readers"][2]["size_rule"] == "same" and lake["readers"][2]["rebound_from"] is None
    # a new process restores it byte for byte, selects reader 2, rebinds the pending one
    back = _child(tmp_path / "h", "back", [a])
    assert back["note"] is None and json.loads(back["restored"]) == lake  # every key and byte
    assert back["start"] == "selected 2" and back["flush_failed"] == 0
    assert back["rebind"]["rebound"] == [[1, 3]] and back["rebind"]["pending"] == 0
    assert back["rebind"]["covered"] == []  # 0's covered entry still counts: 2 is live
    assert back["lake"]["readers"][:3] == lake["readers"]
    assert back["lake"]["readers"][3]["rebound_from"] == 1
    assert back["lake"]["rebind_covered"] == lake["rebind_covered"]
    # a third night has nothing to rebind; the lake is unchanged
    again = _child(tmp_path / "h", "again")
    assert json.loads(again["restored"]) == back["lake"] and again["lake"] == back["lake"]
    assert again["rebind"]["rebound"] == [] and again["rebind"]["pending"] == 0
    # a default persisted brain: its night and close write no grid record
    plain = _child(tmp_path / "d", "default")
    assert plain["restored"] is None and plain["rebind"] is None and plain["holds"] is False
    assert plain["lake"] is None


# ---- lens folds (Dec 21) ---------------------------------------------------------------------


def _up23(g):
    return [[g[r // 2][c // 3] for c in range(3 * len(g[0]))] for r in range(2 * len(g))]


def test_rb14_rebind_reads_the_stored_tasks_size_rule(pools):
    pool_a, pool_b = pools
    demos = [(ga.check_grid(i), ga.check_grid(_up23(i))) for i in ([[1, 2], [3, 4]], [[5, 6, 7]])]
    t, held = [[8, 9], [1, 2], [3, 4]], ga.HeldSet()
    assert _run(pool_a, demos, t, held, OLD)["size_rule"] == "scale_up 2x3"
    report, _ = _rebind(held, pool_b, NEW)
    assert report["rebound"] == [[0, 1]] and report["unsolved"] == []
    assert _run(pool_b, demos, t, held, NEW)["start"] == "selected 1"
    fresh = ga.GridReader(ga._width(pool_b, "reservoir"))
    ga.teach(fresh, copy.deepcopy(pool_b), demos, "reservoir", {}, ga.size_rule(demos))
    assert hashlib.sha256(ga._beta_bytes(fresh.beta)).hexdigest() == held.readers[1]["sha256"]
    assert held.readers[0]["size_rule"] == held.readers[1]["size_rule"] == "scale_up 2x3"


def test_rb15_a_scaled_task_the_wake_loop_kept_on_the_new_pool_covers_its_rebind(pools):
    """Lens B H1's variant: the select-first check reads the stored demos through their rule's
    map; read through the identity map, reader 1 would not reproduce them and a rebind would be
    taught."""
    pool_a, pool_b = pools
    demos = [(ga.check_grid(i), ga.check_grid(_up23(i))) for i in ([[1, 2], [3, 4]], [[5, 6, 7]])]
    t, held = [[8, 9], [1, 2], [3, 4]], ga.HeldSet()
    assert _run(pool_a, demos, t, held, OLD)["kept"] == 0
    assert _run(pool_b, demos, t, held, NEW)["kept"] == 1  # unbound 0: kept again on pool b
    report, _ = _rebind(held, pool_b, NEW)
    assert report["covered"] == [[0, 1]] and report["rebound"] == [] and len(held.readers) == 2


def test_rb16_a_rebind_is_taught_until_solved_or_the_cap_not_to_the_plateau(pools, monkeypatch):
    """Lens fold H2: a rebind's teach never reads the plateau. The toy read's recolour task 6
    stopped on the count plateau at pass 4 when answered (44 of 45 cells); since
    grid-margin-DESIGN-1221.md the plateau reads the margin deficit, which falls at every pass
    here, so the answer runs on to its solve at the margin (pass 13) too. Changed on purpose: the
    plateau is set to stop at the first pass (PATIENCE 0, a test-only rule), and the rebind still
    runs to the solve."""
    pool_a, _ = pools
    demos, t, _ = _task(_recolour, 6, n=5, side=3)
    (woke,), _ = ga.answer_grid_task(copy.deepcopy(pool_a), demos, [t])
    assert (woke["stop"], woke["passes"], woke["short"]) == ("solved", 13, 0)
    monkeypatch.setattr(ga, "PATIENCE", 0)
    (flat,), _ = ga.answer_grid_task(copy.deepcopy(pool_a), demos, [t])
    assert (flat["stop"], flat["passes"]) == ("plateau", 1)
    held = _planted(demos)
    report, _ = _rebind(held, pool_a, NEW)  # pool a again, under another binding's name
    assert report["rebound"] == [[0, 1]] and held.readers[1]["passes"] == 13
    assert held.readers[1]["loo"] == {"exact": 0, "of": 5}  # ruling 4: a rebind keeps its LOO


def test_rb17_an_unsolved_rebind_logs_its_stop_and_a_changed_teach_rule_retries_it(
    pools, monkeypatch
):
    pool_a, _ = pools
    demos, _, _ = _task(_recolour, 6, n=5, side=3)
    held = _planted(demos)
    monkeypatch.setattr(ga, "MAX_PASSES", 3)  # the cap binds before the solve (pass 13)
    report, _ = _rebind(held, pool_a, NEW)
    entry = {"reader": 0, "binding": _f(NEW), "teach": _key(), "stop": "cap", "passes": 3}
    assert report["unsolved"] == [0] and held.rebind_unsolved == [entry]
    assert _key()["max_passes"] == 3
    report, frames = _rebind(held, pool_a, NEW)
    assert report["unsolved"] == [] and frames == 0  # the same rule: not retried
    monkeypatch.undo()  # the rule changed (MAX_PASSES 40 again): the key differs, so it is retried
    report, _ = _rebind(held, pool_a, NEW)
    assert report["rebound"] == [[0, 1]] and len(held.rebind_unsolved) == 1
    # an entry logged before the key existed (grid.held.v2: reader and binding only) is retried
    old = _planted(demos)
    old.rebind_unsolved.append({"reader": 0, "binding": _f(NEW)})
    assert _rebind(old, pool_a, NEW)[0]["rebound"] == [[0, 1]]


def test_rb18_a_covered_entry_stops_counting_while_its_covering_reader_is_missing(pools):
    pool_a, pool_b = pools
    held, demos, t = _superseded_held(pool_a, pool_b)
    assert _rebind(held, pool_b, NEW)[0]["covered"] == [[0, 1]]
    rec = json.loads(json.dumps(held.record()))
    tampered = _tamper(rec, 1)  # the covering reader
    back, refused = ga.HeldSet.from_record(rec)
    assert refused == [tampered] and back.rebind_covered == held.rebind_covered  # entry kept
    report, _ = _rebind(back, pool_b, NEW)
    assert report["covered"] == [] and report["rebound"] == [[0, 2]]  # retried: no live cover
    assert _run(pool_b, demos, t, back, NEW)["start"] == "selected 2"


def test_rb19_an_original_refused_at_restore_is_rebound_from_its_rebound_record(pools):
    """Lens fold L4: the rebound record holds the same demos and digest, so the task stays
    rebindable when its original is lost; the new record still names the original."""
    pool_a, pool_b = pools
    held = _held_on_old(pool_a)
    _rebind(held, pool_b, NEW)  # 0 -> 1 on NEW
    rec = json.loads(json.dumps(held.record()))
    _tamper(rec, 0)
    back, refused = ga.HeldSet.from_record(rec)
    assert [r["index"] for r in refused] == [0] and [r["index"] for r in back.readers] == [1]
    third = dict(OLD, pool=2)
    report, _ = _rebind(back, pool_a, third)
    assert report["rebound"] == [[0, 2]] and back.readers[1]["rebound_from"] == 0
    assert back.readers[1]["demos"] == rec["readers"][1]["demos"]
    assert _rebind(back, pool_a, third)[0]["rebound"] == []  # one rebind per task per binding


def test_rb20_a_held_record_of_another_width_on_the_binding_is_unbound_not_an_error(pools):
    """Lens fold L5: before it, select read a 4-wide beta against 321-wide features (a
    RuntimeError from inside answering and rebinding)."""
    pool_a, pool_b = pools
    width = ga._width(pool_b, "reservoir")
    held = _held_on_old(pool_a)
    held.keep(ga.GridReader(4), _f(NEW), "d", 1, "zero", None)  # on NEW, 4 wide
    with pytest.raises(ga.GridRefused, match="wide"):
        ga._reader_from(held.readers[1], width)
    assert held.bound(_f(NEW), width) == ([], 2)
    demos, t, _ = _task(_recolour, 0)
    r = _run(pool_b, demos, t, copy.deepcopy(held), NEW)
    assert r["start"] == "zero" and r["unbound"] == 2 and r["held"] == 2
    assert _rebind(held, pool_b, NEW)[0]["rebound"] == [[0, 2]]  # its select read past it


def test_rb21_a_size_rule_a_rebind_cannot_read_is_refused_uncounted_and_never_raises(pools):
    """Lens folds M2 / lens B M1: the stored task's rule is read inside the refusal path."""
    pool_a, pool_b = pools
    held = _held_on_old(pool_a, ((_recolour, 0), (_near, 1)))
    held.readers[0]["size_rule"] = "spiral 2x2"  # no rule of the list
    report, _ = _rebind(held, pool_b, NEW, limit=1)
    why = f"REFUSED: held reader 0 size rule 'spiral 2x2' is not a rule of {ga.SIZE_RULES_VERSION}"
    assert report["refused"] == [[0, why]] and report["rebound"] == [[1, 2]]  # not counted
    assert held.rebind_unsolved == [] and report["pending"] == 0
    # stored demos no rule gives every shape (kept before a list change; planted here): refused
    mixed = _planted([([[1]], [[1, 1]]), ([[2]], [[2, 2, 2]])])
    report, frames = _rebind(mixed, pool_b, NEW)
    assert report["refused"] == [[0, "REFUSED: shape not supported"]] and frames == 0


def test_rb22_state_counts_readers_without_demos_and_the_tasks_a_rebind_still_owes():
    from snn_data_lake.engine.brain import _reservoir_binding, make_brain

    brain = make_brain(seed=0, persist=False, device="cpu")
    st = brain.state()
    assert (st["grid_held_no_demos"], st["grid_held_pending"]) == (0, 0)
    a, b = _task(_recolour, 0), _task(_near, 1)
    for d, t, _ in (a, b):
        assert brain.answer_grid_task(d, [t], carry=True)[0]["kept"] is not None
    assert brain.state()["grid_held_pending"] == 0
    brain.reservoir = make_reservoir(1)  # every held task is owed a rebind on the new binding
    assert brain.state()["grid_held_pending"] == 2
    brain.rebind_grid_held(1)
    assert brain.state()["grid_held_pending"] == 1
    brain.rebind_grid_held()
    assert brain.state()["grid_held_pending"] == 0
    # M1: a PR-108-era reader (no stored demos, phi-only width, no feature schema) is held and
    # counted, and can never be used again: unbound under the schema, never rebound
    res = brain.reservoir
    old_binding = json.loads(json.dumps(dict(_reservoir_binding(res, brain._seed), n=res.n)))
    h = ga.HeldSet()
    h.keep(ga.GridReader(res.n), old_binding, "old", 1, "zero", None)
    v1 = {k: v for k, v in h.readers[0].items() if k in ga._READER_KEYS_V1}
    rec = {"schema": "grid.held.v1", "next_index": 1, "readers": [v1], "uses": []}
    brain._grid_held = ga.HeldSet.from_record(rec)[0]
    st = brain.state()
    assert (st["grid_held_readers"], st["grid_held_no_demos"], st["grid_held_pending"]) == (1, 1, 0)
    r = brain.answer_grid_task(a[0], [a[1]], carry=True)[0]
    assert r["unbound"] == 1 and r["start"] == "zero"
    assert brain.rebind_grid_held()["no_demos"] == [0]


def test_rb24_a_rebind_kept_earlier_in_the_call_covers_a_later_task(pools):
    """Lens folds 2, M2 (the lens's plant PB: a rebind kept in the call did not join the live
    readers): one task held on two old bindings is two originals with one set of demos. The first
    is rebound (2); its reader joins the live ones at once, so the second is covered by it, not
    rebound a second time."""
    pool_a, pool_b = pools
    held = _held_on_old(pool_a)
    demos, t, _ = _task(_recolour, 0)
    assert _run(pool_a, demos, t, held, dict(OLD, pool=9))["kept"] == 1  # the same task, again
    report, _ = _rebind(held, pool_b, NEW)
    assert report["rebound"] == [[0, 2]] and report["covered"] == [[1, 2]]
    assert len(held.readers) == 3
    assert held.rebind_covered == [{"reader": 1, "binding": _f(NEW), "by": 2, "solved": ga.SOLVED}]


CHILD_FLUSH = r"""
import json, sys
from snn_data_lake.engine.brain import make_brain, make_reservoir, GRID_READERS_STATE
from snn_data_lake.readout import grid_answer as ga
from snn_data_lake.substrate.home import load_state
mode, tasks = sys.argv[1], json.loads(sys.argv[2])
b = make_brain(seed=0, persist=True, device="cpu")
out = {"note": b._grid_held_note}
if mode == "plant":  # two readers, a mark and one entry in each log, as a lake can hold them
    held = b._grid_held = ga.HeldSet()
    for d, t in tasks:
        ga.answer_grid_task(make_reservoir(1), d, [t], held=held, binding={"pool": 1})
    held.superseded[1] = 0
    held.rebind_unsolved.append({"reader": 0, "binding": {"pool": 2}})
    held.rebind_covered.append({"reader": 1, "binding": {"pool": 3}, "by": 0})
else:  # each change loses a restored mark or entry: the flush refuses it; the last only appends
    held, flushes = b._grid_held, []
    by = held.superseded.pop(1)
    flushes.append(b._flush_grid_held())
    held.superseded[1] = by
    entry = held.rebind_unsolved.pop()
    flushes.append(b._flush_grid_held())
    held.rebind_unsolved.append(entry)
    held.rebind_covered[0] = dict(held.rebind_covered[0], by=1)
    flushes.append(b._flush_grid_held())
    held.rebind_covered[0] = dict(held.rebind_covered[0], by=0)
    held.rebind_unsolved.append({"reader": 1, "binding": {"pool": 2}})
    flushes.append(b._flush_grid_held())
    out["flushes"] = flushes
b.close()
out["failed"] = b._grid_held_flush_failed
out["lake"] = load_state(GRID_READERS_STATE, default=None)
print("@@" + json.dumps(out))
"""


@pytest.mark.slow
@pytest.mark.pool
def test_rb23_the_flush_never_forgets_a_restored_mark_or_log_entry(tmp_path):
    """Lens B L2: beside the head-exact reader rule, the restored marks stay a subset of the
    held set's and each restored log stays a prefix of its log; else the flush writes nothing."""
    env = dict(
        os.environ,
        NORD_HOME=str(tmp_path),
        SNDL_LIVE_HOME_GUARD="1",
        PYTHONPATH=SRC,
        PYTHONUTF8="1",
    )

    def child(mode, tasks=()):
        out = subprocess.run(  # noqa: S603 - our interpreter, our literal source
            [sys.executable, "-c", CHILD_FLUSH, mode, json.dumps([[d, t] for d, t, _ in tasks])],
            capture_output=True,
            text=True,
            env=env,
        )
        assert out.returncode == 0, out.stderr[-2000:]
        return json.loads([x for x in out.stdout.splitlines() if x.startswith("@@")][-1][2:])

    lake = child("plant", [_task(_recolour, 0), _task(_near, 1)])["lake"]
    assert lake["superseded"] == [[1, 0]] and len(lake["rebind_covered"]) == 1
    out = child("check")
    assert out["note"] is None and out["flushes"] == [False, False, False, True]
    assert out["failed"] == 3
    assert out["lake"]["rebind_unsolved"] == lake["rebind_unsolved"] + [
        {"reader": 1, "binding": {"pool": 2}}
    ]
    assert dict(out["lake"], rebind_unsolved=lake["rebind_unsolved"]) == lake
