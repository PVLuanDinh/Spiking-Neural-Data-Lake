r"""G6 / T114 P4: the transactional MASK APPLICATION -- the `sleep_mask_prepared` producer, the commit row,
and the applied-mask check whose slot R2's `sleep` progress event carries.

Pre-registration: specs/022-unified-brain-arc/evidence/g6-sleep-durable-memory.md, frozen at P0 and
amended 2026-10-03: section 2.16 A12 (transactional mask application), the DATED PRE-DATA AMENDMENT
2026-10-03 item 3 (`mask_digest` lives in `instruments/joint_mask_search.py`, ruling 17a, imported here
and never reimplemented) and the dated note 2026-10-07 (D20: `check_saved` reads committed verdicts).
DEPENDENCIES ruling 33: the CHECK (`check_applied_mask`) and its O_mask red land in the same arc as
THIS producer, so R2's `applied_mask_digest` sentinel gains its live input.

A12's protocol, per sleep that applies a mask:
  1. write `sleep_mask_prepared` {sleep_id, mask_digest, kept/pruned unit ids, synapse refs}   (`prepare`)
  2. write every domain unit's `sleep_verdict` row, each carrying `mask_digest`
  3. apply the mask to the active network                                                  (the consumer's)
  4. the learner checkpoint / `sleep` progress event records `applied_mask_digest`           (`expected_mask`)
  5. write `sleep_mask_commit` {sleep_id, mask_digest, post-apply state digest}             (`write_commit`)
A prepared mask counts as applied only once a commit row carries it; after a crash `restore_mask`
writes that row or resolves the mask rolled back.

Restore's rule (D21; integrator rulings #7453, #7551, #7706): a commit-less row only R2's event
names resolves ROLLED BACK once any later evidence exists in lake order -- a later prepared row,
ANY R2 event after the latest sleep event at its key, or a checkpoint cursor past that event --
unless the checkpoint state PROVES it, which takes all four limits of ruling #7706 (2):
  (i)   the checkpoint names no mask (the sentinel);
  (ii)  the row has a WITNESS: a pruned unit or synapse that no sibling at its (sleep_id, tick)
        and no later prepared mask names;
  (iii) the checkpoint state carries the mask, its witness included;
  (iv)  no sibling is committed at its key.
Rolled back is state-equivalent on the mask's own effects. A sibling COMMITTED at the key rolls
the row back; restore refuses only a checkpoint state that contradicts that committed mask (it
still holds a unit the mask pruned; O14). The checkpoint carries 'cursor' beside 'state', checked
by R2's own `check_cursor`. Not closed here, OWED to O1: a non-mask change (R2's rewirer, read
through 'an absent synapse is bit 0') can still carry a witness (lens A P1c; O11 (a): no
checkpoint mask field now); a bit-0 synapse the state never held is an effect-free witness
carried by absence (an absent synapse is bit 0), an untested null, owed to O1 as well (enforcer
#7763 NIT-1). The cursor and events now come from the brain's own saved learner file and lake
(`g6_mask_binding.r2_cursor` + `r2_events`, the latter bound by the saved prefix digest as hydrate
binds it); still owed, as P4 wiring after the deciding read: r2.v1 carrying `applied_mask_digest`
and the sleep path applying a mask.

This module writes rows through G3's ONE lake writer (`Ledger.record_event`) and reads no active
network: the apply itself is the masked arm's, and the structural arm runs inside R3's owned campaign
(ruling 3), so nothing here runs a seed.

  PYTHONUTF8=1 PYTHONPATH=src python -m snn_data_lake.instruments.sleep_mask_apply   (self-check, lake-free)
"""

from collections.abc import Mapping
from os import PathLike
from pathlib import Path

from snn_data_lake.instruments.joint_mask_search import mask_digest

# A12 step 5's post-apply state digest: sha256 hex of the canonical compact JSON (sorted keys,
# separators (",", ":")), the spelling joint_mask_search.mask_digest uses. P2 (enforcer #6989 MINOR-2):
# R3's byte-identical helper, imported, never a second copy.
from snn_data_lake.instruments.sleep_plasticity_ab import canonical_digest as state_digest

# R2's event order, the parser that writes the learner checkpoint's cursor (Brain._r2_sleep_learning:
# `ixn._cursor = _event_order(eid)`): restore orders a sleep event against the checkpoint with it (P2).
from snn_data_lake.readout.interaction_learning import check_cursor, event_order

#: The value a `sleep` event / checkpoint carries when NO mask was applied: R2's sentinel (ruling 33).
#: distinct-from: substrate/learner_events.py::NONE_SLOT (R2's own copy, on R2's branch) -- the same
#:   literal for the same slot; the integrator points both at one constant.
SENTINEL = "none"

# distinct-from: sleep/lake_consolidation.py::LakeConsolidation.consolidate, growth/growth_loop.py::Ledger.record_event,
#   gates/unit_label_gate.py::check_saved -- record pruning, another owner's row writer, and a saved-record
#   validator. This builds one mask row set and checks an applied-mask claim against it. Sites read.
APPLIED_UNCOMMITTED = "applied_mask_uncommitted"  # the event names a digest no commit row carries
APPLIED_NOT_PREPARED = (
    "applied_mask_not_prepared"  # the digest names a mask prepared at another tick
)
APPLIED_MISSING = (
    "applied_mask_missing"  # a committed mask was prepared for this tick; the slot still says none
)
APPLIED_EMPTY_MASK = (
    "applied_mask_empty"  # a claimed, committed mask with kept, pruned AND synapses all empty
)


