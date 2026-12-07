"""Prototype journal r1 (R2 F2 owed item; reviewers A-D 2026-12-07, record section 9 and
DESIGN-PROTO-JOURNAL-1207.md). A kill before `_flush_prototypes` used to lose every prototype
recruited since the last flush, silently. Now the arm learner re-observes its journaled `percept`
rows (R) and the vision/audio learners re-add their write-ahead `proto_recruit` rows (J), onto the
flushed state, only when the rebuild is exact; otherwise that store is refused by name and the boot
goes on. Reds:
  (R3) kill after k recruits, before the flush: prototypes, ids and the learner's state digest equal
       the unkilled twin's, at several k, and once where a landed growth record names a recruit;
  (R1) the rebuild writes nothing: 0 lake bytes appended, every state field but the prototype ones
       equal to a boot without the rebuild;
  (R2) a planted mismatch (an unjournaled rule change) is refused by name, the store stays as
       flushed, the boot goes on;
  (J)  vision recruits re-added exactly after a kill; a planted unjournaled recruit refuses by name;
       a row that does not land refuses the recruit (write-ahead);
  (old) an older build's strict reader refuses a lake holding a proto_recruit row (git show).
Recruitment is PLANTED through the real wake path (one-hot percepts), never seed-dependent.
Dev seed 15000 (R2's block)."""

import json
import os
import shutil
import subprocess
import sys

import pytest

SEED = 15000
OLD_BUILD = "a92ccd42"  # PR 55 before the prototype journal

