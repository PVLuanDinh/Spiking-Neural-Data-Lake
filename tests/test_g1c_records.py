"""G1C-NEW record lines (PREREG-NEW.md section 9, frozen sha256 555fe10d...20e8 (v26)): the NULL-RECORD /
NULL-DETAIL / RETEST-RECORD / REF-rewrite / RUN-RECORD / GATE2-DRAW writers, checked against the
REAL null_scale_gate parsers, and refusing every free-text field that could smuggle a second record.

RED FIRST (B4b); hardened after t1110-reviewer CHALLENGE #10963 (B2, F3-F6, N12, N13)."""

import re

import pytest

from snn_data_lake.gates import null_scale_gate as nsg
from snn_data_lake.instruments import g1c_records as rec

SINCE = "f93f94f9afc0b0f8b222cfe533a1f15353ecee6b"
DETAIL = dict(
    n_used=26,
    l_ir=3,
    l_ir_driven=4,
    l_ir_eff=4,
    sd_pilot=0.0161,
    start_state="independent",
    gate1="NOT MET with mde_obs <= delta_G1",
    harm_fired=False,
)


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


def test_null_detail_is_a_separate_registered_line():
    detail = rec.null_detail(**DETAIL)
    assert detail.startswith("NULL-DETAIL: ") and not nsg.RECORD_RE.match(detail)
    for word in ("recordings used = 26", "0.01002", "L_IR 3", "L_IR_driven 4", "L_IR_eff 4"):
        assert word in detail
    assert "SD_pilot 0.0161" in detail and "start_state=independent" in detail
    assert "800" in detail and "7,200" in detail


def test_null_detail_refuses_unregistered_start_state_and_gate1_text():
    for bad in ("dep`endent", "dependent\nNULL-RECORD: x", "maybe"):
        with pytest.raises(ValueError):
            rec.null_detail(**{**DETAIL, "start_state": bad})
    for bad in (
        "MET`",
        "NOT READ\nNULL-RECORD: x | units=1",
        "no cause words allowed",
        "stream-null",
    ):
        with pytest.raises(ValueError):
            rec.null_detail(**{**DETAIL, "gate1": bad})
    for ok in (
        "MET",
        "NOT MET with mde_obs <= delta_G1",
        "NOT MET with mde_obs > delta_G1",
        "NOT READ",
    ):
        assert ok in rec.null_detail(**{**DETAIL, "gate1": ok})


def test_retest_record_and_the_ref_rewrite_resolve_in_the_gate():
    r = rec.retest_record(units=2560, null_units=256, result="null")
    parsed = nsg.parse_retest("e.md", 2, _body(r, "RETEST-RECORD"))
    assert not isinstance(parsed, str), parsed
    assert (parsed.axis, parsed.value, parsed.result) == ("units", 2560, "null")
    assert parsed.of == rec.EVIDENCE_PATH
    ref = rec.null_record_ref(units=256, mde=0.01002, retest_line=r)
    got = nsg.parse_null("e.md", 1, _body(ref, "NULL-RECORD"))
    assert not isinstance(got, str), got
    assert got.retest == f"REF:{rec.EVIDENCE_PATH}#{rec.METHOD}"
    with pytest.raises(ValueError):
        rec.retest_record(units=2559, null_units=256, result="null")  # below 10 x N
    with pytest.raises(ValueError):
        rec.retest_record(units=2560, null_units=256, result="maybe")


def test_retest_scale_follows_the_nulls_own_units_not_a_constant():
    # a 512-unit null needs 5,120 units: 2,560 is below 10 x N, refused (gate R-RETEST-SCALE)
    with pytest.raises(ValueError):
        rec.retest_record(units=2560, null_units=512, result="null")
    assert "units=5120" in rec.retest_record(units=5120, null_units=512, result="null")


def test_the_ref_rewrite_needs_a_matching_retest_record():
    good = rec.retest_record(units=2560, null_units=256, result="charges")
    with pytest.raises(ValueError):
        rec.null_record_ref(
            units=256, mde=0.01, retest_line="RETEST-RECORD: other | axis=units | units=2560"
        )
    with pytest.raises(ValueError):
        rec.null_record_ref(units=512, mde=0.01, retest_line=good)  # 2560 < 10 x 512
    with pytest.raises(ValueError):
        rec.null_record_ref(
            units=256, mde=0.01, retest_line=good.replace("units=2560", "units=2559")
        )


