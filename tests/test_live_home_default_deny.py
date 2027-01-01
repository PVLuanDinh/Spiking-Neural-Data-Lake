"""The live home is default-deny; a persist=False brain writes nothing to its home (2026-12-11).

Row: specs/022-unified-brain-arc/evidence/live-home-default-deny-DESIGN-1211.md. Hand-run probes
with NORD_HOME unset wrote an estop.latch and coalition records into the live lake. Every
default-deny red runs in a SUBPROCESS with pytest's own tripwire stripped and the user-profile dir
pointed at a decoy, so `_default_live_home()` there is the decoy and the real live home is never
reachable.
"""

import os
import pathlib
import subprocess
import sys
import zlib

import pytest

from snn_data_lake.substrate import home as H

_SRC = str(pathlib.Path(__file__).resolve().parents[1] / "src")
_OPT_IN = H.LIVE_HOME_OK
#: Exempt from the persist-off census, by name: the E-STOP latch is a brainstem writer
#: (so101_arm._persist_latch). A and B ruled 12-11 (option a) to keep it: suppressing it would let a
#: NORD_PERSIST=0 daemon restart un-stopped, and default-deny keeps it off the live home.
_CENSUS_EXEMPT = {"estop.latch"}


def _decoy_env(tmp_path, **extra):
    user = tmp_path / "user"
    user.mkdir(exist_ok=True)
    env = {
        k: v
        for k, v in os.environ.items()
        if k
        not in ("NORD_HOME", "PYTEST_CURRENT_TEST", "SNDL_LIVE_HOME_GUARD", _OPT_IN, "NORD_PERSIST")
    }
    env.update(USERPROFILE=str(user), HOME=str(user), PYTHONPATH=_SRC, PYTHONUTF8="1")
    env.update(extra)
    return env, user / ".snn_data_lake"


def _run(code, env, timeout=600):
    return subprocess.run(
        [sys.executable, "-c", code], env=env, capture_output=True, text=True, timeout=timeout
    )


def test_r1_a_bare_make_brain_refuses_the_live_home(tmp_path):
    env, decoy = _decoy_env(tmp_path)
    r = _run("from snn_data_lake.engine.brain import make_brain; make_brain(seed=0)", env)
    assert r.returncode != 0
    assert "LiveHomeRefused" in r.stderr and _OPT_IN in r.stderr, r.stderr[-2000:]
    assert not decoy.exists(), "the refused live home was created"


def test_r2_the_daemon_without_its_opt_in_refuses_and_never_falls_back(tmp_path):
    env, decoy = _decoy_env(tmp_path)
    before = set(tmp_path.rglob("*"))
    r = _run("from snn_data_lake.engine import learn_daemon; learn_daemon.main()", env)
    assert r.returncode != 0
    assert "LiveHomeRefused" in r.stderr and _OPT_IN in r.stderr, r.stderr[-2000:]
    assert not decoy.exists()
    assert set(tmp_path.rglob("*")) == before, "something was created: a fallback home?"


def test_r3_the_opt_in_reaches_the_live_home(tmp_path):
    env, decoy = _decoy_env(tmp_path, **{_OPT_IN: "1"})
    r = _run("from snn_data_lake.substrate.home import home; print(home())", env)
    assert r.returncode == 0, r.stderr[-2000:]
    assert os.path.normcase(r.stdout.strip()) == os.path.normcase(str(decoy))


def test_r4_an_armed_guard_beats_the_opt_in(monkeypatch):
    monkeypatch.delenv("NORD_HOME", raising=False)
    monkeypatch.setenv(_OPT_IN, "1")
    with pytest.raises(H.LiveHomeRefused):
        H.home()


def test_r5_only_the_two_live_launchers_opt_in():
    root = pathlib.Path(_SRC).parent
    files = subprocess.run(
        ["git", "ls-files"], cwd=root, capture_output=True, text=True, check=True
    ).stdout.split()
    setters = set()
    for f in files:
        if f.startswith(("tests/", "docs/", "specs/")) or not f.endswith(
            (".py", ".bat", ".ps1", ".cmd", ".sh")
        ):
            continue
        if not (root / f).is_file():
            continue
        text = (root / f).read_text(encoding="utf-8", errors="replace")
        if f"{_OPT_IN}=1" in text or f'["{_OPT_IN}"] = "1"' in text:
            setters.add(f)
    assert setters == {"learn_daemon.bat", "integrations/packaging/snn_ui_main.py"}, setters


