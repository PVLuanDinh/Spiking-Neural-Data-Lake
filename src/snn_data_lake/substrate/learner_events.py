"""Typed R2 reader candidate, UNRUN: strict same-pass receipt, no invented producers.

Ctxread remains schema-only. Percept (R2 P3) has no learner effect; hydrate moves the cursor.
Sleep none sentinels do not establish deciding-mask recovery.
"""

import copy
import hashlib
import json
import os
import re
from collections import Counter

from snn_data_lake.substrate import home as _home

#: Read statically by `gates/gradient_claim_gate.py`; never imported by it.
GRADIENT_CLAIM = {
    "read_learner_events": (
        "NOT_A_RULE",
        "reads typed learner events from the lake and filters them for eligibility; no weight moves",
    ),
    "scan_learner_events": (
        "NOT_A_RULE",
        "the same read plus the boot counter; returns records, computes no learning update",
    ),
}

SCHEMA = "r2.v1"
EMPTY_PREFIX_DIGEST = hashlib.sha256(b"").hexdigest()
#: G0(c)'s authoritative-teaching events (engine/brain.py `_record_teaching`, schema "g0c.v1") already
#: carry every r2.v1 slot except `split`; the upcaster maps them and nothing else.
LEGACY_SCHEMA = "g0c.v1"

_IDENTITY = ("kind", "event_id", "stream", "session", "seq", "schema", "valid", "split")
#: Reviewers A+B 2026-12-06: the brain's own diary episode (engine/brain.py wake tick) is exactly
#: these slots, plus the boot `session` slot since R1 F3 (older lakes hold the shape without it); any
#: other kind-less record carrying a learner marker is refused as critical.
AUTOBIOGRAPHICAL_FIELDS = frozenset({"affect", "what", "when", "where", "who"})
_AUTOBIOGRAPHICAL_SHAPES = (AUTOBIOGRAPHICAL_FIELDS, AUTOBIOGRAPHICAL_FIELDS | {"session"})
_LEARNER_MARKERS = frozenset({"event_id", "session", "seq", "schema", "split", "src"})


# distinct-from: replay_hydration.py -- that instrument lists the kinds of frames appended after an
# offset for a test; this sorts a strict pass's non-learner episodes into receipt buckets by shape
# distinct-from: episode_consolidation.py -- _demo_episodes MAKES diary-shaped episodes for a demo;
# this CLASSIFIES a decoded episode against that shape (brain.py ~:205, sleep_pruner_census.py,
# structural_rewiring.py matched on wording only: asset paths, a workload, carrier validation)
def census_bucket(episode):
    """'autobiographical' / 'autobiographical+session' for the two closed kind-less diary shapes,
    else the field-set key it is counted under as foreign (never refused)."""
    keys = frozenset(episode)
    if "kind" not in episode and keys in _AUTOBIOGRAPHICAL_SHAPES:
        return "autobiographical+session" if "session" in keys else "autobiographical"
    return "fields:" + ",".join(sorted(keys))


