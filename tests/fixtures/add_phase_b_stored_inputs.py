"""Phase B reference v1 -> v2 (dated 2026-12-11, C+D signed 16:40Z): ADD the resonate sine drives'
exact f64 inputs to the record. Nothing is re-recorded: spikes, finals and one-step rows are v1's.

  python -P tests/fixtures/add_phase_b_stored_inputs.py   # writes phase_b_scalar_reference_v2.json

Scope: the stored inputs serve tests/test_phase_b_scalar_reference.py only; nothing in the engine
reads input_hex.
"""

import importlib.util
import json
import pathlib
import platform
import subprocess
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
V1 = HERE / "phase_b_scalar_reference.json"
V2 = HERE / "phase_b_scalar_reference_v2.json"
SCHEMA_V2 = "d4.a23.scalar_reference.v2"
SINE_LABELS = ("sine5", "sine10", "sine15")
#: C+D 2026-12-11 16:46Z
LIMITS = (
    "the final-state check does not detect an isolated 1-ulp change at any single sample in the"
    " first 400 (rounding absorbs it); it guards systematic input changes, not single-sample noise"
)


def host():
    """The generating host: OS + libm fix `math.sin`'s last bit; the stack around it."""
    return {
        "sys_platform": sys.platform,
        "os": platform.platform(),
        "libc": list(platform.libc_ver()),
        "python": sys.version,
        "numpy": np.__version__,
    }


def main():
    spec = importlib.util.spec_from_file_location(
        "_a23_gen", HERE / "make_phase_b_scalar_reference.py"
    )
    gen = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(gen)  # drives() only; record() is never called (A23.2)
    doc = json.loads(V1.read_text())
    drives = gen.drives()["resonate"]
    for lab in SINE_LABELS:
        doc["owners"]["resonate"]["drives"][lab]["input_hex"] = [
            float(c).hex() for c in drives[lab]
        ]
    sha = subprocess.run(
        ["git", "rev-parse", "HEAD"], capture_output=True, text=True, cwd=HERE, check=True
    ).stdout.strip()
    doc["schema"] = SCHEMA_V2
    doc["stored_inputs"] = {
        "labels": ["resonate/" + lab for lab in SINE_LABELS],
        "host": host(),
        "generated_on_commit": sha,
        "scope": "reference test only; nothing in the engine reads input_hex",
        "limits": LIMITS,
    }
    V2.write_text(json.dumps(doc, indent=1) + "\n")
    print(f"wrote {V2.name} at {sha[:9]} on {sys.platform} {platform.libc_ver()}")


if __name__ == "__main__":
    main()
