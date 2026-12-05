"""CI1 campaign runner (CI1 PREREG v6, frozen sha256 1ee6d48e...d408): one seed x one arm x all 10 tasks, each task in a
NEW process on the arm's own home (P4b: close and reopen from the one lake per task).

  python run_ci1.py arm --seed S --arm A --out DIR [--l-peak L] [--max-recordings K] [--plant r_p1|lt2_leak] -> DIR/S_A[_P].json
  python run_ci1.py determinism --seed S --arm A --out DIR --tasks 2 [--l-peak L]       -> DIR/S_A.determinism.json (s4)
  python run_ci1.py invariance --seed S --arm A --out DIR --tasks 2                     -> DIR/S_A.invariance.json (0b 2b)
  python run_ci1.py task --seed S --arm A --t T --home H --state F                      (internal: one task)

Phase 1: E_SCOPED and E_DEFAULT on every calibration seed; LP = max E_SCOPED peak over the seeds -> P_NAIVE, R, P_SCOPED;
LP_D = max E_DEFAULT peak -> P_DEFAULT (CALIBRATION-EXPECTED 0a). F takes its own task-1 size. Arm R's replay store
(raw frames, v1 codec, M = 20 per class) lives in the arm's own lake (0b 8c(ii)); the state file holds only results. Data: the SHD TRAIN memmap (framesA,
labels, speakers); the test split is never opened (s2). Runs from the build worktree (PYTHONPATH=<worktree>/src).
"""

import argparse
import json
import os
import subprocess
import sys
import time

import numpy as np

MEM = r"D:\AI-project\data\shd\memmap"


TORCH_THREADS = 2  # s4 determinism pin: one value in every task process (the default read 20 on this machine)


def load():
    from snn_data_lake.instruments.ci1_stream import refuse_test_split  # R-D1: every opened path passes the guard

    def arr(name, **kw):
        return np.load(refuse_test_split(os.path.join(MEM, name)), **kw)

    return arr("framesA_f32.npy", mmap_mode="r"), arr("labels.npy"), arr("speakers.npy")


BUILD = os.path.normcase(os.path.abspath(r"D:\AI-project\lanes\ci-in-build-1201"))
DEV = os.environ.get("CI1_DEV") == "1"  # explicit opt-out for smoke runs only; a calibration/counted run never sets it


def sha12(path):
    import hashlib

    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()[:12]


def header():
    """s10 / case 2.1 header. Fail-closed: CI1_HEAD and CI1_PYD_SHA12 must be set (unless CI1_DEV=1) and match."""
    import snn_data_lake
    from snn_data_lake import _native

    def git(*a):
        return subprocess.run(["git", "-C", BUILD, *a], capture_output=True, text=True, check=True).stdout.strip()

    pkg = os.path.normcase(os.path.abspath(snn_data_lake.__file__))
    pkg_dir = os.path.dirname(pkg)
    natives = {f: sha12(os.path.join(pkg_dir, f)) for f in sorted(os.listdir(pkg_dir)) if f.startswith("_native")}
    h = {
        "package": pkg,
        "native_loaded": os.path.basename(_native.__file__),
        "native_sha12": sha12(_native.__file__),
        "natives_present": natives,
        "head": git("rev-parse", "HEAD"),
        "dirty": git("status", "--porcelain", "--", "src", "tests"),
        "runner_sha12": sha12(__file__),
        "calib_sh_sha12": sha12(os.path.join(os.path.dirname(__file__), "run_ci1_calibration.sh")),
        "env": {k: v for k, v in sorted(os.environ.items()) if k.startswith(("SNN_", "NORD_", "CI1_", "PYTHONHASHSEED"))},
    }
    if not pkg.startswith(BUILD + os.sep):
        raise SystemExit(f"REFUSED: snn_data_lake imported from {pkg}, not the build worktree")
    if h["dirty"]:
        raise SystemExit("REFUSED: build tree dirty under src/tests:\n" + h["dirty"])
    for var, got in (("CI1_HEAD", h["head"]), ("CI1_PYD_SHA12", h["native_sha12"])):
        want = os.environ.get(var)
        if want is None and not DEV:
            raise SystemExit(f"REFUSED: {var} unset (set it, or CI1_DEV=1 for a smoke run)")
        if want is not None and got != want:
            raise SystemExit(f"REFUSED: {var} pin {want} != {got}")
    return h


def tree_bytes(path):
    return sum(os.path.getsize(os.path.join(d, f)) for d, _s, fs in os.walk(path) for f in fs)


