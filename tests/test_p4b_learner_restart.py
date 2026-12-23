"""P4b part 2: every record of the plan's section 7.2 comes back after a kill, and a restart loses
nothing that `eligible_circuit_census.RESTART_RULINGS` does not name."""

import datetime
import json
import os
import subprocess
import sys

import pytest

from snn_data_lake.instruments.eligible_circuit_census import (
    RESTART_DUE,
    RESTART_RULINGS,
    restart_gaps,
    restart_ruling,
)

WALK = os.path.join(os.path.dirname(os.path.abspath(__file__)), "p4b_census_walk.py")


def _start(home, *args):
    src = os.path.join(os.path.dirname(os.path.dirname(WALK)), "src")
    env = dict(os.environ, PYTHONUTF8="1", NORD_HOME=str(home), PYTHONHASHSEED="0", PYTHONPATH=src)
    return subprocess.Popen(
        [sys.executable, WALK, *map(str, args)],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        encoding="utf-8",
        env=env,
    )


def _result(p):
    out, err = p.communicate(timeout=900)
    for line in out.splitlines():
        if line.startswith("CENSUS "):
            return json.loads(line[7:])
    raise AssertionError(f"no result (rc={p.returncode})\n{err[-2000:]}")


@pytest.fixture(scope="module")
def lived(tmp_path_factory):
    """One brain's life, and the two homes it leaves: closed, and killed right after a flush."""
    from snn_data_lake.substrate.home import assert_not_live_home

    pytest.importorskip("torch")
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

    today = datetime.date.today().isoformat()
    gaps = restart_gaps(was["moved"], closed["fields"], closed["waiting"], today)
    assert not any(gaps.values()), (
        f"{gaps}: give a new learner a record in engine/learner_records.py, or a row in "
        "RESTART_RULINGS; do not move the date"
    )


@pytest.mark.pool  # D-176: spawns a brain child python (>= 1.5 GB); never beside xdist
@pytest.mark.slow
def test_a_spoiled_record_or_learner_is_refused_whole_and_named(lived, tmp_path):
    import shutil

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
    assert sorted(got["gains"]) == ["arm", "arm_gains", "q"], got["gains"]
    assert got["held"] == [3, 0], got["held"]  # three faulty flushes in a row, then a clean one
    assert got["empty"] == [False, True] and got["only"] == ["policy"], (got["empty"], got["only"])


def _pass():
    """One moved field per record row, all of them restored."""
    moved = {}
    for kind, _holder, _why, names in RESTART_RULINGS:
        if kind == "RECORD":
            moved["brain." + names.split()[0].replace("*", "w").replace("?", "1")] = "1"
    return moved


def test_the_census_has_a_reachable_red_of_every_kind():
    moved = _pass()
    clean = {"unruled": [], "lost": [], "overdue": [], "not exercised": []}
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
    # a dated line, before and after its date
    assert gaps({"brain._nov_base": "2"}) == {}
    assert gaps({"brain._nov_base": "2"}, today="2027-02-01") == {"overdue": ["brain._nov_base"]}


def test_the_rulings_name_every_record_and_no_field_twice():
    from snn_data_lake.engine.learner_records import NAMES

    holders = [holder for kind, holder, _why, _names in RESTART_RULINGS if kind == "RECORD"]
    assert sorted(holders) == sorted(NAMES)
    assert {k for k, *_ in RESTART_RULINGS} == {"PASSING", "RECORD", "SAVED", "DATED"}
    assert all(h == RESTART_DUE for k, h, *_ in RESTART_RULINGS if k == "DATED")
    assert restart_ruling("brain._drives.drives[energy].level") == ("PASSING", "")
    assert restart_ruling("brain.brain.arm.jepa._buf")[0] == "PASSING"
    assert restart_ruling("brain.brain.arm.jepa.We") == ("RECORD", "jepa")
