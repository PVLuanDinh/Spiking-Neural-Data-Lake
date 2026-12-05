"""specs/022 G3-T1 (P2, merge step 1 of 3): the Brain's grower, wrapping the percept engine.

Owner #3403 ordered ONE grower; at T1 this owns only the percept problem, and the taught problem
still grows through `GrowthLoop`. `GrowthLoop` and `NeurogenesisSelfImprove`
(neurogenesis_engine.py) retire at T6 (lanes/research-1016 DESIGN.md).
P5b: Python. Criterion 3 (coarse boundary) fails by structure: each call forwards one method
dispatch, far under ~10 us of work.

# distinct-from: neurogenesis_engine.py -- it WRAPS that engine (B1) and moves no refit code;
# the hits (drive, growth-gate callable, lifecycle) are the engine's own surface, which this
# class forwards to, not a second growth mechanism. Deletion of the duplicate surface is T6.

`Grower` owns a set of Problems; `PerceptProblem` is the adapter holding the existing
`NeurogenesisSelfImprove` engine (B1). Nothing moves: `_refit`, `NGSNN`, `candidate_lifecycle` and
`placement` stay where they are, so every percept-path value is byte-identical by construction.
Forwarding is DYNAMIC (the engine attribute is read at call time), so an instance patch such as
`engine.tick = lambda: None` (the growth_off control) still takes effect through the Grower.
The Grower holds no weights and no copy of `W` (one state record). `PerceptProblem` does
not yet implement the GrowthLoop Problem protocol (diagnose/admit/attempt): T5/T6 add it when the
loop folds. No torch import here. Run: `python -m snn_data_lake.growth.grower`.

ONE-GROWER T2 + T3 (record: specs/022-unified-brain-arc/evidence/one-grower-t2t3-admission-1205.md,
r3). Grown = entered the active network: `NGSNN.fit` computes candidates on a scratch instance, and
only the rows the engine ADOPTS are labelled (`place_labeled`), gated (`require_admissible`),
journaled write-ahead as birth rows and installed. This module holds the ONE writer of the engine's
live model (`admit_percept` at a refit, `restore_percept` at a restart; static rule:
gates/unit_label_gate.model_writer_findings). The ledger is the engine's `unit_ledger` (the Brain
binds a view over its owner GoalStore when it persists; None otherwise, and then nothing is
journaled and guard 2 runs against the in-memory record of this process's tickets).
"""

from __future__ import annotations

import hashlib
import json
from typing import TYPE_CHECKING

if TYPE_CHECKING:  # annotation only (no torch import at run time); the sleep-pruner census reads it
    from snn_data_lake.growth.neurogenesis_engine import NeurogenesisSelfImprove


#: the percept problem's id in the ledger and the resolver. PROVISIONAL (record r2 section 6): with one
#: standing id G3 2.6's K = 3 budgets per lifetime would stop percept growth for good; that is settled
#: with D-1 at T5. T2 + T3 write NO budget rows for it, only births and retirements.
PERCEPT_PROBLEM = "percept"
#: pre-ledger growth found at the first ledger-bound restart (record r3 section 7); never "born"
LEGACY_PROBLEM = "legacy-pre-ledger"
#: PROVISIONAL placement (record r2 section 6, lock 1): the G7 D6 fixture, marked in every birth row
PLACEMENT_SOURCE = "provisional: G7 D6 fixture"
PERCEPT_SITE = (0.5 / 14, 1.5 / 4)  # the ('sp', 'alar') cortex cell every fixture caller uses
PERCEPT_CENTRE_UM = (0.0, 0.0)
#: the dated expiry of the provisional placement and of the legacy migration path (D-716's renewed date)
PROVISIONAL_EXPIRES = "2026-12-31"


class AdmissionRefused(RuntimeError):
    """A guard of the percept admission refused (the reason names the guard)."""


def row_digest(w_in, threshold):
    """sha256 of one grown input row and its bias (NGSNN's W[j], b[j]); grown input rows are frozen
    after admission, so the digest identifies the row for guard 2. Floats are python floats of the
    float32 values (exact), serialised as JSON (round-trips)."""
    body = {"w_in": [float(x) for x in w_in], "threshold": float(threshold)}
    return hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest()


def model_digests(model):
    """[row_digest] per row of `model` (W, b), in row order."""
    if model is None or model.W is None:
        return []
    W, b = model.W.detach().cpu().tolist(), model.b.detach().cpu().tolist()
    return [row_digest(w, t) for w, t in zip(W, b)]


