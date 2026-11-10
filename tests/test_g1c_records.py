"""G1C-NEW record lines (PREREG-NEW.md section 9, frozen sha256 aa03d0f7...8663):
the NULL-RECORD / NULL-DETAIL / RETEST-RECORD / REF-rewrite / RUN-RECORD /
GATE2-DRAW writers, checked against the REAL null_scale_gate parsers so a line
the gate would refuse cannot be produced.

RED FIRST: this file was written before instruments/g1c_records.py existed."""

import pytest

from snn_data_lake.gates import null_scale_gate as nsg
from snn_data_lake.instruments import g1c_records as rec

SINCE = "f93f94f9afc0b0f8b222cfe533a1f15353ecee6b"


def _body(line: str, prefix: str) -> str:
    assert line.startswith(prefix + ": ")
    return line[len(prefix) + 2 :]


def test_null_record_is_a_bare_line_the_gate_parses_as_pending():
    line = rec.null_record(units=256, mde=0.01002, since=SINCE)
    assert nsg.RECORD_RE.match(line) and not line.endswith(".")
    assert "`" not in line and "*" not in line
    parsed = nsg.parse_null("e.md", 1, _body(line, "NULL-RECORD"))
    assert not isinstance(parsed, str), parsed
    assert (parsed.units, parsed.ticks, parsed.seeds) == ("256", "800", "1")
    assert parsed.retest == f"PENDING since {SINCE}" and parsed.mde == "0.01002"


def test_null_record_refuses_a_bad_since_units_or_mde():
    for since in ("abc", SINCE.upper(), SINCE[:39]):
        with pytest.raises(ValueError):
            rec.null_record(units=256, mde=0.01, since=since)
    with pytest.raises(ValueError):
        rec.null_record(units=0, mde=0.01, since=SINCE)
    with pytest.raises(ValueError):
        rec.null_record(units=256, mde=float("nan"), since=SINCE)


def test_null_detail_is_a_separate_line_with_the_registered_fields():
    detail = rec.null_detail(
        n_used=26,
        l_ir=3,
        l_ir_driven=4,
        l_ir_eff=4,
        sd_pilot=0.0161,
        start_state="independent",
        gate1="NOT MET with mde_obs <= delta_G1",
        harm_fired=False,
    )
    assert detail.startswith("NULL-DETAIL: ") and not nsg.RECORD_RE.match(detail)
    for word in (
        "recordings used = 26",
        "0.01002",
        "L_IR 3",
        "L_IR_driven 4",
        "L_IR_eff 4",
        "SD_pilot 0.0161",
    ):
        assert word in detail
    assert "800" in detail and "7,200" in detail


def test_retest_record_and_the_ref_rewrite_resolve_in_the_gate():
    r = rec.retest_record(units=2560, result="null")
    parsed = nsg.parse_retest("e.md", 2, _body(r, "RETEST-RECORD"))
    assert not isinstance(parsed, str), parsed
    assert (parsed.axis, parsed.value, parsed.result) == ("units", 2560, "null")
    assert parsed.of == rec.EVIDENCE_PATH
    ref = rec.null_record_ref(units=256, mde=0.01002)
    got = nsg.parse_null("e.md", 1, _body(ref, "NULL-RECORD"))
    assert not isinstance(got, str), got
    assert got.retest == f"REF:{rec.EVIDENCE_PATH}#{rec.METHOD}"
    with pytest.raises(ValueError):
        rec.retest_record(units=2559, result="null")  # below 10 x N at N = 256
    with pytest.raises(ValueError):
        rec.retest_record(units=2560, result="maybe")


def test_run_record_is_never_read_by_the_gate_as_a_null():
    for disposition in ("INCONCLUSIVE", "STOP", "PASS", "VOID"):
        line = rec.run_record(disposition, "recordings used = 26; SD_pilot 0.0161")
        assert line.startswith("RUN-RECORD: ") and not nsg.RECORD_RE.match(line)
    with pytest.raises(ValueError):
        rec.run_record("NULL", "x")  # a null writes NULL-RECORD, never RUN-RECORD


def test_gate2_draw_line_form():
    line = rec.gate2_draw(
        "red-a", tag=222, sha12="a1b2c3d4e5f6", lag=None, reading="NOT MET", t=0.931
    )
    assert (
        line == "GATE2-DRAW: red-a | tag=222 | sha=a1b2c3d4e5f6 | L=n/a | reading=NOT MET | t=0.931"
    )
    assert not nsg.RECORD_RE.match(line)
    assert "L=4" in rec.gate2_draw(
        "oracle (TAG 242)", tag=242, sha12="a1b2c3d4e5f6", lag=4, reading="NOT MET", t=0.827
    )
    with pytest.raises(ValueError):
        rec.gate2_draw("red-z", tag=1, sha12="a1b2c3d4e5f6", lag=None, reading="MET", t=1.0)
    with pytest.raises(ValueError):
        rec.gate2_draw("red-a", tag=222, sha12="short", lag=None, reading="MET", t=1.0)
    with pytest.raises(ValueError):
        rec.gate2_draw("red-a", tag=222, sha12="a1b2c3d4e5f6", lag=None, reading="maybe", t=1.0)


def test_the_statement_regex_never_matches_what_the_writers_emit():
    lines = [
        rec.null_record(units=256, mde=0.01002, since=SINCE),
        rec.retest_record(units=2560, result="charges"),
        rec.run_record("VOID", "a pre-datum refusal"),
        rec.gate2_draw(
            "gate1-red", tag=313, sha12="a1b2c3d4e5f6", lag=None, reading="NOT MET", t=0.1
        ),
    ]
    assert not any(nsg.STATEMENT_RE.search(x) for x in lines)
