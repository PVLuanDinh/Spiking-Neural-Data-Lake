"""The A-level EXAMINEE process (A0/A1 pre-registration section 6, R3): the brain's side of a sealed ARC read.

It is handed stripped task JSON on stdin (demos and test inputs only, opaque ids) and answers each task through the
grid interface with learning only on that task's own demos (re-cut N-1). It never imports the generator or the
scorer, never sees a test output, and calls only the grid answer path, never a chat or reasoning-cortex path (N-6).

  stdin : one JSON line {"arm": "reservoir"|"percept",
                         "source": {"pool_seed": int} | {"brain_home": str, "brain_seed": int},
                         "tasks": [{"id", "train": [{"input","output"}], "test": [{"input"}]}]}
  stdout: one JSON line {"results": {id: [result per test input]}, "interface": {...},
           "state": {"before", "after"} on a brain_home (red (h)), null on a pool_seed}

`pool_seed` = development form: a fresh `make_reservoir(seed)` copy per task through the module-level
`grid_answer.answer_grid_task` (runs on the cloud's GIL build, where `Brain()` refuses). `brain_home` = the counted
form: `make_brain(seed=brain_seed)` on that scratch home, `Brain.answer_grid_task(..., carry=False)` (the CLEAN read).
"""

import copy
import hashlib
import inspect
import json
import os
import sys
from pathlib import Path

ARMS = ("reservoir", "percept", "phi", "frame")
SEALED = ("snn_data_lake.instruments.arc_task_gen", "snn_data_lake.instruments.arc_alevel_run")


def interface_identity():
    """Blob sha of readout/grid_answer.py (git's form) and sha256 of Brain.answer_grid_task's source."""
    from snn_data_lake.readout import grid_answer

    data = Path(grid_answer.__file__).read_bytes()
    blob = hashlib.sha1(b"blob %d\0" % len(data) + data).hexdigest()
    try:
        from snn_data_lake.engine.brain import Brain

        method = hashlib.sha256(inspect.getsource(Brain.answer_grid_task).encode()).hexdigest()
    except Exception as exc:  # the method is recorded as missing, never guessed
        method = f"unavailable: {type(exc).__name__}"
    return {"grid_answer_blob": blob, "answer_grid_task_sha256": method}


def _jsonable(r):
    out = dict(r)
    if "shape" in out:
        out["shape"] = list(out["shape"])
    return out


def brain_state(brain):
    """Red (h), prereg section 6: the R7 tuple (test_grid_answer.py). `_grid_percepts` is left out: it is the one
    counter a read may move. The runner hashes the home's files itself, around this whole process."""
    res = brain.reservoir
    return repr((res.fingerprint(), res.count, brain._reservoir_ticks, brain._reservoir_fp))


def answer(job):
    leaked = [m for m in SEALED if m in sys.modules]
    if leaked:  # red (d) at run time: the scorer side must never share the examinee's process
        raise SystemExit(f"REFUSED: sealed modules imported: {leaked}")
    arm = job["arm"]
    if arm not in ARMS:
        raise SystemExit(f"REFUSED: arm {arm!r}")
    src = job["source"]
    import torch

    torch.set_num_threads(1)  # prereg section 6: one thread, so A0.4 compares like with like
    from snn_data_lake.readout import grid_answer

    results, state = {}, None
    if "pool_seed" in src:
        from snn_data_lake.engine.brain import make_reservoir

        base = make_reservoir(int(src["pool_seed"]))
        for t in job["tasks"]:
            demos = [(d["input"], d["output"]) for d in t["train"]]
            tests = [x["input"] for x in t["test"]]
            pool = None if arm in ("percept", "frame") else copy.deepcopy(base)
            res, _frames = grid_answer.answer_grid_task(pool, demos, tests, arm)
            results[t["id"]] = [_jsonable(r) for r in res]
    elif "brain_home" in src:
        home = Path(src["brain_home"]).resolve()
        if os.environ.get("NORD_HOME") and Path(os.environ["NORD_HOME"]).resolve() != home:
            raise SystemExit("REFUSED: NORD_HOME is not the job's scratch home")
        if os.environ.get("SNDL_LIVE_HOME_GUARD") != "1":
            raise SystemExit("REFUSED: SNDL_LIVE_HOME_GUARD=1 is required")
        from snn_data_lake.engine.brain import make_brain

        brain = make_brain(seed=int(src["brain_seed"]), persist=False)
        # The CLEAN guarantee is persist=False (no held set is restored) plus carry=False below (nothing
        # becomes held during the sitting); this is a tripwire for a change to either (re-cut section 21).
        if getattr(brain, "_grid_held", None) is not None:
            raise SystemExit("REFUSED: CLEAN read on a brain that holds grid readers")
        before = brain_state(brain)
        for t in job["tasks"]:
            demos = [(d["input"], d["output"]) for d in t["train"]]
            tests = [x["input"] for x in t["test"]]
            res = brain.answer_grid_task(demos, tests, arm=arm, carry=False)
            results[t["id"]] = [_jsonable(r) for r in res]
        state = {"before": before, "after": brain_state(brain)}
    else:
        raise SystemExit("REFUSED: source must be pool_seed or brain_home")
    return {"results": results, "interface": interface_identity(), "state": state}


def selfcheck():
    """Red (h)'s state reading on a stand-in brain: a reservoir tick shows, a grid percept does not. No Brain."""
    from types import SimpleNamespace as NS

    res = NS(fingerprint=lambda: 7, count=0)
    brain = NS(reservoir=res, _reservoir_ticks=0, _reservoir_fp=None, _grid_percepts=0)
    first = brain_state(brain)
    brain._grid_percepts = 1
    assert brain_state(brain) == first
    brain._reservoir_ticks = 1
    assert brain_state(brain) != first
    print("arc_examinee OK: brain state reads the reservoir, not the percept counter")
    return 0


def main():
    if sys.argv[1:] != ["--job"]:  # the runner passes --job; a bare run is the self-check
        return selfcheck()
    job = json.loads(sys.stdin.readline())
    sys.stdout.write(json.dumps(answer(job)) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
