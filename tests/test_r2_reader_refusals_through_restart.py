"""R2 / T103 M3: the teach/turn reader refusals, pinned through a real Brain restart.

Before this file the reasons duplicate_id, seq_regression, heldout, unknown_encoder,
unknown_schema and
missing_slot were pinned only by learner_events._selfcheck and the instrument's planted arms.
Here each one is
planted as a lake row (a teach and a turn), a NEW Brain is built on that same throwaway home,
and the test reads
what the reader refused and what the booted learner actually holds.

Shape of every refusal test: (1) the reader's own tally on the planted lake is exactly {reason:
1} and the
anchor is the only eligible event; (2) the booted Brain either closed fresh (the five critical
reasons: the
strict boot refuses an incomplete prefix, so nothing hydrates) or, for heldout (non-critical),
booted and
holds the anchor only. A reader that ACCEPTS the planted row changes (1) and (2).

The control that is not the method: an eligible row written by a REAL Brain and closed is
hydrated by the
restarted one, so a reader that refuses everything fails here.

Every Brain is built inside home.throwaway_home(); the live lake is never touched. In-process
Brains only
(no child interpreter), so no pool marker, like the unmarked tests in test_r2_replay_hydration.py.
"""

import gc
import json
from contextlib import contextmanager

import pytest

from snn_data_lake.engine.learner_records import chat_snapshot

KINDS = ("teach", "turn")
ANCHOR_SEQ = 2  # the anchor's identity is 1-2, so 1-1 is a regression and 1-2 again is a duplicate
ANCHOR_SOURCE = "hello private r2"  # canonical utterances: hydrate refuses a non-canonical source
PLANT_SOURCE = "set a private goal"
_DROP = object()


def _row(kind, seq, source, target, **overrides):
    """A r2.v1 learner event shaped exactly like Brain._record_teaching / the turn writer (see
    test_g0c_learner_persists.event + test_production_close_night_and_immediate_teaching)."""
    row = {
        "kind": kind,
        "event_id": f"1-{seq}",
        "stream": "chat",
        "session": "1",
        "seq": str(seq),
        "source": source,
        "target": target,
        "provenance": "authoritative" if kind == "teach" else "self",
        "encoder": "text_features n_in=52",
        "schema": "r2.v1",
        "valid": "1",
        "split": "train",
    }
    row.update(overrides)
    return {k: v for k, v in row.items() if v is not _DROP}


def _anchor(kind):
    target = "GREET" if kind == "teach" else "GOAL"
    return _row(kind, ANCHOR_SEQ, ANCHOR_SOURCE, target)


def _scan():
    """The reader's strict pass over the lake the next Brain will boot from."""
    from snn_data_lake.substrate.learner_events import KIND_SPECS, scan_learner_events

    events, refusals, _, receipt = scan_learner_events(
        tuple(KIND_SPECS), strict=True, return_receipt=True
    )
    return events, refusals, json.loads(receipt)


@contextmanager
def _lake_then_brain(rows):
    """Write `rows` into a fresh throwaway lake with NO Brain open, then boot a new Brain on it."""
    from snn_data_lake.engine.brain import make_brain
    from snn_data_lake.substrate import home

    with home.throwaway_home():
        home.require_isolated_home()
        for row in rows:
            assert home.save_episode(row)
        brain = make_brain(seed=0, persist=True)
        try:
            yield brain
        finally:
            home.require_isolated_home()
            brain.close()
            del brain
            gc.collect()


def _assert_booted_fresh_and_closed(brain):
    ixn = brain.brain._ixn
    assert brain._r2_fault is not None, "the reader accepted a row it must refuse: boot reconciled"
    assert brain._r2_fault["phase"] == "reconcile"
    # raised by InteractionLearner.hydrate (readout/interaction_learning.py), caught by _r2_boot
    assert "incomplete or mismatched same-pass receipt" in brain._r2_fault["cause"], brain._r2_fault
    assert brain._session is None
    assert ixn._hydration_count == 0 and ixn._cursor is None
    assert ixn._authority == {}