_CHILD = r"""
import hashlib, json, os, sys
from pathlib import Path
home_dir, spec = sys.argv[1], json.loads(sys.argv[2])
from snn_data_lake.engine import brain as brain_mod
from snn_data_lake.substrate import home

def lake_sha():
    p = Path(home.knowledge_path())
    return hashlib.sha256(p.read_bytes()).hexdigest() if p.exists() else None

def learner(l):
    if l is None:
        return None
    d = l.state_dict()
    return {"protos": d["prototypes"], "n": l.n_units,
            "digest": hashlib.sha256(json.dumps(d, sort_keys=True).encode()).hexdigest()}

def snap(b):
    m = getattr(b.neuro, "_model", None) if b.neuro is not None else None
    return {"arm": learner(b.brain.arm.learner), "vis": learner(b._vis_learner),
            "m_out": int(m.m) if m is not None else None, "fault": getattr(b, "_r2_fault", None)}

def done(out):
    print("RESULT " + json.dumps(out), flush=True)
    os._exit(0)

if spec["mode"] == "restore":
    if spec.get("no_rebuild"):
        brain_mod.Brain._r2_rebuild_prototypes = lambda self, events: None
    before = lake_sha()
    b = brain_mod.make_brain(seed=spec["seed"], persist=True, device="cpu")
    st = b.state()
    fields = {k: hashlib.sha256(json.dumps(v, sort_keys=True, default=str).encode()).hexdigest()
              for k, v in st.items()}
    done(dict(snap(b), lake_before=before, lake_after=lake_sha(), fields=fields,
              rebuild=b._r2_proto_rebuild, note=b._prototypes_restore_note))

b = brain_mod.make_brain(seed=spec["seed"], persist=True, device="cpu")
if spec["mode"] == "s1":
    nights = b._nights
    while b._nights == nights:
        b.tick()
    b.close()
    done({"ok": True})

# session 2: plant recruits through the real wake path, then run to the night's flush
arm = b.brain.arm.learner
start_arm = arm.n_units
cnt = {"arm": 0, "vis": 0}
real_obs = arm.observe

def obs(p):  # the arm's percept becomes a fresh one-hot: a recruit, journaled on its percept row
    if cnt["arm"] < spec.get("arm", 0):
        j = cnt["arm"]
        cnt["arm"] += 1
        for i in range(len(p)):
            p[i] = 1.0 if i == (7 * j + 3) % len(p) else 0.0
    return real_obs(p)

arm.observe = obs
real_vis = b._perceive_real

def vis():  # the vision percept becomes a fresh 16-wide one-hot for the planted ticks
    if cnt["vis"] < spec.get("vis", 0):
        j = cnt["vis"]
        cnt["vis"] += 1
        return [1.0 if i == j else 0.0 for i in range(16)]
    return None

if spec.get("vis"):
    b._perceive_real = vis
if spec.get("tamper_vis"):  # J red: an unjournaled vision prototype, before the planted ones
    from snn_data_lake.growth.growing_learner import GrowingLearner
    b._vis_learner = GrowingLearner(vigilance=0.86, dim=16)
    b._vis_learner.prototypes.append([0.5] * 16)
if spec.get("vig"):  # R2: an unjournaled rule change; its recruits cannot be re-observed
    vig = arm.vigilance
    arm.vigilance = 1.01
    for _ in range(400):
        if arm.n_units >= start_arm + spec["vig"]:
            break
        b.tick()
    arm.vigilance = vig
for _ in range(400):
    if cnt["arm"] >= spec.get("arm", 0) and cnt["vis"] >= spec.get("vis", 0):
        break
    b.tick()
nights = b._nights
real_p, real_g = b._flush_prototypes, b._flush_growth

def protos(*a, **k):
    if b._nights == nights:
        if spec.get("order") == "old":  # a lake the old order left: growth landed, prototypes not
            b.neuro._refit()  # planted: a refit whose output names this session's recruits
            real_g()
        done(dict(snap(b), planted=dict(cnt), start_arm=start_arm))
    return real_p(*a, **k)

b._flush_prototypes = protos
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
        [sys.executable, "-c", _CHILD, str(home), json.dumps(dict(spec, seed=SEED))],
        capture_output=True,
        text=True,
        env=env,
        timeout=900,
    )
    for line in reversed((proc.stdout or "").splitlines()):
        if line.startswith("RESULT "):
            return json.loads(line[len("RESULT ") :])
    raise RuntimeError(f"child produced no RESULT.\nstderr:{proc.stderr[-3000:]}")


@pytest.fixture(scope="module")
def session1(tmp_path_factory):
    home = tmp_path_factory.mktemp("r2pj-s1")
    assert _run(home, {"mode": "s1"})["ok"]
    return home


def _kill_and_restore(session1, tmp_path, spec, **restore):
    killed = shutil.copytree(session1, tmp_path / "killed")
    twin = shutil.copytree(session1, tmp_path / "twin")
    at_kill = _run(killed, dict(spec, mode="s2"))
    at_twin = _run(twin, dict(spec, mode="s2"))  # same schedule: the twin's state
    assert at_kill == at_twin, "same schedule, same state at the kill point"
    restored = _run(shutil.copytree(killed, tmp_path / "restored"), dict(restore, mode="restore"))
    return at_twin, restored


@pytest.mark.parametrize("k", [1, 3])
@pytest.mark.slow
@pytest.mark.pool
def test_r3_a_kill_before_the_flush_rebuilds_the_twins_arm_exactly(session1, tmp_path, k):
    twin, restored = _kill_and_restore(session1, tmp_path, {"arm": k})
    assert twin["planted"]["arm"] == k and twin["arm"]["n"] >= twin["start_arm"] + k
    assert restored["fault"] is None
    assert restored["arm"] == twin["arm"], "rebuilt prototypes, ids or digest differ from the twin"
    arm = restored["rebuild"]["stores"]["arm"]
    assert "refused" not in arm and arm["added"] == twin["arm"]["n"] - twin["start_arm"]


@pytest.mark.slow
@pytest.mark.pool
def test_r3_a_landed_growth_record_naming_a_recruit_is_matched(session1, tmp_path):
    twin, restored = _kill_and_restore(session1, tmp_path, {"arm": 3, "order": "old"})
    assert twin["m_out"] is not None and twin["m_out"] > twin["start_arm"], (
        "setup: the landed growth record must name a recruit the prototype record lacks"
    )
    assert restored["m_out"] == twin["m_out"]
    assert restored["arm"] == twin["arm"]
    assert "refused" not in restored["rebuild"]["stores"]["arm"]


@pytest.mark.slow
@pytest.mark.pool
def test_r1_the_rebuild_writes_nothing_and_moves_only_prototype_fields(session1, tmp_path):
    killed = shutil.copytree(session1, tmp_path / "killed")
    at_kill = _run(killed, {"mode": "s2", "arm": 3})
    with_r = _run(shutil.copytree(killed, tmp_path / "with"), {"mode": "restore"})
    without = _run(
        shutil.copytree(killed, tmp_path / "without"), {"mode": "restore", "no_rebuild": 1}
    )
    for r in (with_r, without):
        assert r["lake_after"] == r["lake_before"], "construction appended to the lake"
    added = with_r["rebuild"]["stores"]["arm"]["added"]
    assert added == at_kill["arm"]["n"] - at_kill["start_arm"] and added >= 3
    moved = {k for k in with_r["fields"] if with_r["fields"][k] != without["fields"].get(k)}
    assert moved <= {"r2_proto_rebuild"}, f"non-prototype state moved: {sorted(moved)}"
    assert with_r["arm"] != without["arm"]


@pytest.mark.slow
@pytest.mark.pool
def test_r2_a_planted_mismatch_is_refused_by_name_and_the_boot_goes_on(session1, tmp_path):
    flushed = _run(shutil.copytree(session1, tmp_path / "s1"), {"mode": "restore"})
    twin, restored = _kill_and_restore(session1, tmp_path, {"vig": 3})
    arm = restored["rebuild"]["stores"]["arm"]
    assert arm["refused"].startswith("id/count mismatch at "), arm
    assert restored["fault"] is None
    assert restored["arm"] == flushed["arm"], "a refused store must stay as flushed"


@pytest.mark.slow
@pytest.mark.pool
def test_j_vision_recruits_are_re_added_after_a_kill(session1, tmp_path):
    twin, restored = _kill_and_restore(session1, tmp_path, {"vis": 3})
    assert twin["vis"]["n"] == 3
    assert restored["vis"] == twin["vis"]
    assert restored["rebuild"]["stores"]["vis"] == {"rows": 3, "added": 3}


@pytest.mark.slow
@pytest.mark.pool
def test_j_an_unjournaled_vision_recruit_is_refused_by_name(session1, tmp_path):
    flushed = _run(shutil.copytree(session1, tmp_path / "s1"), {"mode": "restore"})
    twin, restored = _kill_and_restore(session1, tmp_path, {"vis": 2, "arm": 1, "tamper_vis": 1})
    vis = restored["rebuild"]["stores"]["vis"]
    assert vis["refused"].startswith("id/count mismatch at "), vis
    assert restored["vis"] == flushed["vis"]
    assert restored["arm"] == twin["arm"], "a refused store never stops another's rebuild"


def test_j_write_ahead_a_row_that_does_not_land_refuses_the_recruit():
    from snn_data_lake.engine.brain import make_brain
    from snn_data_lake.substrate import home

    with home.throwaway_home():
        home.require_isolated_home()
        b = make_brain(seed=SEED, persist=True, device="cpu")
        try:
            assert b._r2_fault is None
            b._append_learner_event = lambda kind, slots: None
            b._real_percept, b._audio_percept = [1.0] + [0.0] * 15, None
            b._consume_perception()
            assert b._vis_learner is not None and b._vis_learner.n_units == 0
            assert b._proto_recruit_refused == 1
        finally:
            b.close()


def test_old_build_strict_reader_refuses_a_proto_recruit_row(tmp_path):
    import types

    from snn_data_lake.substrate import home

    src = subprocess.run(
        ["git", "show", f"{OLD_BUILD}:src/snn_data_lake/substrate/learner_events.py"],
        capture_output=True,
        text=True,
        check=True,
    ).stdout
    assert "proto_recruit" not in src
    old = types.ModuleType("old_learner_events")
    exec(compile(src, "old_learner_events.py", "exec"), old.__dict__)
    row = {
        "kind": "proto_recruit",
        "event_id": "1-1",
        "stream": "wake",
        "session": "1",
        "seq": "1",
        "schema": "r2.v1",
        "valid": "1",
        "split": "train",
        "store": "vis",
        "unit": "0",
        "n_protos": "1",
        "x": "AAAAAAAAAAA=",
        "provenance": "self",
        "encoder": "growing_learner.v1 prototype",
    }
    with home.throwaway_home():
        home.require_isolated_home()
        assert home.save_episode(row)
        with pytest.raises(ValueError, match="critical eligible prefix refused"):
            old.scan_learner_events(tuple(old.KIND_SPECS), strict=True)
