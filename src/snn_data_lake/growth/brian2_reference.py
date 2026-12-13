"""Child-only Brian2 reference runner for ``growth/brian2_backend.py``.

Kept apart from the backend so the child imports brian2 + numpy only: the backend module imports
torch at top level, and every reference call starts one of these children.
"""

from __future__ import annotations

import json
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


if __name__ == "__main__":
    if len(sys.argv) == 2 and sys.argv[1] == "--reference-trace":
        print("BRIAN2_RESULT=" + json.dumps(_run_reference_child(json.loads(sys.stdin.read()))))