def prepare(sleep_id, tick, *, kept=(), pruned=(), synapses=()):
    """A12 step 1's row: {kind, sleep_id, tick, kept, pruned, synapses, mask_digest}. The digest is
    `joint_mask_search.mask_digest` over THIS row (ruling 17a: one function, imported, never rewritten),
    so the row is self-identifying and the digest is order-invariant by construction."""
    synapses = list(synapses)
    if not kept and not pruned and not synapses:
        # EXACTLY the fully-empty shape (P2); a kept-only mask is NOT refused here
        raise ValueError(
            "prepare refuses the fully-empty mask: kept, pruned and synapses all empty"
        )
    if {str(u) for u in kept} & {str(u) for u in pruned}:
        raise ValueError("prepare refuses a unit both kept and pruned")
    bad = [bit for *_, bit in synapses if _bit(bit) is None]
    if bad:
        raise ValueError(f"prepare refuses synapse bit {bad[0]!r}: no 0/1 int or bool")
    row = {
        "kind": "sleep_mask_prepared",
        "sleep_id": sleep_id,
        "tick": _tick(tick, sleep_id),
        "kept": sorted(str(u) for u in kept),
        "pruned": sorted(str(u) for u in pruned),
        "synapses": [
            [str(kind), str(pre), str(post), _bit(bit)] for kind, pre, post, bit in synapses
        ],
    }
    row["mask_digest"] = mask_digest(row)
    return row


# distinct-from: instruments/joint_mask_search.py::mask_digest -- digests int(bool(bit)) of ANY value;
#   this admits only 0/1 ints and bools, so the digest never decides a spelling. Site read.
def _bit(value):
    """A synapse bit as 0 or 1, from a 0/1 int or a bool (mask_digest's int(bool(bit)) on the values
    it agrees on); None for any other value ('0', '1', 2, None), which every reader refuses by name."""
    return int(value) if type(value) in (int, bool) and value in (0, 1) else None


def write_prepared(ledger, row):
    """A12 step 1: the prepared row, through G3's one writer (no private call, no second GoalStore)."""
    if row.get("kind") != "sleep_mask_prepared":
        raise ValueError(f"write_prepared takes a prepared row, got {row.get('kind')!r}")
    ledger.record_event(dict(row))
    return row


def write_commit(ledger, prepared, state_digest):
    """A12 step 5: the commit row {kind, sleep_id, mask_digest, state_digest}. Only a COMMITTED mask is
    applied state; a prepared row without one is resolved by `restore_mask`."""
    row = {
        "kind": "sleep_mask_commit",
        "sleep_id": prepared["sleep_id"],
        "mask_digest": prepared["mask_digest"],
        "state_digest": str(state_digest),
    }
    ledger.record_event(dict(row))
    return row


class InjectedCrash(RuntimeError):
    """C18's planted crash: `apply_transaction(..., crash_at=i)` raises it at boundary i, in A12 order
    0 before 1; 1 between 1 and 2; 2 inside 2 (after the first verdict); 3 between 2 and 3; 4 between 3
    and 4; 5 between 4 and 5; 6 after 5."""


def apply_transaction(ledger, net, prepared, verdicts, *, store, crash_at=None):
    """A12 steps 1-5 as one transaction; returns the commit row. `net` is the active network (it owns
    `apply_mask(prepared)`, `checkpoint()` and `state()`); `store["checkpoint"]` is the learner
    checkpoint step 4 replaces. Refused before any row lands or the network moves: a prepared row whose
    body no longer digests to its mask_digest; a tick `_tick` refuses; a (sleep_id, tick) the lake
    already commits a mask at (one key commits one mask); a verdict that does not name the prepared
    row's sleep_id and mask_digest; a unit both kept and pruned; a verdict set whose units are not exactly kept +
    pruned, each on its own side (step 2: EVERY domain unit's verdict, so an empty set is refused,
    and a synapse-only mask cannot transact); a crash_at that is not an int in 0..6. CALLER
    PRECONDITION (owed to O1, lens C m1): an exception after step 3 is fatal to the process; caught
    and continued, the network carries a mask whose commit never lands."""
    verdicts = list(verdicts)
    digest = prepared["mask_digest"]
    if mask_digest(prepared) != digest:
        raise ValueError(f"prepared row no longer digests to its mask_digest {digest}")
    sleep_id = prepared["sleep_id"]
    tick = _tick(prepared["tick"], sleep_id)
    held = expected_mask(ledger.events(), sleep_id, tick)
    if held != SENTINEL:
        raise ValueError(
            f"({sleep_id}, {tick}) already has committed mask {held}; one key commits one mask"
        )
    if crash_at is not None and (type(crash_at) is not int or crash_at not in range(7)):
        raise ValueError(f"crash_at must be one of C18's boundaries 0..6, got {crash_at!r}")
    if {str(u) for u in prepared["kept"]} & {str(u) for u in prepared["pruned"]}:
        raise ValueError(f"mask {digest} keeps and prunes one unit")
    if not verdicts:
        raise ValueError(f"mask {digest}: an empty verdict set is refused (A12 step 2)")
    sides = {str(u): side for side in ("kept", "pruned") for u in prepared[side]}
    for v in verdicts:
        if (
            v.get("kind") != "sleep_verdict"
            or str(v.get("sleep_id")) != str(prepared["sleep_id"])
            or str(v.get("mask_digest")) != str(digest)
        ):
            raise ValueError(f"verdict does not carry the prepared mask {digest}: {v!r}")
        if "unit_id" not in v or sides.get(str(v["unit_id"])) != v.get("verdict"):
            raise ValueError(f"verdict does not match its unit's side of the mask: {v!r}")
    if sorted(str(v["unit_id"]) for v in verdicts) != sorted(sides):
        raise ValueError(f"verdicts must name every unit of the mask once: {sorted(sides)}")

    def boundary(i):
        if crash_at == i:
            raise InjectedCrash(i)

    boundary(0)
    write_prepared(ledger, prepared)
    boundary(1)
    for i, v in enumerate(verdicts):
        ledger.record_event(dict(v))
        if i == 0:
            boundary(2)
    boundary(3)
    net.apply_mask(prepared)
    boundary(4)
    store["checkpoint"] = net.checkpoint()
    boundary(5)
    commit = write_commit(ledger, prepared, state_digest(net.state()))
    boundary(6)
    return commit


