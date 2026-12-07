"""A+B 13:28Z (A cond. 5, B cond. 3): the gated_v1 red bites under each gate mutant. Report-only.
Each mutant edits the one GATE line of growth_loop.trace_train in a copy of the module, and the
detector red must then fail; the unmutated red passes. One line per mutant.

Usage: PYTHONPATH=src:tests python tests/unit_source_gate_mutants.py
"""

import importlib.util
import json

import test_unit_source_row as t

from snn_data_lake.growth import growth_loop as gl

GATE = "(L < 0 and t is None) or (L > 0 and t is not None)  # GATE: silent / fires"
MUTANTS = {
    "remove 'only while silent'": "(L < 0) or (L > 0 and t is not None)  # GATE: silent / fires",
    "remove 'only when firing'": "(L < 0 and t is None) or (L > 0)  # GATE: silent / fires",
}


def mutated(line):
    src = open(gl.__file__).read()
    assert src.count(GATE) == 1
    spec = importlib.util.spec_from_loader("growth_loop_mutant", loader=None)
    mod = importlib.util.module_from_spec(spec)
    mod.__dict__["__file__"] = gl.__file__
    exec(compile(src.replace(GATE, line), gl.__file__, "exec"), mod.__dict__)
    return mod.trace_train


def ok(trace_train):
    got = t.gated_detectors(trace_train)
    return got == {k: ([k], 0) for k in got}, got


def main():
    assert ok(gl.trace_train)[0]
    for name, line in MUTANTS.items():
        passed, got = ok(mutated(line))
        print(json.dumps({"mutant": name, "red_fails": not passed, "detectors": got}))


if __name__ == "__main__":
    main()
