"""Owed line 3 recorder (WG-LINE3-PREDATA-DRAFT-1206.md s2, s7): copy the live lake, boot a second
copy with outward connections and child processes refused at the Python layer, and record the exact
64-wide vectors `_drive_reservoir` hands to `reservoir.percept` on 22,400 wake percepts. Runs on
Luan's machine only. The recorded array is private (percepts derived from chat): it is never
uploaded; only the printed facts and hashes leave the machine.

  python -I wg_line3_record.py <LIVE_HOME> <WORK_DIR> --src <worktree>/src [--cap-min 180]

Amendment 1 (s8): the live daemon's code (9986ca48) predates D14 and has no reservoir, and the lake
holds no reservoir record. So the brain that records is origin/main f37dd1bf (FALLBACK_COMMIT), from
a clean worktree with its own built _native, put first on the import path by --src; it refuses
any other commit or a tree with tracked changes. With no record in the lake, red 4 checks the boot
pool is the factory pool at the daemon's seed (LIVE_SEED 0, learn_daemon.py at both commits).

WORK_DIR must not exist, must not lie inside LIVE_HOME, and no parent of it may hold a .git. It
receives:
  copy/       the verified copy (byte-identical to the live lake at a quiet stamp); never booted
  boot/       a second copy that the recording brain boots and writes into
  percepts.npy, record.json   the recording and its facts (record.json holds no percept values)

The wall-clock cap (C+D, 17:02Z) defaults to 180 minutes (Luan's yes, 17:08Z: up to about 3 h).
The first 1,000 ticks are timed; if the projection passes the cap the run stops before going on.
At the cap the run stops cleanly and is marked short, which the pool read refuses.

An audit hook (C+D), installed after the copy and the imports and before the brain boots, stops
the process at once, exit 3, on: any write, rename, remove, mkdir,
truncate, chmod or utime under LIVE_HOME; any write outside WORK_DIR (the system temp folder is
allowed and counted, except the daemon lock and the corpus caches); any non-loopback name lookup;
any socket connect or send, loopback included; any non-loopback bind; any child process.
"""

import sys

sys.dont_write_bytecode = True  # no .pyc lands in the checkout (a write outside WORK_DIR)

import copy  # noqa: E402
import hashlib  # noqa: E402
import ipaddress  # noqa: E402
import json  # noqa: E402
import os  # noqa: E402
import platform  # noqa: E402
import shutil  # noqa: E402
import subprocess  # noqa: E402
import tempfile  # noqa: E402
import time  # noqa: E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402

PERCEPTS, TICK_CAP, EXACT, TRIES, PROBE = 22_400, 4 * 22_400, 100, 5, 1000
FALLBACK_COMMIT = "f37dd1bf2081191170876d7bf447956bb0616224"  # origin/main, has D14 (70f7c2cd)
LIVE_SEED = 0  # learn_daemon.py: make_brain(seed=0), at 9986ca48 and at f37dd1bf
LOOPBACK_NAMES = ("localhost", "localhost.localdomain")  # D r3: names match exactly
GUARDED = ("sndl_learn_daemon.default.lock", "sndl_corpus.txt", "sndl_cmudict.dict")


def _red(ok, what):
    if not ok:
        raise SystemExit(f"RED (stop): {what}")


def _bytes_view(snap):  # (size, digest) per file: a copy keeps bytes, not every mtime
    return {k: (None if v is None else v[1:]) for k, v in snap.items()}


def provenance():
    """C1: which code ran. Taken before the audit hook, which refuses child processes."""
    import snn_data_lake
    from snn_data_lake import _native

    pkg = Path(snn_data_lake.__file__).resolve().parent
    nat = Path(_native.__file__).resolve()  # C+D: pin the native build actually imported

    def git(*a):
        r = subprocess.run(["git", "-C", str(pkg), *a], capture_output=True, text=True)
        return r.stdout.strip() if r.returncode == 0 else None

    status = git("status", "--porcelain")  # D: untracked non-ignored files count as dirty
    caches = {}  # the brain's corpus caches: part of its percept sources; absent = it would fetch
    for name in ("sndl_corpus.txt", "sndl_cmudict.dict"):
        p = Path(tempfile.gettempdir()) / name
        _red(p.is_file() and p.stat().st_size > 0, f"corpus cache {p} absent: the brain would "
             "fetch it from the web; ask C+D before going on")
        caches[name] = hashlib.sha256(p.read_bytes()).hexdigest()
    return {"snn_data_lake": str(pkg / "__init__.py"), "git_commit": git("rev-parse", "HEAD"),
            "native": str(nat.relative_to(pkg.parent) if nat.is_relative_to(pkg.parent) else nat),
            "native_sha256": hashlib.sha256(nat.read_bytes()).hexdigest(),
            "git_dirty": None if status is None else bool(status),
            "python": sys.version.split()[0], "python_impl": platform.python_implementation(),
            "gil_disabled": not getattr(sys, "_is_gil_enabled", lambda: True)(),
            "numpy": np.__version__, "corpus_caches_sha256": caches}


