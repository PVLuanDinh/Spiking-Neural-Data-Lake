"""Platform-keyed byte pins and the cross-platform trace compare (pin rule, A+B 2026-12-06 05:34Z).

- `platform_key()`: OS + native build (the build-input fingerprint native_build recorded for these
  exact bytes, else the module's sha256 prefix) + BLAS name/version. A byte pin is a value of
  ONE key; Luan's machine is the authority; an unknown key FAILS (`keyed_pin`), never skips.
- `compare(a, b)`: two canonical JSON traces of one fixture from two machines. Structure and every
  DISCRETE leaf (anything not a Python float: answers, ids, clocks as journaled, spike times,
  firing sets, event order, solve state) must be exactly equal; FLOAT leaves are compared at a
  relative tolerance (default 1e-9). A discrete difference is a finding to explain, never absorbed.

CLI: PYTHONPATH=src:tests python tests/trace_compare.py A.json B.json
"""

import hashlib
import json
import sys
from pathlib import Path


def platform_key():
    import numpy

    import snn_data_lake

    pkg = Path(snn_data_lake.__file__).parent
    native = sorted(p for p in pkg.glob("_native*") if p.name != "_native.build.json")
    if len(native) != 1:
        raise AssertionError(f"exactly one compiled _native module is required, found {native}")
    blas = numpy.show_config(mode="dicts")["Build Dependencies"]["blas"]
    blas = f"blas:{blas['name']} {blas['version']}"
    full = hashlib.sha256(native[0].read_bytes()).hexdigest()
    # 2026-12-16 (A+B): key on the build's INPUTS (infra/native_build.build_fp) when the sidecar
    # native_build wrote names exactly these bytes; otherwise on the bytes, as before
    side = pkg / "_native.build.json"
    if side.exists():
        meta = json.loads(side.read_text(encoding="utf-8"))
        if meta.get("pyd") == native[0].name and meta.get("pyd_sha256") == full:
            return f"{sys.platform}|build:{meta['build_fp'][:12]}|{blas}"
    return f"{sys.platform}|native:{full[:12]}|{blas}"


def keyed_pin(pins, name):
    """The pin `name` for this platform; an unknown platform fails and names its key."""
    key = platform_key()
    if key not in pins:
        raise AssertionError(
            f"no {name} pin for platform {key!r}: record this platform's value (pin rule: Luan's "
            f"machine is the authority; keys present: {sorted(pins)})"
        )
    return pins[key][name]


def leaf_diff(a, b, path=""):
    """Every differing leaf of two JSON trees: (path, a, b). A key-set or length difference is one
    entry at that node (structure)."""
    out = []
    if isinstance(a, dict) and isinstance(b, dict):
        if set(a) != set(b):
            return [(path, sorted(a), sorted(b))]
        for k in sorted(a):
            out += leaf_diff(a[k], b[k], f"{path}/{k}")
    elif isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b):
            return [(path, len(a), len(b))]
        for i, (x, y) in enumerate(zip(a, b, strict=True)):
            out += leaf_diff(x, y, f"{path}[{i}]")
    elif type(a) is not type(b) or a != b:
        out.append((path, a, b))
    return out


def compare(a, b, rel=1e-9):
    """{"discrete": [...], "float_over": [...], "float_within": n, "first": path or None}."""
    found = {"discrete": [], "float_over": [], "float_within": 0, "first": None}
    for path, x, y in leaf_diff(a, b):
        found["first"] = found["first"] or path
        if type(x) is float and type(y) is float:
            if abs(x - y) <= rel * max(abs(x), abs(y)):
                found["float_within"] += 1
            else:
                found["float_over"].append((path, x, y))
        else:
            found["discrete"].append((path, x, y))
    return found


if __name__ == "__main__":
    a, b = (json.loads(Path(p).read_text(encoding="utf-8")) for p in sys.argv[1:3])
    result = compare(a, b)
    print(json.dumps(result, indent=1, default=repr))
    sys.exit(1 if result["discrete"] or result["float_over"] else 0)
