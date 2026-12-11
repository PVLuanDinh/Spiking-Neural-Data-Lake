# G3 T0 re-capture after 469c7678 (wake-store rotation fix): record, 2026-12-11

Remedy ruled by reviewers A and B on 2026-12-05 (WAKE-STORE-ROTATION-READERS-1205.md section 7a);
census amendment admitted by A and B on 2026-12-11.

## What moved

- Capture: `tests/test_g3_t0_baseline.py::capture()` on the landing branch at 7a90ce9d
  (PR 14 ccd11412 merged into 223940e7), 2026-12-08 01:06-01:11 local, under the heavy-run lock.
  21 arms, exit 0.
- Old capture kept as `g3-t0-baseline-pre-469c7678-1208.json` (base 9133d11c).
- Check: `g3_t0_recapture_check.py`, output `g3-t0-recapture-469c7678-check-1208.json`, exit 0.
  It lists old and new values of every changed key on every arm.
  - Row 1: consolidation_acc is 1.0 on all 21 arms.
  - The other three listed keys moved: self_state.surprise, self_surprise_gen, reliability, under
    both state. and snap.cognition.
  - Nothing outside the view moved except the wall clock: fingerprint, grown_units,
    predict_accuracy, placement, engine_state and the bare pins are all equal.
  - Red, tested: a planted +1 on one arm's coverage_total exits 1.

## Amendment to condition 2 (A+B, 2026-12-11)

snap.derived.coverage_total and coverage_exempt move with the module count, and are judged by
`_census_delta` against git, not by this list.

`_census_delta(9133d11c)` gives total +15, reachable 0, exempt +15, dormant 0. The census moves
exactly that much on all 21 arms (354 -> 369, 84 -> 99). That +15 is a net of four declared parts:

1. 17 brain modules were added.
   - 3 are reachable: growth.goal_handle, infra.paired_statistic, readout.inseparable_problem.
   - 14 are permanent-EXEMPT measurement instruments. Each EXEMPT reason reads "a governed
     measurement instrument, not a mechanism": instruments.ci1_arms, ci1_census, ci1_driver,
     ci1_eval, ci1_ledger, ci1_preseed, ci1_store_audit, ci1_stream, ci_in_readout, g1c_real_pool,
     g1c_records, g1c_sequential, gap4_cap_printer, pool_ir.
2. 2 modules were reclassified from reachable to exempt (`_RECLASSIFIED_REACHABLE_TO_EXEMPT`):
   - instruments.paired_contrast, GAP7 commit 2 (the statistic moved to infra.paired_statistic);
   - instruments.report_order_probe, GAP7 commit 3 (`_t081_top_margin` moved to
     engine.report_channel).
3. 2 modules were deleted, each with a `_RETIRED` row:
   - gates.native_ratchet (counted total and exempt), retired by the owner on 2026-12-02;
   - instruments.neuronal_avalanches (counted total and reachable), merged into
     reservoir.criticality_regulator (GAP7 commit 10).
4. Sum: total 17 - 2 = 15. Reachable 3 - 2 - 1 = 0. Exempt 14 + 2 - 1 = 15. Dormant 0.

Coverage fact (report only): the 14 new exempt modules plus 2 reclassified rows are 15 more
exempt modules net; that is a coverage fact, not a regression. Net reachable coverage is 0,
because 3 gains are offset by 2 moved to exempt and 1 merged away.

## Base reset

The census base is now the new capture's base, 7a90ce9d, so these 15 stop showing in the T0
census comparison. The two reclassification rows predate it, so `_census_delta` now applies a row
only when the base has no EXEMPT row for that module (2026-12-11 fix in tests/test_grower.py; without
it, both rows double-counted from the new base and the live census read reachable -2, exempt +2).

## Reds

- `test_deletion_missing_from_retired_reds_the_census_delta`: from base 9133d11c, the delta is
  exactly +15/0/+15/0; with the native_ratchet `_RETIRED` row removed, `_census_delta` fails
  ("no _RETIRED row").
- Existing: `test_registered_module_outside_the_derivation_reds_the_census` and
  `test_coverage_drift_without_a_registry_change_reds_the_census`, green on the new base.

## Owed (condition 5)

A row in the G3 plan, dated, naming both reviewers. Draft for A and B:

> 2026-12-11 (pre-data; A, B): T0 re-anchored on 7a90ce9d after 469c7678. The listed keys moved
> and consolidation_acc = 1.0 on all 21 arms; census +15/0/+15/0, as declared; the old capture
> is kept as g3-t0-baseline-pre-469c7678-1208.json.

## Dated line (A+B, 2026-12-11)

2026-12-11: `_census_delta` double-counted declared reclassifications on any base after the flip;
found at the re-anchor; fixed in f00a1596. The fix reads each module's EXEMPT row from the base
commit (`git show <base>:src/snn_data_lake/gates/dormancy_gate.py`), never the working tree.
Deletions need no such fix: `git diff --diff-filter=D <base>` lists only modules the base still
held. Reds added in the follow-up commit:
- `test_rebased_past_reclassifications_and_deletions_derives_zero`: from the new base 7a90ce9d
  (past both rows and both deletions), the delta is 0/0/0/0.
- `test_planted_reclassification_after_the_base_moves_one_module`: a reclassification planted after
  the new base derives reachable -1, exempt +1.
- The old base 9133d11c still derives +15/0/+15/0 with both rows applied
  (`test_deletion_missing_from_retired_reds_the_census_delta`).