def cmd_task(a):
    import psutil

    from snn_data_lake.instruments import ci1_driver as cd

    import torch

    torch.set_num_threads(TORCH_THREADS)
    os.environ["NORD_HOME"] = a.home
    os.environ["SNDL_LIVE_HOME_GUARD"] = "1"  # 2.1 throwaway home: home() refuses the live lake (substrate/home.py)
    hdr = header()
    for var in ("SNN_EPROP_CKPT", "SNN_PERCEPTION_PACK", "SNN_EPROP_AUDIO_CKPT", "SNN_SHD_PACK"):
        os.environ[var] = os.path.join(a.home, "absent")
    X, labels, speakers = load()
    state = json.load(open(a.state)) if os.path.exists(a.state) else {}
    t0 = time.time()
    out = cd.run_task(a.seed, a.arm, a.t, frames_of=lambda r: np.asarray(X[r], np.float64), labels=labels,
                      speakers=speakers, l_peak=a.l_peak, max_recordings=a.max_recordings,
                      plant="lt2_leak" if a.plant == "lt2_leak" else None)  # 2.6 plant (r4 R4.16)
    # arm R's replay store is IN the arm's lake (ci1_driver.REPLAY_STATE, raw frames, v1 codec), not in this file
    out["seconds"] = round(time.time() - t0, 1)
    mem = psutil.Process().memory_info()
    out["peak_rss_bytes"] = getattr(mem, "peak_wset", mem.rss)  # s5: reopen peak memory per task process
    out["lake_bytes"] = tree_bytes(a.home)
    out["run_header"] = hdr
    out["accuracy"] = {str(k): v for k, v in out["accuracy"].items()}
    state.setdefault("tasks", []).append(out)
    json.dump(state, open(a.state, "w"))


def cmd_arm(a):
    os.makedirs(a.out, exist_ok=True)
    tag = f"{a.seed}_{a.arm}" + (f"_{a.plant}" if a.plant else "")
    home = os.path.join(a.out, f"home_{tag}")
    state = os.path.join(a.out, f"{tag}.state.json")
    if os.path.exists(state) or os.path.exists(home):  # reviewer A #6: a half-finished arm restarts clean, never appends
        import shutil

        shutil.rmtree(home, ignore_errors=True)
        if os.path.exists(state):
            os.remove(state)
    for t in range(1, a.tasks + 1):
        if a.plant == "r_p1" and t == 2:  # plant 3.5 / R-P1: the task-2 restart reopens without its growth records
            from snn_data_lake.instruments.ci1_driver import drop_growth_records

            import shutil

            print(json.dumps({"plant": "r_p1", "dropped": drop_growth_records(home, home + ".rp1")}))
            shutil.rmtree(home)
            os.replace(home + ".rp1", home)
        argv = [sys.executable, __file__, "task", "--seed", str(a.seed), "--arm", a.arm, "--t", str(t), "--home", home,
                "--state", state]
        size = a.l_peak
        if a.arm == "F" and t > 1:  # frozen features: l_max pinned at its own task-1 size
            size = json.load(open(state))["tasks"][0]["n_units"]
        if size:
            argv += ["--l-peak", str(size)]
        if a.max_recordings:
            argv += ["--max-recordings", str(a.max_recordings)]
        if a.plant == "lt2_leak":
            argv += ["--plant", "lt2_leak"]
        subprocess.run(argv, check=True)  # noqa: S603 - our interpreter, our script
    result = json.load(open(state))
    result["l_peak"] = max(t["n_units"] for t in result["tasks"])
    result["plant"] = a.plant
    result["lt2_red"] = [i for i, t in enumerate(result["tasks"], 1) if t.get("lt2_exact") and t["lt2_exact"]["seen"]]
    json.dump(result, open(os.path.join(a.out, f"{tag}.json"), "w"), indent=1)
    print(json.dumps({"seed": a.seed, "arm": a.arm, "plant": a.plant, "l_peak": result["l_peak"],
                      "acc_final": result["tasks"][-1]["accuracy"]["all"]}))
    for i, t in enumerate(result["tasks"], 1):  # reviewer B: unseen-class wins beside ACC, per task
        print(json.dumps({"t": i, "acc": t["accuracy"]["all"], "unseen_wins": t.get("unseen_wins"),
                          "lt2_seen": (t.get("lt2_exact") or {}).get("seen")}))


VOLATILE = {"seconds", "peak_rss_bytes", "peak_rss_after_reopen", "nord_home", "home"}  # timing, RAM and paths only