#: Per learner kind: the slots an event must carry (never padded) and the encoders it may name. A kind
#: absent here is not yet written by any writer; asking for it is a caller error, not a refusal.
#: R2 T103 dispositions, per kind, two declared fields: `upcaster` (a name in UPCASTERS, or "none") and
#: `disposition` (a non-empty statement that must name `read-as-is` or the upcaster). Retention and the
#: migration class are NOT declared here: every learner event is an _T_EPISODE row, so both are read from
#: lake_engine.RETENTION / lake_migrate.TAG_DISPOSITIONS (tag 0x04). `lake_migrate.kind_disposition_problems`
#: refuses a kind with no (or an empty, or an inconsistent) row.
KIND_SPECS = {
    "posed_problem": {
        "slots": _IDENTITY + ("source", "target", "provenance", "encoder"),
        "encoders": frozenset({"g5.pool_features n_in=256"}),
        "upcaster": "none",
        "disposition": (
            "read-as-is: posed_problem rows are _T_EPISODE records (IMMORTAL); no legacy schema, "
            "so no upcaster"
        ),
    },
    "teach": {
        "slots": _IDENTITY + ("source", "target", "provenance", "encoder"),
        "encoders": frozenset({"text_features n_in=52"}),
        "upcaster": "g0c_teach",
        "disposition": (
            "upcast g0c_teach: legacy g0c.v1 teach rows are upcast to r2.v1 on read (adds "
            "split=train, nothing else); _T_EPISODE record (IMMORTAL), bytes never rewritten"
        ),
    },
    "turn": {
        "slots": _IDENTITY + ("source", "target", "provenance", "encoder"),
        "encoders": frozenset({"text_features n_in=52"}),
        "upcaster": "none",
        "disposition": (
            "read-as-is: turn rows are _T_EPISODE records (IMMORTAL); no legacy schema, "
            "so no upcaster"
        ),
    },
    # G3's context-read journal (g3-growth-loop.md state-branch amendment): one row per stepped
    # turn of a live memory unit, written before the step. episode_id / turn_index / grown_version
    # are ASCII decimals, the digest a lowercase sha256 hex token.
    "ctxread": {
        "slots": _IDENTITY
        + ("episode_id", "turn_index", "encoded_ranks_digest", "grown_version", "encoder"),
        "encoders": frozenset({"text_features n_in=52"}),
        "upcaster": "none",
        "disposition": (
            "read-as-is: ctxread rows are _T_EPISODE records (IMMORTAL); no legacy schema, "
            "so no upcaster"
        ),
    },
    # P2 (2.8 + the 2026-10-06 amendment): one row at the end of every learner-affecting sleep tick,
    # carrying digests of the state it left, so a restart can re-execute the tick and verify it.
    # `pending` and `applied_mask_digest` are sentinels ("none") until G6's producer exists.
    "sleep": {
        "slots": _IDENTITY
        + (
            "sleep_id",
            "night",
            "tick",
            "stage_index",
            "stage_name",
            "presentations_spent",
            "drawn",
            "rng_digest",
            "weights_digest",
            "rewirer_digest",
            "pending",
            "applied_mask_digest",
            "encoder",
        ),
        "encoders": frozenset({"text_features n_in=52"}),
        "upcaster": "none",
        "disposition": (
            "read-as-is: sleep rows are _T_EPISODE records (IMMORTAL); no legacy schema, "
            "so no upcaster"
        ),
    },
    # R2 part P3 (2.10): the grower's percept-transition record, written BEFORE the observation is
    # buffered. `x` is base64 of little-endian float64, `pseq` the per-session attempt counter,
    # `proto_boot` / `proto_flushed` the arm learner's durable prototype count (2.11 D2).
    "percept": {
        "slots": _IDENTITY
        + (
            "x",
            "category",
            "n_protos",
            "proto_boot",
            "proto_flushed",
            "pseq",
            "provenance",
            "encoder",
        ),
        # CI1 v6 0b item 2c: the 700-wide CI1 learner (raw stretch frames) beside the default 64
        "encoders": frozenset({"arm.percept gained width=64", "arm.percept gained width=700"}),
        "upcaster": "none",
        "disposition": (
            "read-as-is: percept rows are _T_EPISODE records (IMMORTAL); no legacy schema, "
            "so no upcaster"
        ),
    },
    # R2 F2 owed item (prototype journal r1, 2026-12-07): one write-ahead row per prototype the
    # vision or audio learner recruits, appended BEFORE the prototype enters the learner (their
    # inputs are not journaled, so only this row can show a recruit a kill lost). `store` is
    # `vis` or `aud`, `unit` the new id, `n_protos` the count after it, `x` base64 float64.
    "proto_recruit": {
        "slots": _IDENTITY + ("store", "unit", "n_protos", "x", "provenance", "encoder"),
        "encoders": frozenset({"growing_learner.v1 prototype"}),
        "upcaster": "none",
        "disposition": (
            "read-as-is: proto_recruit rows are _T_EPISODE records (IMMORTAL); no legacy schema, "
            "so no upcaster"
        ),
    },
    # POST-DATA 2026-10-13, owner2105/2106: one durable aggregate bout, never REM items.
    "sleep_bout": {
        "slots": _IDENTITY
        + (
            "bout",
            "rng_digest",
            "weights_digest",
            "rewirer_digest",
            "drawn",
            "presentations_spent",
            "encoder",
        ),
        "encoders": frozenset({"text_features n_in=52"}),
        "upcaster": "none",
        "disposition": (
            "read-as-is: sleep_bout rows are _T_EPISODE records (IMMORTAL); no legacy schema, "
            "so no upcaster"
        ),
    },
}

_CTXREAD_DECIMALS = ("episode_id", "turn_index", "grown_version")
_SHA256_HEX = re.compile(r"[0-9a-f]{64}")


