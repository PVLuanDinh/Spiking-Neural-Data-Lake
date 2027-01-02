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

import dataclasses
import hashlib
import json
import os
from types import SimpleNamespace
from typing import TYPE_CHECKING

from snn_data_lake.growth.growth_loop import LedgerError  # no torch behind it

if TYPE_CHECKING:  # annotation only (no torch import at run time); the sleep-pruner census reads it
    from snn_data_lake.growth.neurogenesis_engine import NeurogenesisSelfImprove


#: the percept problem's id in the ledger and the resolver. PROVISIONAL (record r2 section 6): with one
#: standing id G3 2.6's K = 3 budgets per lifetime would stop percept growth for good; that is settled
#: with D-1 at T5. T2 + T3 write NO budget rows for it, only births and retirements.
PERCEPT_PROBLEM = "percept"
#: pre-ledger growth found at the first ledger-bound restart (record r3 section 7); never "born"
LEGACY_PROBLEM = "legacy-pre-ledger"
#: PROVISIONAL placement (record r2 section 6, lock 1), marked in every birth row. Since 2026-12-05 the density
#: is ADOPTED (placement.DENSITY_ASSUMED_PER_MM2, assumed, not measured); what stays provisional is the site and
#: centre (the G7 D6 fixture cell) and the no-reader lock on positions.
#: 2027-01 (A+B): the site and centre are a convention without meaning, one cell for all; they wait for no source any
#: more. The text stays, so that no birth row moves (g4-partb/PERCEPT-PLACEMENT-DATE-1231.md, ending 1).
PLACEMENT_SOURCE = "provisional: G7 D6 fixture site; density assumed, not measured"
PERCEPT_SITE = (0.5 / 14, 1.5 / 4)  # the ('sp', 'alar') cortex cell every fixture caller uses
PERCEPT_CENTRE_UM = (0.0, 0.0)
#: the dated expiry of the legacy migration path, written into its marker row (D-716's renewed date)
PROVISIONAL_EXPIRES = "2027-03-31"  # was 2026-12-31, then 2027-01-31; last move (A+B 2026-12-31)


class AdmissionRefused(RuntimeError):
    """A guard of the percept admission refused (the reason names the guard)."""


class TaughtRefused(AdmissionRefused, LedgerError):
    """Taught guard 2 refused a batch or a pose. Also a LedgerError, so a caller of the loop that
    catches the loop's own refusals sees this one too."""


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
    from snn_data_lake.growth.placement import DENSITY_ASSUMED_PER_MM2, place_labeled

    batch_id = engine._batch_cursor()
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
        density_per_mm2=DENSITY_ASSUMED_PER_MM2,
    )
    first = engine._next_unit_id()
    new_rows = [i for i in survivors if i >= inherited]
    labels = [dict(drawn[i - inherited], unit_id=first + j) for j, i in enumerate(new_rows)]
    ticket = require_admissible(
        labels, resolve_problem=lambda pid: pid == PERCEPT_PROBLEM, known_unit=_known(engine)
    )
    return labels, ticket, batch_id


def _control_sealed(engine):
    """AMENDMENT-CI0v3-CI1v6-1210 A1: the engine was BUILT with a CI1 control arm's ControlNoPrune
    and holds the seal that token issued to it at construction (R-P8c: a flag set later is refused)."""
    import sys

    token = getattr(engine, "_prune_token", None)
    arms = sys.modules.get(
        "snn_data_lake.instruments.ci1_arms"
    )  # loaded: a real token exists only then
    return (
        token is not None
        and arms is not None
        and type(token)
        is arms.ControlNoPrune  # the real class, never a look-alike with the same fields
        and not getattr(engine, "_prune", True)
        and not getattr(engine, "_scoped_refit", False)
        and token.issued(getattr(engine, "_prune_seal", None))
    )


def admit_percept(engine, model, labels, ticket, *, batch_id, survivors, inherited, placed):
    """THE percept admission (one-grower T3): the only code that installs a refit's model.

    `survivors` are the fit's row indices the prune kept (ascending), `inherited` how many leading
    rows the fit inherited (NGSNN.n_seeded), `placed` the engine's placement before the refit. The
    ticket is spent first; then guard 1 (a scratch, pruned fit), the write-ahead journal (birth rows
    for the new survivors, retire rows for the inherited units the prune dropped), guard 2 against the
    journal, and only then the install. Returns the admission report.

    GUARD 1 MEANS "THE UNIT SET IS FINAL" (A+B ruled 2026-12-10, compose of G3 onto main): a fit
    passes when it was pruned (mode "pruned"), or when the engine declares CI0's scoped_refit, which
    is constructed with prune=False (mode "scoped_no_prune"), or when the engine was BUILT with an
    unscoped CI1 control arm's ci1_arms.ControlNoPrune and holds its seal (mode "control_no_prune",
    AMENDMENT-CI0v3-CI1v6-1210 A1; final in the same way). Under scopes units only ACCUMULATE
    (CI0's frozen design): a no-prune-admitted unit is FINAL, so no later prune may drop it -- not a
    pruned refit here (its retirements are refused) and not the T5 commit (`commit_percept`). Each
    birth row records the mode in `prune`; a no-prune birth carries no `birth_sleep`, so it is never
    a T5 candidate (and a build that predates the field reads it as committed: never pruned)."""
    ticket.consume(labels)
    if model is engine._model:
        raise AdmissionRefused("guard 1: the fit was handed the live model instance")
    if getattr(model, "pruned", False):
        mode = "pruned"
    elif getattr(engine, "_scoped_refit", False) and not getattr(engine, "_prune", True):
        mode = "scoped_no_prune"
    elif _control_sealed(engine):
        mode = "control_no_prune"
    else:
        raise AdmissionRefused("guard 1: adoption before the earn-your-place prune")
    if not isinstance(getattr(model, "candidates_drawn", None), int):
        raise AdmissionRefused("guard 4: the fit did not count the candidates it drew")
    survivors = list(survivors)
    if survivors != sorted(survivors) or len(survivors) != int(model.W.shape[0]):
        raise AdmissionRefused("guard 1: the survivor mask does not describe the adopted rows")
    from snn_data_lake.growth.grown_code import GrownUnit
    from snn_data_lake.growth.placement import DENSITY_ASSUMED_PER_MM2, DENSITY_ASSUMED_SOURCE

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
            "prune": mode,
            "placement_source": PLACEMENT_SOURCE,
            "placement_inputs": {
                "site": list(PERCEPT_SITE),
                "centre_um": list(PERCEPT_CENTRE_UM),
                "density_per_mm2": float(DENSITY_ASSUMED_PER_MM2),
                "density_source": DENSITY_ASSUMED_SOURCE,
            },
        }
        if mode == "pruned":  # T5 (O-C): the sleep that drew it may not judge it
            extra[uid]["birth_sleep"] = int(engine._sleep_n)
            # restart state (grower-restart-state-DESIGN-1211.md sec 8.3): the GLOBAL pair count at
            # birth, so a restart restores the candidate's post-birth slice exactly
            extra[uid]["birth_mark"] = int(engine._appended)
    kept = set(survivors)
    retired = [old_ids[i] for i in range(min(inherited, len(old_ids))) if i not in kept]
    retired += old_ids[inherited:]  # a cold start (width change) replaced every inherited unit
    final = set(getattr(engine, "_final_units", ()))
    if final & set(retired):
        raise AdmissionRefused(
            f"guard 1: a prune after a no-prune admission would retire final units "
            f"{sorted(final & set(retired))}"
        )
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
    if units:  # ids are never reused, retired ones included
        engine._next_uid = max(engine._next_uid, max(u.unit_id for u in units) + 1)
    engine._model = model
    engine._unit_ids = ids
    engine._placement = placement
    engine._pending = {k: v for k, v in engine._pending.items() if k not in set(retired)}
    if mode == "pruned":  # T5: every admitted unit is a CANDIDATE until a later sleep commits it
        # R3 (2026-12-16): T5_COMMIT_LIVE off = the pre-T5 path, no unit is a candidate
        for u in units if engine._t5_live else ():
            engine._pending[u.unit_id] = {
                "sleep": int(engine._sleep_n),
                "mark": int(engine._appended),
            }
    else:  # a no-prune admission is final at once (guard 1)
        engine._final_units = final | {u.unit_id for u in units}
    report = {
        "admitted": len(units),
        "retired": len(retired),
        "duplicate_rows": duplicates,
        "candidates_drawn": int(model.candidates_drawn),
        "legacy_units": sum(1 for u in ids if u in engine._legacy_ids),
    }
    engine.last_admission = report
    return report


#: the smallest post-birth slice a commit verdict may be read on (record one-grower-d1-standing-renewal
#: section 4 item 6): heldout_prune holds out max(8, 0.2 N) rows and needs at least 2 training rows, so
#: 10 is the smallest N it can judge at all. Derived from that code and fixed before data, not tuned.
MIN_VERDICT_SLICE = 10


def _sleep_id(n):
    return f"percept-sleep-{int(n)}"


def _state_digest(ids, digests):
    import hashlib

    body = json.dumps(sorted(zip(ids, digests, strict=True)), separators=(",", ":"))
    return hashlib.sha256(body.encode()).hexdigest()


def estop_queued(acts):
    """grower-refit-estop-yield-DESIGN-1211.md r1: True when the cockpit's arm queue holds an EMERGENCY_STOP.
    A read-only peek under the queue's own mutex: nothing is taken, moved or reordered. The daemon's owner wires
    it as `engine.abort_check` (the wiring line is theirs)."""
    q = acts._q
    with q.mutex:
        return any(cmd == "EMERGENCY_STOP" for _, cmd in q.queue)


def commit_percept(engine):
    """THE percept commit (one-grower T5, owner ruling O-C; record d1 section 4): at a sleep later than
    their birth, judge the pending candidates on the transitions buffered after the latest of their
    births, BEFORE that sleep's refit. A candidate is pruned when removing it leaves held-out RMSE on
    that slice no worse (the one unearned rule, `heldout_prune` restricted to the candidates); every
    other unit is never droppable here. Fewer than MIN_VERDICT_SLICE post-birth rows, or the prune's own
    "too few rows", is NO verdict: the candidates stay PENDING. G6's A12 order, ledger-bound: the
    prepared mask row, one `sleep_save` row per candidate, the retirements (the apply), the commit row;
    then the install, through this function (the third writer of the live model). Returns the report,
    or None when nothing was judged."""
    m = engine._model
    now = int(engine._sleep_n)
    due = [u for u, p in engine._pending.items() if p["sleep"] < now and u in engine._unit_ids]
    final = set(getattr(engine, "_final_units", ())) & set(due)
    if final:  # guard 1 (A+B 2026-12-10): a no-prune-admitted unit is final, never a candidate
        raise AdmissionRefused(
            f"guard 1: a prune after a no-prune admission: units {sorted(final)}"
        )
    if m is None or m.W is None or not due:
        return None
    import torch

    from snn_data_lake.growth import candidate_lifecycle as lc

    # EACH BIRTH-SLEEP GROUP on the rows after ITS OWN birth (reviewer B 2 on T5): one slice after the
    # latest birth would reset at every sleep that births, and older candidates would never be judged
    groups = {}
    for u in due:
        groups.setdefault(engine._pending[u]["sleep"], []).append(u)
    # the REFIT's width (the decoupled batch instrument), never the live beta's: the online readout
    # widens that one on a new category, and R4 is an identity (landing red, cloud trace 2026-12-12)
    bb = engine._batch_beta
    n_out = int((m.beta if bb is None else bb).shape[1])
    pruned, kept, slices = [], [], {}
    for birth in sorted(groups):
        members = groups[birth]
        mark = max(engine._pending[u]["mark"] for u in members)
        n_post = min(int(engine._appended) - mark, len(engine._buf_x))
        slices[birth] = n_post
        if n_post < MIN_VERDICT_SLICE:
            continue  # too few post-birth rows: no verdict, still PENDING
        y = engine._buf_y[-n_post:]
        if max(y) >= n_out:  # a category the model has never been solved for cannot judge it
            continue
        x = torch.tensor(engine._buf_x[-n_post:], dtype=torch.float32, device=m.device)
        Y = torch.zeros(n_post, n_out, device=m.device)
        Y[torch.arange(n_post, device=m.device), torch.tensor(y, device=m.device)] = 1.0
        S = m._rates(x, m.W, m.b)
        cols = [i for i, u in enumerate(engine._unit_ids) if u in set(members)]
        res = lc.heldout_prune(
            S, Y, list(y), m._solve_beta, 0.0, eligible=cols, signs=getattr(m, "signs", None)
        )
        if res.tr_idx is None:  # "too few rows to judge honestly": no verdict, never "kept"
            continue
        keep_cols = set(range(len(engine._unit_ids)) if res.keep is None else res.keep)
        pruned += [engine._unit_ids[i] for i in cols if i not in keep_cols]
        kept += [engine._unit_ids[i] for i in cols if i in keep_cols]
    if not pruned and not kept:
        engine.last_commit = {"sleep": now, "judged": 0, "pending": len(due), "slices": slices}
        return None
    due = pruned + kept  # the judged candidates; the rest stay PENDING
    # CROSS-PROBLEM RETENTION (design, Retention; P4d): the commit may not cost a SOLVED problem more
    # than its F_bound (growth_loop.retention_ok, learning OFF). `engine.retention_probe(kept)` is the
    # caller's check over every solved problem; a breach prunes ALL of this sleep's candidates. None =
    # the grower holds no other solved problem yet (vacuous until T6 folds the taught problems in).
    retention = engine.retention_probe is None or bool(engine.retention_probe(list(kept)))
    if not retention:
        pruned, kept = pruned + kept, []
    # design r1.1 decision 2 (owner 2026-12-11). Skipped when the retention probe failed: that prune
    # is the probe's own authority over every solved problem (reviewer A on PR 67)
    if getattr(engine, "full_history", False) and pruned and retention:
        held = {engine._unit_ids[j] for j in engine._answer_protect(m, len(engine._unit_ids))}
        rescued = [u for u in pruned if u in held]  # an archived answer needs it: committed
        # 2026-12-15 (A+B answer ladder): `held` judges each unit alone; the rows dropped TOGETHER are
        # checked jointly under the beta the commit installs (the kept rows of m.beta). A flip rescues
        # every judged candidate: the commit then changes no archived answer
        if engine._commit_flips(m, [u for u in pruned if u not in set(rescued)]):
            rescued = list(pruned)
        # G3 LOW on PR 67: the probe judged `kept` before the rescue, so the final set is probed again;
        # a breach refuses the whole rescue (the probe's authority stands) and is recorded
        if rescued and engine.retention_probe is not None:
            if not bool(engine.retention_probe(list(kept + rescued))):
                engine.rescue_refused += 1
                rescued = []
        kept = kept + rescued
        pruned = [u for u in pruned if u not in set(rescued)]
    m.yield_check = None  # grower-refit-estop-yield r1: no yield from here on (the commit's writes)
    sid = _sleep_id(now)
    keep_rows = [i for i in range(len(engine._unit_ids)) if engine._unit_ids[i] not in set(pruned)]
    ids = [engine._unit_ids[i] for i in keep_rows]
    # WRITE-AHEAD (reviewer A C1 on T5): the kept tensors are built aside; the live model is touched
    # only after every row below is durable, so a failed write leaves model, ids and journal as they were
    W2, b2, beta2 = m.W[keep_rows], m.b[keep_rows], m.beta[keep_rows]
    digests = [
        row_digest(w, t) for w, t in zip(W2.detach().cpu().tolist(), b2.detach().cpu().tolist())
    ]
    journal = {k: v for k, v in engine._journal.items() if k not in set(pruned)}
    check_active(ids, digests, journal)
    ledger = engine.unit_ledger
    if ledger is not None:
        from snn_data_lake.instruments.sleep_mask_apply import prepare, write_commit, write_prepared

        prepared = write_prepared(ledger, prepare(sid, engine.ticks, kept=kept, pruned=pruned))
        for u in due:
            ledger.record_sleep_save(
                {
                    "problem_id": PERCEPT_PROBLEM,
                    "unit_id": int(u),
                    "sleep_id": sid,
                    "sleep_n": now,
                    "mask_digest": prepared["mask_digest"],
                    "verdict": "pruned" if u in set(pruned) else "kept",
                }
            )
        for u in pruned:
            ledger.record_event(
                {
                    "kind": "unit_retire",
                    "unit_id": int(u),
                    "problem_id": PERCEPT_PROBLEM,
                    "tick": int(engine.ticks),
                }
            )
        write_commit(ledger, prepared, _state_digest(ids, digests))
    m.W, m.b, m.beta = W2, b2, beta2
    if getattr(m, "signs", None) is not None:  # T4: the signs follow the kept rows
        m.signs = [m.signs[i] for i in keep_rows]
    if engine._batch_beta is not None and int(engine._batch_beta.shape[0]) == len(keep_rows) + len(
        pruned
    ):
        engine._batch_beta = engine._batch_beta[keep_rows]
    engine._journal = journal
    engine._unit_labels = {k: v for k, v in engine._unit_labels.items() if k not in set(pruned)}
    engine._placement = [engine._placement[i] for i in keep_rows]
    engine._unit_ids = ids
    engine._model = m
    engine._n_units = len(ids)
    for u in due:
        engine._pending.pop(u, None)
    report = {
        "sleep": now,
        "judged": len(due),
        "kept": len(kept),
        "pruned": len(pruned),
        "slices": slices,
        "retention_ok": retention,
    }
    engine.last_commit = report
    return report


