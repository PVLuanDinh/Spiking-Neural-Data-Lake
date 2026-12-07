"""R2 / T103 finding F2 (dev campaign 2026-12-07, seed 15001): a prototype recruited in a session
and a kill inside the night's persist block before `_flush_prototypes` lost that prototype, so the
restore refused its percepts as `vocab` and the grower's buffer differed from the twin's.
Reviewers A-D ruled the order circadian -> reservoir -> prototypes -> growth. Reds (OWED-
RECONCILE-1206.md section 8): (a) a kill at every point between the prototype flush and the growth
flush restores with no refusal, a consistent prototype set and the twin's buffer; (b) a kill after
both flushes leaves the twin's lake bytes; (d) an orphan prototype (flushed, its growth not) trips
no growth-keyed guard. Recruitment is PLANTED (vigilance raised for the first wake ticks of
session 2) so it never depends on the seed. Dev seed 15000 (R2's block)."""

import json
import os
import subprocess
import sys

import pytest

pytestmark = [pytest.mark.slow, pytest.mark.pool]

SEED = 15000
PLANT = 3  # prototypes recruited in session 2, before its night

_CHILD = r"""
import hashlib, json, os, sys
from pathlib import Path
home_dir, spec = sys.argv[1], json.loads(sys.argv[2])
from snn_data_lake.engine.brain import make_brain
from snn_data_lake.substrate import home

def lake_sha():
    return hashlib.sha256(Path(home.knowledge_path()).read_bytes()).hexdigest()

def snap(b):
    n = b.neuro
    return {"buf_x": [list(map(float, x)) for x in n._buf_x], "buf_y": [int(y) for y in n._buf_y],
            "cats": sorted(int(c) for c in n._categories), "refusals": dict(n.transition_refusals),
            "n_units": int(b.brain.arm.learner.n_units), "fault": getattr(b, "_r2_fault", None)}

def done(out):
    print("RESULT " + json.dumps(out), flush=True)
    os._exit(0)

b = make_brain(seed=spec["seed"], persist=True, device="cpu")
if spec["mode"] == "s1":
    nights = b._nights
    while b._nights == nights:
        b.tick()
    b.close()
    done({"ok": True})
if spec["mode"] == "restore":
    out = snap(b)
    for _ in range(spec.get("ticks", 0)):  # the orphan prototype meets the grower's feed
        b.tick()
    done(dict(out, feed_refusals=b._neuro_feed_refusals, fault_after=getattr(b, "_r2_fault", None)))
# session 2: plant PLANT recruitments through the real wake path, then run to the night's flush
learner = b.brain.arm.learner
start, vig = learner.n_units, learner.vigilance
learner.vigilance = 1.01  # every novel percept recruits
for _ in range(400):
    if learner.n_units >= start + spec["plant"]:
        break
    b.tick()
learner.vigilance = vig
planted = learner.n_units - start
nights, point = b._nights, spec.get("kill")
real_p, real_g = b._flush_prototypes, b._flush_growth

def at(name):
    if b._nights == nights and point == name:  # the night block of THIS session's night
        out = dict(snap(b), planted=planted, point=name, lake_sha=lake_sha())
        done(out)

def protos(*a, **k):
    r = real_p(*a, **k)
    at("after_prototypes")
    return r

def growth(*a, **k):
    at("before_growth")
    r = real_g(*a, **k)
    at("after_growth")
    return r

b._flush_prototypes, b._flush_growth = protos, growth
for _ in range(4 * b.day_period):
    b.tick()
raise RuntimeError("no night flush reached")
"""


def _run(home, spec):
    env = dict(os.environ, NORD_HOME=str(home), PYTHONUTF8="1")
    env["PYTHONPATH"] = os.pathsep.join(
        p for p in (os.path.join(os.getcwd(), "src"), env.get("PYTHONPATH", "")) if p
    )
    proc = subprocess.run(
        [sys.executable, "-c", _CHILD, str(home), json.dumps(spec)],
        capture_output=True,
        text=True,
        env=env,
        timeout=900,
    )
    for line in reversed((proc.stdout or "").splitlines()):
        if line.startswith("RESULT "):
            return json.loads(line[len("RESULT ") :])
    raise RuntimeError(f"child produced no RESULT.\nstderr:{proc.stderr[-3000:]}")


def _lake(home):
    import hashlib

    return hashlib.sha256((home / "brain_lake.bin").read_bytes()).hexdigest()


@pytest.fixture(scope="module")
def session1(tmp_path_factory):
    home = tmp_path_factory.mktemp("r2fo-s1")
    assert _run(home, {"seed": SEED, "mode": "s1"})["ok"]
    return home


def _copy(src, dst):
    import shutil

    shutil.copytree(src, dst)
    return dst


def _killed_and_twin(session1, tmp_path, point):
    killed = _copy(session1, tmp_path / "killed")
    twin = _copy(session1, tmp_path / "twin")
    spec = {"seed": SEED, "mode": "s2", "plant": PLANT, "kill": point}
    at_kill = _run(killed, spec)
    at_twin = _run(twin, spec)  # the same schedule: its snapshot at the point IS the twin's state
    restored = _run(_copy(killed, tmp_path / "restored"), {"seed": SEED, "mode": "restore"})
    return killed, at_kill, at_twin, restored


@pytest.mark.parametrize("point", ["after_prototypes", "before_growth", "after_growth"])
def test_a_kill_between_the_prototype_and_growth_flush_restores_the_twin(session1, tmp_path, point):
    killed, at_kill, at_twin, restored = _killed_and_twin(session1, tmp_path, point)
    assert at_kill["planted"] == PLANT, "the planted recruitment did not happen"
    assert at_kill == at_twin, "same schedule, same state at the kill point"
    assert restored["refusals"] == {}, f"restore refused percepts: {restored['refusals']}"
    assert restored["n_units"] == at_twin["n_units"], "restore lost a prototype"
    for key in ("buf_x", "buf_y", "cats"):
        assert restored[key] == at_twin[key], f"hydrated {key} differs from the twin's"


def test_b_a_kill_after_both_flushes_leaves_the_twins_lake_bytes(session1, tmp_path):
    killed, at_kill, at_twin, _ = _killed_and_twin(session1, tmp_path, "after_growth")
    assert _lake(killed) == at_twin["lake_sha"] == at_kill["lake_sha"]


def test_d_an_orphan_prototype_trips_no_growth_keyed_guard(session1, tmp_path):
    killed, _, at_twin, _ = _killed_and_twin(session1, tmp_path, "before_growth")
    restored = _run(
        _copy(killed, tmp_path / "restored_d"), {"seed": SEED, "mode": "restore", "ticks": 300}
    )
    assert restored["fault"] is None and restored["fault_after"] is None, restored
    assert restored["n_units"] == at_twin["n_units"]
    assert restored["refusals"] == {}
    assert restored["feed_refusals"] == 0, "the grower refused a percept of the orphan prototype"
