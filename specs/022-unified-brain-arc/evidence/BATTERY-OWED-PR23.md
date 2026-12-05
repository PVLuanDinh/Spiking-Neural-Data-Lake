# Battery-owed log, branch claude/project-thread-sc86l2 (draft PR 23, UNCERTIFIED)

Owner, 2026-12-05 08:22Z: no battery tests for now; build, log each part, one final full battery covers them all.
Each line: part | commit(s) | checks owed at the final battery. "Full suite" = the full pytest run plus the gate
battery (`policy_manifest --certify`); machine-pinned checks run on the owner's machine.

| part | commits | owed at the final battery |
|---|---|---|
| G3 arm runners (six arms, amendment r2) | b558a093, 7908a41f | full suite; G3 arm runs (owner's machine) |
| One-grower T2+T3 (ticketed percept admission, ledger-bound restart) + folds | 4fb27341, 0c99e9c8, c2418a74, a204eb80, 176b3a9e | full suite; test_grower fingerprint re-pins and five-arm T0 (owner's machine); legacy migration NOT run (hard stop) |
| One-grower T5 (O-C commit at a later sleep, GAP4 step 5) + folds | e0478c56, 39d750a9, 370e4ccd | full suite; T5 measuring runs and the two controls (owner's machine) |
| GAP4 step 8 (predicate) + step 10 (budget, D-1 rule) | 9a0c0edc, 3ce3d80a | full suite; step 9 flip-rate runs + red-3 existence pass (owner's machine) |
| Steps 8/10 folds: live-home guard, OD-9 (d) floors tick, c0 | f83b6e39 | full suite |
| Closed gate skips the T5 commit; floors row matches trajectory[-1] | 3f3bacb3 | full suite |
| Red-test fixes: late taps, guard-2 writing tap, causality reach, rb6 note | 85d1c6be, b9664171 | full suite; rb6 on the owner's machine (cloud-environment red) |
| L1c Amendment 5: 80-seed re-measure, MET; test becomes an evidence check | 49aaf7d5, 3ed1d568, 7bf5379f, (this commit) | full suite |
| One-grower T4: Dale-signed readout (bounded solve, deposit at adoption, online clip, restore check, blob_format 4) | (this commit) | full suite; T4 A/B (waits on owner's margin line); T0/T1 + T4 fingerprint re-pin (owner's machine); piece 2 scale note (BVLS cost) |
| G3 seed amendment (b): confirmatory 9400-9407 / reserve 9408-9415, old block refused, board-claim gate | (commit below this line's) | full suite (test_growth_campaign, growth_campaign self-check); board claim on SEEDS.md (owner's machine) before any run |
| T4 A/B result (NO REGRESSION), runners moved into readout/online_readout.py, G3 board claim entered, `_refit_record` declared NOT_A_RULE | (this commit) | full suite; online_readout self-check (run_selfchecks) |
| G3 C16: port positive control (c16_embed / c16_units / c16_cell / c16_verdict / c16_campaign; ArmLearner.segment reads an absent port as empty); run on 9900-9907: c1d PASS, i.S0C1 PASS, ii.xor REFUSED | ee69f29c + (this commit) | full suite (test_g3_c16_port_control, test_g3_arm_runners, test_growth_campaign); growth_campaign self-check (run_selfchecks); reviewers A+B on readings R1-R8 and the pass rule (g3-c16-port-control-1205.md) |
| One-grower T6a: Grower.pose / Grower.run (taught problems on the grower's one ledger); T6b (code move, ported reds, deletions) NOT built | 2880e43c | full suite (test_one_grower_t6_pose, test_growth_loop); grower self-check; T6b's scripted A/B + percept fingerprint (owner's machine) before any deletion |
| G3 C10: shuffled-label candidate control (targeted_source shuffle=, future_score, c10_pair, ArmLearner.future_reads) | a8657011 | full suite (test_g3_c10_shuffled, test_g3_arm_runners); growth_campaign self-check; reviewers A+B on R1-R6; dev-seed sizing pilot before any confirmatory read |
| G3 C9 silencing read (c9_read, c9_verdict); C16 folds 1-5 (C16_HORIZON, c16_agreement, plan addendum (c)); ArmLearner allowed_block= (asked by G4 Part D, default G3's block) | 4c576476 + (this commit) | full suite (test_g3_c9_silencing, test_g3_c16_port_control, test_g3_arm_runners); C9 dev-seed feasibility (9000-9007) on learned arms; C16 re-run on G2's repaired stack |
| Join contrast's named second seed block (growth_loop.JOIN_CONTRAST_BLOCK, seed_block, allowed_block= at make_admission / CanonicalGrowthAdapter / grown_source / random_feed); T6a folds (Grower.run closed-gate refusal); C10 reporting fields; plan amendments (d) r2, (e), (f) | 13aac8c0 + (this commit) | full suite (test_join_contrast_seed_block, test_growth_loop, test_grown_feed, test_one_grower_t6_pose, test_g3_c10_shuffled); growth_loop + grown_feed self-checks; C+D final confirm of (d) r2 |
| Certificate reads the return port's afferents (capacity_certificate.current_keys / diagnose afferents=; ArmLearner.diagnose passes the reader's queue); C16 horizon rows + evidence check | c393a312 + (this commit) | full suite (test_certificate_afferents, test_capacity_certificate, test_growth_loop, test_g3_arm_runners); reviewers A+B; Luan's go before the first live restart on this build |
| MERGE of the landing branch (PR 18 at 469c7678, R-KEY-UNIQUE candidate keying) into PR 23; grown_source keeps the landing keying, allowed_block on top; neighbouring-seed stream red; amendment (e) limit lapsed, (d) two added lines | (this merge commit) | full suite on the merged head (first run since the merge); test_join_contrast_seed_block, test_growth_loop, test_fcc_e2b_pieces; stacked PR 35 / PR 36 to re-merge |
| Certificate: units-without-queue refusal (be5c56c9); separator probe copies the learner without the brain's event sink (live for_brain diagnosis no longer raises on the RLock) | be5c56c9 + (this commit) | full suite (test_certificate_live_probe, test_certificate_afferents, test_capacity_certificate, test_fcc_e2b_pieces, test_g9_growth_adapter) |
| Live adapter reads its grown units: CanonicalGrowthAdapter.diagnose passes the learner's own segment + queue and taught= to the certificate (on PR 43's reader at 6c4df7b0, absorbed into PR 23); licence labels; detached probe copy in separating_witness | (this commit) | full suite (test_certificate_live_probe, test_growth_loop, test_fcc_e2b_pieces, test_g9_growth_adapter, test_g3_separability_reader); OWED AT THE FINAL BATTERY (Luan's machine, A+B): a row-for-row comparison of a full one-admission loop run before vs after the fix; Luan's yes before the first live restart on this build |

Checked so far only by the related test files in the cloud (no battery).

## Known reds and their owners (2026-12-05)

- Found by the G10 thread on b8cba052 with its own change stashed, both FIXED in the commit above:
  gradient_claim_gate UNDETERMINABLE = 1 (`_refit_record`, from the step 8 commit, now declared) and p4c_ratchet
  tools 32 > 30 (the two runners, now in a governed module). Run here after the fix: gradient_claim_gate OK,
  p4c_ratchet --assert OK, dormancy_gate OK.
- rb6 (`test_memory_diagnostic`): cloud-environment red only.
- test_grower fingerprints and the five-arm T0 test: machine-pinned, owed on the owner's machine (T4 changes the
  fingerprint, so the re-pin covers T0/T1 and T4).
- Stacked on this branch: PR 35 (G10 twin), claude/g10-engine-generation-1205, PR 36 (G4 Part D). No rebase or
  force-push here without telling them.

- 2026-12-05 ~11:15Z one-grower T6b (grower.py pose_arm / pose_taught / unit_batch / over_ledger / unposed_unsettled; growth_campaign run_arm + c10_pair through the grower, `batch=` replaced by `unit_arm`/`unit_k`; dormancy `column_batch` row retired by Policy 3). Run in cloud: tests/test_one_grower_t6b.py (11), test_one_grower_t6_pose, test_g3_arm_runners, test_g3_c10_shuffled, test_g3_separability_reader, test_g3_c16_port_control, test_column_batch, test_g8_move_gate; ruff; gradient_claim_gate, dormancy_gate, p4c_ratchet green. OWED at the final battery: full suite; percept fingerprint on the owner's machine (grower.py changed); every caller of run_arm/c10_pair on stacked PRs 35/36/40/44 re-merged (the `batch=` keyword is gone); G3 arm ledgers now carry one `taught_pose` row.
- 2026-12-05 ~11:40Z T6b folds (live-home refusal in pose_arm; Grower.accept_values + `taught_values_change` row; values set after the binding; percept-restore red). Run in cloud: tests/test_one_grower_t6b.py (13), test_one_grower_t6_pose, test_g3_arm_runners, test_g3_c10_shuffled, test_g3_separability_reader; ruff. OWED at the final battery: as the T6b line above.
- DATED ITEM (expiry 2026-12-31), carried from the retired dormancy `column_batch` row: `grower.unit_batch` is the one read of `column_batch.batch_size`; `pose_arm` / `pose_taught` / `accept_values` have instrument and test callers only; no live caller poses a taught problem; `column_source` is passed by no one. The final battery reads this line in place of the table row.
- OWED before data: any pinned digest over a G3 arm ledger is re-pinned by a dated note (ledgers gain one `taught_pose` row).
- 2026-12-05 ~12:05Z accept_values folds (record + refusals + static no-caller red). Run in cloud: tests/test_one_grower_t6b.py (14); ruff. OWED: G10 thread names test_nothing_in_src_calls_accept_values in its code-firewall list at re-merge.
- 2026-12-05 ~12:30Z G3 SEQUENCE runner (growth_campaign.SEQUENCE / fresh_baseline / sequence_outcome; scripted arms only, planted beta). Run in cloud: tests/test_g3_sequence.py (5); ruff; gradient_claim_gate, p4c_ratchet green. OWED at the final battery: full suite. No seed read; beta draft rule g3-beta-dev-amendment-DRAFT-1205.md is NOT in force.
- 2026-12-05 ~12:55Z posed path accepts c1d (growth_loop.CANONICAL_PROBLEMS; pins updated in tests/test_taught_problems_home.py and tests/test_growth_loop.py; dated line in g3-growth-loop.md). Run in cloud: test_canonical_adapter_problems (15), test_taught_problems_home, test_growth_loop adapter tests, test_g9_growth_adapter, test_canonical_adapter_ready; ruff. OWED: full suite; G2 and G5 D1 re-take their pins on growth_loop.py; positive control with the canonical stack before G9 or the join leans on c1d.
- 2026-12-05 ~13:10Z beta draft rule r2 (signed round 3 folded; not in force) + static red test_beta_is_assigned_only_in_taught_problems. Run in cloud: tests/test_g3_sequence.py (6); ruff. OWED: a check of beta on the posed path with the problems posed there, before its first use there.