def _stable(x):
    if isinstance(x, dict):
        return {k: _stable(v) for k, v in x.items() if k not in VOLATILE}
    if isinstance(x, list):
        return [_stable(v) for v in x]
    return x


def cmd_determinism(a):
    """s4: the arm's 2-task slice run TWICE (each task a new process, fresh home); every non-timing field must be
    bit-identical (accuracies, L(t), ledger counts, grower sha256, pool digest, KT at task end, pins). Different = HALT."""
    root, reps = a.out, []
    for rep in ("rep1", "rep2"):
        a.out = os.path.join(root, rep)
        cmd_arm(a)
        tag = f"{a.seed}_{a.arm}" + (f"_{a.plant}" if a.plant else "")
        reps.append(_stable(json.load(open(os.path.join(a.out, f"{tag}.json")))))
    a.out = root
    diff = sorted({k for t1, t2 in zip(reps[0]["tasks"], reps[1]["tasks"], strict=True) for k in t1 if t1[k] != t2.get(k)})
    # r4 R4.17: the per-task grower state digest (model_sha256 = sha256 over W, b, beta bytes) and the pool digest are
    # NAMED compared fields; a missing or None value on any task would make the compare vacuous, so it HALTs too.
    vacuous = sorted({k for rep in reps for t in rep["tasks"] for k in ("model_sha256", "pool_digest") if t.get(k) is None})
    diff += [f"{k}:missing" for k in vacuous]
    verdict = {"seed": a.seed, "arm": a.arm, "tasks": a.tasks, "verdict": "PASS" if not diff else "HALT", "differ": diff,
               "named": ["model_sha256", "pool_digest", "accuracy", "n_units", "kt_end"]}
    json.dump(verdict, open(os.path.join(root, f"{a.seed}_{a.arm}.determinism.json"), "w"), indent=1)
    print(json.dumps(verdict))
    if diff:
        raise SystemExit(f"HALT: s4 determinism differs in {diff}")


def cmd_invariance(a):
    """0b 2b on real data (r4 R4.19b): the arm's first tasks with the pool RESTORED vs RESET at each task start, two fresh
    homes, one process; accuracies and grower sha256 must be equal, else HALT (R4.8's deletion of 3.4 rests on it)."""
    import torch

    from snn_data_lake.instruments import ci1_driver as cd

    torch.set_num_threads(TORCH_THREADS)
    os.environ["SNDL_LIVE_HOME_GUARD"] = "1"
    homes = [os.path.join(a.out, f"inv_{a.seed}_{a.arm}_{n}") for n in ("restored", "reset")]
    for h in homes:
        os.makedirs(h, exist_ok=False)  # fresh homes only
    for var in ("SNN_EPROP_CKPT", "SNN_PERCEPTION_PACK", "SNN_EPROP_AUDIO_CKPT", "SNN_SHD_PACK"):
        os.environ[var] = os.path.join(a.out, "absent")
    os.environ["NORD_HOME"] = homes[0]
    hdr = header()
    X, labels, speakers = load()
    rec = cd.invariance_record(a.seed, a.arm, range(1, a.tasks + 1), homes=homes,
                               set_home=lambda h: os.environ.__setitem__("NORD_HOME", h),
                               frames_of=lambda r: np.asarray(X[r], np.float64), labels=labels, speakers=speakers)
    rec["run_header"] = hdr
    json.dump(rec, open(os.path.join(a.out, f"{a.seed}_{a.arm}.invariance.json"), "w"), indent=1, default=str)
    print(json.dumps({"seed": a.seed, "arm": a.arm, "equal": rec["equal"]}))
    if not rec["equal"]:
        raise SystemExit("HALT: 0b 2b restored vs reset pool differ (R4.8's 3.4 deletion does not hold)")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=("arm", "task", "determinism", "invariance"))
    ap.add_argument("--seed", type=int, required=True)
    ap.add_argument("--arm", required=True)
    ap.add_argument("--t", type=int)
    ap.add_argument("--home")
    ap.add_argument("--state")
    ap.add_argument("--out")
    ap.add_argument("--l-peak", type=int, dest="l_peak")
    ap.add_argument("--max-recordings", type=int, dest="max_recordings")
    ap.add_argument("--tasks", type=int, default=10, help="tasks 1..N (s4's determinism slice uses 2)")
    ap.add_argument("--plant", choices=("r_p1", "lt2_leak"), help="plant cell (CALIBRATION-EXPECTED s3; 2.6 LT2 leak)")
    a = ap.parse_args()
    {"task": cmd_task, "arm": cmd_arm, "determinism": cmd_determinism, "invariance": cmd_invariance}[a.cmd](a)
