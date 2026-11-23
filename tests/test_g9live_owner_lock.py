"""G9LIVE arbitration reds: at most one owner-mode goal-stream writer per lake across processes.

DESIGN-ARBITRATION.r3 section 7. Each test asserts the MECHANISM's behaviour, so it is RED on the
base commit and goes green when the lock lands. Tests (a) and (b) run the REAL
CanonicalGrowthAdapter.read_retention in two children (a proxy on the lent handle only holds the
write until both children have done their lend and absent-check). Tests (c), (d), (e) use a real
persist Brain per process and drive the lent handle directly; (f) is in-process. No sleeps as
synchronisation: processes coordinate through files in tmp_path with bounded polls. Children boot
one after another (a persist Brain boot is a BinLog construction, the torn-tail repair window).
"""

import gc
import json
import os
import subprocess
import sys
import time
from contextlib import contextmanager
from pathlib import Path

import pytest
from test_g9_growth_adapter import _bind, _owner

SEED = 9900
POLL_STEP = 0.05
LOCK_NAME = "G9_OWNER_LOCK_HELD"
REFUSED = "RuntimeError: " + LOCK_NAME

_CHILD = """
import gc, json, os, time
from pathlib import Path

D = Path(os.environ["ARB_DIR"])
N = os.environ["ARB_NAME"]
PEER = os.environ["ARB_PEER"]
out = []


def wait(name, seconds=120.0):
    end = time.monotonic() + seconds
    while not (D / name).exists():
        if time.monotonic() > end:
            raise TimeoutError(name)
        time.sleep(0.05)


def try_write(handle):
    row = {"kind": "sleep_bout", "who": N, "n": len(out)}
    try:
        handle.record_event(row)
    except Exception as exc:
        return type(exc).__name__ + ": " + str(exc)[:80]
    return "ok"


def poll(b):
    end = time.monotonic() + 10.0
    while True:
        r = try_write(b.lend_goal_handle())
        if r == "ok" or "G9_OWNER_LOCK_HELD" not in r or time.monotonic() > end:
            out.append(r)
            return
        time.sleep(0.05)


def race(b):
    from snn_data_lake.growth.growth_loop import CanonicalGrowthAdapter
    from snn_data_lake.instruments.joint_mask_search import Meter
    from snn_data_lake.instruments.taught_problems import PROBLEMS, Turn

    f = b._g9_actors["ii.xor"].factory
    c = f["engine_binding"]
    s = tuple(tuple(tuple(Turn(*t) for t in e) for e in ep) for ep in c["schedule"])
    ad = CanonicalGrowthAdapter.for_brain(
        b, PROBLEMS["ii.xor"], factory=f, teach_schedule=s, projections=c["projections"]
    )
    m = Meter(object())
    m.freeze((True,))
    real = b.lend_goal_handle

    class Proxy:
        def __init__(self, handle):
            self.handle = handle

        def events(self):
            return self.handle.events()

        def record_event(self, row):
            (D / (N + ".ready")).write_text("1")
            wait(PEER + ".ready", 30.0)
            return self.handle.record_event(row)

    b.lend_goal_handle = lambda: Proxy(real())
    try:
        ad.read_retention("ii.twin", meter=m)
        out.append("ok")
    except Exception as exc:
        out.append(type(exc).__name__ + ": " + str(exc)[:80])
        end = time.monotonic() + 10.0
        n = 0
        while n == 0 and time.monotonic() < end:
            n = sum(r.get("kind") == "retention_final" for r in real().events())
            if n == 0:
                time.sleep(0.05)
        out.append(n)


from snn_data_lake.engine.brain import make_brain

b = make_brain(seed=9900, persist=True)
try:
    (D / (N + ".path")).write_text(b._g9_store._bin.path)
    (D / (N + ".booted")).write_text("1")
    for step in os.environ["ARB_STEPS"].split(","):
        name, _, arg = step.partition(":")
        if name == "lend":
            b.lend_goal_handle()
        elif name == "write":
            out.append(try_write(b.lend_goal_handle()))
        elif name == "poll":
            poll(b)
        elif name == "signal":
            (D / arg).write_text("1")
        elif name == "wait":
            wait(arg)
        elif name == "race":
            race(b)
finally:
    (D / (N + ".result")).write_text(json.dumps(out))
    b.close()
    del b
    gc.collect()
"""


