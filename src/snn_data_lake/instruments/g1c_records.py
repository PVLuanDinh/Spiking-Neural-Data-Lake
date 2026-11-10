# distinct-from: gates/null_scale_gate.py -- the gate PARSES and checks record lines; this only WRITES G1C-NEW's lines in the gate's literal form (its tests run every line through the real parsers)
"""G1C-NEW record-line writers (PREREG-NEW.md section 9, frozen sha256 aa03d0f7...8663).

Every line is written BARE (no backticks, emphasis, fence or blockquote marker, no trailing period, no tail) so the
gate's RECORD_RE reads it. A fresh null always writes `retest=PENDING since <40-hex>`; the one allowed rewrite is
PENDING to `REF:<evidence path>#g1c-new-carried-state` after a 10 x N unit re-test. RUN-RECORD and GATE2-DRAW use
prefixes the gate does not read, so they can never be mistaken for a null.
"""

import math
import re

METHOD = "g1c-new-carried-state"
EVIDENCE_PATH = "specs/022-unified-brain-arc/evidence/g1c-new-carried-state.md"
N_UNITS = 256
SCALE_FACTOR = 10
CARRIED_TICKS, SETTLED_TICKS_PER_PERCEPT, PERCEPTS = 800, 72, 100
RUN_DISPOSITIONS = ("INCONCLUSIVE", "STOP", "PASS", "VOID")
GATE2_REDS = (
    "red-a",
    "red-b",
    "oracle (TAG 242)",
    "oracle-control (TAG 202)",
    "gate1-control (TAG 101)",
    "gate1-red",
)
_SHA40 = re.compile(r"[0-9a-f]{40}")
_SHA12 = re.compile(r"[0-9a-f]{12}")


def _mde(mde: float) -> str:
    if not math.isfinite(mde) or mde <= 0:
        raise ValueError(f"mde must be a finite positive number, got {mde!r}")
    return f"{mde:.5f}"


def _units(units: int) -> int:
    if not isinstance(units, int) or isinstance(units, bool) or units < 1:
        raise ValueError(f"units must be an integer >= 1, got {units!r}")
    return units


def null_record(*, units: int, mde: float, since: str) -> str:
    """The NULL-RECORD with retest=PENDING since <the arc's base commit, 40 lowercase hex>."""
    if not _SHA40.fullmatch(since):
        raise ValueError("since must be a 40-hex lowercase commit sha")
    return (
        f"NULL-RECORD: {METHOD} | units={_units(units)} | ticks={CARRIED_TICKS} | seeds=1 | "
        f"mde={_mde(mde)} | retest=PENDING since {since}"
    )


def null_record_ref(*, units: int, mde: float) -> str:
    """The PENDING-to-REF rewrite, valid only after a RETEST-RECORD for the method exists."""
    return (
        f"NULL-RECORD: {METHOD} | units={_units(units)} | ticks={CARRIED_TICKS} | seeds=1 | "
        f"mde={_mde(mde)} | retest=REF:{EVIDENCE_PATH}#{METHOD}"
    )


def null_detail(
    *,
    n_used: int,
    l_ir: int,
    l_ir_driven: int,
    l_ir_eff: int,
    sd_pilot: float,
    start_state: str,
    gate1: str,
    harm_fired: bool,
) -> str:
    """The separate NULL-DETAIL line (the gate's NULL-RECORD parser refuses a tail, so nothing is appended there)."""
    if not 1 <= n_used <= 26:
        raise ValueError("recordings used must be 1..26")
    return (
        f"NULL-DETAIL: recordings used = {n_used} (<= 26); planning-SD mde 0.01002; L_IR {l_ir}, "
        f"L_IR_driven {l_ir_driven}, L_IR_eff {l_ir_eff}; SD_pilot {sd_pilot}; start_state {start_state}; "
        f"Gate 1 {gate1}; harm reading {'fired' if harm_fired else 'not fired'}; Carried ticks per "
        f"recording {CARRIED_TICKS}, Settled {SETTLED_TICKS_PER_PERCEPT} ticks per percept x {PERCEPTS} = "
        f"{SETTLED_TICKS_PER_PERCEPT * PERCEPTS:,}"
    )


def retest_record(*, units: int, result: str) -> str:
    """The 10 x N unit re-test's record; of= is the evidence file's own repo path."""
    if _units(units) < SCALE_FACTOR * N_UNITS:
        raise ValueError(f"the re-test needs units >= {SCALE_FACTOR} x {N_UNITS}")
    if result not in ("null", "charges"):
        raise ValueError("result must be null or charges")
    return f"RETEST-RECORD: {METHOD} | axis=units | units={units} | result={result} | of={EVIDENCE_PATH}"


def run_record(disposition: str, fields: str) -> str:
    """Every other terminal disposition; never NULL-RECORD (a null writes its own record)."""
    if disposition not in RUN_DISPOSITIONS:
        raise ValueError(f"disposition must be one of {RUN_DISPOSITIONS}")
    return f"RUN-RECORD: {disposition} | {fields}"


def gate2_draw(red: str, *, tag: int, sha12: str, lag: int | None, reading: str, t: float) -> str:
    if red not in GATE2_REDS:
        raise ValueError(f"red must be one of {GATE2_REDS}")
    if not _SHA12.fullmatch(sha12):
        raise ValueError("sha12 must be 12 lowercase hex")
    if reading not in ("MET", "NOT MET"):
        raise ValueError("reading must be MET or NOT MET")
    return f"GATE2-DRAW: {red} | tag={tag} | sha={sha12} | L={'n/a' if lag is None else lag} | reading={reading} | t={t}"


def main() -> int:
    """Brain-free self-check: the writers refuse what the gate would refuse."""
    since = "0" * 40
    assert null_record(units=256, mde=0.01002, since=since).endswith(f"PENDING since {since}")
    assert (
        gate2_draw("red-a", tag=222, sha12="0" * 12, lag=None, reading="NOT MET", t=0.5).count(
            " | "
        )
        == 5
    )
    for bad in (
        lambda: null_record(units=0, mde=0.01, since=since),
        lambda: run_record("NULL", "x"),
    ):
        try:
            bad()
        except ValueError:
            continue
        raise AssertionError("a writer accepted a bad input")
    print(
        "g1c_records: the writers emit bare gate-literal lines and refuse bad shas, units and dispositions OK"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
