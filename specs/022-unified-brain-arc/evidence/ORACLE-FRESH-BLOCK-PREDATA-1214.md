# Oracle FRESH paired block (fix row step 4) -- PRE-DATA (2026-12-14)

Fix row "refit candidate streams", step 4 (ORACLE-BLOCK-RESULT-1212.md ruling and its dated lines of
2026-12-14), under the FROZEN 1212 read rule (ORACLE-BLOCK-PREDATA-1212.md sections 3, 6 and 8,
unchanged). Text from reviewer B (2026-12-14), folds A+B.

## Sides and scope
- main **697c0961b** (not 6380fd807, which the first block used: 206 commits later; d is not compared
  across the two blocks as one effect) vs the **landing batch head** of draft PR 89
  (claude/project-thread-h3yg19): land-g3-fixes-1211 + PR 23 + main 697c0961b + PR 31/80 + PR 44/86 +
  the step 3 seed key (a271c38f4). The scope is landing vs main AS SHIPPED, so PR 23's later rows and
  the merges are in. The landing sha is written below as a dated line before seed 1; any later commit
  on the percept or grower path (src/snn_data_lake/growth/, sensorimotor percept encoding,
  tests/test_real_percept_stream.py) VOIDS the read.

## Seeds, platform, drivers
- Seeds **54000-54047** (n = 48), claimed SEEDS.md line 155 (2026-12-14, coordinator); git shows no
  overlap with 51000-51047, 50110, 50190-50205, 52019-52021, 53000-53023, 741000-743999, 8100-8129,
  9000-9003, 15000. Board line owed before seed 1.
- win32, real packs, T4 off, SNDL_LIVE_HOME_GUARD=1 and a scratch NORD_HOME.
- Driver tests/oracle_block2_win32.py sha256
  821347aa377207bc1a4d78c33c6c7f237565e7a798e0a1440d6668cb8366ee80 (LF bytes): a copy of the frozen
  tests/oracle_block_win32.py (3eff7aab...) whose diff is only BLOCK = (54000, 54047), the usage lines
  and this note's name. Second read tests/oracle_block2_rb6_read.py sha256
  8f60d004f7b9df2aef1c7fa48cd6f3c27e58b5e26da999fab38037b65bcf6942 (LF): a copy of the frozen
  9eaa241e... read with only BLOCK, usage lines and docstring changed. The 1212 files stay as frozen.
- One run per side, one read: `--read` then the second read script, once.

## Read
- Outcome = the second script's FINAL OUTCOME (1212 sections 6 and 8 unchanged, incl. C's DEAD arm and
  B's sign-test arm). **FIXED = outcome A or B**: one-sided 95% lower bound of mean(landing - main)
  > -0.03. FIXED says "non-inferior at 0.03 on fresh seeds". It does NOT say a271c38f4 removed the
  first block's loss (A+B: step 3 does not touch the oracle-cell mechanism; with true d = -0.02 a fresh
  block still clears -0.03 about 70% of the time).
- Report-only: landing CAP1 DEAD against the 0/48 reference; the rb6 paired lower bound (its own fix
  row is owed before the first live restart on this build); mean d beside the first block's -0.0198.

## Before seed 1 (owed)
- R2-c7, Y7 and the two step 3 reds (tests/test_one_grower_admission.py) green on win32 on the landing
  head; the moved grower fingerprints re-pinned in dated commits (they move by construction).
- The PC board line for 54000-54047.

## If C again
No third block on this tree, no pooling, no margin move. Next, in order: (1) the win32 attribution
driver (tests/oracle_attrib_win32.py) at e0478c561 and 39d750a9a against their parents, and a271c38f4
against its parent, on fresh dev seeds claimed as diagnosis only (proposed 54100-54115); (2) if the T5
commit/prune path carries the loss, make it dormant behind a construction flag (as T4_SIGN_LIVE) and
pre-register that candidate on its own fresh block; (3) else the revert route for c2418a746 and its
successors on the percept path (A+B choose).

