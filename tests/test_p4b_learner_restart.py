"""P4b part 2: every record of the plan's section 7.2 comes back after a kill, and a restart loses
nothing that `eligible_circuit_census.RESTART_RULINGS` does not name."""

import datetime
import inspect
import json
import os
import subprocess
import sys
import types

import numpy as np
import pytest

from snn_data_lake.instruments.eligible_circuit_census import (
    RESTART_DUE,
    RESTART_RULINGS,
    restart_gaps,
    restart_ruling,
)

WALK = os.path.join(os.path.dirname(os.path.abspath(__file__)), "p4b_census_walk.py")


#: Kinds of object the walk cannot read, and why nothing learned hides in one.
NOT_LEARNERS = {
    "_io.BufferedWriter": "an open file",
    "_struct.Struct": "a byte layout",
    "_thread.RLock": "a lock",
    "_thread.lock": "a lock",
    "builtins.module": "code",
    "mujoco._structs.MjData": "the simulated body; its pose is not learned",
    "mujoco._structs.MjModel": "the simulated body's fixed description",
    "weakref.WeakValueDictionary": "links to the posed actors, which the walk reads on their own",
}


def _need_perception():
    """git does not carry the two perception files, and a brain without them uses fewer learners."""
    from snn_data_lake.engine.brain import _model_asset

    files = [
        _model_asset("SNN_EPROP_CKPT", "models/eprop_nmnist.pt"),
        _model_asset("SNN_EPROP_AUDIO_CKPT", "models/eprop_shd.pt"),
    ]
    missing = [f for f in files if not os.path.exists(f)]
    assert not missing, f"this test needs the perception files; copy in {missing}"


def _start(home, *args):
    src = os.path.join(os.path.dirname(os.path.dirname(WALK)), "src")
    env = dict(os.environ, PYTHONUTF8="1", NORD_HOME=str(home), PYTHONHASHSEED="0", PYTHONPATH=src)
    # learn_daemon.bat's settings, but for NORD_SELFMOD, which lets a brain edit code
    env.pop("NORD_SELFMOD", None)
    env.update(NORD_TIME_CELLS_RESTORE="1", NORD_ESTOP_SELF_CLEAR="1")
    return subprocess.Popen(
        [sys.executable, WALK, *map(str, args)],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        encoding="utf-8",
        env=env,
    )


def _result(p, timeout=900):
    out, err = p.communicate(timeout=timeout)
    for line in out.splitlines():
        if line.startswith("CENSUS "):
            return json.loads(line[7:])
    raise AssertionError(f"no result (rc={p.returncode})\n{err[-2000:]}")


@pytest.fixture(scope="module")
def lived(tmp_path_factory):
    """One brain's life, and the two homes it leaves: closed, and killed right after a flush."""
    from snn_data_lake.substrate.home import assert_not_live_home

    pytest.importorskip("torch")
    _need_perception()
    root = tmp_path_factory.mktemp("p4b")
    home, kill = root / "home", root / "kill"
    home.mkdir()
    assert_not_live_home(str(home))
    return root, home, kill, _result(_start(home, "parent", home, kill, 60))


@pytest.mark.pool  # D-176: spawns brain child pythons (>= 1.5 GB); never beside xdist
@pytest.mark.slow
def test_every_learner_comes_back_and_nothing_unnamed_is_lost(lived):
    from snn_data_lake.engine.learner_records import NAMES

    _root, home, kill, was = lived
    assert was["nights"] >= 1, "the life must hold a night"
    assert [n for n in NAMES if not was["saved"][n]] == [], (
        "a learner did not move, or was not saved"
    )

    killed, closed = map(_result, [_start(h, "child", h) for h in (kill, home)])
    for name in NAMES:
        assert killed["loaded"].get(name) == was["saved"][name], f"{name} did not come back"
    assert killed["note"] is None and closed["note"] is None, (killed["note"], closed["note"])
    values = [row[0] for row in was["saved"]["policy"]["state"]["_recall_value"]]
    assert killed["recall"] in values, "a cue from before the restart finds no learned value"

    unknown = {kind: at for kind, at in was["unknown"].items() if kind not in NOT_LEARNERS}
    assert not unknown, f"{unknown}: teach p4b_census_walk.walk to read it, or name it above"
    today = datetime.date.today().isoformat()
    gaps = restart_gaps(was["moved"], closed["fields"], closed["waiting"], today)
    assert not any(gaps.values()), (
        f"{gaps}: give a new learner a record in engine/learner_records.py, or a row in "
        "RESTART_RULINGS; do not move the date"
    )