# distinct-from: growth/capacity_certificate.py -- lift_keys builds synapse/rank pairs; growth/h01_ingest.py
#   (propagation), growth/arealization.py (wiring census), instruments/sleep_pressure.py (learner rows),
#   substrate/learner_events.py (the sleep event's digest keys): none reads commit rows or a (sleep_id,
#   tick) key. Both helpers replace inline copies in THIS file. Sites read.
def _commits(rows):
    """Every committed (sleep_id, mask_digest) pair, as strings: the ONE pass over commit rows."""
    return {
        (str(r.get("sleep_id")), str(r["mask_digest"]))
        for r in rows
        if r.get("kind") == "sleep_mask_commit"
    }


def _committed_digests(rows, sleep_id):
    return {d for s, d in _commits(rows) if s == str(sleep_id)}


# distinct-from: growth/neurogenesis_engine.py -- _run drives ticks. Site read.
# distinct-from: instruments/sleep_pressure.py -- ends lists oracle request ticks. Site read.
# distinct-from: gates/unit_label_gate.py -- consumed is a ticket flag. Site read.
# distinct-from: gates/eprop_transport_gate.py -- a declaration lookup. Site read.
# distinct-from: growth/heterogeneous_microcircuit.py -- run_circuit drives ticks. Site read.
def _at_key(row, sleep_id, tick):
    """True when `row` sits at (sleep_id, tick), the redo key D21 item 2 names; ticks compare as
    integers (R2's event spells the tick str(int), Brain._r2_sleep_learning). The sleep_id is read
    first, so only a row at this sleep_id can refuse."""
    if str(row.get("sleep_id")) != str(sleep_id):
        return False
    return _tick(row.get("tick"), sleep_id) == _tick(tick, sleep_id)


def _tick(value, sleep_id):
    """`value` as an int >= 0 (R2's sleep-tick counter): a non-negative int (never a bool, and never
    a float or numpy integer such as 41.0 or np.int64(41)) or an ASCII digit string; anything else
    is refused by name. A tick orders events within one boot only: R2 restarts it every boot."""
    if (type(value) is int and value >= 0) or (
        isinstance(value, str) and value.isascii() and value.isdigit()
    ):
        return int(value)
    raise ValueError(f"no integer tick at sleep_id {sleep_id}: {value!r}")


def mask_committed(rows_or_home, sleep_id, mask_digest) -> bool:
    """D20: a commit must match BOTH fields; preparation alone proves nothing.

    Accept event rows or an explicit home directory containing brain_lake.bin.
    Reuse GoalStore's lake codec and the existing commit-row reader (P2).
    """
    if isinstance(rows_or_home, (str, PathLike)):
        from snn_data_lake.growth.learning_progress import GoalStore

        rows_or_home = GoalStore(str(Path(rows_or_home) / "brain_lake.bin")).events()
    return (str(sleep_id), str(mask_digest)) in _commits(rows_or_home)


# distinct-from: growth/growth_loop.py::Ledger -- folds "problem"/"unit" rows, passes sleep rows through;
#   gates/unit_label_gate.py::engine_rows, instruments/report_order_probe.py::t081_read,
#   growth/neurogenesis_engine.py::placement, growth/candidate_lifecycle.py::contribution -- census rows,
#   per-seed fractions, unit placement, a residual score. None folds sleep verdicts. Sites read.
def fold_verdicts(rows):
    """A12's fold: {unit_id: verdict}, the latest COMMITTED verdict per unit in lake order. A verdict
    whose (sleep_id, mask_digest) no commit row carries changes nothing."""
    commits = _commits(rows)
    folded = {}
    for r in rows:
        key = (str(r.get("sleep_id")), str(r.get("mask_digest")))
        if r.get("kind") == "sleep_verdict" and key in commits:
            folded[str(r["unit_id"])] = r["verdict"]
    return folded