def is_percept_ledger_row(row):
    """True for a row of the percept grower's ledger (a percept birth or retirement, or a legacy row):
    the legacy migration's lake-order check reads where the first such row sits."""
    kind = row.get("kind")
    if kind in ("legacy_unit", "legacy_migration"):
        return True
    return kind in ("unit", "unit_retire") and row.get("problem_id") == PERCEPT_PROBLEM


def _legacy_state(rows):
    """(marker or None, [legacy rows in lake order]); refuses two markers, rows without a marker,
    rows that are not a prefix of the marker's (id, digest) list, and any legacy row after a gated
    percept birth (lake order)."""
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
    markers = [r for r in rows if r.get("kind") == "legacy_migration"]
    legacy = [r for r in rows if r.get("kind") == "legacy_unit"]
    if len(markers) > 1:
        raise AdmissionRefused(f"legacy: {len(markers)} migration markers (one required)")
    if not markers:
        if legacy:
            raise AdmissionRefused("legacy: legacy rows with no migration marker")
        return None, []
    m = markers[0]
    plan = list(zip(m["unit_ids"], m["row_digests"], strict=True))
    got = [(r["unit_id"], r["row_digest"]) for r in legacy]
    if m.get("n_units") != len(plan) or got != plan[: len(got)]:
        raise AdmissionRefused(
            "legacy: the migrated rows differ from the marker's count or digests"
        )
    return m, legacy


def fold_percept_journal(ledger, upto=None):
    """The ledger's percept state over `rows[:upto]` (all rows when None): ({unit_id: digest} of the
    units ACTIVE at that point -- births and completed legacy units minus retirements), {unit_id: birth
    row}, legacy ids, and the legacy marker (None without one). Refuses an incomplete legacy
    migration (rows fewer than the marker plans: a crash mid-batch; a re-run with the owner's go
    completes it)."""
    rows = ledger.rows()
    marker, legacy = _legacy_state(rows)
    if marker is not None and len(legacy) != marker["n_units"]:
        raise AdmissionRefused(
            f"legacy: incomplete migration ({len(legacy)} of {marker['n_units']} rows); "
            "a re-run with the owner's go completes it"
        )
    view = rows if upto is None else rows[:upto]
    births = {
        r["unit_id"]: r
        for r in view
        if r.get("kind") == "unit" and r.get("problem_id") == PERCEPT_PROBLEM
    }
    retired = {
        r["unit_id"]
        for r in view
        if r.get("kind") == "unit_retire" and r.get("problem_id") == PERCEPT_PROBLEM
    }
    active = {u: r["row_digest"] for u, r in births.items() if u not in retired}
    legacy_ids = set()
    for r in view:
        if r.get("kind") == "legacy_unit" and r["unit_id"] not in retired:
            active[r["unit_id"]] = r["row_digest"]
            legacy_ids.add(r["unit_id"])
    return active, births, legacy_ids, marker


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


def migrate_legacy_percept(
    engine, digests, w_rows, b_rows, *, blob_sha256, blob_position, ledger_start=None
):
    """THE one-time legacy admission of pre-ledger percept growth (record r3 section 7, r4 section 9).
    Called ONLY by `restore_percept` (static rule), and only when the Brain was built with
    migrate_legacy_growth=True.

    HARD STOP: this writes permanent rows into the lake once and cannot be taken back. It is built
    and tested on COPIES only. The first restart on the operator's live lake needs the owner's
    go-ahead and a backup of brain_lake.bin first; nothing in this build passes the flag.

    MARKER FIRST: one "legacy_migration" row carrying the full plan (count, unit ids, row digests, the
    blob's sha256 and lake position, code commit, UTC time), then one "legacy_unit" row per blob row
    (origin "legacy", ticket null, problem LEGACY_PROBLEM, placement absent). A crash after row k of n
    leaves a marker and a k-row prefix; a re-run with the same blob finishes rows k+1..n and writes
    nothing else (idempotent). Refuses: a gated percept birth already in the ledger; a marker whose
    plan is not this blob's; a blob whose lake position does not precede the first ledger row
    (`ledger_start`, when the ledger lives in the same lake). Returns the legacy unit ids."""
    import datetime

    ledger = engine.unit_ledger
    rows = ledger.rows()
    if any(r.get("kind") == "unit" and r.get("problem_id") == PERCEPT_PROBLEM for r in rows):
        raise AdmissionRefused("legacy: the ledger already holds gated percept births")
    marker, legacy = _legacy_state(rows)
    if marker is None:
        if ledger_start is not None and (blob_position is None or blob_position > ledger_start):
            raise AdmissionRefused(
                "legacy: the growth record does not precede the ledger's first row in lake order"
            )
        first = max((r["unit_id"] for r in rows if "unit_id" in r), default=-1) + 1
        marker = {
            "kind": "legacy_migration",
            "n_units": len(digests),
            "unit_ids": list(range(first, first + len(digests))),
            "row_digests": list(digests),
            "growth_record_sha256": blob_sha256,
            "growth_record_position": blob_position,
            "code_commit": _code_commit(),
            "migrated_at": datetime.datetime.now(datetime.UTC).isoformat(),
            "expires": PROVISIONAL_EXPIRES,
        }
        json.dumps(marker, allow_nan=False)
        ledger.record_event(marker)
    elif list(marker["row_digests"]) != list(digests) or (
        marker["growth_record_sha256"] != blob_sha256
    ):
        raise AdmissionRefused("legacy: a migration of a different growth record already ran")
    common = {
        k: marker[k]
        for k in ("growth_record_sha256", "growth_record_position", "code_commit", "migrated_at")
    }
    done = len(legacy)
    for uid, dg, w, t in list(zip(marker["unit_ids"], digests, w_rows, b_rows, strict=True))[done:]:
        row = {
            "kind": "legacy_unit",
            "unit_id": uid,
            "row_digest": dg,
            "w_in": [float(x) for x in w],
            "threshold": float(t),
            "window": int(engine._T),
            "problem_id": LEGACY_PROBLEM,
            "origin": "legacy",
            "ticket": None,
            "placement": None,
            **common,
        }
        json.dumps(row, allow_nan=False)
        ledger.record_event(row)
    return list(marker["unit_ids"])


def _fold_pending(ledger, births, ids, mark_now):
    """T5 (O-C, record d1 section 4 item 4): the active units with a birth sleep and no COMMITTED
    verdict are PENDING, restored with their `birth_mark` (the global pair count at birth); a legacy
    birth row without one keeps T5's rule "only rows buffered after the restart are certainly
    post-birth": mark = `mark_now`, the global count at restore, and is named in the returned list
    (grower-restart-state-DESIGN-1211.md sec 9.2). Also the highest sleep number the ledger has seen
    (`percept_sleep` markers, sleep_save rows, birth sleeps), so sleep ids are never reused and a
    restart resumes the live count (sec 9.1). A birth row written before T5 carries no birth sleep and
    is read as committed (disclosed)."""
    from snn_data_lake.growth.neurogenesis_engine import SLEEP_MARK_KIND

    rows = ledger.rows()
    # one pass for the committed (sleep_id, mask_digest) pairs (reviewer A C2 on T5: a per-row
    # mask_committed rescans the lake); the same match mask_committed makes, both fields as text
    committed = {
        (str(r.get("sleep_id")), str(r.get("mask_digest")))
        for r in rows
        if r.get("kind") == "sleep_mask_commit"
    }
    judged = {
        int(r["unit_id"])
        for r in rows
        if r.get("kind") == "sleep_save"
        and r.get("problem_id") == PERCEPT_PROBLEM
        and (str(r.get("sleep_id")), str(r.get("mask_digest"))) in committed
    }
    seen = [int(r["sleep_n"]) for r in rows if r.get("kind") == "sleep_save" and "sleep_n" in r]
    seen += [int(r["sleep_n"]) for r in rows if r.get("kind") == SLEEP_MARK_KIND and "sleep_n" in r]
    seen += [int(b["birth_sleep"]) for b in births.values() if "birth_sleep" in b]
    pending, legacy = {}, []
    for u in ids:
        b = births.get(u)
        if b is None or "birth_sleep" not in b or u in judged:
            continue
        if "birth_mark" in b:
            mark = int(b["birth_mark"])
        else:
            mark = int(mark_now)
            legacy.append(u)
        pending[u] = {"sleep": int(b["birth_sleep"]), "mark": mark}
    return pending, max(seen, default=0), legacy


#: the `prune` values a percept birth row may carry (guard 1, A+B 2026-12-10); absent = a row
#: written before the field (pruned by construction then). Any other value refuses the restore.
PRUNE_MODES = ("pruned", "scoped_no_prune", "control_no_prune")


def _fold_final(births, ids):
    """The active units admitted without a prune (guard 1: final, never pruned). Refuses a birth
    row whose `prune` value this build does not know, so a newer mode is never read as an older one."""
    for u in ids:
        mode = births.get(u, {}).get("prune", "pruned")
        if mode not in PRUNE_MODES:
            raise AdmissionRefused(f"guard 1: unit {u} birth row has unknown prune mode {mode!r}")
    return {
        u for u in ids if births.get(u, {}).get("prune") in ("scoped_no_prune", "control_no_prune")
    }


def _refuse(engine, exc):
    ok = isinstance(exc, AdmissionRefused)
    engine.growth_refused = str(exc) if ok else f"restore error {type(exc).__name__}: {exc}"
    engine.growth_restore_faults += 1
    return False


def restore_percept(
    engine,
    model,
    blob_ids,
    placed,
    batch_beta,
    *,
    watermark,
    blob_sha256,
    blob_position,
    migrate,
    ledger_start=None,
):
    """THE restart install (one-grower T2): the only other writer of the engine's live model.

    No ledger (a non-persisting brain, or a bare engine): the blob's ids (or 0..n-1 for a pre-ledger
    blob) are taken as written; there are no tickets in a fresh process to check against (disclosed).

    Ledger bound (record r4 section 9): the blob carries the ledger WATERMARK it was saved at (the row
    count then). Up to the watermark the check is EXACT: the blob's (id, digest) pairs are exactly the
    units active at the watermark -- a unit missing from the blob, or a unit in it that was retired by
    then, refuses. After the watermark: a retirement is honoured (its row is dropped, never brought
    back); a birth is REINSTALLED from its birth row (frozen input row and bias; readout column zero
    until the next refit re-solves it). A pre-ledger blob (no ids) is migrated only under `migrate`.
    A refusal FAILS SAFE: nothing installed, growth closed for this process (engine.growth_refused),
    no repair row. `batch_beta` is the engine's instrument beta (L, own m) aligned with the blob rows.
    Returns True if installed."""
    import torch

    digests = model_digests(model)
    ledger = engine.unit_ledger
    legacy_ids, labels = set(), {}
    report = None
    if ledger is None:
        ids = list(blob_ids) if blob_ids is not None else list(range(len(digests)))
        journal = dict(zip(ids, digests, strict=True))
    else:
        try:
            if blob_ids is None:
                if not migrate:
                    raise AdmissionRefused(
                        "pre-ledger growth found: migration needs the owner's go "
                        "(migrate_legacy_growth=True, after a lake backup)"
                    )
                ids = migrate_legacy_percept(
                    engine,
                    digests,
                    model.W.detach().cpu().tolist(),
                    model.b.detach().cpu().tolist(),
                    blob_sha256=blob_sha256,
                    blob_position=blob_position,
                    ledger_start=ledger_start,
                )
                journal, births, legacy_ids, _m = fold_percept_journal(ledger)
                check_active(ids, digests, journal)
                report = {"rows": len(ids), "dropped": 0, "reinstalled": 0}
            else:
                n_rows = len(ledger.rows())
                if watermark is None or not 0 <= watermark <= n_rows:
                    raise AdmissionRefused(
                        f"guard 2: the growth record's ledger watermark {watermark} is not a "
                        f"position in this ledger ({n_rows} rows)"
                    )
                at_wm, births, legacy_ids, _m = fold_percept_journal(ledger, upto=watermark)
                check_active(list(blob_ids), digests, at_wm)  # EXACT up to the watermark
                now, births, legacy_ids, _m = fold_percept_journal(ledger)
                keep = [i for i, u in enumerate(blob_ids) if u in now]
                new = [u for u in now if u not in at_wm]  # born after the watermark, lake order
                for u in new:
                    r = births[u]
                    if row_digest(r["w_in"], r["threshold"]) != r["row_digest"]:
                        raise AdmissionRefused(f"guard 2: birth row of unit {u} fails its digest")
                W = model.W.detach().cpu().tolist()
                bb = model.b.detach().cpu().tolist()
                beta = model.beta.detach().cpu().tolist()
                inst = batch_beta.detach().cpu().tolist()
                m_out = int(model.beta.shape[1])
                # the active matrix is REBUILT from kept blob rows plus journaled births (each already
                # admitted with its ticket): a re-install, not a new unit
                rows_w = [W[i] for i in keep] + [list(births[u]["w_in"]) for u in new]
                rows_b = [bb[i] for i in keep] + [float(births[u]["threshold"]) for u in new]
                zero = [0.0] * m_out
                rows_beta = [beta[i] for i in keep] + [zero for _ in new]
                m_inst = int(batch_beta.shape[1])  # it may be narrower than the live beta
                rows_inst = [inst[i] for i in keep] + [[0.0] * m_inst for _ in new]
                dev = model.W.device
                model.W = torch.tensor(rows_w, dtype=torch.float32, device=dev).reshape(
                    len(rows_w), int(model.d_in)
                )
                model.b = torch.tensor(rows_b, dtype=torch.float32, device=dev)
                model.beta = torch.tensor(rows_beta, dtype=torch.float32, device=dev).reshape(
                    len(rows_w), m_out
                )
                batch_beta = torch.tensor(rows_inst, dtype=torch.float32, device=dev).reshape(
                    len(rows_w), m_inst
                )
                placed = [placed[i] for i in keep] + [None for _ in new]
                ids = [blob_ids[i] for i in keep] + new
                digests = model_digests(model)
                journal = {u: now[u] for u in ids}
                check_active(ids, digests, journal)
                report = {
                    "rows": len(ids),
                    "dropped": len(blob_ids) - len(keep),
                    "reinstalled": len(new),
                }
            from snn_data_lake.gates.unit_label_gate import LABEL_FIELDS

            labels = {
                u: {**{k: births[u][k] for k in LABEL_FIELDS}, "origin": births[u]["origin"]}
                for u in ids
                if u in births
            }
            placed = [
                (labels[u]["position"][4], labels[u]["layer"], labels[u]["sign"])
                if u in labels
                else placed[i]
                for i, u in enumerate(ids)
            ]
            next_batch = max(engine._next_batch, ledger.next_batch_id())
            pending, sleep_n, legacy_pending = _fold_pending(ledger, births, ids, engine._appended)
            report["legacy_pending"] = legacy_pending
            final = _fold_final(births, ids)
        except Exception as exc:  # reviewer A C1: any rebuild error refuses
            return _refuse(engine, exc)
        engine._next_batch = next_batch
        engine._pending = pending if engine._t5_live else {}  # R3: no candidate while T5 is off
        engine._final_units = final
        engine._sleep_n = max(engine._sleep_n, sleep_n)
    engine.last_restore = report
    engine._journal = journal
    engine._legacy_ids = legacy_ids
    engine._unit_labels = labels
    engine._next_uid = max([engine._next_uid, *[u + 1 for u in ids]])
    engine._batch_beta = batch_beta
    engine._model = model
    engine._unit_ids = ids
    engine._placement = placed
    return True