## Dated lines
- 2026-12-15 ~00:30Z, before seed 1: the landing side is **8edc656b1d65a8744f0d097e95e86f9e04755759**
  (tree 62ee85181ce7; PR 89), main side 697c0961b (coordinator queue: pre-seed reds, then this block,
  then win32 pin capture). Commits after 8edc656b1 that touch only tests, docs, gate declarations, or
  code reachable only with `full_history=True` (dormant, default off) do not change the default percept
  path this block reads; any other change to src/snn_data_lake/growth/ or the percept encoding voids it.
- 2026-12-15, win32 pin capture (tests only; re-pinned 2026-12-15 win32 on H 5f6dd2888 (refit_seed,
  oracle fix row step 3)): source = Luan's PC on H 5f6dd2888 (CPython 3.15.3t, torch 2.15.0+cu132,
  key `win32|native:2e0908753951|blas:scipy-openblas 0.3.34.237.2`): the pin run c_pins.txt (151
  passed, 35 failed, 1 xfailed) and the T0 capture g3-t0-baseline.win32-5f6dd288.json (base_commit
  5f6dd2888; the commits from H to H' touch no pinned path). Re-pinned: the T0 capture
  (evidence/g3-t0-baseline.json, replaced in place; fixes test_brain_five_arm_matches_t0 and
  g3_t0_baseline H0d, which holds on the new capture); tests/test_candidate_lifecycle.py T0-era
  STREAM/TRAJ/ONLINE (= the capture's bare_pins) and a new PINS win32 key from the same bare_pins
  (test_candidate_lifecycle and test_grower byte-identical, 8 + 6 each, and both reversed tie-break
  fingerprints); tests/test_grower_gram_refit.py PRE_BUILD_BLOB_CRC win32/AMD64 3099923108 ->
  3021506259 (S1 flag-off). NOT re-pinned (floor and reading, still red on win32):
  test_the_persistence_oracle_does_not_fall_below_its_win32_t4_off_floors (seeds 2, 3, 4, 7 below
  their floors; the floors are "never lower") and
  test_rb6_through_replay_reads_both_learners_as_the_design_probes_did (grower unseen-order e1
  0.6208 -> 0.5339, e1-0 0.6451 -> 0.5032).
- 2026-12-15 ~06:00Z, before seed 1 (supersedes the ~00:30Z landing line; no seed has run): the landing
  side is **c7f369d4763f31871fd4917281c112154a739fe6** (tree 5dd93052794f; PR 89 H'). H' = H 5f6dd2888 + G10 binder red fix (7f244af6) + PR 94 final
  46283fd9c + PR 23 head 1c769d9bc (G3 composite budget; identical on ledgers with no composite row)
  + origin/main bd479a81a (PR 79 combined landing) + the win32 re-pins above. The main side stays
  **697c0961b**: `git diff 697c0961b bd479a81a` is empty on src/snn_data_lake/growth/,
  src/snn_data_lake/sensorimotor/ and tests/test_real_percept_stream.py, so the main the batch now
  merges reads the same percept path. The void rule above applies from this sha.
- 2026-12-15, after the landing line: fold eb00b47f7 (reviewer lenses A+B on the P11b / PR 79 merge:
  G9 chat-context reds rewritten to P11b form, dead context code removed, record/journal joins check,
  new reds) changes src/snn_data_lake/engine/brain.py and tests only; `git diff 33711a2d5 eb00b47f7` is
  empty on src/snn_data_lake/growth/, src/snn_data_lake/sensorimotor/ and
  tests/test_real_percept_stream.py, so under the void rule above a block read on c7f369d47 / 33711a2d5
  reads the percept path of this head too.
- 2026-12-15 ~16:30Z, before seed 1 (supersedes both earlier landing lines; the block's pre-seed pin step
  went RED on 33711a2d5, so NO seed of 54000-54047 has run): the landing side is **e5aae69292955cf5f375213f9a7aedd46c404ec1**
  (PR 89, after the PR 96 main merge d6e4d3e57 and the triage fixes). Since 33711a2d5 it changes
  src/snn_data_lake/growth/ in three places, none on the default percept path: brian2_backend's
  MIGRATED_CALL_SITES list, feed_readout's never-run feed pilot now posed through Grower.pose_arm,
  and neurogenesis_engine.hydrate_transitions counting percepts in its existing pass (one boot lake
  walk fewer, same count). Linux candidate_lifecycle/grower byte values are identical at 33c708274
  and this sha. The main side stays **697c0961b**: `git diff 697c0961b 43bceb2bd` is empty on
  growth/, sensorimotor/ and tests/test_real_percept_stream.py. The pre-seed step must re-run on the
  PC's current platform key (win32|native:9eacb1a9b37a, CPython 3.15.3t) after its pins are captured.
- 2026-12-15 ~21:00Z, before seed 1 (supersedes the ~16:30Z line; no seed spent): the landing side is
  **a1d2f9ee8eb24fd765169d31b587ca667cf0984b** (= fd7255c2a + win32 re-pins under key win32|native:23899e6d3eb6, tests and the T0 json
  only). The PC runs it with the _native pyd of its fd7255c2a lane copied in (native/ is byte-identical
  across these heads; a rebuilt pyd changes the platform key, not the code). Disclosed for the landing:
  main loses PR 96's one-pass restart of a grown reservoir (parked; a grown pool restarts by replaying
  every join, ~7.4 us per unit per join; PR 96's `grown` record is refused by name and set aside).
  No live brain has joined (seam dormant, T117a). Design (c) in RESTART-CHECKPOINT-ROW-1214.md is owed
  to the PR 96 thread and must land before T117a releases live joins.
- 2026-12-15 ~21:30Z, "If C again" step (1), before attribution seed 1 (no seed of 54100-54115 has run):
  the drivers are tests/oracle_attrib2_win32.py (sha256
  21335b789e316bcf19f16ac3c98949e01ca997c7ffdbd25f36f2941f863cdeea; points c2418a746, e0478c561,
  39d750a9a, a271c38f4 against their parents) and its addendum tests/oracle_attrib3_win32.py (sha256
  f0939b01cbfeb82fbf5f4d4ca09770026fc23ffc74421d2a9daeb1f508ec246d; reviewer lens B: point 3f3bacb35
  against its first parent f83b6e397, knockouts t5off and oldseed on f0ea04b74, anchors 697c0961b and
  f0ea04b74, per-refit mechanism log). Seeds 54100-54115, DIAGNOSIS ONLY (board claim owed). DECISION
  RULE, written now: a commit or knockout CARRIES THE LOSS when, on the 16 seeds, at least 75% of its
  moved seeds (|d| > 1e-6) move the worse way, or its mean d <= -0.05; for a commit d = commit - parent,
  for a knockout the direction is relative to landing "none" (it carries the loss when removing it
  recovers: >= 75% of moved seeds better than landing-none, or mean d >= +0.05). (2), the T5 dormant
  flag, applies if t5off recovers (as defined above) AND its mean units
  move back toward main's on these seeds; (3), the revert, applies if oldseed recovers and t5off does
  not. If neither or both: NOT ATTRIBUTABLE at this n; then step (3) per this section's "else", and both
  lenses re-read before acting. Power: at n=16 the SE of a mean d is ~0.019 and the MDE ~0.05, so the
  means cannot size a 0.02 effect; what is read is units, prunes and direction (the `--read` output
  prints the verdict under this rule).
- 2026-12-15 ~22:00Z, before attribution seed 1, lens A+B confirm of the line above (A: CONFIRM WITH
  FOLDS, B: CONFIRM): a commit carries, or a knockout recovers, only when all 16 seeds are paired and
  at least 8 of them move (|d| > 1e-6); the read prints INCOMPLETE and no decision unless the main and
  landing anchors and both knockouts hold all 16 seeds. Board claim: SEEDS.md line 175 (PC,
  2026-12-15T21:25:29Z). Knockouts reproduce pre-T5 / main's seed in `_l_cell`'s configuration only
  (persist=False, full_history=False). Driver sha256 after the folds: tests/oracle_attrib3_win32.py 17a897bb3d3e3d2502c695a994b935d51df781d15603d2661787639ef847698a.
- 2026-12-16 ~00:25Z, BEFORE seed 1 (seeds 54100-54115 still unspent; the PC run had not started),
  REPORT-ONLY addition to tests/oracle_attrib3_win32.py (lenses A + B: CONFIRM WITH CHANGES, folds
  applied): while grower.commit_percept runs, a spy on candidate_lifecycle.heldout_prune /
  select_unearned logs per commit group n_post, the window (heldout_prune's own marginal_holdout
  window) and its categories, and per eligible unit cost - base, hp_dropped (before the commit's
  retention / rescue), top-responding category on the slice (train + window rows), its margin and its
  train / window rows; plus groups_judged_units as a cross-check. Hypothesis it reads (another
  thread's, from code): on short post-birth slices a rare-category candidate is pruned as "no worse".
  Groups the commit skips first never reach the spy; a reporting error is logged, never raised.
  `--read` and the decision rule above are UNCHANGED (the new fields are under mech[].commit and are
  not read). Cloud smoke: growth_fingerprint seed 9001 x 600 identical with and without the spy
  (137897836); on knockouts none and oldseed, 30 commits each, groups_judged_units == judged on all,
  0 spy errors. Re-check of the folds: A CONFIRM WITH CHANGES (docstring + this smoke line, applied),
  B CONFIRM. Driver sha256 17a897bb3d3e... -> d0cb5177e19a4eabf9f961b37fcc3269f9ecfcdbf43b2da083f4e3d034cbedd7.
- 2026-12-16 ~01:10Z, AMENDMENT BEFORE seed 1 (seeds 54100-54115 still unspent; the PC run has not
  started). Provenance: a second candidate mechanism from the cloud seed-change thread, read on the
  SPENT seeds 54000-54047 (exploratory, direction only, /mnt/project-files/oracle-unitloss-1216/):
  the G3 tie-order fix bf9ca4581 with the grower's fixed error stop admits fewer first-fit units. It
  is tested here on the disjoint unspent dev seeds. Added to tests/oracle_attrib3_win32.py: knockout
  `oldtie` (DECIDING) = main 697c0961b's select_block AND draw_and_score verbatim (bf9ca4581's whole
  diff; lens B F1: the landing's float64 ranking score must not reach main's float32 1e12 rank). It
  is NOT that thread's drv.py oldtie (score.float() over the float64 score; lens B F2). REPORT ONLY,
  never read by the decision: `fix_a3` (NGSNN.stop_rule = "a3", PR 113's candidate fix, against
  landing none; no FIXED claim, any fix needs its own pre-registered block) and `oldtie_t5off`,
  `oldtie_oldseed` (both parts at once, read against MAIN: seeds equal to main, units gap; lens A F5).
  THE RULE CHANGES (lens A F1), thresholds unchanged: a deciding knockout carries the loss when it
  "recovers" as defined above AND its mean units move toward main (now for oldtie as well as t5off,
  lens A F2; oldseed as before, recovery only). Exactly one carrier: t5off -> (2) dormant
  construction flag; oldseed -> (3) revert route; oldtie -> (4) a stop-rule fix row (A+B design, own
  red, fresh block), the tie-order fix itself stays (O5 determinism). More than one -> both lenses
  read the per-seed mechanism and choose, each route on its own fresh block (at ~21:30Z "both" was
  not attributable). None -> not attributable (step 3 per the 'else'). A t5off that recovers without
  units toward main no longer blocks (3). INCOMPLETE unless both anchors and t5off, oldseed, oldtie
  hold all 16 seeds. Expected (lens A F3): on the spent seeds the cloud's oldtie moved oracle +0.014
  and units +0.27, below the MDE (~0.05), so oldtie may well read "no"; with three deciding
  knockouts a false "exactly one" under the null is up to ~30% (one knockout passes the 75% share
  test ~4% of the time at 16 moved seeds, ~14% at 8): the per-seed mechanism log is read before any
  route is taken. Cloud smoke (synthetic stream): old_draw equals landing's draw on W, b, passes,
  zero on 82 draws (score float32 vs float64, max |diff| 1.8e-6); all knockouts run with 0 spy
  errors; synthetic reads give (4), (3), not-attributable and INCOMPLETE as written. Lenses: A
  CONFIRM WITH CHANGES (F1-F5 applied), B CONFIRM WITH CHANGES (F1, F2 applied). Driver sha256
  d0cb5177... -> f34b7878ff42ef8941e1f011a64c339dc8081cb1f2893053ed8e01c52c1ad3be.
- 2026-12-16 ~02:10Z, REPORT-ONLY addition before seed 1 of the attribution (decision rule and
  deciding knockouts unchanged): row `oldtie_oldseed_t5off` (all three knockouts at once, read
  against MAIN). The cloud bisect thread (real data path, spent seeds 54000-54047, direction only,
  /mnt/project-files/oracle-bisect-1216/RESULT.md) found it equal to main on 48/48 and the three
  effects non-additive (the seed matters only in combination); a win32 row not equal to main on every
  seed would say a fourth difference exists. Non-additivity also bears on the "exactly one carrier"
  branches: both lenses read the combined rows before any route. Driver sha256 f34b7878... ->
  96a95027933719cafbffec8ca9e64d18390af13f7c74e2f8175df13f3b36c480.
- 2026-12-16 ~03:40Z, BEFORE block 3 seed 1 (54200-54247 unspent): ROUTE R3, flag form. The win32
  attribution read "more than one carries" (t5off +0.0134 with units toward main, oldtie +0.0295,
  oldseed only in combination; all three off = main 16/16 win32, 48/48 cloud); under that branch both
  lenses chose to put all three back to main on the percept path (record ORACLE-ROUTE-R3-1216.md).
  Landing side = code commit 6cd4ee7a9 (PR 89; R3 f0830db12 + merge of the other-reds branch
  1f2496d0d); the PC runs the PR 89 head current at seed 1, whose src/ equals 6cd4ee7a9's and
  whose tests/ differ from it only by the re-pins allowed below (its sha goes in the result).
  Flags (module constants, read at construction): neurogenesis_engine.PERCEPT_MAIN_PARITY = True
  (every refit NGSNN seed = the engine seed; NGSNN admit_order="legacy" = main's float32 Eq. 6 score
  and `score + passes * 1e12` topk), T5_COMMIT_LIVE = False (no pending candidate; the refit prune
  runs with eligible=None). Main side stays 697c0961b. Any later commit on growth/, sensorimotor/,
  instruments/memory_diagnostic.py or tests/test_real_percept_stream.py that is not docs-only VOIDS
  the block. Seeds 54200-54247 (n=48), board claim SEEDS.md line 177 (board sha256 00df06cc096f...
  after the claim, 2026-12-16T02:12:27Z); win32, real packs, T4 off, SNDL_LIVE_HOME_GUARD=1, scratch
  NORD_HOME. Drivers: tests/oracle_block3_win32.py sha256 a9f9cacdb88579f2e4dfdde4f23e6f06f26b9c5b25
  a2a34fd5bdaf9cd785381b and tests/oracle_block3_rb6_read.py 4d96827e1970fa9a8c134727341cbe0886bdaa
  27a28692ffb5ba33984d19ee6d, each = the frozen block 2 file with BLOCK = (54200, 54247) the ONLY
  change; their usage text still names block 2 ON PURPOSE (do not copy it). Commands, each once:
  `python -P tests\oracle_block3_win32.py --checkout <main wt> --seeds 54200-54247 --out m3.jsonl`;
  the same with `--checkout <R3 wt> --out l3.jsonl`; `--read m3.jsonl l3.jsonl`;
  `tests\oracle_block3_rb6_read.py m3.jsonl l3.jsonl`; `tests\oracle_block3_identity.py m3.jsonl
  l3.jsonl`. DECISION: the frozen 1212 sections 6 and 8, unchanged (FIXED = outcome A or B, one-sided
  95% LB > -0.03; CAP1 DEAD trigger and rb6 report-only as in block 2). IDENTITY (report-only):
  tests/oracle_block3_identity.py sha256 b467df19313aece74a9e3c2976f8a196031d2950d98352d98238cd68c33
  0da90, basis = the attribution's oracle equality (|d| <= 1e-6), stricter fields reported only; any
  unequal seed voids the identity claim, never the outcome, and opens a fourth-difference
  investigation (first suspect: NGSNN.decide's tie-to-prior, still on); no re-run, no pooling with
  blocks 1-2. Before seed 1: tests/test_oracle_route_r3.py green on win32 at that head; the moved
  win32 pins re-captured under the build key (native_build sidecar) and committed as a tests-only
  dated re-pin (allowed: it changes pin values only, never _l_cell or code it calls; any other
  edit of tests/test_real_percept_stream.py voids). DISCLOSED: refit_seed debt (strict-xfail red),
  O5 tie order reopened on the percept path, T5 dormant (its return must fence births made while
  off); each of T5 / tie order / refit seed returns as its OWN row, red and block. attrib3 rows for
  3f3bacb35 / f83b6e397 crashed (report-only, unread). P3 expiry 2027-03-31. Lenses A and B:
  CONFIRM WITH CHANGES on the build (folded: identity basis and fields, discriminating legacy and
  wiring reds, landing-era restore red, memory_diagnostic and cut-select dispositions by dated
  lines, debts named).
- 2026-12-16 ~04:10Z, AMENDMENT before block 3 seed 1 (no seed of 54200-54247 has run; supersedes
  the landing code sha above): landing side is bdfe42e2a = 6cd4ee7a9 + merge of main 1791791e1
  (5a5802f00; PR 110, ArcExpert retired from the lazy chat roster) + a tests-only strict-xfail red in
  tests/test_one_grower_t5_commit.py (the T5 re-enable guard from PR 114 f7953b57f; T5_COMMIT_LIVE
  stays False; no pin moves). `git diff 6cd4ee7a9 bdfe42e2a` is empty on growth/, sensorimotor/,
  instruments/, engine/brain.py, native/, tests/test_real_percept_stream.py, the three block-3
  drivers and tests/test_oracle_route_r3.py. PR 110's code is reached only through LiveBrain's lazy
  reasoning bridge (first chat turn), which _l_cell, CAP1 and rb6 never call; the removed class drew
  no RNG. Main side STAYS 697c0961b (1791791e1 also carries PR 79/96 engine/brain.py and reservoir
  changes; not adopted as the comparator). VOID SCOPE widened from here on: a later commit on
  engine/brain.py or native/ (besides the paths above) also voids. Before seed 1:
  tests/test_oracle_route_r3.py green on win32 at the run head under the same build key. Lenses A
  and B (one Opus review, both lenses): CONFIRM WITH CHANGES (this line).

## Sample size (P1)

Added 2026-12-17, AFTER blocks 2 and 3 ran (selected battery R-NO-SECTION on landing-batch-r3-1216b/c).
DISCLOSED P1 OMISSION: the sample-size gate's R2 has matched this file since ae603096f (2026-12-14,
the word "pre-register" in "If C again"), before block 2's seed 1, so this section was owed at freeze
and was missing. Writing it now does not cure that omission; it records the sizing the blocks
actually used and changes nothing: no seed count, margin or read rule moves. This note adopted the
1212 read (sections 3, 6 and 8) and the same n = 48 but did not cite 1212 section 4; section 4 is
where that n comes from, restated below.

- One-shot: each block is a single fixed-count paired read with one look, no interim read and
  no pooling across blocks (sections "Read" and "If C again" above).
- Measured SD: planning SD of the paired difference d = 0.07 (1212 sec 4: the landing diffs spread
  about 0.04, doubled for the unknown main pairing). POST-HOC CHECK (result data, not part of the
  sizing): block 2's PC read (read1.txt of the 2026-12-15 win32 run, outside the tree) gave sd
  0.07485 (mean -0.02003, lower bound -0.03816, n 48), inside the 0.08 the target covers; block 3
  had d = 0 on 48/48 (ORACLE-BLOCK3-RESULT-1216.md).
- Effect: the non-inferiority margin 0.03 (FIXED = one-sided 95% lower bound of mean d > -0.03),
  one-sided alpha 0.05, power 0.80 at a true difference of 0.
- Target: n = ((1.645 + 0.842) x 0.07 / 0.03)^2 = 33.7, about 36 with the t correction; n = 48
  seeds per block (54000-54047, then 54200-54247), which covers SD up to 0.08 at that power.
