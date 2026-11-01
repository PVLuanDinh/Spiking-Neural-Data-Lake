"""G6 / T114 P4 (TEST-FIRST, 2026-10-29): the transactional mask application.

Spec: specs/022-unified-brain-arc/evidence/g6-sleep-durable-memory.md -- A12 (:647-662), the D21
amendment (:~690-701), D20 (:~793-801), the dated status note (:~930-945). Clause table:
lanes/engine-1024/g6-p4reds-row/CLAUSES.md.

The first 25 cases were RED on c4c10b28 (xfail(strict=True) at claude/g6-p4reds-1029@7f26853d; the
build removed each marker with its clause); the round-2 cases (panel-g6-a, lens C, enforcer #6989,
rulings #6977), the round-3 cases (#7102, #7104, #7133) and the round-4 cases (#7254, #7315,
#7326: one key commits one mask, no redo over a later night, the proof's shape, tick and str keying)
and the round-5 cases (#7435, #7437, ruling #7453: a commit-less event-proved mask with any later
evidence rolls back; one commit per key at entry; the proof's members, kept units and synapse bits)
and the round-6 cases (#7534, #7535, ruling #7551: later evidence is lake order, R2's checkpoint
cursor; a checkpoint state that proves the mask completes it; O13 complete, scoped; the synapse
bit's spelling; check_restored's absent fields and pending_redo) and the round-7 cases (#7685,
#7695, #7700, ruling #7706: any R2 event is later evidence; a proof needs a sentinel checkpoint
and a witness; O14, a committed sibling rolls a retry back unless the state contradicts it; the
cursor required and checked as hydrate checks it; bits, members and identity refused by name)
follow them, each committed before the code it needs; a PIN is green on its parent and named so.
The redo hook returns a checkpoint-shaped proof {applied_mask_digest, state}. The API is the one
the evidence names, placed beside the existing step-1/step-5 writers in
`instruments/sleep_mask_apply.py`; a name the build picks differently is the build's to reconcile
with this file (the observables -- lake row kinds and fields, refusals, restored-state equality,
post-crash state -- are the contract, the spelling is not). One exception: the state-digest
spelling, sha256 of json.dumps(state, sort_keys=True, separators=(",", ":")), the repo's canonical
compact spelling (joint_mask_search.mask_digest), is pinned as the contract in the A12 step-5 test.

Proposed surface (all absent at c4c10b28):
  sma.apply_transaction(ledger, net, prepared, verdicts, *, store, crash_at=None) -> commit row
      runs A12 steps 1-5 in order; `crash_at` = 0..6 raises sma.InjectedCrash at C18's boundary i
  restore(rows, store, *, events=(), redo=None) -> (restored, written_rows): the restore
      rule over G6's rows, R2's progress events (own argument) and the checkpoint
  sma.check_restored(restored, reference) -> refusal reason or None (complete-state equality)
  sma.fold_verdicts(rows) -> {unit_id: verdict}: latest COMMITTED verdict per unit
  sma.saved_record_resolver(home) -> resolve_committed(sleep_id, mask_digest) for check_saved
  sma.save_unit_records(ledger, ...) -> saved-record orchestration (verdicts -> record_sleep_save)
  learner_events.check_applied_mask(event, rows)  (ruling 33 / D21 integration point)
The nets are pure-python toys (tmp_path lakes only, never a Brain, never the live lake).
"""

import copy
import hashlib
import json

import pytest

from snn_data_lake.growth.growth_loop import BudgetValues, Ledger
from snn_data_lake.instruments import sleep_mask_apply as sma
from snn_data_lake.instruments.joint_mask_search import mask_digest

VALUES = BudgetValues(first=52, beta=1.5, k_max=3)
SLEEP_ID = "s1-n3"
TICK = 41
BOUNDARIES = (
    "before_1",
    "between_1_2",
    "inside_2",
    "between_2_3",
    "between_3_4",
    "between_4_5",
    "after_5",
)


class ToyNet:
    """Active network stand-in: membership, labels, synapse bits, weights digest (C18 state)."""

    def __init__(self):
        self.members = {"u1", "u2", "u3"}
        self.labels = {"u1": "A", "u2": "B", "u3": "C"}
        self.synapses = {("feed", "0", "1"): 1, ("readout", "1", "2"): 1}
        self.weights = [0.5, -0.25, 0.125]
        self.applied = sma.SENTINEL

    def state(self):
        w = hashlib.sha256(json.dumps(self.weights).encode()).hexdigest()
        return {
            "members": sorted(self.members),
            "labels": dict(sorted(self.labels.items())),
            "synapses": sorted([*k, v] for k, v in self.synapses.items()),
            "weights_digest": w,
        }

    def apply_mask(self, prepared):
        self.members -= set(prepared["pruned"])
        for kind, pre, post, bit in prepared["synapses"]:
            self.synapses[(kind, pre, post)] = bit
        self.applied = prepared["mask_digest"]

    def checkpoint(self):
        return {"applied_mask_digest": self.applied, "state": copy.deepcopy(self.state())}


def prepared_row():
    return sma.prepare(
        SLEEP_ID,
        TICK,
        kept=["u1", "u3"],
        pruned=["u2"],
        synapses=[("feed", "0", "1", 0)],
    )


def verdicts_for(prepared):
    d = prepared["mask_digest"]
    return [
        {
            "kind": "sleep_verdict",
            "sleep_id": SLEEP_ID,
            "unit_id": u,
            "verdict": v,
            "mask_digest": d,
        }
        for u, v in (("u1", "kept"), ("u3", "kept"), ("u2", "pruned"))
    ]


def fresh(tmp_path):
    net = ToyNet()
    store = {"checkpoint": net.checkpoint()}  # pre-night: applied == "none"
    # brain_lake.bin: the name the D20 reader mask_committed(home) opens (sma.mask_committed)
    ledger = Ledger(tmp_path / "brain_lake.bin", VALUES)
    return net, store, ledger


# ------------------------------------------------------------
# group 1: A12 -- prepared/commit transaction (steps 1-5, in order, digest on every verdict)
# ------------------------------------------------------------
def test_a12_transaction_writes_prepared_then_verdicts_then_commit_in_order(tmp_path):
    net, store, ledger = fresh(tmp_path)
    prepared = prepared_row()
    commit = sma.apply_transaction(ledger, net, prepared, verdicts_for(prepared), store=store)
    kinds = [r["kind"] for r in ledger.events()]
    assert kinds == ["sleep_mask_prepared"] + ["sleep_verdict"] * 3 + ["sleep_mask_commit"]
    assert commit["mask_digest"] == prepared["mask_digest"] and commit["sleep_id"] == SLEEP_ID
    verdict_rows = [r for r in ledger.events() if r["kind"] == "sleep_verdict"]
    assert all(r["mask_digest"] == prepared["mask_digest"] for r in verdict_rows)