#: the standing problem's readings at a refit decision point (GAP4 r21 1.1 and 1.5)
SOLVED, UNSOLVED, UNMATCHED = "SOLVED", "UNSOLVED", "UNMATCHED"


def _restart_spacing():
    """D-1 record section 6 A: refit_holdout's cap, the grid's largest gap (one constant, read here)."""
    from snn_data_lake.growth.ng_snn import refit_holdout

    return refit_holdout(10**9)


RESTART_SPACING = _restart_spacing()


def _starvation_n():
    """The smallest buffer size at which the episode allowance can no longer rise (r21 3.3: 180)."""
    from snn_data_lake.growth.ng_snn import refit_holdout

    return next(n for n in range(1, 10**6) if refit_holdout(n) == RESTART_SPACING)


STARVATION_N = _starvation_n()


def starvation_seen(refit_records):
    """GAP4 r21 3.3 / section 10 row 10, the starvation EXISTENCE check over one run's per-refit
    records (`engine.refit_records`): True iff some refit was refused for the budget on an engine
    with NO retained model at a recorded n of STARVATION_N or more. Per registered seed and
    condition; no mean. An instrument (P3 benchmark harness, r21 7.3): no rule reads it. Read only
    from runs on the step 10 engine or later, and only after the positive control and its negative
    twin pass (tests/test_standing_problem_pause.py)."""
    return any(
        r["cause"] == "budget" and not r["retained"] and r["n"] >= STARVATION_N
        for r in refit_records
    )


def starvation_reading(refit_records):
    """One registered starvation read: (eligible, reading). `eligible` counts the refits with NO
    retained model at a recorded n of STARVATION_N or more; with none the read is NOT EXERCISED,
    never "not seen" (reviewer A, D-1 record section 18 folds)."""
    eligible = sum(not r["retained"] and r["n"] >= STARVATION_N for r in refit_records)
    if not eligible:
        return 0, "NOT EXERCISED"
    return eligible, "SEEN" if starvation_seen(refit_records) else "NOT SEEN"


def percept_reading(engine):
    """GAP4 r21 1.1 / 1.5: the standing percept problem's reading at a refit decision point.

    SOLVED iff the PREVIOUS refit's held-out accuracy (the last trajectory row) is STRICTLY above the
    larger of THAT refit's two floors (majority, persistence), the floors row matched BY TICK. No
    trajectory row (a never-grown engine): UNSOLVED by construction (reported separately, never the
    UNSOLVED arm's red). A trajectory row with no floors row at its tick: UNMATCHED, the third named
    reading (OD-9 (b)): growth refused, the measurement-only branch still runs. No margin (OD-7)."""
    if not engine.trajectory:
        return UNSOLVED
    tick, _units, acc = engine.trajectory[-1]
    floors = [(maj, per) for t, maj, per in engine.baselines if t == tick]
    if not floors:
        return UNMATCHED
    maj, per = floors[-1]
    return SOLVED if acc > max(maj, per) else UNSOLVED


class PerceptProblem:
    """Adapter over the percept neurogenesis engine; the B1 refit stays unmoved in the engine.

    GAP4 steps 8 and 10 (r21 1.3, 3.3, 3.3a; D-1 record one-grower-d1-standing-renewal-1205.md): it holds
    the standing problem's admission slot. `install()` sets the engine's `admission` to `slot`.

    Pre-fit ask (step 8): read the predicate (the floors are read here; the growth_gate keeps its
    one-argument signature), record (tick, reading) for the flip-rate report, refuse UNMATCHED, then
    run the D-1 opening rule (step 10) and ask the one stop rule, GrowthStop.should_grow_problem.

    D-1 opening rule. GRID MODE (a first process on a home that holds no percept row, never hydrated,
    nothing restored): new teaching at the first refit at or after an `episode_boundary` of C =
    `transitions_buffered`, at most one per refit (boundaries skipped inside one gap are counted as
    lapsed on the opening row); a boundary read while SOLVED opens nothing (red 5a) and is used up.
    RESTART MODE (decided ONCE, at the first pre-fit ask: a hydrated buffer, a restored model, or any
    percept row in the ledger): the grid and any carried count are not read; at most one event per
    `RESTART_SPACING` transitions buffered since the restart or since the last event, the first at
    `RESTART_SPACING`, only while UNSOLVED. An event draws one fresh budget, allowance =
    refit_holdout(n), through `Ledger.new_teaching` (no lifetime cap for the standing problem); unspent
    allowance lapses at the next event and at a restart (a new process starts with none).

    Post-fit ask (step 10): the whole batch must fit the episode's remaining allowance
    (should_grow_problem: spend + batch <= allowance), else it is refused whole (cause "budget").
    Spend counts the units the ask admits; a later prune refunds nothing (D1-R6)."""

    def __init__(self, engine: NeurogenesisSelfImprove):
        self.engine = engine
        self.readings = []  # (tick, reading) at every pre-fit ask
        self.events = []  # one dict per opened episode (the report, mirrored on the ledger row)
        self.mode = None  # "grid" | "restart", decided once at the first pre-fit ask
        self.allowance, self.spend = 0.0, 0
        self._last_k, self._last_r = 0, 0
        self._c0 = None  # the C on the last opening row that carries one (_decide_mode)
        self._resumed = None  # C at a readable restart, until the next opening row reports it

    def install(self):
        from snn_data_lake.growth.growth_stop import GrowthStop

        led = self.engine.unit_ledger
        if led is not None and getattr(led, "_path", "") is None:
            # D-1 record section 6 C (reviewer A G1): no percept budget row on the LIVE home's lake
            # until GAP4 step 11 (a restart-surviving C) lands. Keyed on the lake, not the store
            # kind: an owner store inside a throwaway home installs; an explicit-path Ledger is
            # already refused on the live home by _refuse_path
            from snn_data_lake.substrate.home import LiveHomeRefused, assert_not_live_home

            try:
                assert_not_live_home(os.path.dirname(os.path.realpath(led._store._bin.path)))
            except LiveHomeRefused as exc:
                raise AdmissionRefused(
                    f"the standing slot is not installed on the live home before step 11 ({exc})"
                ) from exc
        self._stop = GrowthStop()
        self.engine.admission = self.slot
        return self

    def _decide_mode(self):
        """ONCE, at the first pre-fit ask (GAP4 step 11, D-1 record section 18). A first process is
        in grid mode. A process whose boot fold READ the count (resync key found, no refused event
        after it beyond those the last resync row already added, not below the C on the last opening row) goes on in grid mode from that count. An
        unreadable boot runs in restart mode and writes ONE resync row, so the next clean boot reads
        from it. A restart with no fold at all (nothing hydrated) is restart mode with no row: nothing
        was read, so there is nothing to correct."""
        from snn_data_lake.growth.neurogenesis_engine import RESYNC_KIND

        eng = self.engine
        rows = [] if eng.unit_ledger is None else eng.unit_ledger.rows()
        origin = eng.transition_origin
        restart = (
            bool(eng._transitions_hydrated)
            or eng._model is not None
            or any(is_percept_ledger_row(r) or r.get("problem_id") == PERCEPT_PROBLEM for r in rows)
        )
        opens = [
            row["c_at_open"]
            for row in rows
            if row.get("problem_id") == PERCEPT_PROBLEM
            and row.get("op") in ("open", "teach")
            and row.get("c_at_open") is not None
        ]
        self._c0 = int(opens[-1]) if opens else None
        if not restart:
            self.mode = "grid"
            return
        if origin is None:
            self.mode = "restart"
            return
        c_read, c0 = int(origin["c_read"]), self._c0 or 0
        # refused events the last resync row already added (they trailed its key) are not new
        last = origin["resync"] or {"refused_trailing": 0}
        refused = max(0, int(origin["refused"]) - int(last["refused_trailing"]))
        reason = (
            "resync key not in the journal"
            if not origin["found"]
            else "refused events after the key"
            if refused
            else "count below the last opening row"
            if c_read < c0
            else None
        )
        if reason is None:
            # rule 6: every boundary C had reached at boot is behind this process; the one the last
            # opening row sits on is the running episode (allowance and spend from the ledger); a
            # later one was read while SOLVED or not at all before the stop and counts as used up
            self.mode = "grid"
            self._last_k = self._crossed(c_read)
            self._resumed = c_read
            if self._c0 is not None and self._crossed(self._c0) == self._last_k:
                rec = eng.unit_ledger.ledger(PERCEPT_PROBLEM)
                self.allowance, self.spend = float(rec.budget), int(rec.spend_since_teach)
            return
        self.mode = "restart"
        if origin["key"] is None:
            return  # A: no percept event passed its checks, so no usable key: no row (as with no fold)
        # rule 3a: never the fold alone. One refused event breaks at most the pair before it and the
        # pair after it, and over-counting is the safe side: a C too high passes over boundaries and
        # can never mint one. Only refusals after the last key count (the earlier ones are absorbed)
        corrected = max(c0, c_read + 2 * refused)
        lost = False
        if not origin["found"]:
            # the key is not in the journal (A and B, 19:14Z): the last corrected count plus the
            # journal's growth since that row, i.e. the count a found key would have given; the same
            # at every boot, from the last row alone, no refusal counted twice. Never the start
            # count alone. A journal SHORTER than the row recorded lost data: the form then holds
            # at the last corrected count and the pairs after the lost key are an under-count
            base, grown = int(origin["base"]), int(origin["total"]) - int(last["fold_total"])
            more = max(0, int(origin["refused_events"]) - int(last["fold_refused"]))
            corrected, lost = max(c0, base, base + grown + 2 * more), grown < 0
        passed = self._crossed(corrected) - self._crossed(c_read)
        self._last_k = 0  # _crossed keeps a floor; the grid is not read in this process
        if eng.unit_ledger is not None:
            eng.unit_ledger.record_event(
                {
                    "kind": RESYNC_KIND,
                    "problem_id": PERCEPT_PROBLEM,
                    "corrected": corrected,
                    "key": origin["key"],
                    "reason": reason,
                    "c_read": c_read,
                    "c_last_open": self._c0,
                    "refused_after_key": refused,
                    "refused_trailing": int(origin["trailing"]),
                    "fold_total": int(origin["total"]),
                    "fold_refused": int(origin["refused_events"]),
                    "journal_lost_pairs": lost,
                    "boundaries_passed": passed,
                    "tick": int(eng.ticks),
                }
            )
            eng.transitions_buffered += corrected - c_read  # C as of now, in the corrected count

    def _crossed(self, c):
        """How many grid boundaries C has reached (episode_boundary is a pure function of k and cap)."""
        from snn_data_lake.growth.ng_snn import EPISODE_FIRST_BOUNDARY, episode_boundary

        if c < EPISODE_FIRST_BOUNDARY:
            return 0
        k = max(self._last_k, 1)
        while episode_boundary(k + 1, self.engine.buffer_cap) <= c:
            k += 1
        while k > 0 and episode_boundary(k, self.engine.buffer_cap) > c:
            k -= 1
        return k

    def _open(self, n, report):
        from snn_data_lake.growth.ng_snn import refit_holdout

        eng = self.engine
        allowance = refit_holdout(n)
        if allowance <= 0:
            return
        self.allowance, self.spend = float(allowance), 0
        report = {"tick": int(eng.ticks), "allowance": allowance, **report}
        self.events.append(report)
        if eng.unit_ledger is not None:
            eng.unit_ledger.new_teaching(
                PERCEPT_PROBLEM,
                budget=allowance,
                **{k: v for k, v in report.items() if k != "allowance"},
            )

    def _opening_rule(self, reading):
        eng = self.engine
        if self.mode is None:
            self._decide_mode()
        n = len(eng._buf_x)
        if self.mode == "grid":
            c = int(eng.transitions_buffered)
            k = self._crossed(c)
            if k <= self._last_k:
                return
            lapsed = k - self._last_k - 1
            self._last_k = k  # a crossing read while SOLVED is used up and writes no row (red 5a)
            if reading == UNSOLVED:
                report = {"mode": "grid", "c_at_open": c, "lapsed_unopened": lapsed}
                if self._resumed is not None:  # rule 5: the mode and starting C, on a row
                    report["resumed_at_c"], self._resumed = self._resumed, None
                self._open(n, report)
            return
        # rows appended by THIS process: `_appended` is the global pair count since the restart-state
        # row (grower-restart-state-DESIGN-1211.md sec 10), the hydrated total is where it started
        origin = eng.transition_origin
        r = int(eng._appended) - (int(origin["total"]) if origin is not None else 0)
        if reading == UNSOLVED and r - self._last_r >= RESTART_SPACING:
            self._last_r = r
            self._open(
                n,
                {
                    "mode": "restart",
                    "report_only": {"since_restart": r, "c0_lower_bound": self._c0},
                },
            )

    def slot(self, ask, n):
        eng = self.engine
        if ask == "pre":
            reading = percept_reading(eng)
            self.readings.append((int(eng.ticks), reading))
            if reading == UNMATCHED:
                eng.slot_cause = "unmatched"
                return False
            self._opening_rule(reading)
            self._stop.observe_problem(
                PERCEPT_PROBLEM, reading == SOLVED, self.spend, self.allowance, 0
            )
            if not self._stop.should_grow_problem(PERCEPT_PROBLEM):
                eng.slot_cause = "predicate"
                return False
            return True
        batch = int(n)
        if batch == 0:
            return True  # nothing new to admit: the prune-only adoption needs no budget
        self._stop.observe_problem(PERCEPT_PROBLEM, False, self.spend, self.allowance, batch)
        if not self._stop.should_grow_problem(PERCEPT_PROBLEM):
            eng.slot_cause = "budget"
            return False
        self.spend += batch
        if eng.unit_ledger is not None:
            eng.unit_ledger.record_spend(PERCEPT_PROBLEM, batch, 0)
        return True