# distinct-from: growth/learning_progress.py -- GoalStore.append_event writes a row, resolves nothing;
#   sleep/structural_rewiring.py (topology pass), growth/growth_stop.py (feed cursor),
#   instruments/memory_diagnostic.py and instruments/world_red_probe.py (row statistics): none resolves a
#   commit-less mask. Sites read.
def _resolve_once(i, rows, events, checkpoint, past, last_prepared, memo):
    """D21 + ruling #6977 O3: how restore resolves the commit-less prepared row `rows[i]` --
    "checkpoint" (the checkpoint names it: it is post-apply, so redo never runs on it), "event" (the
    LATEST of R2's sleep events at its (sleep_id, tick) names it), or "rolled_back" (the sentinel, no
    event, or a sibling: a mask prepared at that key, committed or not). Ruling #7453's one rule
    comes first: a row only the event names, with ANY later evidence in LAKE ORDER (ruling #7551:
    R2's tick restarts every boot, so a raw tick orders nothing across boots) -- a prepared row
    after it in the lake (`last_prepared`), ANY R2 event after the latest sleep event at its key
    (ruling #7706 (1): a boot that learned from turns and died before R2 flushed ran without it),
    or a checkpoint cursor past that event's R2 order (`past[j]` for event j) -- resolves rolled
    back, never refused: a later boot or night already ran without it. Unless the checkpoint's
    state proves it (ruling #7551, limited by ruling #7706 (2)): the checkpoint names no mask (the
    sentinel; a checkpoint naming another mask holds THAT mask's state), the row has a witness
    (`_witnessed`), the state carries the mask (`_state_unproved`), and no sibling is committed at the
    key (above). A later run then carried it, so it completes from that state ("checkpoint").
    Otherwise one key commits one mask: a checkpoint naming this mask beside a latest event naming
    another mask at the key is refused naming both, unless that mask itself resolves rolled back
    here (O13, ruling #7551: a stale event of a rolled-back try is no rival). A sibling already
    COMMITTED at the key decides first (O14, ruling #7706 (4); ruling #7765): this row resolves
    rolled back, never refused for itself, unless the checkpoint CONTRADICTS the committed mask,
    an integrity fault refused by name: it names a mask prepared at this key that is not the
    committed one (the network carries a mask the lake says never happened; a checkpoint naming a
    later night's mask at another key is no contradiction), or its state still holds a unit that
    mask pruned (a pruned unit never returns; kept units and synapse bits move on in later
    nights). A malformed state is refused as malformed (`_state_malformed`), never as either. An
    event naming a digest no mask prepared at the key carries is refused visibly, as
    `check_applied_mask` refuses it. Cost O(E + R) per row: `past` is built once per restore, the
    key's prepared rows and commits are rebuilt per row, and every row is resolved ONCE per
    restore (`_resolve` memoises; the O13 case reads the event's mask through it, and that inner
    call never recurses: the checkpoint does not name its mask)."""
    prepared = rows[i]
    sleep_id, tick = prepared["sleep_id"], prepared["tick"]
    own = str(prepared["mask_digest"])
    ckpt = str(checkpoint.get("applied_mask_digest", SENTINEL))
    at_key = [
        j for j, e in enumerate(events) if e.get("kind") == "sleep" and _at_key(e, sleep_id, tick)
    ]
    event = str(events[at_key[-1]].get("applied_mask_digest", SENTINEL)) if at_key else SENTINEL
    keyed = [
        j
        for j, r in enumerate(rows)
        if r.get("kind") == "sleep_mask_prepared" and _at_key(r, sleep_id, tick)
    ]
    siblings = {str(rows[j]["mask_digest"]) for j in keyed} - {own}
    if event not in (own, SENTINEL, *siblings):
        raise ValueError(f"sleep event at ({sleep_id}, {tick}) claims mask {event}, prepared {own}")
    committed = sorted(siblings & _committed_digests(rows, sleep_id))
    if committed and ckpt in {own, *siblings} - set(committed):
        raise ValueError(
            f"checkpoint names mask {ckpt}, which contradicts committed mask {', '.join(committed)} "
            f"at ({sleep_id}, {tick}); mask {own} is also prepared there"
        )
    if committed:
        malformed = _state_malformed(checkpoint["state"])
        if malformed:
            raise ValueError(f"checkpoint state malformed: {malformed}")
        members = {str(u) for u in checkpoint["state"]["members"]}
        for held in committed:
            held_pruned = {
                str(u)
                for j in keyed
                if str(rows[j]["mask_digest"]) == held
                for u in rows[j]["pruned"]
            }
            if held_pruned & members:
                raise ValueError(
                    f"checkpoint state contradicts committed mask {held} at ({sleep_id}, {tick}): "
                    f"it still holds a pruned unit; mask {own} is also prepared there"
                )
    if committed:
        return "rolled_back"
    later = event == own != ckpt and (
        i < last_prepared or at_key[-1] < len(events) - 1 or past[at_key[-1]]
    )
    proved = (
        later
        and ckpt == SENTINEL
        and _witnessed(i, rows)
        and not _state_unproved(prepared, checkpoint["state"])
    )
    if later and not proved:
        return "rolled_back"
    if own not in (ckpt, event) and event in (SENTINEL, *siblings):
        return "rolled_back"
    if (
        ckpt == own
        and event not in (own, SENTINEL)
        and not all(
            _resolve(j, rows, events, checkpoint, past, last_prepared, memo) == "rolled_back"
            for j in keyed
            if str(rows[j]["mask_digest"]) == event
        )
    ):
        raise ValueError(
            f"masks {own} and {event} both claim ({sleep_id}, {tick}); one key commits one mask"
        )
    return "checkpoint" if ckpt == own or proved else "event"


