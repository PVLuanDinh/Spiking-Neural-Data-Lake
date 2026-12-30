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
  (old) an older build's strict reader refuses a lake holding a proto_recruit row (git show);
  (c') a crashed tail's transitions are admitted only on a lineage proof: this boot's own exact
       rebuild, or the accepted arm record's `r2_adopted` entries, voided by any R refusal or
       drop-back (hole/drop-back, carried across flushes, crash before the first flush, older
       build round trip).
Recruitment is PLANTED through the real wake path (one-hot percepts), never seed-dependent.
Every brain here boots the real perception tier on the untrained encoders of
tests/synthetic_perception.py, so its vision and audio learners already hold real units.
Dev seed 15000 (R2's block)."""

import json
import os
import shutil
import subprocess
import sys

import pytest

from tests.synthetic_perception import synthetic_assets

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

def grower(b):
    n = b.neuro
    m = getattr(n, "_model", None)
    w = hashlib.sha256(m.W.detach().cpu().numpy().tobytes()).hexdigest() if m is not None else None
    return {"buf_y": [int(y) for y in n._buf_y], "n_buf": len(n._buf_x),
            "cats": sorted(int(c) for c in n._categories), "units": int(n._n_units), "W": w,
            "stale": int(dict(n.transition_refusals).get("stale_proto", 0))}

def snap(b):
    if spec.get("sleep"):  # B: one more sleep refit on each side before the comparison
        b.neuro._refit()
    m = getattr(b.neuro, "_model", None) if b.neuro is not None else None
    return {"arm": learner(b.brain.arm.learner), "vis": learner(b._vis_learner),
            "aud": learner(b._aud_learner),
            "m_out": int(m.m) if m is not None else None, "fault": getattr(b, "_r2_fault", None),
            **({"grower": grower(b)} if spec.get("sleep") else {})}

def done(out):
    print("RESULT " + json.dumps(out), flush=True)
    os._exit(0)

def kinds():
    from collections import Counter
    return Counter(str(e.get("kind")) for e in home.load_episodes(all_kinds=True))

def boot_line(b):
    r = b._r2_proto_rebuild or {}
    tr = [[int(e["session"]), int(e["seq"])] for e in home.load_episodes(all_kinds=True)
          if e.get("kind") == "percept" and e.get("session") == spec.get("tail_session")]
    s2 = len(tr)
    rec = (home.load_state(brain_mod.PROTOTYPES_STATE, default=None) or {}).get("arm") or {}
    n = b.neuro
    hyd = None if n is None else {"buf_y": [int(y) for y in n._buf_y],
                                  "refusals": dict(n.transition_refusals)}
    return {"rebuild": r, "stale_line": r.get("stale_proto"), "adopted": r.get("adopted"),
            "s2_rows": s2, "tail_range": [tr[0], tr[-1]] if tr else None,
            "rec_adopted": rec.get("r2_adopted"), "hyd": hyd}


MUT = spec.get("mutant")
if MUT == "no_rebuild":  # R3 / J re-add mutant: the rebuild never runs
    brain_mod.Brain._r2_rebuild_prototypes = lambda self, events: None
if MUT == "rebuild_writes":  # R1 mutant: the rebuild appends an episode
    _real_rb = brain_mod.Brain._r2_rebuild_prototypes
    def _rb(self, events):
        _real_rb(self, events)
        home.save_episode({"kind": "note", "text": "mutant"})
    brain_mod.Brain._r2_rebuild_prototypes = _rb
if MUT == "no_own":  # (c') mutant: this boot's own exact rebuild is no proof
    _real_ad0 = brain_mod.Brain._r2_adoptions
    def _ad0(self, events):
        own, self._r2_adopted_own = self._r2_adopted_own, None
        try:
            return _real_ad0(self, events)
        finally:
            self._r2_adopted_own = own
    brain_mod.Brain._r2_adoptions = _ad0
if MUT == "trust_rows":  # (c') mutant: every journaled session is taken as proven, no lineage
    def _ad1(self, events):
        n = int(self.brain.arm.learner.n_units)
        return {int(e["session"]): n for e in events if e.get("kind") == "percept"}, []
    brain_mod.Brain._r2_adoptions = _ad1
if MUT == "zero_stale":  # boot line mutant: the running total is never counted
    import inspect, textwrap
    src = textwrap.dedent(inspect.getsource(brain_mod.Brain._attach_percept_transitions))
    assert src.count("f\"stale_proto: {stale + vocab} crashed") == 1
    src = src.replace("f\"stale_proto: {stale + vocab} crashed", "f\"stale_proto: {0} crashed")
    ns = {}
    exec(compile(src, brain_mod.__file__, "exec"), brain_mod.__dict__, ns)
    brain_mod.Brain._attach_percept_transitions = ns["_attach_percept_transitions"]
if MUT == "strict_scope":  # A+B scope mutant: a vision/audio refusal voids the arm's proofs too
    import inspect, textwrap
    src = textwrap.dedent(inspect.getsource(brain_mod.Brain._r2_rebuild_prototypes))
    old = 'self._r2_adopted_drop |= store == "arm"'
    assert src.count(old) == 2
    ns = {}
    exec(compile(src.replace(old, "self._r2_adopted_drop = True"), brain_mod.__file__, "exec"),
         brain_mod.__dict__, ns)
    brain_mod.Brain._r2_rebuild_prototypes = ns["_r2_rebuild_prototypes"]
if MUT == "wide_own":  # D write-side mutant: the own entry starts before the rebuilt rows
    import inspect, textwrap
    src = textwrap.dedent(inspect.getsource(brain_mod.Brain._r2_rebuild_prototypes))
    old = '"from": [int(after[0]["session"]), int(after[0]["seq"])]'
    assert src.count(old) == 1
    ns = {}
    exec(compile(src.replace(old, '"from": [0, 0]'), brain_mod.__file__, "exec"),
         brain_mod.__dict__, ns)
    brain_mod.Brain._r2_rebuild_prototypes = ns["_r2_rebuild_prototypes"]
if MUT == "no_bounds":  # D mutant: a record entry is never bounded
    import inspect, textwrap
    src = textwrap.dedent(inspect.getsource(brain_mod.Brain._r2_adoptions))
    old = "ok = len(lo) == len(hi) == 2 and lo <= hi and cur is not None and hi <= cur"
    assert src.count(old) == 1
    ns = {}
    exec(compile(src.replace(old, "ok = True"), brain_mod.__file__, "exec"), brain_mod.__dict__, ns)
    brain_mod.Brain._r2_adoptions = ns["_r2_adoptions"]
if MUT in ("no_drop", "no_carry"):  # (c') mutants: refusals never void / flush never carries
    import inspect, textwrap
    fn, old = {"no_drop": ("_r2_rebuild_prototypes", "self._r2_adopted_drop = True"),
               "no_carry": ("_flush_prototypes", "arm = dict(arm, r2_adopted=adopted)")}[MUT]
    src = textwrap.dedent(inspect.getsource(getattr(brain_mod.Brain, fn)))
    assert src.count(old) >= 1, old
    src = src.replace(old, "pass")
    ns = {}
    exec(compile(src, brain_mod.__file__, "exec"), brain_mod.__dict__, ns)
    setattr(brain_mod.Brain, fn, ns[fn])
if MUT == "no_stale_line":  # rows-kept mutant: the boot line never names the exclusion
    import inspect, textwrap
    src = textwrap.dedent(inspect.getsource(brain_mod.Brain._attach_percept_transitions))
    assert src.count('_r2_proto_rebuild["stale_proto"]') == 1
    src = src.replace('_r2_proto_rebuild["stale_proto"]', '_r2_proto_rebuild["x"]')
    ns = {}
    exec(compile(src, brain_mod.__file__, "exec"), brain_mod.__dict__, ns)
    brain_mod.Brain._attach_percept_transitions = ns["_attach_percept_transitions"]
if MUT == "no_id_check":  # R2 / J-unjournaled mutant: rebuilt ids are never checked
    import inspect, textwrap
    src = textwrap.dedent(inspect.getsource(brain_mod.Brain._r2_rebuild_prototypes))
    for old in ('unit != int(r["category"]) or copy.n_units != int(r["n_protos"])',
                'int(r["unit"]) != copy.n_units or int(r["n_protos"]) != copy.n_units + 1'):
        assert src.count(old) == 1, old
        src = src.replace(old, "False")
    ns = {}
    exec(compile(src, brain_mod.__file__, "exec"), brain_mod.__dict__, ns)
    brain_mod.Brain._r2_rebuild_prototypes = ns["_r2_rebuild_prototypes"]

if spec["mode"] == "plant_entries":  # D red: malformed / too-wide entries planted in the record
    rec = home.load_state(brain_mod.PROTOTYPES_STATE, default=None)
    rec["arm"] = dict(rec["arm"], r2_adopted=rec["arm"]["r2_adopted"] + spec["entries"])
    if rec.get("q"):
        rec["q"] = dict(rec["q"], arm=brain_mod._record_id(rec["arm"]))
    assert home.save_state(brain_mod.PROTOTYPES_STATE, rec)
    done({"ok": True})
if spec["mode"] == "restore":
    if spec.get("no_rebuild"):
        brain_mod.Brain._r2_rebuild_prototypes = lambda self, events: None
    before, k0 = lake_sha(), kinds()
    walks, real_walk = [], home.strict_episode_replay
    home.strict_episode_replay = lambda *a, **k: walks.append(1) or real_walk(*a, **k)
    b = brain_mod.make_brain(seed=spec["seed"], persist=True, device="cpu")
    home.strict_episode_replay = real_walk
    appended = dict(kinds() - k0)
    st = b.state()
    fields = {k: hashlib.sha256(json.dumps(v, sort_keys=True, default=str).encode()).hexdigest()
              for k, v in st.items()}
    done(dict(snap(b), lake_before=before, lake_after=lake_sha(), fields=fields,
              appended=appended, walks=len(walks), note=b._prototypes_restore_note, **boot_line(b)))

b = brain_mod.make_brain(seed=spec["seed"], persist=True, device="cpu")
if spec["mode"] == "close_now":  # construct (rebuild, adopt), flush at once, no new percept
    b.close()
    done(dict(snap(b), **boot_line(b)))
if spec["mode"] == "old_session":  # an older build: one planted arm recruit, one night, close
    arm = b.brain.arm.learner
    real_obs, cnt = arm.observe, [0]
    def obs(p):
        if cnt[0] < 1:
            cnt[0] += 1
            for i in range(len(p)):
                p[i] = 1.0 if i == 5 else 0.0
        return real_obs(p)
    arm.observe = obs
    nights = b._nights
    while b._nights == nights:
        b.tick()
    b.close()
    rec = (home.load_state("growing_learners.json", default=None) or {}).get("arm") or {}
    done({"ok": True, "keys": sorted(rec)})
if spec["mode"] == "s1":
    nights = b._nights
    while b._nights == nights:
        b.tick()
    b.close()
    done({"ok": True})

# session 2: plant recruits through the real wake path, then run to the night's flush
arm = b.brain.arm.learner
start_arm = arm.n_units
start_vis = b._vis_learner.n_units
cnt = {"arm": 0, "vis": 0}
real_obs = arm.observe

def obs(p):  # the arm's percept becomes a fresh one-hot: a recruit, journaled on its percept row
    if cnt["arm"] < spec.get("arm", 0):
        j = cnt["arm"]
        cnt["arm"] += 1
        for i in range(len(p)):
            p[i] = 1.0 if i == (7 * j + 3 + spec.get("shift", 0)) % len(p) else 0.0
    return real_obs(p)

arm.observe = obs
real_vis = b._perceive_real

def vis():  # the vision percept becomes a fresh one-hot for the planted ticks, none after
    if cnt["vis"] < spec.get("vis", 0):
        j = cnt["vis"]
        cnt["vis"] += 1
        return [1.0 if i == j else 0.0 for i in range(spec.get("vis_width", b._vis_learner.dim))]
    return None

if spec.get("vis"):
    b._perceive_real = vis
if spec.get("tamper_vis"):  # J red: an unjournaled vision prototype, before the planted ones
    b._vis_learner.prototypes.append([0.5] * b._vis_learner.dim)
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
if spec.get("nokill"):  # run through the night's flush and close cleanly
    while b._nights == nights:
        b.tick()
    b.close()
    done(dict(snap(b), planted=dict(cnt), start_arm=start_arm, start_vis=start_vis, **boot_line(b)))
real_p, real_g = b._flush_prototypes, b._flush_growth

def protos(*a, **k):
    if b._nights == nights:
        if spec.get("order") == "old":  # a lake the old order left: growth landed, prototypes not
            b.neuro._refit()  # planted: a refit whose output names this session's recruits
            real_g()
        done(dict(snap(b), planted=dict(cnt), start_arm=start_arm, start_vis=start_vis,
                  session=b._session,
                  **boot_line(b)))
    return real_p(*a, **k)

b._flush_prototypes = protos
for _ in range(4 * b.day_period):
    b.tick()
raise RuntimeError("no night flush reached")
"""


_EVERY_BOOT_MUTANTS = {
    "no_drop",
    "no_carry",
    "no_own",
    "trust_rows",
    "zero_stale",
    "strict_scope",
    "no_bounds",
    "no_id_check",
    "wide_own",
}  # reach admits


def _run(home, spec, threads=None, src=None):
    mut = os.environ.get("R2PJ_MUTANT")  # mutant runs (record logs)
    if mut and (spec["mode"] == "restore" or mut in _EVERY_BOOT_MUTANTS):
        spec = dict(spec, mutant=mut)
    env = dict(os.environ, NORD_HOME=str(home), PYTHONUTF8="1")
    if threads:  # torch reads these at import: the kill, the twin and the restore all run at it
        env.update(OMP_NUM_THREADS=str(threads), MKL_NUM_THREADS=str(threads))
    env["PYTHONPATH"] = os.pathsep.join(
        p for p in (src or os.path.join(os.getcwd(), "src"), env.get("PYTHONPATH", "")) if p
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


@pytest.fixture(scope="module", autouse=True)
def real_tier(tmp_path_factory):
    with pytest.MonkeyPatch.context() as mp:
        for var, path in synthetic_assets(tmp_path_factory.mktemp("r2pj-ckpt")).items():
            mp.setenv(var, path)
        yield


@pytest.fixture(scope="module")
def session1(tmp_path_factory):
    home = tmp_path_factory.mktemp("r2pj-s1")
    assert _run(home, {"mode": "s1"})["ok"]
    return home


def _kill_and_restore(session1, tmp_path, spec, threads=None, **restore):
    killed = shutil.copytree(session1, tmp_path / "killed")
    twin = shutil.copytree(session1, tmp_path / "twin")
    at_kill = _run(killed, dict(spec, mode="s2"), threads)
    at_twin = _run(twin, dict(spec, mode="s2", sleep=restore.get("sleep")), threads)  # the twin
    if not restore.get("sleep"):
        same = {k: v for k, v in at_kill.items() if k != "rebuild"}  # rebuild carries a timing
        assert same == {k: v for k, v in at_twin.items() if k != "rebuild"}, "same state at kill"
    restored = _run(
        shutil.copytree(killed, tmp_path / "restored"), dict(restore, mode="restore"), threads
    )
    return at_twin, restored


@pytest.mark.parametrize("k,threads", [(1, None), (3, 1), (3, 4)])
@pytest.mark.slow
@pytest.mark.pool
def test_r3_a_kill_before_the_flush_rebuilds_the_twins_arm_exactly(session1, tmp_path, k, threads):
    """A's condition 3: byte-equal at torch threads 1 and n (each run against its own twin)."""
    twin, restored = _kill_and_restore(session1, tmp_path, {"arm": k}, threads)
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
def test_one_more_sleep_after_the_rebuild_matches_the_twin_that_ran_it(session1, tmp_path):
    """A (2) + B: kill before the flush, restore through R, one more sleep refit; the restored brain
    must equal the unkilled twin that ran the same refit (prototypes, ids, grower, output width)."""
    twin, restored = _kill_and_restore(session1, tmp_path, {"arm": 3}, sleep=1)
    assert restored["arm"] == twin["arm"]
    assert restored["m_out"] == twin["m_out"]
    assert restored["grower"] == twin["grower"], "a crash forks the grower after the rebuild"


@pytest.mark.slow
@pytest.mark.pool
def test_r1_the_rebuild_writes_nothing_and_moves_only_prototypes_and_tail(session1, tmp_path):
    """R1 under (c'): construction appends nothing to the lake (the adoption proof rides the arm
    record at the next flush); only the prototypes, the boot line and the adopted tail move."""
    killed = shutil.copytree(session1, tmp_path / "killed")
    at_kill = _run(killed, {"mode": "s2", "arm": 3})
    with_r = _run(
        shutil.copytree(killed, tmp_path / "with"),
        {"mode": "restore", "tail_session": at_kill["session"]},
    )
    without = _run(
        shutil.copytree(killed, tmp_path / "without"), {"mode": "restore", "no_rebuild": 1}
    )
    assert without["lake_after"] == without["lake_before"] and without["appended"] == {}
    assert with_r["appended"] == {} and with_r["lake_after"] == with_r["lake_before"]
    added = with_r["rebuild"]["stores"]["arm"]["added"]
    assert added == at_kill["arm"]["n"] - at_kill["start_arm"] and added >= 3
    assert int(at_kill["session"]) in with_r["adopted"]
    assert with_r["walks"] == 3, "the rebuild and the adoptions ride the strict pass (2026-12-22)"
    moved = {k for k in with_r["fields"] if with_r["fields"][k] != without["fields"].get(k)}
    # the count of vision and audio units is what the rebuild restores (real recruits, no plant)
    for store in ("vis", "aud"):
        assert with_r[store]["n"] == at_kill[store]["n"], store
    assert moved <= {"r2_proto_rebuild", "neurogenesis", "real_perception_units"}, (
        f"other state moved: {sorted(moved)}"
    )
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
    assert twin["start_vis"] > 0 and twin["vis"]["n"] == twin["start_vis"] + 3
    assert restored["vis"] == twin["vis"]
    assert restored["rebuild"]["stores"]["vis"] == {"rows": 3, "added": 3}


@pytest.mark.slow
@pytest.mark.pool
def test_j_recruits_of_a_widened_percept_are_re_added_after_a_kill(session1, tmp_path):
    """A wider percept grows the live vision learner in place (`_consume_perception`), so its
    recruits are wider than the flushed record: the rebuild grows its copy the same way."""
    twin, restored = _kill_and_restore(session1, tmp_path, {"vis": 3, "vis_width": 128})
    assert twin["vis"]["n"] == twin["start_vis"] + 3, "setup: grown in place, nothing dropped"
    assert {len(p) for p in twin["vis"]["protos"]} == {128}
    assert restored["vis"] == twin["vis"]
    assert restored["rebuild"]["stores"]["vis"] == {"rows": 3, "added": 3}


@pytest.mark.slow
@pytest.mark.pool
def test_j_recruits_of_a_narrowed_percept_are_refused_by_name(session1, tmp_path):
    """A narrower percept makes the live brain drop the store and start again. The rebuild never
    drops flushed units on a journal row: it refuses by name and the store stays as flushed."""
    flushed = _run(shutil.copytree(session1, tmp_path / "s1"), {"mode": "restore"})
    twin, restored = _kill_and_restore(session1, tmp_path, {"vis": 2, "vis_width": 16})
    assert twin["vis"]["n"] == 2, "setup: the live learner was dropped and re-grown"
    refused = restored["rebuild"]["stores"]["vis"]["refused"]
    assert refused.startswith("width 16 != 64 at "), refused
    assert restored["vis"] == flushed["vis"]


@pytest.mark.slow
@pytest.mark.pool
def test_j_an_unjournaled_vision_recruit_is_refused_by_name(session1, tmp_path):
    flushed = _run(shutil.copytree(session1, tmp_path / "s1"), {"mode": "restore"})
    twin, restored = _kill_and_restore(session1, tmp_path, {"vis": 2, "arm": 1, "tamper_vis": 1})
    vis = restored["rebuild"]["stores"]["vis"]
    assert vis["refused"].startswith("id/count mismatch at "), vis
    assert restored["vis"] == flushed["vis"]
    assert restored["arm"] == twin["arm"], "a refused store never stops another's rebuild"


@pytest.mark.slow
@pytest.mark.pool
def test_c_drop_back_voids_the_carried_proof_and_reused_ids_admit_nothing(session1, tmp_path):
    """(c') A's hole red + B's drop-back red. Crash 1; the next boot adopts its tail and flushes
    r2_adopted. Crash 2 after an unjournaled rule change; the next boot's R refuses that tail, the
    arm drops back to the record, its recruits reuse the ids and flush: that record carries no
    r2_adopted, that boot admits nothing on a carried proof, a later boot neither; the tail whose
    ids were reused is excluded and counted on the boot line (the first tail's ids were flushed, so
    the next session's boot witness proves it under the P3 rule as before, never a reused id)."""
    h = shutil.copytree(session1, tmp_path / "h")
    k2 = _run(h, {"mode": "s2", "arm": 3})
    tail = k2["session"]
    b3 = _run(h, {"mode": "close_now", "tail_session": tail})
    assert int(tail) in b3["adopted"] and b3["rec_adopted"], "setup: tail adopted and flushed"
    # D 15:36Z write side: the own entry spans exactly the rebuilt rows, from the first row after
    # the record's cursor (session 1 closed on a flush, so its cursor is its last row) to the last
    own = b3["rec_adopted"][-1]
    assert [own["from"], own["to"]] == b3["tail_range"], (own, b3["tail_range"])
    assert own["n_protos"] == b3["arm"]["n"], own
    b4 = _run(h, {"mode": "s2", "vig": 3, "tail_session": tail})
    assert int(tail) in b4["adopted"], "setup: the loaded proof admits the tail before crash 2"
    b5 = _run(h, {"mode": "s2", "arm": 3, "shift": 1, "nokill": 1, "tail_session": tail})
    assert b5["rebuild"]["stores"]["arm"]["refused"].startswith("id/count mismatch"), b5["rebuild"]
    assert b5["arm"]["n"] >= b5["start_arm"] + 3, "setup: the new recruits must reuse the ids"
    assert b5["adopted"] == [], "a boot whose R refused admitted a tail on the carried proof"
    assert not b5["rec_adopted"], f"a drop-back flush carried r2_adopted: {b5['rec_adopted']}"
    b6 = _run(h, {"mode": "restore", "tail_session": tail})
    assert b6["adopted"] == [], "a crashed tail was admitted against reused ids"
    assert b6["stale_line"].startswith("stale_proto: "), b6["stale_line"]
    # A 14:38Z: after the drop the excluded tail shows in the boot line's running total
    n4, n5, n6 = (int(x["stale_line"].split()[1]) for x in (b4, b5, b6))
    assert n5 > n4 and n6 >= n5, (b4["stale_line"], b5["stale_line"], b6["stale_line"])


@pytest.mark.slow
@pytest.mark.pool
def test_c_a_crash_before_the_first_flush_re_proves_the_tail(session1, tmp_path):
    """(c'): the adopting boot dies before any flush, so no r2_adopted landed; the next boot
    rebuilds the same tail from the old cursor and proves it again on its own rebuild."""
    h = shutil.copytree(session1, tmp_path / "h")
    k2 = _run(h, {"mode": "s2", "arm": 3})
    tail = k2["session"]
    b3 = _run(h, {"mode": "s2", "arm": 1, "tail_session": tail})  # killed at its first flush
    assert int(tail) in b3["adopted"] and not b3["rec_adopted"]
    b4 = _run(h, {"mode": "restore", "tail_session": tail})
    assert "refused" not in b4["rebuild"]["stores"]["arm"], b4["rebuild"]
    assert int(tail) in b4["adopted"] and "rows kept" in b4["stale_line"], b4["stale_line"]


def _excluded(boot):
    return int(boot["stale_line"].split()[1])


@pytest.mark.slow
@pytest.mark.pool
def test_c_arm_exact_and_vision_refused_admit_the_same_set_on_two_boots(session1, tmp_path):
    """A+B 15:00Z (per-store drop) and C/D M1: the arm rebuilds exactly while vision refuses.
    The arm's tail is admitted on both boots (own rebuild, then the carried entry), the hydrated
    buffer and excluded total are equal, and vision's refused tail is named on the boot line."""
    h = shutil.copytree(session1, tmp_path / "h")
    k2 = _run(h, {"mode": "s2", "vis": 2, "arm": 1, "tamper_vis": 1})
    tail = k2["session"]
    b3 = _run(h, {"mode": "close_now", "tail_session": tail})
    vis = b3["rebuild"]["stores"]["vis"]
    assert vis["refused"].startswith("id/count mismatch") and vis["rows"] > 0, vis
    assert "refused" not in b3["rebuild"]["stores"]["arm"] and b3["arm"]["n"] > k2["start_arm"]
    b4 = _run(h, {"mode": "restore", "tail_session": tail})
    assert int(tail) in b3["adopted"] and int(tail) in b4["adopted"] and b3["rec_adopted"]
    assert b3["hyd"]["buf_y"] == b4["hyd"]["buf_y"], (b3["hyd"], b4["hyd"])
    assert _excluded(b3) == _excluded(b4), (b3["stale_line"], b4["stale_line"])


@pytest.mark.slow
@pytest.mark.pool
def test_c_arm_refused_and_vision_exact_exclude_the_arm_tail_on_two_boots(session1, tmp_path):
    """A 15:00Z mirror case: the arm refuses (unjournaled rule change) while vision re-adds its
    recruits exactly (J). The arm's tail is excluded and counted on both boots, buffers equal."""
    h = shutil.copytree(session1, tmp_path / "h")
    k2 = _run(h, {"mode": "s2", "vig": 3, "vis": 2})
    tail = k2["session"]
    b3 = _run(h, {"mode": "close_now", "tail_session": tail})
    assert b3["rebuild"]["stores"]["arm"]["refused"].startswith("id/count mismatch")
    assert b3["rebuild"]["stores"]["vis"] == {"rows": 2, "added": 2}, b3["rebuild"]["stores"]
    assert b3["vis"] == k2["vis"], "vision re-added exactly under J"
    b4 = _run(h, {"mode": "restore", "tail_session": tail})
    assert b3["adopted"] == b4["adopted"] == [] and not b3["rec_adopted"]
    assert b3["hyd"]["buf_y"] == b4["hyd"]["buf_y"], (b3["hyd"], b4["hyd"])
    assert _excluded(b3) == _excluded(b4) > 0, (b3["stale_line"], b4["stale_line"])


@pytest.mark.slow
@pytest.mark.pool
def test_c_vision_drop_back_and_reused_vision_ids_leave_the_arm_unaffected(session1, tmp_path):
    """B 15:00Z per-store hole red: vision refuses its tail, the next session's new vision
    recruits reuse those ids and flush; the old vision tail is never re-added later, and the
    arm's tail stays admitted on both boots."""
    h = shutil.copytree(session1, tmp_path / "h")
    k2 = _run(h, {"mode": "s2", "vis": 2, "arm": 3, "tamper_vis": 1})
    tail = k2["session"]
    b3 = _run(h, {"mode": "s2", "vis": 2, "nokill": 1, "tail_session": tail})
    assert b3["rebuild"]["stores"]["vis"]["refused"].startswith("id/count mismatch")
    assert b3["vis"]["n"] == b3["start_vis"] + 2 and b3["start_vis"] == k2["start_vis"], (
        "setup: new vision recruits take the refused tail's ids"
    )
    b4 = _run(h, {"mode": "restore", "tail_session": tail})
    assert b4["vis"] == b3["vis"], "the refused vision tail came back"
    assert "vis" not in b4["rebuild"]["stores"], b4["rebuild"]["stores"]
    assert int(tail) in b3["adopted"] and int(tail) in b4["adopted"], "arm tail lost"
    assert b4["rec_adopted"], "a vision refusal voided the arm's carried proof"


def test_arm_vision_and_audio_prototype_ids_are_separate_namespaces():
    """A+B 15:00Z condition (static): the grower's categories (the only ids an admission reads)
    come from the arm learner alone; vision and audio learners are their own instances whose ids
    are journaled as proto_recruit rows, never as percept rows."""
    import inspect

    from snn_data_lake.engine import autonomous_loop, brain
    from snn_data_lake.growth import neurogenesis_engine

    b = inspect.getsource(brain)
    # main merge (CI-IN D-442 / CI0): two call sites (live, and with an origin), both on `cat`,
    # which is the arm learner's unit unless a class target is set
    assert b.count(".grower.observe(") == 2
    assert b.count('self.grower.observe(res["percept"], cat') == 2
    assert 'cat = int(res["unit"]) if target is None else target' in b
    loop = inspect.getsource(autonomous_loop)
    assert "unit, _grew = self.learner.observe(pat)" in loop and loop.count('"unit": unit,') == 1
    sink = inspect.getsource(brain.Brain._record_percept)
    assert '"percept"' in sink and "_vis_learner" not in sink and "_aud_learner" not in sink
    rec = inspect.getsource(brain.Brain._journal_recruit)
    assert '"proto_recruit"' in rec and '"percept"' not in rec
    hyd = inspect.getsource(neurogenesis_engine.hydrate_transitions)
    assert 'event.get("kind") != "percept"' in hyd and "proto_recruit" not in hyd


@pytest.mark.slow
@pytest.mark.pool
def test_c_a_malformed_or_too_wide_record_entry_is_refused_by_name(session1, tmp_path):
    """D 2026-12-07: an entry proves a tail only if from <= to, to is at or before the record's arm
    cursor (the record took those rows) and 0 < n_protos <= the record's count; else named."""
    h = shutil.copytree(session1, tmp_path / "h")
    k2 = _run(h, {"mode": "s2", "arm": 3})
    tail = k2["session"]
    b3 = _run(h, {"mode": "close_now", "tail_session": tail})
    good = b3["rec_adopted"][0]
    bad = [
        dict(good, **{"from": good["to"], "to": good["from"]}),  # from > to
        dict(good, to=[int(tail) + 7, 1]),  # past the record's cursor
        dict(good, **{"from": ["a"]}),  # C L2: not an int, named rather than raising
    ]
    assert _run(h, {"mode": "plant_entries", "entries": bad})["ok"]
    b4 = _run(h, {"mode": "restore", "tail_session": tail})
    assert int(tail) in b4["adopted"], "the good entry still proves its tail"
    assert "adopt proof failed" in b4["stale_line"], b4["stale_line"]
    assert b4["stale_line"].count("record entry") == 3, b4["stale_line"]
    assert b4["hyd"]["buf_y"], "a bad entry must not refuse hydration of every percept"


def _old_build_src(dest, rev=OLD_BUILD):
    """The older build's tree by `git archive` (src + tools, which its boot reads), with THIS
    build's compiled `_native` copied in (it is not tracked). Reviewer C 2026-12-21: the round trip
    used to skip wherever a hand-made checkout was absent, i.e. on the PC battery."""
    import glob
    import io
    import tarfile

    from snn_data_lake.substrate import home

    tar = subprocess.run(["git", "archive", rev, "src", "tools"], capture_output=True, check=True)
    tarfile.open(fileobj=io.BytesIO(tar.stdout)).extractall(dest, filter="data")
    here = os.path.dirname(home.__file__)
    for so in glob.glob(os.path.join(here, "..", "_native*")):
        shutil.copy(so, os.path.join(dest, "src", "snn_data_lake"))
    return os.path.join(dest, "src")


@pytest.mark.slow
@pytest.mark.pool
def test_c_an_older_build_round_trip_drops_the_proof_and_the_tail_is_excluded(session1, tmp_path):
    """(c') A: an older build loads the record, recruits, flushes without r2_adopted (and without
    r2_cursor); the next newer boot finds no proof, admits nothing and names the exclusion."""
    h = shutil.copytree(session1, tmp_path / "h")
    k2 = _run(h, {"mode": "s2", "arm": 3})
    tail = k2["session"]
    b3 = _run(h, {"mode": "close_now", "tail_session": tail})
    assert int(tail) in b3["adopted"] and b3["rec_adopted"]
    old_src = os.environ.get("R2PJ_OLD_SRC") or _old_build_src(tmp_path / "old")
    old = _run(h, {"mode": "old_session"}, src=old_src)
    assert old["ok"] and "r2_adopted" not in old["keys"] and "r2_cursor" not in old["keys"], old
    b5 = _run(h, {"mode": "restore", "tail_session": tail})
    assert b5["adopted"] == [] and not b5["rec_adopted"], b5["adopted"]
    assert b5["stale_line"].startswith("stale_proto: "), b5["stale_line"]


@pytest.mark.slow
@pytest.mark.pool
def test_c_crashed_tail_rows_are_kept_across_two_more_boots(session1, tmp_path):
    """A (1)-(2): rows are never deleted or compacted; the boot line names the running total."""
    h = shutil.copytree(session1, tmp_path / "h")
    k2 = _run(h, {"mode": "s2", "arm": 3})
    tail = k2["session"]
    b3 = _run(h, {"mode": "s2", "nokill": 1, "tail_session": tail})
    b4 = _run(h, {"mode": "s2", "nokill": 1, "tail_session": tail})
    b5 = _run(h, {"mode": "restore", "tail_session": tail})
    assert b3["s2_rows"] == b4["s2_rows"] == b5["s2_rows"] > 0
    assert b5["stale_line"].startswith("stale_proto: "), b5["stale_line"]
    # (c'): the lineage proof b3's flush wrote is carried by b4's flush and admits the tail at b5
    assert b3["rec_adopted"] and b4["rec_adopted"] == b3["rec_adopted"], b4["rec_adopted"]
    assert int(tail) in b5["adopted"] and "rows kept" in b5["stale_line"], b5["stale_line"]


def _tail_events(rng):
    """A lake-ordered mix of both journal kinds and others, over a few sessions."""
    out = []
    for s in range(1, 6):
        for q in range(1, rng.randrange(1, 9)):
            kind = rng.choice(["percept", "percept", "proto_recruit", "teach"])
            row = {"kind": kind, "session": str(s), "seq": str(q), "event_id": f"{s}-{q}"}
            if kind == "proto_recruit":
                row["store"] = rng.choice(["vis", "aud"])
            out.append(row)
    return out


def test_the_ridden_tail_equals_the_walks_it_replaced():
    """2026-12-22: `_ProtoTail` against the four list reads it replaced (kept here as the oracle),
    over cursors at, between, before and past the rows, and lineage ranges inside one session."""
    import random

    from snn_data_lake.engine.brain import _ProtoTail

    rng = random.Random(7)
    pick = lambda: [rng.randrange(1, 7), rng.randrange(0, 9)]  # noqa: E731
    for _ in range(400):
        events = _tail_events(rng)
        cursors = {}
        for store in ("arm", "vis", "aud"):
            cur = rng.choice(["start", "absent", "refused", None, pick(), pick(), "missing"])
            if cur != "missing":
                cursors[store] = cur + [1] if isinstance(cur, list) and store == "arm" else cur
        entries = [dict(zip(("from", "to"), sorted([pick(), pick()]), strict=True)) for _ in "ab"]
        entries.append({"from": "x"})  # malformed: skipped here, named by _r2_adoptions
        tail = _ProtoTail(cursors, entries)
        for e in events:
            tail.step(e)
        assert tail.error is None
        for store in ("arm", "vis", "aud"):
            rows = [
                e
                for e in events
                if (e["kind"] == "percept" if store == "arm" else e.get("store") == store)
            ]
            cur = cursors.get(store, "start")
            after = [
                r
                for r in rows
                if cur in ("start", None)
                or (isinstance(cur, list) and [int(r["session"]), int(r["seq"])] > cur[:2])
            ]
            assert tail.last[store] == (rows[-1] if rows else None)
            assert tail.rows[store] == after
        for e in entries[:2]:
            lo, hi = tuple(e["from"]), tuple(e["to"])
            want = {
                int(r["session"])
                for r in events
                if r["kind"] == "percept" and lo <= (int(r["session"]), int(r["seq"])) <= hi
            }
            assert tail.spans[lo, hi] == want


def test_the_tail_is_read_again_only_when_another_record_was_adopted():
    """The rows ride the strict pass against the record as saved. A kept record adopted instead has
    another cursor: one walk of its own, with that cursor. A failed reading is walked again too and
    raises there, never inside the strict pass."""
    import random
    from types import SimpleNamespace

    from snn_data_lake.engine.brain import Brain, _ProtoTail

    events, walks = _tail_events(random.Random(3)), []

    class Lake:
        def __iter__(self):
            walks.append(1)
            return iter(events)

    def boot(saved, used):
        tail = _ProtoTail(saved, [])
        for e in events:
            tail.step(e)
        b = SimpleNamespace(_r2_cursor_rec=used, _r2_adopted_rec=[], _r2_tail=tail)
        walks.clear()
        first = Brain._r2_proto_tail(b, Lake())
        assert Brain._r2_proto_tail(b, Lake()) is first
        return first, len(walks)

    assert boot({"arm": [3, 1, 1]}, {"arm": [3, 1, 1]})[1] == 0
    assert boot({"arm": [3, 1, 1]}, {"arm": "refused"})[1] == 0  # its last row is enough
    kept, n = boot({"arm": [3, 1, 1]}, {"arm": [2, 1, 1]})
    want = _ProtoTail({"arm": [2, 1, 1]}, [])
    for e in events:
        want.step(e)
    assert n == 1 and kept.rows == want.rows and kept.rows["arm"]
    with pytest.raises(TypeError):
        boot({"arm": ["x", 1]}, {"arm": ["x", 1]})


def test_j_write_ahead_a_row_that_does_not_land_refuses_the_recruit():
    from snn_data_lake.engine.brain import make_brain
    from snn_data_lake.substrate import home

    with home.throwaway_home():
        home.require_isolated_home()
        b = make_brain(seed=SEED, persist=True, device="cpu")
        try:
            assert b._r2_fault is None
            b._append_learner_event = lambda kind, slots: None
            if os.environ.get("R2PJ_MUTANT") == "skip_write_ahead":
                b._journal_recruit = lambda *a: True
            b._real_percept, b._audio_percept = [1.0] + [0.0] * 15, None
            b._consume_perception()
            assert b._vis_learner is not None and b._vis_learner.n_units == 0
            assert b._proto_recruit_refused == 1
        finally:
            b.close()


def test_old_build_strict_reader_refuses_the_new_kind(tmp_path, kind="proto_recruit"):
    """The older build runs WHOLE (its own src tree, `git archive`, in a child process) over a lake
    this build wrote: exec'ing only its learner_events against this build's home stopped working
    once main's bounded boot dropped `load_episodes(strict=)` (main merge, 2026-12-21). Disclosed:
    the child runs the old Python tree with THIS build's compiled `_native` (it is not tracked).
    Mutant R2PJ_MUTANT=new_reader runs the child on HEAD's tree, skipping the old-build
    precondition, and must fail at the missing REFUSED (the new reader accepts the kind)."""
    from snn_data_lake.substrate import home

    mutant = os.environ.get("R2PJ_MUTANT") == "new_reader"
    rev = "HEAD" if mutant else OLD_BUILD
    src = subprocess.run(
        ["git", "show", f"{rev}:src/snn_data_lake/substrate/learner_events.py"],
        capture_output=True,
        text=True,
        check=True,
    ).stdout
    assert mutant or kind not in src
    _old_build_src(tmp_path / "old", rev)
    row = {
        "kind": kind,
        "event_id": "1-1",
        "stream": "wake",
        "session": "1",
        "seq": "1",
        "schema": "r2.v1",
        "valid": "1",
        "split": "train",
        "provenance": "self",
        "encoder": "growing_learner.v1 prototype",
    }
    row.update(store="vis", unit="0", n_protos="1", x="AAAAAAAAAAA=")
    with home.throwaway_home():
        home.require_isolated_home()
        assert home.save_episode(row)
        old_src = str((tmp_path / "old" / "src").resolve())
        code = (
            "import os\n"
            "from snn_data_lake.substrate import learner_events as le\n"
            f"assert os.path.realpath(le.__file__).startswith({old_src!r}), le.__file__\n"
            "try:\n"
            "    le.scan_learner_events(tuple(le.KIND_SPECS), strict=True)\n"
            "except ValueError as exc:\n"
            "    print('REFUSED', exc)\n"
        )
        env = dict(os.environ, PYTHONPATH=str(tmp_path / "old" / "src"), SNDL_LIVE_HOME_GUARD="1")
        out = subprocess.run(
            [sys.executable, "-c", code], capture_output=True, text=True, env=env, timeout=300
        )
    assert out.returncode == 0, out.stderr[-2000:]
    assert "REFUSED" in out.stdout and "critical eligible prefix refused" in out.stdout, out.stdout
