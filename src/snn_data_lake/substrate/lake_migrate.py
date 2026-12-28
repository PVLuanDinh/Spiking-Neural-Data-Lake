"""Per-tag migration dispositions for the lake cutover (specs/022 T009, SYNTHESIS 3.5).

Every persisted record tag carries an explicit disposition BEFORE the new engine adopts
anything, so no record class is migrated by accident or stranded by silence. The engine
stores raw payload bytes (lake_segments wraps them in a CRC envelope and unwraps on read),
so for every legacy tag the honest disposition is **read-as-is**: migration is BYTE-IDENTITY,
and the round-trip red proves exactly that -- every record, bridge -> SegmentStore ->
seal -> read-back, per-tag digest equality at full backup scale.

An UNKNOWN tag in the source lake fails migration loudly (a tag with no disposition row is a
record class nobody decided about -- the analyze finding this module exists to close). New
record classes born in the new engine (snapshot/delta/goal/proposal, T010+) register HERE in
the same commit that introduces them, per the tasks.md standing clause.

Bare invocation (run_selfchecks): constructed multi-tag lake -> migrate -> per-tag digests
equal + the unknown-tag red fires + the per-kind learner-event dispositions hold (T103). `--verify-backup <src>` runs the full-scale identity proof
against a quiesced copy (never the running home).
"""

from __future__ import annotations

import hashlib
import struct
import sys
import tempfile
from pathlib import Path

from snn_data_lake.substrate.binlog import BinLog
from snn_data_lake.substrate.lake_bridge import iter_records
from snn_data_lake.substrate.lake_segments import SegmentStore

# Dispositions keyed by home.py's OWN tag constants (cited by SYMBOL -- the first draft of
# this table mapped growth/episodes to swapped bytes and put _T_STATE at 0x00; the unknown-tag
# red caught all three against the real lake BEFORE a byte migrated, which is the red's job).
# Census of the 2026-08-19 backup: 0x01=21,119  0x03=83,405  0x04=51,780  0x05=1  0x07=22.
# read-as-is: the engine stores raw bytes; migration is byte-identity per record.
TAG_DISPOSITIONS: dict[int, tuple[str, str]] = {
    0x01: ("read-as-is", "_T_FACT; byte-identity"),
    0x02: ("read-as-is", "_T_SPIKE (reserved AER exemplar; zero records measured); byte-identity"),
    0x03: (
        "read-as-is",
        "_T_GROWTH whole-substrate snapshots (the reconstructible delta CHAIN at T010 is a NEW class, never a rewrite of these)",
    ),
    0x04: ("read-as-is", "_T_EPISODE; byte-identity"),
    0x05: ("read-as-is", "_T_SELFBUILD; byte-identity"),
    0x06: ("read-as-is", "_T_CALIB (zero records in the backup; constant exists); byte-identity"),
    0x07: (
        "read-as-is",
        "_T_STATE name-keyed frames; byte-identity. The kernel_state.v1 frame (specs/022 T013) "
        "is ADDITIVE within this class: the layout version lives in the NAME, an old lake lacks "
        "the name and cold-starts, so no upcaster exists to write -- a future layout ships "
        "kernel_state.v2 with its own disposition (SYNTHESIS 3.5)",
    ),
    0x08: (
        "read-as-is",
        "_T_GROWTH_DELTA reconstructible growth chain (FULL/DELTA, specs/022 T010-ii); "
        "byte-identity -- the upcaster is IDENTITY because chain semantics live in the reader "
        "(home.load_growth verifies link hashes on replay), so migrating the bytes migrates the chain",
    ),
    0x09: (
        "read-as-is",
        "_T_SYNDELTA spike-derived synapse deltas (lake_engine.SynapseDelta, specs/022 T010a); "
        "byte-identity -- upcaster is IDENTITY, record semantics live in SynapseDelta.entries",
    ),
    0x0A: (
        "read-as-is",
        "_T_COALITION settled workspace coalitions (global_workspace.Coalition, specs/022 "
        "T031); byte-identity -- upcaster is IDENTITY, record semantics live in "
        "Coalition.from_bytes (JSON body; zero records predate this tag)",
    ),
    0x0B: (
        "read-as-is",
        "_T_GOAL goal event rows (learning_progress.GoalStore, specs/022 T046a); v1 "
        "READ-AS-IS -- JSON body rows folded on replay, zero records predate this tag; "
        "the round-trip red over live-written records runs in the store's own main()",
    ),
    0x0E: (
        "read-as-is",
        "_T_WEB looked-up facts (sensorimotor/web_records.py, JSON body); byte-identity, zero records "
        "predate this tag",
    ),
}
# DELETED 2026-09-09 (T068 LOSS): the 0x0C `_T_UNITBLOCK` and 0x0D `_T_BLOCKDELTA` dispositions
# went with the block tier and the paging layer that wrote it (specs/022
# evidence/s5-paging-null.md 3.4/3.5). An undispositioned tag REFUSES migration, which is the
# safe direction and costs nothing here: no lake holds a 0x0C or 0x0D record -- the live home
# has no `segments/` and no `lake_index.db`, measured before the deletion -- so nothing is
# refused that ever existed. A successor paging row re-registers its own tags here.
# Anything else is UNKNOWN and refuses -- a record class nobody decided about.
_OBSERVED_EXTRA: dict[int, str] = {}