#: the sentinel for a slot that has no value yet (the reader treats an empty slot as `missing_slot`)
NONE_SLOT = "none"


def __getattr__(name):
    """Ruling 33 / D21: `check_applied_mask` is G6's ONE check, re-exported (never copied), resolved on
    first use so importing this stdlib-only module does not pull sleep_mask_apply's torch chain."""
    if name == "check_applied_mask":
        from snn_data_lake.instruments.sleep_mask_apply import check_applied_mask

        return check_applied_mask
    raise AttributeError(f"module {__name__!r} has no attribute {name!r}")


def advance_prefix_digest(digest, event):
    """Round 5 (#2112): bind ordered content using the existing canonical episode codec."""
    from snn_data_lake.substrate.binlog import pack_episode

    return hashlib.sha256(bytes.fromhex(digest) + pack_episode(event)).hexdigest()


def prefix_digest(events, cursor):
    """Digest exactly the validated eligible prefix covered by a checkpoint cursor."""
    digest = EMPTY_PREFIX_DIGEST
    if cursor is None:
        return digest
    for event in events:
        digest = advance_prefix_digest(digest, event)
        if _order(event) == cursor:
            return digest
    raise ValueError("R2 checkpoint cursor is not in the eligible prefix")


def _canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"))


def _sha(value):
    return hashlib.sha256(_canonical(value).encode()).hexdigest()


#: bookkeeping a restart legitimately changes (re-deposits it counted, turns it refused): not state
_COUNTERS = ("_redo_count", "_unjournaled_refused")


def _state_without_counters(learner):
    tree = learner.state_dict()["tree"]
    return {**tree, "attrs": {k: v for k, v in tree["attrs"].items() if k not in _COUNTERS}}


#: the posed carrier map last written out, and its text
_CARRIERS = (None, b"")


def _weights_digest(learner):
    """`_sha(_state_without_counters(learner))` to the byte. The posed carriers are nearly all of that text and no
    sleep step changes them, so their part is written out once per map: a publish replaces the map, never edits it."""
    global _CARRIERS
    carriers = getattr(learner, "_g9_carriers", None)
    if not carriers:
        return _sha(_state_without_counters(learner))
    from snn_data_lake.readout.interaction_learning import _encode_state

    kept = _CARRIERS  # read once: another brain's thread may replace it
    if kept[0] is not carriers:
        _CARRIERS = kept = (carriers, _canonical(_encode_state(carriers)).encode())
    bare, mark = copy.copy(learner), "~the posed carriers~"
    bare._g9_carriers = mark
    before, after = _canonical(_state_without_counters(bare)).split(json.dumps(mark))
    digest = hashlib.sha256(before.encode())
    digest.update(kept[1])
    digest.update(after.encode())
    return digest.hexdigest()


#: The digests a `sleep` event carries and a redone tick must reproduce -- exactly these keys.
SLEEP_DIGESTS = ("rng_digest", "weights_digest", "rewirer_digest")
#: The progress slots a redone tick must also reproduce (panel m3: journaled, so compared).
SLEEP_PROGRESS = ("drawn", "presentations_spent")


def sleep_digests(learner, rewirer):
    """The three digests a `sleep` event carries (and a redone tick must reproduce): the learner's
    RNG state, its whole encoded state tree (weights, stack, replay counts, cursor) and the
    structural rewirer's state (`none` before the first pass). Floats serialize exactly."""
    return {
        "rng_digest": _sha(learner.rng.getstate()),
        "weights_digest": _weights_digest(learner),
        "rewirer_digest": NONE_SLOT if rewirer is None else _sha(rewirer.state_dict()),
    }


#: CI0 A-section 1 (bound 536826611f52): CALLER-supplied optional slots per kind, accepted by the ONE
#: writer beside the kind's listed slots and omitted when unset (default bytes unchanged). Writer-owned
#: metadata (`proto_boot`/`proto_flushed` on teach/turn) is not caller-supplied and is not listed here.
OPTIONAL_SLOTS = {"percept": frozenset({"scope"})}


def canonical_scope(value):
    """CI0: a task-scope value as journaled: a canonical non-negative decimal string ("7", never
    "", "-1", "1.5" or "007")."""
    return type(value) is str and value.isascii() and value.isdigit() and str(int(value)) == value