# (reason the reader must report, the overrides that plant it). seq is the plant's own seq.
CRITICAL = {
    "duplicate_id": dict(seq=ANCHOR_SEQ),  # the anchor's id again, bytes distinct (other source)
    "seq_regression": dict(seq=1),  # a new id, but (1, 1) is before the accepted (1, 2)
    "unknown_encoder": dict(seq=3, encoder="other"),
    "unknown_schema": dict(seq=3, schema="r9"),
    "missing_slot": dict(seq=3, drop="target"),
}


@pytest.mark.parametrize("kind", KINDS)
@pytest.mark.parametrize("reason", sorted(CRITICAL))
def test_refused_row_is_named_by_the_reader_and_closes_the_restarted_brain_fresh(reason, kind):
    plant = dict(CRITICAL[reason])
    seq = plant.pop("seq")
    drop = plant.pop("drop", None)
    planted = _row(kind, seq, PLANT_SOURCE, "GOAL", **plant)
    if drop:
        del planted[drop]
    rows = [_anchor(kind), planted]
    with _lake_then_brain(rows) as brain:
        # (1) the reader on the planted lake: one refusal, exactly the expected reason, anchor
        # alone eligible
        events, refusals, proof = _scan()
        assert refusals == {reason: 1}, f"reader reported {refusals}, expected only {reason}"
        assert [e["event_id"] for e in events] == [f"1-{ANCHOR_SEQ}"]
        # main's bounded-boot reader keeps only the refused rows (refused_classified_rows) + counts;
        # the full classified_rows list is gone (compose fix, land-g3-main-1210)
        assert (proof["eligible_count"], proof["classified_count"]) == (1, 2)
        assert [r["reason"] for r in proof["refused_classified_rows"]] == [reason]
        assert proof["complete"] is False, "a critical refusal must leave the prefix incomplete"
        # (2) the restarted Brain refused the whole prefix: fresh learner, writer closed
        _assert_booted_fresh_and_closed(brain)


def test_legacy_g0c_turn_is_unknown_schema_because_only_teach_has_an_upcaster():
    rows = [_anchor("turn"), _row("turn", 3, PLANT_SOURCE, "GOAL", schema="g0c.v1")]
    with _lake_then_brain(rows) as brain:
        events, refusals, _ = _scan()
        assert refusals == {"unknown_schema": 1}, refusals
        assert [e["event_id"] for e in events] == [f"1-{ANCHOR_SEQ}"]
        _assert_booted_fresh_and_closed(brain)


@pytest.mark.parametrize("kind", KINDS)
def test_heldout_row_never_trains_the_restarted_learner(kind):
    """The leak this row names: a split=heldout teach/turn must not reach the learner
    after a restart. Heldout is a NON-critical refusal, so the Brain boots; its learner must
    equal the
    learner of a twin booted on the same lake WITHOUT the heldout row."""
    from snn_data_lake.substrate import home

    heldout = _row(kind, 3, PLANT_SOURCE, "GOAL", split="heldout")
    with _lake_then_brain([_anchor(kind)]) as twin:
        assert twin._r2_fault is None and twin.brain._ixn._hydration_count == 1
        twin_state = chat_snapshot(twin.brain._ixn)["state"]
        twin_cursor = twin.brain._ixn._cursor
    with _lake_then_brain([_anchor(kind), heldout]) as brain:
        events, refusals, proof = _scan()
        assert refusals == {"heldout": 1}, f"reader reported {refusals}, expected only heldout"
        assert [e["event_id"] for e in events] == [f"1-{ANCHOR_SEQ}"]
        # main's bounded-boot reader keeps only the refused rows (refused_classified_rows) + counts;
        # the full classified_rows list is gone (compose fix, land-g3-main-1210)
        assert (proof["eligible_count"], proof["classified_count"]) == (1, 2)
        assert [r["reason"] for r in proof["refused_classified_rows"]] == ["heldout"]
        assert proof["complete"] is True, "heldout is a clean exclusion, not a critical refusal"
        ixn = brain.brain._ixn
        assert brain._r2_fault is None and ixn._hydration_count == 1
        assert ixn._cursor == twin_cursor == (1, ANCHOR_SEQ), "the heldout row moved the cursor"
        assert chat_snapshot(ixn)["state"] == twin_state, (
            "the heldout row changed the learner (leak)"
        )
        assert ixn.provenance(PLANT_SOURCE) == "self"
        assert PLANT_SOURCE not in ixn._authority
        assert home.load_episodes(kinds=(kind,))[-1]["split"] == "heldout", "plant must be on disk"
        if kind == "teach":
            assert ixn._authority == {ANCHOR_SOURCE: "GREET"}


