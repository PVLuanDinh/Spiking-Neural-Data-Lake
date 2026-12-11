"""Capture one dated exception entry for tests/fixtures/phase_b_sine_exceptions.json on THIS host
(C+D 2026-12-11 16:46Z). Read-only; writes one JSON file for review, never the fixture itself.

  python -P tests/phase_b_sine_exceptions_capture.py OUT.json LANE_SHA

The entry: key (sys_platform, CRT/libc version, Python build, numpy), the sorted
[label, sample, signed ulp delta] list against the stored inputs, its sha256, and the sha256 of
this host's full generated sine sequences."""

import datetime
import json
import pathlib
import sys

sys.path[:0] = [str(pathlib.Path(__file__).resolve().parents[1] / p) for p in ("src", "tests")]

import test_phase_b_scalar_reference as t  # noqa: E402

if __name__ == "__main__":
    gen = t.GENERATED["resonate"]
    dev = t._deviations(gen)
    entry = {
        "dated": datetime.date.today().isoformat(),
        "cites": f"lane {sys.argv[2]}",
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
    pathlib.Path(sys.argv[1]).write_text(json.dumps(entry, indent=1) + "\n")
    print(
        json.dumps({k: entry[k] for k in ("key", "counts", "largest_abs_ulp", "deviations_sha256")})
    )