def _resolve(i, rows, events, checkpoint, past, last_prepared, memo):
    """`_resolve_once`, memoised per restore in `memo` {row index: resolution} (lens C n6)."""
    if i not in memo:
        memo[i] = _resolve_once(i, rows, events, checkpoint, past, last_prepared, memo)
    return memo[i]


# distinct-from: _is_empty_mask_row (below) -- one row's all-empty shape, not a comparison across masks.
def _witnessed(i, rows):
    """Ruling #7706 (2)(ii): True when the prepared row `rows[i]` has a WITNESS, a pruned unit or a
    synapse (kind, pre, post) that no other mask prepared at its (sleep_id, tick), and no mask
    prepared after it in the lake, names (kept, pruned or synapse). Without one, a state that
    carries the mask cannot tell a run that carried it from a sibling or later mask that made the
    same change itself (P1, P6), or from no change at all (a kept-only mask, cr2)."""
    prepared = rows[i]
    own, sleep_id, tick = str(prepared["mask_digest"]), prepared["sleep_id"], prepared["tick"]
    others = [
        r
        for j, r in enumerate(rows)
        if r.get("kind") == "sleep_mask_prepared"
        and str(r["mask_digest"]) != own
        and (j > i or _at_key(r, sleep_id, tick))
    ]
    units = {str(u) for r in others for side in ("kept", "pruned") for u in r[side]}
    synapses = {tuple(map(str, s[:3])) for r in others for s in r["synapses"]}
    return bool(
        {str(u) for u in prepared["pruned"]} - units
        or {tuple(map(str, s[:3])) for s in prepared["synapses"]} - synapses
    )


# distinct-from: substrate/learner_events.py -- sleep_digests are what R2's own redo compares
#   (readout/interaction_learning.py::SpikingInteractionLearner.hydrate), the stronger proof O1
#   binds; this is the hook's stub check.
# distinct-from: gates/move_gate.py -- census-mode pair refusal, not a redo proof. Site read.
# distinct-from: gates/dormancy_gate.py -- the phantom-import red, not a redo proof. Site read.
# distinct-from: growth/cortical_prior.py -- e_fraction, a measured constant lookup. Site read.
# distinct-from: instruments/inseparable_mapping.py -- _decode, a code lookup. Site read.
def _unproved(prepared, proof):
    """Why a redo proof does not prove `prepared` applied, or None: it must be a Mapping naming the
    mask, with a state `_state_unproved` accepts."""
    if not isinstance(proof, Mapping):
        return f"it returned a {type(proof).__name__}, not a checkpoint-shaped proof"
    if str(proof.get("applied_mask_digest")) != str(prepared["mask_digest"]):
        return f"it returned applied_mask_digest {proof.get('applied_mask_digest')!r}"
    return _state_unproved(prepared, proof.get("state"))


def _state_malformed(state):
    """Why `state` has no checkpoint-state shape, or None: a Mapping whose members are a list or
    tuple and whose synapses are [kind, pre, post, bit] entries with bits `_bit` reads. Shape
    only: a malformed state is refused by this name, never read as a contradiction or a proof."""
    if not isinstance(state, Mapping) or not isinstance(state.get("members"), (list, tuple)):
        return "state has no list of members"
    synapses = state.get("synapses", ())
    if not isinstance(synapses, (list, tuple)) or any(
        not isinstance(s, (list, tuple)) or len(s) != 4 for s in synapses
    ):
        return "state's synapses are not [kind, pre, post, bit] entries"
    bad = [b for *_, b in synapses if _bit(b) is None]
    if bad:
        return f"state's synapse bit {bad[0]!r} is no 0/1 int or bool"
    return None


def _state_unproved(prepared, state):
    """Why `state` does not carry `prepared`, or None: its members (a list or tuple) hold every kept
    unit and none of the pruned, and its synapses, [kind, pre, post, bit] entries, carry each of
    the mask's synapse bits. The checkpoint-state proof and the committed-mask contradiction read a
    state alone, never a proof dict built to pass `_unproved`'s digest check (lens C n4)."""
    malformed = _state_malformed(state)
    if malformed:
        return f"its {malformed}"
    members = {str(u) for u in state["members"]}
    if {str(u) for u in prepared["pruned"]} & members:
        return "its state still holds a pruned unit"
    if not {str(u) for u in prepared["kept"]} <= members:
        return "its state dropped a kept unit"
    # prepare's spelling (`_bit`); a synapse the state lacks is bit 0
    bits = {(str(k), str(pre), str(post)): _bit(b) for k, pre, post, b in state.get("synapses", ())}
    if any(bits.get((k, pre, post), 0) != b for k, pre, post, b in prepared["synapses"]):
        return "its state does not carry the mask's synapse bits"
    return None