def test_the_live_launchers_set_no_nord_home():
    """Reviewer B, 12-11: the live lake is the OS profile's default, which the profile check
    covers. A launcher that ever points NORD_HOME elsewhere moves the live lake out of that
    check's sight -- this reds first, so the declared-live marker row is built before it lands."""
    root = pathlib.Path(_SRC).parent
    for f in ("learn_daemon.bat", "snn-learn-daemon.vbs", "integrations/packaging/snn_ui_main.py"):
        text = (root / f).read_text(encoding="utf-8", errors="replace")
        assert "NORD_HOME" not in text, f


def _census(d):
    return {
        str(p.relative_to(d)): zlib.crc32(p.read_bytes())
        for p in sorted(d.rglob("*"))
        if p.is_file()
    }


def _changed(before, after):
    return sorted(k for k in set(before) | set(after) if before.get(k) != after.get(k))


@pytest.mark.timing
def test_r6_r8_a_persist_false_brain_leaves_its_whole_home_unchanged(tmp_path, monkeypatch):
    """The measured leak (1,905 bytes of coalition records + the latch), NORD_PERSIST UNSET so the
    brain's own persist=False is what stops it (A's add 1), plus the census over everything a short
    session reaches: ticks across a sleep, a chat turn, the stop, and the cockpit's chat and arm
    pumps.
    Whole home, every file, crc32 (A's add 2): a non-BinLog writer is caught too."""
    from snn_data_lake.engine.brain import make_brain
    from snn_data_lake.infra.cockpit import Acts, Turns

    monkeypatch.delenv("NORD_PERSIST", raising=False)
    homedir = pathlib.Path(os.environ["NORD_HOME"])
    # The lake EXISTS first, as it does on every real home: with no lake the scope hands out the
    # empty stand-in and BinLog's own funnel is never exercised (the first R9 mutant run, 12-11,
    # removed the funnel and this red stayed green -- the lake was never there to write to).
    H._log().append(H._T_COALITION + b"seed-record-before-the-session")
    before = _census(homedir)
    b = make_brain(seed=0, persist=False, day_period=4)
    for _ in range(10):
        b.tick()
    b.respond("hello there", human=True)
    turns, acts = Turns(), Acts()
    turns.submit("what do you see")
    turns.pump(b)
    acts.submit("HOME")
    acts.pump(b)
    b.respond("stop", human=True)
    b.tick()
    after = _census(homedir)
    changed = [k for k in _changed(before, after) if k not in _CENSUS_EXEMPT]
    assert changed == [], f"a persist=False session wrote into its home: {changed}"


def test_a_worker_thread_inherits_the_scope_it_was_started_in(tmp_path):
    """A+B r1 build check 1: writes_off is a ContextVar, never a process flag. A thread started
    inside a persist-off scope inherits it (CPython 3.14t: sys.flags.thread_inherit_context), and a
    thread started outside does not. On an interpreter that does not inherit, this goes red."""
    import threading

    from snn_data_lake.substrate.binlog import BinLog

    log, out = BinLog(str(tmp_path / "l.bin")), []

    def w(p):
        out.append(log.append(p))

    with H.writes_off(True):
        t = threading.Thread(target=w, args=(b"x-in-scope",))
        t.start()
        t.join()
    t = threading.Thread(target=w, args=(b"x-out-of-scope",))
    t.start()
    t.join()
    assert out == [False, True], out
    assert log.count() == 1 and log.skipped_writes == 1


def test_a_missing_lake_is_created_as_today_outside_the_scope(tmp_path, monkeypatch):
    """A+B r1 build check 3: the empty stand-in is ONLY a persist-off thing. Outside the scope,
    `_log()` on a fresh home creates `brain_lake.bin` exactly as before this row."""
    monkeypatch.setenv("NORD_HOME", str(tmp_path / "fresh"))
    lake = tmp_path / "fresh" / "brain_lake.bin"
    with H.writes_off(True):
        assert type(H._log()).__name__ == "_AbsentLog" and not lake.exists()
    assert type(H._log()).__name__ == "BinLog" and lake.exists()


@pytest.mark.timing
def test_two_brains_in_one_process_keep_their_own_setting(monkeypatch):
    """A+B r1 build check 1: a persist=True and a persist=False brain used in alternation. The
    persist=False brain's calls never grow the lake; the persist=True brain's do; and neither call
    leaves the funnel set for the other (checked between calls)."""
    from snn_data_lake.engine.brain import make_brain
    from snn_data_lake.substrate.binlog import WRITES_OFF

    monkeypatch.delenv("NORD_PERSIST", raising=False)
    lake = pathlib.Path(os.environ["NORD_HOME"]) / "brain_lake.bin"

    def size():
        return lake.stat().st_size if lake.exists() else 0

    on = make_brain(seed=0, persist=True)
    off = make_brain(seed=1, persist=False)
    grew_on = 0
    for k in range(6):
        s = size()
        off.tick()
        off.respond(f"tell me about item {k}", human=True)
        assert size() == s, f"the persist=False brain wrote {size() - s} bytes (call {k})"
        assert WRITES_OFF.get() is False
        s = size()
        on.tick()
        on.respond(f"remember item {k}", human=True)
        grew_on += size() > s
        assert WRITES_OFF.get() is False
    assert grew_on > 0, "the persist=True brain wrote nothing: its writes were swallowed"


