# SNDL Engine: combined battery-owed list (living file)

Owner, 2026-12-05 08:2xZ (relayed): "I don't want any battery test for now, run the full SNDL Engine build and log each
part to do a final full battery, I want as much progress on SNDL Engine as possible until Monday 9PM 12/07/2026".
So: no battery between pieces; ONE full battery on ONE composed head at the end, before anything heads for main.
Kept by thread "Track battery-owed list for SNDL Engine" on claude/project-thread-o9kem7 (PR 21). Build threads
send lines through the coordinator; this file is the merge of them. Each thread's own log stays authoritative for its rows.

Read 2026-12-05 08:30Z against origin/main f37dd1bf. "+a/-b" = commits ahead/behind main.

## 1. The final battery (what "full battery" means for every row below)

Same for every code row unless the row adds to it: `run_selfchecks.py`; the CI lint-job gates (policy_manifest, p4c,
p6, dependency_ledger, red_reachability, citation_guard, doc_command_guard, null_scale, p5b, eprop gates); full
pytest, both xdist passes, with coverage (>=70%); `ruff check .`; then `policy_manifest certify` and the closing
execution record as the LAST commit (the pre-push hook needs it). Docs-only rows owe citation_guard + doc_command_guard.
Run it ONCE on the composed head (section 3), not per PR: a per-PR green does not certify the composition.

## 2. Rows

### 2a. Open draft PRs (all UNCERTIFIED, NOT TO MERGE)

| PR | part | branch @ head | base / real stacking | owed beyond section 1 | source log |
|---|---|---|---|---|---|
| 14 | CI-IN: raw-frame input on CI1, encoder input map, lossless percept codec | claude/project-thread-gseyoc @a38720e3 | main, +102/-5 | carries the native_ratchet retirement (e16e6fbe) the landing branch needs | (ask thread) |
| 16 | CI0 (engine step 5): task-scoped transition buffer for the grower | claude/project-thread-j9m62x @46b9d5b4 | shares PR 14's first 49 commits; +52/-5 | -- | (ask thread) |
| 17 | Reservoir input widening: pool size, input width, fan-in as parameters | claude/project-thread-gbg03i @7fa6e890 (relayed part head 9df8384d) | shares PR 14's first 30; +37/-5 | battery_mapped.sh on the composed head; ruff, selfchecks, pytest -n 8 already done | specs/022-unified-brain-arc/evidence/riw/BATTERY-OWED-RIW.md (PR 17) |
| 18 | Engine landing branch (main + compose + GAP4 + fixes F18-F28) | claude/project-thread-1sesx2 @c4e693c0 | main, +108/-0 | native_ratchet red until composed with PR 14; p5b red (cause not yet read) | lanes/REMAINING-FIXES.md (local) |
| 19 | G2 A_ii stack-repair pre-registration + instruments | claude/g2-aii-fold5-1204 @beec9e5b | main, +23/-1, independent | G2 end battery (battery_g2.sh) THEN freeze marker; freeze must precede any G2 data | memory project-engine-steps-6-8 |
| 20 | Journal reader memory: F1, F29, bounded boot piece 1 | claude/project-thread-mfc9fg @1b897f6c | contains PR 16 | see 2b | docs/BATTERY_OWED.md @1b897f6c |
| 21 | docs(handoff): G3/G5/G6 status, feed options, one-grower design, reservoir ruling, this file | claude/project-thread-o9kem7 (this branch) | main | doc gates only | this file |
| 22 | Keep the journal out of memory (bounded boot piece 2) | claude/project-thread-ibhpe5 @62248329 | shares PR 20's first 65 (incl. PR 16) | (ask thread) | (ask thread) |
| 23 | G3 arm runners: adapter + INCUMBENT/TARGETED/SHAM | claude/project-thread-sc86l2 @7bf5379f | landing @107 of 108 | (ask thread) | (ask thread) |
| 24 | G6 deciding-integration harness, parts (a) and (b) | claude/project-thread-b9wpb4 @165f189b | contains PR 26 | (ask thread) | (ask thread) |
| 25 | G5 Part D1 campaign instrument | claude/project-thread-2qdymg @b270b99b | main, +12/-0, independent | see 2c | docs/handoff/G5-BATTERY-OWED-1205.md @1be9bc3 |
| 26 | G6 (d) p4build rebased onto landing | claude/g6-p4build-rebased-1205 @5bc770d5 | landing @85be9325 (104 of 108) | test_g6_p4.py, test_g6_mask_committed.py, test_unit_label_gate_d20.py never run locally; dormancy fix 5bc770d5 checked (gate + 3 dormancy test files) | this file |
| -- | Brain-side reservoir_shape switch (no PR) | claude/riw-brain-shape @44b463f9 | on origin, +32 | full battery incl. test_brain_five_arm_matches_t0, reservoir restart + rebuild gates, lake_rebuild_gate; LANDS ONLY IF A CELL PASSES | BATTERY-OWED-RIW.md |

### 2b. Journal reader parts (PR 20 / PR 22 line), relayed 2026-12-05

| part | commits | owed |
|---|---|---|
| F1 string sharing, later retired | 643d0c05, 973fd864, d44635c8 | full pytest + run_selfchecks + ruff on final head |
| F29 truncated episode refused | f1814398 | full battery |
| Grower two bounded passes + one-shot guard | d3ec37fe, 85e15f18 | full battery |
| Two-pass strict boot read, chained receipt | 65b9de7a | full battery incl. pool and timing tests |
| Review folds | 2d295b60 | full battery |
| No rewrite between boot scan and grower attach | 126c60e3 | full battery |
| Checkpoint cursor in pass 1 (walk cut c) | 692e52c9 | full battery; replay-hydration instrument live arms end to end |
| Runtime walk count | f4e09445 | full battery |
| Design notes + log | f8567c2f, 9e0c564d, 0721481a, 1b897f6c | citation_guard / doc_command_guard |

