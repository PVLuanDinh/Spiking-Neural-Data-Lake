# distinct-from: gates/null_scale_gate.py -- the gate PARSES and checks record lines; this only WRITES G1C-NEW's lines in the gate's literal form and reuses the gate's own STATEMENT_RE to refuse text it would read as a deletion statement
"""G1C-NEW record-line writers (PREREG-NEW.md section 9, frozen sha256 555fe10d...20e8 (v26)).

Every line is written BARE (no backticks, emphasis, fence or blockquote marker, no trailing period, no tail) so
the gate's RECORD_RE reads it. A fresh null always writes `retest=PENDING since <40-hex>`; the one allowed
rewrite is PENDING to `REF:<evidence path>#g1c-new-carried-state`, valid only beside a RETEST-RECORD of at least
10 x the null's own units. RUN-RECORD and GATE2-DRAW use prefixes the gate does not read.

What the writers guarantee: the lines they emit parse in the real gate (tests/test_g1c_records.py runs every
form through parse_null / parse_retest / RECORD_RE / STATEMENT_RE), every FREE-TEXT field must be ONE printable-ASCII
line (str.splitlines(), which the gate uses, also splits on U+0085, U+2028, U+2029 and the \x0b-\x1e controls)
and refuses backtick, emphasis, quote marker, pipe, the words NULL-RECORD / RETEST-RECORD and any text the gate's
STATEMENT_RE reads, and ALL terminal records go through terminal_record(): a null writes a NULL-RECORD, every
other outcome one RUN-RECORD. What they do NOT guarantee: that the caller writes only one terminal record per
run (a run's record count is the campaign harness's to enforce, and the gate's R-UNRECORDED reads the file).
"""

import math
import re

from snn_data_lake.gates.null_scale_gate import STATEMENT_RE

METHOD = "g1c-new-carried-state"
EVIDENCE_PATH = "specs/022-unified-brain-arc/evidence/g1c-new-carried-state.md"
SCALE_FACTOR = 10
CARRIED_TICKS, SETTLED_TICKS_PER_PERCEPT, PERCEPTS = 800, 72, 100
RUN_DISPOSITIONS = (
    "INCONCLUSIVE",
    "INCONCLUSIVE-BY-INSTRUMENT",
    "STOP",
    "REFUSED",
    "PASS",
    "VOID",
)
START_STATES = ("dependent", "independent")
GATE1_READINGS = (
    "MET",
    "NOT MET with mde_obs <= delta_G1",
    "NOT MET with mde_obs > delta_G1",
    "NOT READ",
)
#: red label -> (its registered TAGs, whether the draw carries a plant lag L)
GATE2_REDS = {
    "red-a": ((222, 2222), False),
    "red-b": ((212, 2212), True),
    "oracle (TAG 242)": ((242,), True),
    "oracle-control (TAG 202)": ((202,), True),
    "gate1-control (TAG 101)": ((101,), False),
    "gate1-red": ((313, 1313), False),
}
_SHA40 = re.compile(r"[0-9a-f]{40}")
_SHA12 = re.compile(r"[0-9a-f]{12}")
# one printable ASCII line only: the gate reads files with str.splitlines(), which also splits on
# U+0085, U+2028, U+2029, \x0b, \x0c and \x1c-\x1e, so anything outside 0x20-0x7e is refused
_FORBIDDEN_CHARS = re.compile(r"[^\x20-\x7e]|[`*>|]")
_RECORD_WORDS = re.compile(r"(null|retest|run)-record", re.I)
_RETEST_LINE = re.compile(
    rf"RETEST-RECORD: {METHOD} \| axis=units \| units=([1-9][0-9]*) \| result=(null|charges) \| of={EVIDENCE_PATH}"
)


def _free_text(value: str, name: str) -> str:
    """A free-text field: one line, no markdown or table characters, no record words, no deletion statement."""
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{name} must be a non-empty string")
    if (
        _FORBIDDEN_CHARS.search(value)
        or len(value.splitlines()) != 1
        or _RECORD_WORDS.search(value)
    ):
        raise ValueError(
            f"{name} carries a character or record word that could smuggle a record: {value!r}"
        )
    if STATEMENT_RE.search(value):
        raise ValueError(f"{name} reads as a deletion statement to the null-scale gate: {value!r}")
    return value.strip()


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


def retest_record(*, units: int, null_units: int, result: str) -> str:
    """The 10 x N unit re-test's record, N = the NULL's own units; of= is the evidence file's own path."""
    if _units(units) < SCALE_FACTOR * _units(null_units):
        raise ValueError(
            f"the re-test needs units >= {SCALE_FACTOR} x the null's {null_units} units"
        )
    if result not in ("null", "charges"):
        raise ValueError("result must be null or charges")
    return f"RETEST-RECORD: {METHOD} | axis=units | units={units} | result={result} | of={EVIDENCE_PATH}"


def null_record_ref(*, units: int, mde: float, retest_line: str) -> str:
    """The PENDING-to-REF rewrite; refused unless retest_line is this method's RETEST-RECORD of >= 10 x units."""
    match = _RETEST_LINE.fullmatch(retest_line)
    if match is None or int(match.group(1)) < SCALE_FACTOR * _units(units):
        raise ValueError(
            "the REF rewrite needs this method's RETEST-RECORD of at least 10 x the null's units"
        )
    return (
        f"NULL-RECORD: {METHOD} | units={units} | ticks={CARRIED_TICKS} | seeds=1 | "
        f"mde={_mde(mde)} | retest=REF:{EVIDENCE_PATH}#{METHOD}"
    )


