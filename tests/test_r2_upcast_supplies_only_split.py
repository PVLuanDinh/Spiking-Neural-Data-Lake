"""specs/022 T103 (R2) M2 -- the legacy g0c.v1 teach upcaster supplies ONLY what it documents.

Reading result (learner_events.py at HEAD): `_upcast_g0c_teach` copies the legacy row, sets
schema to "r2.v1" (a marker rewrite, not a legacy value) and `setdefault("split", "train")`. No
other field is supplied or changed, so there is no fabricated legacy field beyond split
(the split default
is the ruling question of ticket item M2; these tests pin its exact extent, they do not rule on it).

Brain-free and lake-free; throwaway dicts only. Item (3) of the brief (a kind without an upcaster is
refused under the legacy schema) is already pinned by test_r2_kind_dispositions.py::
test_reader_upcasts_legacy_teach_and_refuses_legacy_turn_as_unknown_schema; only the extra
"no split padding for turn" case is added here.
"""

import pytest

from snn_data_lake.substrate import learner_events as LE

SPEC = LE.KIND_SPECS["teach"]
_ABSENT = object()
SUPPLIED = {"schema", "split"}
# every slot the reader requires, minus the one the upcaster documents as supplying
LEGACY_REQUIRED = [s for s in SPEC["slots"] if s != "split"]


def _legacy_teach():
    return {
        "kind": "teach",
        "event_id": "7-3",
        "stream": "chat",
        "session": "7",
        "seq": "3",
        "source": "legacy source text",
        "target": "legacy target text",
        "provenance": "authoritative",
        "encoder": "text_features n_in=52",
        "schema": LE.LEGACY_SCHEMA,
        "valid": "1",
    }


def test_legacy_required_fields_are_every_slot_but_split():
    # guards the parametrization below: if a slot is added to teach, a case is added with it
    assert "split" in SPEC["slots"] and set(_legacy_teach()) == set(LEGACY_REQUIRED)


def test_upcast_changes_exactly_schema_and_split_and_nothing_else():
    # mutant: _upcast_g0c_teach also defaults another field, or rewrites a legacy value
    legacy = _legacy_teach()
    out = LE._upcast(dict(legacy))
    keys = set(out) | set(legacy)
    differing = {k for k in keys if out.get(k, _ABSENT) != legacy.get(k, _ABSENT)}
    assert differing == SUPPLIED, differing
    for key in set(legacy) - SUPPLIED:
        assert out[key] == legacy[key], key
    assert out["schema"] == LE.SCHEMA and out["split"] == "train"
    assert set(out) == set(legacy) | {"split"}


def test_the_set_of_keys_not_from_the_legacy_row_is_exactly_split_plus_marker():
    # mutant: upcaster adds an extra key (valid, reward, label, ...) absent from the legacy row
    legacy = _legacy_teach()
    out = LE._upcast(dict(legacy))
    new_keys = set(out) - set(legacy)
    assert new_keys == {"split"}, new_keys
    assert LE._refusal(out, SPEC, False) is None


def test_upcast_does_not_mutate_the_legacy_row():
    # mutant: upcaster writes into the caller's dict (out = event instead of dict(event))
    legacy = _legacy_teach()
    snapshot = dict(legacy)
    LE._upcast(legacy)
    assert legacy == snapshot


def test_a_legacy_row_that_already_carries_split_keeps_it():
    # mutant: setdefault becomes plain assignment, overwriting an authored split with "train"
    legacy = {**_legacy_teach(), "split": "heldout"}
    out = LE._upcast(legacy)
    assert out["split"] == "heldout"
    assert {k for k in out if out[k] != legacy.get(k, _ABSENT)} == {"schema"}


@pytest.mark.parametrize("slot", LEGACY_REQUIRED)
def test_removing_any_required_legacy_field_is_refused_missing_slot(slot):
    # mutant: upcaster (or the reader) defaults this field, so the row would be admitted
    legacy = _legacy_teach()
    del legacy[slot]
    out = LE._upcast(legacy)
    assert slot not in out, f"upcaster fabricated {slot!r}={out.get(slot)!r}"
    assert LE._refusal(out, SPEC, False) == "missing_slot"


@pytest.mark.parametrize("slot", [s for s in LEGACY_REQUIRED if s != "schema"])
def test_blank_required_legacy_value_is_refused_missing_slot(slot):
    # mutant: the missing-slot test stops treating "" or None as absent
    for blank in ("", None):
        out = LE._upcast({**_legacy_teach(), slot: blank})
        assert out[slot] == blank
        assert LE._refusal(out, SPEC, False) == "missing_slot"


def test_legacy_turn_without_split_is_refused_missing_slot_not_padded():
    # mutant: the upcaster is applied to every legacy kind (setdefault split for turn too)
    turn = {**_legacy_teach(), "kind": "turn"}
    out = LE._upcast(dict(turn))
    assert out == turn and "split" not in out
    assert LE._refusal(out, LE.KIND_SPECS["turn"], False) == "missing_slot"


def _lake_scan(rows):
    """The reader's strict pass over a throwaway lake holding `rows` (no Brain is built)."""
    from snn_data_lake.substrate import home

    with home.throwaway_home():
        home.require_isolated_home()
        for row in rows:
            assert home.save_episode(row)
        events, refusals, _, _ = LE.scan_learner_events(
            tuple(LE.KIND_SPECS), strict=True, return_receipt=True
        )
        # walk INSIDE the throwaway home: since bounded boot piece 2 (main) the strict pass returns
        # StrictEvents, a lazy re-iterable that re-reads the verified prefix of the CURRENT home
        events = list(events)
    return events, refusals


def _planted_legacy(**overrides):
    row = {**_legacy_teach(), "event_id": "1-2", "session": "1", "seq": "2"}
    row["source"], row["target"] = "hello private r2", "GREET"
    return {k: v for k, v in {**row, **overrides}.items() if v is not _ABSENT}


def test_legacy_teach_with_a_slot_removed_is_tallied_missing_slot_through_scan():
    # mutant: the upcaster (or scan) fills the removed slot, so the row comes back eligible
    anchor = {**_planted_legacy(), "event_id": "1-1", "seq": "1", "schema": LE.SCHEMA}
    anchor["split"] = "train"
    bad = _planted_legacy(event_id="1-2", target=_ABSENT)
    events, refusals = _lake_scan([anchor, bad])
    assert refusals == {"missing_slot": 1}, refusals
    assert [e["event_id"] for e in events] == ["1-1"]


def test_full_legacy_teach_row_without_split_is_returned_eligible_as_train_through_scan():
    # mutant: scan stops upcasting (unknown_schema) or the upcaster stops supplying split
    events, refusals = _lake_scan([_planted_legacy()])
    assert refusals == {}, refusals
    assert [e["event_id"] for e in events] == ["1-2"]
    assert events[0]["split"] == "train" and events[0]["schema"] == LE.SCHEMA
