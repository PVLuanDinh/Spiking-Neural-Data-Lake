# SNDL Engine: combined battery-owed list (living file)

Owner, 2026-12-05 08:2xZ (relayed): "I don't want any battery test for now, run the full SNDL Engine build and log each
part to do a final full battery, I want as much progress on SNDL Engine as possible until Monday 9PM 12/07/2026".
So: no battery between pieces; ONE full battery on ONE composed head at the end, before anything heads for main.
Kept by thread "Track battery-owed list for SNDL Engine" on claude/project-thread-o9kem7 (PR 21). Build threads
send lines through the coordinator; this file is the merge of them. Each thread's own log stays authoritative for its rows.

Read 2026-12-05 (from 08:30Z) against origin/main f37dd1bf. "+a/-b" = commits ahead/behind main.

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
| 14 | CI-IN: raw-frame input on CI1, encoder input map, lossless percept codec | claude/project-thread-gseyoc @5a654b27 | main, +102/-5 at a38720e3 | carries the native_ratchet retirement (e16e6fbe) the landing branch needs; see 2e | specs/022-unified-brain-arc/evidence/ci1-prereg/BATTERY-OWED.md @4d58f68c |
| 16 | CI0 (engine step 5): task-scoped transition buffer for the grower | claude/project-thread-j9m62x @46b9d5b4 | shares PR 14's first 49 commits; +52/-5 | end battery GREEN on cd4672b1; re-run only on the composed head; see 2l | (relayed) |
| 17 | Reservoir input widening: pool size, input width, fan-in as parameters | claude/project-thread-gbg03i @7fa6e890 (relayed part head 9df8384d) | shares PR 14's first 30; +37/-5 | battery_mapped.sh on the composed head; ruff, selfchecks, pytest -n 8 already done | specs/022-unified-brain-arc/evidence/riw/BATTERY-OWED-RIW.md (PR 17) |
| 18 | Engine landing branch (main + compose + GAP4 + fixes F18-F28) | claude/project-thread-1sesx2 @0894a340 (incl. 9416996a) | main, +108/-0 at c4e693c0 | native_ratchet red until composed with PR 14; p5b red (cause not yet read); see 2f | docs/handoff/BATTERY-OWED-steps-6-8.md @062796df |
| 19 | G2 A_ii stack-repair pre-registration + instruments | claude/g2-aii-fold5-1204 @beec9e5b | main, +23/-1, independent | G2 end battery (battery_g2.sh) THEN freeze marker; freeze must precede any G2 data | memory project-engine-steps-6-8 |
| 20 | Journal reader memory: F1, F29, bounded boot piece 1 | claude/project-thread-mfc9fg @1b897f6c | contains PR 16 | see 2b | docs/BATTERY_OWED.md @1b897f6c |
| 21 | docs(handoff): G3/G5/G6 status, feed options, one-grower design, reservoir ruling, this file | claude/project-thread-o9kem7 (this branch) | main | doc gates only | this file |
| 22 | Keep the journal out of memory (bounded boot piece 2) | claude/project-thread-ibhpe5 @2cfd720c (new: af1e9ed5, 2cfd720c) | shares PR 20's first 65 (incl. PR 16) | see 2h | (relayed) |
| 23 | G3 arm runners: adapter + INCUMBENT/TARGETED/SHAM | claude/project-thread-sc86l2 @f27e9eaf (incl. C16 ee69f29c, ca8377e6) | landing @107 of 108 (at 7bf5379f) | see 2g; several runs owed on the owner's machine | specs/022-unified-brain-arc/evidence/BATTERY-OWED-PR23.md @8e108b97 |
| 24 | G6 deciding-integration harness, parts (a) and (b) | claude/project-thread-b9wpb4 @b69076fc (incl. e8e8a86) | contains PR 26 | see 2j | docs/handoff/G6-BATTERY-OWED.md (PR 24) |
| 25 | G5 Part D1 campaign instrument | claude/project-thread-2qdymg @962b217 | main, +12/-0, independent | see 2c | docs/handoff/G5-BATTERY-OWED-1205.md @1be9bc3 |
| 26 | G6 (d) p4build rebased onto landing | claude/g6-p4build-rebased-1205 @5bc770d5 | landing @85be9325 (104 of 108) | test_g6_p4.py, test_g6_mask_committed.py, test_unit_label_gate_d20.py never run locally; dormancy fix 5bc770d5 checked (gate + 3 dormancy test files) | this file |
| 27 | T102 R1 campaign apparatus (G5 cloud thread) | claude/r1-campaign-1205 @00749d2f (incl. f3d6ccbc) | (ask thread) | see its log | docs/handoff/R1-BATTERY-OWED-1205.md (PR 27) |
| 29 | G9 prereg re-cut (CI1 thread), docs only | claude/g9-recut-1205 @1ddb96e4 | on claude/g9-prereg-1029 @631baa85 | doc gates | -- |
| -- | Design-row + ticket plan text for cloud readers (docs only, NEVER land: its lane .py files fail ruff) | claude/design-rows-docs-1205 @fceb799e | origin/main | none (not for main) | docs/handoff/design-rows/README.md |
| 30 | F32: posed reads a RESET fork of the reservoir (steps 6-8 thread) | claude/f32-posed-fork-1205 @760d40c8 | on landing | see 2f | -- |
| 31 | join_fed_unit live-caller design note | claude/project-thread-a4e6s9 @255ffcb8 (incl. 653b5f0; prereg freeze 18f32e3 owes doc gates + sample_size_gate; join-contrast pilot seeds 9960-9967) | main | doc gates | -- |
| 32 | B8 restart-persistence read: write guard, then restore-by-default | claude/b8-restart-persist-1205 @671ec913 (new: 789a17d8, 80483f6e, 671ec913) | on landing | full battery; the battery must PROVE determinism (restore-by-default changes boot) | (ask thread) |
| 33 | Phase B `models=` on K | claude/project-thread-mk8trc @85107c0c | main | full battery (ask thread) | -- |
| 34 | D3 Change A + joined-pool restore | claude/project-thread-uuvpcs @769c5f85 (new: 91d7a31d, 769c5f85; seeds 104-107, 212-227) | main | see its log | docs/handoff/D3-BATTERY-OWED-1205.md (PR 34) |
| 35 | G10 fresh-start twin | claude/g10-harness-1205 @4db463ef | on PR 23 | full battery; two gate failures INHERITED from PR 23's base | (ask thread) |
| 36 | G4 Part D downstream arm | claude/project-thread-u43941 @ffc2c12b (seeds: SEEDS.md line 55, amended: U pilot 10532-10555, 10500-10515 exposed) | on PR 23 | full battery (ask thread) | -- |
| 37 | G5 D2 + Part C designs against the reservoir (docs, pre-data); pushed from local worktree lanes/g5-d2c-1205 by project thread cmsg_018UKUPPYYZNVrSXgeLzh2tBXi9WYx8n5XDJN9jUPfHRwX (per PR body), not the G5 cloud thread | claude/g5-d2c-1205 @8c90860b | on PR 25 | doc gates | -- |
| 38 | Reservoir restore of joined and left units | claude/reservoir-restore-1205 @ae2c0c41 | on PR 31 | full battery (owed checks: ask thread) | (ask thread) |
| 39 | GAP5 rest: measured charge on the engine edges, key dtype, shared signed conversion | claude/project-thread-7j1l56 @cc9cd3fa (incl. a958d976, a1b0b15a) | on landing (PR 18) | per-commit list | docs/handoff/GAP5-BATTERY-OWED.md (PR 39) |
| -- | T105 annealing prereg | claude/t105-anneal-prereg-1205 | -- | doc gates (ask thread) | -- |
| -- | 212 formerly local-only branches (history; not engine rows) | see docs/handoff/LOCAL-BRANCHES-PUSHED-1205.md | -- | none unless a row adopts one | -- |
| 28 | G10 recursive self-improvement plan amendment (new TOP row; in reviewer debate, nothing decided) | claude/project-thread-zyf1rq @74132470 (incl. 069ce2a) | -- | doc gates; build rows owed once decided | -- |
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
| AMD-4 appended (log line 273d8f5) | 962b217 | doc gates, policy_manifest |
| draft AMD-4 dev block in the pin | b270b99 | full battery, reservoir seed-range test; board claim WRITTEN 2026-12-05 08:26Z (SEEDS.md line 46, sha256 9fddce64...) |