@pytest.mark.pool  # D-176: spawns a brain child python (>= 1.5 GB); never beside xdist
@pytest.mark.slow
def test_two_posed_problems_lose_nothing_unnamed(tmp_path):
    """The lives above pose no problem. Here two are solved, the second through trials."""
    from snn_data_lake.substrate.home import assert_not_live_home

    pytest.importorskip("torch")
    _need_perception()
    assert_not_live_home(str(tmp_path))
    was = _result(_start(tmp_path, "posed", tmp_path), 1800)
    assert was["solved"] == ["SOLVED", "SOLVED"] and was["same answers"]
    for pid in ("gs.t0.p3.0", "gs.t1.q3.1"):  # met here first, not under a path with a loose row
        path = f"brain._g9_actors[{pid}].reader.learner.neurons[0].w"
        assert path in was["moved"], f"the walk no longer sees what {pid} learns"
        pool = f"brain._g9_actors[{pid}].reader.drive._pool._kt.state.arrays"
        for path in (f"{pool}[thr]", f"{pool}[sign]"):
            assert was["fixed"][path] == was["fields"][path], path
    unknown = {kind: at for kind, at in was["unknown"].items() if kind not in NOT_LEARNERS}
    today = datetime.date.today().isoformat()
    gaps = restart_gaps(was["moved"], was["fields"], was["waiting"], today)
    del gaps["not exercised"]  # this life meets no contact
    assert not unknown and not any(gaps.values()), (unknown, gaps)


@pytest.mark.pool  # D-176: spawns brain child pythons (>= 1.5 GB); never beside xdist
@pytest.mark.slow
def test_a_long_life_loses_nothing_unnamed(tmp_path):
    """1,500 ticks: more episodes than a start reloads, and fields a short life never moves."""
    from snn_data_lake.substrate.home import assert_not_live_home

    pytest.importorskip("torch")
    _need_perception()
    home = tmp_path / "home"
    home.mkdir()
    assert_not_live_home(str(home))
    was = _result(_start(home, "parent", home, tmp_path / "kill", 1500), 3600)
    now = _result(_start(home, "child", home))
    assert "brain._time_clock.thresholds" in was["moved"], "no reward moved the clock"
    unknown = {kind: at for kind, at in was["unknown"].items() if kind not in NOT_LEARNERS}
    today = datetime.date.today().isoformat()
    gaps = restart_gaps(was["moved"], now["fields"], now["waiting"], today)
    assert not unknown and not any(gaps.values()), (unknown, gaps)


@pytest.mark.pool  # D-176: spawns a brain child python (>= 1.5 GB); never beside xdist
@pytest.mark.slow
def test_a_spoiled_record_or_learner_is_refused_whole_and_named(lived, tmp_path):
    import shutil

    from snn_data_lake.engine.brain import ARM_IDS

    home = tmp_path / "spoiled"
    empty = tmp_path / "empty"
    empty.mkdir()
    shutil.copytree(lived[2], home)
    got = _result(_start(home, "faults", home, empty))

    assert got["boot note"] == "refused: ['attention']", got["boot note"]
    assert got["carried"], "a refused record was lost before its learner learned anything"
    assert len(got["kept"]) == 1 and got["written"], got["kept"]
    assert got["accepted"] == [], "a record of another binding, or with a bad value, was loaded"
    assert got["changed"] == [], "a refused record changed the live learner"
    assert got["place"] == [False, True], "the place group was half loaded"
    assert got["next boot"] == "held at the last flush: ['policy']", got["next boot"]
    assert "flush fault: ['policy'] (policy: " in got["reason"], got["reason"]
    assert got["nan"] == [["policy"], True], got["nan"]
    assert got["reward head"][0] == ["jepa"], got["reward head"]
    assert "flush fault: ['jepa']" in got["reward head"][1], got["reward head"]
    assert sorted(got["gains"]) == ["arm", *sorted(ARM_IDS)], got["gains"]
    assert got["held"] == [3, 0], got["held"]  # three faulty flushes in a row, then a clean one
    assert got["empty"] == [False, True] and got["only"] == ["policy"], (got["empty"], got["only"])