def restore_mask(rows, store, *, events=(), redo=None):
    """A12's restore rule (D21-amended, ruling #6977) over G6's lake rows, R2's `sleep` progress
    `events` (their OWN argument: a `sleep` row inside `rows` is never read) and the restored checkpoint;
    returns ({"state", "folded"[, "pending_redo"]}, rows to write). A prepared mask WITH a commit is
    applied state. One WITHOUT a commit resolves (`_resolve`) to:
      - checkpoint: the checkpoint is post-apply, so ITS state's digest goes on the commit row;
      - event: the event proves the apply the checkpoint predates. `redo(prepared, state)` (R2's redo)
        returns a checkpoint-shaped proof {applied_mask_digest, state}; one `_unproved` rejects, or
        whose members are not the handed state's minus the pruned units, is refused, else its
        state's digest goes on the commit row. With no hook nothing is written: the row is listed under "pending_redo" and its verdicts stay out of the fold. With ANY later
        evidence in lake order (rulings #7453, #7551, in `_resolve`) the row is never redone: it
        completes from the checkpoint when the checkpoint's state proves it, else it rolls back,
        so only the lake's last prepared row can be redone or pending;
      - rolled back: nothing is written, no row is deleted (P4b), its verdicts stay out of the fold.
    A second restore over the written rows writes none. A checkpoint without "state" (R2's r2.v1
    carries none) or without "cursor" is refused by name (ruling #7706 (3)); so is a None cursor
    beside any event, a cursor `interaction_learning.check_cursor` refuses (no (session, seq) pair
    of ints, or the order of no event in `events`, as hydrate refuses it), and an event without
    its R2 identity (event_id). With no event at all, a None cursor is the only one there is.
    CALLER PRECONDITION (owed to O1, lens C m1): the written rows land in the lake before the brain
    runs on; a night run before they land is later evidence that can roll back a mask the network
    carries, unless the checkpoint's state proves it. Cost: each commit-less row is resolved once,
    O(E + R) (memoised, the O13 case included), so a restore is O(P * (E + R)) for P prepared rows,
    E events and R rows."""
    checkpoint = store["checkpoint"]
    if "state" not in checkpoint:
        raise ValueError(
            "restore_mask needs the checkpoint's 'state'; this checkpoint carries none "
            f"(keys {sorted(checkpoint)}: R2's r2.v1 shape, OWED to D21/O1)"
        )
    if "cursor" not in checkpoint:
        raise ValueError(
            "restore_mask needs the checkpoint's 'cursor' beside its 'state' (R2's order of the "
            "last event it saw; OWED to D21/O1)"
        )
    cursor = checkpoint["cursor"]
    state = checkpoint["state"]
    if not isinstance(state, Mapping):
        raise ValueError(
            f"checkpoint state malformed: it is a {type(state).__name__}, not a mapping"
        )
    events = list(events)
    if cursor is None and events:
        raise ValueError("checkpoint cursor is None beside R2 events; R2 sets it at every event")
    # read once: every event's R2 order; the cursor must be one of them (hydrate's own check)
    orders = []
    for j, e in enumerate(events):
        try:
            orders.append(event_order(e.get("event_id")))
        except ValueError as refusal:
            raise ValueError(f"R2 event {j} (kind {e.get('kind')!r}): {refusal}") from refusal
    cursor = check_cursor(tuple(cursor) if type(cursor) is list else cursor, orders=orders)
    past = [cursor is not None and cursor > order for order in orders]
    commits = _commits(rows)
    last_prepared = max(
        (i for i, r in enumerate(rows) if r.get("kind") == "sleep_mask_prepared"), default=-1
    )
    written, pending, memo = [], [], {}
    for i, r in enumerate(rows):
        key = (str(r.get("sleep_id")), str(r.get("mask_digest")))
        if r.get("kind") != "sleep_mask_prepared" or key in commits:
            continue
        how = _resolve(i, rows, events, checkpoint, past, last_prepared, memo)
        if how == "rolled_back":
            continue
        if how == "event":
            if redo is None:
                pending.append(r)
                continue
            proof = redo(r, state)
            reason = _unproved(r, proof)
            pruned = {str(u) for u in r["pruned"]}
            if (
                not reason
                and {str(u) for u in proof["state"]["members"]}
                != {str(u) for u in state.get("members", ())} - pruned
            ):
                # the redo applies THIS mask: members other than the handed ones minus its pruned
                # units are a change the mask did not make (panel-g6-a NIT-2, P10)
                reason = "its state's members are not the handed state's minus the pruned units"
            if reason:
                raise ValueError(f"redo did not prove mask {r['mask_digest']}: {reason}")
            state = proof["state"]
        written.append(
            {
                "kind": "sleep_mask_commit",
                "sleep_id": r["sleep_id"],
                "mask_digest": r["mask_digest"],
                "state_digest": state_digest(state),
            }
        )
        commits.add(key)
    restored = {"state": state, "folded": fold_verdicts([*rows, *written])}
    if pending:
        restored["pending_redo"] = pending
    return restored, written


# distinct-from: reservoir/recurrent_pool.py::check_r_b3_hosted_red -- a float-accumulation red on one witness,
#   not a restored-state comparison. Site read.
def check_restored(restored, reference):
    """C18 (replaced): the COMPLETE restored state against the registered reference for its crash
    boundary -- every state field (membership, labels, synapse families, weights digest) and the folded
    verdicts and the pending redo list, never a digest lookup alone; a field one side lacks differs.
    Returns the first differing field's refusal reason, or None."""
    fields = sorted({*restored["state"], *reference["state"]})
    for key in fields:
        if key not in restored["state"] or key not in reference["state"]:
            return f"restored state {key} is on one side only"
        if restored["state"][key] != reference["state"][key]:
            return f"restored state {key} differs from the reference"
    if restored["folded"] != reference["folded"]:
        return "restored folded verdicts differ from the reference"
    if restored.get("pending_redo", []) != reference.get("pending_redo", []):
        return "restored pending_redo differs from the reference"
    return None