#: Every place in src that runs code OUTSIDE a Brain method call (threads, pools, atexit,
#: finalizers; no `__del__` exists), with why it cannot leak a persist=False brain's writes into
#: its home (A+B r1 build check 2). A new site turns this red until it is given a disposition.
_OFF_CALL_SITES = {
    # dated 2026-12-28 (landing batch 23, PR 280): a living brain's practice on a thread of its own
    ("snn_data_lake/engine/brain.py", "Brain._practice_start", "Thread"): (
        "started inside the brain's own tick, inherits its scope, works on that brain only; no "
        "practice starts where nothing counts its writes (PRACTICE_LIVE_COUNT)"
    ),
    ("snn_data_lake/engine/learn_daemon.py", "_aside", "ThreadPoolExecutor"): (
        "daemon only (persist=True): corrections, while the main thread looks for a stop"
    ),
    ("snn_data_lake/engine/learn_daemon.py", "main", "register"): "daemon only (persist=True)",
    ("snn_data_lake/engine/live_brain.py", "LiveBrain._reasoning_reply", "register"): (
        "closes LakeChat's LakeMemory(path=None): a temp .spkl, never the home"
    ),
    ("snn_data_lake/engine/signal_ring.py", "main", "Thread"): "self-check",
    ("snn_data_lake/faculties/connectome_router.py", "ConnectomeRouter._lif_update", "Thread"): (
        "compute; started inside the calling Brain method, inherits its scope"
    ),
    (
        "snn_data_lake/faculties/global_workspace.py",
        "GlobalWorkspace._simulate_parallel",
        "Thread",
    ): "compute; started inside the calling Brain method, inherits its scope",
    ("snn_data_lake/faculties/global_workspace.py", "main._slot_trial", "Thread"): "self-check",
    ("snn_data_lake/gates/smoke_check.py", "main", "Thread"): (
        "smoke check's pytest output reader: reads a pipe, runs no Brain"
    ),
    ("snn_data_lake/growth/brian2_backend.py", "conjunct_p", "ThreadPoolExecutor"): "compute",
    ("snn_data_lake/growth/h01_ingest.py", "ingest", "ThreadPoolExecutor"): (
        "offline ingest driver, not a Brain"
    ),
    # neuron_zoo's two pools (_PopulationGate.next_candidate, main) are gone on the G3 landing
    # (9afeab677 retired the zoo Population machinery); dropped at the compose onto main 2026-12-14
    ("snn_data_lake/infra/brain_telemetry.py", "Recorder._start_compaction", "Thread"): (
        "telemetry files of a Recorder; only the daemon (persist=True) and instruments build one"
    ),
    ("snn_data_lake/infra/cockpit.py", "serve", "Thread"): "daemon only (persist=True)",
    ("snn_data_lake/infra/region_wiring.py", "_pool", "ThreadPoolExecutor"): (
        "SHARED pool, so its workers keep the context they were created in: compute only, never "
        "writes; a writer submitted here would bypass the scope"
    ),
    ("snn_data_lake/infra/region_wiring.py", "parallel_overhead_s.once", "Thread"): "calibration",
    # dated 2026-12-21 (reviewer C1, PR 102): the G3 (m) served sitting's scorer feed
    ("snn_data_lake/instruments/engine_generation.py", "ServedFeed.__init__", "Thread"): (
        "examinee scorer worker: runs the scorer's take, charges the in-memory budget B and "
        "relays turns to main over queues; never touches the brain (main reads and teaches, on "
        "an exam copy), so no persist=False brain's write can leave through it"
    ),
    # dated 2026-12-24 (landing batch 8, PR 174)
    ("snn_data_lake/instruments/grow_on_failure.py", "sweep", "ThreadPoolExecutor"): (
        "campaign driver: a thread waits for a child process per seed and writes its row file; "
        "it runs no Brain, and each child runs its own in a throwaway home"
    ),
    ("snn_data_lake/instruments/h01_partb_tangential.py", "_fan", "ThreadPoolExecutor"): "compute",
    # dated 2026-12-28 (landing batch 20, PR 243): night practice in pieces
    ("snn_data_lake/instruments/shared_home.py", "Pieces.__call__", "Thread"): (
        "started inside the brain's own tick, inherits its scope, works on that brain only; "
        "throwaway homes only (night_practice's pose refuses the live one)"
    ),
    ("snn_data_lake/instruments/g11_scale_run.py", "spawn", "Thread"): (
        "drains a worker subprocess's stdout; the worker runs under its own scratch NORD_HOME with "
        "SNDL_LIVE_HOME_GUARD=1 (combined landing 2026-12-21)"
    ),
    ("snn_data_lake/instruments/memory_diagnostic.py", "main", "ThreadPoolExecutor"): "self-check",
    ("snn_data_lake/instruments/pool_selection.py", "run_jobs", "ThreadPoolExecutor"): (
        "campaign driver: each worker's brains scope their own calls"
    ),
    ("snn_data_lake/instruments/replay_hydration.py", "run_campaign", "ThreadPoolExecutor"): (
        "campaign driver: each worker's brains scope their own calls"
    ),
    ("snn_data_lake/plasticity/r_stdp.py", "_FanOut.__init__", "Thread"): (
        "persistent compute fan-out; runs numeric jobs, never writes"
    ),
    ("snn_data_lake/plasticity/r_stdp.py", "main._bounded", "Thread"): "self-check",
    ("snn_data_lake/readout/interaction_learning.py", "g0_campaign", "ThreadPoolExecutor"): (
        "campaign driver: each worker's brains scope their own calls"
    ),
    ("snn_data_lake/readout/interaction_learning.py", "g0b_campaign", "ThreadPoolExecutor"): (
        "campaign driver: each worker's brains scope their own calls"
    ),
    ("snn_data_lake/readout/interaction_learning.py", "g0c_campaign", "ThreadPoolExecutor"): (
        "campaign driver: each worker's brains scope their own calls"
    ),
    # the landing's phase-b kernel moved tick()'s pools into _tick_phases (compose 2026-12-14)
    ("snn_data_lake/reservoir/kernel_tick.py", "KernelTick._tick_phases", "ThreadPoolExecutor"): (
        "compute; pool created per call inside the calling Brain method"
    ),
    # G11 fast restart (2026-12-21): the table check's edge digests, hashed per slice on threads
    ("snn_data_lake/reservoir/recurrent_pool.py", "_add_edges", "ThreadPoolExecutor"): (
        "compute; hashes bytes it is handed, never reads or writes the home"
    ),
    ("snn_data_lake/substrate/binlog.py", "main", "Thread"): "self-check",
    ("snn_data_lake/substrate/home.py", "main", "Thread"): "self-check",
    ("snn_data_lake/substrate/proximity_index.py", "ProximityIndex._build_disk", "finalize"): (
        "removes its own temp store dir, never the home"
    ),
}