def daemon_off(where, counts=None):
    """C2: the learn daemon holds a machine-wide OS lock while it runs; take it and let it go.
    Only the "default" instance's lock is checked (D r3); another instance is red 1's to catch."""
    from snn_data_lake.engine.learn_daemon import _lock_one

    lock = os.path.join(tempfile.gettempdir(), "sndl_learn_daemon.default.lock")
    if counts is not None:
        counts["own_lock_check"] = True
    fh = _lock_one(lock)
    if counts is not None:
        counts["own_lock_check"] = False
    _red(fh is not None, f"daemon running ({where} check: machine lock {lock} is held)")
    fh.close()
    return f"{where}: {lock}"


def _under(p, root):
    try:
        Path(os.path.abspath(p)).relative_to(root)
        return True
    except ValueError:
        return False


def _loopback(host, name_ok):
    if not isinstance(host, str):
        return False
    if name_ok and host in LOOPBACK_NAMES:
        return True
    try:
        return ipaddress.ip_address(host.split("%")[0]).is_loopback
    except ValueError:
        return False


def install_hook(live, work, counts):
    """C2/D2/D3/D4: stop at once on the first forbidden event (os._exit: no caller swallows it)."""
    tmp = Path(os.path.abspath(tempfile.gettempdir()))
    wflags = os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_APPEND | os.O_TRUNC

    def stop(what):
        print(f"RED (stop): audit hook: {what}", flush=True)
        os._exit(3)

    def check_write(p, what):
        if not isinstance(p, (str, bytes, os.PathLike)):
            return
        p = os.fsdecode(p)
        if p == os.devnull:
            return
        if _under(p, live):
            stop(f"{what} under the live lake: {p}")
        if _under(p, work):
            return
        if _under(p, tmp):
            if Path(p).name in GUARDED and not counts["own_lock_check"]:
                stop(f"{what} on a guarded temp file (daemon lock or corpus cache): {p}")
            counts["temp_writes"] += 1
            counts["temp_paths"].add(p)
            return
        stop(f"{what} outside WORK_DIR: {p}")

    def hook(event, args):
        if event == "open":
            path, mode, flags = args
            writing = (isinstance(mode, str) and any(c in mode for c in "wax+")) or (
                mode is None and isinstance(flags, int) and flags & wflags)
            if writing:
                check_write(path, "write")
        elif event in ("os.rename", "os.replace", "os.link", "os.symlink"):
            check_write(args[0], event)
            check_write(args[1], event)
        elif event in ("os.remove", "os.rmdir", "os.mkdir", "os.truncate", "os.chmod",
                       "os.utime", "shutil.rmtree"):
            check_write(args[0], event)
        elif event in ("socket.getaddrinfo", "socket.gethostbyname", "socket.gethostbyname_ex"):
            host = args[0] if args else None  # a name lookup is outward traffic (DNS)
            if isinstance(host, bytes):
                host = host.decode(errors="replace")
            if _loopback(host, name_ok=True):
                counts["loopback"] += 1
                return
            stop(f"{event} of {host!r}")
        elif event in ("socket.connect", "socket.sendto", "socket.sendmsg"):
            stop(f"{event} to {args[1] if len(args) > 1 else None!r}")  # D r3: loopback too
        elif event == "socket.bind":
            addr = args[1] if len(args) > 1 else None
            host = addr[0] if isinstance(addr, tuple) and addr else addr
            if _loopback(host, name_ok=False):
                counts["loopback"] += 1
                return
            stop(f"socket.bind to {addr!r} (an inbound listener)")
        elif event in ("subprocess.Popen", "os.system", "os.exec", "os.spawn", "os.posix_spawn",
                       "os.fork", "os.startfile"):
            import traceback

            traceback.print_stack(limit=40)
            stop(f"child process ({event}) {args[:2]!r}"[:300])

    sys.addaudithook(hook)