def check_active(ids, digests, journal):
    """GUARD 2: every active row is a journaled admitted row. `ids[i]` is row i's unit id, `digests[i]`
    its row digest, `journal` {unit_id: digest} over the live (unretired) births plus migrated legacy
    units. Matched as (id, digest) PAIRS by position, so rows reordered against the readout are caught;
    two ids may carry the same digest (an identical row drawn again is tolerated, and counted). Raises
    AdmissionRefused; returns the duplicate-row count."""
    if len(ids) != len(digests):
        raise AdmissionRefused(f"guard 2: {len(ids)} unit ids for {len(digests)} active rows")
    if len(set(ids)) != len(ids):
        raise AdmissionRefused("guard 2: a unit id appears on two active rows")
    if len(ids) != len(journal):
        raise AdmissionRefused(
            f"guard 2: {len(ids)} active rows but {len(journal)} live journaled units"
        )
    for i, (uid, dg) in enumerate(zip(ids, digests)):
        if uid not in journal:
            raise AdmissionRefused(f"guard 2: row {i} (unit {uid}) has no live birth row")
        if journal[uid] != dg:
            raise AdmissionRefused(f"guard 2: row {i} (unit {uid}) differs from its birth row")
    return len(digests) - len(set(digests))


def check_restored(ids, digests, journal):
    """GUARD 2 AT A RESTART. The growth blob is saved at sleep entry and on close, so it LAGS the
    ledger: units born (or retired) by refits after the last save are in the ledger and not in the
    blob. So the restart check is: every blob row pairs, by position, with a journaled unit of the same
    id and digest (births ever written, retired or not, plus migrated legacy units), ids unique.
    Journaled units absent from the blob are the lag window, COUNTED, never refused or repaired.
    Raises AdmissionRefused; returns the lag count. (Disclosed for the reviewers: this is the restart
    form of guard 2; the adoption form, check_active, stays exact.)"""
    if len(ids) != len(digests):
        raise AdmissionRefused(f"guard 2: {len(ids)} unit ids for {len(digests)} restored rows")
    if len(set(ids)) != len(ids):
        raise AdmissionRefused("guard 2: a unit id appears on two restored rows")
    for i, (uid, dg) in enumerate(zip(ids, digests)):
        if uid not in journal:
            raise AdmissionRefused(f"guard 2: restored row {i} (unit {uid}) has no birth row")
        if journal[uid] != dg:
            raise AdmissionRefused(
                f"guard 2: restored row {i} (unit {uid}) differs from its birth row"
            )
    return len(set(journal) - set(ids))


def _known(engine):
    ledger = engine.unit_ledger

    def known(uid):
        return uid in engine._journal or (ledger is not None and ledger.known_unit(uid))

    return known


def label_percept(engine, *, n_before, n_after_fit, survivors, inherited):
    """Labels and the AdmissionTicket for one refit's NEW survivors (the units the engine will adopt).

    `place_labeled` runs over all `n_after_fit - inherited` new rows with the engine's historic
    placement seed and roles=None, so (depth, layer, sign) is exactly the incumbent `place` draw; the
    survivors' records then take fresh unit ids in row order. Region "cortex", site and density are the
    PROVISIONAL fixture (record r2 section 6). Returns (labels, ticket, batch_id)."""
    from snn_data_lake.gates.unit_label_gate import require_admissible
    from snn_data_lake.growth.placement import DENSITY_FIXTURE_PER_MM2, place_labeled

    ledger = engine.unit_ledger
    batch_id = ledger.next_batch_id() if ledger is not None else engine._next_batch
    n_new = n_after_fit - inherited
    drawn = place_labeled(
        n_new,
        unit_ids=list(range(n_new)),  # placeholders: only the survivors take real ids below
        region="cortex",
        site=PERCEPT_SITE,
        problem_id=PERCEPT_PROBLEM,
        batch_id=batch_id,
        seed=(engine.seed * 1_000_003) + n_before,
        centre_um=PERCEPT_CENTRE_UM,
        density_per_mm2=DENSITY_FIXTURE_PER_MM2,
    )
    first = engine._next_unit_id()
    new_rows = [i for i in survivors if i >= inherited]
    labels = [dict(drawn[i - inherited], unit_id=first + j) for j, i in enumerate(new_rows)]
    ticket = require_admissible(
        labels, resolve_problem=lambda pid: pid == PERCEPT_PROBLEM, known_unit=_known(engine)
    )
    return labels, ticket, batch_id