def unit_batch(unit_arm, k):
    """THE live site of `column_batch.batch_size` (one-grower T6b): units admitted per batch for a taught
    problem's unit arm (COL / SINGLE / BATCH9). No default arm: the caller names it."""
    from snn_data_lake.growth.column_batch import batch_size

    return batch_size(unit_arm, k)


#: one-grower T6b: the ledger row a taught problem's FIRST pose writes (unit arm, k, batch, budget values in
#: force). A later pose (after a restart) must name the same arm and k.
POSE_KIND = "taught_pose"
#: a dated change of the budget values in force on a ledger (G3's dev amendment setting beta): written by
#: `Grower.accept_values`; a re-pose under the new values is accepted only after this row
VALUES_KIND = "taught_values_change"


#: a taught batch taken out by guard 2 (reason, unit ids, whether the learner's segment was put back)
REFUSAL_KIND = "taught_refusal"
TRIAL_KIND = "taught_trial_refused"  # an ordinary failed trial: the problem stays open
_ROW_ONLY = ("max_abs_out", "backstop_scope_skips")  # on the commit row, never in the close body
COMMIT_KIND = "taught_commit"  # a committed trial, with the new problem's report-only reads
BLOCKED_KIND = "taught_blocked"  # the end-of-run disposition "blocked by retention" (amendment (i))
HELD_ADDED_KIND = "taught_held_added"  # a re-pose that names MORE held problems: their baselines
#: g3-growth-loop.md amendment (i), 2026-12-05: retention-refused trials IN A ROW that end a run. A
#: chosen, declared value (the smallest count that is more than one batch); moved only by a new dated
#: amendment written before the data it would apply to.
REFUSED_IN_A_ROW = 2
BACKSTOP_KIND = "taught_backstop"  # the grower's own silent check fired on a unit the source passed
#: A+B 2026-12-06 00:39Z: the per-item read of a solved problem's taught items, written at its solve
#: (before the attempt row, learning off, no weight-moving step) with the reader and the learner digest.
#: It IS the held baseline when the problem is later held (pose_arm): every item right in it must still
#: read right at the pose and at every commit. NOT for the live path: this row content rides with
#: Luan's yes on opening live growth (beside the legacy migration); it must not ship there quietly.
SOLVE_SNAPSHOT_KIND = "taught_solve_snapshot"
SOLVE_SNAPSHOT_READER = "held_read: taught split item by item, route_text, learning off"
DRY_KIND = "taught_source_exhausted"  # the run ended because the source had no batch to give
#: guard 4's taught form refused a source's reported evaluations (DESIGN-1221 D2; r2, lens A 7): the
#: search ran and its count cannot be paid (G7 refutation 1), so the refusal leaves this row, written
#: before any birth or spend row; `reported` is the count's repr. Nothing reads it back.
COUNT_KIND = "taught_count_refused"
#: the birth fields of a taught unit that never change after admission (`out` learns; `active` falls on a
#: silence or retire). `threshold` is one of them (A+B ruling 2026-12-05): no code path moves a grown unit's
#: threshold after birth, and grown_code already refuses a restored unit whose threshold differs from its
#: birth row; an adapting grown threshold would be its own dated design with journaled changes.
TAUGHT_BIRTH_FIELDS = ("unit_id", "w_in", "threshold", "window", "sign")
#: unit-source part 2 (11.4): a2 birth-row fields, written only on a2 births (a build without them
#: refuses a lake holding them); never changed after birth
COLUMN_BIRTH_FIELDS = ("feed_column", "feed_rule", "scope")


#: a linked unit's links are immutable birth fields too (grown cascade, PR 45): compared whenever either the unit
#: or its birth row carries them, so every unlinked unit's bytes are unchanged
LINK_BIRTH_FIELDS = ("pre", "depth", "chain")


@dataclasses.dataclass(frozen=True)
class Held:
    """A solved problem as the grower holds it (record section 32 point 4): `read(state)` gives, item
    by item, which of its taught items that learner state reads right; `texts` are the taught texts
    every new unit must be silent on. `assert_silent=False` is the NAMED switch-off of that check (an
    instrument's control cell only; on a Brain a held pose without the assertion is refused, dated
    2026-12-05, not built). With it on, the texts may not be empty. Growth-side only: no instrument
    class is named here."""

    read: object
    texts: tuple = ()
    assert_silent: bool = True
    item: tuple | None = None  # (problem id, seed), where the limited check can read it (row G11)


def _held_fillers(ledger, problem_id, held):
    """G3 memory units, 2026-12-28 (A and B, joint): why `problem_id` may not grow PLAIN units now, or None.
    One is judged on the first epoch only, and a problem with fillers draws new texts in every one."""
    from snn_data_lake.readout.taught_problems import MEMORY_PROBLEMS, PROBLEMS

    solved = (p for p in ledger.problem_ids() if ledger.ledger(p).state == "SOLVED")
    for pid in sorted({*(held or {}), *solved} - {problem_id}):
        if getattr({**PROBLEMS, **MEMORY_PROBLEMS}.get(pid), "kind", None) == "if":
            return (
                f"HELD_FILLERS: {problem_id!r} grows plain units, which are not judged on every "
                f"lesson of {pid!r}"
            )
    return None


def _held_lessons_refusal(ledger, owner, problem, growth_fix, held):
    """Why `problem` may not be posed beside the problems it holds, or None. `_held_fillers` for a plain
    source, asked again at every batch. A memory unit is judged on the lessons the seed gives, so those
    must be the ones the held problem was bound with. A solved problem grows nothing."""
    from snn_data_lake.growth.growth_loop import MEMORY_SOURCES
    from snn_data_lake.readout.taught_problems import growth_problem

    if problem.id in ledger.problem_ids() and ledger.ledger(problem.id).state == "SOLVED":
        return None
    source = growth_fix.get("source") if type(growth_fix) is dict else None
    if MEMORY_SOURCES.get(source, ("static",))[0] == "static":
        return _held_fillers(ledger, problem.id, held)
    for pid in held or {}:
        factory = owner._g9_actors[pid].factory
        bound = (factory.get("engine_binding") or {}).get("schedule")
        lessons = type(bound) is list and [
            [[[t.text, t.role, t.label] for t in episode] for episode in epoch]
            for epoch in growth_problem(pid).teach_epochs(factory["seed"], len(bound))
        ]
        if not bound or bound != lessons:
            return f"HELD_SCHEDULE: {pid!r} was not bound with its own program's lessons"
    return None


def _held_state(learner):
    """What a held problem's `read` reads: the learner's `held_state` where it names one (the posed
    adapter, whose `learner` is the CHAT learner, never the taught one), else the arm's `learner`."""
    return learner.held_state if hasattr(learner, "held_state") else learner.learner


def _unit_fields(unit):
    fields = {
        "unit_id": int(unit.unit_id),
        "w_in": [float(x) for x in unit.w_in],
        "threshold": float(unit.threshold),
        "window": int(unit.window),
        "sign": int(unit.sign),
    }
    if unit.pre:
        from snn_data_lake.growth.grown_cascade import link_rows

        fields.update(pre=link_rows(unit), depth=int(unit.depth), chain=int(unit.chain))
    return fields


def _birth_bytes(row):
    """The immutable birth fields as the lake stores them (the birth row's own JSON encoding); a linked
    unit's link fields are part of them."""
    keys = TAUGHT_BIRTH_FIELDS + tuple(k for k in LINK_BIRTH_FIELDS if k in row)
    return json.dumps({f: row[f] for f in keys}, sort_keys=True).encode()


def _retire_readers(segment, ids):
    """The closed-mask rule at a taught retire (GROWN-CASCADE-DESIGN-1205 section 7;
    one-grower-t6c-unbuilt-DESIGN-1221.md D4): the units of `segment` outside `ids` whose links name a
    unit in `ids`. A retire takes a unit OUT, so a reader left behind (active or not) would hold a
    dangling link: no retire row is written while this is not empty."""
    ids = set(ids)
    return sorted(
        u.unit_id for u in segment if u.unit_id not in ids and any(lk.source in ids for lk in u.pre)
    )


def _left_behind(segment, ids):
    """(held, readers) at a taught retire (DESIGN-1221 r2, lens A 1): the units of `ids` still in
    `segment`, and its units outside `ids` that link to one (`_retire_readers`). A retire row is
    true only when both are empty: the units really left, and nothing left behind reads them."""
    ids = set(ids)
    return sorted(u.unit_id for u in segment if u.unit_id in ids), _retire_readers(segment, ids)


def _door_discard(exc):
    """("concurrent" | "trial", why) when `exc` is the door's discard at the commit
    (`G9_TRIAL_DISCARDED (<outcome>): <why>`, brain.py `_g9_trial_commit`), else None."""
    import re

    m = re.search(r"G9_TRIAL_DISCARDED \((concurrent|trial)\): (.*)", str(exc))
    return None if m is None else (m[1], m[2])


def _max_abs_out(learner):
    """REPORT ONLY (A+B 2026-12-06 06:38Z; gates nothing): {unit id: largest |out weight|} over the
    learner's segment as it stands. Grown outputs have no magnitude bound (deposits clip to Dale's
    sign only), so the rows show their growth; the bound itself is an owed design row."""
    return {
        str(u.unit_id): max((abs(float(w)) for w in u.out), default=0.0) for u in learner.segment
    }


def taught_values():
    """The budget values a taught problem runs under on the brain's ledger: the frozen constants only
    (first = taught_problems.FIRST_BUDGET, beta unset until G3's dated dev amendment). Never an argument."""
    from snn_data_lake.growth.growth_loop import BudgetValues
    from snn_data_lake.readout.taught_problems import FIRST_BUDGET

    return BudgetValues(first=FIRST_BUDGET, beta=None)