def _detail_fields(
    *,
    n_used: int,
    l_ir: int,
    l_ir_driven: int,
    l_ir_eff: int,
    sd_pilot: float,
    start_state: str,
    gate1: str,
    harm_fired: bool,
    min_n: int = 1,
) -> str:
    if not min_n <= n_used <= 26:
        raise ValueError(f"recordings used must be {min_n}..26")
    if start_state not in START_STATES:
        raise ValueError(f"start_state must be one of {START_STATES}")
    if gate1 not in GATE1_READINGS:
        raise ValueError(f"gate1 must be one of {GATE1_READINGS} (it words no cause)")
    for name, value in (("l_ir", l_ir), ("l_ir_driven", l_ir_driven), ("l_ir_eff", l_ir_eff)):
        if not isinstance(value, int) or isinstance(value, bool) or not 0 <= value <= 64:
            raise ValueError(f"{name} must be an integer 0..64")
    if not math.isfinite(sd_pilot) or sd_pilot < 0:
        raise ValueError("sd_pilot must be a finite non-negative number")
    return (
        f"recordings used = {n_used} (<= 26); planning-SD mde 0.01002; L_IR {l_ir}, "
        f"L_IR_driven {l_ir_driven}, L_IR_eff {l_ir_eff}; SD_pilot {sd_pilot:.5f}; start_state={start_state}; "
        f"Gate 1 {gate1}; harm reading {'fired' if harm_fired else 'not fired'}; Carried ticks per "
        f"recording {CARRIED_TICKS}, Settled {SETTLED_TICKS_PER_PERCEPT} ticks per percept x {PERCEPTS} = "
        f"{SETTLED_TICKS_PER_PERCEPT * PERCEPTS:,}"
    )


def null_detail(**fields) -> str:
    """The separate NULL-DETAIL line (the gate's NULL-RECORD parser refuses a tail, so nothing is appended there)."""
    return f"NULL-DETAIL: {_detail_fields(**fields)}"


def run_record(
    dispositions,
    *,
    detail: dict | None = None,
    reason: str | None = None,
    pool_ir_zero: bool = False,
) -> str:
    """ONE RUN-RECORD for every terminal outcome that is not a null; several conditions at once name all of them.

    The body is the NULL-DETAIL fields (detail=..., recordings used 0..26: a pilot STOP or a pre-datum
    refusal may have used none), a validated free-text reason, or both (`; reason=...`), plus the `pool_ir=0`
    slot when POOL-IR measured L_IR_eff = 0 (that is a field of the terminal record, not a record of its own)."""
    names = (dispositions,) if isinstance(dispositions, str) else tuple(dispositions)
    if not names or any(n not in RUN_DISPOSITIONS for n in names):
        raise ValueError(
            f"dispositions must be from {RUN_DISPOSITIONS}, a null writes a NULL-RECORD"
        )
    if detail is None and reason is None:
        raise ValueError("give detail (the NULL-DETAIL fields), a reason, or both")
    parts = []
    if detail is not None:
        parts.append(_detail_fields(**{**detail, "min_n": 0}))
    if reason is not None:
        parts.append(
            _free_text(reason, "reason")
            if detail is None
            else "reason=" + _free_text(reason, "reason")
        )
    body = "; ".join(parts)
    if pool_ir_zero:
        body += "; pool_ir=0"
    return f"RUN-RECORD: {'+'.join(names)} | {body}"


def terminal_record(outcome: str, **kwargs) -> str:
    """The ONE door for a run's terminal record: NULL -> NULL-RECORD, every other outcome -> one RUN-RECORD."""
    if outcome == "NULL":
        return null_record(**kwargs)
    if outcome in RUN_DISPOSITIONS:
        return run_record(outcome, **kwargs)
    raise ValueError(f"outcome must be NULL or one of {RUN_DISPOSITIONS}")


class TerminalRecorder:
    """ONE terminal record per run: the first write() returns it, every later write() is refused. The gate
    reads RUN-RECORD and NULL-RECORD in one file as separate lines and stays green on two, so the count has
    to be enforced where the record is made (the campaign harness holds one of these per run)."""

    def __init__(self) -> None:
        self.written: str | None = None

    def write(self, outcome: str, **kwargs) -> str:
        if self.written is not None:
            raise ValueError("this run already wrote its terminal record: one run, one record")
        self.written = terminal_record(outcome, **kwargs)
        return self.written


def gate2_draw(red: str, *, tag: int, sha12: str, lag: int | None, reading: str, t: float) -> str:
    if red not in GATE2_REDS:
        raise ValueError(f"red must be one of {tuple(GATE2_REDS)}")
    tags, needs_lag = GATE2_REDS[red]
    if tag not in tags:
        raise ValueError(f"{red} is drawn under TAG {tags}, not {tag}")
    if (lag is None) == needs_lag:
        raise ValueError(f"{red} {'needs' if needs_lag else 'has no'} a plant lag L")
    if not _SHA12.fullmatch(sha12):
        raise ValueError("sha12 must be 12 lowercase hex")
    if reading not in ("MET", "NOT MET"):
        raise ValueError("reading must be MET or NOT MET")
    where = "n/a" if lag is None else int(lag)
    return (
        f"GATE2-DRAW: {red} | tag={tag} | sha={sha12} | L={where} | reading={reading} | t={t:.3f}"
    )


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
    bad = (
        lambda: null_record(units=0, mde=0.01, since=since),
        lambda: run_record("NULL", reason="x"),
        lambda: run_record("VOID", reason="x\nNULL-RECORD: y"),
        lambda: retest_record(units=2560, null_units=512, result="null"),
    )
    for call in bad:
        try:
            call()
        except ValueError:
            continue
        raise AssertionError("a writer accepted a bad input")
    print(
        "g1c_records: bare gate-literal lines; bad shas, units, dispositions and smuggling free text refused OK"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