### 2d. Widening parts (PR 17 + riw-brain-shape), relayed 2026-12-05

| part | commit | owed |
|---|---|---|
| pool size / input width / fan-in parameters | 9df8384d on claude/project-thread-gbg03i | full battery via battery_mapped.sh on the composed head + certify |
| brain-side reservoir_shape switch | 44b463f9 on claude/riw-brain-shape | full battery + the extras in 2a; lands only if a cell passes |
| measuring harness and scripts | -- | none |

### 2e. CI1 / AGN parts (PR 14), relayed 2026-12-05. Common: full gate + `ci1_preseed --run` on the final head

| part | commit | owed |
|---|---|---|
| 2.14 presized reds | 5a300ea2 | preseed 2.14; R-6b on real 741_001 |
| 3.5 R-P1 | 175b0441 | real-home reopen 741_001 |
| s4 digests | a18f74aa | 741_001 twice, digests equal |
| 2.5 E_LEAK | b4cd3ab2 | E_LEAK vs E_SCOPED calibration seeds |
| J ceiling | 286873cc | J at t=2 on 741_001 |
| LT2 | 5a003c2e, ba9c6afa, 38a63c98 (cloud), f14b1311 | preseed 2.6 rows; LT2 on real 741_001 |
| calibration script enforcement; Phase 1 sha12 pin | 6ce81389; a38720e3 | dry run + Phase 1 with CI1_HEAD, CI1_PYD_SHA12=97ad839a5cd0 |
| 2.15 / 2.18 / 2.20, real-data invariance, full calibration 741_001..004 | -- | lock turn; calibration LAST |
| ci1_claim reviewer folds; cap 16 in A-section r5 | 7528c8d6 | as the line below |
| Step 6 claim analysis ci1_claim.py | bd572869 | selftest, ruff, reviewer acks on the futility proposal, design run on calibration sd_g, sha12 pinned in the A-section before seed 1 |
| AGN 640 harness + prereg r4 addendum + sim640 | 4d58f68c | ruff, range, ceiling, timing probe (lock turn), reviewer acks, freeze |