def admit_percept(engine, model, labels, ticket, *, batch_id, survivors, inherited, placed):
    """THE percept admission (one-grower T3): the only code that installs a refit's model.

    `survivors` are the fit's row indices the prune kept (ascending), `inherited` how many leading
    rows the fit inherited (NGSNN.n_seeded), `placed` the engine's placement before the refit. The
    ticket is spent first; then guard 1 (a scratch, pruned fit), the write-ahead journal (birth rows
    for the new survivors, retire rows for the inherited units the prune dropped), guard 2 against the
    journal, and only then the install. Returns the admission report."""
    ticket.consume(labels)
    if model is engine._model:
        raise AdmissionRefused("guard 1: the fit was handed the live model instance")
    if not getattr(model, "pruned", False):
        raise AdmissionRefused("guard 1: adoption before the earn-your-place prune")
    if not isinstance(getattr(model, "candidates_drawn", None), int):
        raise AdmissionRefused("guard 4: the fit did not count the candidates it drew")
    survivors = list(survivors)
    if survivors != sorted(survivors) or len(survivors) != int(model.W.shape[0]):
        raise AdmissionRefused("guard 1: the survivor mask does not describe the adopted rows")
    from snn_data_lake.growth.grown_code import GrownUnit

    old_ids = list(engine._unit_ids)
    digests = model_digests(model)
    new_iter = iter(labels)
    ids, placement, units, extra = [], [], [], {}
    for row, i in enumerate(survivors):
        if i < inherited:
            ids.append(old_ids[i])
            placement.append(placed[i])
            continue
        lab = next(new_iter)
        uid = lab["unit_id"]
        ids.append(uid)
        placement.append((lab["position"][4], lab["layer"], lab["sign"]))
        w = model.W[row].detach().cpu().tolist()
        units.append(GrownUnit(uid, tuple(w), float(model.b[row]), int(engine._T), lab["sign"], ()))
        extra[uid] = {
            "row_digest": digests[row],
            "placement_source": PLACEMENT_SOURCE,
            "placement_inputs": {
                "site": list(PERCEPT_SITE),
                "centre_um": list(PERCEPT_CENTRE_UM),
                "density_per_mm2": "DENSITY_FIXTURE_PER_MM2",
            },
        }
    kept = set(survivors)
    retired = [old_ids[i] for i in range(min(inherited, len(old_ids))) if i not in kept]
    retired += old_ids[inherited:]  # a cold start (width change) replaced every inherited unit
    ledger = engine.unit_ledger
    if ledger is not None and units:  # WRITE-AHEAD (guard 3): durable before the install
        ledger.record_units(
            units,
            labels,
            PERCEPT_PROBLEM,
            batch_id,
            encoder=f"multimodal percept n={int(model.d_in)}",
            extra=extra,
        )
    if ledger is not None:
        for uid in retired:
            ledger.record_event(
                {
                    "kind": "unit_retire",
                    "unit_id": int(uid),
                    "problem_id": PERCEPT_PROBLEM,
                    "tick": int(engine.ticks),
                }
            )
    journal = {k: v for k, v in engine._journal.items() if k not in set(retired)}
    journal.update({u.unit_id: extra[u.unit_id]["row_digest"] for u in units})
    duplicates = check_active(ids, digests, journal)
    labels_now = {k: v for k, v in engine._unit_labels.items() if k not in set(retired)}
    labels_now.update({lab["unit_id"]: dict(lab) for lab in labels})
    engine._unit_labels = labels_now
    engine._journal = journal
    engine._next_batch = batch_id + 1
    engine._model = model
    engine._unit_ids = ids
    engine._placement = placement
    report = {
        "admitted": len(units),
        "retired": len(retired),
        "duplicate_rows": duplicates,
        "candidates_drawn": int(model.candidates_drawn),
        "legacy_units": sum(1 for u in ids if u in engine._legacy_ids),
    }
    engine.last_admission = report
    return report


