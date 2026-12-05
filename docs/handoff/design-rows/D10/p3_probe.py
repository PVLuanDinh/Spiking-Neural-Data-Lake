"""D10 PREREG section 3 P3 runtime-use check (D-351 method, adapted to the EVENT path).

Throwaway NORD_HOME (tempfile, via substrate.home.throwaway_home); make_brain(seed=0, persist=True);
800 tick() calls; bind ONE posed problem ('ii.xor', PILOT_PROBLEMS per PREREG A3) with the
test_g9_posed_actor _bind fixture; one learn_part_d_episode + one read_part_d_episode through the brain.
A sys+threading profiler counts calls into grown_code._drive, grown_code._apical_gain and
GrownReturnPort.context, plus reservoir/criticality_regulator.py (known positive #1). Known positive #2:
GrownReturnPort.context counted after the teach. Either zero -> VOID (instrument fault).
Also records the theta range of the bound units' birth rows and A/theta over each target's window.
Lives OUTSIDE the repo. Usage: python p3_probe.py <worktree> <out.json>
"""

import ctypes
import json
import math
import os
import statistics
import sys
import threading
import time

WT = sys.argv[1]
OUT = sys.argv[2]
PILOT_PROBLEMS = ("ii.xor", "ii.twin")
PROBLEM = "ii.xor"
TICKS = 800

sys.path[:0] = [os.path.join(WT, "src"), os.path.join(WT, "tests")]

import snn_data_lake  # noqa: E402

print("snn_data_lake.__file__ =", snn_data_lake.__file__, flush=True)
assert os.path.normcase(snn_data_lake.__file__).startswith(os.path.normcase(os.path.join(WT, "src")))

from snn_data_lake.substrate import home  # noqa: E402

COUNTS = {"_drive": 0, "_apical_gain": 0, "GrownReturnPort.context": 0, "criticality_regulator": 0}
_ENABLED = [True]


def _prof(frame, event, arg):
    if event != "call" or not _ENABLED[0]:
        return
    code = frame.f_code
    fn = code.co_filename
    if fn.endswith("grown_code.py"):
        name = code.co_name
        if name == "_drive":
            COUNTS["_drive"] += 1
        elif name == "_apical_gain":
            COUNTS["_apical_gain"] += 1
        elif name == "context" and code.co_qualname == "GrownReturnPort.context":
            COUNTS["GrownReturnPort.context"] += 1
    elif fn.endswith("criticality_regulator.py"):
        COUNTS["criticality_regulator"] += 1


def _peak_rss_mb():
    class PMC(ctypes.Structure):
        _fields_ = [
            ("cb", ctypes.c_ulong),
            ("PageFaultCount", ctypes.c_ulong),
            ("PeakWorkingSetSize", ctypes.c_size_t),
            ("WorkingSetSize", ctypes.c_size_t),
            ("QuotaPeakPagedPoolUsage", ctypes.c_size_t),
            ("QuotaPagedPoolUsage", ctypes.c_size_t),
            ("QuotaPeakNonPagedPoolUsage", ctypes.c_size_t),
            ("QuotaNonPagedPoolUsage", ctypes.c_size_t),
            ("PagefileUsage", ctypes.c_size_t),
            ("PeakPagefileUsage", ctypes.c_size_t),
        ]

    pmc = PMC()
    pmc.cb = ctypes.sizeof(PMC)
    k32 = ctypes.WinDLL("kernel32")
    psapi = ctypes.WinDLL("psapi")
    k32.GetCurrentProcess.restype = ctypes.c_void_p
    ok = psapi.GetProcessMemoryInfo(
        ctypes.c_void_p(k32.GetCurrentProcess()), ctypes.byref(pmc), pmc.cb
    )
    return pmc.PeakWorkingSetSize / 2**20 if ok else None


