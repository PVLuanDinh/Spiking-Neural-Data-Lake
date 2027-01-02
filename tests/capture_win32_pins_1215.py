"""Print, as one JSON dict, the values the win32 pin tests compare that c2_pins.txt (Luan's PC,
fd7255c2a, key win32|native:23899e6d3eb6) did not print in full (2026-12-15, refit_seed, oracle
fix row step 3). Read-only: it runs each test's own fixture/helper and writes nothing to the repo.

  python tests/capture_win32_pins_1215.py > OUT.json        (Windows: python tests\\capture_...)

Keys:
- platform_key: trace_compare.platform_key() (the pins below go under it)
- multi_problem_port: GOLDEN, GOLDEN_AT_FIXTURE_DENSITY, GOLDEN_AT_FIXTURE_DENSITY_PRE_H,
  GOLDEN_PRE_H, GOLDEN_PRE_TRACE (test_multi_problem_port's four failing tests; the 2b flag_on
  test compares GOLDEN too)
- multi_problem_port_2b: flag-on digest and whether the flag-on trace equals the flag-off one
- full_history_flag_off: the six FLAG_OFF_PINS shas (a cross-check: c2_pins.txt printed them)
- phase_b_sine_entry: a dated phase_b_sine_exceptions.json entry for this host (the c2 failure
  text truncates the deviation list and does not print the CRT or numpy version)
"""

import datetime
import gc
import hashlib
import json
import os
import pathlib
import sys
import tempfile

_ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path[:0] = [str(_ROOT / "src"), str(_ROOT / "tests"), str(_ROOT)]

import pytest  # noqa: E402

LANE = "fd7255c2a621faaba1cb1e6452717d9cd5713824"


def _fresh_home():
    """A private NORD_HOME per capture, as tests/conftest.py's _hermetic_home gives each test."""
    d = tempfile.mkdtemp(prefix="capture_1215_")
    os.makedirs(os.path.join(d, "nord_home"), exist_ok=True)
    os.environ["NORD_HOME"] = os.path.join(d, "nord_home")


def _digest(trace):
    return hashlib.sha256(trace.encode()).hexdigest()


def multi_problem_port():
    import test_g9_posed_actor
    import test_multi_problem_port as mp

    out = {}
    _fresh_home()
    out["GOLDEN"] = _digest(mp._trace())
    with pytest.MonkeyPatch.context() as m:
        _fresh_home()
        mp._pre_trace(m)
        out["GOLDEN_PRE_TRACE"] = _digest(mp._trace())
        _fresh_home()
        mp._pre_h_read(m)
        out["GOLDEN_PRE_H"] = _digest(mp._trace())
    with pytest.MonkeyPatch.context() as m:
        m.setattr(test_g9_posed_actor, "DENSITY_FIXTURE_PER_MM2", 2.7e4)
        _fresh_home()
        mp._pre_trace(m)
        out["GOLDEN_AT_FIXTURE_DENSITY"] = _digest(mp._trace())
        _fresh_home()
        mp._pre_h_read(m)
        out["GOLDEN_AT_FIXTURE_DENSITY_PRE_H"] = _digest(mp._trace())
    gc.collect()
    return out


def multi_problem_port_2b():
    import test_multi_problem_port as mp
    import test_multi_problem_port_2b as p2
    from test_r2_replay_hydration import _private_brain

    _fresh_home()
    on = mp._trace(p2._port_brain)
    _fresh_home()
    off = mp._trace(_private_brain)
    gc.collect()
    return {"flag_on_digest": _digest(on), "flag_on_equals_flag_off": on == off}


def full_history_flag_off():
    import test_full_history_answer_ladder as fh

    from snn_data_lake.growth import ng_snn

    out = {}
    for eseed, signed in fh.FLAG_OFF_CASES:
        with pytest.MonkeyPatch.context() as m:
            _fresh_home()
            m.setattr(ng_snn, "STOP_RULE", "absolute")  # the rule FLAG_OFF_PINS were saved under
            out[f"{eseed}-{signed}"] = fh.flag_off_digest(eseed, signed, m)
    return out


def phase_b_sine_entry():
    import test_phase_b_scalar_reference as t

    gen = t.GENERATED["resonate"]
    dev = t._deviations(gen)
    return {
        "dated": datetime.date.today().isoformat(),
        "cites": f"lane {LANE} (win32 run c2_pins.txt found it)",
        "cause": "fixed libm sin values on this host's CRT (math.sin), against the stored inputs",
        "key": t._host_key(),
        "deviations": dev,
        "deviations_sha256": t._sha(dev),
        "sequence_sha256": t._sha(
            {lab: [float(x).hex() for x in gen[lab]] for lab in t.SINE_LABELS}
        ),
        "counts": {lab: sum(1 for d in dev if d[0] == lab) for lab in t.SINE_LABELS},
        "largest_abs_ulp": max((abs(d[2]) for d in dev), default=0),
    }


def main():
    from trace_compare import platform_key

    out = {"lane": LANE, "platform_key": platform_key(), "python": sys.version}
    for name, fn in (
        ("multi_problem_port", multi_problem_port),
        ("multi_problem_port_2b", multi_problem_port_2b),
        ("full_history_flag_off", full_history_flag_off),
        ("phase_b_sine_entry", phase_b_sine_entry),
    ):
        print(f"capturing {name} ...", file=sys.stderr, flush=True)
        try:
            out[name] = fn()
        except Exception as exc:  # report and go on: one broken section must not hide the rest
            out[name] = {"error": f"{type(exc).__name__}: {exc}"}
    print(json.dumps(out, indent=1, sort_keys=True))


if __name__ == "__main__":
    main()