def fold_percept_journal(ledger):
    """The ledger's percept units after a restart: ({unit_id: digest} over every birth and migrated
    legacy unit, {unit_id: birth row}, legacy ids, retired ids). Legacy units count only when a valid
    legacy_migration marker covers them. Raises AdmissionRefused on a legacy batch
    whose rows and marker disagree, or a legacy row after a gated birth."""
    rows = ledger.rows()
    births = {r["unit_id"]: r for r in ledger.units() if r.get("problem_id") == PERCEPT_PROBLEM}
    events = ledger.events()
    first_birth = next(
        (
            i
            for i, r in enumerate(rows)
            if r.get("kind") == "unit" and r.get("problem_id") == PERCEPT_PROBLEM
        ),
        None,
    )
    if first_birth is not None and any(
        r.get("kind") in ("legacy_unit", "legacy_migration") for r in rows[first_birth:]
    ):
        raise AdmissionRefused("legacy: a legacy row after a gated percept birth")
    retired = {
        e["unit_id"]
        for e in events
        if e.get("kind") == "unit_retire" and e.get("problem_id") == PERCEPT_PROBLEM
    }
    legacy = [e for e in events if e.get("kind") == "legacy_unit"]
    markers = [e for e in events if e.get("kind") == "legacy_migration"]
    if legacy or markers:
        if len(markers) != 1:
            raise AdmissionRefused(f"legacy: {len(markers)} migration markers (one required)")
        m = markers[0]
        if m.get("n_units") != len(legacy) or [e["row_digest"] for e in legacy] != list(
            m["row_digests"]
        ):
            raise AdmissionRefused(
                "legacy: the migrated rows differ from the marker's count or digests"
            )
    journal = {u: r["row_digest"] for u, r in births.items()}
    legacy_ids = set()
    for e in legacy:
        journal[e["unit_id"]] = e["row_digest"]
        legacy_ids.add(e["unit_id"])
    return journal, births, legacy_ids, retired


def _code_commit():
    """The package's git HEAD, or "unknown" (a wheel has no .git); recorded on legacy rows."""
    import subprocess
    from pathlib import Path

    try:
        out = subprocess.run(
            ["git", "rev-parse", "HEAD"],
            cwd=Path(__file__).resolve().parent,
            capture_output=True,
            text=True,
            timeout=5,
        )
        return out.stdout.strip() or "unknown"
    except Exception:
        return "unknown"


def migrate_legacy_percept(engine, digests, w_rows, b_rows, *, blob_sha256, blob_position):
    """THE one-time legacy admission of pre-ledger percept growth (record r3 section 7). Called ONLY
    by `restore_percept` (static rule), and only when the Brain was built with
    migrate_legacy_growth=True.

    HARD STOP: this writes permanent rows into the lake once and cannot be taken back. It is built
    and tested on COPIES only. The first restart on the operator's live lake needs the owner's
    go-ahead and a backup of brain_lake.bin first; nothing in this build passes the flag.

    Writes one "legacy_unit" row per blob row (origin "legacy", ticket null, problem
    LEGACY_PROBLEM, placement absent, the blob's sha256 and lake position, the code commit and UTC
    time), then one "legacy_migration" marker with the count and the digest list. Refuses when the
    ledger already holds a percept birth or a marker. Returns the legacy unit ids."""
    import datetime

    ledger = engine.unit_ledger
    if any(r.get("problem_id") == PERCEPT_PROBLEM for r in ledger.units()):
        raise AdmissionRefused("legacy: the ledger already holds gated percept births")
    if any(e.get("kind") in ("legacy_migration", "legacy_unit") for e in ledger.events()):
        raise AdmissionRefused("legacy: a migration already ran on this lake")
    first = max((r["unit_id"] for r in ledger.units()), default=-1) + 1
    ids = list(range(first, first + len(digests)))
    commit, when = _code_commit(), datetime.datetime.now(datetime.UTC).isoformat()
    common = {
        "problem_id": LEGACY_PROBLEM,
        "origin": "legacy",
        "ticket": None,
        "placement": None,
        "growth_record_sha256": blob_sha256,
        "growth_record_position": blob_position,
        "code_commit": commit,
        "migrated_at": when,
    }
    rows = [
        {
            "kind": "legacy_unit",
            "unit_id": uid,
            "row_digest": dg,
            "w_in": [float(x) for x in w],
            "threshold": float(t),
            "window": int(engine._T),
            **common,
        }
        for uid, dg, w, t in zip(ids, digests, w_rows, b_rows)
    ]
    for row in rows:  # all serialise before any is written (immortal rows)
        json.dumps(row, allow_nan=False)
    for row in rows:
        ledger.record_event(row)
    ledger.record_event(
        {
            "kind": "legacy_migration",
            "n_units": len(rows),
            "row_digests": list(digests),
            "expires": PROVISIONAL_EXPIRES,
            **{k: common[k] for k in ("growth_record_sha256", "growth_record_position")},
            "code_commit": commit,
            "migrated_at": when,
        }
    )
    return ids