def main():
    t0 = time.perf_counter()
    phases = {}
    with home.throwaway_home() as private:
        home.require_isolated_home()
        sys.setprofile(_prof)
        threading.setprofile(_prof)
        try:
            from snn_data_lake.engine.brain import make_brain
            from snn_data_lake.growth import grown_code as gc
            from snn_data_lake.instruments.taught_problems import PROBLEMS

            assert PROBLEM in PILOT_PROBLEMS and PROBLEMS[PROBLEM] is PROBLEMS["ii.xor"]
            brain = make_brain(seed=0, persist=True)
            phases["after_make_brain"] = dict(COUNTS)
            for _ in range(TICKS):
                brain.tick()
            phases["after_ticks"] = dict(COUNTS)

            from test_g9_posed_actor import _bind, _episode

            ledger, factory, actor = _bind(brain)
            phases["after_bind"] = dict(COUNTS)
            episode = _episode()
            n_neurons = len(actor.reader.learner.neurons)
            brain.learn_part_d_episode(
                PROBLEM,
                episode,
                neuron_mask=[True] * n_neurons,
                return_mask=[True] * len(actor.port.rows),
                return_neutered=False,
            )
            phases["after_teach"] = dict(COUNTS)
            actor = brain._g9_actors[PROBLEM]
            from snn_data_lake.instruments.taught_problems import Turn

            # Reads are label-free (posed_source); masks as in test_g9_posed_actor.py:160-167.
            brain.read_part_d_episode(
                PROBLEM,
                tuple(Turn(t.text, t.role, None) for t in episode),
                neuron_mask=[False] * n_neurons,
                return_mask=[False] * len(actor.port.rows),
                return_neutered=False,
            )
            phases["after_read"] = dict(COUNTS)
        finally:
            sys.setprofile(None)
            threading.setprofile(None)
        actor = brain._g9_actors[PROBLEM]
        births = list(ledger.birth_records().values())
        thetas = sorted(float(r["threshold"]) for r in births)
        unit_thetas = sorted(float(u.threshold) for u in actor.units)
        tau = actor.reader.learner.tau
        aff = actor.port.context(actor.units, actor.clock)
        a_over_theta = {}
        for u in actor.units:
            a_max = max(
                (
                    sum(w * gc._psp(t - arrival, tau) for arrival, w in aff[u.unit_id])
                    for t in range(1, u.window + 1)
                ),
                default=0.0,
            )
            a_over_theta[str(u.unit_id)] = a_max / u.threshold
        weights = list(actor.port.weights)
        brain.close()
        del brain
    delta = {k: phases["after_read"][k] - phases["after_bind"][k] for k in COUNTS}
    teach_delta = {k: phases["after_teach"][k] - phases["after_bind"][k] for k in COUNTS}
    known = {
        "criticality_regulator_calls": phases["after_read"]["criticality_regulator"],
        "context_calls_after_teach": teach_delta["GrownReturnPort.context"],
    }
    void = [k for k, v in known.items() if v == 0]
    fault = [
        k for k in ("_drive", "_apical_gain") if delta[k] == 0
    ]  # zero after the teach = instrument fault
    result = {
        "schema": "d10.p3.v1",
        "worktree": WT,
        "snn_data_lake_file": snn_data_lake.__file__,
        "nord_home": str(private),
        "problem": PROBLEM,
        "ticks": TICKS,
        "phases": phases,
        "delta_bind_to_read": delta,
        "delta_bind_to_teach": teach_delta,
        "known_positives": known,
        "verdict": "VOID" if (void or fault) else "OK",
        "void_reasons": void + [f"{k} zero after teach" for k in fault],
        "theta_birth_rows": {
            "n": len(thetas),
            "min": thetas[0] if thetas else None,
            "median": statistics.median(thetas) if thetas else None,
            "max": thetas[-1] if thetas else None,
        },
        "theta_bound_units": unit_thetas,
        "birth_row_source": "test_g9_posed_actor._bind fixture (constructed GrownUnit theta=0.5), not organic growth",
        "a_over_theta_max_in_window": a_over_theta,
        "return_weights_after_read": {
            "min": min(weights),
            "max": max(weights),
            "nonzero": sum(1 for w in weights if w != 0.0),
            "n": len(weights),
        },
        "tanh_gain_at_max_a": {k: 1.0 + math.tanh(v) for k, v in a_over_theta.items()},
        "wall_s": round(time.perf_counter() - t0, 3),
        "peak_rss_mb": _peak_rss_mb(),
    }
    with open(OUT, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(result, fh, indent=1, sort_keys=True)
        fh.write("\n")
    print(json.dumps({k: result[k] for k in ("verdict", "known_positives", "delta_bind_to_read")}))
    return 0 if result["verdict"] == "OK" else 3


if __name__ == "__main__":
    sys.exit(main())