def _budget(cap=240.0):
    ns = os.environ.get("SNDL_R2_CHILD_DEADLINE_NS")
    if ns is None:
        return cap
    left = (int(ns) - time.time_ns()) / 1e9
    assert left > 0
    return min(left, cap)


def _wait_for(path, proc=None, seconds=None):
    end = time.monotonic() + (_budget() if seconds is None else seconds)
    while not path.exists():
        assert time.monotonic() < end, f"timed out waiting for {path.name}"
        if proc is not None and proc.poll() is not None and not path.exists():
            raise AssertionError(proc.log.read_text(errors="replace")[-600:])
        time.sleep(POLL_STEP)


@contextmanager
def _procs():
    procs = []
    try:
        yield procs
    finally:
        for proc in procs:
            if proc.poll() is None:
                proc.kill()
            proc.wait()


def _spawn(steps, private, d, name, peer=""):
    env = os.environ.copy()
    env.update(
        NORD_HOME=str(private),
        NORD_PERSIST="1",
        ARB_DIR=str(d),
        ARB_NAME=name,
        ARB_PEER=peer,
        ARB_STEPS=steps,
    )
    log = d / f"{name}.log"
    with open(log, "wb") as fh:
        proc = subprocess.Popen(
            [sys.executable, "-B", "-X", "gil=0", "-X", "utf8", "-c", _CHILD],
            env=env,
            stdin=subprocess.DEVNULL,
            stdout=fh,
            stderr=subprocess.STDOUT,
        )
    proc.log = log
    return proc


def _finish(proc):
    proc.wait(timeout=_budget())
    assert proc.returncode == 0, proc.log.read_text(errors="replace")[-600:]


def _result(d, name):
    return json.loads((d / f"{name}.result").read_text())


def _run_child(steps, private, d, name):
    with _procs() as procs:
        procs.append(_spawn(steps, private, d, name))
        _finish(procs[0])
    return _result(d, name)


