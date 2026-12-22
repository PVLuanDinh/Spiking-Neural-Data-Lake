"""Strict receipt census (reviewers A+B, 2026-12-06): every record pass 1 walks is counted in
exactly one bucket, so "excluded by design" is a number, not a reading of the code.

- autobiographical = a kind-less episode of EXACTLY {affect, what, when, where, who}, or that set
  plus the boot `session` slot the R1 F3 writer adds (RED: count any kind-less episode as
  autobiographical, or refuse the writer's own session-bearing shape);
- a kind-less record carrying any learner marker (event_id, session, seq, schema, split, src) is
  refused `kindless_marker`, critical (RED: drop the marker refusal); a learner event that lost only
  its kind still refuses `unbound_kind` through its schema;
- any other kind-less shape, and any non-learner kind, is foreign with a field-set histogram, never
  refused (RED: refuse it, or count it autobiographical);
- classified + autobiographical + foreign + other_tag + decode-refused == rows_count.
"""

import json

import pytest

from snn_data_lake.substrate import home
from snn_data_lake.substrate.learner_events import KIND_SPECS, scan_learner_events

DIARY = {"who": "self", "what": "ENGAGE", "where": "6", "when": "0", "affect": "boredom"}


def _turn(seq, **kw):
    e = {"kind": "turn", "event_id": f"1-{seq}", "stream": "chat", "session": "1", "seq": str(seq),
         "schema": "r2.v1", "valid": "1", "split": "train", "source": f"hello {seq % 3}",
         "target": "GREET", "provenance": "self", "encoder": "text_features n_in=52"}  # fmt: skip
    e.update(kw)
    return e


def _receipt(*episodes, raw=()):
    with home.throwaway_home():
        for e in episodes:
            home.save_episode(e)
        for payload in raw:
            home._log().append(payload)
        _, _, _, receipt = scan_learner_events(tuple(KIND_SPECS), strict=True, return_receipt=True)
    return json.loads(receipt)


def _total(r):
    return (
        r["classified_count"]
        + r["autobiographical_count"]
        + r["foreign_count"]
        + r["other_tag_count"]
        + len(r["refused_rows"])
    )


def test_every_walked_record_lands_in_exactly_one_bucket():
    no_kind = _turn(3)
    del no_kind["kind"]
    r = _receipt(
        _turn(1),
        _turn(2),
        DIARY,
        no_kind,
        dict(DIARY, mood="x"),
        {"kind": "visit", "who": "x"},
        raw=(b"\x7fforeign", home._T_EPISODE + b"\x02"),
    )
    assert r["autobiographical_count"] == 1
    assert r["foreign_fields"] == {
        "fields:affect,mood,what,when,where,who": 1,
        "fields:kind,who": 1,
    }
    assert r["foreign_count"] == 2 and r["other_tag_count"] == 1 and len(r["refused_rows"]) == 1
    assert [row["reason"] for row in r["refused_classified_rows"]] == ["unbound_kind"]
    assert _total(r) == r["rows_count"] == 8


@pytest.mark.parametrize("marker", ["event_id", "session", "seq", "schema", "split", "src"])
def test_a_kindless_record_with_a_learner_marker_is_refused(marker):
    r = _receipt(_turn(1), dict(DIARY, mood="x", **{marker: "1"}))
    assert [row["reason"] for row in r["refused_classified_rows"]] == ["kindless_marker"]
    assert r["critical_event_ordinals"] == [1] and r["complete"] is False
    assert r["autobiographical_count"] == 0 and r["foreign_count"] == 0
    assert _total(r) == r["rows_count"]


def test_the_diary_shape_alone_is_complete_and_clean():
    r = _receipt(_turn(1), DIARY, dict(DIARY, when="1", session="1"))  # legacy + R1 F3 shapes
    assert r["complete"] is True and r["autobiographical_count"] == 2
    assert r["autobiographical_by_shape"] == {"with_session": 1, "without_session": 1}
    assert r["foreign_count"] == 0 and r["refused_classified_rows"] == []


def test_foreign_shapes_are_counted_never_refused():
    r = _receipt(_turn(1), dict(DIARY, mood="x"), {"kind": "visit", "who": "x"})
    assert r["complete"] is True and r["critical_event_ordinals"] == []
    assert r["foreign_count"] == 2 and r["autobiographical_count"] == 0


@pytest.mark.parametrize("marker", ["event_id", "seq", "schema", "split", "src"])
def test_the_session_diary_plus_any_other_marker_is_refused(marker):
    r = _receipt(_turn(1), dict(DIARY, session="1", **{marker: "1"}))
    assert [row["reason"] for row in r["refused_classified_rows"]] == ["kindless_marker"]
    assert r["complete"] is False and r["autobiographical_count"] == 0