class UnknownTag(RuntimeError):
    """A record class nobody decided about. Migration refuses rather than guessing."""


def _tag_of(payload: bytes) -> int:
    return payload[0] if payload else 0


def _disposition(tag: int) -> str:
    if tag in TAG_DISPOSITIONS:
        return TAG_DISPOSITIONS[tag][0]
    if tag in _OBSERVED_EXTRA:
        return "read-as-is"
    raise UnknownTag(
        f"tag {tag:#04x} has no disposition row -- decide it in TAG_DISPOSITIONS before migrating"
    )


def migrate(src_root: str | Path, dst_root: str | Path, *, seal_every: int = 50_000) -> dict:
    """Stream every source record into a SegmentStore at dst_root (identity migration),
    sealing every `seal_every` records. Returns per-tag counts + digests for both sides;
    raises UnknownTag on any undecided record class BEFORE writing it."""
    store = SegmentStore(dst_root)
    src_digests: dict[int, hashlib._Hash] = {}
    counts: dict[int, int] = {}
    batch: list[bytes] = []
    for payload in iter_records(src_root):
        tag = _tag_of(payload)
        _disposition(tag)  # refuses UNKNOWN before the byte is written
        h = src_digests.setdefault(tag, hashlib.sha256())
        h.update(struct.pack("<I", len(payload)))
        h.update(payload)
        counts[tag] = counts.get(tag, 0) + 1
        batch.append(payload)
        if len(batch) >= seal_every:
            store.append_many(batch)
            store.seal()
            batch.clear()
    if batch:
        store.append_many(batch)
        store.seal()

    dst_digests: dict[int, hashlib._Hash] = {}
    dst_counts: dict[int, int] = {}
    for payload in store.iter_payloads():
        tag = _tag_of(payload)
        h = dst_digests.setdefault(tag, hashlib.sha256())
        h.update(struct.pack("<I", len(payload)))
        h.update(payload)
        dst_counts[tag] = dst_counts.get(tag, 0) + 1

    report = {}
    for tag in sorted(set(counts) | set(dst_counts)):
        s = src_digests.get(tag).hexdigest() if tag in src_digests else "-"
        d = dst_digests.get(tag).hexdigest() if tag in dst_digests else "-"
        report[tag] = {
            "disposition": _disposition(tag),
            "src_n": counts.get(tag, 0),
            "dst_n": dst_counts.get(tag, 0),
            "equal": s == d and counts.get(tag) == dst_counts.get(tag),
        }
    return report


def _verdict(report: dict) -> bool:
    return all(r["equal"] for r in report.values()) and bool(report)


