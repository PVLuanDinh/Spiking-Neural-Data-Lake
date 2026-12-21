# Grown cascade (option A): battery owed, 2026-12-05

Branch `claude/grown-cascade-design-1205`, stacked on PR 23 (`claude/project-thread-sc86l2`). Luan's rule (Dec 5
08:22Z): no battery runs between pieces; one final full battery. Nothing below has been run as a battery.

## What was run in the cloud (development only, not a battery)
- `tests/test_grown_cascade.py`: 25 pass (after the C + D folds). `tests/test_grown_code.py`, `test_growth_loop.py`, `test_grown_feed.py`,
  `test_batch_reconciler.py`, `test_one_grower_admission.py`, `test_one_grower_t4_sign.py`,
  `test_one_grower_t5_commit.py`, `test_one_grower_t6_pose.py`: same result as the base (39b0e1e8); the one failure,
  `test_the_refit_prune_protects_pending_candidates` (spy lacks `signs=`), fails on the base too.
- `gradient_claim_gate --assert` OK (fit_linked declared LOCAL). `dormancy_gate` OK. Module self-check OK.
- Red 8: `specs/022-unified-brain-arc/evidence/grown-cascade-cost-1205.json` (fixture population, cloud box).

## Owed to the final battery
| Item | Why |
|---|---|
| `python run_selfchecks.py` (new registration `growth.grown_cascade`) | not run in the cloud |
| full `pytest` + coverage | not run |
| `unit_label_gate` lock 3 with the new reviewed reader row `grown_cascade.py::check_wiring` | reviewers to confirm the row |
| `manifest_gate` / census | no port declared by this build; confirm no drift |
| Red 8 re-measured on Luan's machine | cloud timings are not the pinned machine |

