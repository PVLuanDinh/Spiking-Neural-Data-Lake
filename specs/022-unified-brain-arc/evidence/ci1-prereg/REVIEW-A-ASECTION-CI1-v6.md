# REVIEW A (DESIGN and KERNEL) of A-SECTION-CI1-v6-DRAFT.md r0 (sha12 25b73e360416)

2026-12-04. Reviewer A, independent of reviewer B. Text and code read only, no runs. Code at claude/project-thread-gseyoc
3d5e9392 (instruments ci1_store_audit, ci1_driver, ci1_eval; engine/brain.py).

## VERDICT: FIX FIRST (2 blocking: J1's census gap and J2's schedule rule). J3-J6 acked with notes.

## J1. Store dispositions: ALL NINE ACKED as CANNOT CARRY, but the census has a gap (BLOCKING)
- The nine rows read correctly against brain.py. `_wake_tick` feeds the grower only `res["percept"]` (the harness frame)
  and the target `self._grower_target` (the class label) (:2760). None of the nine is an argument of that call or of the
  refit's data:
  - `_cf_prev`, `_gsm_prev` and `_ll_tasks` train their own models;
  - `_task_film` and `_task_pref` feed action selection, and actions cannot change the harness percept;
  - `_patterns` is constant;
  - `_xmodal_bound_hist` is telemetry;
  - `_explore` is unused under `percept_source`;
  - the arm prototypes only give the unit id, which is unused once a class target is set.
  I ack each row.
- **Gap: a past-task channel into the refit that the census did not find.** `_make_neuro` hands the engine
  `growth_gate=self._growth_gate_verdict` (:1742). At every refit that verdict feeds `self._growth_stop` (a GrowthStop
  whose evidence "survives the daemon's routine relaunches", restored from the lake). It also reads `brain._lp`, the
  learning-progress facade, through `_LPRoute` (:1677-1708). That state accumulates over every task and DECIDES whether the
  scored grower grows. It is not a past-class sample, so it is most likely CANNOT CARRY, disclosed like s3.8 row 4
  (weights-like state). But s3.8 closes the table BY CENSUS, and "a store the census finds that has no row is a BLOCKER".
  This one sits on the scored path and the census missed it.
  Fix:
  - Add rows for `_growth_stop` (including its restored trajectory) and the `_lp` facade, with dispositions and reasons.
  - Extend `ci1_census` to enumerate state that is READ BY THE REFIT, not only list-like stores. Its known positive is
    `_growth_stop`.
  - Or state, with a red, why the census cannot see it and how the row list is closed instead.
  - Note: the P arms are presized with prune off, but the E arms grow, so this matters for the claim arm.

## J2. Arm R's schedule: the equal-count reading is ACKED; the rule as built needs three fixes (BLOCKING)
The frozen s4 text ("same total training steps per task as E") makes equal count the literal reading. "Replay on top"
would redefine it. But `ci1_driver.schedule` (:50-61) does `keep = len(live) - min(len(replay), len(live) // 2)`,
interleaves the first `keep` live items with the first replay items, and so:
1. **Which past recordings get replayed must be balanced.** Once the cap binds (late tasks: the store is 40(t-1)
   recordings, the cap is about half of about 500 live), only the FIRST `len(live)//2` store entries are replayed. Which
   past classes get replayed then depends on store order, not on a balanced rule. Pin a seeded, class-balanced draw of the
   replayed subset each task.
2. **Which live recordings are dropped must be balanced.** `live[:keep]` drops the TAIL of the live list. Unless the live
   list is a seeded shuffle, the drop can fall on one of the task's two classes. State that `live` is shuffled
   (seed-derived) before truncation, or truncate class-balanced, and assert both classes keep within one of equal counts.
3. **Write the rule into the A-section and disclose its bias.** Pin the exact formula in the A-section, not only in code.
   Disclose the live-data deficit it creates: R sees about 460 of about 500 live recordings at task 2 and about half at
   task 10. That handicaps R against E (the claim direction) and against P_NAIVE (M2's VOID floor). Report the per-task
   live and replay counts beside every R number.

## J3. Model fingerprint in the invariance record: ACKED
Adding sha256(W, b, beta) beside the byte-equal accuracies strengthens the record and never relaxes it. The builder's
finding that the planted phi -> grower leak moved the weights without flipping a decision at small size means accuracy
alone was not a reachable red there. The fingerprint makes it reachable (P8). Keep the accuracies as registered, and treat
the fingerprint as an added criterion that must ALSO be equal.

## J4. R-L1's ACC-inflation half: ACKED as a pre-counted-data check
It must run on the calibration block, and fire, before any counted seed. If it does not inflate ACC, apply the frozen
text's rule (the row is VOID); it is not re-tuned.

## J5. Reach count: ACKED in approach
The frozen text (s3.4, v4.4 fold) already allows "the KP1 rule re-frozen as a sum over rebuilds, BEFORE data". Write the
formula here: the sum over each task's process of (KT_end - KT_start) == T_in x the percepts driven in that process, with
eval-phase pool steps included. Add a planted red (a skipped drive, or a double drive) before the calibration block.

## J6. Eval cost: ACKED
One kernel note. `ci1_eval` drives the pool with all 1,787 dev recordings (all 20 classes) through `_drive_reservoir`, and
that pool state is restored into the next task (0b 2b). It is still CANNOT CARRY, since phi is not consumed, and the 2b
invariance record covers it. But list "eval-phase pool drive" in the 2b row's reason, so the carrier's sources are
complete.

## Pins
The pinned values match frozen 0b (seed blocks, M = 20, class_vocab 20, PROJ with one task-1 fit pass, CI0 sha). Re-pin
every build sha at the final head before data, as stated.