def _pass():
    """One moved field per record row, all of them restored."""
    moved = {}
    for kind, _holder, _why, names in RESTART_RULINGS:
        if kind == "RECORD":
            moved["brain." + names.split()[0].replace("*", "w").replace("?", "1")] = "1"
    return moved


def test_the_census_has_a_reachable_red_of_every_kind(monkeypatch):
    from snn_data_lake.instruments import eligible_circuit_census as census

    # no store is dated now (2026-12-28); the kind stays for the next one
    dated = ("DATED", RESTART_DUE, "a planted line", "_dated")
    monkeypatch.setattr(census, "RESTART_RULINGS", (*RESTART_RULINGS, dated))
    moved = _pass()
    clean = {"unruled": [], "lost": [], "overdue": [], "unreturned": [], "not exercised": []}
    assert restart_gaps(moved, moved, [], "2026-12-23") == clean

    def gaps(more=None, drop=(), waiting=(), today="2026-12-23"):
        live = {k: v for k, v in {**moved, **(more or {})}.items() if k not in drop}
        got = restart_gaps(live, moved, list(waiting), today)
        return {k: v for k, v in got.items() if v}

    # a new learner object, a plain number on the arm, a table with pair keys
    for path in ("brain._new.w", "brain.brain.arm._new_gain", "brain._new_value"):
        assert gaps({path: "1"}) == {"unruled": [path]}
    # a learner that has a record and did not move
    assert gaps(drop=["brain._gsm.w"]) == {"not exercised": ["self_model"]}
    # a record that came back otherwise; the same while its learner is not built yet
    assert gaps({"brain._gsm.w": "2"}) == {"lost": ["brain._gsm.w"]}
    assert gaps({"brain._gsm.w": "2"}, waiting=["self_model"]) == {}
    # another store's field that came back otherwise; one rebuilt or loaded later is not held to it
    assert gaps({"brain._salience_calib.w": "2"}) == {"unreturned": ["brain._salience_calib.w"]}
    assert gaps({"brain._episode_window": "2", "brain._skills_state": "2"}) == {}
    # a dated line, before and after its date
    assert gaps({"brain._dated": "2"}) == {}
    assert gaps({"brain._dated": "2"}, today="2027-02-01") == {"overdue": ["brain._dated"]}


def test_the_rulings_name_every_record_and_no_field_twice():
    from snn_data_lake.engine.learner_records import NAMES

    holders = [holder for kind, holder, _why, _names in RESTART_RULINGS if kind == "RECORD"]
    assert sorted(holders) == sorted(NAMES)
    assert {k for k, *_ in RESTART_RULINGS} == {
        "PASSING",
        "RECORD",
        "SAVED",
        "REBUILT",
        "LATER",
    }
    assert restart_ruling("brain._drives.drives[energy].level") == ("PASSING", "")
    assert restart_ruling("brain._skills._domains[a].rng")[0] == "LATER"  # saved with the skills
    assert restart_ruling("brain.brain.arm.jepa._buf")[0] == "PASSING"
    assert restart_ruling("brain.brain.arm.jepa.We") == ("RECORD", "jepa")


def test_the_growth_engine_s_own_table_agrees():
    from snn_data_lake.growth.neurogenesis_engine import ENGINE_STATE

    kinds = {k: restart_ruling(f"brain.grower.percept.engine.{k}")[0] for k in ENGINE_STATE}
    assert not {
        k for k, v in ENGINE_STATE.items() if (v[0] == "process") != (kinds[k] == "PASSING")
    }


def test_the_walk_reads_every_kind_it_meets_and_names_the_rest():
    import array
    import threading

    import torch
    from p4b_census_walk import walk

    class Slotted:
        __slots__ = ("w",)
        __module__ = "snn_data_lake.made_up"

    class Root:
        __module__ = "snn_data_lake.made_up"

    def root():
        b = Root()
        b.slot, b.t, b.arr = Slotted(), torch.zeros(3), array.array("d", [0.0])
        b.slot.w = 0.0
        b.g = torch.Generator().manual_seed(0)
        b.rng, b.many = np.random.default_rng(0), [[float(i)] for i in range(60)]
        return b

    a, b = root(), root()
    unknown = {}
    before = walk(a, unknown)
    assert walk(b) == before and unknown == {}
    b.slot.w, b.t[1], b.arr[0], b.many[59][0] = 1.0, 1.0, 1.0, -1.0
    b.rng.random()
    torch.rand(1, generator=b.g)
    after = walk(b)
    moved = {k.split("[")[0] for k in after if after[k] != before.get(k)}
    assert moved == {
        "brain.slot.w",
        "brain.t",
        "brain.arr",
        "brain.many",
        "brain.rng",
        "brain.g",
    }, moved
    b.lock = threading.Lock()
    walk(b, unknown)
    assert unknown == {"_thread.lock": "brain.lock"}