#: Refusal reasons, in the order the reader tests them (one reason per refused event).
REASONS = (
    "missing_slot",
    "unknown_schema",
    "unknown_encoder",
    "bad_identity",
    "invalid",
    "heldout",
    "instrument",
    "duplicate_id",
    "seq_regression",
)


def _production_lake():
    return os.path.normcase(
        os.path.abspath(os.path.join(os.path.expanduser("~"), ".snn_data_lake", "brain_lake.bin"))
    )


def _resolved(path):
    return os.path.normcase(os.path.abspath(path or _home.knowledge_path()))


# distinct-from: gates/safety_envelope.py, gates/eprop_transport_gate.py, brainstem/so101_arm.py, __init__.py, engine/live_brain.py -- is_envelope normalizes REPO-RELATIVE spellings lexically; the others are a declaration lookup, a pose test, an alias layer, a wiring test; this compares a lake FILE's physical identity on disk (all five read 2026-10-04)
def _is_production(path):
    """True when `path` names the production lake by its PHYSICAL identity, so a junction or a
    symbolic-link alias cannot bypass the refusal (cp3 #12): the same file when both exist, else the
    same canonical (link-resolved) path."""
    a, b = _resolved(path), _production_lake()
    if os.path.exists(a) and os.path.exists(b):
        return os.path.samefile(a, b)
    return os.path.normcase(os.path.realpath(a)) == os.path.normcase(os.path.realpath(b))


def _upcast_g0c_teach(event):
    """A `g0c.v1` teach event as `r2.v1`: the same slots, plus `split="train"`."""
    out = dict(event)
    out["schema"] = SCHEMA
    out.setdefault("split", "train")
    return out


#: The ONE registry of legacy-schema upcasters: name -> (legacy schema, kind, function). `_upcast` reads
#: only this, so the legacy schemas the reader accepts are exactly its rows; KIND_SPECS' `upcaster` field
#: must name each one (checked by `lake_migrate.kind_disposition_problems`).
UPCASTERS = {"g0c_teach": (LEGACY_SCHEMA, "teach", _upcast_g0c_teach)}


def _upcast(event):
    """A legacy-schema event as `r2.v1` through UPCASTERS (today only `g0c.v1` teach). Anything else as is."""
    for legacy_schema, kind, fn in UPCASTERS.values():
        if event.get("schema") == legacy_schema and event.get("kind") == kind:
            return fn(event)
    return event


def _order(event):
    return (int(event["session"]), int(event["seq"]))


def _refusal(event, spec, allow_instrument):
    """The reason this learner event is not eligible, or None. Identity checks come first."""
    if any(slot not in event or event[slot] in (None, "") for slot in spec["slots"]):
        return "missing_slot"
    if event["schema"] != SCHEMA:
        return "unknown_schema"
    if event["encoder"] not in spec["encoders"]:
        return "unknown_encoder"
    session, seq = str(event["session"]), str(event["seq"])
    ok = _home.is_decimal_id(session) and _home.is_decimal_id(seq)
    if not ok or event["event_id"] != f"{session}-{seq}":
        return "bad_identity"
    if event["kind"] == "ctxread" and not (
        all(_home.is_decimal_id(event[s]) for s in _CTXREAD_DECIMALS)
        and _SHA256_HEX.fullmatch(str(event["encoded_ranks_digest"]))
    ):
        return "bad_identity"
    if event["kind"] == "posed_problem":
        if (
            set(event) != set(spec["slots"])
            or event["stream"] != "posed"
            or event["provenance"] != "posed"
            or event["split"] != "train"
        ):
            return "bad_posed_contract"
        try:
            from snn_data_lake.readout.posed_problem import posed_source

            value = json.loads(event["source"])
            if posed_source(value) != event["source"] or value["problem_id"] != event["target"]:
                return "bad_posed_source"
        except (ValueError, TypeError, KeyError):
            return "bad_posed_source"
    if event["valid"] != "1":
        return "invalid"
    if event["split"] == "heldout":
        return "heldout"
    if event.get("provenance") == "instrument" and not allow_instrument:
        return "instrument"
    return None


def _canonical_decimal(s):
    return s.isascii() and s.isdigit() and str(int(s)) == s