### 2c. G5 Part D1 parts (PR 25), relayed 2026-12-05

| part | commit | owed |
|---|---|---|
| campaign instrument and cell-runner arms | 2afc430 | full battery |
| pool through the brain factory (AMD-1), fixture seeds 261003-261018 | 8092784 | full battery |
| draft AMD-1..3 | 8a814d0 | doc gates |
| reviewer fold 1 | 85fbc4b | full battery incl. the 1-2% of tests lost to a cloud OOM |
| AMD-1 C1-C3 text | 9e27cbe, 01782fd | doc gates |
| C1 expiry, record_citable, F32 line | 56c6995, 6d4b0b5 | full battery |
| AMD-1 appended to frozen plan | abf0042 | doc gates, policy_manifest |
| D1 result template | 660981d | full battery |
| draft AMD-4 dev block in the pin | b270b99 | full battery, reservoir seed-range test; board claim WRITTEN 2026-12-05 08:26Z (SEEDS.md line 46, sha256 9fddce64...) |

### 2d. Widening parts (PR 17 + riw-brain-shape), relayed 2026-12-05

| part | commit | owed |
|---|---|---|
| pool size / input width / fan-in parameters | 9df8384d on claude/project-thread-gbg03i | full battery via battery_mapped.sh on the composed head + certify |
| brain-side reservoir_shape switch | 44b463f9 on claude/riw-brain-shape | full battery + the extras in 2a; lands only if a cell passes |
| measuring harness and scripts | -- | none |

## 3. Land-and-test order (one composed head, one battery)

The PRs form two stacks plus three independent rows; they were cut from different heads, so "stacked on" in a PR title
is not ancestry (counted by merge-base above).

1. **CI line onto main:** PR 14 (owner approved 2026-12-05: PR 14 lands before the combined engine work) -> PR 16 (CI0)
   -> PR 20 -> PR 22 (journal). PR 17 (widening) forks off PR 14's commit 30, so it merges onto this line after PR 14.
   riw-brain-shape only if its cell passes.
2. **Engine line:** PR 18 (landing) re-merged onto step 1's head. That clears native_ratchet (retired on PR 14).
   p5b red must be read before the battery.
3. **Rows on the landing:** PR 26 (G6 d) -> PR 24 (G6 harness, stacked on 26); PR 23 (G3 runners). Each must be
   re-based or merged onto step 2's head (all three were cut from older landing heads: 85be9325 / landing@107).
4. **Independent rows, onto the same head:** PR 19 (G2; its own end battery and freeze come FIRST, separately, because
   a freeze record is not a code landing), PR 25 (G5 D1), PR 21 (docs).
5. **One full battery** on the head after step 4; certify; closing record last; then landing words from Luan.

Conflict risk worth reading before composing (not yet checked): PR 17 vs PR 23 both touch the reservoir/pool shape;
PR 25 (AMD-1, pool through the brain factory) vs the reservoir ruling (posed path = per-episode deepcopy of
brain.reservoir, F32); PR 22/20 vs PR 26 (both touch the journal/learner_events read path).

## 4. Engine-plan parts no open PR builds (for assignment; whether a thread is already on it is the coordinator's call)

From GROUNDWORK-1203 section 2 (step 7 rows), the G356 sort, and specs/022 tasks:

1. **Step 6, CI1 claim arm** (E_SCOPED vs replay R): code only after CI1 v6 freezes (D-239); needs CI0's keys (PR 16).
2. **G3 T111a one-grower chain** (design T2-T13; only T0, T1 landed): waits on the lake ruling Luan approved 2026-12-05
   (item 1). Design: docs/handoff/ONE-GROWER-DESIGN-1016.md.
3. **join_fed_unit live caller** in GrowthLoop + G9 pool-256 width clauses (G3-FEED-DESIGN-OPTIONS-1204.md).
4. **Retire the posed-door pools** per the 2026-12-05 reservoir ruling (RULING-THE-RESERVOIR-1205.md), with its gate.
5. **G6 parts (c) and (e)**; (a) confirmatory read waits on R2 T103.
6. **R2 T103** migration/disposition (M1-M4 parked on R2S).
7. **G4 downstream arm**: attach T111's grown neurons on the anatomical map.
8. **G5 Part D2 (return path) and Part C**: own prospective designs; need G3's feed.
9. **D3 -> D2** (D3 re-binds P4b on the pool).
10. **Phase B `models=`** (waits on K's landing; not verified).
11. **Default-path restatements (1a)** owed by D11, D4, D5, D6, D3 builders (none found).
12. **GAP5 wiring-manifest ports**: partly built on int3/landing; the rest unbuilt.
13. **Restart-persistence status read (B8)**: read-only.
14. **CI2**: needs CI1 data; after G3 + G6.
15. **Step 8, G9 (T117)**: prereg draft on claude/g9-prereg-1029 needs its re-cut naming THE reservoir (now ruled).
16. **specs/022 T101-T107** (B/R/A: Brian2 acceptance, typed replay + earned growth, offline lake-access annealing;
    FR-037..040): OPEN per CLAUDE.md's combined-plan handoff.

## 5. Change log
- 2026-12-05 08:30Z: created from 11 open draft PRs + 3 relayed thread logs (widening, journal reader, G5).