def restore_percept(engine, model, blob_ids, placed, *, blob_sha256, blob_position, migrate):
    """THE restart install (one-grower T2): the only other writer of the engine's live model.

    No ledger (a non-persisting brain, or a bare engine): the blob's ids (or 0..n-1 for a pre-ledger
    blob) are taken as written; there are no tickets in a fresh process to check against (disclosed).
    Ledger bound: fold the journal, then guard 2 on the blob's (id, digest) pairs. A pre-ledger blob
    (no unit ids) is migrated only under `migrate` on a ledger with no percept birth and no marker;
    otherwise it is refused. A refusal FAILS SAFE: nothing is installed, growth stays closed for this
    process (engine.growth_refused names why), no repair row is written. Returns True if installed."""
    digests = model_digests(model)
    ledger = engine.unit_ledger
    legacy_ids = set()
    if ledger is None:
        ids = list(blob_ids) if blob_ids is not None else list(range(len(digests)))
        journal = dict(zip(ids, digests))
    else:
        try:
            journal, births, legacy_ids, _retired = fold_percept_journal(ledger)
            if blob_ids is None:
                if not migrate:
                    raise AdmissionRefused(
                        "pre-ledger growth found: migration needs the owner's go "
                        "(migrate_legacy_growth=True, after a lake backup)"
                    )
                w_rows = model.W.detach().cpu().tolist()
                b_rows = model.b.detach().cpu().tolist()
                ids = migrate_legacy_percept(
                    engine,
                    digests,
                    w_rows,
                    b_rows,
                    blob_sha256=blob_sha256,
                    blob_position=blob_position,
                )
                journal, births, legacy_ids, _retired = fold_percept_journal(ledger)
            else:
                ids = list(blob_ids)
            lag = check_restored(ids, digests, journal)
        except AdmissionRefused as exc:
            engine.growth_refused = str(exc)
            engine.growth_restore_faults += 1
            return False
        engine.last_restore = {"rows": len(ids), "lag_units": lag, "legacy_units": len(legacy_ids)}
        journal = {u: journal[u] for u in ids}  # the live set is what the blob holds
        placed = [
            (births[u]["position"][4], births[u]["layer"], births[u]["sign"])
            if u in births
            else (placed[i] if placed is not None and i < len(placed) else None)
            for i, u in enumerate(ids)
        ]
    engine._journal = journal
    engine._legacy_ids = legacy_ids
    if ledger is not None:  # born units' labels from their birth rows (G7 LABEL_FIELDS + origin)
        from snn_data_lake.gates.unit_label_gate import LABEL_FIELDS

        engine._unit_labels = {
            u: {**{k: births[u][k] for k in LABEL_FIELDS}, "origin": births[u]["origin"]}
            for u in ids
            if u in births
        }
    engine._model = model
    engine._unit_ids = ids
    engine._placement = placed
    if ledger is not None:
        engine._next_batch = ledger.next_batch_id()
    return True


class PerceptProblem:
    """Adapter over the percept neurogenesis engine; the B1 refit stays unmoved in the engine."""

    def __init__(self, engine: NeurogenesisSelfImprove):
        self.engine = engine


class Grower:
    """Owner of percept growth."""

    def __init__(self, percept: PerceptProblem):
        self.percept = percept
        self.problems = {"percept": percept}

    def observe(self, features, category):
        return self.percept.engine.observe(features, category)

    def tick(self):
        return self.percept.engine.tick()


def main():
    calls = []

    class _Engine:
        def observe(self, f, c):
            calls.append(("observe", f, c))

        def tick(self):
            calls.append(("tick",))

    eng = _Engine()
    g = Grower(PerceptProblem(eng))
    g.observe([1.0], 2)
    g.tick()
    eng.tick = lambda: calls.append(("patched",))  # dynamic dispatch: the patch must win
    g.tick()
    assert calls == [("observe", [1.0], 2), ("tick",), ("patched",)], calls
    assert g.problems == {"percept": g.percept}
    print("grower: self-check OK")


if __name__ == "__main__":
    main()