class AcceptedIds:
    """Bounded boot: membership of the event ids a pass ACCEPTED, in O(sessions + gaps) instead of
    O(events). A canonical id "<session>-<seq>" whose seq extends its session's last run is held as
    a seq run; any other id (another spelling, or out of run order) is held as is. Exact membership."""

    def __init__(self):
        self._starts, self._ends, self._other = {}, {}, set()

    @staticmethod
    def _order(eid):
        if type(eid) is not str:
            return None
        a, sep, b = eid.partition("-")
        return (int(a), int(b)) if sep and _canonical_decimal(a) and _canonical_decimal(b) else None

    def add(self, eid):
        order = self._order(eid)
        if order is None:
            self._other.add(eid)
            return
        session, seq = order
        starts, ends = self._starts.setdefault(session, []), self._ends.setdefault(session, [])
        if ends and seq == ends[-1] + 1:
            ends[-1] = seq
        elif not ends or seq > ends[-1]:
            starts.append(seq)
            ends.append(seq)
        else:
            self._other.add(eid)

    def __contains__(self, eid):
        if eid in self._other:
            return True
        order = self._order(eid)
        if order is None or order[0] not in self._starts:
            return False
        from bisect import bisect_right

        starts, ends = self._starts[order[0]], self._ends[order[0]]
        i = bisect_right(starts, order[1]) - 1
        return i >= 0 and order[1] <= ends[i]


# distinct-from: faculties/theta_gamma_code.py, instruments/carried_state_controls.py, sleep/nightly_skills.py, engine/brain.py, faculties/global_workspace.py, sleep/lake_consolidation.py, sleep/episode_consolidation.py -- word overlap on "key" only (a repr char-sum, a replay diff, an RNG-state tuple, an event writer, a workspace contest, a recall-count content crc, an assembly content crc); none refuses a repeated learner event (all read 2026-10-07)
def _sleep_key(event):
    # A sleep event's redo key (r2 prereg 2.8 amendment): one re-execution per (sleep_id, tick).
    return ("sleep", event["sleep_id"], event["tick"]) if event["kind"] == "sleep" else None


# distinct-from: instruments/pool_selection.py, instruments/prior_drift_harness.py -- phrase overlap only (a stream contrast, a refusal slot); this checks a lake event's identity against the pass (both read 2026-10-04)
def _identity_refusal(event, seen, last):
    """Identity against what the pass has already accepted: a repeated id, or for a `sleep` event a
    repeated redo key `(sleep_id, tick)` (the first wins -- idempotence on identity, not on bytes),
    or a `(session, seq)` at or before the last accepted one (the lake order is authoritative)."""
    if event["event_id"] in seen or _sleep_key(event) in seen:
        return "duplicate_id"
    if last is not None and _order(event) <= last:
        return "seq_regression"
    return None


class _Classifier:
    """One pass's learner-event classification, record by record in lake order: eligibility plus
    identity against what THIS pass accepted (bounded: run-length ids, sleep keys). Pass 1 and pass 2
    of the strict boot read each run their own, so pass 2 re-derives eligibility from the bytes."""

    def __init__(self, kinds, allow_instrument, strict):
        self.kinds, self.allow_instrument, self.strict = kinds, allow_instrument, strict
        self.seen, self.last, self.refusals, self.max_session = AcceptedIds(), None, Counter(), 0

    def step(self, raw, ordinal=None):
        """(event or None, classified row or None) for one decoded episode."""
        n = _home.session_number(raw)
        if n is not None and n > self.max_session:
            self.max_session = n
        kind = raw.get("kind")
        if kind not in self.kinds:
            if self.strict and (
                kind in _home.LEARNER_EVENT_KINDS or raw.get("schema") in (SCHEMA, LEGACY_SCHEMA)
            ):
                return None, {"ordinal": ordinal, "reason": "unbound_kind"}
            if (
                self.strict
                and kind is None
                and _LEARNER_MARKERS & raw.keys()
                and not census_bucket(raw).startswith("autobiographical")
            ):
                return None, {"ordinal": ordinal, "reason": "kindless_marker"}
            return None, None
        event = _upcast(raw)
        reason = _refusal(event, KIND_SPECS[kind], self.allow_instrument)
        if reason is None and event["split"] != "train":
            reason = "unknown_split"
        if reason is None:
            reason = _identity_refusal(event, self.seen, self.last)
        if reason is not None:
            self.refusals[reason] += 1
            return None, {"ordinal": ordinal, "reason": reason}
        self.seen.add(event["event_id"])
        if kind == "sleep":
            self.seen.add(_sleep_key(event))
        self.last = _order(event)
        return event, {"ordinal": ordinal, "reason": "eligible", "event_id": event["event_id"]}