def test_every_off_call_site_has_a_disposition():
    import ast

    found = set()

    def walk(node, scope, rel):
        for c in ast.iter_child_nodes(node):
            defs = (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)
            inner = [*scope, c.name] if isinstance(c, defs) else scope
            if isinstance(c, ast.FunctionDef) and c.name == "__del__":
                found.add((rel, ".".join(inner), "__del__"))
            if isinstance(c, ast.Call):
                f = c.func
                nm = f.attr if isinstance(f, ast.Attribute) else getattr(f, "id", "")
                base = (
                    f.value.id
                    if isinstance(f, ast.Attribute) and isinstance(f.value, ast.Name)
                    else ""
                )
                if nm in ("Thread", "ThreadPoolExecutor") or (nm, base) in (
                    ("register", "atexit"),
                    ("finalize", "weakref"),
                ):
                    found.add((rel, ".".join(scope), nm))
            walk(c, inner, rel)

    src = pathlib.Path(_SRC)
    for p in (src / "snn_data_lake").rglob("*.py"):
        walk(ast.parse(p.read_text(encoding="utf-8")), [], p.relative_to(src).as_posix())
    assert found == set(_OFF_CALL_SITES), sorted(found ^ set(_OFF_CALL_SITES))


def test_a_persist_false_brain_refuses_an_interpreter_that_does_not_inherit(tmp_path):
    """A's add 2: the scope reaches worker threads only through thread_inherit_context. With it
    off, a persist=False brain refuses to construct instead of letting its threads write."""
    env = dict(os.environ, PYTHONPATH=_SRC, PYTHONUTF8="1", NORD_HOME=str(tmp_path / "h"))
    env.pop("PYTEST_CURRENT_TEST", None)
    r = subprocess.run(
        [
            sys.executable,
            "-X",
            "thread_inherit_context=0",
            "-c",
            "from snn_data_lake.engine.brain import make_brain; make_brain(seed=0, persist=False)",
        ],
        env=env,
        capture_output=True,
        text=True,
        timeout=600,
    )
    assert r.returncode != 0 and "thread_inherit_context" in r.stderr, r.stderr[-2000:]