def take_copy(live, dst):
    """s2.1: stamp, copy, stamp again; accept only if nothing was written during the copy and the
    copy's bytes equal the stamp's, file for file."""
    from snn_data_lake.substrate.home import lake_snapshot

    for attempt in range(1, TRIES + 1):
        before = lake_snapshot(live)
        shutil.copytree(live, dst, symlinks=True)
        after = lake_snapshot(live)
        same = after == before and None not in before.values()
        if same and _bytes_view(lake_snapshot(dst)) == _bytes_view(before):
            return before, attempt
        shutil.rmtree(dst)
        time.sleep(30)
    raise SystemExit(f"NO QUIET WINDOW in {TRIES} tries: the fallback is a stop window, a "
                     "separate yes from Luan (not covered by this ask)")


def main(argv):
    cap_min = 180.0
    if "--cap-min" in argv:
        i = argv.index("--cap-min")
        cap_min, argv = float(argv[i + 1]), argv[:i] + argv[i + 2 :]
    if "--src" not in argv:
        raise SystemExit(__doc__)
    i = argv.index("--src")
    src, argv = Path(argv[i + 1]).resolve(strict=True), argv[:i] + argv[i + 2 :]
    _red((src / "snn_data_lake" / "__init__.py").is_file(), f"--src {src} holds no package")
    sys.path.insert(0, str(src))
    if len(argv) != 2:
        raise SystemExit(__doc__)
    live, work = Path(argv[0]).resolve(strict=True), Path(argv[1]).resolve()
    _red(not work.exists(), f"{work} exists")
    _red(live not in work.parents and work != live, "WORK_DIR lies inside the live lake")
    _red(not any((p / ".git").exists() for p in work.parents), "WORK_DIR lies in a git worktree")
    size = sum(f.stat().st_size for f in live.rglob("*") if f.is_file())
    free = shutil.disk_usage(work.parent).free
    _red(free > 3 * size + (1 << 30), f"free disk {free >> 20} MiB < 3 x lake + 1 GiB")
    os.environ["SNDL_LIVE_HOME_GUARD"] = "1"  # a popped NORD_HOME never falls back to a live home

    from snn_data_lake.substrate.home import (
        assert_not_live_home,
        lake_snapshot,
        live_lake_untouched,
    )

    code = provenance()
    _red(Path(code["snn_data_lake"]).parent.parent == src, f"imported {code['snn_data_lake']}")
    _red(code["git_commit"] == FALLBACK_COMMIT and code["git_dirty"] is False,
         f"code {code['git_commit']} (dirty {code['git_dirty']}): not {FALLBACK_COMMIT[:8]} clean")
    checks = [daemon_off("start")]
    counts = {"temp_writes": 0, "temp_paths": set(), "loopback": 0, "own_lock_check": False}
    work.mkdir(parents=True)
    before, attempts = take_copy(live, work / "copy")  # reads live only; red 1 re-checks it
    copy_snap = lake_snapshot(work / "copy")  # D5: the drift check may read WORK/copy afterwards
    shutil.copytree(work / "copy", work / "boot", symlinks=True)
    os.environ["NORD_HOME"] = str(assert_not_live_home(str(work / "boot"), live_home=str(live)))

    # imported before the hook: torch's import locates shared libraries with a child process
    import torch  # noqa: F401

    from snn_data_lake.engine import brain as B
    from snn_data_lake.substrate.home import load_state

    install_hook(live, work, counts)  # from here on, the brain's whole session is under the hook

    rec = load_state(B.RESERVOIR_STATE, default=None)  # the live pool's record, read on the copy
    seed = rec["seed"] if isinstance(rec, dict) else LIVE_SEED
    b = B.make_brain(seed=seed, persist=True)
    if isinstance(rec, dict):  # red 4 as frozen: the pool restored from the lake's record
        _red(b._reservoir_restore_note is None, f"not restored: {b._reservoir_restore_note}")
        binding = B._reservoir_binding(b.reservoir, seed)
        _red(all(rec[k] == v for k, v in binding.items()), "red 4: binding != live record")
        _red(b.reservoir.params_fingerprint() == rec["params_crc"], "red 4: params_fingerprint")
        pool_red = "restored from the lake's record"
    else:  # amendment 1: no record -> the factory pool at the daemon's seed, fresh state
        note = b._reservoir_restore_note or ""
        _red(note.startswith("absent"), f"red 4 (amended): restore note {note!r}")
        fac = B.make_reservoir(seed)
        _red(B._reservoir_binding(b.reservoir, seed) == B._reservoir_binding(fac, seed)
             and b.reservoir.fingerprint() == fac.fingerprint(),
             "red 4 (amended): boot pool != factory pool at the live seed")
        pool_red = (f"amended: no record in the lake; fresh make_reservoir({seed}) equals the "
                    f"boot pool of make_brain(seed={seed}), the daemon's seed")
    fault = getattr(b, "_r2_fault", None)
    _red(fault is None, f"boot: _r2_fault {fault!r}")  # C: an open learning latch is a stop
    st = b.state()
    boot = {k: repr(v)[:200] for k, v in st.items()
            if any(w in k for w in ("restore", "refus", "fault", "growth", "r2"))}
    im0 = getattr(b, "_input_map", None)
    boot["input_map"] = "fresh: none (no input map in this build or lake)" if im0 is None else repr(
        im0.record().get("weights_sha256"))
    boot["_r2_fault"] = repr(fault)
    start = copy.deepcopy(b.reservoir)  # red 5: replay the recording into the boot pool
    got, fps, orig = [], [], b.reservoir.percept

    def percept(x, _o=orig):
        got.append(np.array(x, dtype=np.float64))
        out = _o(x)
        if len(got) <= EXACT:
            fps.append(b.reservoir.fingerprint())
        return out

    b.reservoir.percept = percept
    cap_s, t0, ticks, stop_why, projected = cap_min * 60, time.time(), 0, None, None
    while len(got) < PERCEPTS and ticks < TICK_CAP:
        b.tick()
        ticks += 1
        if ticks == PROBE:
            projected = (time.time() - t0) / PROBE * ticks / max(len(got), 1) * PERCEPTS
            if projected > cap_s:
                stop_why = f"projection {projected / 60:.0f} min > cap {cap_min:.0f} min"
                break
        if time.time() - t0 > cap_s:
            stop_why = f"wall cap {cap_min:.0f} min reached"
            break
    wall = time.time() - t0
    im = getattr(b, "_input_map", None)  # f37dd1bf has no input map (CI-IN is not on main)
    imap = im.record()["weights_sha256"] if im is not None else None
    refusals = b._reservoir_refusals
    b.close()

    for i, x in enumerate(got[:EXACT]):
        start.percept(x)
        _red(start.fingerprint() == fps[i], f"red 5: replayed tick {i + 1} differs")
    _red(live_lake_untouched(str(work / "copy"), copy_snap)[0], "WORK/copy changed")
    checks.append(daemon_off("end", counts))
    ok, changed = live_lake_untouched(str(live), before)
    _red(ok, f"red 1: live lake stamp moved (the hook saw no write from here) {changed[:5]}")

    us = np.array(got[:PERCEPTS])
    short = len(us) < PERCEPTS
    if not short:
        np.save(work / "percepts.npy", us)
    facts = {
        "percepts": len(us), "short": short, "stop": stop_why, "brain_ticks": ticks,
        "wall_s": round(wall),
        "projected_s_at_1000": None if projected is None else round(projected),
        "cap_min": cap_min, "copy_attempts": attempts, "copy_way": "equal stamps, bytes equal",
        "live_stamp_moved": False, "daemon_checks": checks, "seed": seed,
        "params_crc": b.reservoir.params_fingerprint(), "red4": pool_red,
        "reservoir_seed": seed, "brain_seed": seed, "boot": boot,
        "restored_ticks": rec["ticks"] if isinstance(rec, dict) else None,
        "input_map_sha256": imap, "reservoir_refusals": refusals,
        "percepts_sha256": hashlib.sha256(us.tobytes()).hexdigest(),
        "recorder_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "reds": "1-5 held",
        "hook": "Python audit events only; native code (_native, torch kernels) is not seen",
        "network": "lookups stop unless loopback (counted); every connect/send stops; bind stops "
                   "unless loopback (counted)",
        "loopback_events": counts["loopback"], "temp_writes": counts["temp_writes"],
        "temp_paths": sorted(counts["temp_paths"]),
        "percept_sources": "the brain's own percept sources include the Gutenberg corpus and "
                           "cmudict caches (shas in code.corpus_caches_sha256)",
        "code": code,
    }
    (work / "record.json").write_text(json.dumps(facts, indent=1) + "\n")
    print(json.dumps(facts, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
