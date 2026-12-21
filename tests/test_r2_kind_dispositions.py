"""specs/022 T103 (R2) M1 -- per-KIND migration/upcaster/retention dispositions for the
typed learner events, and the check that refuses a kind without one.

Brain-free and lake-free. The checker is `lake_migrate.kind_disposition_problems`; plants go in
through its parameters (never by editing KIND_SPECS at import). A presence-only check would pass the
empty-text plant, which is why that case exists.
"""

import copy

from snn_data_lake.substrate import home as H
from snn_data_lake.substrate import lake_engine, lake_migrate
from snn_data_lake.substrate import learner_events as LE

CHECK = lake_migrate.kind_disposition_problems
_EPISODE_TAG = H._T_EPISODE[0]


def _row(**kw):
    row = {
        "slots": LE.KIND_SPECS["turn"]["slots"],
        "encoders": LE.KIND_SPECS["turn"]["encoders"],
        "upcaster": "none",
        "disposition": "read-as-is: eighth rows are _T_EPISODE records (IMMORTAL)",
    }
    row.update(kw)
    return row


def _with(kind, row):
    return {**LE.KIND_SPECS, kind: row}, set(LE.KIND_SPECS) | {kind}


def test_real_kind_specs_pass_with_zero_problems():  # control 1
    assert len(LE.KIND_SPECS) == 8  # proto_recruit (prototype journal r1, 2026-12-07)
    assert CHECK() == []


def test_planted_eighth_kind_without_disposition_is_flagged_by_name():  # red 1
    specs, kinds = _with("eighth", {"slots": (), "encoders": frozenset()})
    problems = CHECK(specs, learner_kinds=kinds)
    assert any(p.startswith("eighth: no_disposition") for p in problems), problems
    assert any(p.startswith("eighth: no_upcaster_field") for p in problems), problems
    assert not any(p.split(":")[0] in LE.KIND_SPECS for p in problems), problems


def test_empty_disposition_text_is_flagged_though_the_key_exists():
    # control that is not the method: the key is present, so a presence-only check passes it
    specs, kinds = _with("eighth", _row(disposition="   "))
    assert "disposition" in specs["eighth"]
    problems = CHECK(specs, learner_kinds=kinds)
    assert any(p.startswith("eighth: no_disposition") for p in problems), problems


def test_text_that_does_not_name_the_declared_migration_is_flagged():
    specs, kinds = _with("eighth", _row(disposition="fine, trust me"))
    problems = CHECK(specs, learner_kinds=kinds)
    assert any(p.startswith("eighth: disposition_text_disagrees") for p in problems), problems


def test_text_that_only_contains_the_token_is_flagged_prefix_not_substring():
    text = "NOT read-as-is: these rows are rewritten on read"
    assert "read-as-is" in text
    specs, kinds = _with("eighth", _row(disposition=text))
    problems = CHECK(specs, learner_kinds=kinds)
    assert any(p.startswith("eighth: disposition_text_disagrees") for p in problems), problems
    row = _row(upcaster="g0c_teach", disposition="read-as-is: but names an upcaster")
    specs, kinds = _with("eighth", row)
    problems = CHECK(specs, learner_kinds=kinds)
    assert any(p.startswith("eighth: disposition_text_disagrees") for p in problems), problems


def test_upcaster_declared_for_the_wrong_kind_is_flagged():
    # turn claims teach's upcaster: name exists, text names it, registry row's kind (teach) is fine
    specs = copy.deepcopy(LE.KIND_SPECS)
    specs["turn"]["upcaster"] = "g0c_teach"
    specs["turn"]["disposition"] = "upcast g0c_teach: planted, the reader does not do this for turn"
    problems = CHECK(specs)
    assert any(p.startswith("turn: upcaster_for_other_kind") for p in problems), problems


def test_upcaster_row_for_a_kind_outside_kind_specs_is_flagged():
    planted = {**LE.UPCASTERS, "g0c_ghost": (LE.LEGACY_SCHEMA, "ghost", LE._upcast_g0c_teach)}
    problems = CHECK(upcasters=planted)
    assert any(p.startswith("ghost: upcaster_for_unknown_kind") for p in problems), problems