class _Ours:
    """One learned number, in an object the walk takes for this package's."""

    __module__ = "snn_data_lake.made_up"

    def __init__(self, w):
        self.w = w


class _OursCallable(_Ours):
    __module__ = "snn_data_lake.made_up"

    def __call__(self):
        return self.w


def _long(w):
    row = np.zeros(5000)
    row[2500] = w
    return row


def _layer(w):
    import torch

    layer = torch.nn.Linear(2, 2)
    with torch.no_grad():
        layer.weight.fill_(w)
        layer.bias.fill_(0.0)
    return layer


@pytest.mark.parametrize(
    "held",
    [
        lambda w: {"a": [_Ours(w)]},
        lambda w: [("a", _Ours(w))],
        lambda w: [(1, _long(w))],
        lambda w: {"a": _OursCallable(w)},
        lambda w: _layer(w),
        lambda w: [_layer(w)],
        lambda w: {_Ours(w)},
        lambda w: np.array([_Ours(w), None], dtype=object),
    ],
    ids=[
        "list in a dict",
        "tuple in a list",
        "long array in a tuple",
        "callable object",
        "torch layer",
        "torch layer in a list",
        "set",
        "array of objects",
    ],
)
def test_one_number_changed_anywhere_shows(held):
    from p4b_census_walk import walk

    unknown = {}
    was, same, now = (walk(_Ours(held(w)), unknown) for w in (0.0, 0.0, 1.0))
    assert was == same != now and unknown == {}


def test_a_box_shows_its_kind_its_limit_and_its_order():
    from collections import deque

    from p4b_census_walk import _shown

    assert _shown([{"b": 1, "a": 2}]) == _shown([{"a": 2, "b": 1}])
    boxes = [[], (), {}, set(), deque(), deque(maxlen=2), [1, 2], [2, 1], {1, 2}, {1: 2}, [[1, 2]]]
    assert len({repr(_shown(o)) for o in [*boxes, deque([1, 2]), deque([1, 2], 2)]}) == 13


def test_an_episode_the_recall_store_cannot_read_is_counted(monkeypatch):
    from snn_data_lake.engine.brain import Brain
    from snn_data_lake.substrate import home

    def encode(content):
        if content["what"] == "bad":
            raise ValueError("unreadable")

    notes = []
    b = types.SimpleNamespace(
        _episode_consolidator=types.SimpleNamespace(
            capacity=8, encode=lambda c: c, store=lambda code, ep: None
        ),
        _episodic=types.SimpleNamespace(encode=encode, to_reload=lambda *a: (eps, gone, 0)),
        _grid_place=None,
        _affect_core=None,
        _recall_value={},
        _add_restore_note=notes.append,
    )
    eps = [{"what": "a"}, {"what": "bad"}, {"what": "b"}]
    gone = set()
    monkeypatch.setattr(home, "load_episodes", lambda limit: eps)
    Brain._restore_episodes(b)
    assert b._episodes_restored == 3 and b._episode_window == eps
    Brain._restore_recall(b)
    assert notes == ["episodes the recall store could not read: 1"]
    eps = eps[:1]
    Brain._restore_recall(b)
    assert len(notes) == 1  # nothing to say when every episode reads


def test_only_a_clock_that_was_read_back_is_saved_at_a_flush():
    from snn_data_lake.engine.brain import Brain

    saves = []
    clock = types.SimpleNamespace(save=lambda: saves.append(1) or True)

    def flush(note, persist=True, clock=clock):
        b = types.SimpleNamespace(
            _persist=persist, _time_clock=clock, _time_cells_restore_note=note
        )
        return Brain._flush_time_clock(b)

    assert flush("") and flush("nothing persisted") and len(saves) == 2
    assert not flush("disabled") and not flush("length mismatch: 3 != 4")
    assert not flush("", persist=False) and not flush("", clock=None)
    assert len(saves) == 2
    # the save on growth goes the same way
    assert inspect.getsource(Brain).count("self._time_clock.save()") == 1