class StrictEvents:
    """The eligible learner events of one verified strict pass, as a RE-ITERABLE: each walk re-reads
    exactly the verified lake prefix (`home.strict_episode_replay`) and re-classifies it, so no event
    list is held. A walk raises at its end if the prefix changed since pass 1."""

    def __init__(self, proof, kinds):
        self._proof, self._kinds = proof, kinds

    def __iter__(self):
        c = _Classifier(self._kinds, False, True)
        kinds = frozenset(self._kinds)  # piece 2: other kinds are skipped before decoding
        for ordinal, episode in _home.strict_episode_replay(self._proof, kinds):
            if episode is not None:
                event, _ = c.step(episode, ordinal)
                if event is not None:
                    yield event


def scan_learner_events(
    kinds,
    *,
    path=None,
    include_sessions=None,
    exclude_sessions=None,
    allow_instrument=False,
    strict=False,
    return_receipt=False,
    cursor=None,
    observe=None,
    keep=None,
):
    """Compatibility reader (a list), or the strict boot read: PASS 1 streams the lake once into a
    receipt (per-record lists kept as chains + counts, refusals in full) and the events come back as
    a `StrictEvents` re-iterable, never a list. `cursor` (strict only) is the learner checkpoint's
    saved order: the receipt then also carries the prefix digest at it (None if absent), so the
    learner checks its checkpoint without a walk of its own. `observe` (strict only) is called with
    each eligible event of pass 1, in lake order, so a caller's own pre-scan rides that pass instead of
    a walk of its own (the boot's bracket scan; compose of G3 onto main, A+B ruled 2026-12-10). `keep`
    (list only) is called with each event, in lake order: the list holds what it returns, without the Nones."""
    kinds = tuple(kinds)
    if any(k not in KIND_SPECS for k in kinds):
        raise ValueError("no learner-event schema for requested kind")
    if return_receipt and not strict:
        raise ValueError("R2 complete receipt requires strict mode")
    if strict and (
        set(kinds) != set(KIND_SPECS)
        or include_sessions is not None
        or exclude_sessions is not None
        or allow_instrument
    ):
        raise ValueError("R2 complete recovery cannot omit kinds/sessions or admit instruments")
    if allow_instrument and _is_production(path):
        raise ValueError("allow_instrument=True refused on production lake")
    c = _Classifier(kinds, allow_instrument, strict)
    if not strict:
        events = []
        read = _home.load_episodes if keep is None else _home.iter_episodes
        for raw in read(path=path, all_kinds=True):
            event, _ = c.step(raw)
            if event is not None and keep is not None:
                event = keep(event)
            if event is not None:
                events.append(event)
        if include_sessions is not None:
            events = [e for e in events if e["session"] in {str(s) for s in include_sessions}]
        if exclude_sessions is not None:
            events = [e for e in events if e["session"] not in {str(s) for s in exclude_sessions}]
        return events, dict(c.refusals), c.max_session + 1
    from pathlib import Path

    if path is not None and Path(path).resolve() != Path(_home.knowledge_path()).resolve():
        raise ValueError("R2 strict read must bind the active canonical home lake")
    acc = {"classified": _home.EMPTY_CHAIN, "n_classified": 0, "eligible": _home.EMPTY_CHAIN}
    acc.update(n_eligible=0, refused=[], critical=[], digest=EMPTY_PREFIX_DIGEST, at_cursor=None)
    acc.update(auto=Counter(), n_other_tag=0, foreign=Counter())

    def sink(row, episode):
        if episode is None:
            acc["n_other_tag"] += row["reason"] == "foreign_tag"
            return
        event, crow = c.step(episode, row["ordinal"])
        if crow is None:  # no learner kind, schema or marker
            bucket = census_bucket(episode)
            if bucket.startswith("autobiographical"):
                acc["auto"][bucket] += 1
            else:
                # ponytail: one key per distinct shape; a lake of many shapes grows the receipt
                acc["foreign"][bucket] += 1
            return
        acc["classified"] = _home.chain_digest(acc["classified"], crow)
        acc["n_classified"] += 1
        if event is not None:
            if observe is not None:
                observe(event)
            acc["eligible"] = _home.chain_digest(acc["eligible"], event["event_id"])
            acc["n_eligible"] += 1
            if cursor is not None and acc["at_cursor"] is None:
                acc["digest"] = advance_prefix_digest(acc["digest"], event)
                if _order(event) == cursor:
                    acc["at_cursor"] = acc["digest"]
            return
        acc["refused"].append(crow)
        if crow["reason"] not in ("invalid", "heldout", "instrument"):
            acc["critical"].append(row["ordinal"])

    proof = _home.strict_episode_pass(sink)
    nxt = c.max_session + 1
    proof.update(
        {
            "eligible_chain": acc["eligible"],
            "eligible_count": acc["n_eligible"],
            "final_cursor": c.last,
            "next_session": nxt,
            "classified_chain": acc["classified"],
            "classified_count": acc["n_classified"],
            # rows_count == classified + autobiographical + foreign + other_tag + len(refused_rows)
            "autobiographical_count": sum(acc["auto"].values()),
            "autobiographical_by_shape": {
                "with_session": acc["auto"]["autobiographical+session"],
                "without_session": acc["auto"]["autobiographical"],
            },
            "foreign_count": sum(acc["foreign"].values()),
            "foreign_fields": dict(sorted(acc["foreign"].items())),
            "other_tag_count": acc["n_other_tag"],
            "refused_classified_rows": acc["refused"],
            "critical_event_ordinals": acc["critical"],
            "cursor": cursor,
            "cursor_prefix_digest": acc["at_cursor"],
            "complete": proof["complete"] and not acc["critical"],
        }
    )
    receipt = json.dumps(proof, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()
    events = StrictEvents(proof, kinds)
    if return_receipt:
        return events, dict(c.refusals), nxt, receipt
    if not proof["complete"]:
        raise ValueError("R2 critical eligible prefix refused")
    return events, dict(c.refusals), nxt


def read_learner_events(
    kinds,
    *,
    path=None,
    include_sessions=None,
    exclude_sessions=None,
    allow_instrument=False,
):
    """(events, refusals): the ELIGIBLE learner events of `kinds`, oldest first, and a tally of every
    refused one by reason (`REASONS`). One streaming pass in lake order. `path=None` is the brain's
    own home lake; `allow_instrument=True` admits provenance-`instrument` events and raises
    `ValueError` on the production home. Session filters apply after eligibility, before any caller
    selects (R2 2.1, Codex 26: the complete shared signature)."""
    events, refusals, _ = scan_learner_events(
        kinds,
        path=path,
        include_sessions=include_sessions,
        exclude_sessions=exclude_sessions,
        allow_instrument=allow_instrument,
    )
    return events, refusals


def _selfcheck():
    """Every refusal reason fires on a planted event, a clean event is returned once, and an
    autobiographical episode is never returned -- on a throwaway home."""
    with _home.throwaway_home():

        def ev(seq, **kw):
            e = {
                "kind": "turn",
                "event_id": f"1-{seq}",
                "stream": "chat",
                "session": "1",
                "seq": str(seq),
                "source": f"line {seq}",
                "target": "GREET",
                "provenance": "self",
                "encoder": "text_features n_in=52",
                "schema": SCHEMA,
                "valid": "1",
                "split": "train",
            }
            e.update(kw)
            return e

        _home.save_episode({"kind": "visit", "who": "x", "session": "1"})
        _home.save_episode(ev(1))
        bad = ev(2)
        del bad["target"]
        _home.save_episode(bad)
        _home.save_episode(ev(3, schema="r9"))
        _home.save_episode(ev(4, encoder="other"))
        _home.save_episode(ev(5, event_id="1-99"))
        _home.save_episode(ev(6, valid="0"))
        _home.save_episode(ev(7, split="heldout"))
        _home.save_episode(ev(8, provenance="instrument"))
        _home.save_episode(ev(1, source="byte-distinct repeat"))
        _home.save_episode(ev(9))
        _home.save_episode(ev(8, source="regressed"))  # 1-8 after 1-9: a seq regression
        events, refusals, nxt = scan_learner_events(("turn", "teach"))
    ids = [e["event_id"] for e in events]
    assert ids == ["1-1", "1-9"], ids
    assert set(refusals) == set(REASONS), refusals
    assert all(n == 1 for n in refusals.values()), refusals
    assert nxt == 2, nxt
    print(
        f"learner_events selfcheck: OK -- eligible {ids}, every one of {len(REASONS)} reasons fired once"
    )


if __name__ == "__main__":
    _selfcheck()
