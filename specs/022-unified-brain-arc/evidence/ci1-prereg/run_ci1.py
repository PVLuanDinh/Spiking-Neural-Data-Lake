"""CI1 campaign runner (CI1 PREREG v6, frozen sha256 1ee6d48e...d408): one seed x one arm x all 10 tasks, each task in a
NEW process on the arm's own home (P4b: close and reopen from the one lake per task).

  python run_ci1.py arm --seed S --arm A --out DIR [--l-peak L] [--max-recordings K]   -> DIR/S_A.json
  python run_ci1.py task --seed S --arm A --t T --home H --state F                      (internal: one task)

E_SCOPED runs first; its L_peak (max grower units over tasks) is passed to the fixed-size arms. Arm R's replay store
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


def load():
    X = np.load(os.path.join(MEM, "framesA_f32.npy"), mmap_mode="r")
    return X, np.load(os.path.join(MEM, "labels.npy")), np.load(os.path.join(MEM, "speakers.npy"))


def cmd_task(a):
    from snn_data_lake.instruments import ci1_driver as cd

    os.environ["NORD_HOME"] = a.home
    for var in ("SNN_EPROP_CKPT", "SNN_PERCEPTION_PACK", "SNN_EPROP_AUDIO_CKPT", "SNN_SHD_PACK"):
        os.environ[var] = os.path.join(a.home, "absent")
    X, labels, speakers = load()
    state = json.load(open(a.state)) if os.path.exists(a.state) else {}
    t0 = time.time()
    out = cd.run_task(a.seed, a.arm, a.t, frames_of=lambda r: np.asarray(X[r], np.float64), labels=labels,
                      speakers=speakers, l_peak=a.l_peak, max_recordings=a.max_recordings)
    # arm R's replay store is IN the arm's lake (ci1_driver.REPLAY_STATE, raw frames, v1 codec), not in this file
    out["seconds"] = round(time.time() - t0, 1)
    out["accuracy"] = {str(k): v for k, v in out["accuracy"].items()}
    state.setdefault("tasks", []).append(out)
    json.dump(state, open(a.state, "w"))


def cmd_arm(a):
    os.makedirs(a.out, exist_ok=True)
    home = os.path.join(a.out, f"home_{a.seed}_{a.arm}")
    state = os.path.join(a.out, f"{a.seed}_{a.arm}.state.json")
    for t in range(1, 11):
        argv = [sys.executable, __file__, "task", "--seed", str(a.seed), "--arm", a.arm, "--t", str(t), "--home", home,
                "--state", state]
        if a.l_peak:
            argv += ["--l-peak", str(a.l_peak)]
        if a.max_recordings:
            argv += ["--max-recordings", str(a.max_recordings)]
        subprocess.run(argv, check=True)  # noqa: S603 - our interpreter, our script
    result = json.load(open(state))
    result["l_peak"] = max(t["n_units"] for t in result["tasks"])
    json.dump(result, open(os.path.join(a.out, f"{a.seed}_{a.arm}.json"), "w"), indent=1)
    print(json.dumps({"seed": a.seed, "arm": a.arm, "l_peak": result["l_peak"],
                      "acc_final": result["tasks"][-1]["accuracy"]["all"]}))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=("arm", "task"))
    ap.add_argument("--seed", type=int, required=True)
    ap.add_argument("--arm", required=True)
    ap.add_argument("--t", type=int)
    ap.add_argument("--home")
    ap.add_argument("--state")
    ap.add_argument("--out")
    ap.add_argument("--l-peak", type=int, dest="l_peak")
    ap.add_argument("--max-recordings", type=int, dest="max_recordings")
    a = ap.parse_args()
    (cmd_task if a.cmd == "task" else cmd_arm)(a)