# distinct-from: growth/placement.py -- labels_by indexes unit ids by label. Site read.
# distinct-from: sleep/episode_consolidation.py -- _pattern_key is an assembly crc32. Site read.
def _save_key(row):
    """One saved record's identity, keyed by str() like `_commits` (lens C m6)."""
    return (str(row.get("unit_id")), str(row.get("sleep_id")), str(row.get("mask_digest")))


# distinct-from: growth/growth_loop.py::Ledger.record_sleep_save -- the row WRITER this calls;
#   gates/unit_label_gate.py::check_saved -- the saved record's VALIDATOR, which reads no sleep rows. This
#   decides WHICH verdicts become saved records; engine/brain.py::Brain._flush_growth flushes the grown
#   substrate, not verdicts. Sites read.
def save_unit_records(ledger):
    """D20's saved-record orchestration: one `sleep_save` row {unit_id, sleep_id, mask_digest, verdict} per
    COMMITTED verdict, through `Ledger.record_sleep_save`; a verdict of an uncommitted mask saves nothing,
    and a (unit_id, sleep_id, mask_digest) already saved is not written again. Returns the rows written."""
    rows = ledger.events()
    commits = _commits(rows)
    saved = {_save_key(r) for r in rows if r.get("kind") == "sleep_save"}
    written = []
    for r in rows:
        key = _save_key(r)
        if r.get("kind") != "sleep_verdict" or key in saved:
            continue
        if (str(r["sleep_id"]), str(r["mask_digest"])) not in commits:
            continue
        payload = {
            "unit_id": r["unit_id"],
            "sleep_id": r["sleep_id"],
            "mask_digest": r["mask_digest"],
            "verdict": r["verdict"],
        }
        ledger.record_sleep_save(payload)
        saved.add(key)
        written.append({"kind": "sleep_save", **payload})
    return written


def saved_record_resolver(home):
    """D20: the `resolve_committed(sleep_id, mask_digest) -> bool` G7's `check_saved` calls, reading the
    lake at `home` through `mask_committed` (the ONE reader of sleep rows for "committed") on every call."""

    def resolve_committed(sleep_id, mask_digest):
        return mask_committed(home, sleep_id, mask_digest)

    return resolve_committed


def expected_mask(rows, sleep_id, tick):
    """A12 step 4's value: the `applied_mask_digest` the sleep event at (sleep_id, tick) must carry --
    the digest of the mask committed for that tick, or the SENTINEL when nothing was committed for it
    (a prepared-but-uncommitted mask is not applied, so it must never be claimed as applied)."""
    committed = _committed_digests(rows, sleep_id)
    found = SENTINEL
    for r in rows:
        # an uncommitted retry is not applied, so it never resets the slot (panel-g6-a MAJOR-2)
        if (
            r.get("kind") == "sleep_mask_prepared"
            and _at_key(r, sleep_id, tick)
            and str(r.get("mask_digest")) in committed
        ):
            found = str(r["mask_digest"])
    return found


def _is_empty_mask_row(row):
    """A fully-empty mask: nothing kept, nothing pruned, no synapse ref. The digest covers all three
    fields, so every prepared row carrying one digest agrees on whether it is empty."""
    return not row.get("kept") and not row.get("pruned") and not row.get("synapses")


def check_applied_mask(event, rows):
    """Ruling 33's check (`learner_events.check_applied_mask` at integration): the applied-mask claim on
    one sleep progress event against the lake's mask rows. Returns the refusal reason, or None;
    raises ValueError for an event tick `_tick` refuses, whatever digest it names.

    `event` is any mapping carrying `applied_mask_digest`, `sleep_id` and `tick`; `rows` are the
    `sleep_mask_prepared` / `sleep_mask_commit` rows of the same lake. A planted inconsistency in any of
    the four ways below is the O_mask red -- a check that cannot fire is deleted, not kept (P8).

    ORDER IS LOAD-BEARING: the sentinel branch returns before any digest check, so the empty-mask refusal
    below sits only in the path where a digest is actually claimed. Run first, it would override the
    pinned APPLIED_MISSING outcome for a "none"/absent-key event on the very row it refuses."""
    applied = str(event.get("applied_mask_digest", SENTINEL))
    sleep_id = event.get("sleep_id")
    tick = _tick(event.get("tick"), sleep_id)
    if applied == SENTINEL:
        if expected_mask(rows, sleep_id, tick) != SENTINEL:
            return APPLIED_MISSING
        return None
    if applied not in _committed_digests(rows, sleep_id):
        return APPLIED_UNCOMMITTED
    if expected_mask(rows, sleep_id, tick) != applied:
        return APPLIED_NOT_PREPARED
    if any(
        r.get("kind") == "sleep_mask_prepared"
        and _at_key(r, sleep_id, tick)
        and str(r.get("mask_digest")) == applied
        and _is_empty_mask_row(r)
        for r in rows
    ):
        # a forged fully-empty row (prepare() refuses it, so it can only be built by hand) with a valid
        # digest, committed and claimed at THIS (sleep_id, tick): proof of an applied mask that would
        # apply nothing. The (sleep_id, tick) match mirrors expected_mask above with the same coercion,
        # so a forged all-empty row at ANOTHER tick carrying a copied digest cannot refuse the honest
        # claim it would otherwise shadow (lens #716 Finding 1, upheld at #717).
        return APPLIED_EMPTY_MASK
    return None