#: The two SHARED pools whose workers keep the context they were created in (see _OFF_CALL_SITES).
_SHARED_POOL_MODULES = (
    "snn_data_lake/infra/region_wiring.py",
    "snn_data_lake/plasticity/r_stdp.py",
)
_WRITER_NAMES = {"home", "_log", "KnowledgeLog", "BinLog", "knowledge_path", "state_path", "open"}


def test_the_shared_pools_cannot_reach_a_home_writer():
    """A+B add 1 (12-11): "compute-only" for the two shared pools stays true by test. Neither module
    names a home writer or opens a file, and region_wiring's pool runs registered faculties only
    through charge_all, whose callers are the persist=True daemon and its own self-check, over a
    registry that is empty in production."""
    import ast

    from snn_data_lake.infra import region_wiring

    src = pathlib.Path(_SRC)
    for rel in _SHARED_POOL_MODULES:
        tree = ast.parse((src / rel).read_text(encoding="utf-8"))
        hits = set()
        for n in ast.walk(tree):
            if isinstance(n, (ast.Import, ast.ImportFrom)):
                mods = [getattr(n, "module", None) or ""] + [a.name for a in n.names]
                hits |= {m for m in mods if "substrate.home" in m or "substrate.binlog" in m}
            elif isinstance(n, ast.Name) and n.id in _WRITER_NAMES:
                hits.add(n.id)
            elif isinstance(n, ast.Attribute) and n.attr in _WRITER_NAMES - {"open"}:
                hits.add(n.attr)
        assert not hits, f"{rel} reaches a home writer: {sorted(hits)}"

    callers = set()

    def walk(node, scope, rel):
        for c in ast.iter_child_nodes(node):
            defs = (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)
            inner = [*scope, c.name] if isinstance(c, defs) else scope
            if isinstance(c, ast.Call):
                f = c.func
                if (
                    f.attr if isinstance(f, ast.Attribute) else getattr(f, "id", "")
                ) == "charge_all":
                    callers.add((rel, ".".join(scope)))
            walk(c, inner, rel)

    for p in (src / "snn_data_lake").rglob("*.py"):
        walk(ast.parse(p.read_text(encoding="utf-8")), [], p.relative_to(src).as_posix())
    assert callers == {
        ("snn_data_lake/engine/learn_daemon.py", "main"),
        ("snn_data_lake/infra/region_wiring.py", "main"),
    }, callers
    assert region_wiring._WIRED == [], (
        "a faculty registered into the shared pool: re-argue the scope"
    )


def test_a_decoy_profile_env_cannot_unlock_the_real_profile_lake(tmp_path):
    """Reviewer B, 12-11: `_default_live_home()` reads expanduser, which a decoy HOME/USERPROFILE
    moves. With the decoy set and NORD_HOME at the OS profile's lake, home() must still refuse.
    The OS profile is PLANTED in the child (os_profile_dir patched before any call), so this red
    never resolves the real lake even if the check regressed."""
    planted = tmp_path / "real_profile"
    (planted / ".snn_data_lake").mkdir(parents=True)
    env, _decoy = _decoy_env(tmp_path, NORD_HOME=str(planted / ".snn_data_lake"))
    code = (
        "import snn_data_lake.substrate.home as h\n"
        f"h.os_profile_dir = lambda: {str(planted)!r}\n"
        "h.home()\n"
    )
    r = _run(code, env)
    assert r.returncode != 0 and "LiveHomeRefused" in r.stderr, r.stderr[-2000:]


def test_the_os_profile_resolver_ignores_the_profile_env(tmp_path):
    env, decoy = _decoy_env(tmp_path)
    r = _run("import snn_data_lake.substrate.home as h; print(h.os_profile_dir())", env)
    assert r.returncode == 0, r.stderr[-2000:]
    got = os.path.normcase(r.stdout.strip())
    assert got and got != os.path.normcase(str(decoy.parent)), got


def test_an_unreadable_os_profile_refuses(monkeypatch, tmp_path):
    def boom():
        raise OSError("no profile")

    monkeypatch.setattr(H, "os_profile_dir", boom)
    with pytest.raises(H.LiveHomeRefused, match="fail-closed"):
        H.assert_not_live_home(str(tmp_path))
