"""Child-only Brian2 reference runner for ``growth/brian2_backend.py``.

Kept apart from the backend so the child imports brian2 + numpy only: the backend module imports
torch at top level, and every reference call starts one of these children.
"""

from __future__ import annotations

import json
import subprocess
import sys
import time

import numpy as np


def _run_reference_child(payload) -> dict:
    """Child-only Brian2 runner. Never call this in the long-lived brain process."""

    # TEST-ONLY payload field; never alters the Brian2 model or schedule.
    if "sleep_s" in payload:
        time.sleep(payload["sleep_s"])
    import brian2 as b2

    currents = np.asarray(payload["currents"], dtype=np.float64)
    previous = np.asarray(payload["membrane"], dtype=np.float64)
    shape = previous.shape
    flat_currents = currents.reshape(currents.shape[0], -1)
    previous = previous.reshape(-1)
    reset_mechanism = payload["reset_mechanism"]
    clock = b2.Clock(dt=1 * b2.ms)
    group = b2.NeuronGroup(
        previous.size,
        """
        v : 1
        drive : 1
        decay : 1 (constant)
        threshold_value : 1 (constant)
        """,
        threshold="v >= threshold_value",
        reset=(
            "v -= threshold_value"
            if reset_mechanism == "subtract"
            else "v = 0"
            if reset_mechanism == "zero"
            else ""
        ),
        clock=clock,
    )
    group.v = previous
    group.decay = float(np.clip(payload["beta"], 0.0, 1.0))
    group.threshold_value = float(payload["threshold"])
    step = group.run_regularly("v = decay * v + drive", dt=clock.dt, when="groups")
    monitor = b2.SpikeMonitor(group)
    network = b2.Network(group, step, monitor)

    old_target = b2.prefs.codegen.target
    spike_trace = []
    membrane_trace = []
    previous_counts = np.zeros(previous.size, dtype=np.int64)
    try:
        b2.prefs.codegen.target = "numpy"
        for current in flat_currents:
            group.drive = current
            network.run(clock.dt)
            counts = np.asarray(monitor.count).copy()
            spike_trace.append((counts > previous_counts).astype(np.float64).reshape(shape))
            membrane_trace.append(np.asarray(group.v[:]).reshape(shape).copy())
            previous_counts = counts
    finally:
        b2.prefs.codegen.target = old_target
    try:
        import psutil
    except ImportError:
        peak_working_set = "ABSENT"
    else:
        peak_working_set = getattr(psutil.Process().memory_info(), "peak_wset", "ABSENT")
    if sys.platform == "linux":
        import resource

        # psutil exposes peak_wset on Windows only; Linux reports this child's peak RSS (KiB -> bytes).
        peak_working_set = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss * 1024
    return {
        "spikes": np.asarray(spike_trace).tolist(),
        "membranes": np.asarray(membrane_trace).tolist(),
        "version": b2.__version__,
        "peak_working_set_bytes": peak_working_set,
    }


def main() -> int:
    """Bare self-check (run_selfchecks): one neuron through Brian2 against the LIF recurrence
    v = beta*v + drive, spike and reset when v >= threshold, written out by hand. Both reset rules,
    so a swapped or dropped reset is a red. Brian2 runs in a child process (as in brian2_backend):
    importing it here would turn the GIL on for the whole self-check sweep."""
    currents = [0.6, 0.6, 0.6, 0.0]
    for reset in ("subtract", "zero"):
        payload = {
            "currents": [[c] for c in currents],
            "membrane": [0.0],
            "beta": 0.5,
            "threshold": 1.0,
            "reset_mechanism": reset,
        }
        child = subprocess.run(
            [sys.executable, "-m", "snn_data_lake.growth.brian2_reference", "--reference-trace"],
            input=json.dumps(payload),
            text=True,
            capture_output=True,
            check=True,
            timeout=300,
        )
        marker = "BRIAN2_RESULT="
        got = json.loads(
            next(line for line in child.stdout.splitlines() if line.startswith(marker))[
                len(marker) :
            ]
        )
        v, spikes, mems = 0.0, [], []
        for c in currents:
            v = 0.5 * v + c
            fired = v >= 1.0
            if fired:
                v = v - 1.0 if reset == "subtract" else 0.0
            spikes.append(float(fired))
            mems.append(v)
        assert [s[0] for s in got["spikes"]] == spikes == [0.0, 0.0, 1.0, 0.0], (
            reset,
            got["spikes"],
        )
        assert all(abs(m[0] - e) < 1e-12 for m, e in zip(got["membranes"], mems, strict=True)), (
            reset,
            got["membranes"],
            mems,
        )
    print(
        "brian2_reference self-check OK: Brian2 child == hand LIF recurrence (subtract and zero reset)"
    )
    return 0


if __name__ == "__main__":
    if len(sys.argv) == 2 and sys.argv[1] == "--reference-trace":
        print("BRIAN2_RESULT=" + json.dumps(_run_reference_child(json.loads(sys.stdin.read()))))
    else:
        raise SystemExit(main())