class Grower:
    """Owner of percept growth, and (one-grower T6b) the one constructor of taught grow-attempt loops."""

    def __init__(self, percept: PerceptProblem):
        self.percept = percept
        self.problems = {"percept": percept}
        self.posed = {}  # taught problem id -> its pose row (unit_arm, k, batch, values)
        self._held = {}  # taught problem id -> its held problems' reads, baseline and boundary state
        self._running = None  # the held problem whose loop Grower.run is running now
        # G6 (c): told when a grow loop solves its problem, after the save; given to each loop posed without its own
        # (P3, dated 2026-12-28: set by the harness's solve arm only; owner = thread "Let solved problems ask for
        # sleep"; kept to 2027-06-30 (A+B 2027-01-01): Luan's P4d rule, that a solve asks the one scheduler for sleep,
        # stands unbuilt; this is its only producer and feeds the harness's solve arm. Earlier end: if lake replay is
        # given up, or another carrier fails its test, the sink, `SolveRequests` and the harness's solve arm go with the
        # next removal; the rule stays in the policies as unbuilt. A problem marked solved without a loop, as G9's `_g9_apply_source` does, is not told.)
        self.solved_sink = None

    @classmethod
    def over_ledger(cls, ledger):
        """The same class with a ledger and NO percept engine (G3's arm runners on a throwaway lake): it
        holds taught problems only; the percept entry points `observe` and `tick` refuse."""
        grower = cls.__new__(cls)
        grower.percept, grower.problems, grower.posed, grower._ledger = None, {}, {}, ledger
        grower._held = {}
        grower._running = None
        grower.solved_sink = None
        return grower

    @property
    def ledger(self):
        if self.percept is None:
            return self._ledger
        return getattr(self.percept.engine, "unit_ledger", None)

    def _require_open(self):
        """Fail closed like percept: no taught loop runs and no taught unit is admitted while the engine's
        growth is refused (a failed restore) or its growth gate reads closed."""
        engine = None if self.percept is None else self.percept.engine
        if getattr(engine, "growth_refused", None) is not None:
            raise AdmissionRefused(f"growth is refused on this engine: {engine.growth_refused}")
        gate = getattr(engine, "_growth_gate", None)
        if gate is not None and not gate(engine.trajectory):
            raise AdmissionRefused("the growth gate is closed: no taught loop runs")

    def _refuse_live_home(self):
        """No taught loop is built and no taught row written on the LIVE home's lake (keyed on the
        ledger's lake path, like the percept slot) until the owner's yes to the WHOLE live-lift ask of
        one-grower-t6-fold-1205.md sections 13 and 15 and its later lines (the binding taught retention
        read, the Brain retire op, the four row kinds of section 13 and the taught kinds added since,
        the boot-time guard, whether percept grows on a VOID live home, ...). One-grower-t6c-unbuilt-
        DESIGN-1221.md D1 and D2 close only the guard map's L and 4 rows (r2, lens A 2). Checked in
        `pose_arm`, the one constructor, so no entry point goes around it."""
        from snn_data_lake.substrate.home import LiveHomeRefused, assert_not_live_home

        try:
            assert_not_live_home(os.path.dirname(os.path.realpath(self.ledger._store._bin.path)))
        except LiveHomeRefused as exc:
            raise AdmissionRefused(f"no taught problem is posed on the live home ({exc})") from exc

    def _values_in_force(self):
        ledger = self.ledger
        return None if ledger.values is None else dataclasses.asdict(ledger.values)

    def accept_values(self, dated, record):
        """The path for a dated change of the budget values (G3's dev amendment setting beta): on the
        brain's grower the ledger takes the frozen constants as they now stand; on a ledger-only grower
        the caller's ledger already carries them. Writes ONE `taught_values_change` row (from, to,
        `dated` = the amendment's date and name, `record` = its file path or commit); a problem posed
        under the old values may then be posed again under the new ones. Refuses: an empty note or
        record, the live home, a ledger with no pose row, any problem with an unsettled batch (it was
        sized under the old values: settle first), and a change to nothing. NO caller in src (static red,
        tests/test_one_grower_t6b.py): a settings source must never reach it."""
        ledger = self.ledger
        if ledger is None or not all(isinstance(v, str) and v.strip() for v in (dated, record)):
            raise AdmissionRefused(
                "a values change needs a ledger, its dated amendment note and the amendment's record"
            )
        if ledger.flat_first():  # G3 amendments (n), (p), (q): beta never enters a marked ledger
            raise AdmissionRefused(
                f"no values change on a {ledger.flat_rule()} ledger ((n), (p), (q))"
            )
        self._refuse_live_home()
        rows = [r for r in ledger.events() if r.get("kind") in (POSE_KIND, VALUES_KIND)]
        if not rows:
            raise AdmissionRefused(
                "no taught problem was ever posed on this ledger: nothing to change"
            )
        owed = [p for p in ledger.problem_ids() if p != PERCEPT_PROBLEM and ledger.unsettled(p)]
        if owed:
            raise AdmissionRefused(f"unsettled batches under the old values: {owed}; settle first")
        last = rows[-1]["to" if rows[-1]["kind"] == VALUES_KIND else "values"]
        to = taught_values() if self.percept is not None else ledger.values
        if to is None:
            raise AdmissionRefused("a values change to no values is refused")
        to = dataclasses.asdict(to)
        if last == to:
            raise AdmissionRefused(
                "the values in force are the last recorded ones: nothing changed"
            )
        ledger.record_event(
            {"kind": VALUES_KIND, "from": last, "to": to, "dated": dated, "record": record}
        )
        if self.percept is not None:  # after the row: a failed write leaves nothing set
            ledger.values = taught_values()

    def pose(self, loop):
        """One-grower T6 (first step): a taught problem's grow-attempt loop joins THE grower. It must write
        the grower's own ledger (one grower, one ledger) under an id no other problem holds."""
        ledger = self.ledger
        if ledger is None or loop.ledger is not ledger:
            raise AdmissionRefused(
                "a taught problem joins the grower only on the grower's own ledger"
            )
        if loop.problem_id in self.problems:
            raise AdmissionRefused(f"problem {loop.problem_id!r} is already held by the grower")
        if loop.solved_sink is None:
            loop.solved_sink = self.solved_sink
        self.problems[loop.problem_id] = loop

    def pose_arm(
        self,
        learner,
        problem_id,
        source,
        *,
        unit_arm,
        k,
        admission,
        held=None,
        report=None,
        claimed=False,
        keep_trial=False,
        let_go=(),
        **loop,
    ):
        """One-grower T6b: build a taught problem's loop HERE, on the grower's own ledger, and hold it. The
        batch is `column_batch.batch_size(unit_arm, k)`; `loop` carries GrowthLoop's other arguments. The
        first pose writes one `taught_pose` row; a later pose naming another arm or k is refused. Every
        admission re-reads the grower's growth state first (`_require_open`). The percept guards' taught
        forms (one-grower-t6c-unbuilt-DESIGN-1221.md D1, D2): the grower gates every batch's labels itself
        and mints the ticket the learner spends; a source's reported evaluations are a non-negative int,
        else the batch is refused with one `taught_count_refused` row (r2) and nothing paid.
        `keep_trial` (night practice in pieces): an unfinished trial's units are not retired but taken up
        again in a new trial, as they were born. `let_go`: problems the owner set aside (`Brain.set_aside`), which
        a re-pose need not hold any more."""
        from snn_data_lake.gates.unit_label_gate import require_admissible
        from snn_data_lake.growth.growth_loop import MEMORY_GROWTH_PROBLEMS, GrowthLoop

        ledger = self.ledger
        if ledger is None:
            raise AdmissionRefused("a grower with no ledger holds no taught problem")
        if problem_id in self.problems:
            raise AdmissionRefused(f"problem {problem_id!r} is already held by the grower")
        self._refuse_live_home()
        entry = {
            "unit_arm": unit_arm,
            "k": k,
            "batch": unit_batch(unit_arm, k),
            "values": self._values_in_force(),
        }
        if loop.get("presize") is not None:  # G9 arm A5: recorded, so a re-pose must name it again
            entry["presize"] = loop["presize"]
        if loop.get("attempt_first"):  # row G9's order: recorded for the same reason
            # a trial opens on a grown batch; an attempt with none is unruled, but for a memory source: it
            # reads the lessons already taught, so nothing grows before the first attempt, which runs in
            # a trial of its own as an exam's do (A and B, 2026-12-28)
            if held and problem_id not in MEMORY_GROWTH_PROBLEMS:
                raise AdmissionRefused(
                    "G9_ATTEMPT_FIRST_HELD: attempt_first is posed without held="
                )
            entry["attempt_first"] = True
        if loop.get("fixed_schedule"):  # G9: a passed check ends nothing; recorded likewise
            if held:  # a held trial commits a solve; here no pass is one: unruled
                raise AdmissionRefused(
                    "G9_FIXED_SCHEDULE_HELD: fixed_schedule is posed without held="
                )
            entry["fixed_schedule"] = True
        want = {**{f: None for f in ("presize", "attempt_first", "fixed_schedule")}, **entry}
        rows, was = (
            [],
            None,
        )  # this problem's pose row, with the values in force after any dated change
        for r in ledger.events():
            if r.get("kind") == POSE_KIND and r.get("problem_id") == problem_id:
                rows, was = [r], {f: r.get(f) for f in want}
            elif r.get("kind") == VALUES_KIND and rows:
                was["values"] = r["to"]
        if rows and was != want:
            raise AdmissionRefused(
                f"problem {problem_id!r} was posed as {was}: a re-pose names the same arm, k and values "
                "(and presize, attempt_first, fixed_schedule)"
            )

        closed = self.taught_closed(problem_id)
        if closed is not None:
            raise TaughtRefused(closed)
        self._recover_commit_rows(problem_id, learner)
        kept = self._finish_trials(problem_id, tuple(learner.segment), keep_trial)
        self._finish_blocked(problem_id)
        why = self._taught_mismatch(problem_id, tuple(learner.segment), kept)
        if why is not None:  # the restart form of guard 2: the whole segment against the ledger
            raise TaughtRefused(f"taught guard 2, problem {problem_id!r}: {why}")

        # the binding retention read. The baseline is taken at the FIRST pose and lives in the pose row
        # (A, 2026-12-05): a re-pose reads against the recorded one, never a retaken (lower) one
        if held:  # an uncopyable learner is refused HERE, before any row (section 32 point 3)
            need = ("trial_probe", "trial_open", "trial_fault", "trial_commit", "trial_discard")
            for pid, h in held.items():
                if h.assert_silent and not h.texts:
                    raise AdmissionRefused(
                        f"problem {problem_id!r}: held problem {pid!r} names no texts; the silent "
                        "check is switched off only by name (assert_silent=False)"
                    )
            missing = [n for n in need if not hasattr(learner, n)]
            if missing or (
                not hasattr(learner, "crosses") and any(h.assert_silent for h in held.values())
            ):
                raise AdmissionRefused(
                    f"problem {problem_id!r}: the learner cannot run a trial on a copy "
                    f"(no {missing or ['crosses']})"
                )
            try:
                learner.trial_probe()
            except ValueError as exc:
                raise AdmissionRefused(
                    f"problem {problem_id!r}: the learner cannot be copied for a trial: {exc}"
                ) from exc
        baseline = {
            pid: [bool(x) for x in h.read(_held_state(learner))] for pid, h in (held or {}).items()
        }
        # A+B 2026-12-06: the solve snapshot is the baseline; the read at the pose is a check against it
        baseline_src, no_snapshot = {}, []
        if held:
            snaps = self._solve_snapshots()
            for pid in held:
                snap = snaps.get(pid)
                if snap is None:
                    # A+B 2026-12-06: a solve on the loop after this build with no snapshot is a
                    # fault; a claimed run refuses any held problem without one; otherwise (solved
                    # before this build, or off the loop) today's pose read stays, marked + counted
                    fault = self._snapshot_fault(pid)
                    if fault is not None:
                        raise TaughtRefused(f"problem {problem_id!r}: held problem {pid!r} {fault}")
                    if claimed:
                        raise TaughtRefused(
                            f"problem {problem_id!r}: held problem {pid!r} has no solve snapshot; "
                            "a claimed run holds only problems with one"
                        )
                    baseline_src[pid] = "pose read (no solve snapshot)"
                    no_snapshot.append(pid)
                    continue
                now = baseline[pid]
                gone = [i for i, ok in enumerate(snap) if ok and not (i < len(now) and now[i])]
                if len(now) != len(snap) or gone:
                    raise TaughtRefused(
                        f"problem {problem_id!r}: held problem {pid!r} lost items {gone} since its "
                        "solve snapshot"
                        + ("" if len(now) == len(snap) else f" (reads {len(now)} of {len(snap)})")
                    )
                baseline[pid], baseline_src[pid] = list(snap), "solve snapshot"
        asserted = {pid: bool(h.assert_silent) for pid, h in (held or {}).items()}
        gained = {pid: set() for pid in held or {}}
        if rows:
            recorded = dict(rows[0].get("held") or {})
            was_asserted = dict(rows[0].get("held_assert") or {})
            for r in ledger.events():  # held problems added by a later re-pose (section 27)
                if r.get("problem_id") != problem_id:
                    continue
                if r.get("kind") == HELD_ADDED_KIND:
                    recorded.update(r["held"])
                    was_asserted.update(r.get("held_assert") or {})
                elif r.get("kind") == COMMIT_KIND:  # report only: rebuilt, so it survives a restart
                    for name in ("held_gained", "held_gained_then_lost"):
                        for pid, items in (r.get(name) or {}).items():
                            gained.setdefault(pid, set()).update(items)
            changed = {
                p: "on" if on else "off"
                for p, on in sorted(was_asserted.items())
                if asserted.get(p, on) != on
            }
            if changed:
                raise AdmissionRefused(
                    f"problem {problem_id!r}: the silent check was posed as {changed}; a re-pose "
                    "keeps it for every held problem"
                )
            recorded = {p: v for p, v in recorded.items() if p in baseline or p not in let_go}
            if not set(recorded) <= set(baseline):
                raise AdmissionRefused(
                    f"problem {problem_id!r} was posed holding {sorted(recorded)}: a re-pose names "
                    "the same held problems or more, never fewer"
                )
            for pid, old in recorded.items():
                now = baseline[pid]
                if len(now) != len(old) or any(a > b for a, b in zip(old, now)):
                    raise TaughtRefused(
                        f"problem {problem_id!r}: held problem {pid!r} reads lower than the "
                        "baseline recorded at its pose"
                    )
            added = {pid: items for pid, items in baseline.items() if pid not in recorded}
            if added and report is not None:  # (no report: refused just below, nothing written)
                ledger.record_event(
                    {
                        "kind": HELD_ADDED_KIND,
                        "problem_id": problem_id,
                        "held": added,
                        "held_assert": {pid: asserted[pid] for pid in added},
                    }
                )
            baseline = {**recorded, **added}
        if held:
            if report is None:
                raise AdmissionRefused(
                    "held= needs report=: every commit row carries the new problem's reads"
                )
            self._held[problem_id] = {
                "held": dict(held),
                "baseline": {pid: tuple(items) for pid, items in baseline.items()},
                "report": report,
                "gained": gained,  # report only: items gained at a commit (rebuilt from the rows)
                "faulted": False,  # a run raised mid-trial: no further run until posed again
                "since": (),  # the units admitted since the last commit: the trial
                "trial_reads": [],  # report only: held items lost at each admit of the trial
                "full": False,  # the read before a commit: the limited check reads everything
                "refused": 0,  # retention-refused trials in the current run
                "in_a_row": 0,  # of those, since the run's last commit
            }

        def counted(n):
            # guard 4's taught form (D2): a reported count is never coerced into the spend row (a plain
            # list evaluated nothing it can report). r2 (lens A 7): the refusal leaves one row
            out = source(n)
            if isinstance(out, tuple) and len(out) > 1:
                evals = out[1]
                if isinstance(evals, bool) or not isinstance(evals, int) or evals < 0:
                    ledger.record_event(
                        {"kind": COUNT_KIND, "problem_id": problem_id, "reported": repr(evals)}
                    )
                    raise TaughtRefused(
                        f"guard 4, problem {problem_id!r}: the source reported {evals!r} "
                        "evaluations; a count is a non-negative int"
                    )
            return out

        def admit(*args, **kwargs):
            self._require_open()
            closed = self.taught_closed(problem_id)
            if closed is not None:
                raise TaughtRefused(closed)
            if any(not getattr(u, "cell", "") for u in args[0]):
                why = _held_fillers(ledger, problem_id, held)  # one may be solved since the pose
                if why is not None:
                    raise TaughtRefused(why)
            if problem_id in self._held:
                self._backstop(learner, problem_id, args[0])  # before the ticket and any birth row
            out = None if admission is None else admission(*args, **kwargs)
            if out is not None:
                # the label gate's percept path (D1): the caller's labels gated HERE, under the
                # grower's own resolver; the learner spends this ticket, the caller's is dropped
                labels = list(out[0])
                ticket = require_admissible(
                    labels,
                    resolve_problem=lambda pid: pid == problem_id,
                    known_unit=ledger.known_unit,
                )
                out = labels, ticket
            if problem_id in self._held:
                learner.trial_open()  # the trial opens before the learner's admit
            return out

        built = GrowthLoop(
            learner,
            problem_id,
            ledger,
            counted,
            entry["batch"],
            admission=admit,
            after_admit=self._guard_taught,
            after_attempt=self._guard_retention if held else None,
            **loop,
        )
        if hasattr(learner, "held_read") and hasattr(learner, "held_digest"):
            built.on_solve = self._solve_snapshot
        if held:
            built.before_attempt = self._open_trial
            if hasattr(learner, "saved_reads"):
                built.before_end = lambda: learner.saved_reads(False)
            built.terminal_report = lambda: {"concurrent_discards": self._concurrent(problem_id)}
            inner = built.run

            def run():  # B 17:38Z: the per-run count and the disposition row live in Grower.run
                if self._running != problem_id:
                    raise TaughtRefused(
                        f"problem {problem_id!r} holds solved problems: its loop runs through "
                        "Grower.run, never directly"
                    )
                return inner()

            built.run = run
        self.pose(built)
        if not rows:
            row = {"kind": POSE_KIND, "problem_id": problem_id, **entry}
            if held:
                row["held"] = baseline
                row["held_assert"] = asserted  # per held problem: is the silent check in force
                row["held_baseline_source"] = baseline_src
                row["held_no_snapshot"] = sorted(no_snapshot)  # A: named and counted
            # A+B 2026-12-06: marks a pose made by this build (a later held pose can tell a loop
            # solve that should have written a snapshot from a solve made before this build)
            row["solve_snapshot"] = built.on_solve is not None
            if built.uncounted:  # gate 10 (A+B 2026-12-06): an uncounted run's rows say so
                row["uncounted"] = True
            ledger.record_event(row)
        self.posed[problem_id] = entry
        if kept:
            batches = {}
            for r in ledger.units():
                if r["unit_id"] in kept:
                    batches.setdefault(r["batch_id"], []).append(r)
            before = {u.unit_id for u in learner.segment}
            try:
                learner.trial_take_up(list(batches.values()))
            except BaseException:  # as in `run`: the copy is dropped, never kept
                self._held[problem_id]["faulted"] = True
                learner.trial_discard()
                raise
            self._held[problem_id]["since"] = tuple(
                u for u in learner.segment if u.unit_id not in before
            )
        return built

    def solo_refusal(self, owner, problem_id):
        """Why `problem_id` may not share this brain with the problems it holds, or None."""
        from snn_data_lake.readout.posed_problem import COMBINED_BUILD_KIND
        from snn_data_lake.readout.taught_problems import GS, GS_NEW, solo_home

        ledger = self.ledger
        held = [
            *ledger.problem_ids(),
            *self.problems,
        ]  # c1dw r1 fold 2; the percept grower is no problem
        marked = [  # a group in the shared home's last block, with its mark
            pid
            for pid in ledger.problem_ids()
            if pid.startswith(f"{GS}.{GS_NEW}.")
            and ledger.ledger(pid).state == "SOLVED"
            and (actor := (owner._g9_actors or {}).get(pid)) is not None
            and "composite" in actor.factory
            and actor.reader.solved is not None
        ]
        # nor does such a group that its owner set aside: none of its answers is left to check
        gone = {p for p, note in getattr(owner, "_g9_laid_aside", {}).items() if note["on"]}
        marked += [
            r["problem_id"]
            for r in (ledger.events() if gone else ())
            if r.get("kind") == COMBINED_BUILD_KIND and r["problem_id"] in gone
        ]
        return solo_home([pid for pid in held if pid != "percept"], problem_id, marked)

    def pose_taught(
        self,
        owner,
        problem,
        *,
        factory,
        teach_schedule,
        projections,
        unit_arm,
        k,
        allowed_block=None,
        scope=None,
        feed_law=None,
        growth_fix=None,
        pick_sets=None,
        twin=None,
        **loop,
    ):
        """One-grower T6b, the owner-binding line: pose `problem` on the Brain `owner` whose grower this is.
        Binds the REAL owner actor through the existing door (`CanonicalGrowthAdapter.for_brain`) and builds
        the loop on the grower's ledger with the adapter's own trace-trained source. After a restart the
        caller poses again with the SAME factory, arm and k (a differing one is refused) and the loop
        resumes from the ledger's rows. Refused on the LIVE home (`_refuse_live_home`) until the owner's
        yes to the whole live-lift ask of one-grower-t6-fold-1205.md sections 13 and 15 (the retention
        read, the Brain retire op, the row kinds, the boot-time guard, ...; DESIGN-1221 r2, lens A 2).
        `allowed_block` (G10 N39 B2) is the seed block the factory seed is checked against, handed on
        to `for_brain`; omitted, it is G3's SEED_BLOCK. `twin` (G10 13a) = {"labels", "units"}: growth
        reads these labels and stops at that many units (`twin_source`); its schedule is the caller's."""
        from snn_data_lake.growth.growth_loop import (
            CONFIRM_PROBLEMS,
            FLAT_SHARED_RULE,
            MEMORY_GROWTH_PROBLEMS,
            SEED_BLOCK,
            BackGrowthAdapter,
            CanonicalGrowthAdapter,
            ConfirmGrowthAdapter,
            ExamGrowthAdapter,
            GeneratedGrowthAdapter,
            MemoryGrowthAdapter,
            ScorerSchedule,
            ServedGrowthAdapter,
        )

        if self.percept is None or getattr(owner, "grower", None) is not self:
            raise AdmissionRefused("a taught problem is posed on the Brain whose grower this is")
        ledger = self.ledger
        if ledger is None:
            raise AdmissionRefused("a grower with no ledger holds no taught problem")
        if problem.id in self.problems:
            raise AdmissionRefused(f"problem {problem.id!r} is already held by the grower")
        from snn_data_lake.readout.taught_problems import (
            BACK_PROBLEMS,
            EXAM_PROBLEMS,
            GS_FIT_EPOCHS,
            GS_PROBLEMS,
        )

        why = self.solo_refusal(owner, problem.id)
        if why is not None:
            raise AdmissionRefused(why)
        self._refuse_live_home()
        why = _held_lessons_refusal(ledger, owner, problem, growth_fix, loop.get("held"))
        if why is not None:
            raise AdmissionRefused(why)
        before = ledger.values
        if before is not None and before != taught_values():
            raise AdmissionRefused(
                f"the grower's ledger already holds other budget values: {ledger.values}"
            )
        self._require_open()
        if loop.get("diagnosis", True) and loop.get("uncounted") is not True:
            # gate 10 (A+B 2026-12-06), before the owner binding: GrowthLoop refuses it too
            raise LedgerError(
                "GATE10_REFUSED: a canonical-adapter run with diagnosis on certifies the chat "
                "learner, not the taught learner; only a run marked uncounted=True may run"
            )
        fit = growth_fix.get("fit_epochs") if type(growth_fix) is dict else None
        if fit is not None and fit != loop.get("epochs"):  # before the binding, so nothing is held
            raise AdmissionRefused(f"EXAM_FIT: fit_epochs {fit!r} is one attempt's epochs")
        if (
            fit is None and ledger.flat_rule() == FLAT_SHARED_RULE
        ):  # amendment (p) 3, before the binding
            raise AdmissionRefused(f"SHARED_NO_EXAM: {problem.id!r} is posed only with an exam (p)")
        if fit is not None and loop.get("held") and problem.id not in GS_PROBLEMS:
            raise AdmissionRefused("EXAM_HELD: exam.v1 is posed without held=")
        if problem.id in GS_PROBLEMS and scope != {"train": [problem.id], "served": []}:
            raise AdmissionRefused(f"SHARED_SCOPE: {problem.id!r} is posed for itself alone")
        if problem.id in GS_PROBLEMS and fit != GS_FIT_EPOCHS:  # (p) 7: its limit counts these fits
            raise AdmissionRefused(
                f"SHARED_FIT: {problem.id!r}: one attempt is {GS_FIT_EPOCHS} epochs"
            )
        if fit is not None and loop.get("fixed_schedule"):  # a passed exam ends nothing there, and
            # leaves fewer than EXAM_TRIES failures before the next batch: EXAM_NO_FAILURE mid-run
            raise AdmissionRefused("EXAM_FIXED_SCHEDULE: exam.v1 is posed without fixed_schedule")
        served = type(teach_schedule) is ScorerSchedule  # G3 (m): a sealed sitting's pose
        if served:
            if loop.get("held"):
                raise AdmissionRefused("SERVED: no held problems on a served sitting ((m) r4 R1')")
            if problem.id in ledger.problem_ids():
                raise AdmissionRefused(
                    f"SERVED: {problem.id!r} was already run on this home ((n) N9: refused)"
                )
            loop["n_codes"], loop["served"] = teach_schedule.n_codes, True  # never the items
        else:
            loop.setdefault("n_codes", problem.n_teach_codes(factory["seed"]))
        # ruling S (A+B 2026-12-06 05:52Z): the projection table covers the problem's LIFETIME births,
        # refusals included. Ordinals are spent like ids, never reused (ruling (b)); every birth is
        # charged by a spend row before any trial op, and the row stands for a refused or concurrent
        # trial and across a crash; a budget admits a batch only while spend + batch <= budget
        # (growth_stop.py should_grow_problem); a taught problem draws at most k_max budgets. So
        #   lifetime births <= k_max * batch * floor(budget / batch)
        # and a table short of that is refused here, before the binding; an ordinal past it still
        # refuses loudly at the admit (G9_PROJECTION_REQUIRED). The hash-derived projection that
        # retires this table is an owed design row (before any live Brain use of the fork).
        values, batch = taught_values(), unit_batch(unit_arm, k)
        presize = loop.get("presize")
        for r in ledger.events():  # a problem's lifetime runs at its FIRST pose's batch; a re-pose
            if r.get("kind") == POSE_KIND and r.get("problem_id") == problem.id:  # naming another
                batch = r["batch"]  # arm or k is refused by pose_arm with its own reason
        budget = ledger.budget_for(problem.id, loop["n_codes"], values)
        bound = values.k_max * batch * int(budget // batch)
        if presize is not None and (
            type(presize) is not int or presize <= 0 or presize % batch or presize > bound
        ):  # before the owner binding (reviewer D 2026-12-17): a bad presize binds nothing
            raise AdmissionRefused(
                f"G9_PRESIZE_INVALID: presize {presize!r} must be a positive whole number of batches "
                f"of {batch}, at most the lifetime bound {bound}"
            )
        short = [i for i in range(bound) if str(i) not in projections]
        if short:
            raise AdmissionRefused(
                f"G9_PROJECTION_TABLE_SHORT: problem {problem.id!r} may admit {bound} units in its "
                f"lifetime (k_max {values.k_max} x batch {batch} x floor(budget {budget} / {batch})); "
                f"the table lacks ordinals {short[:3]}{'...' if len(short) > 3 else ''}"
            )
        # F5 lift (route c, condition 4): Dale by ordinal is fixed by the LIFETIME batch, so a law block
        # naming another batch or problem is refused here, before the binding and any birth
        if feed_law is not None and (
            type(feed_law) is not dict
            or feed_law.get("batch") != batch
            or feed_law.get("problem_id") != problem.id
        ):
            raise AdmissionRefused(
                f"FEED_LAW_BATCH: problem {problem.id!r} grows in batches of {batch}; the law block "
                f"names {feed_law.get('problem_id') if type(feed_law) is dict else feed_law!r} "
                f"batch {feed_law.get('batch') if type(feed_law) is dict else None}"
            )
        # G3 amendment (l): a generated id binds through the generated adapter (its own identity check)
        kind = (
            ServedGrowthAdapter
            if served
            else GeneratedGrowthAdapter
            if getattr(problem, "kind", None) == "gen"
            else ConfirmGrowthAdapter  # G3 growth confirmation: its own closed list
            if problem.id in CONFIRM_PROBLEMS
            else ExamGrowthAdapter  # posed under exam.v1: gf and gs, closed lists
            if problem.id in EXAM_PROBLEMS
            else MemoryGrowthAdapter  # G3 memory units: its own closed list
            if problem.id in MEMORY_GROWTH_PROBLEMS
            else BackGrowthAdapter  # G9's return arms: its own closed list
            if problem.id in BACK_PROBLEMS
            else CanonicalGrowthAdapter
        )
        adapter = kind.for_brain(
            owner,
            problem,
            factory=factory,
            teach_schedule=teach_schedule,
            projections=projections,
            allowed_block=SEED_BLOCK if allowed_block is None else allowed_block,
            **({} if scope is None else {"scope": scope}),
            # reviewer D2: the law's batch is pinned at the bind to this lifetime batch too
            **({} if feed_law is None else {"feed_law": feed_law, "lifetime_batch": batch}),
            **({} if growth_fix is None else {"growth_fix": growth_fix}),
            **({} if pick_sets is None else {"pick_sets": pick_sets}),
        )
        loop.setdefault("resolve_problem", lambda pid: pid == problem.id)
        ledger.values = taught_values()  # after the owner binding: a refused binding sets nothing
        try:
            source = (
                adapter.grown_source(ledger)
                if twin is None
                else adapter.twin_source(ledger, **twin)
            )
            return self.pose_arm(
                adapter,
                problem.id,
                source,
                unit_arm=unit_arm,
                k=k,
                let_go=[
                    p for p, note in getattr(owner, "_g9_laid_aside", {}).items() if note["on"]
                ],
                **loop,
            )
        except Exception:
            ledger.values = before
            raise

    # ---- one-grower T6c piece A: the taught guard 2 and the one growth count ----
    def _taught_mismatch(self, problem_id, segment, trial=()):
        """None, or why `segment` (the learner's grown units for `problem_id`) disagrees with the ledger.
        Only the birth fields that never change after admission are compared (`TAUGHT_BIRTH_FIELDS`),
        exact on the stored bytes; `threshold`, `out` and `active` may move after birth. A unit with a
        `unit_retire` row must be inactive or absent; every other born unit must be in the segment, but
        for those of a `trial` that is taken up again."""
        ledger = self.ledger
        born = {r["unit_id"]: r for r in ledger.units() if r["problem_id"] == problem_id}
        retired = {
            r["unit_id"]
            for r in ledger.events()
            if r.get("kind") == "unit_retire" and r.get("problem_id") == problem_id
        }
        seen = set()
        for unit in segment:
            row = born.get(unit.unit_id)
            if row is None:
                return f"unit {unit.unit_id} is in the segment with no birth row"
            if unit.unit_id in seen:
                return f"unit {unit.unit_id} is in the segment twice"
            seen.add(unit.unit_id)
            if any(f not in row for f in TAUGHT_BIRTH_FIELDS):
                return (
                    f"unit {unit.unit_id}: its birth row lacks a compared field (older row format)"
                )
            if _birth_bytes(_unit_fields(unit)) != _birth_bytes(row):
                return f"unit {unit.unit_id} differs from its birth row"
            if unit.unit_id in retired and unit.active:
                return f"unit {unit.unit_id} is retired in the ledger and active in the segment"
        missing = sorted(set(born) - retired - seen - set(trial))
        return f"born units {missing} are not in the segment" if missing else None

    def _guard_taught(self, loop, units, before):
        """Taught guard 2, right after the learner's admit: the learner's segment must agree with the
        ledger, and be the segment before plus exactly this batch. On a mismatch, where the learner can
        restore a segment (`_install`) the batch comes OUT: the segment is put back, `unit_retire` rows
        are written for the batch so ledger and learner agree, one `taught_refusal` row names the reason
        and the problem takes no further batch. Where it cannot (the Brain's adapter), or where its
        restore does not give back exactly the pre-batch segment (a batch unit still held, or a unit
        left that links to one: the closed-mask rule; DESIGN-1221 D4 and r2; or a pre-batch unit
        changed), NO retire row is written (it would be false): the refusal row says `rolled_back:
        false` (and `restored: true` when the restore ran; its reason names each cause that holds and
        the changed pre-batch units, r3) and taught growth closes on the whole grower; the home is VOID. Both are read back
        from the ledger (`taught_closed`).
        The ticket is spent and the batch's spend row STANDS (births are immortal: the budget was
        paid). Raises TaughtRefused (an AdmissionRefused and a LedgerError)."""
        pid = loop.problem_id
        after, old = tuple(loop.learner.segment), {u.unit_id for u in before}
        why = self._taught_mismatch(pid, after)
        if why is None and sorted(u.unit_id for u in after if u.unit_id not in old) != sorted(
            u.unit_id for u in units
        ):
            why = "the segment did not grow by exactly the admitted batch"
        if why is None and [u for u in after if u.unit_id in old] != list(before):
            why = "an incumbent unit changed during the admission"
        if why is None:
            if pid in self._held:  # under trial: the read here is REPORT ONLY (binding at commit)
                held = self._held[pid]
                held["since"] = (*held["since"], *units)
                held["trial_reads"].append(self._retention_loss(pid))
            return
        restore = getattr(loop.learner, "_install", None)
        rolled_back, fields = restore is not None, {}
        if rolled_back:
            restore(before)
            # D4 and r2 (lens A 1): the batch is out only if the restore gave back exactly the
            # pre-batch segment, no batch unit held and no unit reading one (the closed-mask rule)
            now = tuple(loop.learner.segment)
            batch = [u.unit_id for u in units]
            still, readers = _left_behind(now, batch)
            if still or readers or now != tuple(before):
                # r3 (lens A A9): name each cause only when it holds, and the pre-batch units changed
                was, got = {u.unit_id: u for u in before}, {u.unit_id: u for u in now}
                skip = {*batch, *readers}
                changed = sorted(i for i in {*was, *got} - skip if was.get(i) != got.get(i))
                causes = [
                    f"batch units still held {still}" if still else "",
                    f"closed-mask rule: units {readers} link to the batch" if readers else "",
                    f"pre-batch units changed {changed}" if changed else "",
                ]
                causes = [c for c in causes if c] or ["the pre-batch segment's order changed"]
                why = f"{why}; restored, but not to the pre-batch segment: {'; '.join(causes)}"
                rolled_back, fields = False, {"restored": True}  # r2 (lens A 3): the restore ran
        self._refuse_taught(pid, units, why, rolled_back, "taught guard 2", **fields)

    def _backstop(self, learner, pid, units):
        """The grower's own admission assertion (section 32 point 5): EVERY unit of EVERY batch
        against EVERY held text, by the learner's one `crosses` test (the source wrapper calls the
        same one). A memory unit is judged once, on the held problem's whole lessons (`text` None in
        its row): its spike depends on the turns before. A fire means a source let a crossing unit
        through: one durable row names the unit and the admission is refused before any ticket or
        birth row."""
        hook = getattr(learner, "birth_extra", None)  # G3 O4: the scope this batch is stamped with
        stamp = hook(units) if hook is not None else None
        for other, held in self._held[pid]["held"].items():
            texts = [*enumerate(held.texts), (None, None)] if held.assert_silent else ()
            for k, text in texts:
                for unit in units:
                    if bool(unit.cell) != (k is None):
                        continue
                    # a stamp without a scope (a feed law's) leaves the unit heard by all
                    scope = None if stamp is None else stamp[unit.unit_id].get("scope")
                    if scope is not None and other not in scope:
                        # the unit's feed cannot reach `other` (scoped_feed); counted, never silent
                        n = self._held[pid].get("backstop_scope_skips", 0)
                        self._held[pid]["backstop_scope_skips"] = n + 1
                        continue
                    if (
                        learner.crosses_lessons(unit, other)
                        if unit.cell
                        else learner.crosses(unit, text)
                    ):
                        self.ledger.record_event(
                            {
                                "kind": BACKSTOP_KIND,
                                "problem_id": pid,
                                "unit_id": int(unit.unit_id),
                                "held": other,
                                "text": k,
                            }
                        )
                        raise TaughtRefused(
                            f"problem {pid!r}: unit {unit.unit_id} crosses on held problem "
                            f"{other!r}'s {'lessons' if k is None else f'text {k}'} "
                            "(the grower's backstop)"
                        )

    def _refuse_taught(self, pid, units, why, rolled_back, name, **fields):
        """The one writer of a taught refusal. The refusal row FIRST: a crash before the retire rows
        then leaves the problem closed and the restart compare failing closed (born units neither
        retired nor in the segment). Retire rows are written only when the units are really out."""
        ledger = self.ledger
        ledger.record_event(
            {
                "kind": REFUSAL_KIND,
                "problem_id": pid,
                "unit_ids": [int(u.unit_id) for u in units],
                "reason": why,
                "rolled_back": rolled_back,
                **fields,
            }
        )
        if rolled_back:
            for unit in units:  # true rows only: the units are really out
                ledger.record_event(
                    {
                        "kind": "unit_retire",
                        "problem_id": pid,
                        "unit_id": int(unit.unit_id),
                        "reason": name,
                    }
                )
        raise TaughtRefused(f"{name}, problem {pid!r}: {why}")

    # ---- the binding retention read (record section 18, decided lines 4-6) ----
    def _held_now(self, pid):
        # the fork's current state: the trial when open
        state, held = _held_state(self.problems[pid].learner), self._held[pid]["held"]
        many = getattr(state, "held_items_many", None)
        now = {}
        if many is not None:
            now = many([h.item for h in held.values() if h.item], self._held[pid]["full"])
        return {
            other: now[h.item[0]]
            if h.item and h.item[0] in now
            else tuple(bool(x) for x in h.read(state))
            for other, h in held.items()
        }

    def _retention_loss(self, pid):
        """None, or which held items (right at the pose's baseline) the current state (the trial,
        when one is open) reads wrong. Item by item, never a net count: one item lost and another
        gained is a loss. The read is left in the pose's record as `now`."""
        held = self._held.get(pid)
        if held is None:
            return None
        lost, held["now"] = {}, self._held_now(pid)
        for other, now in held["now"].items():
            gone = [
                i for i, (was, is_) in enumerate(zip(held["baseline"][other], now)) if was > is_
            ]
            if len(now) != len(held["baseline"][other]) or gone:
                lost[other] = gone
        return lost or None

    def snapshot_off_loop_solve(self, learner, problem_id):
        """The solve snapshot for a problem solved OFF the loop (the retention fresh-block driver's held
        problem, solved by `attempt` as its plan says): the caller writes it right after the solving
        attempt returns True, before any other step. Same row and read as a loop solve, with
        `route: "off-loop attempt"`. Refused on the live home; refused if the arm's last attempt is
        not a solve."""
        self._refuse_live_home()
        if not (getattr(learner, "attempts", None) and learner.attempts[-1].get("solved")):
            raise AdmissionRefused(
                f"problem {problem_id!r}: an off-loop snapshot follows a solving attempt only"
            )
        # A+B 2026-12-06: the learner must still be in the state it had at the end of that attempt
        if learner.attempts[-1].get("digest") != learner.held_digest():
            raise AdmissionRefused(
                f"problem {problem_id!r}: the learner changed since its solving attempt; the "
                "snapshot is taken at the solve or not at all"
            )
        self._solve_snapshot(
            SimpleNamespace(learner=learner, problem_id=problem_id), "off-loop attempt"
        )

    def _solve_snapshot(self, loop, route="loop"):
        """A+B 2026-12-06: at a solve, before the attempt row, write the per-item read of the problem's
        taught items (the held read path, learning off) with the reader and the learner digest. The
        digest is taken before and after the read: a read that moved the learner raises."""
        learner = loop.learner
        before = learner.held_digest()
        items = [bool(x) for x in learner.held_read()]
        if learner.held_digest() != before:
            raise RuntimeError("the solve snapshot's read changed the learner")
        self.ledger.record_event(
            {
                "kind": SOLVE_SNAPSHOT_KIND,
                "problem_id": loop.problem_id,
                "items": items,
                # A 2026-12-06 02:59Z: until H merges, a posed solve can rest on a WARM validation
                # read while this read is cold, so a solve can carry items read false: count them
                "items_false": items.count(False),
                "reader": SOLVE_SNAPSHOT_READER,
                "digest": before,
                "route": route,
                "max_abs_out": _max_abs_out(learner),
            }
        )

    def _solve_snapshots(self):
        """{problem id: items}: per item, the OR of EVERY solve snapshot of the problem (B, 2026-12-06):
        a later solve with fewer items right never lowers the baseline, so its loss is refused at the
        next pose, never quietly accepted. NO reset: on a taught problem `unit_retire` rows are written
        only for trial units that were refused, rolled back or left unfinished, never committed and so
        in no snapshot (B 01:07Z). A retire of COMMITTED units, once built, resets by its own row kind."""
        out = {}
        for r in self.ledger.events():
            kind, pid = r.get("kind"), r.get("problem_id")
            if kind == SOLVE_SNAPSHOT_KIND:
                items, was = tuple(r["items"]), out.get(pid)
                if was is not None and len(was) != len(items):
                    raise TaughtRefused(
                        f"problem {pid!r}: solve snapshots of {len(was)} and {len(items)} items"
                    )
                out[pid] = items if was is None else tuple(a or b for a, b in zip(was, items))
        return out

    def _snapshot_fault(self, pid):
        """None, or why a SOLVED held problem with no snapshot is a fault (A): it was posed by this
        build on this ledger (its pose row carries `solve_snapshot`), so its loop solve should have
        written one. A pose before this build, or a problem solved off the loop, is not a fault."""
        pose = None
        for r in self.ledger.events():
            if r.get("kind") == POSE_KIND and r.get("problem_id") == pid:
                pose = r
        if pose is None or "solve_snapshot" not in pose:
            return None
        if self.ledger.ledger(pid).state != "SOLVED":
            return None
        if not pose["solve_snapshot"]:
            return "was solved on the loop by a learner that writes no solve snapshot"
        return "was solved on the loop and its solve snapshot is missing"

    def _guard_retention(self, loop, epochs, solved):
        """The COMMIT (record sections 22, 24, 32 and 34; A+B signed): called after every attempt's
        teaching, before its attempt row. A batch and its teaching are a TRIAL, run on the fork's
        copy; the committed learner is never written before the commit. The trial is committed if
        the item-by-item read of every held problem ON THE TRIAL shows zero loss against the pose's
        baseline (guard 2 already ran at the admit). There is NO progress gate. Order: the fork's
        own check, then the commit row (the caller's reads of the new problem and the held items
        gained and gained-then-lost, all REPORT ONLY), then the state goes in. Returns True.

        A refused commit is an ordinary failed trial: the copy is dropped, one `taught_trial_refused`
        row records the reason and the attempt's epoch cap (no attempt row), the trial's units get
        `unit_retire` rows, their spend row stands, the problem STAYS OPEN. Returns False.

        VOID (`rolled_back: false`, the whole grower closes): the committed learner changed during
        the trial, the commit pass failed partway, or after the discard the learner still holds a
        trial unit or a unit that links to one (the closed-mask rule; DESIGN-1221 D4 and r2): that
        row carries the trial's own reason and `lost`, and is written before any trial or retire row.
        On the posed path a latched binding makes the segment read after the discard raise before
        the trial row; the next pose's `_finish_trials` writes the rows (an unfinished trial). A
        trial that wrote outside what a trial may write (the committed learner untouched) is dropped
        like a refused one and RAISES; it is not counted toward amendment (i)'s stop."""
        from snn_data_lake.readout.saved_reads import SavedReadsMissed

        pid, held, learner = loop.problem_id, self._held[loop.problem_id], loop.learner
        units = held["since"]
        fault = learner.trial_fault()
        if fault is not None and fault[0] == "committed":
            learner.trial_discard()
            self._refuse_taught(pid, units, f"trial fork: {fault[1]}", False, "taught trial fork")
        # row G11, rule 3 (f): everything before a solve, and before a commit if anything but a lesson
        # happened since the last full read; a run that ends reads the rest (`before_end`)
        held["full"] = True if solved else "commit"
        try:
            lost = None if fault is not None else self._retention_loss(pid)
        finally:
            held["full"] = False
        if fault is None and lost is None:
            gained, gone = {}, {}
            for other, now in held.pop("now").items():  # the read just judged
                was, seen = held["baseline"][other], held["gained"][other]
                gone[other] = sorted(i for i in seen if not now[i])
                seen |= {i for i, ok in enumerate(now) if ok and not was[i]}
                gained[other] = sorted(i for i in seen if now[i])
            body = {
                "problem_id": pid,
                "unit_ids": [int(u.unit_id) for u in units],
                "epochs": int(epochs),
                "solved": bool(solved),
                "report": dict(held["report"]()),
                "held_gained": gained,
                "held_gained_then_lost": gone,
            }
            # report only, on the row and not in the close body (the door pins its fields)
            out = _max_abs_out(learner)
            row = {"max_abs_out": out}
            # G3 O4 (lens R5): persisted, row-only. Meaning: skips counted since THIS pose in THIS
            # process (the trials refused before this commit included); last row wins, never sum
            # rows; a pose that ends without a commit writes none, and a restart starts at zero
            if "backstop_scope_skips" in held:
                row["backstop_scope_skips"] = held["backstop_scope_skips"]
            if getattr(learner, "TRIAL_CLOSE_FIRST", False):
                # POSED order (dated t6 amendment 2026-12-06): the bracket close carries this body
                # and goes in first; the row follows. A failed bracket leaves the state out and the
                # home latched: VOID. A row with no equal closed bracket is never written (R-CLOSE-BODY)
                try:
                    learner.trial_commit(body)
                except SavedReadsMissed:  # no verdict on the batch: a crash, the latch is closed
                    raise
                except Exception as exc:
                    # C 2026-12-06: the door re-checks under its lock and may DISCARD at the commit
                    # (a chat turn landed after our trial_fault): that is the trial/concurrent
                    # outcome, never a refusal that would latch taught growth
                    fault = _door_discard(exc)
                    if fault is None:
                        self._refuse_taught(
                            pid, units, f"commit bracket failed: {exc}", False, "taught commit"
                        )
                if fault is None:
                    if not learner.closed_commit(body):
                        self._refuse_taught(
                            pid,
                            units,
                            "no closed bracket carries the commit body",
                            False,
                            "taught commit",
                        )
                    self.ledger.record_event({"kind": COMMIT_KIND, **body, **row})
                    if hasattr(learner, "saved_reads"):
                        learner.saved_reads(True)
            else:
                self.ledger.record_event({"kind": COMMIT_KIND, **body, **row})
                try:
                    learner.trial_commit()
                except Exception as exc:  # the row says committed and the state is not in: VOID
                    self._refuse_taught(
                        pid, units, f"commit pass failed: {exc}", False, "taught commit"
                    )
            if fault is None:
                held.update(since=(), trial_reads=[], in_a_row=0)
                return True
        by = (getattr(learner, "last_check", None) or {}).get("taught_by")
        if fault is None and by is not None:  # the training core: its lessons are repeated first
            learner.trial_recheck()
        learner.trial_discard()
        if fault is not None:
            why, lost_rows = f"trial fork: {fault[1]}", {}
        else:
            why = "retention: held items lost " + ", ".join(
                f"{other!r} {items}" for other, items in sorted(lost.items())
            )
            lost_rows = {other: list(items) for other, items in lost.items()}
        # D4 and r2 (lens A 1, B 3): the trial's units must be OUT and nothing the learner holds may
        # read one; else no trial or retire row is true, and the VOID row (the trial's own reason and
        # `lost` first) is written before any of them
        still, readers = _left_behind(tuple(learner.segment), [u.unit_id for u in units])
        if still or readers:
            self._refuse_taught(
                pid,
                units,
                f"{why}; after the discard the learner holds trial units {still}, closed-mask "
                f"rule: units {readers} link to the trial's units",
                False,
                "taught trial retire",
                lost=lost_rows,
            )
        ledger = self.ledger
        ledger.record_event(
            {
                "kind": TRIAL_KIND,
                "problem_id": pid,
                "unit_ids": [int(u.unit_id) for u in units],
                "reason": why,
                "lost": lost_rows,
                "teaching_undone": True,
                "epochs": int(epochs),
                **({"concurrent": True} if fault is not None and fault[0] == "concurrent" else {}),
                **({} if by is None else {"taught_by": by}),
            }
        )
        for unit in units:
            ledger.record_event(
                {
                    "kind": "unit_retire",
                    "problem_id": pid,
                    "unit_id": int(unit.unit_id),
                    "reason": "taught trial refused",
                }
            )
        held.update(since=(), trial_reads=[])
        if fault is not None and fault[0] == "concurrent":
            # door round 2 (2026-12-06 05:27Z): the committed slice moved by a legitimate journaled
            # append, or the pool's structure changed: dropped, the problem stays open and may
            # retry; not a retention refusal, so it does not count toward amendment (i)'s stop
            return False
        if fault is not None:
            raise TaughtRefused(f"problem {pid!r}: {why}; the trial was dropped")
        held.update(refused=held["refused"] + 1, in_a_row=held["in_a_row"] + 1)
        if held["in_a_row"] >= REFUSED_IN_A_ROW:
            loop.stop = True  # the run ends paused; `run` writes the disposition row
        return False

    def _concurrent(self, problem_id):
        """Concurrent discards of `problem_id` over its lifetime (its `concurrent` trial rows)."""
        return sum(
            1
            for r in self.ledger.events()
            if r.get("kind") == TRIAL_KIND
            and r.get("problem_id") == problem_id
            and r.get("concurrent")
        )

    def _open_trial(self, loop):
        loop.learner.trial_open()

    def _recover_commit_rows(self, problem_id, learner):
        """Posed path, crash between the bracket close and the grower's commit row (fork r1 3.4 / 3.6,
        dated t6 amendment 2026-12-06): every closed bracket's commit body with no equal
        `taught_commit` row is written as that row, in journal order, BEFORE `_finish_trials` (whose
        unfinished-trial rule would otherwise retire committed units). A learner with no closed
        brackets (the arm path) is untouched. Recovery runs at the problem's next pose, not at boot:
        no reader between a boot and that pose needs the commit row (the goal-store reconcile needs
        only spend coverage; B, 2026-12-06)."""
        closed = getattr(learner, "closed_commits", None)
        if closed is None or not getattr(learner, "TRIAL_CLOSE_FIRST", False):
            return
        have = [
            # row-only fields stripped: a recovered row matches its body (written once, never
            # again); a recovered row carries no max_abs_out (the state at the close is not kept)
            {k: v for k, v in r.items() if k not in ("kind", "recovered", *_ROW_ONLY)}
            for r in self.ledger.events()
            if r.get("kind") == COMMIT_KIND and r.get("problem_id") == problem_id
        ]
        for body in closed():
            if body in have:
                have.remove(body)
            else:
                self.ledger.record_event({"kind": COMMIT_KIND, **body, "recovered": True})

    def _finish_trials(self, problem_id, segment, keep=False):
        """Crash safety at a pose of a problem posed with held problems (its pose row carries `held`).
        (a) Births with no `taught_commit` and no `taught_trial_refused` row after them are an
        UNFINISHED trial (a crash between an admit and its commit): one trial row is written for them
        and they are retired, so the problem comes back at its last commit. (b) A refused trial whose
        retire rows were cut short gets them finished from the row's own unit ids. Either way the
        units must already be OUT of the learner, and no unit it holds may link to one (the
        closed-mask rule, DESIGN-1221 D4): a learner breaking either is refused (the caller restores the
        last committed state first; no row is written). `keep`: (a) writes nothing and the units are
        returned, to be taken up again."""
        ledger = self.ledger
        retired, pending, refused, posed = set(), [], [], False
        for row in ledger.rows():
            if row.get("problem_id") != problem_id:
                continue
            kind = row.get("kind")
            if kind == POSE_KIND:
                posed, pending = "held" in row, []
            elif kind == HELD_ADDED_KIND:  # births before it were not trials of a held pose
                posed, pending = True, []
            elif kind == "unit":
                pending.append(row["unit_id"])
            elif kind == COMMIT_KIND:
                pending = []
            elif kind == TRIAL_KIND:
                pending = []
                refused.extend(row["unit_ids"])
            elif kind == "unit_retire":
                retired.add(row["unit_id"])
        if not posed:
            return ()
        unfinished = [u for u in pending if u not in retired]
        owed = [u for u in refused if u not in retired]
        still, readers = _left_behind(segment, unfinished + owed)  # D4, r2: the one helper
        if still:
            raise TaughtRefused(
                f"problem {problem_id!r}: the learner holds units of an unfinished or refused trial "
                f"{still}; restore the last committed state first"
            )
        if readers:  # D4: no retire row while the learner holds a unit that reads one
            raise TaughtRefused(
                f"problem {problem_id!r}: closed-mask rule: the learner's units {readers} link to "
                "units of an unfinished or refused trial; restore the last committed state first"
            )
        kept = ()
        if keep:
            kept, unfinished = tuple(unfinished), []
        if unfinished:
            ledger.record_event(
                {
                    "kind": TRIAL_KIND,
                    "problem_id": problem_id,
                    "unit_ids": unfinished,
                    "reason": "unfinished trial: no commit row after its births (crash)",
                    "lost": {},
                    "teaching_undone": True,
                    "epochs": None,
                }
            )
        for uid in owed + unfinished:
            ledger.record_event(
                {
                    "kind": "unit_retire",
                    "problem_id": problem_id,
                    "unit_id": int(uid),
                    "reason": "taught trial refused",
                }
            )
        return kept

    def _finish_blocked(self, problem_id):
        """Crash safety for the disposition row (A 17:38Z): it is written after the pause row, so a
        crash between the two leaves a run that ended on a retention-refused trial with no
        `taught_blocked` row, and the problem would slip back into beta's baseline. At the next pose
        the missing row is written from the run's own trailing rows."""
        refused, last, paused = 0, None, False
        for row in self.ledger.rows():
            if row.get("problem_id") != problem_id:
                continue
            kind = row.get("kind")
            if kind == "problem" and row.get("op") == "run":
                refused, last, paused = 0, None, False
            elif kind == "problem" and row.get("op") == "state":
                paused = row.get("state") == "UNSOLVED"
            elif kind == TRIAL_KIND and str(row.get("reason", "")).startswith("retention"):
                refused, last = refused + 1, TRIAL_KIND
            elif kind in (COMMIT_KIND, BLOCKED_KIND):
                last = kind
        if last == TRIAL_KIND and paused:
            rec = self.ledger.ledger(problem_id)
            self.ledger.record_event(
                {
                    "kind": BLOCKED_KIND,
                    "problem_id": problem_id,
                    "disposition": "blocked by retention",
                    "refused_trials": refused,
                    "budget_unspent": rec.budget - rec.spend_since_teach,
                    "written_at": "next pose (the run's own row was cut short)",
                }
            )

    def blocked_by_retention(self, problem_id):
        """The END-OF-RUN disposition "blocked by retention" of the problem's LATEST run, read from
        the `taught_blocked` row and nothing else (amendment (i) line 3): True while that row is the
        problem's latest word. False during a run (also a later run: its run row follows the old
        disposition), after a commit, and after a crash-rule trial row and a pause. Whether a problem
        EVER ended blocked (beta's baseline) is the presence of the row, not this read."""
        if self._running == problem_id:
            return False  # a run row is written at the run's first journal write, not at its start
        blocked = False
        for row in self.ledger.rows():
            if row.get("problem_id") != problem_id:
                continue
            if row.get("kind") in (BLOCKED_KIND, COMMIT_KIND):
                blocked = row["kind"] == BLOCKED_KIND
            elif row.get("kind") == "problem" and row.get("op") == "run":
                blocked = False
        return blocked

    def taught_closed(self, problem_id=None):
        """None, or why taught growth is closed, read from the LEDGER (so it survives a restart): any
        `taught_refusal` row that was not rolled back closes the WHOLE grower (the learner may still
        hold units the ledger refused, or a unit that links to one; with `restored: true` its restore
        ran and did not give back the pre-batch segment, DESIGN-1221 r2: no retire row could be true,
        and the home is VOID for every instrument reading it); a rolled-back one closes its own
        problem."""
        ledger = self.ledger
        rows = (
            [] if ledger is None else [r for r in ledger.events() if r.get("kind") == REFUSAL_KIND]
        )
        for row in rows:
            if not row["rolled_back"]:
                return f"VOID home: problem {row['problem_id']!r} was refused and not rolled back"
        for row in rows:
            if row["problem_id"] == problem_id:
                return f"problem {problem_id!r} was refused by guard 2: {row['reason']}"
        return None

    def counts(self):
        """The grower's ONE growth count from its ledger: percept and taught as separate fields plus the
        sum of UNITS born; refused batches included (their births are immortal rows and their search was
        paid). Evaluations: taught only. Percept does not journal its candidate evaluations, so its field
        is None ("not journaled"), never 0, and no summed evaluation count is offered."""
        ledger = self.ledger
        out = {
            "percept": {"units": 0, "evaluations": None},
            "taught": {"units": 0, "evaluations": 0},
        }
        if ledger is not None:
            for row in ledger.units():
                out["percept" if row["problem_id"] == PERCEPT_PROBLEM else "taught"]["units"] += 1
            for pid in ledger.problem_ids():
                if pid != PERCEPT_PROBLEM:
                    out["taught"]["evaluations"] += ledger.ledger(pid).spend_evals
        out["sum"] = {
            "units": out["percept"]["units"] + out["taught"]["units"],
            "evaluations_taught_only": out["taught"]["evaluations"],
        }
        return out

    def unposed_unsettled(self):
        """Taught problems the grower does NOT hold whose ledger has an unsettled batch (births journaled,
        spend row missing: a crash, or a restart before the re-pose), each with its age in ledger rows
        since its last birth row. For the state report.

        On a grower with a percept engine (the Brain's) each row also carries `sleep_marks_since_birth`
        (one-grower-t6c-unbuilt-DESIGN-1221.md D3): the `percept_sleep` rows after that birth row, one
        per sleep begun with a ledger bound. A LOWER BOUND on the sleeps since the birth: a sleep begun
        while growth is refused writes no mark, and a lake older than the marks (1211 section 9.1) has
        none for its older sleeps. None when the lake holds no mark at all: no sleep is known, never 0.
        Percept births raise the row age, never this one. No wall time: no row carries a clock."""
        ledger = self.ledger
        if ledger is None:
            return []
        rows, out, marks = ledger.rows(), [], None
        for pid in ledger.problem_ids():
            if pid in self.problems or pid == PERCEPT_PROBLEM:
                continue
            owed = ledger.unsettled(pid)
            if owed:
                last = max(
                    i
                    for i, r in enumerate(rows)
                    if r.get("kind") == "unit" and r.get("problem_id") == pid
                )
                row = {
                    "problem_id": pid,
                    "unsettled": owed,
                    "rows_since_birth": len(rows) - 1 - last,
                }
                if self.percept is not None:
                    if marks is None:  # r2 (lens B 7): the pass runs only once a row is unsettled
                        from snn_data_lake.growth.neurogenesis_engine import SLEEP_MARK_KIND

                        marks = [i for i, r in enumerate(rows) if r.get("kind") == SLEEP_MARK_KIND]
                    row["sleep_marks_since_birth"] = (
                        sum(1 for i in marks if i > last) if marks else None
                    )
                out.append(row)
        return out

    def run(self, problem_id):
        """Run one posed taught problem's loop; the standing percept problem grows on `tick`, never here."""
        if problem_id == "percept" or problem_id not in self.problems:
            raise AdmissionRefused(f"no posed taught problem {problem_id!r}")
        closed = self.taught_closed(problem_id)
        if closed is not None:
            raise TaughtRefused(closed)
        self._require_open()
        loop = self.problems[problem_id]
        held = self._held.get(problem_id)
        if held is not None:
            if held["faulted"]:
                # A (2026-12-05 18:22Z): the raised run's trial has birth rows with no trial or
                # retire rows; they are finished at the next pose (`_finish_trials`), on a grower
                # opened over the ledger again
                raise TaughtRefused(
                    f"problem {problem_id!r}: a run raised inside a trial; pose it again (a grower "
                    "opened over the ledger) before another run"
                )
            held.update(refused=0, in_a_row=0)  # the count starts at zero in every run
        self._running = problem_id
        try:
            rec = loop.run()
        except BaseException:
            if held is not None:  # the copy is dropped, never kept
                held["faulted"] = True  # first: it must hold even if the discard raises
                loop.learner.trial_discard()
                held.update(since=(), trial_reads=[])
            raise
        finally:
            self._running = None
        if held is not None and held["in_a_row"] and rec.state == "UNSOLVED":
            # amendment (i) line 3, both cases: the early stop, and a run that ended on a refused trial
            self.ledger.record_event(
                {
                    "kind": BLOCKED_KIND,
                    "problem_id": problem_id,
                    "disposition": "blocked by retention",
                    "refused_trials": held["refused"],
                    "budget_unspent": rec.budget - rec.spend_since_teach,
                    "concurrent_discards": self._concurrent(problem_id),
                }
            )
        if loop.source_dry and rec.state == "UNSOLVED":
            # its OWN disposition (A+B 2026-12-05 17:17Z): not the plain pause, not "blocked by
            # retention"; the row carries the source's report (draws, candidates, refused) if it gave one
            self.ledger.record_event(
                {
                    "kind": DRY_KIND,
                    "problem_id": problem_id,
                    "disposition": "source exhausted",
                    **(loop.source_dry if isinstance(loop.source_dry, dict) else {}),
                    **(
                        {"concurrent_discards": self._concurrent(problem_id)}
                        if held is not None
                        else {}
                    ),
                }
            )
        return rec

    def observe(self, features, category, origin="live"):
        if self.percept is None:
            raise AdmissionRefused("a ledger-only grower has no percept engine")
        # CI0 4b: one path. A live pair keeps today's two-argument call (callers that wrap the
        # engine's observe see no change); only a replayed pair passes its origin through.
        if origin == "live":
            return self.percept.engine.observe(features, category)
        return self.percept.engine.observe(features, category, origin=origin)

    def tick(self):
        if self.percept is None:
            raise AdmissionRefused("a ledger-only grower has no percept engine")
        return self.percept.engine.tick()


def main():
    calls = []

    class _Engine:
        def observe(self, f, c, origin="live"):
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