def kind_disposition_problems(
    kind_specs: dict | None = None,
    *,
    retention: dict | None = None,
    tag_dispositions: dict | None = None,
    upcasters: dict | None = None,
    learner_kinds: frozenset | set | None = None,
) -> list[str]:
    """Refuse a learner-event kind whose migration row is missing, empty or inconsistent (specs/022 T103).

    No second table: a kind's retention and migration class are the ones of its record TAG (every
    learner event is an `_T_EPISODE` row), read from lake_engine.RETENTION and TAG_DISPOSITIONS; the
    only declared facts are KIND_SPECS' `upcaster` and `disposition` fields, checked against the
    UPCASTERS registry the reader itself uses. Each problem is `"<kind>: <code>: <detail>"`; an empty
    list is a pass. The keyword parameters take planted substitutes (the tests); None is the real one.
    The text must START with `read-as-is:` (upcaster "none") or `upcast <name>:`; the upcaster must be
    for this very kind. Modelling limit: a kind names ONE upcaster, so a second legacy schema for the same
    kind could not be listed and would be reported as unlisted_legacy_schema until the field becomes a list.
    """
    from snn_data_lake.substrate import home
    from snn_data_lake.substrate import learner_events as le
    from snn_data_lake.substrate.lake_engine import RETENTION

    specs = le.KIND_SPECS if kind_specs is None else kind_specs
    ret = RETENTION if retention is None else retention
    tags = TAG_DISPOSITIONS if tag_dispositions is None else tag_dispositions
    ups = le.UPCASTERS if upcasters is None else upcasters
    known = home.LEARNER_EVENT_KINDS if learner_kinds is None else learner_kinds
    tag = home._T_EPISODE[0]
    problems: list[str] = []
    for kind, row in specs.items():
        if kind not in known:
            problems.append(
                f"{kind}: not_a_learner_event_kind: absent from home.LEARNER_EVENT_KINDS"
            )
        label = ret.get(tag, ("<no retention row>",))[0]
        if label != "IMMORTAL":
            problems.append(
                f"{kind}: retention_not_immortal: tag {tag:#04x} is {label}, the reader assumes IMMORTAL"
            )
        if tag not in tags:
            problems.append(
                f"{kind}: tag_has_no_disposition: tag {tag:#04x} not in TAG_DISPOSITIONS"
            )
        elif tags[tag][0] != "read-as-is":
            problems.append(f"{kind}: tag_not_read_as_is: tag {tag:#04x} is {tags[tag][0]}")
        text, up = row.get("disposition"), row.get("upcaster")
        if not isinstance(text, str) or not text.strip():
            problems.append(f"{kind}: no_disposition: missing or empty disposition text")
        if not isinstance(up, str) or not up.strip():
            problems.append(f"{kind}: no_upcaster_field: name an UPCASTERS entry or 'none'")
            continue
        if up != "none" and up not in ups:
            problems.append(f"{kind}: unknown_upcaster: {up!r} is not in UPCASTERS")
        if up in ups and ups[up][1] != kind:
            problems.append(
                f"{kind}: upcaster_for_other_kind: {up} upcasts {ups[up][1]} rows, not {kind}"
            )
        prefix = "read-as-is:" if up == "none" else f"upcast {up}:"
        if isinstance(text, str) and text.strip() and not text.startswith(prefix):
            problems.append(f"{kind}: disposition_text_disagrees: text must start with {prefix!r}")
    for name, (schema, kind, _fn) in ups.items():
        if kind not in specs:
            problems.append(
                f"{kind}: upcaster_for_unknown_kind: {name} is not for a KIND_SPECS kind"
            )
        elif specs[kind].get("upcaster") != name:
            problems.append(
                f"{kind}: unlisted_legacy_schema: the reader accepts {schema} via {name}, "
                f"the table says {specs[kind].get('upcaster')!r}"
            )
    return problems


def main(argv: list[str] | None = None) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if argv and argv[0] == "--verify-backup":
        src = Path(argv[1])
        with tempfile.TemporaryDirectory(prefix="lake_migrate_") as td:
            report = migrate(src, td)
        for tag, r in sorted(report.items()):
            print(
                f"  tag {tag:#04x} [{r['disposition']}] src={r['src_n']} dst={r['dst_n']} equal={r['equal']}"
            )
        ok = _verdict(report)
        print(
            f"lake_migrate --verify-backup: {'IDENTITY HOLDS per tag' if ok else 'MIGRATION DIVERGED'}"
        )
        return 0 if ok else 1

    # Bare self-check: constructed multi-tag lake -> identity + the unknown-tag red.
    with tempfile.TemporaryDirectory(prefix="lake_migrate_") as td:
        src = Path(td) / "src"
        src.mkdir()
        log = BinLog(str(src / "brain_lake.bin"), dedup=False)
        for tag in (0x01, 0x03, 0x04, 0x05):
            for i in range(20):
                log.append(bytes([tag]) + f"rec-{tag}-{i}".encode())
        del log
        report = migrate(src, Path(td) / "dst")
        if not _verdict(report) or sorted(report) != [0x01, 0x03, 0x04, 0x05]:
            print(f"lake_migrate self-check FAILED: identity did not hold ({report})")
            return 1
        # Per-kind dispositions (T103): the real seven pass; a planted undeclared kind is named.
        from snn_data_lake.substrate.learner_events import KIND_SPECS

        real = kind_disposition_problems()
        planted = kind_disposition_problems(
            {**KIND_SPECS, "planted_kind": {"slots": (), "encoders": frozenset()}},
            learner_kinds=set(KIND_SPECS) | {"planted_kind"},
        )
        if real or not any(p.startswith("planted_kind: no_disposition") for p in planted):
            print(
                f"lake_migrate self-check FAILED: kind dispositions (real={real}, planted={planted})"
            )
            return 1
        print(f"lake_migrate kind dispositions OK: {len(KIND_SPECS)} kinds, planted kind named")
        # THE RED: an undecided tag must refuse BEFORE anything is written.
        BinLog(str(src / "brain_lake.bin"), dedup=False).append(b"\x7fundecided-class")
        try:
            migrate(src, Path(td) / "dst2")
        except UnknownTag as e:
            print(f"lake_migrate self-check OK: 4-tag identity held; unknown-tag red fired ({e})")
            return 0
        print("lake_migrate self-check FAILED: an undecided tag migrated silently")
        return 1


if __name__ == "__main__":
    sys.exit(main())