def _raw_lock(path):
    """The stand-in foreign holder: the OS byte lock on a fresh handle, or None when it is held."""
    fh = open(path, "a+")
    try:
        fh.seek(0)
        if os.name == "nt":
            import msvcrt

            msvcrt.locking(fh.fileno(), msvcrt.LK_NBLCK, 1)
        else:
            import fcntl

            fcntl.flock(fh.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        fh.close()
        return None
    return fh


def _raw_unlock(fh):
    fh.seek(0)
    if os.name == "nt":
        import msvcrt

        msvcrt.locking(fh.fileno(), msvcrt.LK_UNLCK, 1)
    else:
        import fcntl

        fcntl.flock(fh.fileno(), fcntl.LOCK_UN)
    fh.close()


def _race(d):
    """Two children race the real final read on one parent-prepared lake: (results, rows)."""
    from snn_data_lake.growth.growth_loop import BudgetValues, Ledger
    from snn_data_lake.substrate import home

    with _owner() as (brain, private):
        _bind(brain, "ii.twin")
        _bind(brain)
        brain.close()
        brain._r2_draft_closed = True
        with _procs() as procs:
            procs.append(_spawn("race", private, d, "a", peer="b"))
            _wait_for(d / "a.booted", procs[0])
            procs.append(_spawn("race", private, d, "b", peer="a"))
            for proc in procs:
                _finish(proc)
        rows = Ledger(home.knowledge_path(), BudgetValues(52, None)).events()
    final = [r for r in rows if r.get("kind") == "retention_final" and r["problem_id"] == "ii.twin"]
    return {name: _result(d, name) for name in ("a", "b")}, final


@pytest.mark.pool  # D-176: spawns brain child pythons (>= 1.5 GB each); never beside xdist
def test_two_processes_cannot_both_spend_the_final_read(tmp_path):
    results, final = _race(tmp_path)
    refused = [n for n, out in results.items() if out[0].startswith(REFUSED)]
    assert len(final) == 1, (len(final), results)
    assert len(refused) == 1, results


@pytest.mark.pool  # D-176: spawns brain child pythons (>= 1.5 GB each); never beside xdist
def test_the_losing_process_is_refused_by_name(tmp_path):
    results, _ = _race(tmp_path)
    refused = [n for n, out in results.items() if out[0].startswith(REFUSED)]
    assert len(refused) == 1, results
    loser = results[refused[0]]
    winner = results["a" if refused[0] == "b" else "b"]
    # a plain RuntimeError, never a LedgerError (that would read as the CONSUMED refusal)
    assert not winner[0].startswith("LedgerError") and LOCK_NAME not in winner[0], winner
    # the loser still reads: its handle shows the winner's row once the winner wrote it
    assert loser[1] == 1, loser


@pytest.mark.pool  # D-176: spawns brain child pythons (>= 1.5 GB each); never beside xdist
def test_the_lock_is_released_on_close(tmp_path):
    with _owner() as (brain, private):
        brain.lend_goal_handle()
        held = _run_child("write", private, tmp_path, "c1")
        assert held[0].startswith(REFUSED), held
        brain.close()
        freed = _run_child("poll", private, tmp_path, "c2")
        assert freed == ["ok"], freed


@pytest.mark.pool  # D-176: spawns brain child pythons (>= 1.5 GB each); never beside xdist
def test_the_lock_is_released_when_the_holder_is_killed(tmp_path):
    from snn_data_lake.substrate import home

    with home.throwaway_home() as private, _procs() as procs:
        holder = _spawn("lend,signal:held,wait:never", private, tmp_path, "h")
        procs.append(holder)
        _wait_for(tmp_path / "held", holder)
        sibling = _run_child("write", private, tmp_path, "d1")
        assert sibling[0].startswith(REFUSED), sibling
        holder.kill()
        holder.wait(timeout=30)
        freed = _run_child("poll", private, tmp_path, "d2")
        assert freed == ["ok"], freed
        lock_file = Path((tmp_path / "h.path").read_text() + ".owner.lock")
        assert lock_file.exists()


@pytest.mark.pool  # D-176: spawns a brain child python (>= 1.5 GB); never beside xdist
def test_the_same_losing_brain_acquires_after_the_holder_closes(tmp_path):
    with _owner() as (brain, private), _procs() as procs:
        brain.lend_goal_handle()
        child = _spawn("write,signal:refused,wait:closed,poll", private, tmp_path, "e")
        procs.append(child)
        _wait_for(tmp_path / "refused", child)
        brain.close()
        (tmp_path / "closed").write_text("1")
        _finish(child)
    first, second = _result(tmp_path, "e")
    assert first.startswith(REFUSED), first
    assert second == "ok", second


def test_a_loser_brain_stays_refused_when_a_sibling_brain_acquires():
    from snn_data_lake.engine.brain import make_brain

    with _owner() as (b1, _):
        path = b1._g9_store._bin.path + ".owner.lock"
        raw = _raw_lock(path)
        assert raw is not None
        b2 = None
        try:
            h1 = b1.lend_goal_handle()
            with pytest.raises(RuntimeError, match=LOCK_NAME):
                h1.record_event({"kind": "sleep_bout", "who": "b1", "n": 0})
            _raw_unlock(raw)
            raw = None
            end = time.monotonic() + 10.0
            while True:
                probe = _raw_lock(path)
                if probe is not None:
                    _raw_unlock(probe)
                    break
                assert time.monotonic() < end, "the foreign lock never released"
                time.sleep(POLL_STEP)
            b2 = make_brain(seed=SEED, persist=True)
            b2.lend_goal_handle().record_event({"kind": "sleep_bout", "who": "b2", "n": 1})
            with pytest.raises(RuntimeError, match=LOCK_NAME):
                h1.record_event({"kind": "sleep_bout", "who": "b1", "n": 2})
        finally:
            if raw is not None:
                _raw_unlock(raw)
            if b2 is not None:
                b2.close()
            gc.collect()
