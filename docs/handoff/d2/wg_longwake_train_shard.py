"""Run read 1b's seeds in cloud containers (WG-LONGWAKE-TRAIN-PREDATA-DRAFT-1221.md s10). It only
starts the frozen runner, one process per seed, and moves finished files; it never prints a value.

  python wg_longwake_train_shard.py setup           # native, frames, fixture check (safe to repeat)
  python wg_longwake_train_shard.py seed <N>        # one seed, about 70-80 min with 3 running (safe to repeat)
  python wg_longwake_train_shard.py status          # names and counts only
  python wg_longwake_train_shard.py compare         # after all 62: every cut .part == its final file
  python wg_longwake_train_shard.py fixture <OUT>   # writes the fixture rows (made the reference)
"""

import hashlib
import json
import os
import platform
import resource
import shutil
import subprocess
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SHARED = Path("/mnt/project-files/d3-1b/")
PACKED = [Path("/mnt/project-files/framesA_u8.npz"), SHARED / "framesA_u8.npz"]
WORK = Path(os.environ.get("WG1B_WORK", "/home/claude/wg1b-work"))
FRAMES, FIXTURE = WORK / "framesA_f32.npy", WORK / "fixture_f32.npy"
REF = HERE / "wg_longwake_train_fixture_ref.jsonl"
NATIVE = "_native.cpython-314t-x86_64-linux-gnu.so"
# one BLAS kernel set and one thread on every processor, so containers cannot differ by either
ENV = {**os.environ, "OMP_NUM_THREADS": "1", "OPENBLAS_NUM_THREADS": "1", "MKL_NUM_THREADS": "1",
       "OPENBLAS_CORETYPE": "Haswell", "NORD_HOME": str(WORK / "home"), "SNDL_LIVE_HOME_GUARD": "1"}
KILLED = (-1, -2, -9, -15)  # a crash or abort of the native build (-11, -6) is an error, not a cut (D)
CUT = ("MemoryError", "numpy._core._exceptions._ArrayMemoryError", "OSError: [Errno 28]")


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 24), b""):
            h.update(chunk)
    return h.hexdigest()


def share(src, dst):
    """Copy to the shared folder under a hidden name, check it, then give it its name."""
    dst.parent.mkdir(parents=True, exist_ok=True)
    tmp = dst.parent / f".{dst.name}.{os.getpid()}"
    shutil.copyfile(src, tmp)
    if sha(tmp) != sha(src):
        raise SystemExit(f"copy of {src} to the shared folder is not exact; run this again")
    os.replace(tmp, dst)


def machine():
    import numpy as np

    cpu = [x for x in Path("/proc/cpuinfo").read_text().splitlines() if x.startswith(("model name", "flags"))]
    return {"host": Path("/proc/sys/kernel/random/boot_id").read_text().strip(), "cpu": cpu[0].split(":")[1].strip(),
            "cpu_flags_sha": hashlib.sha256(cpu[1].encode()).hexdigest()[:12], "python": sys.version,
            "numpy": np.__version__, "system": platform.platform()}


def fixture_rows(out):
    """The 28,000-tick fixture (the tracked pack, 256 + 56 recordings), seed 0, through the runner."""
    code = ("import sys; sys.path.insert(0, sys.argv[1]); import numpy as np, wg_longwake_train as t; "
            "f = np.load(t.lw.PACK)['frames']; np.save(sys.argv[2], np.concatenate([f, f[:56]]).astype(np.float32)); "
            "t.MIN_REC = 300; t.main([sys.argv[2], sys.argv[3], '0'])")
    shutil.rmtree(out, ignore_errors=True)
    subprocess.run([sys.executable, "-I", "-c", code, str(HERE), str(FIXTURE), str(out)], env=ENV, check=True)
    rows = [json.loads(x) for x in (out / "0.jsonl").read_text().splitlines()]
    rows[0]["source"]["code"].pop("git_commit")  # the one field that names the checkout
    return "".join(json.dumps(r) + "\n" for r in rows)


def setup():
    sys.path.insert(0, str(HERE))
    import wg_longwake_train_carry as carry
    import wg_longwake_train_read as r

    if platform.python_version() != "3.14.6" or machine()["numpy"] != "2.5.5":
        raise SystemExit("REFUSED: needs Python 3.14.6 (free-threaded) and numpy 2.5.5")
    WORK.mkdir(parents=True, exist_ok=True)
    so = ROOT / "src" / "snn_data_lake" / NATIVE
    if not so.exists() or sha(so) != r.NATIVE_SHA:
        shutil.copyfile(SHARED / NATIVE, so)
    if sha(so) != r.NATIVE_SHA:
        raise SystemExit("REFUSED: the native build is not the pinned one")
    if fixture_rows(WORK / "fixture") != REF.read_text():
        raise SystemExit("STOP: fixture rows differ from the reference; report it, run no seed here")
    print("fixture rows equal the reference")
    if r.FRAMES_SHA is None:
        raise SystemExit("frames sha not pinned in this commit yet; no seed can run")
    if not FRAMES.exists():
        carry.unpack(next(p for p in PACKED if p.exists()), FRAMES, r.FRAMES_SHA)
    (WORK / "ready.json").write_text(json.dumps(machine()))
    print("READY")


