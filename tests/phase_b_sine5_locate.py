"""Dev tool (C's step 1, 2026-12-11): where does resonate/sine5's last-bit final-state difference
come from on win32 -- the generated sine INPUT or the UPDATE? Read-only; writes one JSON.

  python -P tests/phase_b_sine5_locate.py OUT.json [OTHER_PLATFORM.json]

Records sys.platform, the hex of every input sample, and the hex state (v, y) after every step.
With a second file it prints the first input index and first state step that differ."""

import json
import pathlib
import sys

sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1] / p) for p in ("src", "tests")]

import numpy as np  # noqa: E402
import test_phase_b_scalar_reference as t  # noqa: E402


def capture():
    owner = t._owners()["resonate"]
    drive = t.DRIVES["resonate"]["sine5"]
    arr = {f: np.array([0.0], np.float64) for f in owner.fields}
    arr.setdefault("v", np.zeros(1, np.float64))
    states = []
    for c in drive:
        owner.step(arr, c)
        states.append([float(x).hex() for x in owner.state(arr)])
    return {
        "platform": sys.platform,
        "numpy": np.__version__,
        "python": sys.version,
        "inputs": [float(c).hex() for c in drive],
        "states": states,
        "final_record": t.REF["owners"]["resonate"]["drives"]["sine5"]["final"],
    }


def first_diff(a, b):
    return next((i for i, (x, y) in enumerate(zip(a, b, strict=True)) if x != y), None)


if __name__ == "__main__":
    me = capture()
    pathlib.Path(sys.argv[1]).write_text(json.dumps(me))
    print("final", me["states"][-1], "record", me["final_record"])
    if len(sys.argv) > 2:
        other = json.loads(pathlib.Path(sys.argv[2]).read_text())
        i, s = first_diff(me["inputs"], other["inputs"]), first_diff(me["states"], other["states"])
        print(json.dumps({"vs": other["platform"], "first_input_diff": i, "first_state_diff": s}))
        if i is not None:
            print("input", i, me["inputs"][i], other["inputs"][i])
        if s is not None:
            print("state", s, me["states"][s], other["states"][s], "input there", me["inputs"][s])