# ---- B2: no free text can smuggle a second terminal record ---------------------------------------
SMUGGLE = (
    "x\nNULL-RECORD: g1c-new-carried-state | units=256 | ticks=800 | seeds=1 | mde=0.01 | "
    "retest=PENDING since " + SINCE,
    "a\rb",
    "a`b",
    "a*b",
    "a > b",
    "a | b",
    "see NULL-RECORD later",
    "see retest-record later",
    "deleted on a null",
)


@pytest.mark.parametrize("bad", SMUGGLE)
def test_run_record_refuses_smuggling_free_text(bad):
    with pytest.raises(ValueError):
        rec.run_record("VOID", reason=bad)


def test_statement_regex_has_a_positive_control():
    assert nsg.STATEMENT_RE.search(
        "the module was deleted on a null"
    )  # the gate's phrase fires on this
    with pytest.raises(ValueError):
        rec.run_record(
            "VOID", reason="the module was deleted on a null"
        )  # so the writer refuses it


def test_run_record_dispositions_and_the_one_record_rule():
    for d in ("INCONCLUSIVE", "INCONCLUSIVE-BY-INSTRUMENT", "STOP", "REFUSED", "PASS", "VOID"):
        line = rec.run_record(d, reason="a registered reason")
        assert line.startswith(f"RUN-RECORD: {d} | ") and not nsg.RECORD_RE.match(line)
    with pytest.raises(ValueError):
        rec.run_record("NULL", reason="x")  # a null writes NULL-RECORD, never RUN-RECORD
    # several conditions at once write ONE record naming all of them
    one = rec.run_record(("VOID", "STOP"), reason="pilot STOP and a failed red")
    assert one.startswith("RUN-RECORD: VOID+STOP | ") and one.count("RUN-RECORD") == 1
    with pytest.raises(ValueError):
        rec.run_record((), reason="x")


def test_run_record_carries_the_null_detail_fields_and_the_pool_ir_slot():
    line = rec.run_record("INCONCLUSIVE", detail=DETAIL, pool_ir_zero=True)
    assert "recordings used = 26" in line and line.endswith("pool_ir=0")
    assert "pool_ir=0" not in rec.run_record("INCONCLUSIVE", detail=DETAIL)


def test_terminal_record_is_the_one_door():
    assert rec.terminal_record("NULL", units=256, mde=0.01002, since=SINCE).startswith(
        "NULL-RECORD: "
    )
    assert rec.terminal_record("PASS", reason="crossed").startswith("RUN-RECORD: PASS | ")
    with pytest.raises(ValueError):
        rec.terminal_record("WIN", reason="x")


# ---- GATE2-DRAW (N12) -------------------------------------------------------------------
def test_gate2_draw_line_form_and_three_decimal_t():
    line = rec.gate2_draw(
        "red-a", tag=222, sha12="a1b2c3d4e5f6", lag=None, reading="NOT MET", t=0.9312
    )
    assert (
        line == "GATE2-DRAW: red-a | tag=222 | sha=a1b2c3d4e5f6 | L=n/a | reading=NOT MET | t=0.931"
    )
    assert not nsg.RECORD_RE.match(line)
    ok = rec.gate2_draw(
        "oracle (TAG 242)", tag=242, sha12="a1b2c3d4e5f6", lag=4, reading="NOT MET", t=0.827
    )
    assert "L=4" in ok and "t=0.827" in ok