@pytest.mark.parametrize("kind", KINDS)
def test_positive_control_the_same_plant_as_train_is_hydrated_and_changes_the_learner(kind):
    """Positive control of the heldout leak observable: the plant of the heldout test, but with
    split="train" (seq 3), must move the cursor to (1, 3) and change the learner state. Without
    this the cursor/state_dict equality in the heldout test could never have failed.
    HYPOTHESIS (unrun): a train row changes state_dict "tree" for both kinds."""
    train = _row(kind, 3, PLANT_SOURCE, "GOAL", split="train")
    with _lake_then_brain([_anchor(kind)]) as twin:
        assert twin._r2_fault is None and twin.brain._ixn._hydration_count == 1
        twin_state = chat_snapshot(twin.brain._ixn)["state"]
    with _lake_then_brain([_anchor(kind), train]) as brain:
        events, refusals, proof = _scan()
        assert refusals == {}, refusals
        assert [e["event_id"] for e in events] == [f"1-{ANCHOR_SEQ}", "1-3"]
        assert proof["complete"] is True
        ixn = brain.brain._ixn
        assert brain._r2_fault is None and ixn._hydration_count == 1
        assert ixn._cursor == (1, 3), "the train row must be hydrated"
        assert chat_snapshot(ixn)["state"] != twin_state, "the train row left the learner unchanged"
        if kind == "teach":
            assert ixn._authority == {ANCHOR_SOURCE: "GREET", PLANT_SOURCE: "GOAL"}


def _write_with_a_real_brain(brain, kind):
    if kind == "teach":
        brain.brain.teach(ANCHOR_SOURCE, "GREET")
    else:
        brain.brain._ixn.learn_turn(ANCHOR_SOURCE, "GREET")


@pytest.mark.parametrize("kind", KINDS)
def test_control_an_eligible_row_written_by_a_real_brain_is_hydrated_after_restart(kind):
    """Not the method: the same restart path with NO refusal. A reader that refuses all, or a boot
    that never hydrates, fails here."""
    from snn_data_lake.engine.brain import make_brain
    from snn_data_lake.substrate import home

    with home.throwaway_home():
        home.require_isolated_home()
        first = make_brain(seed=0, persist=True)
        try:
            assert first._r2_fault is None
            _write_with_a_real_brain(first, kind)
            written = home.load_episodes(kinds=(kind,))
            assert len(written) == 1, "the real writer must have appended the eligible row"
            order = (int(written[0]["session"]), int(written[0]["seq"]))
        finally:
            first.close()
            del first
            gc.collect()
        events, refusals, proof = _scan()
        assert refusals == {} and [e["event_id"] for e in events] == [written[0]["event_id"]]
        assert proof["complete"] is True
        second = make_brain(seed=0, persist=True)
        try:
            ixn = second.brain._ixn
            assert second._r2_fault is None
            assert ixn._hydration_count == 1 and ixn._cursor == order
            assert second._session == "2"
            if kind == "teach":
                assert ixn._authority == {ANCHOR_SOURCE: "GREET"}
                assert ixn.provenance(ANCHOR_SOURCE) == "authoritative"
        finally:
            second.close()
            del second
            gc.collect()