def test_upcast_dispatches_through_the_registry_not_a_hard_coded_branch(monkeypatch):
    calls = []

    def fake(event):
        calls.append(event["kind"])
        return {**event, "schema": LE.SCHEMA, "split": "train", "via": "registry"}

    monkeypatch.setitem(LE.UPCASTERS, "g0c_turn", (LE.LEGACY_SCHEMA, "turn", fake))
    out = LE._upcast({"kind": "turn", "schema": LE.LEGACY_SCHEMA})
    assert calls == ["turn"] and out["via"] == "registry"


def test_planted_non_immortal_tag_is_flagged_for_every_kind():  # red 2
    retention = copy.deepcopy(lake_engine.RETENTION)
    label, reclaimable, why = retention[_EPISODE_TAG]
    retention[_EPISODE_TAG] = ("COMPACTABLE", True, why)
    problems = CHECK(retention=retention)
    flagged = {p.split(":")[0] for p in problems if ": retention_not_immortal:" in p}
    assert label == "IMMORTAL" and flagged == set(LE.KIND_SPECS), problems


def test_missing_or_non_read_as_is_tag_disposition_is_flagged():
    no_row = {t: v for t, v in lake_migrate.TAG_DISPOSITIONS.items() if t != _EPISODE_TAG}
    assert any(": tag_has_no_disposition:" in p for p in CHECK(tag_dispositions=no_row))
    changed = {**lake_migrate.TAG_DISPOSITIONS, _EPISODE_TAG: ("rewrite", "planted")}
    assert any(": tag_not_read_as_is:" in p for p in CHECK(tag_dispositions=changed))


def test_planted_unknown_upcaster_is_flagged():  # red 3
    row = _row(upcaster="no_such_upcaster", disposition="no_such_upcaster")
    specs, kinds = _with("eighth", row)
    problems = CHECK(specs, learner_kinds=kinds)
    assert any(p.startswith("eighth: unknown_upcaster") for p in problems), problems


def test_kind_missing_from_the_learner_event_kind_census_is_flagged():
    specs, _ = _with("eighth", _row())
    problems = CHECK(specs)  # home.LEARNER_EVENT_KINDS has no "eighth"
    assert any(p.startswith("eighth: not_a_learner_event_kind") for p in problems), problems


def test_real_census_matches_the_one_the_reader_demands():
    assert set(LE.KIND_SPECS) == set(H.LEARNER_EVENT_KINDS)


def test_g0c_teach_is_the_one_row_naming_an_upcaster():
    named = {k: s["upcaster"] for k, s in LE.KIND_SPECS.items() if s["upcaster"] != "none"}
    assert named == {"teach": "g0c_teach"}
    assert set(LE.UPCASTERS) == {"g0c_teach"}
    assert LE.UPCASTERS["g0c_teach"][:2] == (LE.LEGACY_SCHEMA, "teach")


def test_unlisted_legacy_schema_accepted_by_the_reader_is_flagged():
    # the reader would upcast g0c.v1 turn if UPCASTERS said so; the table says "none"
    planted = {**LE.UPCASTERS, "g0c_turn": (LE.LEGACY_SCHEMA, "turn", LE._upcast_g0c_teach)}
    problems = CHECK(upcasters=planted)
    assert any(p.startswith("turn: unlisted_legacy_schema") for p in problems), problems


def _legacy(kind):
    return {
        "kind": kind,
        "event_id": "1-1",
        "stream": "chat",
        "session": "1",
        "seq": "1",
        "source": "s",
        "target": "t",
        "provenance": "authoritative",
        "encoder": "text_features n_in=52",
        "schema": LE.LEGACY_SCHEMA,
        "valid": "1",
    }


def test_reader_upcasts_legacy_teach_and_refuses_legacy_turn_as_unknown_schema():
    teach = LE._upcast(_legacy("teach"))
    assert teach["schema"] == LE.SCHEMA and teach["split"] == "train"
    assert LE._refusal(teach, LE.KIND_SPECS["teach"], False) is None
    turn = {**_legacy("turn"), "split": "train"}
    assert LE._upcast(turn) == turn  # untouched: no upcaster for turn
    assert LE._refusal(turn, LE.KIND_SPECS["turn"], False) == "unknown_schema"