def main():
    """Self-check (lake-free): the four O_mask reds each fire on a planted row set, the honest cases
    read None, the sentinel branch stays ahead of the empty-mask refusal, and the prepared row's digest
    is the one the check matches on."""
    good = prepare("s1-n3", 41, kept=["u1", "u3"], pruned=["u2"], synapses=[("feed", 0, 1, True)])
    commit_good = {
        "kind": "sleep_mask_commit",
        "sleep_id": "s1-n3",
        "mask_digest": good["mask_digest"],
        "state_digest": "ab" * 32,
    }
    rows = [good, commit_good]
    event = {"applied_mask_digest": good["mask_digest"], "sleep_id": "s1-n3", "tick": 41}
    assert check_applied_mask(event, rows) is None, "a committed mask at its own tick is honest"
    assert (
        check_applied_mask({**event, "applied_mask_digest": "0" * 64}, rows) == APPLIED_UNCOMMITTED
    )
    assert check_applied_mask(event, [good]) == APPLIED_UNCOMMITTED, "no commit, no applied mask"
    assert check_applied_mask({**event, "applied_mask_digest": SENTINEL}, rows) == APPLIED_MISSING
    other = prepare("s1-n3", 44, kept=["u1"], pruned=[], synapses=[])
    commit_other = {**commit_good, "mask_digest": other["mask_digest"]}
    both = [good, other, commit_good, commit_other]
    claim_other = {**event, "applied_mask_digest": other["mask_digest"]}
    assert check_applied_mask(claim_other, both) == APPLIED_NOT_PREPARED
    assert check_applied_mask({**event, "applied_mask_digest": SENTINEL}, [good]) is None, (
        "an uncommitted prepare claims nothing"
    )
    assert check_applied_mask(event, both) is None, (
        "the other tick's commit does not disturb this one"
    )
    # P2: prepare() refuses EXACTLY the fully-empty shape; a kept-only row still prepares
    try:
        prepare("s1-n3", 41)
        raise AssertionError("prepare must refuse the fully-empty mask")
    except ValueError:
        pass
    # P7 (corrected #662): the kept-only mask committed at ITS OWN tick stays accepted -- the new guard
    # is keyed on kept AND pruned AND synapses all empty, so it must not broaden to non-pruning masks
    claim_kept_only = {"applied_mask_digest": other["mask_digest"], "sleep_id": "s1-n3", "tick": 44}
    assert check_applied_mask(claim_kept_only, both) is None, (
        "a kept-only mask is not an empty mask"
    )
    # P3/P4: the forged bypass -- a fully-empty prepared row built BY HAND (prepare refuses it, so it
    # can only be forged), digested by the one imported function, committed and claimed at its own tick
    forged = {
        "kind": "sleep_mask_prepared",
        "sleep_id": "s1-n3",
        "tick": 41,
        "kept": [],
        "pruned": [],
        "synapses": [],
    }
    forged["mask_digest"] = mask_digest(forged)
    commit_forged = {
        "kind": "sleep_mask_commit",
        "sleep_id": "s1-n3",
        "mask_digest": forged["mask_digest"],
        "state_digest": "ab" * 32,
    }
    forged_rows = [forged, commit_forged]
    claim_forged = {"applied_mask_digest": forged["mask_digest"], "sleep_id": "s1-n3", "tick": 41}
    assert check_applied_mask(claim_forged, forged_rows) == APPLIED_EMPTY_MASK, (
        "a forged fully-empty committed mask is refused at its own tick"
    )
    # the guard is scoped to the (sleep_id, tick) the event names, like expected_mask: a forged all-empty
    # row at ANOTHER tick carrying a COPIED digest must not refuse the honest claim (lens #716 Finding 1,
    # upheld at #717)
    forged_stolen = {
        "kind": "sleep_mask_prepared",
        "sleep_id": "s1-n3",
        "tick": 44,
        "kept": [],
        "pruned": [],
        "synapses": [],
        "mask_digest": good["mask_digest"],
    }
    assert check_applied_mask(event, [good, commit_good, forged_stolen]) is None, (
        "a forged empty row at another tick cannot refuse the honest claim"
    )
    # P5: the SAME forged committed row with the string sentinel -- and with the key absent -- stays
    # APPLIED_MISSING: the sentinel branch returns before the empty-mask guard can fire
    assert (
        check_applied_mask({**claim_forged, "applied_mask_digest": SENTINEL}, forged_rows)
        == APPLIED_MISSING
    )
    assert check_applied_mask({"sleep_id": "s1-n3", "tick": 41}, forged_rows) == APPLIED_MISSING
    # P6: Python None is a separate claimed value (str(None) == "None"), not the string sentinel
    assert (
        check_applied_mask({**claim_forged, "applied_mask_digest": None}, forged_rows)
        == APPLIED_UNCOMMITTED
    )
    assert len(good["mask_digest"]) == 64
    print(
        "applied_mask check: O_mask reds reachable, the committed case honest, sentinel preserved"
    )


if __name__ == "__main__":
    main()