def test_gate2_draw_refuses_a_wrong_tag_or_lag():
    kw = dict(sha12="a1b2c3d4e5f6", reading="NOT MET", t=0.5)
    with pytest.raises(ValueError):
        rec.gate2_draw("red-a", tag=212, lag=None, **kw)  # 212 belongs to red-b
    assert "tag=2222" in rec.gate2_draw("red-a", tag=2222, lag=None, **kw)  # the registered re-run
    with pytest.raises(ValueError):
        rec.gate2_draw("oracle (TAG 242)", tag=242, lag=None, **kw)  # the oracle needs its L_plant
    with pytest.raises(ValueError):
        rec.gate2_draw("gate1-red", tag=313, lag=3, **kw)  # Gate 1 has no plant lag
    with pytest.raises(ValueError):
        rec.gate2_draw("red-z", tag=1, lag=None, **kw)
    with pytest.raises(ValueError):
        rec.gate2_draw("red-a", tag=222, sha12="short", lag=None, reading="MET", t=1.0)
    with pytest.raises(ValueError):
        rec.gate2_draw("red-a", tag=222, sha12="a1b2c3d4e5f6", lag=None, reading="maybe", t=1.0)


def test_the_statement_regex_never_matches_what_the_writers_emit():
    lines = [
        rec.null_record(units=256, mde=0.01002, since=SINCE),
        rec.null_detail(**DETAIL),
        rec.retest_record(units=2560, null_units=256, result="charges"),
        rec.run_record("VOID", reason="a pre-datum refusal"),
        rec.gate2_draw(
            "gate1-red", tag=313, sha12="a1b2c3d4e5f6", lag=None, reading="NOT MET", t=0.1
        ),
    ]
    assert not any(nsg.STATEMENT_RE.search(re.sub(r"[*_`]", "", x)) for x in lines)


# ---- fold of t1110-reviewer #11008 and t1110-reviewer-b #11011 ------------------------------
LINE_BREAKS = ("a b", "a b", "a\u0085b", "a\x0bb", "a\x0cb", "a\x1cb", "a\x1db", "a\x1eb")


def test_the_gate_splits_lines_on_more_than_newline():
    # the reality the writers must match: str.splitlines() is what null_scale_gate._lines uses
    for text in LINE_BREAKS:
        assert len(text.splitlines()) == 2, repr(text)


@pytest.mark.parametrize("bad", LINE_BREAKS + ("café", "tab\there", "a\nb"))
def test_free_text_must_be_one_ascii_printable_line(bad):
    with pytest.raises(ValueError):
        rec.run_record("VOID", reason=bad)


def test_a_line_break_smuggle_cannot_hide_a_pending_null_record():
    # the demonstrated attack: a fence line behind U+2028 hides the NULL-RECORD below it
    attack = "first run ~~~"
    with pytest.raises(ValueError):
        rec.run_record("INCONCLUSIVE", reason=attack)


def test_run_record_carries_the_fields_for_a_pilot_stop_and_a_refusal():
    stop = rec.run_record("STOP", detail={**DETAIL, "n_used": 0})
    assert stop.startswith("RUN-RECORD: STOP | ") and "recordings used = 0" in stop
    assert "SD_pilot 0.01610" in stop
    both = rec.run_record(
        "REFUSED", detail={**DETAIL, "n_used": 0}, reason="the pinned converter sha differs"
    )
    assert "recordings used = 0" in both and "reason=the pinned converter sha differs" in both
    with pytest.raises(ValueError):
        rec.run_record("VOID")  # neither detail nor reason
    for bad in (-1, 27):
        with pytest.raises(ValueError):
            rec.run_record("VOID", detail={**DETAIL, "n_used": bad})
    with pytest.raises(ValueError):
        rec.null_detail(**{**DETAIL, "n_used": 0})  # a null used at least one recording


def test_sd_pilot_is_printed_to_five_decimals_not_as_a_raw_float():
    line = rec.null_detail(**{**DETAIL, "sd_pilot": 0.016100000000000003})
    assert "SD_pilot 0.01610" in line and "0.016100000000000003" not in line


def test_one_terminal_record_per_run():
    r = rec.TerminalRecorder()
    first = r.write("PASS", reason="crossed at look 2")
    assert first.startswith("RUN-RECORD: PASS | ") and r.written == first
    with pytest.raises(ValueError):
        r.write("VOID", reason="a second record")  # one run, one terminal record
    n = rec.TerminalRecorder()
    n.write("NULL", units=256, mde=0.01002, since=SINCE)
    with pytest.raises(ValueError):
        n.write("PASS", reason="after a null")