## Owed elsewhere (not this build)
- Serialization on the posed/chat paths (reviewer D, HIGH). History: `unit_rows` first dropped `pre` silently; the
  owner (steps 6-8 thread) landed an interim refusal (59c47ca5) and pinned the unlinked bytes (9567d42d), both merged
  here. PROPOSED on this branch for the owner to review and apply: `unit_rows` writes `pre` / `depth` / `chain` only
  for a linked unit (the interim refusal replaced in the same commit; the byte pin untouched and green);
  `units_from_rows` accepts exactly the seven keys or the seven plus all three link keys (explicit empty `pre` or
  zero depth refused); links parsed by `grown_cascade.links_from_rows` and checked by `grown_cascade.check_snapshot`
  (the cascade's own checker). Note for the owner: the condition named "pre and depth"; the build also stores `chain`
  (reviewer C's O(k) fold), so all three travel together.
- Snapshot restore (reviewer D condition 6, C's watch): `check_snapshot` checks the saved state in one pass with
  `check_links(snapshot=True)`: a silenced reader may name silenced sources (a chain retired leaf first restores),
  an active reader of a silenced source is refused. Red in tests/test_g9_posed_actor.py.
- Gates that keep every linked admission refused today: `MEASURED_PLACEMENT_SOURCES` is empty (G4 Part B adds its
  source); `SILENCING_SITES` has 3 of 4 rows not enforcing.
  *(Corrected 2026-12-21, one-grower-t6c-unbuilt-DESIGN-1221.md r2: stale since PR 23 added two rows. The table now
  holds 7 rows, 3 not enforcing (`candidate_lifecycle.py::silence_units`, `growth_campaign.py::MASKED`,
  `joint_mask_search.py::_masked`); `grower.py::taught trial unit_retire` is True and the Brain's retire op is listed
  as `engine/brain.py::retire_posed_unit`, True. That is this base; G6's branch, origin/claude/project-thread-jfwspi,
  flips those three to True and adds two `g6_mask_binding.py` rows of its own.)*
- "Kept" binding: `GrowthLoop(kept=...)` takes a reader from its caller; binding it to the sleep verdict that keeps a
  unit goes with PR 31 (join at first survival) and T6.
- Silencing rule on other silencers (condition 7): `candidate_lifecycle.silence_units` (measurement copies),
  `instruments/growth_campaign.py` MASKED cell, `instruments/joint_mask_search._masked` + `save_winner` (G6, durable),
  and the percept commit / signed prune if percept units ever become link sources (today they cannot: sources are
  grown segment ids). Named to the coordinator.
- Journal fetch by unit id: owed on PRs 20/22 (piece 2), so restoring one unit's links does not read the whole journal.
- First live admission of a linked unit, first live restart on this build, the one-way door (older builds refuse rows
  carrying `pre`): Luan's own yes, one later ask.

## Folds of 2026-12-05 ~10:35Z (reviewers C + D on 1ba763cc, format owner's accept)
- `chat_grown_deposit` now takes `latencies(units, ...)` once (cascade-aware, as the read does); `latency()` refuses
  a linked unit whatever `afferents` holds unless `_cascade=True` (set only by `grown_cascade._node_latency`). Red
  through a REAL posed actor's chat context (fails on the previous code: deposit 0.0 vs 0.0118).
- Format owner's owed row is MET in this commit: that red passes a linked unit into a PosedActor, and the same test
  saves the actor (`state_dict`, JSON) and restores it in a FRESH PROCESS (subprocess), equal; an altered link weight
  in the saved file is refused there.
- `unit_rows` refuses a unit with empty `pre` but non-zero depth or chain (red); the one-saved-form test names each
  refusal and adds altered chain / altered depth.
- Birth rows with links round-trip through the real lake codec (Ledger write, fresh Ledger read).
- Single-unit callers that pass no afferents REFUSE a linked unit (fail closed) and so cannot yet carry one:
  `growth_loop.py` trace_train (the candidate before admission, unlinked by construction), `growth_campaign.py`
  :673 and :870, `column_batch.py` :109. Owed if any of them must ever evaluate linked units.
- Same-segment sources (D's medium): already enforced at admission. `GrowthLoop._grow` dry-runs `apply_unit_row`
  against `self.learner.segment`, and `check_links` refuses a source not in that segment ("unknown"; test_red2), so a
  link can only name a unit of the reader's own segment. A cross-segment source has no carried form; one would need
  its own plan.
- One-grower T6c taught guard 2 (PR 23, grower.py): `TAUGHT_BIRTH_FIELDS` omits the links, so an in-memory link change
  would pass it. Proposed to the T6c owner: compare `pre` / `depth` / `chain` when either side carries them, with a
  red. Not reachable today (no linked unit can enter the growth loop).

## Re-merge of PR 23 at ecd5588e (2026-12-05 evening)
- Merged cleanly. Taught guard 2 now compares a linked unit's `pre` / `depth` / `chain` whenever the unit or its birth
  row carries them (`grower.LINK_BIRTH_FIELDS`; unlinked bytes unchanged); red `test_taught_guard_2_compares_a_linked_units_links`.
  This discharges the "T6c taught guard 2 must compare links" row above (PR 23's sorted owed table, group 3).
- New silencing sites from PR 23 listed in `SILENCING_SITES`: percept `unit_retire` (True: percept units are never
  sources, red exists); T6c taught-trial `unit_retire` (False: retires an uncommitted trial batch; the T6c owner
  flips it with a red that no trial unit is ever kept or read from outside its trial).
  - **DISCHARGED 2026-12-21** (branch b-t6c, one-grower-t6c-unbuilt-DESIGN-1221.md D4 and its r2 lens folds): the row
    is True. Guard 2's rollback, a refused trial and an unfinished trial write no retire row while a retired unit is
    still in the learner or a unit left there links to one (`grower._left_behind`; guard 2 also needs the restore to
    give back the pre-batch segment); reds in `tests/test_one_grower_t6c_unbuilt.py`. The `kept` half rests on
    `tests/test_grown_cascade.py::test_red2_unknown_or_later_source_is_refused_never_dropped`. A new row
    `engine/brain.py::retire_posed_unit` (D5, True) lists the Brain's retire op, an unlisted site until then.
- trace_train gained `masked=` / `negatives=` (defaults keep the old behaviour; `fit_linked` matches the default path
  and its equality red still passes). If a linked candidate is ever trained with masks or negatives, `fit_linked` owes
  the same two arguments.
- Eight new ledger row kinds, FAMILIES now eight, new spend-row fields: none is read or written by the cascade; the
  birth row's link keys are unchanged. Owed: confirm at the final battery.
- Tests: cascade, grown_code, growth_loop, reconciler, posed actor and every one-grower file pass, except
  `test_the_refit_prune_protects_pending_candidates`, which fails on PR 23's own head too.

## SNDL Protocol pass (2026-12-05 ~18:20Z, Luan's 17:54Z rule; skills from claude/local-skills-1205 at 1f9034eb)
- P3 (per-method too): `method_dormancy_gate` is clean, and `dormancy_gate` is OK. Disclosed: `grown_cascade.fit_linked` and
  `draw_sources` are module functions with no production caller yet. No live source builds linked candidates; that
  is the owed linked-candidate source, which comes after the gates open (measured placement, silencing sites, kept
  binding). If those gates never open, both functions are retired (P2/P3), not parked.
- P8: every new criterion has a reachable red. Examples: the neutered link does not fire; the deposit red fails on the old code;
  the guard-2 red fails on the old code. Control: the unlinked byte identity and the k = 0 cost baseline.
- P2: one cascade evaluator (`column_latencies` is reused as the column node; there is no second evaluator), and one link
  parser (`links_from_rows`).
- Pre-mortem: the most likely failure is a silent link drop on a path nobody reads. Paths that have been checked: posed save (now
  carried), chat deposit (cascade-timed), guard 2 (compares links), reconciler (reads links). Not yet checked: the
  single-unit callers listed above (they fail closed), and the G6 mask search (with its owner, under the signed wording).

## OWED, dated 2026-12-05 23:17Z (plan reviewers A + B): assumed placement density
G4 Part B ended REFUSED, so PR 36 (head 1c1a0ef5, reaching this branch through PR 23) adopts the placement density as
ASSUMED (`placement.DENSITY_ASSUMED_PER_MM2 = 1.1e5`, `DENSITY_ASSUMED_SOURCE`), not measured. Two reds are owed on
PR 45 once PR 23 carries PR 36:
1. `DENSITY_ASSUMED_SOURCE` can never be a member of `grown_cascade.MEASURED_PLACEMENT_SOURCES` (the exact set is
   guarded; adding it goes red).
2. `check_wiring` refuses a linked admission whose positions (the unit's or a source's) carry the assumed source.
**PR 45 may not merge into anything headed for main until both reds are green.**
- **Both reds BUILT and green** (after merging PR 23 d2488cff, which carries PR 36 1c1a0ef5):
  `test_the_measured_set_is_exactly_empty_and_never_holds_an_assumed_source` (the exact set pinned empty; neither
  DENSITY_ASSUMED_SOURCE nor PLACEMENT_SOURCE in it) and
  `test_check_wiring_refuses_links_on_assumed_density_positions_even_if_the_set_is_widened` (refused on either source,
  and refused even when the measured set is widened to take it, before any write). `check_wiring` refuses those
  sources in code as well, not only in the test. The MEASURED-set rule is in g4-partb/RECORD-partb-closing-1205.md (PR 23).
- CONFIRMED by A + B at e8b117c7 (23:25Z); density adoption conditions closed. Record notes: the refusal keys on the
  exact `placement_source` tag, never a word match; ACCEPTED limit: a future assumed source under a new string is
  caught by red 1 (measured set pinned empty) and the review rule, not by the in-code check.
