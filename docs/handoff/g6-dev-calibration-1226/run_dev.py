"""G6 part (a), amendment I steps (1a) and (1b): every run through the census CLI under one freeze file.

(1a) live, dp_floor and dp_sabotage on 12001-12008, 900 ticks (the twin gets its own seed's live schedule).
(1b) the frozen-margin check on the same live runs, plus R0: a second live run on 12001 and 12002.
Reports, decides nothing. Safe to start again: a finished run is kept, a run under another freeze refuses.

  python docs/handoff/g6-dev-calibration-1226/run_dev.py FREEZE OUTDIR [--jobs 3]
"""

import argparse
import json
import os
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from snn_data_lake.instruments import sleep_pruner_census as spc

p = argparse.ArgumentParser()
p.add_argument("freeze", type=Path)
p.add_argument("out", type=Path)
p.add_argument("--jobs", type=int, default=3)
p.add_argument("--seeds", type=int, nargs="+", default=list(range(12001, 12009)))
p.add_argument("--ticks", type=int, default=spc.TICKS)
a = p.parse_args()
a.out.mkdir(parents=True, exist_ok=True)
frozen = json.loads(a.freeze.read_text(encoding="utf-8"))


hosts = set()


def load(path, seed, arm):
    rec = json.loads(path.read_text(encoding="utf-8"))
    pin = rec.pop("landing_pin")
    if (rec["seed"], rec["arm"], rec["ticks"]) != (seed, arm, a.ticks):
        raise SystemExit(f"{path} is not seed {seed}, arm {arm}, {a.ticks} ticks: refused")
    if any(pin[k] != frozen[k] for k in spc.FREEZE_KEYS):
        raise SystemExit(f"{path} ran under another freeze: void")
    hosts.add((pin["python"], pin["torch"], pin["machine"]))
    return spc.ArmRun(**rec)


def run(seed, arm, name=None):
    path = a.out / f"{name or arm}_{seed}.json"
    if not path.exists():
        part = path.with_suffix(".part")
        cmd = [sys.executable, "-m", "snn_data_lake.instruments.sleep_pruner_census"]
        cmd += ["--arm", str(seed), arm, "--ticks", str(a.ticks), "--out", str(part)]
        cmd += ["--pinned", str(a.freeze)]
        if arm in spc.SABOTAGE_OF:
            sched = a.out / f"schedule_{seed}.json"
            live = load(a.out / f"live_{seed}.json", seed, "live")
            sched.write_text(json.dumps(spc.schedule_of(live, spc.SABOTAGE_OF[arm])))
            cmd += ["--schedule", str(sched)]
        env = dict(os.environ, NORD_HOME=tempfile.mkdtemp(), SNDL_LIVE_HOME_GUARD="1")
        subprocess.run(cmd, check=True, env=env)
        part.replace(path)
        print("done", path.name, flush=True)
    return load(path, seed, arm)


with ThreadPoolExecutor(a.jobs) as pool:
    live = dict(zip(a.seeds, pool.map(lambda s: run(s, "live"), a.seeds), strict=True))
    twin = pool.map(lambda s: run(s, "dp_sabotage"), a.seeds)
    floor = pool.map(lambda s: run(s, "dp_floor"), a.seeds)
    again = pool.map(lambda s: run(s, "live", "repeat"), a.seeds[:2])
    twin, floor = (dict(zip(a.seeds, r, strict=True)) for r in (twin, floor))
    again = dict(zip(a.seeds[:2], again, strict=True))

out = spc.dev_calibration(live, floor=floor, repeats=again)
out["p_dp_floor"] = {s: spc.outcome(r, "P-DP") for s, r in floor.items()}
out["p_dp_sabotage"] = {s: spc.outcome(r, "P-DP") for s, r in twin.items()}
out["sabotage_shortfall"] = {s: r.sabotage_shortfall for s, r in twin.items()}
out["freeze"] = frozen
out["hosts"] = sorted(hosts)  # one row unless Python, torch or the machine changed between runs
out["omp_num_threads"] = os.environ.get("OMP_NUM_THREADS")
out["script_commit"] = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
(a.out / "result.json").write_text(json.dumps(out, indent=1, sort_keys=True), encoding="utf-8")
print(json.dumps(out, indent=1, sort_keys=True))