def seed(n):
    sys.path.insert(0, str(HERE))
    import wg_longwake_train_read as r

    if n not in r.ORDER:
        raise SystemExit("REFUSED: not one of the board's 62 seeds")
    if (SHARED / "rows" / f"{n}.jsonl").exists():
        print(f"{n}: already finished")
        return
    if list((SHARED / "failed").glob(f"{n}.*")):
        raise SystemExit(f"REFUSED: {n} stopped on an error before; it goes to the reviewers, not to a re-run")
    if not (WORK / "ready.json").exists():
        raise SystemExit("run setup first")
    log = SHARED / "starts"
    log.mkdir(parents=True, exist_ok=True)
    here = machine()
    for p in log.glob(f"{n}.*.start.json"):
        s = json.loads(p.read_text())
        live = time.time() - s["time"] < 7500 and not Path(str(p).replace(".start.", ".end.")).exists()
        if live and (s["machine"]["host"] != here["host"] or Path(f"/proc/{s['pid']}").exists()):
            raise SystemExit(f"{n}: started {int(time.time() - s['time'])} s ago and may still be running")
    k = 1 + len(list(log.glob(f"{n}.*.start.json")))
    out = WORK / f"out-{n}-{k}"
    shutil.rmtree(out, ignore_errors=True)
    head = subprocess.run(["git", "-C", str(HERE), "rev-parse", "HEAD"], capture_output=True, text=True, check=True)
    start = {"seed": n, "try": k, "time": time.time(), "pid": os.getpid(), "commit": head.stdout.strip(), "machine": here}
    (log / f"{n}.{k}.start.json").write_text(json.dumps(start))
    err, part, size = WORK / f"{n}.{k}.err", out / f"{n}.part", 0
    with err.open("w") as e:
        cmd = [sys.executable, "-I", str(HERE / "wg_longwake_train.py"), str(FRAMES), str(out), str(n)]
        p = subprocess.Popen(cmd, env=ENV, stdout=e, stderr=e)
        while p.poll() is None:  # keep each finished line of a run that may be cut off
            time.sleep(20)
            if part.exists() and part.stat().st_size > size:
                size = part.stat().st_size
                try:
                    share(part, SHARED / "parts" / f"{n}.{k}.part")
                except (OSError, SystemExit) as x:  # a network fault must not lose the seed (D)
                    print(f"{n}: partial copy skipped ({x})")
    last = (err.read_text().strip().splitlines() or [""])[-1]
    kind = "done" if p.returncode == 0 else "cut" if p.returncode in KILLED or last.startswith(CUT) else "failed"
    if kind == "done":
        share(out / f"{n}.jsonl", SHARED / "rows" / f"{n}.jsonl")
    elif kind == "failed":
        share(err, SHARED / "failed" / f"{n}.{k}.err")
    if kind != "done" and part.exists():
        share(part, SHARED / "parts" / f"{n}.{k}.part")
    end = {"result": kind, "code": p.returncode, "seconds": round(time.time() - start["time"]), "last": last if kind != "done" else "",
           "peak_mb": resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss // 1024}
    (log / f"{n}.{k}.end.json").write_text(json.dumps(end))
    print(f"{n} try {k}: {json.dumps(end)}")


def compare():
    """A 4d, B 4b: every complete line a cut run left equals the finished file's line."""
    if len(list((SHARED / "rows").glob("*.jsonl"))) != 62:
        raise SystemExit("not all 62 seeds are in")
    bad = 0
    for p in sorted((SHARED / "parts").glob("*.part")):
        n = p.name.split(".")[0]
        lines = [x for x in p.read_text().splitlines(True) if x.endswith("\n")]
        final = (SHARED / "rows" / f"{n}.jsonl").read_text().splitlines(True)
        bad += lines != final[: len(lines)]
        print(f"{p.name}: {len(lines)} complete lines {'equal' if lines == final[: len(lines)] else 'DIFFER'}")
    if bad:
        raise SystemExit("STOP: a repeat did not reproduce; nothing is read, it goes to A and B")
    print("COMPARE PASS")


def status():
    names = {k: sorted(p.name for p in (SHARED / k).glob("*")) for k in ("rows", "failed", "starts")}
    print(f"finished {len(names['rows'])} of 62; failed {names['failed']}; starts "
          f"{sum(x.endswith('.start.json') for x in names['starts'])}")


if __name__ == "__main__":
    a = sys.argv[1:]
    if a == ["setup"]:
        setup()
    elif a[:1] == ["seed"] and len(a) == 2:
        seed(int(a[1]))
    elif a in (["status"], ["compare"]):
        {"status": status, "compare": compare}[a[0]]()
    elif a[:1] == ["fixture"] and len(a) == 2:
        WORK.mkdir(parents=True, exist_ok=True)
        Path(a[1]).write_text(fixture_rows(WORK / "fixture"))
    else:
        raise SystemExit(__doc__)