def test_a12_commit_state_digest_is_post_apply_and_checkpoint_records_mask(tmp_path):
    net, store, ledger = fresh(tmp_path)
    prepared = prepared_row()
    commit = sma.apply_transaction(ledger, net, prepared, verdicts_for(prepared), store=store)
    assert "u2" not in net.members and net.synapses[("feed", "0", "1")] == 0
    # step 4: the checkpoint records applied_mask_digest = the MASK digest, not a state digest
    assert store["checkpoint"]["applied_mask_digest"] == prepared["mask_digest"]
    # step 5: the commit's state digest is the post-apply state's digest. The digest SPELLING is
    # this test's contract: sha256 of json.dumps(state, sort_keys=True, separators=(",", ":")),
    # the repo's canonical compact spelling (joint_mask_search.mask_digest).
    post = hashlib.sha256(
        json.dumps(net.state(), sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()
    assert commit["state_digest"] == post and post != prepared["mask_digest"]


def test_a12_a_verdict_without_the_prepared_digest_is_refused_before_any_row_lands(tmp_path):
    net, store, ledger = fresh(tmp_path)
    prepared = prepared_row()
    bad = verdicts_for(prepared)
    bad[1] = {k: v for k, v in bad[1].items() if k != "mask_digest"}
    with pytest.raises(ValueError):
        sma.apply_transaction(ledger, net, prepared, bad, store=store)
    assert ledger.events() == [] and net.state() == ToyNet().state()


# ------------------------------------------------------------
# group 2: A12 restore rule -- prepared WITH commit = applied; WITHOUT commit is resolved by the
# restored checkpoint's applied_mask_digest: equal -> COMPLETED (commit written, idempotent),
# else ROLLED BACK (rows stay in the lake, never deleted, P4b; folded as `uncommitted`).
# ------------------------------------------------------------
def crashed_run(tmp_path, position):
    net, store, ledger = fresh(tmp_path)
    prepared = prepared_row()
    with pytest.raises(sma.InjectedCrash):
        sma.apply_transaction(
            ledger, net, prepared, verdicts_for(prepared), store=store, crash_at=position
        )
    return prepared, store, ledger


def test_restore_prepared_with_commit_is_applied_state_and_writes_nothing(tmp_path):
    net, store, ledger = fresh(tmp_path)
    prepared = prepared_row()
    sma.apply_transaction(ledger, net, prepared, verdicts_for(prepared), store=store)
    before = ledger.events()
    result, written = restore(before, store)
    assert written == [] and ledger.events() == before
    assert result["state"] == net.state()
    # lens C PARTIAL 3: a restore that drops or re-derives the committed fold reds here
    assert result["folded"] == reference(post=True)["folded"]


def test_restore_prepared_without_commit_and_matching_checkpoint_completes_idempotently(tmp_path):
    prepared, store, ledger = crashed_run(
        tmp_path, 5
    )  # between 4 and 5: checkpoint holds the digest
    assert store["checkpoint"]["applied_mask_digest"] == prepared["mask_digest"]
    result, written = restore(ledger.events(), store)
    assert [r["kind"] for r in written] == ["sleep_mask_commit"]
    assert (
        written[0]["sleep_id"] == SLEEP_ID and written[0]["mask_digest"] == prepared["mask_digest"]
    )
    assert result["state"] == store["checkpoint"]["state"]
    for row in written:
        ledger.record_event(row)
    again, written_again = restore(ledger.events(), store)
    assert written_again == [] and again == result  # idempotent: the second restore writes nothing


def test_restore_prepared_without_commit_and_other_checkpoint_rolls_back_keeping_every_row(
    tmp_path,
):
    prepared, store, ledger = crashed_run(tmp_path, 4)  # between 3 and 4: applied in memory only
    rows = ledger.events()
    assert store["checkpoint"]["applied_mask_digest"] == sma.SENTINEL
    result, written = restore(rows, store)
    assert written == []  # no commit row is invented for a rolled-back mask
    assert (
        result["state"] == ToyNet().state()
    )  # the active network is the checkpoint's pre-mask state
    assert ledger.events() == rows  # prepared row and its verdict rows stay in the lake (P4b)
    assert [r["kind"] for r in rows if r["kind"] == "sleep_mask_prepared"]


def test_fold_is_the_latest_committed_verdict_per_unit_an_uncommitted_one_changes_nothing(tmp_path):
    net, store, ledger = fresh(tmp_path)
    p1 = prepared_row()
    sma.apply_transaction(ledger, net, p1, verdicts_for(p1), store=store)
    # a later night prepares a different mask and writes verdicts, then crashes before step 3
    p2 = sma.prepare(SLEEP_ID + "b", 50, kept=["u1"], pruned=["u3"])
    with pytest.raises(sma.InjectedCrash):
        # A12 step 2: every unit of the mask carries a verdict (round 2 refuses a partial set)
        sma.apply_transaction(ledger, net, p2, verdicts_of(p2), store=store, crash_at=3)
    assert sma.fold_verdicts(ledger.events()) == {"u1": "kept", "u3": "kept", "u2": "pruned"}


# ------------------------------------------------------------
# group 3: D21 -- R2's `sleep` progress event records applied_mask_digest (mid-night applies); the
# r2.v1 checkpoint carries the same field; restore reads the interrupted night's latest progress
# event, else the checkpoint; a mismatch against the prepared digest is refused visibly.
# Building this changes R2's registered sleep event (Brain._r2_sleep_learning emits "none";
# SpikingInteractionLearner.hydrate refuses a non-"none" slot): the build waits for an arc amending
# R2.
# ------------------------------------------------------------
def sleep_event(prepared, digest):
    return {
        "kind": "sleep",
        "sleep_id": prepared["sleep_id"],
        "tick": str(prepared["tick"]),
        "applied_mask_digest": digest,
    }


def test_d21_the_learner_events_check_is_the_one_check_ruling_33_names():
    from snn_data_lake.substrate import learner_events

    prepared = prepared_row()
    commit = {
        "kind": "sleep_mask_commit",
        "sleep_id": SLEEP_ID,
        "mask_digest": prepared["mask_digest"],
        "state_digest": "ab" * 32,
    }
    ev = {"applied_mask_digest": prepared["mask_digest"], "sleep_id": SLEEP_ID, "tick": TICK}
    assert learner_events.check_applied_mask is sma.check_applied_mask
    assert learner_events.check_applied_mask(ev, [prepared, commit]) is None
    assert learner_events.check_applied_mask(ev, [prepared]) == sma.APPLIED_UNCOMMITTED


def redo(prepared, checkpoint_state):
    """R2's redo stand-in (O2(b) hook): re-applies the prepared mask to the checkpoint's state and
    returns a checkpoint-shaped proof {applied_mask_digest, state} (round 3, panel-g6-a MINOR-3)."""
    net = ToyNet()
    assert checkpoint_state == net.state()  # the hook is handed the checkpoint's (pre-mask) state
    net.apply_mask(prepared)
    return net.checkpoint()


def prune(prepared, state):
    """A redo stand-in that applies the mask (its prune and its synapse bits) to WHATEVER
    state it is handed (round 4: a restore that redoes onto a moved state is visible in the
    members)."""
    members = sorted(set(state["members"]) - set(prepared["pruned"]))
    bits = {tuple(s[:3]): s[3] for s in [*state["synapses"], *prepared["synapses"]]}
    synapses = sorted([*k, v] for k, v in bits.items())
    proved = {**state, "members": members, "synapses": synapses}
    return {"applied_mask_digest": prepared["mask_digest"], "state": proved}


def both_named(a, b):
    """A refusal message naming both masks, in either order."""
    return f"({a}.*{b}|{b}.*{a})"


def restore(rows, store, *, events=(), redo=None):
    """sma.restore_mask over an R2-shaped input (round 7, ruling #7706 (3): the checkpoint 'cursor'
    is required, and beside any event it is one event's R2 order): an event without an event_id
    gets the next order after the event before it, and a checkpoint without a cursor gets a boot
    event 1-0 before every other event as its cursor, so it predates them all (the reading an
    absent cursor had before round 7). Inputs are copied, never mutated."""
    checkpoint, events = dict(store["checkpoint"]), [dict(e) for e in events]
    if "cursor" not in checkpoint:
        checkpoint["cursor"] = [1, 0] if events else None
        events = [{"kind": "turn", "event_id": "1-0"}, *events] if events else events
    session, seq = 1, 0
    for e in events:
        e.setdefault("event_id", f"{session}-{seq + 1}")
        session, seq = map(int, e["event_id"].split("-"))
    return sma.restore_mask(rows, {**store, "checkpoint": checkpoint}, events=events, redo=redo)


def test_d21_restore_reads_the_interrupted_nights_latest_progress_event_before_the_checkpoint(
    tmp_path,
):
    # round 2 (O2(b), O3): R2's events reach restore as their OWN argument, and a completion the
    # event proves takes its post-apply state from the redo hook
    prepared, store, ledger = crashed_run(tmp_path, 4)  # checkpoint still says none
    rows = ledger.events()
    event = sleep_event(prepared, prepared["mask_digest"])  # the progress event proves it
    result, written = restore(rows, store, events=[event], redo=redo)
    assert [r["kind"] for r in written] == ["sleep_mask_commit"]  # COMPLETED via the event
    assert written[0]["state_digest"] == compact_digest(reference(post=True)["state"])
    assert result == reference(post=True)
    for row in written:
        ledger.record_event(row)
    assert ledger.events()[: len(rows)] == rows  # P4b where a row IS written (enforcer MINOR-1)


def test_d21_a_progress_event_digest_that_differs_from_the_prepared_row_is_refused_visibly(
    tmp_path,
):
    prepared, store, ledger = crashed_run(tmp_path, 4)
    rows = ledger.events()
    with pytest.raises(ValueError):
        restore(rows, store, events=[sleep_event(prepared, "0" * 64)], redo=redo)
    assert ledger.events() == rows  # refused, nothing written


# ------------------------------------------------------------
# group 4: saved-record orchestration -- committed verdicts become `sleep_save` rows (growth_loop
# Ledger.record_sleep_save) carrying the (sleep_id, mask_digest, verdict) triple that G7's
# check_saved reads; D20's resolver is the ONE reader of sleep rows for "committed".
# ------------------------------------------------------------
def test_saved_records_are_written_for_committed_verdicts_only(tmp_path):
    net, store, ledger = fresh(tmp_path)
    prepared = prepared_row()
    sma.apply_transaction(ledger, net, prepared, verdicts_for(prepared), store=store)
    saved = sma.save_unit_records(ledger)
    assert sorted((r["unit_id"], r["verdict"]) for r in saved) == [
        ("u1", "kept"),
        ("u2", "pruned"),
        ("u3", "kept"),
    ]
    for r in saved:
        assert r["kind"] == "sleep_save" and r["sleep_id"] == SLEEP_ID
        assert r["mask_digest"] == prepared["mask_digest"]
    assert [r["kind"] for r in ledger.events()].count("sleep_save") == 3


def test_no_saved_record_is_written_for_an_uncommitted_mask(tmp_path):
    prepared, store, ledger = crashed_run(tmp_path, 4)
    assert sma.save_unit_records(ledger) == []
    assert "sleep_save" not in [r["kind"] for r in ledger.events()]


def test_saving_twice_writes_each_record_once(tmp_path):
    net, store, ledger = fresh(tmp_path)
    prepared = prepared_row()
    sma.apply_transaction(ledger, net, prepared, verdicts_for(prepared), store=store)
    sma.save_unit_records(ledger)
    assert sma.save_unit_records(ledger) == []
    assert [r["kind"] for r in ledger.events()].count("sleep_save") == 3


@pytest.mark.parametrize("committed", [False, True])
def test_the_resolver_check_saved_calls_follows_the_lake(tmp_path, committed):
    net, store, ledger = fresh(tmp_path)
    prepared = prepared_row()
    if committed:
        sma.apply_transaction(ledger, net, prepared, verdicts_for(prepared), store=store)
    else:
        with pytest.raises(sma.InjectedCrash):
            sma.apply_transaction(
                ledger, net, prepared, verdicts_for(prepared), store=store, crash_at=5
            )
    resolve = sma.saved_record_resolver(tmp_path)
    assert resolve(SLEEP_ID, prepared["mask_digest"]) is committed


# ------------------------------------------------------------
# group 5: C18 (replaced) -- a crash at each of the seven boundaries; the COMPLETE restored state
# (membership, labels, feed/readout/return synapses, folded verdicts, weights digest) equals the
# registered reference: pre-mask for boundaries 0-4, post-mask for 5-6. A planted restore that folds
# uncommitted verdicts must red.
# ------------------------------------------------------------
def reference(post):
    net = ToyNet()
    folded = {}
    if post:
        net.apply_mask(prepared_row())
        folded = {v["unit_id"]: v["verdict"] for v in verdicts_for(prepared_row())}
    return {"state": net.state(), "folded": folded}


@pytest.mark.parametrize("position", range(7), ids=BOUNDARIES)
def test_c18_restored_state_equals_the_registered_reference_at_each_boundary(tmp_path, position):
    prepared, store, ledger = crashed_run(tmp_path, position)
    restored, written = restore(ledger.events(), store)
    assert restored == reference(post=position >= 5)
    assert sma.check_restored(restored, reference(post=position >= 5)) is None
    # a restore never deletes; only a crash after step 5 left a commit row in the lake
    kinds = [r["kind"] for r in ledger.events()]
    assert ("sleep_mask_commit" in kinds) == (position == 6)


@pytest.mark.parametrize("hooked", [False, True], ids=["no_hook", "hook"])
def test_c18_between_4_and_5_in_d21s_shape_the_event_and_redo_restore_the_mask(tmp_path, hooked):
    # round 3, lens C MAJOR-4 (D21's C18 note): R2 writes no per-tick checkpoint, so position 5 is
    # driven by the pre-night checkpoint plus the event naming the mask: with R2's redo it reaches
    # the post-mask reference with one commit; without a hook it is pending and nothing is written
    prepared, store, ledger = crashed_run(tmp_path, 5)
    store = {"checkpoint": ToyNet().checkpoint()}
    event = sleep_event(prepared, prepared["mask_digest"])
    restored, written = restore(
        ledger.events(), store, events=[event], redo=redo if hooked else None
    )
    if hooked:
        assert [r["kind"] for r in written] == ["sleep_mask_commit"]
        assert restored == reference(post=True)
    else:
        assert written == [] and restored.pop("pending_redo") == [prepared]
        assert restored == reference(post=False)


@pytest.mark.parametrize("position", range(2, 5), ids=BOUNDARIES[2:5])
def test_c18_a_planted_restore_that_folds_uncommitted_verdicts_reds(tmp_path, position):
    prepared, store, ledger = crashed_run(tmp_path, position)
    verdict_rows = [r for r in ledger.events() if r["kind"] == "sleep_verdict"]
    assert verdict_rows  # boundary 2 onward wrote at least one verdict row before the crash
    planted = {
        "state": ToyNet().state(),
        "folded": {r["unit_id"]: r["verdict"] for r in verdict_rows},
    }
    assert sma.check_restored(planted, reference(post=False)) is not None


LAKE_AT = (
    [],
    ["sleep_mask_prepared"],
    ["sleep_mask_prepared", "sleep_verdict"],
    ["sleep_mask_prepared"] + ["sleep_verdict"] * 3,
    ["sleep_mask_prepared"] + ["sleep_verdict"] * 3,
    ["sleep_mask_prepared"] + ["sleep_verdict"] * 3,
    ["sleep_mask_prepared"] + ["sleep_verdict"] * 3 + ["sleep_mask_commit"],
)


@pytest.mark.parametrize("position", range(7), ids=BOUNDARIES)
def test_c18_each_boundary_leaves_its_exact_lake_and_restore_writes_only_after_4(
    tmp_path, position
):
    # panel-g6-a red (a)+(b): a boundary placed one step early or late changes the lake's kinds,
    # and a restore that completes a mask nothing checkpointed writes a row before boundary 5
    prepared, store, ledger = crashed_run(tmp_path, position)
    assert [r["kind"] for r in ledger.events()] == LAKE_AT[position]
    _, written = restore(ledger.events(), store)
    assert [r["kind"] for r in written] == (["sleep_mask_commit"] if position == 5 else [])


STATE_PLANTS = {
    "members": lambda s: {**s, "members": sorted({*s["members"], "u4"})},
    "labels": lambda s: {**s, "labels": {**s["labels"], "u1": "Z"}},
    "return_family": lambda s: {**s, "synapses": [*s["synapses"], ["return", "2", "0", 1]]},
    "weights": lambda s: {**s, "weights_digest": "0" * 64},
}


@pytest.mark.parametrize("field", sorted(STATE_PLANTS))
@pytest.mark.parametrize("post", [False, True])
def test_c18_a_planted_restore_with_the_right_fold_but_one_state_field_wrong_reds(field, post):
    # panel-g6-a red (c), lens C PARTIAL 1: a check_restored that compares the fold alone passes
    # every other C18 test; each named state field (membership, labels, a return-family synapse,
    # the weights digest) moved alone must red
    ref = reference(post=post)
    planted = {"state": STATE_PLANTS[field](ref["state"]), "folded": dict(ref["folded"])}
    assert planted["state"] != ref["state"]
    assert sma.check_restored(planted, ref) is not None


def verdicts_of(prepared):
    """One verdict per unit of the mask, each matching its side (A12 step 2)."""
    return [
        {
            "kind": "sleep_verdict",
            "sleep_id": prepared["sleep_id"],
            "unit_id": u,
            "verdict": side,
            "mask_digest": prepared["mask_digest"],
        }
        for side in ("kept", "pruned")
        for u in prepared[side]
    ]


def test_fold_keeps_the_later_of_two_committed_nights_and_matches_both_fields(tmp_path):
    # panel-g6-a red (d): a fold keeping the FIRST committed verdict (M2) reds on u3; a fold that
    # counts a verdict committed when any commit carries its sleep_id (M3) reds on u1
    net, store, ledger = fresh(tmp_path)
    p1 = prepared_row()
    sma.apply_transaction(ledger, net, p1, verdicts_of(p1), store=store)
    sibling = sma.prepare(SLEEP_ID, TICK + 1, kept=["u3"], pruned=["u1"])
    with pytest.raises(sma.InjectedCrash):
        sma.apply_transaction(ledger, net, sibling, verdicts_of(sibling), store=store, crash_at=3)
    assert sma.fold_verdicts(ledger.events()) == {"u1": "kept", "u3": "kept", "u2": "pruned"}
    p2 = sma.prepare("s1-n4", 60, kept=["u1"], pruned=["u3"])
    sma.apply_transaction(ledger, net, p2, verdicts_of(p2), store=store)
    assert sma.fold_verdicts(ledger.events()) == {"u1": "kept", "u3": "pruned", "u2": "pruned"}


def compact_digest(state):
    return hashlib.sha256(
        json.dumps(state, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def test_restore_completing_from_the_checkpoint_pins_the_post_apply_state_digest(tmp_path):
    # panel-g6-a red (f): a completion whose commit carries "none" (M6) or a pre-apply digest reds
    prepared, store, ledger = crashed_run(tmp_path, 5)
    _, written = restore(ledger.events(), store)
    assert written[0]["state_digest"] == compact_digest(reference(post=True)["state"])
    assert written[0]["state_digest"] == compact_digest(store["checkpoint"]["state"])


def test_the_resolver_built_before_the_apply_reads_the_lake_on_every_call(tmp_path):
    # panel-g6-a red (g): a resolver that snapshots the lake when built (M5) stays False
    net, store, ledger = fresh(tmp_path)
    prepared = prepared_row()
    resolve = sma.saved_record_resolver(tmp_path)
    assert resolve(SLEEP_ID, prepared["mask_digest"]) is False
    sma.apply_transaction(ledger, net, prepared, verdicts_for(prepared), store=store)
    assert resolve(SLEEP_ID, prepared["mask_digest"]) is True


@pytest.mark.parametrize(
    "bad", [{"mask_digest": "0" * 64}, {"sleep_id": SLEEP_ID + "x"}], ids=["digest", "sleep_id"]
)
def test_a12_a_verdict_naming_another_mask_or_night_is_refused_before_any_row_lands(tmp_path, bad):
    # lens C PARTIAL 5: the refusal must read the VALUES, not only the key's presence
    net, store, ledger = fresh(tmp_path)
    prepared = prepared_row()
    verdicts = verdicts_for(prepared)
    verdicts[1] = {**verdicts[1], **bad}
    with pytest.raises(ValueError):
        sma.apply_transaction(ledger, net, prepared, verdicts, store=store)
    assert ledger.events() == [] and net.state() == ToyNet().state()


def test_a12_a_prepared_row_edited_after_prepare_is_refused_before_any_row_lands(tmp_path):
    # panel-g6-a MAJOR-2: the transaction recomputes mask_digest(prepared); applying an edited row
    # under its old digest would commit a digest whose mask it did not apply
    net, store, ledger = fresh(tmp_path)
    # the edited body's verdicts are each on their side, so ONLY the digest recompute can refuse it
    prepared = {**prepared_row(), "kept": ["u1"], "pruned": ["u2", "u3"]}
    with pytest.raises(ValueError, match="digest"):
        sma.apply_transaction(ledger, net, prepared, verdicts_of(prepared), store=store)
    assert ledger.events() == [] and net.state() == ToyNet().state()


def _flip(verdicts):
    return [{**v, "verdict": "kept"} if v["unit_id"] == "u2" else v for v in verdicts]


VERDICT_SETS = {
    "wrong_side": _flip,
    "missing_unit": lambda vs: vs[:2],
    "extra_unit": lambda vs: [*vs, {**vs[0], "unit_id": "u9"}],
    "no_unit_id": lambda vs: [*vs[:2], {k: v for k, v in vs[2].items() if k != "unit_id"}],
    "empty": lambda vs: [],
    "duplicate_unit": lambda vs: [
        *vs,
        vs[0],
    ],  # round 4, lens C m5 (s26): a PIN, green on its parent
    "no_unit_id_no_verdict": lambda vs: [
        *vs[:2],
        {k: v for k, v in vs[2].items() if k not in ("unit_id", "verdict")},
    ],
}


@pytest.mark.parametrize("crash_at", [None, 2], ids=["no_crash", "crash_inside_2"])
@pytest.mark.parametrize("shape", sorted(VERDICT_SETS))
def test_a12_verdicts_must_cover_the_mask_each_on_its_side(tmp_path, shape, crash_at):
    # panel-g6-a MAJOR-3, lens C MAJOR-3 + MINOR m3, enforcer MAJOR-4: A12 step 2 is EVERY domain
    # unit's verdict; the unit set must equal kept + pruned and each verdict must match its side,
    # refused before boundary 0 (so crash_at=2 never fires on an empty list)
    net, store, ledger = fresh(tmp_path)
    prepared = prepared_row()
    verdicts = VERDICT_SETS[shape](verdicts_for(prepared))
    with pytest.raises(ValueError):
        sma.apply_transaction(ledger, net, prepared, verdicts, store=store, crash_at=crash_at)
    assert ledger.events() == [] and net.state() == ToyNet().state()


@pytest.mark.parametrize("crash_at", [-1, 7, "2", True])
def test_a12_a_crash_position_outside_0_to_6_is_refused_not_silently_committed(tmp_path, crash_at):
    # enforcer MINOR-4: an out-of-range crash_at would run the whole transaction and commit; round 3
    # (lens C m4, enforcer #7133 MINOR-4): True is no boundary, though `True in range(7)` holds
    net, store, ledger = fresh(tmp_path)
    prepared = prepared_row()
    with pytest.raises(ValueError):
        sma.apply_transaction(
            ledger, net, prepared, verdicts_for(prepared), store=store, crash_at=crash_at
        )
    assert ledger.events() == []


def test_a_mask_that_keeps_and_prunes_one_unit_is_refused(tmp_path):
    # round 3, panel-g6-a MINOR-4, lens C m2: a unit on both sides collapses to one side, so one
    # verdict commits it; prepare refuses the overlap, and the transaction refuses a forged row
    with pytest.raises(ValueError):
        sma.prepare(SLEEP_ID, TICK, kept=["u1"], pruned=["u1"])
    net, store, ledger = fresh(tmp_path)
    forged = {"kind": "sleep_mask_prepared", "sleep_id": SLEEP_ID, "tick": TICK}
    forged.update(kept=["u1"], pruned=["u1"], synapses=[])
    forged["mask_digest"] = mask_digest(forged)
    verdict = {**verdicts_of(forged)[1]}
    with pytest.raises(ValueError):
        sma.apply_transaction(ledger, net, forged, [verdict], store=store)
    assert ledger.events() == [] and net.state() == ToyNet().state()


@pytest.mark.parametrize("crash_at", [None, 2], ids=["no_crash", "crash_inside_2"])
def test_a_synapse_only_mask_with_no_verdict_is_refused_not_silently_committed(tmp_path, crash_at):
    # round 3, enforcer #7133 MINOR-4: a mask with no kept or pruned unit has an empty verdict set,
    # so boundary 2 can never fire and crash_at=2 commits silently; the empty set is refused
    net, store, ledger = fresh(tmp_path)
    prepared = sma.prepare(SLEEP_ID, TICK, synapses=[("feed", "0", "1", 0)])
    with pytest.raises(ValueError):
        sma.apply_transaction(ledger, net, prepared, [], store=store, crash_at=crash_at)
    assert ledger.events() == [] and net.state() == ToyNet().state()


def test_restore_refuses_a_checkpoint_without_state_by_name_not_keyerror(tmp_path):
    # lens C MAJOR-2: R2's r2.v1 checkpoint is {"schema", "tree"}; restore must refuse it with a
    # named reason (ValueError), never index a missing "state" (KeyError)
    prepared, store, ledger = crashed_run(tmp_path, 4)
    store = {"checkpoint": {"schema": "r2.v1", "tree": {}}}
    with pytest.raises(ValueError, match="state"):
        restore(ledger.events(), store)


def test_an_event_only_completion_without_a_redo_hook_is_pending_and_writes_nothing(tmp_path):
    # BLOCK (#6943 BLOCK-2, #6946 BLOCK-1, enforcer MAJOR-1), ruling #6977: crash 4 plus a progress
    # event naming the mask, and no redo hook: no permanent commit (never state_digest "none"), the
    # result says pending_redo, and the mask's verdicts stay out of the fold and the saved records
    prepared, store, ledger = crashed_run(tmp_path, 4)
    event = sleep_event(prepared, prepared["mask_digest"])
    result, written = restore(ledger.events(), store, events=[event])
    assert written == []
    assert result["pending_redo"] == [prepared]
    assert result["state"] == ToyNet().state() and result["folded"] == {}
    assert sma.save_unit_records(ledger) == []  # u2 is never saved 'pruned' while still a member


def test_a_sleep_row_planted_in_the_g6_rows_is_not_read_as_a_progress_event(tmp_path):
    # lens C MAJOR-1: R2's events live on the episode lake, not in G6's rows; a `sleep` row inside
    # `rows` is no carrier, so restore resolves the mask from the checkpoint alone (rolled back)
    prepared, store, ledger = crashed_run(tmp_path, 4)
    ledger.record_event(sleep_event(prepared, prepared["mask_digest"]))
    result, written = restore(ledger.events(), store, redo=redo)
    assert written == [] and result == reference(post=False)


@pytest.mark.parametrize("last", ["mask", "none"])
def test_the_latest_progress_event_at_the_key_decides(tmp_path, last):
    # panel-g6-a red (e), ruling #6977 O3(i): two events at one (sleep_id, tick); a restore that
    # reads the FIRST event (M4) completes the wrong one
    prepared, store, ledger = crashed_run(tmp_path, 4)
    digests = [sma.SENTINEL, prepared["mask_digest"]]
    if last == "none":
        digests.reverse()
    events = [sleep_event(prepared, d) for d in digests]
    result, written = restore(ledger.events(), store, events=events, redo=redo)
    assert len(written) == (1 if last == "mask" else 0)
    assert result == reference(post=last == "mask")


def test_a_checkpoint_holding_the_mask_wins_over_a_sentinel_event(tmp_path):
    # enforcer MAJOR-2, lens C PARTIAL 4: R2 emits "none" on every learner-affecting sleep tick; at
    # crash 5 the checkpoint already holds the post-mask state, so a "none" event must not roll the
    # mask back under a post-mask state (no redo is needed: the checkpoint is post-apply)
    prepared, store, ledger = crashed_run(tmp_path, 5)
    event = sleep_event(prepared, sma.SENTINEL)
    result, written = restore(ledger.events(), store, events=[event])
    assert [r["kind"] for r in written] == ["sleep_mask_commit"]
    assert written[0]["state_digest"] == compact_digest(reference(post=True)["state"])
    assert result == reference(post=True)


@pytest.mark.parametrize("hooked", [False, True], ids=["no_hook", "hook"])
def test_a_checkpoint_naming_the_mask_completes_it_even_when_the_event_names_it_too(
    tmp_path, hooked
):
    # round 3, panel-g6-a BLOCK-1 (mutant N13), lens C MAJOR-1 (r08), enforcer #7133 MAJOR-1: D21
    # writes the event at step 4 beside the checkpoint, so at crash 5 BOTH name the mask. The
    # checkpoint is post-apply: restore completes from it and never hands a post-apply state to
    # redo (a double apply)
    prepared, store, ledger = crashed_run(tmp_path, 5)
    calls = []

    def recording(prepared, state):
        calls.append(prepared)
        return redo(prepared, state)

    event = sleep_event(prepared, prepared["mask_digest"])
    result, written = restore(
        ledger.events(), store, events=[event], redo=recording if hooked else None
    )
    assert calls == []
    assert [r["kind"] for r in written] == ["sleep_mask_commit"]
    assert written[0]["state_digest"] == compact_digest(reference(post=True)["state"])
    assert result == reference(post=True)


def applied(*masks):
    """The toy network's state after `masks` are applied in order to a fresh one."""
    net = ToyNet()
    for mask in masks:
        net.apply_mask(mask)
    return net.state()


def test_an_event_proved_mask_rolls_back_once_a_later_mask_is_named_by_the_checkpoint(tmp_path):
    # round 3, lens C MAJOR-1 (probe Q3), REVISED round 5 (ruling #7453, one rule): mask A is
    # event-proved; mask B, LATER in the lake, is what the checkpoint names, so B ran on a network
    # that never held A. A resolves rolled back (never redone, never refused); B completes from
    # the checkpoint
    prepared, store, ledger = crashed_run(tmp_path, 4)
    later = sma.prepare(SLEEP_ID, TICK + 1, kept=["u1"], pruned=["u3"])
    with pytest.raises(sma.InjectedCrash):
        sma.apply_transaction(ledger, ToyNet(), later, verdicts_of(later), store=store, crash_at=5)
    event = sleep_event(prepared, prepared["mask_digest"])
    result, written = restore(ledger.events(), store, events=[event], redo=prune)
    assert [r["mask_digest"] for r in written] == [later["mask_digest"]]
    assert result == {"state": applied(later), "folded": {"u1": "kept", "u3": "pruned"}}


def test_an_event_naming_the_mask_wins_over_a_checkpoint_naming_another(tmp_path):
    # lens C PARTIAL 4: the event is later than the checkpoint (D21), so a checkpoint-first restore
    # that trusts any non-sentinel checkpoint digest reds here
    prepared, store, ledger = crashed_run(tmp_path, 4)
    store["checkpoint"] = {**store["checkpoint"], "applied_mask_digest": "f" * 64}
    event = sleep_event(prepared, prepared["mask_digest"])
    result, written = restore(ledger.events(), store, events=[event], redo=redo)
    assert [r["kind"] for r in written] == ["sleep_mask_commit"]
    assert result == reference(post=True)


def test_a_committed_sibling_mask_at_the_same_key_rolls_the_other_back_never_raises(tmp_path):
    # ruling #6977 O3(ii), panel-g6-a MAJOR-1, lens C MAJOR-4, enforcer MAJOR-3: mask A crashed
    # before step 3; mask B, prepared AND committed at the same (sleep_id, tick), is what the event
    # names. A resolves ROLLED BACK on every restore instead of wedging the lake with a ValueError
    prepared, store, ledger = crashed_run(tmp_path, 3)
    sibling = sma.prepare(SLEEP_ID, TICK, kept=["u1", "u2"], pruned=["u3"])
    net = ToyNet()
    sma.apply_transaction(ledger, net, sibling, verdicts_of(sibling), store=store)
    event = sleep_event(sibling, sibling["mask_digest"])
    assert sma.check_applied_mask({**event, "tick": TICK}, ledger.events()) is None
    result, written = restore(ledger.events(), store, events=[event], redo=redo)
    assert written == []
    assert result == {"state": net.state(), "folded": {"u1": "kept", "u2": "kept", "u3": "pruned"}}


@pytest.mark.parametrize("hooked", [False, True], ids=["no_hook", "hook"])
def test_an_uncommitted_retry_named_by_the_event_rolls_the_first_try_back_never_raises(
    tmp_path, hooked
):
    # round 3, panel-g6-a MAJOR-1, lens C MAJOR-2(b), enforcer #7133 MAJOR-2: A crashed at 3 and was
    # rolled back; retry B, prepared at the SAME (sleep_id, tick), crashed at 4 and the event names
    # B. A must resolve rolled back (else every boot raises on it: P4b keeps both rows), and B is
    # pending without a hook or completed with one
    prepared, store, ledger = crashed_run(tmp_path, 3)
    retry = sma.prepare(SLEEP_ID, TICK, kept=["u1", "u2"], pruned=["u3"])
    with pytest.raises(sma.InjectedCrash):
        sma.apply_transaction(ledger, ToyNet(), retry, verdicts_of(retry), store=store, crash_at=4)
    event = sleep_event(retry, retry["mask_digest"])
    result, written = restore(ledger.events(), store, events=[event], redo=redo if hooked else None)
    if hooked:
        net = ToyNet()
        net.apply_mask(retry)
        assert [r["mask_digest"] for r in written] == [retry["mask_digest"]]
        assert result == {
            "state": net.state(),
            "folded": {"u1": "kept", "u2": "kept", "u3": "pruned"},
        }
    else:
        assert written == [] and result["pending_redo"] == [retry]
        assert result["state"] == ToyNet().state() and result["folded"] == {}


def test_an_event_naming_a_mask_committed_at_another_tick_is_refused_visibly(tmp_path):
    # round 3, panel-g6-a MAJOR-2, lens C MAJOR-2(a), enforcer #7133 MINOR-1: a sibling is a mask
    # prepared at THIS (sleep_id, tick); a digest committed at another tick of the night is what
    # check_applied_mask refuses (applied_mask_not_prepared), so restore refuses it too (P2)
    prepared, store, ledger = crashed_run(tmp_path, 4)
    other = sma.prepare(SLEEP_ID, TICK + 3, kept=["u1"], pruned=["u3"])
    other_store = {"checkpoint": ToyNet().checkpoint()}
    sma.apply_transaction(ledger, ToyNet(), other, verdicts_of(other), store=other_store)
    event = {**sleep_event(other, other["mask_digest"]), "tick": str(TICK)}
    rows = ledger.events()
    assert sma.check_applied_mask({**event, "tick": TICK}, rows) == sma.APPLIED_NOT_PREPARED
    with pytest.raises(ValueError):
        restore(rows, store, events=[event], redo=redo)


def test_an_event_at_another_tick_does_not_resolve_the_mask(tmp_path):
    # ruling #6977 O3 keying (D21 item 2's redo key): a later tick's event cannot complete this
    # tick's mask; a restore keyed on sleep_id alone completes it here
    prepared, store, ledger = crashed_run(tmp_path, 4)
    event = {**sleep_event(prepared, prepared["mask_digest"]), "tick": str(TICK + 1)}
    result, written = restore(ledger.events(), store, events=[event], redo=redo)
    assert written == [] and result == reference(post=False)


def test_a_non_sleep_row_at_the_key_is_not_read_as_the_latest_progress_event(tmp_path):
    # round 3, panel-g6-a MINOR-5 (P7), lens C m1, enforcer #7133 MINOR-2: only R2's `sleep` kind is
    # a progress event; another kind at the same (sleep_id, tick), later in the list, must not read
    # as the sentinel and roll back the completion the sleep event proves
    # RE-POINTED round 7 (ruling #7706 (1)): ANY R2 event after the latest at-key event is later
    # evidence, so the later row now sends A to the state proof; the checkpoint state carries A
    # (sentinel digest, A's witness u2 gone), so A completes from it. Read as the sentinel, the
    # row would roll A back
    prepared, store, ledger = crashed_run(tmp_path, 4)
    other = {**sleep_event(prepared, prepared["mask_digest"]), "kind": "episode"}
    del other["applied_mask_digest"]
    events = [sleep_event(prepared, prepared["mask_digest"]), other]
    store = {"checkpoint": {"applied_mask_digest": sma.SENTINEL, "state": applied(prepared)}}
    result, written = restore(ledger.events(), store, events=events)
    assert [r["kind"] for r in written] == ["sleep_mask_commit"]
    assert result == reference(post=True)


@pytest.mark.parametrize("tick", [None, "4l"], ids=["no_tick", "not_an_int"])
def test_a_progress_event_whose_tick_is_not_an_integer_is_refused_by_name(tmp_path, tick):
    # round 3, panel-g6-a mutant N17 + MINOR-5, enforcer #7133 MINOR-2: the key compares ticks as
    # integers (R2 emits a string); a tick that is no integer is refused naming the tick, never a
    # bare TypeError and never a silent non-match (a str-compare key skips it and rolls back)
    prepared, store, ledger = crashed_run(tmp_path, 4)
    event = {**sleep_event(prepared, prepared["mask_digest"]), "tick": tick}
    with pytest.raises(ValueError, match="tick"):
        restore(ledger.events(), store, events=[event], redo=redo)


def test_two_commit_less_prepared_rows_with_one_digest_get_one_commit(tmp_path):
    # enforcer MINOR-3: the same mask prepared twice (a retried night that crashed twice at 5) is
    # ONE mask; restore must count the commit it is about to write, not only the lake's
    prepared, store, ledger = crashed_run(tmp_path, 5)
    with pytest.raises(sma.InjectedCrash):
        sma.apply_transaction(
            ledger, ToyNet(), prepared, verdicts_for(prepared), store=store, crash_at=5
        )
    _, written = restore(ledger.events(), store)
    assert [r["kind"] for r in written] == ["sleep_mask_commit"]


def test_one_mask_prepared_twice_and_crashed_at_4_twice_is_pending_once(tmp_path):
    # round 3, panel-g6-a MINOR-6: pending_redo is keyed like the commits, so a caller that redoes
    # each entry never applies one mask twice
    prepared, store, ledger = crashed_run(tmp_path, 4)
    with pytest.raises(sma.InjectedCrash):
        sma.apply_transaction(
            ledger, ToyNet(), prepared, verdicts_for(prepared), store=store, crash_at=4
        )
    event = sleep_event(prepared, prepared["mask_digest"])
    result, written = restore(ledger.events(), store, events=[event])
    assert written == [] and result["pending_redo"] == [prepared]


def test_a_redo_hook_that_does_not_prove_the_apply_is_refused_and_writes_nothing(tmp_path):
    # round 3, panel-g6-a MINOR-3: restore trusted redo's output blindly, so a no-op hook got a
    # commit and the folded verdicts over a pre-mask state. The hook returns the checkpoint-shaped
    # proof the checkpoint path reads; one that does not name the mask is refused, nothing written
    prepared, store, ledger = crashed_run(tmp_path, 4)
    rows = ledger.events()

    def noop(prepared, state):
        return {"applied_mask_digest": sma.SENTINEL, "state": state}

    event = sleep_event(prepared, prepared["mask_digest"])
    with pytest.raises(ValueError, match="redo"):
        restore(rows, store, events=[event], redo=noop)
    assert ledger.events() == rows


def test_a_checkpoint_naming_one_mask_and_an_event_naming_its_retry_is_refused(tmp_path):
    # round 4, enforcer #7254 MINOR-1, panel-g6-a MAJOR-2 (Q2), lens C MAJOR-1: A crashed at 5 (the
    # checkpoint names A), retry B at the SAME (sleep_id, tick) crashed at 4 and the event names B.
    # Checkpoint-first committed A, then redid B over post-A: two commits at one key. Refused
    prepared, store, ledger = crashed_run(tmp_path, 5)
    retry = sma.prepare(SLEEP_ID, TICK, kept=["u1", "u2"], pruned=["u3"])
    with pytest.raises(sma.InjectedCrash):
        sma.apply_transaction(ledger, ToyNet(), retry, verdicts_of(retry), store=store, crash_at=4)
    rows = ledger.events()
    event = sleep_event(retry, retry["mask_digest"])
    with pytest.raises(ValueError, match=both_named(prepared["mask_digest"], retry["mask_digest"])):
        restore(rows, store, events=[event], redo=prune)
    assert ledger.events() == rows


def test_a_stale_event_naming_one_mask_and_a_checkpoint_naming_its_retry_completes_the_retry(
    tmp_path,
):
    # round 4, lens C MAJOR-1 (cr1, the converse order): the event names Y, the retry Z at the same
    # key crashed at 5 so the checkpoint names Z. Event-first redid Y over post-Z, both committed
    # RE-POINTED round 6 (O13 = COMPLETE, scoped, ruling #7551 (3)): Y has later evidence (Z's
    # row) and Z's state does not prove it, so Y resolves rolled back and is no rival; Z completes
    # from the checkpoint, ONE commit at the key (round 4 refused on every boot: the AZ wedge)
    prepared, store, ledger = crashed_run(tmp_path, 4)
    retry = sma.prepare(SLEEP_ID, TICK, kept=["u1", "u2"], pruned=["u3"])
    with pytest.raises(sma.InjectedCrash):
        sma.apply_transaction(ledger, ToyNet(), retry, verdicts_of(retry), store=store, crash_at=5)
    event = sleep_event(prepared, prepared["mask_digest"])
    result, written = restore(ledger.events(), store, events=[event], redo=prune)
    assert [r["mask_digest"] for r in written] == [retry["mask_digest"]]
    assert result == {
        "state": applied(retry),
        "folded": {"u1": "kept", "u2": "kept", "u3": "pruned"},
    }


def test_an_event_completion_beside_a_committed_mask_at_the_same_key_is_refused(tmp_path):
    # round 4, brief item 1 ("one key never ends with two committed masks"): A committed at the key;
    # retry B at the same key crashed at 4 and the event names B. In D21's shape (no per-tick
    # checkpoint) the checkpoint is pre-night, so nothing but the committed sibling can refuse B
    net, store, ledger = fresh(tmp_path)
    first = prepared_row()
    sma.apply_transaction(ledger, net, first, verdicts_of(first), store=store)
    retry = sma.prepare(SLEEP_ID, TICK, kept=["u1", "u2"], pruned=["u3"])
    by_hand(ledger, retry)
    rows = ledger.events()
    store = {"checkpoint": ToyNet().checkpoint()}
    event = sleep_event(retry, retry["mask_digest"])
    with pytest.raises(ValueError, match=both_named(first["mask_digest"], retry["mask_digest"])):
        restore(rows, store, events=[event], redo=prune)


@pytest.mark.parametrize("hooked", [False, True], ids=["no_hook", "hook"])
def test_an_earlier_nights_pending_mask_rolls_back_under_a_later_committed_night(tmp_path, hooked):
    # round 4, panel-g6-a MAJOR-1 (Q1); REVISED round 5 (lens C W1-W4, ruling #7453): night A
    # prunes u2 and crashes at 4; boot 1 has no hook, so A is pending and the brain runs on the
    # pre-A network; night B (another sleep_id) keeps u2 and commits. Round 4 refused on boot 2 and
    # on every boot after it (append-only lake: a permanent wedge). A resolves rolled back on boot
    # 2, hook or not; nothing is written and boot 3 equals boot 2
    prepared, store, ledger = crashed_run(tmp_path, 4)
    event = sleep_event(prepared, prepared["mask_digest"])
    first, _ = restore(ledger.events(), store, events=[event])
    assert first["pending_redo"] == [prepared]
    night_b = sma.prepare("s1-n4", 90, kept=["u1", "u2"], pruned=["u3"])
    sma.apply_transaction(ledger, ToyNet(), night_b, verdicts_of(night_b), store=store)
    rows = ledger.events()
    hook = prune if hooked else None
    boot_2 = restore(rows, store, events=[event], redo=hook)
    assert boot_2 == (
        {"state": applied(night_b), "folded": {"u1": "kept", "u2": "kept", "u3": "pruned"}},
        [],
    )
    assert restore(rows, store, events=[event], redo=hook) == boot_2


def test_a_pending_mask_is_not_redone_under_a_later_mask_of_the_same_night(tmp_path):
    # round 5, lens C T1 (replaces round 4's two-redo threading pin, 494bae28, now unreachable):
    # boot 1 left A (tick 41) pending, the night went on under its sleep_id on the pre-A network,
    # and B (tick 50) crashed at 4, its event naming B. Round 4 redid A, then B over post-A
    # ([u1]); the network that wrote B's event held [u1, u2]. Only B is redone
    prepared, store, ledger = crashed_run(tmp_path, 4)
    later = sma.prepare(SLEEP_ID, 50, kept=["u1", "u2"], pruned=["u3"])
    with pytest.raises(sma.InjectedCrash):
        sma.apply_transaction(ledger, ToyNet(), later, verdicts_of(later), store=store, crash_at=4)
    events = [
        sleep_event(prepared, prepared["mask_digest"]),
        sleep_event(later, later["mask_digest"]),
    ]
    result, written = restore(ledger.events(), store, events=events, redo=prune)
    assert {r["mask_digest"]: r["state_digest"] for r in written} == {
        later["mask_digest"]: compact_digest(applied(later)),
    }
    assert result == {
        "state": applied(later),
        "folded": {"u1": "kept", "u2": "kept", "u3": "pruned"},
    }


@pytest.mark.parametrize("evidence", ["later_night_event", "checkpoint_cursor"])
def test_an_earlier_pending_mask_rolls_back_under_a_later_maskless_night(tmp_path, evidence):
    # round 5, panel-g6-a MAJOR-1 (P3 lake), ruling #7453: night A crashed at 4 and boot 1 left it
    # pending; night s1-n4 applied NO mask (no prepared row, its event carries the sentinel) and
    # moved the checkpoint (u2 relearned). Either the later night's event or a checkpoint whose
    # cursor is past A's event (round 6, ruling #7551 (1): lake order; the raw-tick case was a lake
    # R2 cannot produce) is later evidence: A resolves rolled back on the moved checkpoint, nothing
    # is written, never redone over the night that relearned u2
    prepared, store, ledger = crashed_run(tmp_path, 4)
    event = {**sleep_event(prepared, prepared["mask_digest"]), "event_id": "1-5"}
    net = ToyNet()
    net.labels["u2"] = "B-relearned"
    store = {"checkpoint": net.checkpoint()}
    events = [event]
    if evidence == "later_night_event":
        events.append(
            {"kind": "sleep", "sleep_id": "s1-n4", "tick": "90", "applied_mask_digest": "none"}
        )
    else:
        # round 7: a cursor is one event's R2 order (ruling #7706 (3)), so event 1-6 exists
        events.append({"kind": "turn", "event_id": "1-6"})
        store["checkpoint"]["cursor"] = [1, 6]
    result, written = restore(ledger.events(), store, events=events, redo=prune)
    assert written == [] and result == {"state": net.state(), "folded": {}}


def proved_with(**fields):
    """A redo that applies the mask, then overrides the named fields of its proof's state."""

    def hook(prepared, state):
        proof = prune(prepared, state)
        return {**proof, "state": {**proof["state"], **fields}}

    return hook


BAD_PROOFS = {
    "none": lambda p, s: None,
    "tuple": lambda p, s: (p["mask_digest"], s),
    "no_state": lambda p, s: {"applied_mask_digest": p["mask_digest"]},
    "no_members": lambda p, s: {
        "applied_mask_digest": p["mask_digest"],
        "state": {k: v for k, v in s.items() if k != "members"},
    },
    "identity": lambda p, s: {"applied_mask_digest": p["mask_digest"], "state": s},
    # round 5, panel-g6-a MINOR-2 (P5a/P5b/P8a/P8b) = lens C m2: members that are no list or tuple,
    # a kept unit dropped, or the mask's synapse bit left unapplied
    "members_none": proved_with(members=None),
    "members_str": proved_with(members="u1u3"),
    "kept_dropped": proved_with(members=[]),
    "synapse_unapplied": proved_with(synapses=ToyNet().state()["synapses"]),
}


@pytest.mark.parametrize("shape", sorted(BAD_PROOFS))
def test_a_redo_proof_that_is_no_mapping_or_still_holds_a_pruned_unit_is_refused_by_name(
    tmp_path, shape
):
    # round 4, enforcer #7254 NIT-1, panel-g6-a MINOR-3 (R8) + MINOR-2 (Q5), lens C m2 (s13) and
    # MAJOR-2: a hook on the old contract (None, a tuple) raised AttributeError; a proof without
    # state raised KeyError under s13; a hook that names the mask but hands back its input state
    # committed a mask never applied. Each reads as the named 'redo did not prove' refusal
    prepared, store, ledger = crashed_run(tmp_path, 4)
    rows = ledger.events()
    event = sleep_event(prepared, prepared["mask_digest"])
    with pytest.raises(ValueError, match="redo did not prove"):
        restore(rows, store, events=[event], redo=BAD_PROOFS[shape])
    assert ledger.events() == rows


def test_a_malformed_tick_at_another_sleep_id_does_not_refuse_this_key(tmp_path):
    # round 4, lens C m3 (s11): _at_key reads the sleep_id before the tick, so an event at ANOTHER
    # night with no tick is no row at this key; reading the tick first refuses it. A PIN (green on
    # its parent)
    prepared, store, ledger = crashed_run(tmp_path, 4)
    own = sleep_event(prepared, prepared["mask_digest"])
    stray = {**own, "sleep_id": "s9-n1", "tick": None}
    result, written = restore(ledger.events(), store, events=[stray, own], redo=redo)
    assert [r["kind"] for r in written] == ["sleep_mask_commit"]
    assert result == reference(post=True)


def test_r2s_zero_padded_tick_spelling_names_the_same_key(tmp_path):
    # round 4, panel-g6-a MINOR-6 (N17 residual), lens C s09: the key compares ticks as integers, so
    # "041" is tick 41; a str compare kept after the refusal writes nothing here. A PIN (green on
    # its parent)
    prepared, store, ledger = crashed_run(tmp_path, 4)
    event = {**sleep_event(prepared, prepared["mask_digest"]), "tick": "041"}
    result, written = restore(ledger.events(), store, events=[event], redo=redo)
    assert [r["kind"] for r in written] == ["sleep_mask_commit"]
    assert result == reference(post=True)


@pytest.mark.parametrize("tick", [True, 41.9, " 41"], ids=["bool", "float", "padded"])
def test_a_tick_that_is_no_int_or_digit_string_is_refused_by_name(tmp_path, tick):
    # round 4, lens C m6 [cr]: int() admitted True (tick 1, a silent non-match), 41.9 and " 41"
    # (both completed tick 41). R2 spells the tick str(int) (Brain._r2_sleep_learning); anything
    # but an int or an ASCII digit string is refused naming the tick
    prepared, store, ledger = crashed_run(tmp_path, 4)
    event = {**sleep_event(prepared, prepared["mask_digest"]), "tick": tick}
    with pytest.raises(ValueError, match="tick"):
        restore(ledger.events(), store, events=[event], redo=redo)


def test_the_applied_mask_check_refuses_an_event_without_a_tick_by_name():
    # round 4, lens C m4 (Q3): the re-exported check (ruling 33) raised a raw TypeError on the KEY
    # side's int(None) while restore refuses the same event by name; both readers now agree
    prepared = prepared_row()
    commit = {
        "kind": "sleep_mask_commit",
        "sleep_id": SLEEP_ID,
        "mask_digest": prepared["mask_digest"],
        "state_digest": "ab" * 32,
    }
    event = {"applied_mask_digest": prepared["mask_digest"], "sleep_id": SLEEP_ID, "tick": None}
    with pytest.raises(ValueError, match="tick"):
        sma.check_applied_mask(event, [prepared, commit])
    # round 5, lens C m4: the uncommitted digest returned APPLIED_UNCOMMITTED before the tick was
    # read; one malformed event gets one outcome whatever digest it names
    with pytest.raises(ValueError, match="tick"):
        sma.check_applied_mask(event, [prepared])


def test_a12_an_iterator_of_verdicts_transacts_like_the_list(tmp_path):
    # round 4, panel-g6-a MINOR-5 (Q7c): validation consumed an iterator, then refused the valid set
    net, store, ledger = fresh(tmp_path)
    prepared = prepared_row()
    sma.apply_transaction(ledger, net, prepared, iter(verdicts_for(prepared)), store=store)
    kinds = [r["kind"] for r in ledger.events()]
    assert kinds == ["sleep_mask_prepared"] + ["sleep_verdict"] * 3 + ["sleep_mask_commit"]


def test_a12_one_night_keys_by_str_in_the_verdict_check_and_the_saved_records(tmp_path):
    # round 4, lens C m6 [cr]: _commits, _at_key, the fold and mask_committed key by str(), but the
    # verdict check and save_unit_records compared raw values, so a night whose sleep_id is 7 in one
    # row and "7" in another was refused (an honest verdict) or saved twice
    net, store, ledger = fresh(tmp_path)
    prepared = sma.prepare(7, TICK, kept=["u1", "u3"], pruned=["u2"])
    verdicts = [{**v, "sleep_id": "7"} for v in verdicts_of(prepared)]
    sma.apply_transaction(ledger, net, prepared, verdicts, store=store)
    payload = {"unit_id": "u1", "sleep_id": 7, "mask_digest": prepared["mask_digest"]}
    ledger.record_sleep_save({**payload, "verdict": "kept"})
    assert sorted(r["unit_id"] for r in sma.save_unit_records(ledger)) == ["u2", "u3"]


def test_a12_a_forged_mask_keeping_1_and_pruning_1_is_refused_by_name(tmp_path):
    # round 4, lens C n1 [cr]: the raw overlap check passed kept=[1], pruned=["1"] and sorted()
    # raised a bare TypeError; the overlap is read through str(), as prepare reads it
    net, store, ledger = fresh(tmp_path)
    forged = {"kind": "sleep_mask_prepared", "sleep_id": SLEEP_ID, "tick": TICK}
    forged.update(kept=[1], pruned=["1"], synapses=[])
    forged["mask_digest"] = mask_digest(forged)
    verdicts = verdicts_of(forged)
    with pytest.raises(ValueError, match="keeps and prunes"):
        sma.apply_transaction(ledger, net, forged, verdicts, store=store)
    assert ledger.events() == []


def test_expected_mask_is_the_latest_committed_mask_at_the_key(tmp_path):
    # round 4, lens C s30: two masks committed at one (sleep_id, tick), which only a hand-written
    # or forged lake holds (round 5: apply_transaction refuses it); the slot carries the LATER one,
    # as the fold keeps the later verdicts. A PIN (green on its parent): it kills
    # first-committed-wins
    net, store, ledger = fresh(tmp_path)
    first = prepared_row()
    sma.apply_transaction(ledger, net, first, verdicts_of(first), store=store)
    second = sma.prepare(SLEEP_ID, TICK, kept=["u1"], pruned=["u3"])
    by_hand(ledger, second, committed=True)
    assert sma.expected_mask(ledger.events(), SLEEP_ID, TICK) == second["mask_digest"]


def test_an_earlier_nights_pending_mask_rolls_back_before_a_later_event_proved_night(tmp_path):
    # round 4 self-review (correctness); REVISED round 5 (ruling #7453): night A is pending at boot
    # 1; night B (another sleep_id, a later night: Brain._r2_sleep_learning mints one per night)
    # keeps u2 and crashes at 4, its event naming B. Boot 2 redid A, then B over post-A (round 4
    # refused instead); A resolves rolled back and only B is redone, onto the checkpoint's state
    prepared, store, ledger = crashed_run(tmp_path, 4)
    event = sleep_event(prepared, prepared["mask_digest"])
    night_b = sma.prepare("s1-n4", 90, kept=["u1", "u2"], pruned=["u3"])
    with pytest.raises(sma.InjectedCrash):
        sma.apply_transaction(
            ledger, ToyNet(), night_b, verdicts_of(night_b), store=store, crash_at=4
        )
    events = [event, sleep_event(night_b, night_b["mask_digest"])]
    result, written = restore(ledger.events(), store, events=events, redo=prune)
    assert [r["mask_digest"] for r in written] == [night_b["mask_digest"]]
    assert result == {
        "state": applied(night_b),
        "folded": {"u1": "kept", "u2": "kept", "u3": "pruned"},
    }


def forged(kept, pruned):
    """A hand-built prepared row at (SLEEP_ID, TICK); prepare str()s unit ids, a forge need not."""
    row = {"kind": "sleep_mask_prepared", "sleep_id": SLEEP_ID, "tick": TICK}
    row.update(kept=kept, pruned=pruned, synapses=[])
    row["mask_digest"] = mask_digest(row)
    return row


def test_a12_unit_ids_key_by_str_in_the_verdict_check(tmp_path):
    # round 4 self-review (api-usage P0, consistency P2): the verdict check looked unit ids up raw
    # while the fold and the saved records key them by str(); a forged row's unit 1 with its
    # verdict on "1" transacts, and a set missing a unit is refused by name, never a TypeError
    net, store, ledger = fresh(tmp_path)
    mask = forged([1], ["u2"])
    verdicts = [{**v, "unit_id": str(v["unit_id"])} for v in verdicts_of(mask)]
    with pytest.raises(ValueError, match="every unit"):
        sma.apply_transaction(ledger, net, mask, verdicts[1:], store=store)
    assert ledger.events() == []
    sma.apply_transaction(ledger, net, mask, verdicts, store=store)
    assert sma.fold_verdicts(ledger.events()) == {"1": "kept", "u2": "pruned"}


def test_a_redo_proof_is_read_against_the_pruned_ids_by_str(tmp_path):
    # round 4 self-review (api-usage P1): _unproved str()ed the members but not the pruned ids, so
    # a mask pruning unit 2 accepted a proof whose members still held 2. Round 5, panel-g6-a MINOR-1
    # (U5): the round-4 forge pruned an INT 2 beside int members, so a raw compare passed it too;
    # prepare stores the pruned id as "2", and the hook hands back the int members [1, 2]
    net, store, ledger = fresh(tmp_path)
    mask = sma.prepare(SLEEP_ID, TICK, kept=[1], pruned=[2])
    assert mask["pruned"] == ["2"]
    ledger.record_event(mask)
    rows = ledger.events()

    def holds_two(p, s):
        return {"applied_mask_digest": p["mask_digest"], "state": {**s, "members": [1, 2]}}

    event = sleep_event(mask, mask["mask_digest"])
    with pytest.raises(ValueError, match="redo did not prove .*pruned unit"):
        restore(rows, store, events=[event], redo=holds_two)


@pytest.mark.parametrize(
    "tick", [True, 41.9, " 41", -1], ids=["bool", "float", "padded", "negative"]
)
def test_prepare_refuses_a_tick_the_readers_refuse(tick):
    # round 4 self-review (consistency P3): prepare accepted ticks the readers refuse, storing them
    # under a coerced key (True as 1, 41.9 as 41); the writer shares the readers' rule. Round 5,
    # lens C m3: int -1 was accepted while R2's own spelling "-1" was refused; R2's counter is >= 0
    with pytest.raises(ValueError, match="tick"):
        sma.prepare(SLEEP_ID, tick, kept=["u1"], pruned=["u2"])


def test_an_earlier_pending_mask_rolls_back_under_a_later_committed_night_the_checkpoint_left(
    tmp_path,
):
    # round 4 self-review PIN (coverage L3); REVISED round 5 (ruling #7453): the later night is
    # committed but the checkpoint no longer names it (D21's pre-night checkpoint); the later
    # prepared row alone rolls the earlier mask back, never redone onto the checkpoint
    prepared, store, ledger = crashed_run(tmp_path, 4)
    night_b = sma.prepare("s1-n4", 90, kept=["u1", "u2"], pruned=["u3"])
    sma.apply_transaction(ledger, ToyNet(), night_b, verdicts_of(night_b), store=store)
    store = {"checkpoint": ToyNet().checkpoint()}
    event = sleep_event(prepared, prepared["mask_digest"])
    result, written = restore(ledger.events(), store, events=[event], redo=prune)
    assert written == []
    assert result == {
        "state": ToyNet().state(),
        "folded": {"u1": "kept", "u2": "kept", "u3": "pruned"},
    }


def test_a_redo_proof_naming_another_mask_is_refused_even_with_a_pruned_state(tmp_path):
    # round 4 self-review PIN (coverage U2): the proof's state is correctly pruned but it names
    # another mask; only the digest clause refuses it
    prepared, store, ledger = crashed_run(tmp_path, 4)

    def other_mask(p, s):
        return {**prune(p, s), "applied_mask_digest": "ab" * 32}

    event = sleep_event(prepared, prepared["mask_digest"])
    with pytest.raises(ValueError, match="redo did not prove"):
        restore(ledger.events(), store, events=[event], redo=other_mask)


def test_a_redo_proof_that_prunes_only_part_of_the_mask_is_refused(tmp_path):
    # round 4 self-review PIN (coverage U6): ANY pruned unit still a member refuses the proof, not
    # only all of them
    net, store, ledger = fresh(tmp_path)
    mask = sma.prepare(SLEEP_ID, TICK, kept=["u1"], pruned=["u2", "u3"])
    with pytest.raises(sma.InjectedCrash):
        sma.apply_transaction(ledger, net, mask, verdicts_of(mask), store=store, crash_at=4)

    def half(p, s):
        return {"applied_mask_digest": p["mask_digest"], "state": {**s, "members": ["u1", "u3"]}}

    event = sleep_event(mask, mask["mask_digest"])
    with pytest.raises(ValueError, match="redo did not prove"):
        restore(ledger.events(), store, events=[event], redo=half)


@pytest.mark.parametrize("tick", ["٤١", "½"], ids=["arabic_indic", "vulgar_half"])
def test_a_non_ascii_digit_tick_is_refused_by_name(tmp_path, tick):
    # round 4 self-review PIN (coverage T3/T4): int() reads Arabic-Indic "41" as 41, and isnumeric()
    # admits a fraction int() then rejects unnamed; only an ASCII digit string is a tick
    prepared, store, ledger = crashed_run(tmp_path, 4)
    event = {**sleep_event(prepared, prepared["mask_digest"]), "tick": tick}
    with pytest.raises(ValueError, match="tick"):
        restore(ledger.events(), store, events=[event], redo=redo)


def test_saved_records_key_the_unit_and_the_mask_by_str(tmp_path):
    # round 4 self-review PIN (coverage S2, S4): a saved record for unit 1 under "1" is the same
    # record, and two masks committed at one key each get their own saved records
    net, store, ledger = fresh(tmp_path)
    mask = forged([1], ["u2"])
    sma.apply_transaction(ledger, net, mask, verdicts_of(mask), store=store)
    payload = {"unit_id": "1", "sleep_id": SLEEP_ID, "mask_digest": mask["mask_digest"]}
    ledger.record_sleep_save({**payload, "verdict": "kept"})
    assert [r["unit_id"] for r in sma.save_unit_records(ledger)] == ["u2"]
    second = sma.prepare(SLEEP_ID, TICK, kept=["u2"], pruned=["u3"])  # u2 already saved once
    by_hand(ledger, second, committed=True)
    saved = sma.save_unit_records(ledger)
    assert sorted((r["unit_id"], r["mask_digest"]) for r in saved) == [
        ("u2", second["mask_digest"]),
        ("u3", second["mask_digest"]),
    ]


def test_a_checkpoint_naming_the_mask_beside_an_event_naming_an_unprepared_digest_is_refused(
    tmp_path,
):
    # round 4 self-review PIN (coverage, iteration 2): the checkpoint names the mask and the latest
    # event at its key names a digest no row prepared; nothing else refuses the pair, so a restore
    # that skips the event check when the checkpoint names the mask commits it silently
    prepared, store, ledger = crashed_run(tmp_path, 5)
    rows = ledger.events()
    event = sleep_event(prepared, "ab" * 32)
    with pytest.raises(ValueError, match=both_named(prepared["mask_digest"], "ab" * 32)):
        restore(rows, store, events=[event])
    assert ledger.events() == rows


def test_an_event_proved_mask_rolls_back_once_a_later_night_is_named_by_the_checkpoint(tmp_path):
    # round 4 self-review PIN (coverage, iteration 3); REVISED round 5 (ruling #7453): the later
    # mask the checkpoint names sits at ANOTHER sleep_id (a later night); the earlier mask rolls
    # back and the later one completes from the checkpoint
    prepared, store, ledger = crashed_run(tmp_path, 4)
    later = sma.prepare("s1-n4", TICK, kept=["u1"], pruned=["u3"])
    with pytest.raises(sma.InjectedCrash):
        sma.apply_transaction(ledger, ToyNet(), later, verdicts_of(later), store=store, crash_at=5)
    event = sleep_event(prepared, prepared["mask_digest"])
    result, written = restore(ledger.events(), store, events=[event], redo=prune)
    assert [r["mask_digest"] for r in written] == [later["mask_digest"]]
    assert result == {"state": applied(later), "folded": {"u1": "kept", "u3": "pruned"}}


def by_hand(ledger, mask, *, committed=False):
    """A mask's prepared and verdict rows written straight to the lake (an apply_transaction
    that crashed at 3), plus its commit row when `committed`: lakes apply_transaction refuses."""
    for row in [mask, *verdicts_of(mask)]:
        ledger.record_event(row)
    if committed:
        sma.write_commit(ledger, mask, "ab" * 32)


def test_expected_mask_keeps_the_committed_mask_under_a_later_uncommitted_retry(tmp_path):
    # round 5, panel-g6-a MAJOR-2 (P4 lake, mutant E2): A committed at the key; a retry B at the
    # same key crashed at 3. Restore keeps A applied, but the slot reset to the sentinel on B:
    # the honest event naming A read applied_mask_not_prepared and a "none" event passed
    net, store, ledger = fresh(tmp_path)
    first = prepared_row()
    sma.apply_transaction(ledger, net, first, verdicts_of(first), store=store)
    by_hand(ledger, sma.prepare(SLEEP_ID, TICK, kept=["u1", "u2"], pruned=["u3"]))
    rows = ledger.events()
    event = {"applied_mask_digest": first["mask_digest"], "sleep_id": SLEEP_ID, "tick": TICK}
    assert sma.expected_mask(rows, SLEEP_ID, TICK) == first["mask_digest"]
    assert sma.check_applied_mask(event, rows) is None
    none = {**event, "applied_mask_digest": sma.SENTINEL}
    assert sma.check_applied_mask(none, rows) == sma.APPLIED_MISSING


def test_a12_a_second_transaction_at_a_committed_key_is_refused_before_any_row_lands(tmp_path):
    # round 5, panel-g6-a MINOR-5: apply_transaction read nothing from the lake, so the same mask
    # or a sibling at a committed (sleep_id, tick) wrote a second commit row there; refused at
    # entry, before any row lands or the network moves
    net, store, ledger = fresh(tmp_path)
    first = prepared_row()
    sma.apply_transaction(ledger, net, first, verdicts_of(first), store=store)
    rows, before = ledger.events(), net.state()
    for mask in (first, sma.prepare(SLEEP_ID, TICK, kept=["u1", "u2"], pruned=["u3"])):
        with pytest.raises(ValueError, match="committed"):
            sma.apply_transaction(ledger, net, mask, verdicts_of(mask), store=store)
        assert ledger.events() == rows and net.state() == before


def test_a12_a_forged_prepared_row_with_a_non_integer_tick_is_refused_before_any_row_lands(
    tmp_path,
):
    # round 5, panel-g6-a MINOR-3 (P7): mask_digest int()s the tick, so a forged row at tick 41.9
    # carries a valid digest; apply_transaction committed it, and every later restore at its
    # sleep_id then raised on the tick. The transaction reads the tick through the readers' rule
    net, store, ledger = fresh(tmp_path)
    row = {"kind": "sleep_mask_prepared", "sleep_id": SLEEP_ID, "tick": 41.9}
    row.update(kept=["u1", "u3"], pruned=["u2"], synapses=[])
    row["mask_digest"] = mask_digest(row)
    with pytest.raises(ValueError, match="tick"):
        sma.apply_transaction(ledger, net, row, verdicts_of(row), store=store)
    assert ledger.events() == [] and net.state() == ToyNet().state()


def test_an_event_proved_mask_rolls_back_under_a_later_retry_committed_at_its_key(tmp_path):
    # round 5 self-review (correctness P1): A crashed at 4 (the event names A); retry B at the SAME
    # (sleep_id, tick) then committed. B is later evidence, so A rolls back; the committed-sibling
    # refusal ran first and refused A on every boot (the wedge ruling #7453 removes)
    prepared, store, ledger = crashed_run(tmp_path, 4)
    retry = sma.prepare(SLEEP_ID, TICK, kept=["u1", "u2"], pruned=["u3"])
    sma.apply_transaction(ledger, ToyNet(), retry, verdicts_of(retry), store=store)
    event = sleep_event(prepared, prepared["mask_digest"])
    result, written = restore(ledger.events(), store, events=[event], redo=prune)
    assert written == []
    assert result == {
        "state": applied(retry),
        "folded": {"u1": "kept", "u2": "kept", "u3": "pruned"},
    }


def test_an_event_proved_retry_beside_a_committed_mask_rolls_back_under_a_later_night(tmp_path):
    # round 5 self-review (consistency P1): A committed at the key, retry B there event-proved
    # (no later evidence: refused, as pinned above); a later night then committed. B now has later
    # evidence, so it rolls back instead of refusing every boot. Round 6: the night's state must
    # not prove B (it keeps u3, which B prunes), else ruling #7551 (2) completes B, and the
    # committed sibling refuses that (the case below)
    net, store, ledger = fresh(tmp_path)
    first = prepared_row()
    sma.apply_transaction(ledger, net, first, verdicts_of(first), store=store)
    retry = sma.prepare(SLEEP_ID, TICK, kept=["u1", "u2"], pruned=["u3"])
    by_hand(ledger, retry)
    night = sma.prepare("s1-n4", 90, kept=["u1", "u3"], pruned=["u2"])
    sma.apply_transaction(ledger, ToyNet(), night, verdicts_of(night), store=store)
    event = sleep_event(retry, retry["mask_digest"])
    result, written = restore(ledger.events(), store, events=[event], redo=prune)
    assert written == []
    assert result == {
        "state": applied(night),
        "folded": {"u1": "kept", "u2": "pruned", "u3": "kept"},
    }


def test_a_retry_the_later_state_proves_beside_a_committed_mask_at_its_key_is_refused(tmp_path):
    # round 6, ruling #7551 (2) "keep the committed-sibling refusal": A committed at the key, retry
    # B there event-proved; a later night left a state that proves B (it prunes u3 as B does). The
    # proof completes B, but one key commits one mask, so B is refused naming both; never a second
    # commit at the key. OWED O14: this refusal recurs every boot (the lake is append-only)
    # RE-POINTED round 7 (O14 RULED, ruling #7706 (4)): an uncommitted retry beside a committed
    # mask never refuses for itself; the refusal is the integrity fault that the checkpoint state
    # CONTRADICTS committed A (it still holds u2, which A pruned), named as such (lens A's
    # 269045bb lake)
    net, store, ledger = fresh(tmp_path)
    first = prepared_row()
    sma.apply_transaction(ledger, net, first, verdicts_of(first), store=store)
    retry = sma.prepare(SLEEP_ID, TICK, kept=["u1", "u2"], pruned=["u3"])
    by_hand(ledger, retry)
    night = sma.prepare("s1-n4", 90, kept=["u1", "u2"], pruned=["u3"])
    sma.apply_transaction(ledger, ToyNet(), night, verdicts_of(night), store=store)
    rows = ledger.events()
    event = sleep_event(retry, retry["mask_digest"])
    named = f"contradicts committed mask {first['mask_digest']}.*{retry['mask_digest']}"
    with pytest.raises(ValueError, match=named):
        restore(rows, store, events=[event], redo=prune)
    assert ledger.events() == rows


def test_a_checkpoint_at_the_masks_own_event_is_no_later_evidence(tmp_path):
    # round 5 self-review PIN (coverage: '>=' for '>'); RE-POINTED round 6 (ruling #7551 (1): lake
    # order, R2's cursor, never a raw tick): a checkpoint whose cursor is the mask's own event has
    # not moved past it, so the mask is redone
    prepared, store, ledger = crashed_run(tmp_path, 4)
    store["checkpoint"]["cursor"] = [1, 5]
    event = {**sleep_event(prepared, prepared["mask_digest"]), "event_id": "1-5"}
    result, written = restore(ledger.events(), store, events=[event], redo=redo)
    assert [r["kind"] for r in written] == ["sleep_mask_commit"]
    assert result == reference(post=True)


def test_a_later_sleep_event_of_the_same_night_at_another_tick_is_later_evidence(tmp_path):
    # round 5 self-review PIN (coverage: 'another sleep_id' for 'another key'): R2 writes a sleep
    # event every learner-affecting tick, so a later tick of the same night ran without the mask
    prepared, store, ledger = crashed_run(tmp_path, 4)
    later = {**sleep_event(prepared, sma.SENTINEL), "tick": str(TICK + 1)}
    events = [sleep_event(prepared, prepared["mask_digest"]), later]
    result, written = restore(ledger.events(), store, events=events, redo=redo)
    assert written == [] and result == reference(post=False)


OWN_REASONS = {
    "members_none": "list of members",
    "members_str": "list of members",
    # round 6 PIN, lens C n1 (u16, the guard as 'is None'): a set is no ordered member list
    "members_set": "list of members",
    "kept_dropped": "dropped a kept unit",
    "kept_half": "dropped a kept unit",
    # round 6, lens C m2 = panel-g6-a MINOR-1: a synapse entry that is no [kind, pre, post, bit]
    "synapse_short": "not \\[kind, pre, post, bit\\] entries",
}


@pytest.mark.parametrize("shape", sorted(OWN_REASONS))
def test_a_redo_proof_is_refused_for_its_own_reason(tmp_path, shape):
    # round 5 self-review PINS (coverage): the members type guard and the kept-subset check each
    # fire on their own case ("u1u3" also fails the kept check; one of two kept units dropped)
    prepared, store, ledger = crashed_run(tmp_path, 4)
    hooks = {
        **BAD_PROOFS,
        "kept_half": proved_with(members=["u1"]),
        "members_set": proved_with(members={"u1", "u3"}),
        "synapse_short": proved_with(synapses=[["feed", "0"]]),
    }
    event = sleep_event(prepared, prepared["mask_digest"])
    with pytest.raises(ValueError, match=OWN_REASONS[shape]):
        restore(ledger.events(), store, events=[event], redo=hooks[shape])


def test_tick_zero_is_a_tick():
    # round 5 self-review PIN (coverage: '> 0' for '>= 0'): R2's counter starts at 0
    row = sma.prepare(SLEEP_ID, 0, kept=["u1"], pruned=["u2"])
    commit = {"kind": "sleep_mask_commit", "sleep_id": SLEEP_ID, "mask_digest": row["mask_digest"]}
    event = {"applied_mask_digest": row["mask_digest"], "sleep_id": SLEEP_ID, "tick": "0"}
    assert sma.check_applied_mask(event, [row, commit]) is None


def test_expected_mask_reads_commits_of_its_own_sleep_id_only():
    # round 5 self-review PIN (coverage): a commit row forged at ANOTHER sleep_id carrying this
    # mask's digest commits nothing here
    row = prepared_row()
    forged_commit = {
        "kind": "sleep_mask_commit",
        "sleep_id": "s1-n4",
        "mask_digest": row["mask_digest"],
    }
    assert sma.expected_mask([row, forged_commit], SLEEP_ID, TICK) == sma.SENTINEL


def test_a_mask_the_checkpoint_names_completes_from_it_despite_later_evidence(tmp_path):
    # round 5 iteration-2 PIN (coverage: the one rule without its '!= checkpoint'): the checkpoint
    # and the event both name the mask, so the checkpoint is post-apply; a later night's event does
    # not roll it back
    prepared, store, ledger = crashed_run(tmp_path, 5)
    later_night = {
        "kind": "sleep",
        "sleep_id": "s1-n4",
        "tick": "90",
        "applied_mask_digest": "none",
    }
    events = [sleep_event(prepared, prepared["mask_digest"]), later_night]
    result, written = restore(ledger.events(), store, events=events, redo=prune)
    assert [r["mask_digest"] for r in written] == [prepared["mask_digest"]]
    assert result == reference(post=True)


def test_a_checkpoint_before_the_masks_event_is_no_later_evidence(tmp_path):
    # round 5 iteration-2 PIN (coverage: '!=' for '>'); RE-POINTED round 6 (ruling #7551 (1)):
    # D21's checkpoint is written before the apply, so a cursor before the mask's event leaves the
    # event-proved mask to be redone
    prepared, store, ledger = crashed_run(tmp_path, 4)
    store["checkpoint"]["cursor"] = [1, 4]
    event = {**sleep_event(prepared, prepared["mask_digest"]), "event_id": "1-5"}
    events = [{"kind": "turn", "event_id": "1-4"}, event]  # round 7: the cursor's own event
    result, written = restore(ledger.events(), store, events=events, redo=redo)
    assert [r["kind"] for r in written] == ["sleep_mask_commit"]
    assert result == reference(post=True)


def test_later_evidence_is_counted_after_the_latest_event_at_the_masks_key(tmp_path):
    # round 5 iteration-2 PIN (coverage: at_key[0] for at_key[-1]): an event at another key that
    # sits between two events at the mask's key is not after the latest one, so it is no evidence
    prepared, store, ledger = crashed_run(tmp_path, 4)
    own = sleep_event(prepared, prepared["mask_digest"])
    other = {**sleep_event(prepared, sma.SENTINEL), "tick": str(TICK - 1)}
    result, written = restore(ledger.events(), store, events=[own, other, own], redo=redo)
    assert [r["kind"] for r in written] == ["sleep_mask_commit"]
    assert result == reference(post=True)


def test_an_older_boots_checkpoint_with_a_larger_tick_is_no_later_evidence(tmp_path):
    # round 6, lens C MAJOR-1 (F1) = panel-g6-a MAJOR-2 (Q3a), ruling #7551 (1): R2's tick restarts
    # at 0 every boot (Brain.__init__ sets _sleep_ticks), so a checkpoint an OLDER boot left at tick
    # 300 is not past A's tick 41. Its cursor (R2's lake order) is before A's event: A is redone,
    # where the raw tick (300 > 41) rolled it back on its first restore
    prepared, store, ledger = crashed_run(tmp_path, 4)
    store["checkpoint"].update(sleep_id="s0-n7", tick=300, cursor=[0, 9])
    event = {**sleep_event(prepared, prepared["mask_digest"]), "event_id": "1-5"}
    events = [{"kind": "turn", "event_id": "0-9"}, event]  # round 7: the cursor's own event
    result, written = restore(ledger.events(), store, events=events, redo=redo)
    assert [r["kind"] for r in written] == ["sleep_mask_commit"]
    assert result == reference(post=True)


def test_a_later_boots_checkpoint_with_a_smaller_tick_is_later_evidence(tmp_path):
    # round 6, lens C MAJOR-1 (F2) = panel-g6-a MAJOR-2 (Q3b), ruling #7551 (1): A was left pending
    # at tick 300 of boot 1; boot 2 ran on the pre-A network, learned u9 and moved the checkpoint at
    # its own tick 5 with no sleep event. Its cursor is past A's event, so A rolls back; the raw
    # ticks (5 < 300) redid A over the boot that ran without it
    net, store, ledger = fresh(tmp_path)
    mask = sma.prepare(
        SLEEP_ID, 300, kept=["u1", "u3"], pruned=["u2"], synapses=[("feed", "0", "1", 0)]
    )
    with pytest.raises(sma.InjectedCrash):
        sma.apply_transaction(ledger, net, mask, verdicts_of(mask), store=store, crash_at=4)
    moved = ToyNet()
    moved.members.add("u9")
    checkpoint = {**moved.checkpoint(), "sleep_id": "s2-n0", "tick": 5, "cursor": [2, 3]}
    event = {**sleep_event(mask, mask["mask_digest"]), "event_id": "1-40"}
    events = [event, {"kind": "turn", "event_id": "2-3"}]  # round 7: the cursor's own event
    result, written = restore(
        ledger.events(), {"checkpoint": checkpoint}, events=events, redo=prune
    )
    assert written == [] and result == {"state": moved.state(), "folded": {}}


@pytest.mark.parametrize(
    "cursor", ["1-5", [1], [1, -1], [True, 2]], ids=["str", "short", "negative", "bool"]
)
def test_a_malformed_checkpoint_cursor_is_refused_by_name_at_entry(tmp_path, cursor):
    # round 6, panel-g6-a MINOR-2, ruling #7551 (4): the checkpoint's lake position is read ONCE at
    # restore entry; a cursor that is no pair of non-negative ints (R2's (session, seq), the shape
    # SpikingInteractionLearner.hydrate accepts) is refused naming it, even when no row reads it
    prepared, store, ledger = crashed_run(tmp_path, 4)
    store["checkpoint"]["cursor"] = cursor
    with pytest.raises(ValueError, match="checkpoint cursor"):
        restore(ledger.events(), store)


@pytest.mark.parametrize("hooked", [False, True], ids=["no_hook", "hook"])
def test_a_later_checkpoint_whose_state_proves_the_mask_completes_it(tmp_path, hooked):
    # round 6, panel-g6-a MAJOR-1 (Q1 lake), ruling #7551 (2): A crashed at 4; boot 2 redid A, but
    # the brain ran on into the maskless night s1-n4 before A's commit landed, so boot 3's
    # checkpoint carries A's state (u2 gone, A's synapse bit) under a sentinel digest. Later
    # evidence alone rolled A back while the restored network held it. The checkpoint state proves
    # A: ONE commit for A from that state. Control: the maskless-night case above (state lacks A)
    prepared, store, ledger = crashed_run(tmp_path, 4)
    events = [
        {**sleep_event(prepared, prepared["mask_digest"]), "event_id": "1-5"},
        {
            "kind": "sleep",
            "sleep_id": "s1-n4",
            "tick": "90",
            "applied_mask_digest": "none",
            "event_id": "2-3",
        },
    ]
    checkpoint = {"applied_mask_digest": "none", "state": applied(prepared), "cursor": [2, 3]}
    result, written = restore(
        ledger.events(), {"checkpoint": checkpoint}, events=events, redo=prune if hooked else None
    )
    assert written == [
        {
            "kind": "sleep_mask_commit",
            "sleep_id": SLEEP_ID,
            "mask_digest": prepared["mask_digest"],
            "state_digest": compact_digest(applied(prepared)),
        }
    ]
    assert result == reference(post=True)


def test_a_checkpoint_named_mask_completes_once_its_live_retrys_event_gets_later_evidence(
    tmp_path,
):
    # round 6, O13 = COMPLETE, scoped (ruling #7551 (3), panel-g6-a ZA at boot 2, lens C O13b; a
    # hand-built lake, lens C m3: R2 never re-emits a key): Z crashed at 5 (the checkpoint names
    # Z), then A at Z's key crashed at 4 and its event names A. With no later evidence A is live
    # and Z is refused (the round-4 pin above). A later night's event then rolls A back (Z's state
    # does not prove A), so Z completes from the checkpoint: one commit at the key, never two
    net, store, ledger = fresh(tmp_path)
    first = sma.prepare(SLEEP_ID, TICK, kept=["u1", "u2"], pruned=["u3"])
    with pytest.raises(sma.InjectedCrash):
        sma.apply_transaction(ledger, net, first, verdicts_of(first), store=store, crash_at=5)
    live = prepared_row()
    with pytest.raises(sma.InjectedCrash):
        sma.apply_transaction(ledger, ToyNet(), live, verdicts_of(live), store=store, crash_at=4)
    rows = ledger.events()
    events = [sleep_event(live, live["mask_digest"])]
    with pytest.raises(ValueError, match=both_named(first["mask_digest"], live["mask_digest"])):
        restore(rows, store, events=events, redo=prune)
    later_night = {"kind": "sleep", "sleep_id": "s1-n4", "tick": "0", "applied_mask_digest": "none"}
    result, written = restore(rows, store, events=[*events, later_night], redo=prune)
    assert [r["mask_digest"] for r in written] == [first["mask_digest"]]
    assert result == {
        "state": applied(first),
        "folded": {"u1": "kept", "u2": "kept", "u3": "pruned"},
    }


@pytest.mark.parametrize(
    "synapses",
    [[["readout", "1", "2", 1]], [["feed", "0", "1", False], ["readout", "1", "2", True]]],
    ids=["bit_0_absent", "bool_bits"],
)
def test_a_redo_proof_spelling_the_synapse_bit_another_way_is_accepted(tmp_path, synapses):
    # round 6, lens C m2 = panel-g6-a MINOR-1, ruling #7551 (4): the proof's synapse bit is read
    # as prepare spells it ((kind, pre, post) -> int(bool(bit)), the mask_digest spelling), and an
    # absent synapse is bit 0. A state that drops the removed feed synapse, or spells bits as
    # bools, was refused on every boot
    prepared, store, ledger = crashed_run(tmp_path, 4)
    event = sleep_event(prepared, prepared["mask_digest"])
    _, written = restore(
        ledger.events(), store, events=[event], redo=proved_with(synapses=synapses)
    )
    assert [r["mask_digest"] for r in written] == [prepared["mask_digest"]]


def test_check_restored_tells_an_absent_state_field_from_one_that_is_none():
    # round 6, panel-g6-a NIT-1 (open since round 4), ruling #7551 (5): .get() read an absent
    # field as None, so a restored state carrying an extra None field matched the reference
    ref = reference(post=False)
    planted = {"state": {**ref["state"], "extra": None}, "folded": dict(ref["folded"])}
    assert sma.check_restored(planted, ref) is not None


def test_check_restored_compares_the_pending_redo_list():
    # round 6, panel-g6-a NIT-1, ruling #7551 (5): a restore that left a mask pending is not the
    # reference that has none; check_restored ignored pending_redo
    ref = reference(post=False)
    assert sma.check_restored({**ref, "pending_redo": [prepared_row()]}, ref) is not None


def test_a_sleep_event_without_r2_identity_is_refused_by_name_beside_a_cursor(tmp_path):
    # round 6 polish (correctness, the panel-g6-a MINOR-2 class): with a checkpoint cursor, every
    # sleep event's R2 order is read once at restore entry; an event without its event_id was
    # refused only when no other later evidence had already decided the mask
    prepared, store, ledger = crashed_run(tmp_path, 4)
    store["checkpoint"]["cursor"] = [1, 4]
    later = {"kind": "sleep", "sleep_id": "s1-n4", "tick": "0", "applied_mask_digest": "none"}
    events = [{**sleep_event(prepared, prepared["mask_digest"]), "event_id": "1-5"}, later]
    with pytest.raises(ValueError, match="event identity"):
        sma.restore_mask(ledger.events(), store, events=events, redo=prune)


def test_a_checkpoint_named_retry_beside_a_committed_mask_its_event_names_is_refused(tmp_path):
    # round 6 polish PIN (coverage, O13): A committed at the key and the event names A; the
    # checkpoint names a retry Z there. A has later evidence (Z's row) and Z's state does not prove
    # it, but A is COMMITTED: the O13 completion never makes a second commit at the key
    # ROUND 8 (ruling #7765): the refusal is the checkpoint naming a mask other than the committed
    # one (not the state still holding u2, which this retry keeps), named by both digests
    net, store, ledger = fresh(tmp_path)
    first = prepared_row()
    sma.apply_transaction(ledger, net, first, verdicts_of(first), store=store)
    retry = sma.prepare(SLEEP_ID, TICK, kept=["u1", "u2"], pruned=["u3"])
    by_hand(ledger, retry)
    rows = ledger.events()
    store = {"checkpoint": {"applied_mask_digest": retry["mask_digest"], "state": applied(retry)}}
    event = sleep_event(first, first["mask_digest"])
    named = f"checkpoint names mask {retry['mask_digest']}.*committed mask {first['mask_digest']}"
    with pytest.raises(ValueError, match=named):
        restore(rows, store, events=[event], redo=prune)


# ------------------------------------------------------------
# round 7 (enforcer #7685, lens C #7695, lens A #7700; integrator ruling #7706)
# ------------------------------------------------------------
def test_a_later_boots_learner_events_without_a_sleep_event_are_later_evidence(tmp_path):
    # round 7, lens C MAJOR-1 (F4), ruling #7706 (1): A crashed at 4 (event 1-5) and boot 2, with
    # no hook, left it pending; boot 2 then learned from turns 2-1..2-3 on the pre-A network and
    # died before R2 flushed a checkpoint, so the cursor stays at 1-4. Reading only sleep events,
    # boot 3 redid A over a boot that ran without it. Any R2 event after A's is later evidence
    prepared, store, ledger = crashed_run(tmp_path, 4)
    checkpoint = {**store["checkpoint"], "cursor": [1, 4]}
    events = [
        {"kind": "turn", "event_id": "1-4"},
        {**sleep_event(prepared, prepared["mask_digest"]), "event_id": "1-5"},
    ]
    boot_2, _ = restore(ledger.events(), {"checkpoint": checkpoint}, events=events)
    assert boot_2["pending_redo"] == [prepared]
    events += [{"kind": "turn", "event_id": f"2-{n}"} for n in (1, 2, 3)]
    result, written = restore(
        ledger.events(), {"checkpoint": checkpoint}, events=events, redo=prune
    )
    assert written == [] and result == reference(post=False)


@pytest.mark.parametrize("named", [True, False], ids=["checkpoint_names_b", "sentinel"])
def test_a_later_mask_pruning_the_same_unit_is_no_proof_of_the_earlier_mask(tmp_path, named):
    # round 7, panel-g6-a MAJOR-1 (P1) = lens C MAJOR-2 (P1), ruling #7706 (2): A prunes u2 and
    # crashed at 4; boot 2 left it pending and ran on the pre-A network, where night B (another
    # key) pruned the same weak u2 and committed. The state lacks u2 and holds u1, u3, so it
    # 'proved' A: a commit for a mask that never ran, its verdicts folded (u3 'kept' is A's only).
    # A proof counts only on a sentinel checkpoint (i) and a WITNESS no later mask names (ii): B's
    # domain names u2, so A rolls back under either checkpoint
    net, store, ledger = fresh(tmp_path)
    mask_a = sma.prepare(SLEEP_ID, TICK, kept=["u1", "u3"], pruned=["u2"])
    with pytest.raises(sma.InjectedCrash):
        sma.apply_transaction(ledger, net, mask_a, verdicts_of(mask_a), store=store, crash_at=4)
    event_a = {**sleep_event(mask_a, mask_a["mask_digest"]), "event_id": "1-5"}
    night = ToyNet()
    store_2 = {"checkpoint": night.checkpoint()}
    mask_b = sma.prepare("s2-n1", 3, kept=["u1"], pruned=["u2"])
    sma.apply_transaction(ledger, night, mask_b, verdicts_of(mask_b), store=store_2)
    events = [event_a, {**sleep_event(mask_b, mask_b["mask_digest"]), "event_id": "2-4"}]
    checkpoint = {**store_2["checkpoint"], "cursor": [2, 4]}
    if not named:
        events.append({"kind": "turn", "event_id": "2-5"})
        checkpoint.update(applied_mask_digest=sma.SENTINEL, cursor=[2, 5])
    rows = ledger.events()
    result, written = restore(rows, {"checkpoint": checkpoint}, events=events)
    assert written == []
    assert sma.check_applied_mask(event_a, rows) == sma.APPLIED_UNCOMMITTED
    assert result == {"state": night.state(), "folded": {"u1": "kept", "u2": "pruned"}}


def test_a_checkpoint_named_mask_completes_once_over_its_covered_retry_and_its_repeat(tmp_path):
    # round 7, panel-g6-a MAJOR-1 (P6), ruling #7706 (2): at one key A crashed at 5 (checkpoint and
    # event name A), retry B (A covers it: kept u1, pruned u2) crashed at 4 (event names B), then A
    # was prepared again and crashed at 1. A's post-apply state 'proved' B, so B was A's rival and
    # every boot refused (append-only lake). A checkpoint naming A is no proof of B (i), and B has
    # no witness outside A (ii): B rolls back and A gets exactly one commit
    net, store, ledger = fresh(tmp_path)
    mask_a = sma.prepare(SLEEP_ID, TICK, kept=["u1", "u3"], pruned=["u2"])
    mask_b = sma.prepare(SLEEP_ID, TICK, kept=["u1"], pruned=["u2"])
    events = []
    for n, (mask, crash_at) in enumerate(((mask_a, 5), (mask_b, 4), (mask_a, 1)), 1):
        with pytest.raises(sma.InjectedCrash):
            sma.apply_transaction(
                ledger, net, mask, verdicts_of(mask), store=store, crash_at=crash_at
            )
        if crash_at >= 4:
            events.append({**sleep_event(mask, mask["mask_digest"]), "event_id": f"1-{n}"})
    result, written = restore(ledger.events(), store, events=events, redo=prune)
    assert [r["mask_digest"] for r in written] == [mask_a["mask_digest"]]
    assert result == {
        "state": applied(mask_a),
        "folded": {"u1": "kept", "u3": "kept", "u2": "pruned"},
    }


def test_a_kept_only_mask_has_no_witness_and_rolls_back_under_later_evidence(tmp_path):
    # round 7, lens C MAJOR-2 (cr2) = enforcer #7685 MINOR-1, ruling #7706 (2)(ii): a mask that
    # prunes nothing and sets no synapse bit is carried by every state, the pre-mask one included.
    # Under later evidence the pre-K state 'proved' K, so it was committed and its verdicts folded
    # though no later run is shown to have carried it. With no witness it rolls back
    net, store, ledger = fresh(tmp_path)
    kept_only = sma.prepare(SLEEP_ID, TICK, kept=["u1", "u2"])
    with pytest.raises(sma.InjectedCrash):
        sma.apply_transaction(
            ledger, net, kept_only, verdicts_of(kept_only), store=store, crash_at=4
        )
    later_night = {"kind": "sleep", "sleep_id": "s1-n4", "tick": "0", "applied_mask_digest": "none"}
    events = [sleep_event(kept_only, kept_only["mask_digest"]), later_night]
    result, written = restore(ledger.events(), store, events=events, redo=prune)
    assert written == [] and result == {"state": ToyNet().state(), "folded": {}}


def test_a_retry_covered_by_the_committed_mask_at_its_key_rolls_back_on_every_boot(tmp_path):
    # round 7, lens C O14 probe, ruling #7706 (4) (O14 RULED) and (2)(iv): Z committed at the key;
    # retry A there (Z covers it: A prunes u2, as Z does) is event-proved, and a later night
    # follows. The state carries Z, so it 'proved' A, and A was refused beside committed Z on
    # boot 3 and again on boot 4 (an append-only wedge). The state does not contradict Z, and a
    # committed sibling leaves A no proof: A rolls back, the same on every boot
    net, store, ledger = fresh(tmp_path)
    committed = prepared_row()
    sma.apply_transaction(ledger, net, committed, verdicts_of(committed), store=store)
    retry = sma.prepare(SLEEP_ID, TICK, kept=["u1", "u3"], pruned=["u2"])
    by_hand(ledger, retry)
    later_night = {"kind": "sleep", "sleep_id": "s1-n4", "tick": "0", "applied_mask_digest": "none"}
    events = [sleep_event(retry, retry["mask_digest"]), later_night]
    store = {"checkpoint": {"applied_mask_digest": sma.SENTINEL, "state": applied(committed)}}
    rows = ledger.events()
    boot_3 = restore(rows, store, events=events, redo=prune)
    assert boot_3 == (reference(post=True), [])
    assert restore(rows, store, events=events, redo=prune) == boot_3


@pytest.mark.parametrize("with_events", [False, True], ids=["no_events", "events"])
def test_a_checkpoint_without_a_cursor_key_is_refused_by_name(tmp_path, with_events):
    # round 7, panel-g6-a MINOR-1 = lens C m2, ruling #7706 (3): a checkpoint with 'state' but no
    # 'cursor' read as 'no later evidence', so a later boot's checkpoint got D redone onto it (P2,
    # Q3b again). 'cursor' is required beside 'state', refused by name as 'state' is
    prepared, store, ledger = crashed_run(tmp_path, 4)
    events = [{**sleep_event(prepared, prepared["mask_digest"]), "event_id": "1-5"}]
    with pytest.raises(ValueError, match="'cursor'"):
        sma.restore_mask(ledger.events(), store, events=events if with_events else ())


def test_a_none_cursor_beside_learner_events_is_refused_by_name(tmp_path):
    # round 7, panel-g6-a MINOR-1, ruling #7706 (3): R2 sets the cursor at every learner event, so
    # a None cursor beside events is a writer that forgot it (P2's lake redid D). With no event at
    # all, None is the only cursor there is (hydrate accepts it): that restore still runs
    prepared, store, ledger = crashed_run(tmp_path, 4)
    store["checkpoint"]["cursor"] = None
    events = [{**sleep_event(prepared, prepared["mask_digest"]), "event_id": "1-5"}]
    with pytest.raises(ValueError, match="cursor"):
        sma.restore_mask(ledger.events(), store, events=events, redo=prune)
    assert sma.restore_mask(ledger.events(), store) == (reference(post=False), [])


@pytest.mark.parametrize("cursor", [[9, 9], [1, 6]], ids=["past_the_lake", "between_events"])
def test_a_cursor_no_event_carries_is_refused_as_hydrate_refuses_it(tmp_path, cursor):
    # round 7, lens C m1 (C1) = panel-g6-a MINOR-1, ruling #7706 (3) + (5) (O10, one shared check):
    # restore accepted a cursor [9, 9] past a lake ending at 1-7 (A rolled back) where
    # SpikingInteractionLearner.hydrate refuses that checkpoint; both now read
    # interaction_learning.check_cursor, so a cursor no event carries is refused by its reason
    prepared, store, ledger = crashed_run(tmp_path, 4)
    store["checkpoint"]["cursor"] = cursor
    events = [
        {**sleep_event(prepared, prepared["mask_digest"]), "event_id": "1-5"},
        {"kind": "turn", "event_id": "1-7"},
    ]
    with pytest.raises(ValueError, match="not in the eligible prefix"):
        sma.restore_mask(ledger.events(), store, events=events, redo=prune)


def test_the_cursor_is_read_against_the_latest_event_at_the_masks_key(tmp_path):
    # round 7 PIN, panel-g6-a MINOR-2 (O7 survived every test), ruling #7706 (7): two sleep events
    # at A's key, 1-4 (the sentinel) and 1-6 (A), with the checkpoint cursor 1-5 between them. The
    # checkpoint predates A's event, so A is redone; read at the FIRST at-key event, the cursor
    # looks past it and A rolls back falsely
    prepared, store, ledger = crashed_run(tmp_path, 4)
    store["checkpoint"]["cursor"] = [1, 5]
    events = [
        {**sleep_event(prepared, sma.SENTINEL), "event_id": "1-4"},
        {"kind": "turn", "event_id": "1-5"},
        {**sleep_event(prepared, prepared["mask_digest"]), "event_id": "1-6"},
    ]
    result, written = restore(ledger.events(), store, events=events, redo=redo)
    assert [r["kind"] for r in written] == ["sleep_mask_commit"]
    assert result == reference(post=True)


def test_a_checkpoint_named_mask_beside_a_mask_prepared_twice_is_refused_naming_both(tmp_path):
    # round 7 PIN, panel-g6-a NIT-1 (C3: the O13 inner `all` as `any`), ruling #7706 (7): lake A,
    # Z, A at one key (hand-built), the checkpoint names Z and the latest event names A. The first
    # A rolls back (a row after it), the second is live, so Z is refused naming both. With `any`,
    # Z completed and the live A was then redone over Z's state
    mask_a = sma.prepare(SLEEP_ID, TICK, kept=["u1", "u3"], pruned=["u2"])
    mask_z = sma.prepare(SLEEP_ID, TICK, kept=["u1", "u2"], pruned=["u3"])
    ledger = Ledger(tmp_path / "brain_lake.bin", VALUES)
    for mask in (mask_a, mask_z, mask_a):
        by_hand(ledger, mask)
    net = ToyNet()
    net.apply_mask(mask_z)
    event = sleep_event(mask_a, mask_a["mask_digest"])
    with pytest.raises(ValueError, match=both_named(mask_a["mask_digest"], mask_z["mask_digest"])):
        restore(ledger.events(), {"checkpoint": net.checkpoint()}, events=[event], redo=prune)


def test_a_state_carrying_the_mask_without_later_evidence_leaves_it_pending(tmp_path):
    # round 7 PIN, panel-g6-a NIT-2 (S5: the state proof without later evidence, P5), ruling #7706
    # (7): the pre-apply checkpoint already lacks A's pruned u2 and nothing follows A's event. With
    # no later evidence the state proves nothing: A stays pending (no hook), never committed
    pre = ToyNet()
    pre.members.discard("u2")
    ledger = Ledger(tmp_path / "brain_lake.bin", VALUES)
    mask = sma.prepare(SLEEP_ID, TICK, kept=["u1", "u3"], pruned=["u2"])
    by_hand(ledger, mask)
    event = sleep_event(mask, mask["mask_digest"])
    result, written = restore(ledger.events(), {"checkpoint": pre.checkpoint()}, events=[event])
    assert written == [] and result["pending_redo"] == [mask]


@pytest.mark.parametrize("bit", ["0", "1", 2, None], ids=["str_0", "str_1", "int_2", "none"])
def test_prepare_refuses_a_synapse_bit_that_is_no_0_1_int_or_bool(bit):
    # round 7, panel-g6-a NIT-3 = lens C n1 (v16), ruling #7706 (7): int(bool(bit)) read the string
    # '0' as 1, so a mask spelling a removed synapse '0' was digested as setting it
    with pytest.raises(ValueError, match="no 0/1 int or bool"):
        sma.prepare(SLEEP_ID, TICK, kept=["u1"], pruned=["u2"], synapses=[("feed", "0", "1", bit)])


def test_a_proof_spelling_a_synapse_bit_as_a_string_is_refused_by_name(tmp_path):
    # round 7, panel-g6-a NIT-3 (P7) = lens C n1: a state carrying the bit '0' read as 1 (and '1'
    # as 1 by accident), so the spelling, not the network, decided the proof
    prepared, store, ledger = crashed_run(tmp_path, 4)
    event = sleep_event(prepared, prepared["mask_digest"])
    hook = proved_with(synapses=[["feed", "0", "1", "0"], ["readout", "1", "2", 1]])
    with pytest.raises(ValueError, match="no 0/1 int or bool"):
        restore(ledger.events(), store, events=[event], redo=hook)


def test_a_redo_proof_that_adds_a_unit_is_refused_by_name(tmp_path):
    # round 7, panel-g6-a NIT-2 of round 5 (P10, open since), ruling #7706 (7): a redo proof whose
    # members [u1, u3, u9] hold every kept unit and none pruned was committed; the redo applies the
    # mask, so its members must EQUAL the handed state's minus the pruned units
    prepared, store, ledger = crashed_run(tmp_path, 4)
    event = sleep_event(prepared, prepared["mask_digest"])
    hook = proved_with(members=["u1", "u3", "u9"])
    with pytest.raises(ValueError, match="members"):
        restore(ledger.events(), store, events=[event], redo=hook)


def test_an_event_without_r2_identity_is_named_in_its_refusal(tmp_path):
    # round 7, lens C n5 (cr3), ruling #7706 (7): one event without its event_id refused the whole
    # restore with R2's bare reason, naming no event. The refusal names the event's place and kind
    prepared, store, ledger = crashed_run(tmp_path, 4)
    store["checkpoint"]["cursor"] = [1, 5]
    events = [
        {**sleep_event(prepared, prepared["mask_digest"]), "event_id": "1-5"},
        {"kind": "turn"},
    ]
    with pytest.raises(ValueError, match="R2 event 1 \\(kind 'turn'\\).*identity"):
        sma.restore_mask(ledger.events(), store, events=events, redo=prune)


def test_a_checkpoint_naming_another_mask_proves_no_mask_but_its_own(tmp_path):
    # round 7 PIN, ruling #7706 (2)(i) (lens C cr1: a checkpoint naming Z holds Z's post-apply
    # state): X (night s1-n2) crashed at 5, so the checkpoint names X; u2 had left the network by
    # a non-mask change. A (a later key) prunes u2, crashed at 4, and a turn follows. A has a
    # witness (u2) and the state carries it, but a checkpoint naming X proves only X: X completes,
    # A rolls back. Without limit (i), A was committed from X's state
    net, store, ledger = fresh(tmp_path)
    net.members.discard("u2")
    store = {"checkpoint": net.checkpoint()}
    mask_x = sma.prepare("s1-n2", 7, kept=["u1"], pruned=["u3"])
    with pytest.raises(sma.InjectedCrash):
        sma.apply_transaction(ledger, net, mask_x, verdicts_of(mask_x), store=store, crash_at=5)
    mask_a = sma.prepare(SLEEP_ID, TICK, kept=["u1"], pruned=["u2"])
    with pytest.raises(sma.InjectedCrash):
        sma.apply_transaction(
            ledger, ToyNet(), mask_a, verdicts_of(mask_a), store=store, crash_at=4
        )
    events = [sleep_event(mask_a, mask_a["mask_digest"]), {"kind": "turn"}]
    result, written = restore(ledger.events(), store, events=events, redo=prune)
    assert [r["mask_digest"] for r in written] == [mask_x["mask_digest"]]
    assert result == {"state": net.state(), "folded": {"u1": "kept", "u3": "pruned"}}


def test_a_synapse_bit_alone_is_a_witness_the_state_can_prove(tmp_path):
    # round 7 PIN (review-code coverage, mutant V1), ruling #7706 (2)(ii): a witness is a pruned
    # unit OR a synapse bit. S keeps u1 and clears the feed synapse, crashed at 4, and a later night
    # follows; the sentinel checkpoint's state carries the cleared bit, so S completes from it
    net, store, ledger = fresh(tmp_path)
    mask = sma.prepare(SLEEP_ID, TICK, kept=["u1"], synapses=[("feed", "0", "1", 0)])
    with pytest.raises(sma.InjectedCrash):
        sma.apply_transaction(ledger, net, mask, verdicts_of(mask), store=store, crash_at=4)
    later_night = {"kind": "sleep", "sleep_id": "s1-n4", "tick": "0", "applied_mask_digest": "none"}
    events = [sleep_event(mask, mask["mask_digest"]), later_night]
    store = {"checkpoint": {"applied_mask_digest": sma.SENTINEL, "state": applied(mask)}}
    result, written = restore(ledger.events(), store, events=events)
    assert [r["mask_digest"] for r in written] == [mask["mask_digest"]]
    assert result == {"state": applied(mask), "folded": {"u1": "kept"}}


def test_a_later_mask_keeping_the_pruned_unit_leaves_no_witness(tmp_path):
    # round 7 PIN (review-code coverage, mutant V2), ruling #7706 (2)(ii): 'names' is the later
    # mask's whole domain. A prunes u2 and crashed at 4; night B KEPT u2 (it ran on a network that
    # still held it) and committed; u2 later left by a non-mask change. The state lacks u2, but
    # B's domain names it, so A has no witness and rolls back
    net, store, ledger = fresh(tmp_path)
    mask_a = sma.prepare(SLEEP_ID, TICK, kept=["u1"], pruned=["u2"])
    with pytest.raises(sma.InjectedCrash):
        sma.apply_transaction(ledger, net, mask_a, verdicts_of(mask_a), store=store, crash_at=4)
    night = ToyNet()
    mask_b = sma.prepare("s1-n4", 90, kept=["u1", "u2"], pruned=["u3"])
    sma.apply_transaction(ledger, night, mask_b, verdicts_of(mask_b), store={"checkpoint": {}})
    night.members.discard("u2")
    events = [
        sleep_event(mask_a, mask_a["mask_digest"]),
        sleep_event(mask_b, mask_b["mask_digest"]),
    ]
    store = {"checkpoint": {"applied_mask_digest": sma.SENTINEL, "state": night.state()}}
    result, written = restore(ledger.events(), store, events=events)
    assert written == []
    assert result == {
        "state": night.state(),
        "folded": {"u1": "kept", "u2": "kept", "u3": "pruned"},
    }


def test_a_later_mask_setting_the_same_synapse_leaves_no_witness(tmp_path):
    # round 7 PIN (review-code coverage, mutant V3), ruling #7706 (2)(ii): A keeps u1 and clears
    # the readout synapse, crashed at 4; night B cleared the same synapse and committed. The state
    # carries the cleared bit, but B names that synapse, so A has no witness and rolls back
    net, store, ledger = fresh(tmp_path)
    mask_a = sma.prepare(SLEEP_ID, TICK, kept=["u1"], synapses=[("readout", "1", "2", 0)])
    with pytest.raises(sma.InjectedCrash):
        sma.apply_transaction(ledger, net, mask_a, verdicts_of(mask_a), store=store, crash_at=4)
    night = ToyNet()
    mask_b = sma.prepare("s1-n4", 90, kept=["u1"], synapses=[("readout", "1", "2", 0)])
    sma.apply_transaction(ledger, night, mask_b, verdicts_of(mask_b), store={"checkpoint": {}})
    events = [
        sleep_event(mask_a, mask_a["mask_digest"]),
        sleep_event(mask_b, mask_b["mask_digest"]),
    ]
    store = {"checkpoint": {"applied_mask_digest": sma.SENTINEL, "state": night.state()}}
    result, written = restore(ledger.events(), store, events=events)
    assert written == [] and result == {"state": night.state(), "folded": {"u1": "kept"}}


# ------------------------------------------------------------
# round 8 (enforcer #7763 MAJOR-1, addendum #7764; integrator ruling #7765)
# ------------------------------------------------------------
def test_a_checkpoint_naming_a_retry_beside_a_committed_mask_is_refused_naming_both(tmp_path):
    # round 8, enforcer #7763 MAJOR-1, ruling #7765: A committed at the key (prunes u2); the retry
    # Z there prunes u2 AND u3, the checkpoint names Z and its state is Z's, the event names A. The
    # state holds no unit A pruned, so the state reading found no contradiction and Z rolled back
    # silently while the network carried Z's prune of u3 that the lake says never happened. A
    # checkpoint naming a mask other than the one committed at the key contradicts that row BY NAME
    net, store, ledger = fresh(tmp_path)
    first = prepared_row()
    sma.apply_transaction(ledger, net, first, verdicts_of(first), store=store)
    mask_z = sma.prepare(SLEEP_ID, TICK, kept=["u1"], pruned=["u2", "u3"])
    by_hand(ledger, mask_z)
    rows = ledger.events()
    store = {"checkpoint": {"applied_mask_digest": mask_z["mask_digest"], "state": applied(mask_z)}}
    event = sleep_event(first, first["mask_digest"])
    named = both_named(first["mask_digest"], mask_z["mask_digest"])
    with pytest.raises(ValueError, match=named):
        restore(rows, store, events=[event], redo=prune)
    assert ledger.events() == rows


@pytest.mark.parametrize(
    "damage",
    [
        {"members": {"u1", "u3"}},
        {"synapses": [["feed", "0", "1"]]},
        {"synapses": [["feed", "0", "1", 1.0]]},
    ],
    ids=["members_set", "synapse_three_entries", "bit_1_float"],
)
def test_a_malformed_checkpoint_state_beside_a_committed_mask_is_refused_as_malformed(
    tmp_path, damage
):
    # round 8b, enforcer #7764 MINOR-2: the contradiction test ran the full state proof on a view,
    # so any SHAPE fault in the state (members not a list, a synapse of 3 entries, a bit _bit
    # refuses) raised 'contradicts committed mask' on every boot, a misnamed wedge. A malformed
    # state is refused by its own name; the contradiction is only 'the state holds a pruned unit'
    net, store, ledger = fresh(tmp_path)
    first = prepared_row()
    sma.apply_transaction(ledger, net, first, verdicts_of(first), store=store)
    retry = sma.prepare(SLEEP_ID, TICK, kept=["u1", "u2"], pruned=["u3"])
    by_hand(ledger, retry)
    rows = ledger.events()
    state = {**applied(first), **damage}
    store = {"checkpoint": {"applied_mask_digest": sma.SENTINEL, "state": state}}
    event = sleep_event(retry, retry["mask_digest"])
    with pytest.raises(ValueError, match="checkpoint state malformed"):
        restore(rows, store, events=[event], redo=prune)
    assert ledger.events() == rows


def test_prepare_reads_a_generator_of_synapses_once():
    # round 8b, enforcer #7764 NIT-2: the bit check consumed the generator, so the row was built
    # from nothing and digested over the wrong domain
    spec = [("feed", "0", "1", 0), ("readout", "1", "2", 1)]
    row = sma.prepare(SLEEP_ID, TICK, kept=["u1"], synapses=(s for s in spec))
    assert row["synapses"] == [list(s) for s in spec]
    assert row == sma.prepare(SLEEP_ID, TICK, kept=["u1"], synapses=spec)


def test_a_checkpoint_state_that_is_no_mapping_is_refused_by_name(tmp_path):
    # round 8b, enforcer #7764 NIT-3: restore_mask called state.get on a state that is no Mapping
    # (AttributeError, not a named refusal) on the event + redo path
    prepared, store, ledger = crashed_run(tmp_path, 4)
    store["checkpoint"]["state"] = "not a state"
    event = sleep_event(prepared, prepared["mask_digest"])

    def hook(mask, state):
        return {"applied_mask_digest": mask["mask_digest"], "state": {"members": ["u1", "u3"]}}

    with pytest.raises(ValueError, match="checkpoint state malformed"):
        restore(ledger.events(), store, events=[event], redo=hook)
