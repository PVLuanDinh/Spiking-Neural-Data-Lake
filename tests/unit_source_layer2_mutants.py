"""A's condition on layer 2 (2026-12-07 12:59Z): each layer 2 red bites under its mutant.
Report-only. Each mutant is patched in-process, its red is called, and the red must FAIL
(AssertionError); the unmutated red must pass. One line per mutant.

Usage: PYTHONPATH=src:tests python tests/unit_source_layer2_mutants.py
"""

import json

import numpy as np
import test_unit_output_path as t

from snn_data_lake.growth import growth_loop as gl
from snn_data_lake.readout import posed_problem as pp


def _no_g(y, c, rows, deltas):
    return float(np.asarray(y, float) @ np.asarray(deltas, float))


def _no_delta(y, c, rows, deltas):
    return float(np.asarray(y, float) @ (np.asarray(rows, float) @ np.asarray(c, float)))


MUTANTS = [
    ("drop G term", "witness_lagrangian", _no_g, t.test_r_witness_d_g_only_nonzero),
    ("drop delta term", "witness_lagrangian", _no_delta, t.test_r_witness_d_delta_only_nonzero),
    (
        "flip sign of y",
        "witness_sensitivity",
        lambda y, c, base, probe, f=gl.witness_sensitivity: f([-v for v in y], c, base, probe),
        t.test_r_witness_d_matches_finite_difference_two_lines,
    ),
    ("skip rollback", "rollback", lambda self, snap: None, t.test_r_witness_column_restores_actor),
]


def bites(red, owner, name, mutant):
    orig = getattr(owner, name)
    setattr(owner, name, mutant)
    try:
        red()
    except AssertionError:
        return True
    finally:
        setattr(owner, name, orig)
    return False


def main():
    for label, name, mutant, red in MUTANTS:
        owner = pp.PosedActor if name == "rollback" else gl
        red()  # unmutated passes
        print(
            json.dumps(
                {"mutant": label, "red": red.__name__, "bites": bites(red, owner, name, mutant)}
            )
        )


if __name__ == "__main__":
    main()
