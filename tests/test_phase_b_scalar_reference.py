"""D4 A23: the scalar owners against the reference recorded BEFORE delegation (A23.2-A23.4)."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import pathlib

FIX = pathlib.Path(__file__).resolve().parent / "fixtures"
REF = json.loads((FIX / "phase_b_scalar_reference.json").read_text())


def _gen():
    spec = importlib.util.spec_from_file_location(
        "_a23_gen", FIX / "make_phase_b_scalar_reference.py"
    )
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_record_names_its_unchanged_generator():
    sha = hashlib.sha256((FIX / "make_phase_b_scalar_reference.py").read_bytes()).hexdigest()[:12]
    assert REF["generator_sha12"] == sha and REF["schema"] == "d4.a23.scalar_reference.v1"


def test_scalar_owners_reproduce_the_record_exactly():
    """The owners as they run now give the recorded spike steps and final states, bit for bit."""
    gen = _gen()
    assert gen.record() == REF["owners"]