### 2f. Landing-branch parts (PR 18, steps 6-8 thread), relayed 2026-12-05

| part | commit | owed |
|---|---|---|
| posed reader limited to PRODUCTION_ARMS | 304b40f3 | full battery |
| T0 five-arm test admits post-T0 fault keys (_ADDED_KEYS) | c4e693c0 | full battery |
| G9 candidate stream key ("g9:candidate:<seed>:<unit>") | 2ac796e6 | test_fcc_e2b_pieces (Brain-level _trace_row tests) + full battery |
| F32: posed reads a RESET fork of the reservoir | c3160c94 on claude/f32-posed-fork-1205 (PR 30, @dc3d7394) | full battery; run_selfchecks (boot order changed); test_grower five-arm T0; replay_hydration instrument |
| F32 carried-vs-reset probe (chose RESET) | a292a585, 92af39d4 | none |

### 2g. G3 / one-grower parts (PR 23), read from its log 2026-12-05

| part | commits | owed |
|---|---|---|
| G3 arm runners (six arms, amendment r2) | b558a093, 7908a41f | full suite; G3 arm runs (owner's machine) |
| One-grower T2+T3 (ticketed percept admission, ledger-bound restart) + folds | 4fb27341, 0c99e9c8, c2418a74, a204eb80, 176b3a9e | full suite; test_grower fingerprint re-pins and five-arm T0 (owner's machine); legacy migration NOT run (hard stop) |
| One-grower T5 (O-C commit at a later sleep, GAP4 step 5) + folds | e0478c56, 39d750a9, 370e4ccd | full suite; T5 measuring runs and the two controls (owner's machine) |
| GAP4 step 8 (predicate) + step 10 (budget, D-1 rule) | 9a0c0edc, 3ce3d80a | full suite; step 9 flip-rate runs + red-3 existence pass (owner's machine) |
| Steps 8/10 folds: live-home guard, OD-9 (d) floors tick, c0 | f83b6e39 | full suite |
| Closed gate skips the T5 commit; floors row matches trajectory[-1] | 3f3bacb3 | full suite |
| Red-test fixes: late taps, guard-2 writing tap, causality reach, rb6 note | 85d1c6be, b9664171 | full suite; rb6 on the owner's machine (cloud-environment red) |
| L1c Amendment 5: 80-seed re-measure (MET, lower bound +0.184); test becomes an evidence check | 49aaf7d5, 3ed1d568, 7bf5379f, 8e108b97 | full suite |
| G3 C16 port positive control | ee69f29c, ca8377e6 | full suite (test_g3_c16_port_control, test_g3_arm_runners, test_growth_campaign); growth_campaign self-check; reviewers A+B on R1-R8 |


### 2h. Journal piece 2 parts (PR 22), relayed 2026-12-05

| part | commits | owed |
|---|---|---|
| Piece 2 design r0-r2 | 9ea04651, b1988754, cafb0560, 0fdf365a | citation_guard + doc_command_guard |
| BinLog out of memory (D1-D3, C2, C4, M1) | 7d7d8621 | full battery; real-lake resident memory and construction peak; Windows compaction-during-walk test (owner's machine) |
| home: catch-up, fact counts by tag, streamed compaction, bounded load_episodes | 61515b03 | full battery; nights%4 sleep tick (owner's machine) |
| R2 kind check before decode | e2f2f7c6 | full battery; fresh-process reopen walk count, boot time old vs new, warm and cold cache (owner's machine) |
| Deep-recall retry, birth-record cache (C5) | 0c73e4e8 | full battery; deep-recall miss latency (owner's machine) |
| Tests and as-built design | 0cbb469d, 62248329 | full battery |
| Coalition count from the tag counter | ab02dc29 | full battery |
| Sleep fact-survivor list and GoalStore._events growth | none | size on the real lake (owner's machine); fix only if it matters |



### 2l. CI0 parts (PR 16), relayed 2026-12-05. Unchanged since its green end battery on cd4672b1

| part | commit | extra owed on the composed head |
|---|---|---|
| CI0-0 grower_kwargs + l_max | fa3c6b82 | none |
| CI0-3a prune switch | f2e06190 | none |
| CI0-1b presize | 68f3c509 | none |
| CI0-3 lazy-decode hydration | ef4c6468 | test_ci0_hydration_lazy if F1's compact-reader commit (b8a9d6f3) touches hydrate_transitions or load_episodes |
| CI0-4 task-scoped buffer | 248ebec0 | none |
| CI0-4 journaled scope | e9e033ee | test_ci0_scope_journal + R2/learner_events if F1 changes the writer or reader |
| CI0-4b pair origin + follow-ups | 61829657, c34b7476, becbddfa | test_ci0_origin if CI1's replay-skip code changes |
| CI0-5 scoped refit | 507fbf85 | none |
| CI0-6 masked online rule | afa42424 | none |
| CI0-7 seen-set vocabulary | e0898dbb | none |
| CI0 stack composition | merge with main / PR 14 | full battery; null_scale_gate (step 4's AGN NULL-RECORD expires once main is merged in, so the AGN 640 re-test must LAND FIRST); policy_manifest --assert/--certify with PYTHONPATH on the worktree src; test_grower five_arm (census keys) |

### 2j. G6 harness parts (PR 24), relayed 2026-12-05. Each owes full pytest both passes, run_selfchecks, lint-job gates, ruff

| part | commit | owed beyond that |
|---|---|---|
| mask binding, campaign_b, A13 median, campaign_a + dp_floor guard | a51673a | -- |
| dormancy EXEMPT row + gradient-claim declaration | b65479c | dormancy + gradient-claim gate tests |
| seam to (d): prepared_row, MaskedNetwork, save_winner, C18 | 165f189 | needs PR 26's test_g6_p4.py |
| dev_calibration reader | 87f5b7d | -- |
| A6 legacy whole-unit reversible adapters (g6_legacy_adapters.py) | eadb66d | test reads live brain attribute names: red on a rename BY DESIGN |

Lines 6-9 (overlay, real reader/refit binding): see docs/handoff/G6-BATTERY-OWED.md on PR 24.
Must pass after compose: test_g6_posed_binding, test_g6_mask_binding, test_g6_legacy_adapters, test_g6_campaign_a, test_g6_p4,
test_joint_mask_search, test_sleep_pruner_census, dormancy + gradient-claim gate tests. Shares gates/dormancy_gate.py
(with PR 23), __init__.py REGIONS, run_selfchecks.py; none of the heavy-overlap files.

### 2k. G6 (d) save-step parts (PR 26, this thread), 160 commits over landing 85be9325, grouped by review round

Every group owes the full battery; the three named files are the deciding ones. Commit ranges are first..last in
branch order (`git log --reverse 85be9325..5bc770d5`).

| part | commits | owed |
|---|---|---|
| A12 transaction, restore rule, committed fold, D21 applied_mask_digest carrier: reds then builds (round 1) | 15: 628796af..(round-1 commits, untagged) | test_g6_p4.py, test_g6_mask_committed.py, test_unit_label_gate_d20.py: NEVER RUN anywhere before the rebase (p4build REPORT round 8: "pytest NOT run") |
| review round 2 folds | 26: c98ff472..879876a8 | same three files + full battery |
| round 3 | 24: 3d5d2d37..90e13721 | same |
| round 4 | 21: 9fd9fc40..70b507d4 | same |
| round 5 | 28: 60e05380..c471d1e3 | same |
| round 6 | 17: b014c211..15ec277d | same |
| round 7 | 22: a55f8fc6..60208f8e | same |
| round 8 + 8b (P1c bit-0 witness, contradiction test reads members) | 6: 40ce02ce..9e91356f, d2ca36a5..7c307159 | same |
| refactors on shared R2 code: one check_cursor, event_order public (interaction_learning); lazy re-export (learner_events); canonical_digest public (sleep_plasticity_ab) | inside the rounds | R2/R3 tests that import those names; D-80 condition 1 (does D21 re-freeze R2?) still a debate |
| dormancy fix: retire stale EXEMPT sleep_mask_apply + sleep_plasticity_ab | 5bc770d5 | dormancy gate (checked GREEN locally) + test_dormancy_expiry / phantom_exempt / test_g8_move_gate (passed locally) |

Inherited base reds (from the landing branch, not PR 26's own): p5b, native_ratchet readout:zlib (clears with PR 14),
two test_sleep_pruner_census runtime-census tests.

### 2i. Dry-run merge conflicts between stacks (git merge-tree, 2026-12-05; object reads only)

| pair | conflicting files |
|---|---|
| PR 14 (CI line) x PR 18 (landing) | growth/neurogenesis_engine.py, substrate/learner_events.py, tests/test_g8_move_gate.py, tests/test_grower.py, tools/policy_certification.json |
| PR 17 (widening) x PR 23 (G3) | engine/brain.py, tests/test_g8_move_gate.py, tests/test_grower.py, tools/policy_certification.json |
| PR 22 (journal 2) x PR 26 (G6 d) | engine/brain.py, growth/neurogenesis_engine.py, readout/interaction_learning.py, substrate/binlog.py, substrate/learner_events.py, tests/test_g8_move_gate.py, tests/test_grower.py, tools/doc_reader_map.json, tools/policy_certification.json |
| PR 25 (G5) x PR 18 (landing) | tests/test_g8_move_gate.py |
| PR 23 (G3) x PR 24 (G6 harness) | gates/dormancy_gate.py |

policy_certification.json conflicts are moot (rewritten by certify). test_g8_move_gate.py and test_grower.py collide in
almost every pair: expect pinned-count / fingerprint re-pins at compose time. The heaviest pair is the journal line vs
the G6 save step (learner_events, interaction_learning, binlog): compose those by hand with both owners' tests.

**Owner's-machine runs owed (not battery, but needed before claims):** CI1 calibration 741_001..004 and the lock-turn
probes (2e); G3 arm runs, T5 measuring runs + controls, step 9 flip-rate + red-3, five-arm T0 re-pins, rb6, T4 fingerprint re-pin (2g);
the journal piece 2 real-lake measurements (2h);
the G6 three test files (PR 26) unless the cloud run on PR 26 already counts; G2 end battery then freeze (PR 19).

### 2m. Pre-existing reds (fail at PR 23 HEAD as well, so no new build causes them), relayed 2026-12-06

Named by G3 in the eligibility record at PR 23 efc75d44. The final battery on the composed head will show them red; each needs its owner before it can be called green or excused.

| red | what fails | cause | owner |
|---|---|---|---|
| 1. Import allowlist | posed_problem -> g5 cells counts (the import allowlist gate) | an import edge the allowlist does not list; pre-existing at PR 23 HEAD | G3 or G5 (to be settled by the coordinator) |
| 2. fcc_e5 | the fcc_e5 test | `h5py` is missing from the cloud environment: an environment issue, not a code defect | the cloud env (install h5py there, or run on the owner's machine) |
| 3. g9live ledger surface | the g9live ledger surface check | pre-existing at PR 23 HEAD | landing / G9LIVE, in the steps 6-8 thread |
| 4. test_grower five-arm | `test_grower::test_brain_five_arm_matches_t0` fails in cloud | STDLIB perception tier launch fault; pre-existing (fails on the pre-build tree too); `_native` is present (reported by G3 at PR 23 85ad7b89) | G3 (cloud-environment red; re-check on the owner's machine) |
| 5. test_stack_on_certificate | the form-hash check in `test_stack_on_certificate` fails on PR 23 | pre-existing: predates the cold-teach build; relayed by the coordinator 2026-12-07 | G3 (PR 23) |
| 6. test_ng_snn_decide prior round trip | `tests/test_ng_snn_decide.py::test_the_prior_survives_the_engine_persistence_round_trip` fails on PR 23 | pre-existing: already fails at f9492207b, so it predates PR 67/68 and the Gram build. Cause (coordinator 2026-12-11): T4 refuses a format-4 blob without `beta_signed` (10bd17fc0) and the test fixture plants an unsigned model; unrelated to the 19-field restart row | G3 (PR 23) |
| 7. rb6 | `tests/test_memory_diagnostic.py::test_rb6_through_replay_reads_both_learners_as_the_design_probes_did` fails in G3's related suites at PR 23 5877aab61 and e686a8020 (cloud venv, CPython 3.14t, `-n 4 --dist loadgroup -m "not timing and not pool"`) | pre-existing; NOT cloud-only: it also fails on the owner's machine in the G3 full battery on land-g3-1210 aff927a1d (battery-20261211-062704, win32) | G3 (PR 23) |

### 2n. Owed on Luan's Windows machine, relayed 2026-12-07

| item | check | owed |
|---|---|---|
| held_out.v1 Check B | the same fixture state gives a different key; answers equal; drives within 1e-9; never a refusal; the same record across two process restarts is byte-equal | run on Luan's Windows machine. Joined to the Windows GOLDEN row below: run both in the same Windows session |
| Windows GOLDEN (port goldens, owner G3, PR 23) | after the eligibility-row re-pin (cloud GOLDEN 24269d38, put-back GOLDEN_PRE_TRACE, PR 23 23e4154e), the Windows platform-keyed pin is still owed | record it on Luan's machine under the platform-keyed pin rule, with discrete fields exact and floats at rel 1e-9, and run the relative reds green there. Joined to held_out.v1 Check B above |

### 2o. PR 62 parts (draft, claude/project-thread-rzvmg5 @ b1fd2d93, test-only), relayed 2026-12-10
- Section 4 item 18 (charge_all order): order reds added. Owes the full battery with the reds green.
- Section 4 item 22 (test_agn_split): linux pin added. Owes the full battery; the linux digest is checked only on a linux runner.
- Section 4 item 23 (torch.set_num_threads leak): a restore fixture resets the thread count after every test. Owed: the final battery may surface a test that only passed under the leaked thread count; any such red is a finding, not a fixture fault.

### 2p. D-row restatements (claude/drow-restate-d5-d6-1210 @ bc15d20f), relayed 2026-12-10
- D5-PRE: restated DOES NOT REACH / NOT MEASURED.
- D5-TRACE: restated NOT MEASURED. Owed red: KP1 trains are byte-identical with the trace OFF.
- D6: restated NOT CARRIED. Owed: E3 bytes on make_reservoir(0), and byte-identical trains over 800 ticks.
- D3: restated NOT CARRIED, under PR 34's NULL-RECORD.
- D14: a dated A-section re-pinning d14_reach.py (eecec49b8c31), then the KP1 re-count on main (make_brain(0), 800 ticks, under HEAVY-RUN.lock).
- D11 and D4 lines: to follow.

### 2q. PR 63 parts, relayed 2026-12-10
- 3 order-dependent test failures: owed a fix or an order pin before the battery that lands PR 63.
- Merge red where PR 55 meets PRs 61/63: the frozen kind writes zero proto_recruit rows while the healthy kind still writes. Owed: resolve in the composed head before its battery.
- R2 P3 finding (2026-12-10, A12.6 counted block 15120-15127 + 18-state replay): about 19% of real-tier percept buffers are degenerate (5 of 26 states, e.g. 34+1; running rate 5 of 34 after the A12.7 block 15130-15137, which had 0 of 8), so the grower's own held-out slice can be single-class; it then scores 1.0 trivially and cannot learn the minority class. This makes the owed grower-held-out row (reviewer B, 2026-12-09) more pressing. Owner: R2 thread / G3 grower.
- R2 T103 combined reading (reviewer B LOW, 2026-12-10): P3-A127's verdict.json carries reds O_bout and planted CTXREAD/SLEEPDIGEST/BOUTDIGEST/BOUTPROGRESS as false; they were not run in that block, so the combined T103 reading (instruments.t103_tally) must print them as "not run in this block", never "false". Check at the aggregate read.

## 3. Land-and-test order (one composed head, one battery)

The PRs form two stacks plus three independent rows; they were cut from different heads, so "stacked on" in a PR title
is not ancestry (counted by merge-base above).

1. **CI line onto main:** (ordering constraint from 2l: the AGN 640 re-test on PR 14 lands before main is merged into
   the CI0 line, or null_scale_gate reds on the expired AGN NULL-RECORD.) PR 14 (owner approved 2026-12-05: PR 14 lands before the combined engine work) -> PR 16 (CI0)
   -> PR 20 -> PR 22 (journal). PR 17 (widening) forks off PR 14's commit 30, so it merges onto this line after PR 14.
   riw-brain-shape only if its cell passes.
2. **Engine line:** PR 18 (landing) re-merged onto step 1's head. That clears native_ratchet (retired on PR 14).
   p5b red must be read before the battery.
3. **Rows on the landing:** PR 26 (G6 d) -> PR 24 (G6 harness, stacked on 26); PR 23 (G3 runners) -> PR 35 (G10
   twin) and PR 36 (G4 Part D), both on PR 23; PR 30 (F32) and PR 32 (B8), both on the landing. PRs 33 and 34 are
   on main and join at step 4. Each must be
   re-based or merged onto step 2's head (all three were cut from older landing heads: 85be9325 / landing@107).
4. **Independent rows, onto the same head:** PR 19 (G2; its own end battery and freeze come FIRST, separately, because
   a freeze record is not a code landing), PR 25 (G5 D1), PR 21 (docs).
5. **One full battery** on the head after step 4; certify; closing record last; then landing words from Luan.

Conflict risk worth reading before composing (not yet checked): PR 17 vs PR 23 both touch the reservoir/pool shape;
PR 25 (AMD-1, pool through the brain factory) vs the reservoir ruling (posed path = per-episode deepcopy of
brain.reservoir, F32); PR 22/20 vs PR 26 (both touch the journal/learner_events read path).

**New top row G10:** recursive self-improvement (Luan made it the top goal), draft PR 28, in reviewer debate; nothing
decided, nothing built.

## 4. Engine-plan parts no open PR builds (for assignment; whether a thread is already on it is the coordinator's call)

**Assignments relayed 2026-12-05 08:30Z:** 1 step 6 claim arm -> CI1 thread (PR 14, built bd572869); 2 one-grower T4
(in progress) and T6-T13 -> G3 thread (PR 23); 4 F32 / posed-door pools -> steps 6-8 thread; 5 G6 (c)/(e) -> G6
thread; 6 R2 T103 + 16 T101-T107 -> offered to the G5 cloud thread; 14 CI2 -> CI1 thread; the rest (3, 7-13, 15)
offered to the journal piece 2 cloud thread; it took 13 (B8, new branch off the landing). New cloud threads (08:48Z):
join_fed_unit live caller (3), Phase B models= (10), D3->D2 (9; its plan text now on claude/design-rows-docs-1205),
G4 downstream arm (7), GAP5 charge (12), reviewers C and D. G6 has Luan's two rulings
(whole units with a reversible overlay; one teaching pass with the brain's own rule), building on PR 24. T4 in build on PR 23.

From GROUNDWORK-1203 section 2 (step 7 rows), the G356 sort, and specs/022 tasks:

1. **Step 6, CI1 claim arm** (E_SCOPED vs replay R): code only after CI1 v6 freezes (D-239); needs CI0's keys (PR 16).
2. **G3 T111a one-grower chain, the rest**: PR 23 now builds T2+T3 and T5 (2g). T4 and T6-T13 have no PR. The lake
   ruling Luan approved 2026-12-05 (item 1) unblocks them. Design: docs/handoff/ONE-GROWER-DESIGN-1016.md.
3. **join_fed_unit live caller** in GrowthLoop + G9 pool-256 width clauses (G3-FEED-DESIGN-OPTIONS-1204.md).
4. **Retire the posed-door pools** per the 2026-12-05 reservoir ruling (RULING-THE-RESERVOIR-1205.md), with its gate.
5. **G6 parts (c) and (e)**; (a) confirmatory read waits on R2 T103.
6. **R2 T103** migration/disposition (M1-M4 parked on R2S).
7. **G4 downstream arm**: attach T111's grown neurons on the anatomical map.
8. **G5 Part D2 (return path) and Part C**: own prospective designs; need G3's feed.
9. **D3 -> D2** (D3 re-binds P4b on the pool).
10. **Phase B `models=`** (waits on K's landing; not verified).
11. **Default-path restatements (1a)** owed by D11, D4, D5, D6, D3 builders (none found).
12. **GAP5**: CORRECTED 12-05: the six engine ports are BUILT on PR 18 (lane E5 phases 1-4: cdc0945e, 97cd1932,
    65e52166, manifest 565cf4e1; tests/test_fcc_e5_engine_ports.py). Left: measured charge for the six edges, being
    built on claude/project-thread-7j1l56 off PR 18: now PR 39 (row in 2a).
13. **Restart-persistence status read (B8)**: read-only.
14. **CI2**: needs CI1 data; after G3 + G6.
15. **Step 8, G9 (T117)**: prereg draft on claude/g9-prereg-1029 needs its re-cut naming THE reservoir (now ruled).
16. **specs/022 T101-T107** (B/R/A: Brian2 acceptance, typed replay + earned growth, offline lake-access annealing;
    FR-037..040): OPEN per CLAUDE.md's combined-plan handoff.
17. **Silent perception-asset fallback (P3-type, UNOWNED; reviewer A finding, relayed 2026-12-07)**: `brain.py:895-965` and
    `_model_asset` (`brain.py:338`) drop the brain to synthetic "stdlib" stimuli when the e-prop assets are not found, without saying
    so. Needed: the perception tier and the asset shas named at boot and recorded on rows; a live boot that expects real-frame assets
    and misses them is named, never silent.
    **BUILT on PR 61 (perception boot naming, head d2b68ba4, reviewers A+B agreed; note docs/handoff/PERCEPTION-BOOT-NAMING-1208.md);
    what is still owed on it is items 19-21 below.**
18. **charge_all order differs, parallel vs serial (owner region_wiring; non-blocking; reviewer A, source PR 59 bee886f3 closing record;
    relayed 2026-12-07)**: `charge_all` runs faculties in a different order on the parallel path (eligible first) than on the serial path
    (registration order). Safety rests on `same_tick_dependency_map` being complete, which is untested. Needed red: on a fixture with every
    registered faculty, parallel and serial `charge_all` leave byte-equal state after N ticks; a difference means a missing dependency edge
    (a real cross-machine behaviour difference).
19. **Q1-wide freeze (PRECONDITION of the first live restart on any build carrying PR 61; from PR 61, relayed 2026-12-08)**: grower observe,
    arm-learner recruitment and proto_recruit rows are refused by name while the perception tier is degraded, red-tested with wake ticks. It
    must be built and red-tested first; until then the restart ask says plainly that it is missing.
20. **Q2 perception field on the growing_learners.json flush (PR 61)**: a "perception" field (tier, real/audio, used-asset shas). A home
    without it reads "tier unknown, first naming boot". Build before any degraded boot of the live home; the live switch-on goes in the
    restart ask.
21. **Q5 checkpoint hashing time (PR 61)**: time real checkpoint hashing on Luan's machine at a lock turn; adopt R2's (path, size, mtime)
    cache only if it costs over about 1 s per boot.
22. **test_agn_split has no linux pin (PR 14, ccd11412; relayed 2026-12-08)**: the pins are keyed by platform and only win32 is pinned (measured
    at 1 torch thread); an unknown platform fails, so the test reds on ubuntu CI until a cloud thread measures a linux pin at 1 thread.
23. **A test leaks `torch.set_num_threads` (PR 14, relayed 2026-12-08)**: a test in the same xdist worker leaves `torch.set_num_threads(1)`
    behind (20 threads give the old digests, 1 thread gives the battery's). Unidentified; candidates: test_candidate_lifecycle,
    test_g3_t0_baseline, test_grower, test_online_readout. Needed: find it and restore the count in a finally block.

## 5. Change log
- 2026-12-10: 2q degenerate-buffer line: running rate 5 of 34 (A12.7 block 0 of 8); R2 P3 MET 8/8 (B signed).
- 2026-12-10: 2q line: R2 P3 degenerate-buffer finding (about 19% of real-tier states) and the grower held-out row.
- 2026-12-10: sections 2p (D-row restatements D5-PRE, D5-TRACE, D6, D3, D14; bc15d20f) and 2q (PR 63 order-dependent failures; PR 55 x 61/63 merge red).
- 2026-12-10: section 2o (PR 62, b1fd2d93: items 18, 22, 23).
- 2026-12-08: section 4 items 22-23 (test_agn_split linux pin; torch thread-count leak, unidentified test).
- 2026-12-08: section 4 item 17 marked BUILT on PR 61 (d2b68ba4); items 19-21 added (Q1-wide freeze precondition, Q2 perception field, Q5 hash timing).
- 2026-12-07: section 4 item 18 (charge_all parallel vs serial order, region_wiring, non-blocking; reviewer A).
- 2026-12-07: section 4 item 17 (silent perception-asset fallback, unowned, P3-type; reviewer A).
- 2026-12-07: section 2m red 5 (test_stack_on_certificate form-hash failure on PR 23, predates the cold-teach build; owner G3).
- 2026-12-07: section 2m red 4 (test_grower five-arm, STDLIB perception tier launch fault, pre-existing; G3 at PR 23 85ad7b89); section 2n: held_out.v1 Check B owed on the Windows machine, joined to the Windows GOLDEN row (recorded 2026-12-07 from the G3 line).
- 2026-12-06: section 2m: three pre-existing reds (import allowlist posed_problem->g5 cells counts; fcc_e5 h5py missing in cloud env; g9live ledger surface), each with its owner; from the PR 23 efc75d44 eligibility record.
- 2026-12-05: PR 39 (GAP5) row; G3 C16 line in 2g; heads 14, 18, 23, 31, 36 refreshed; PR 31 freeze 18f32e3.
- 2026-12-05: PRs 37, 38 rows; heads refreshed for 22, 24, 27, 28, 30, 31, 32, 34, 36; GAP5 a1b0b15a; G4 Part D seeds (SEEDS.md line 55).
- 2026-12-05: PR 33 head 85107c0c, PR 34 head 09487d9b; seeds: Phase B 46401-46406 + 46500-46599, D3 104-107 + 212-227, join contrast 9960-9967 (SEEDS.md lines 51-54).
- 2026-12-05: PRs 30-36 rows; land order step 3 extended.
- 2026-12-05: G6 lines 6-9 + posed_binding; PR 31; four new thread branches; 212 local branches pushed.
- 2026-12-05: GAP5 correction; new cloud threads; design-rows docs branch.
- 2026-12-05: PR 28 (G10 RSI, top row) and PR 29 (G9 re-cut).
- 2026-12-05: F32 lines; PR 27 (T102); G9 re-cut branch (local).
- 2026-12-05: PR 16 lines (2l) + AGN-first ordering constraint; PR 14 729ed3a2; RSI top row expected.
- 2026-12-05: PR 24 lines (2j); PR 26 per-round lines (2k); heads PR 14 7528c8d6, PR 24 408a0ad, PR 25 962b217; R1 branch; G9 re-cut with CI1.
- 2026-12-05: PR 22 lines (2h); dry-run conflicts (2i); B8 taken; G6 rulings; T4 re-pin.
- 2026-12-05: CI1 step 6 claim line (bd572869); section 4 assignments.
- 2026-12-05: added CI1/AGN (PR 14), landing (PR 18), G3/one-grower (PR 23) logs; heads updated.
- 2026-12-05: created from 11 open draft PRs + 3 relayed thread logs (widening, journal reader, G5).
