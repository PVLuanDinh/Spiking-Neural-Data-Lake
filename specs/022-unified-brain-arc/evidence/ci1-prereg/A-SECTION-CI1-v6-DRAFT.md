# A-SECTION r2 (BOUND: both reviewers confirmed r1; r2 adds only reviewer B's R1 fix and the final re-pin; folds REVIEW-A-ASECTION-CI1-v6 r1/r2 and REVIEW-B-ASECTION-CI1-v6) to CI1 PREREG v6 (binds to frozen sha256 1ee6d48e50df0f220097ed7d404306450c2cb4df11ba092e4d257a7d4de1d408)

Pins and judgements for the CI1 driver, BEFORE any calibration datum. Owes both reviewers' acks on its own sha; revisable
only before the first calibration seed runs. It never redefines a rule of the frozen text.

## Build (branch claude/project-thread-gseyoc, local; FINAL head ca02ab8de2810bc6b1f0f2f45ed22d4b9edd5680 (re-pinned before the first calibration seed))
- Brain changes: c751b8bf width-700 percept journal tag; bdd79b93 the projection as the second schema of the ONE input-map
  class (EncoderInput.projection, ci_in.projection.v1, schema-dispatched from_record, 4 reds); 1c61c03c + 8abbd97c
  set_percept_origin("replay") and the "skipped" sink outcome (consumes the pseq, never a fault or latch); 9be83628
  Brain(class_vocab=K), the CI1 brain uses K = 20 (class labels hydrate across a reopen); d01a8424 encode_latency clamps a
  count above 1 at step 0 (raw SHD counts crashed the fear faculty); dc323486 merge of CI0's build (claude/ci0-build-1203).
- Instruments: ci1_stream (0b6795a5), ci1_arms (dd1051a2), ci1_eval (79fa0a87), ci1_ledger (0f6504e6), ci1_census
  (d42dc296), ci1_store_audit (353273d9), ci1_driver (e8c77a5c, 06a6a85d, 3d5e9392). Runner: lanes/tickets/CI1-CLASS-INCREMENTAL/run_ci1.py
  (one NEW process per task, P4b).
- e-prop: a7b52b6e (per-step option) is not used by CI1 (its grower is not an e-prop learner); listed for completeness.

## Judgements owed (builder's proposal; both reviewers rule)
J1. **Nine stores found by the s3.8 runtime census** (brain _cf_prev, _explore, _gsm_prev, _ll_tasks, _patterns,
    _task_film, _task_pref, _xmodal_bound_hist; the arm learner's prototypes) carry the builder's PROPOSED dispositions in
    ci1_store_audit.TABLE (3d5e9392), all CANNOT CARRY, read from brain.py: the grower's ONE feed is _wake_tick's
    self.grower.observe(res["percept"], cat) with cat = the class label under CI1 and res["percept"] = the harness frame
    (attention off); none of the nine is an argument of that call or of the refit. Each row names its own consumer (its own
    model, action selection, telemetry or a constant demo). Reviewers ack or overturn each row before data.
J2. **Arm R's schedule** (s4 "same total training steps per task as E"): one replayed recording after each live one, the
    live list truncated so the task's total recording count equals E's (ci1_driver.schedule). Alternative reading: replay
    added on top (more steps than E). Builder proposes the equal-count reading as written in s4.
J3. **The 0b 2b invariance record compares accuracies AND a sha256 of the grower model** (W, b, beta). The frozen text
    names byte-equal accuracies; on small synthetic runs a planted phi -> grower leak did NOT flip a dev decision but did
    move the weights, so accuracy alone was not shown to catch the planted red at that size. The fingerprint is a
    strengthening, never a relaxation.
J4. **R-L1's ACC-inflation half** ("R-L1 must also INFLATE ACC on a planted-leak run") is measured on the calibration block
    with a planted past-class recording; not yet run.
J5. **Reach count** (s3.5, D14 method on CI1's workload): built in run_task (3d17ed37): P = the brain's counted
    reservoir percepts and KT = the pool's kernel tick index, both taken from after construction to after eval within ONE
    brain lifetime; ok iff dKT == T_in x dP. The per-task reopen rebuilds the KernelTick between tasks, which is outside each
    window, so the campaign's rule is the sum over tasks of per-task windows (the re-frozen sum-over-rebuilds form). Holds in
    tests/test_ci1_driver.py with P > 0.
J6. **Eval cost**: every task evaluates all 1,787 dev recordings x 100 bins (s3.2); about 0.18 M pool steps per task per arm.
    Disclosed for the calibration timing.

## Pinned values
- Seeds: calibration 741_001-741_004; counted 742_000 + r; reserve 743_000 + r (0b 8b; ci1_stream.seed_block refuses others).
- M = 20 per class (s4). class_vocab = 20. Front end: PROJ, N and c fit in one pass over task 1's recordings.
- CI0: PREREG sha12 3045f0ec6dce (+ A-sections 1-3; the RSS ruling: handle read not built, 3.22 GiB under the 4 GiB cap).

## r1 folds (code 6a5eb1e5)
- J1 (A): the s3.8 census also covers the state the refit reads: _growth_stop (known positive after a refit) and _lp, and
  the grower's trajectory / baselines / _placement lists; proposed CANNOT CARRY (scalar evidence, no sample or latent),
  disclosed as a cross-task capacity channel (the gate decides whether the scored grower grows). Census scope, disclosed:
  lists/deques of >= 2 items on the Brain, the arm loop, the arm learner and the grower, plus the named refit-read objects.
- J1 (B1): the reflex gate can drop a fed frame (AutonomousArm.step returns unit=None on contact), and carried action state
  can move the arm; so each task reports fed, observed (ledger inputs), feed refusals and idle drops, and **observed != fed
  VOIDs the task** (run_task raises). J1 (B2): ledger site (i) asserts each observed frame is byte-equal to the fed frame
  with the fed label (planted substitution caught). Idle ticks after the last recording feed the grower nothing.
- J2 (A and B): replay is a seeded, class-balanced draw over ALL stored past classes, n_replay = min(store, live // 2);
  the live list is cut class-balanced (seeded) to len(live) - n_replay; one replay follows each live recording. Disclosed
  bias: R's live list shrinks by up to half (about 40 of ~500 at task 2, about half by task 10), which handicaps R against
  E and against P_NAIVE's VOID floor; per-task n_live and n_replay are reported.
- J2 (B4, enforcer): the replay store is now IN the arm's lake as frozen 8c(ii) says: ci1_driver.REPLAY_STATE holds raw
  frames, v1 codec, M = 20 per class (no recording ids outside the lake; the runner keeps only results).
- J3: a model-sha mismatch is a red even when accuracies tie (registered accuracies stay the primary check).
- J4: R-L1's ACC-inflation half must fire on the calibration block BEFORE any counted seed (pre-data gate).
- J5: a failed reach VOIDs the task (run_task raises; never recorded as counted); a planted uncounted pool step reds
  (tests/test_ci1_driver.py). The window includes eval's pool steps (D-450 add. 3's train/eval split: eval steps the pool
  through the same counted route, so P counts them; the planted-B uncounted step is the red).
- J6: the 2b row's reason names the eval pool drive.
- d01a8424 identity: for inputs in [0, 1] encode_latency is byte-identical to before (tests/test_latency_saturation.py
  test_values_in_the_unit_interval_are_unchanged); the default brain's percepts are in [0, 1].
- set_percept_origin("live") is legal (Brain.PERCEPT_ORIGINS = ("live", "replay")).

## r2: reviewer B's R1 (the one blocker) and the final re-pin
- R1 fixed in ca02ab8d: the ledger counts an input only after the engine's observe returns, and run_task VOIDs a task whose
  _neuro_feed_refusals moved or whose observed != fed; a planted raising observe VOIDs (tests/test_ci1_driver.py).
- Final build head: ca02ab8de2810bc6b1f0f2f45ed22d4b9edd5680 on claude/project-thread-gseyoc (local, not pushed). Every commit cited above is an ancestor of it;
  the runner run_ci1.py and this A-section are read at that head. Any code change after this line and before the first
  calibration seed needs a revised A-section (new sha, both acks).

## r3 (DRAFT, owes both acks): v7 size amendment and the speedup
- Binds additionally to PREREG-v7-SIZE-AMENDMENT-DRAFT.md sha256 96bc294f2fc01e1cb3f2dba2b97d881c9c803d3c5bf16de8e2cb4af8e0f40ab0 (owner ruling "1", 2026-12-04 16:41Z).
- New build head: c5b0cd0621149bf4f03b2ac0482fb78d13760b72 (adds 342cdc05 math.sumprod in three hot loops, c5b0cd06 v7 caps). No other code change since ca02ab8d.
- J2 on the capped list (reviewer A r3 fix; supersedes r1's "about 40 of ~500 at task 2, about half by task 10" bias line):
  n_replay = min(store, 100 // 2). Task 2: store 40, so R trains on 60 live + 40 replay against E's 100 live; task 3 on:
  store >= 80, so 50 live + 50 replay. M = 20 of the 50 per class seen = 40% of each past class kept. The live handicap
  now arrives at tasks 2-3, not task 10.
- Reported accuracy is labelled "on the fixed 300 dev subset" everywhere (reviewer A note).
- J6 replaced: eval scores the fixed 300-recording dev subset (~350 s per task at 342cdc05), not 1,787.
- r2's binding to ca02ab8d is superseded for calibration by this head once both reviewers ack r3; no calibration seed has run.
- Numerics at the new head (reviewers A and B note): 342cdc05 changes default-path arithmetic (extended-precision
  sumprod), so byte-pins taken on older heads are head-specific. Re-run green at c5b0cd06 (xdist, 2026-12-04): every
  test under tests/ that pins a sha256/hexdigest AND touches make_brain, _mathutils, growing_learner or eprop_shd
  (test_ci0_presize, test_ci0_refit_scope, test_ci1_*, test_ci_in_input_map_restart, test_cockpit_actuation,
  test_eprop_perstep, test_g0b_route_consumption, test_g1c_real_pool, test_g5_readout_cells,
  test_g8_checkpoint_translation, test_grower, test_interoceptive_*, ...) plus the replay/hydration set
  (test_binlog_resident_replay, test_r2_replay_hydration, test_replay_hydration_instrument, test_growing_learner_restart).
  The full battery runs once at the end (F17), before any push.
- Correction to the bound amendment's D1 "Direction" sentence (reviewer A, non-blocking; recorded here so the amendment
  keeps the sha both reviewers acked): the direction is NOT known in advance. R keeps a larger share of each past class
  but loses 40-50% of its live data; the two pull opposite ways, and the net effect on g and on the VOID is measured on
  calibration, not assumed. Where the amendment's sentence and this line differ, this line governs.

## r4 (DRAFT, in build; owes both cloud reviewers' acks before seed 741_001)
Owner rulings, 2026-12-05 01:19Z, verbatim "I approve all as recommended" (on the coordinator's list: CI1 option 3 and the two
frozen-text items):
- R4.1 Order: the widening pilot takes the machine first; CI1 builds its missing calibration checks meanwhile; then the full
  four-seed calibration (~90 h wall at ~7 concurrent runs on 31.8 GB).
- R4.2 Plant-visibility bar (CALIBRATION-EXPECTED s3 / s9 "proposed" 3 pp): the CLAIM effect stays 3 pp; a planted fault
  (3.3-3.5, 2.6's label-fit plant) must move its reading by >= 2 x SE on the fixed 300-recording dev subset (about 6 pp,
  SE printed per seed), so a weak plant cannot read as "blind". The other three s9 numbers (3-of-4 seed rule, inflation
  floor, at most 1 miss) are ruled as written.
- R4.3 Case 2.20: the 3 GB boot-read bound becomes the 4 GiB cap of the owner's CI0 RSS ruling.
Re-cites CALIBRATION-EXPECTED-DRAFT.md sha 3b6d53458026 with these re-reads: seeds 741_001-741_004 (not 4_100_00x); 2.20 at
width 700 and v7 event counts; 2.11 KT = T_in x P with T_in = 1, train and eval counted SEPARATELY with planted call B;
chance bands on the 300 dev subset. Two-phase sizing: LP = max E_SCOPED peak, LP_D = max E_DEFAULT peak over the four seeds.
- R4.4 (re-read, 2.1) `_native` pyd pin: 81e1208d4041 is the binary of the pilot/int3 trees (ci-in-pilot-1201,
  sndl-int3-1101, arc7-close-1130); the build tree ci-in-build-1201 carries ONE `_native*` file, sha12 97ad839a5cd0,
  identical to res-widen-1203's (rebuilt with the widening). The pyd is gitignored, so HEAD does not pin it: r4 RE-PINS
  2.1 to 97ad839a5cd0 (the loaded module is hashed, and every `_native*` file present is listed beside it).
- R4.5 (2.1) The runner header is fail-closed: CI1_HEAD and CI1_PYD_SHA12 must be set and match (CI1_DEV=1 only for smoke
  runs), the calibration script refuses to start without them, and the header records the runner's and the script's own
  sha12 (both live outside git). Brain-side pins (persist, ear-off, KernelTick/torch/python threads, PYTHONHASHSEED,
  NORD_HOME, peak working set at the end of reopen) are asserted in `ci1_driver.brain_header` right after construction.
- R4.6 (2.3 named reds, dispositions) Built in `ci1_driver`/`ci1_stream`/`ci1_eval`, each with a planted test that fires its
  own tag: LT0 (pool W_in re-derived from the seed), LT1 (input-map P re-derived from the seed), LT3 (the front-end fit, the
  one learned input stage, sees task-1 classes only), R-D1 (the runner opens every data path through `refuse_test_split`),
  R-T1 (the eval set spans all 20 classes), R-S1 (a presized arm's printed L equals its unit count), R-IN-K1 (buffered
  transitions == observed - recordings opened), the s7 scorer red (a width-5 beta scores 20 classes by id), R-PERSIST and
  EAR-OFF (brain header). R-D2 is SUBSUMED by EAR-OFF: no model loads on a CI1 brain, so a speaker check would have no
  live caller (P3); its plant is the EAR-OFF plant. R-P1 MOVES to plant 3.5: it needs arm results and a lake-record filter
  (the lake has no delete API; the plant copies the home and drops the grower/readout records). LT2 is PREDICTED
  UNREACHABLE: a never-trained class has no fitted column (zero targets give a zero column), so a label-fit P cannot raise
  its accuracy; the harness runs the LT2 plant once on seed 741_001 and, if it does not move LT2 above the band, LT2 is
  DELETED per P8 (a criterion with no reachable red is deleted, not weakened), never kept as a pass.
- R4.7 (disclosure, cloud reviewers 2026-12-05 via the one-grower build) The percept grower's `_refit` builds
  `NGSNN(..., seed=self.seed)` at every refit, so each refit replays one candidate stream and can admit a byte-identical
  unit twice (measured on a T1 fixture: once on seed 9000, three times on 9002, in 600 ticks). The same code is in CI1's
  frozen grower, so E's raw L_peak, and every arm presized from it, MAY count duplicates (inferred, not measured on CI1).
  CI1's grower is NOT changed: every task result reports `n_units_distinct` (unique (W | b) rows by bytes) beside raw
  `n_units`; LP/LP_D and R-S1 stay on the raw count as frozen, and the calibration record prints both per task and seed.
  The fix (each refit seeded from seed and ledger batch id) lands in the one-grower stack after CI1. If one-grower T3
  (gated admission, PR 23) reaches main before CI1's data or claim, this A-section re-reads the grower path first.
Build list and code head: filled in when the build closes.
- R4.8 (3.4, disposition) The E-reservoir plant (phi' = Binomial(8, p_u)/8) has NO reachable effect on CI1: the grower's
  one feed is the raw 700-wide frame (J1), and the eval path `ci1_eval.score_recording` reads only the grower's W, b, beta.
  Runtime evidence, not a static read: `test_invariance_record_restored_vs_reset_pool` gives byte-equal accuracies AND a
  byte-equal grower sha256 with the pool restored vs reset, while its planted phi -> grower stub breaks both. So 3.4 is
  blind by construction and the E-reservoir neuter (3.6) is UNREADABLE, not "not charged". Proposed: 3.4 is DELETED for
  CI1 per P8 (no reachable red), the E-reservoir neuter is not run, and the record states that CI1 measures the grower and
  its readout, not the reservoir. The s3 table's "blind = HALT" rule would otherwise halt on a cell that cannot move by
  design. Reviewers ack or overturn before data.
- R4.9 (3.5 / R-P1, built) `ci1_driver.drop_growth_records` copies the cell home and rewrites the copy's lake without
  _T_GROWTH / _T_GROWTH_DELTA (the readout state rides in the growth blob); it refuses a home with none. The runner's
  `--plant r_p1` reopens task 2 of E_SCOPED from that copy and runs tasks 2-10 on it. The calibration script runs the
  3.3 (E_NOGROWTH) and 3.5 cells on EVERY seed, as 3.3 requires (it ran 3.3 on 741_001 only). Planted test: old-class
  accuracy falls on the dropped copy (synthetic data).
- R4.10 (2.14, built) R-PRUNE, the prune-ON control, R-6b (scoped head keeps its past-class columns) and R-P9 (P_NAIVE's
  past columns move after a refit) are asserted per task. The past-column hash covers only the units present at the reopen
  (grown units start at 0 by `_freeze_past_columns`) and maps -0.0 to 0.0: the freeze restores value-equal columns whose
  zero sign can flip, which read as R-6b drift on a real two-task E_SCOPED run before the fix (measured on the synthetic test fixture, seed 741_001).
  Pre-seed harness (`ci1_preseed --run`): SUMMARY OK, 38 rows, 0 owed.
- R4.11 (2.5, built) Arm `E_LEAK` = E_SCOPED's body (scoped refit, scope token) fed R's replay store, the SAME object and
  schedule arm R uses, with origin "live" instead of "replay", so no origin exemption applies. It sits outside SCOPED_HEAD
  so R-6b reports rather than voids it. Planted test: the run completes, the ledger reports past-class inputs and the
  past-class columns move. The calibration script runs it on 741_001; the case reads ACC_final(E_LEAK) - ACC_final(E_SCOPED)
  against the 3 pp inflation floor (ruled as written in R4.2).
- R4.12 (0a row J and s4, built) Arm `J`: task 1 builds the same front end; task 2 is ONE joint fit over all ten tasks'
  recordings (seeded shuffle), unscoped, l_max = LP; refused past task 2. Run on every seed. s4: every task result now
  carries `pool_digest` (sha256 of the pool's continuation at task end, `engine.brain.reservoir_carrier`) and `kt_end`;
  `run_ci1.py determinism` runs an arm's 2-task slice twice in fresh processes and HALTs on any differing field except
  timing, RAM and paths. Disclosed simplification: an END-state pool digest stands in for s4's per-task phi-SEQUENCE
  digest (deterministic dynamics; the only miss is a diverged sequence that re-converges byte-equal).
- R4.13 (OPEN, ordering) CALIBRATION-EXPECTED s2/s3 run seed 741_001's gating cases before seeds 2-4 are spent, but the
  owner-ruled two-phase sizing (LP = max E_SCOPED peak over all four seeds) needs Phase 1 on every seed before any
  presized arm or plant can run. Proposed reading: Phase 1 (E_SCOPED, E_DEFAULT) is MEASUREMENT on all four seeds; every
  gating case (s2 instrument cases, s3 plants, 2.5, s4) runs on 741_001 and is read BEFORE Phase 2 starts on seeds 2-4.
  The script does not yet enforce that stop; it is built once the reviewers pick a reading. [Reading confirmed by
  reviewers A+B 2026-12-05 and BUILT: see R4.18.]
- R4.14 (2.6 / LT2, built; supersedes R4.6's LT2 clause) Two findings, both measured on synthetic data: (a) the frozen
  plant (a label-fit P forced past LT1) is BLIND by construction: P feeds only the pool, off the grower's route (J1), and
  the planted run gives byte-equal accuracies and LT2 (`test_2_6_lt2_label_fit_p_plant_cannot_move_the_grower`); (b) a
  POOLED band over all future classes is blind to a one-class leak (3 hits of 89 against a band edge of 9). So LT2 now
  reads PER FUTURE TASK, as CALIBRATION-EXPECTED's "above the band on >= 1 future task" says: hits on task k's two
  classes against the binomial (n_k, 1/20) upper 97.5% edge, every task t < 10. Proposed replacement plant, with a
  reachable red: the scorer ranks one future class first, and LT2 goes above the band on that task
  (`test_2_6_lt2_reads_above_the_band_on_a_planted_future_column`). LT2 is therefore KEPT, not deleted; the label-fit P
  plant is deleted per P8 (no reachable red). The real-data run on 741_001 still happens on the first lock turn. [The scorer-rewrite plant and the
  uncorrected band are SUPERSEDED by R4.16.]
- R4.15 (code head) Build commits this round, after 390c62ce: 5a300ea2 (2.14), 175b0441 (3.5), a18f74aa (s4 fields),
  b4cd3ab2 (2.5 E_LEAK), 286873cc (J), 5a003c2e and the LT2 per-task fix. Pre-seed harness: 44 rows, 0 owed.

## r4 round 2 (DRAFT, cloud build 2026-12-05; owes both cloud reviewers' confirming read before seed 741_001)
Reviewers A+B (pre-data, at b74b992a), relayed by the coordinator. Deleting the label-fit P plant (R4.14) and the 3.4 phi'
plant (R4.8) is CONFIRMED by both. Built in the cloud on synthetic fixtures only; no real seed read.
- R4.16 (2.6 / LT2, supersedes R4.14's band and plant; R4.6's "zero targets give a zero column" is CORRECTED here)
  (a) BAND: the per-task reading made m = 45 one-sided comparisons per arm per seed at 2.5% each with no correction. The edge
  is now the binomial (n_k, 1/20) quantile at 1 - 0.025/m, Bonferroni over every (t, k) pair read for the arm on the seed
  (`ci1_driver.lt2_m`: 45 for a ten-task arm on the 300 dev subset, 9 for J, which is read at t = 1 only because its task 2
  trains all 20 classes). m and alpha_each are printed in every reading. Edges: n_k = 30 gives 7 (uncorrected 4), n_k = 10
  gives 4 (was 2), n_k = 90 gives 12 (was 9).
  (b) EXACT CHECK, DEVIATION FROM THE REVIEWERS' FORM, for their ruling: "every not-yet-trained class's beta column is exactly
  zero" FALSE-REDS ON CLEAN RUNS. The grower's online delta readout (`OnlineReadout.learn`) applies a softmax gradient to
  every column it does not freeze, and the engine freezes only classes it has seen, so never-trained columns leave zero
  between refits. Measured on the synthetic fixture (seed 741_001, 30 recordings per task, no plant): E_SCOPED and E_DEFAULT
  both show future columns nonzero at the end of tasks 2 and 3 (e.g. E_SCOPED task 3: 14 future columns nonzero, in two
  groups of byte-equal columns, 0.364 and 0.287 abs max). The decision row is therefore the grower's OWN category set
  (`NeurogenesisSelfImprove._categories`: every class it was shown as a target, restored at hydration): LT2 is RED when it
  holds any not-yet-trained class (`ci1_driver.lt2_exact` -> `seen`). Planted red: a future class in that set
  (`test_2_6_lt2_exact_check_reds_on_a_planted_future_category`); the drift itself is pinned by
  `test_2_6_the_online_readout_moves_a_never_seen_column`. The beta columns are DISCLOSED per task (`beta_nonzero`,
  `beta_patterns` = distinct byte patterns among the in-width future columns), not judged. Disclosed consequence for the
  scorer: untrained columns move together and can win an argmax on a clean run.
  (c) SCORER ARTIFACT: hits on a future class the grower never saw (`hits_unseen`) are reported per task and NOT counted
  against the band; `above` reads hits - hits_unseen. So the band can only move when the exact check has fired; it is kept
  beside it as the magnitude of a leak's behavioural effect.
  (d) PLANT (replaces the scorer rewrite): `run_task(plant="lt2_leak")` inserts 5 training recordings of the lowest class of
  task 3 at seeded positions into task 2's training (`ci1_driver.lt2_leak`); runner `--plant lt2_leak`, run on 741_001 as a
  gate cell (2 tasks). Synthetic: the exact check reds on exactly that class, the ledger's input site sees it, and the
  corrected band reads 5/9 against an edge of 4 (above) (`test_2_6_lt2_stream_leak_plant_moves_a_future_column`).
  POWER LIMIT, stated before data: on real data n_k is about 30 per future task on the 300 dev subset, so the corrected band
  needs >= 8 of 30 hits, i.e. at least 8 of the leaked class's ~15 dev recordings won after only 5 training recordings. Its
  power there is UNMEASURED; 741_001's plant cell reports whether it crosses. If it does not, the record says the band cannot
  see a 5-recording leak at n_k = 30 and LT2 rests on the exact check alone (the band is never the decision row).
- R4.17 (s4) The determinism repeat compares a per-task GROWER STATE DIGEST: `model_sha256` = sha256 over the grower
  model's W, b and beta bytes (little-endian float32) at task end, beside `pool_digest`, accuracies, n_units and kt_end.
  A missing or None digest on any task of either repeat is a HALT (a vacuous compare), and the verdict names the fields.
- R4.18 (R4.13 ordering, BUILT in `run_ci1_calibration.sh`) Phase 1 (E_SCOPED, E_DEFAULT) runs on all four seeds as
  MEASUREMENT and fixes LP / LP_D. Then every gating cell runs on 741_001 only (presized arms, E_REFIT, F, PERMUTED,
  3.3 E_NOGROWTH, 3.5 R-P1, 0a J, 2.5 E_LEAK, the 2.6 LT2 leak plant, the s4 determinism repeats, the 0b 2b invariance
  record via `run_ci1.py invariance`), and the script STOPS
  (exit 3, GATE-PENDING list) until GATE-READ names the current CI1_HEAD. Phase 2 then runs seeds 741_002-741_004.
  VOID RULE: a gate failure that forces a code change touching the E arms, the stream, the driver or the eval path VOIDS
  Phase 1 on all four seeds; a change touching only presized arms or plants keeps it. Enforced mechanically: Phase 1
  records its head, and a new CI1_HEAD is refused unless the reviewers' "OLD NEW" line is in PHASE1-KEEP; gate and Phase 2
  cells sit under h_<head12>, so a new head reruns all of them.
- R4.19 (record notes) (a) s9's "at most 1 miss" is ruled as written (R4.2) but now counts over a SMALLER plant set (3.4
  and the label-fit P plant deleted; LT2's plant is the stream leak), so one miss is a larger share of the plants than when
  ruled. (b) The restored-vs-reset invariance check (0b 2b, R4.8's evidence) runs ONCE on real 741_001 in calibration (gate cell,
  E_SCOPED tasks 1-2, `run_ci1.py invariance`, HALT if unequal) and stays in the battery
  (`test_invariance_record_restored_vs_reset_pool`); R4.8's deletion of 3.4 holds only while that check reads equal. (c) Presized controls are sized to
  the RAW L peak (R4.7: duplicates counted); this is conservative for g (controls get at least as many units as E's
  distinct units), and n_units_distinct is printed beside it.
- Code head for this round: 38a63c98 (LT2), 6ce81389 (runner, script), e6e8bf8d (this text, `invariance` command).
  Run in the cloud (Python 3.14t, 4 cores, synthetic only): tests/test_ci1_*.py + test_ci0_presize.py, 90 passed;
  `ci1_preseed --run`: SUMMARY OK, 47 rows, 0 owed. NOT run: the full battery, run_selfchecks, the timing/pool tests, any
  real-data cell; run_ci1.py's new paths were syntax-checked only, and the calibration script was exercised with a stub
  interpreter. All owed on Luan's machine.
- R4.20 (confirming read of 37fddb36: reviewers A and B both CONFIRM; R4.16's exact check on the grower's category set is
  ACCEPTED; conditions folded here)
  (a) DECIDING ROW, stated plainly (B): LT2's exact check (`lt2_exact.seen` non-empty on any task = LT2 RED) is the ONE
  deciding row of case 2.6. The Bonferroni band is a REPORT beside it (the leak's behavioural size); it never passes or
  fails 2.6 on its own.
  (b) WHOLE-RUN COVERAGE (A's condition): CI1 reopens the brain at every task, so the category set must not be
  per-process. Confirmed in code: `NeurogenesisSelfImprove._categories` gains every class at `observe` and is refilled
  by UNION at construction from the lake's percept events (`restore_transitions` <- `hydrate_transitions`, "every eligible
  category"). Red: a task-5 class leaked into task 2 is still named by the exact check at the end of tasks 3 AND 4, after
  two reopens (`test_2_6_lt2_exact_check_still_names_a_task_2_leak_after_two_reopens`; the plant's source task is a
  parameter, `lt2_leak(from_task=)`, 3 in calibration). With hydration's categories emptied the test fails (it errors
  earlier, on the run itself), so it is not vacuous.
  (c) UNSEEN-CLASS WINS BESIDE ACC (B): every task result carries `unseen_wins` = dev predictions whose argmax is a class
  the grower never saw, split into wins on that class's own recordings (`on_future`, kept out of the band) and wrong
  answers on other classes' recordings (`on_other`, already inside ACC as misses); the runner prints them per task
  beside ACC. Counted from the ONE eval pass (`ci1_eval.accuracy(..., preds=)`), no second scoring.
  (d) PHASE 1 KEEP (B): the keep line must be "OLD..NEW FILES", FILES = `git diff --name-only OLD..NEW` on the build tree;
  the script recomputes it, refuses on any mismatch (printing the exact line to write) and logs every keep to done.log.
  Stub-tested: wrong file list refused, exact line accepted. Cloud at f14b1311: 92 CI1 tests pass; `ci1_preseed --run`
  SUMMARY OK, 49 rows, 0 owed. Not run here: full battery, run_selfchecks, timing/pool tests, real data.
- R4.21 (reviewer B, low, on de9f5eee; both reviewers CONFIRM de9f5eee) The keep check could not see changes OUTSIDE git:
  `run_ci1.py` and `run_ci1_calibration.sh` live in the ticket folder, not the build tree. Phase 1 now also records their
  sha12 (`phase1/tools`, the same values every run header prints as runner_sha12 / calib_sh_sha12). If either differs
  from the current files, at the same head or a new one, the script refuses unless the keep line ends with
  " runner:OLD12>NEW12 script:OLD12>NEW12" (both fields always written); it prints the exact line. Stub-tested: a
  runner change at the same head refused, then kept with the printed line; a head change after it needs the files and
  both tool fields.

## r5 (DRAFT): step 6 claim analysis and the owner's seed cap (owes both cloud reviewers' re-read)

- R5.1 OWNER VALUE, 2026-12-05 08:32Z (Luan, decision card relayed by the coordinator): the counted-seed CAP of s9
  is **16**. Stated with the card: if calibration's measured SD means 16 cannot reach power .80 at the 3 pp effect,
  `ci1_claim.py design` reports INCONCLUSIVE-BY-DESIGN and the cap returns to the owner BEFORE any counted seed.
- R5.2 The claim analysis is `ci1_claim.py` (this folder; s5 endpoints, g, VOID bound, s9 single-bar OBF design). Round 1
  (both reviewers CHALLENGE on bf942ef9) folded: n0 = the fixed-sample n with looks {max(5, ceil(n0/2)), n0, cap};
  guard (a) with futility OFF; mde beside every verdict, RED-AT-CAP only when mde <= 3 pp else INCONCLUSIVE; interim
  FUTILE ("a 3 pp surplus is ruled out at look k") only where the look's mde <= 3 pp, RED (R-A) only for t vs 0 <= -c_k;
  design frozen once (`design --write`), `decide --design FILE` prints its sha256; exact t(0.80, df); VOID read only at
  registered looks; F's max-over-t note. Example output for reviewer A's re-read (s_pilot 0.02, cap 16, NOT a
  measured SD): sigma_plan 0.0346, n0 10, looks [5, 10, 16], c_k [8.78, 2.58, 1.81], power 0.942, planted-null PASS
  rate 0.0542 at x1/x2/x0.5 (equal by construction: the t statistic is sigma-free and the guard reuses one stream;
  0.0542 is 2.8 MC SE above .05 at 20,000 draws, inside the 1.5 x ALPHA gate).
- R5.3 Owed before seed 1 of the counted block: both re-reads of R5.2; `design --s-pilot <calibration sd_g> --cap 16
  --write` after calibration and its sha256 pinned here.
- R5.4 Reviewer A CONFIRM on 7528c8d6, with three folds: (1) the three s9 null gates are kept and printed, but for a
  t-based design they are ONE check (t is sigma-free); each now draws its own stream (SEED+2, +3, +4) so they read as
  three Monte Carlo replicates; (2) DRAWS = 200,000 for the frozen design, the null rate printed with its MC SE: same
  example (s_pilot 0.02, cap 16) gives c_k [8.96, 2.65, 1.83], power 0.940, nulls 0.05009 / 0.05031 / 0.04997, MC SE
  0.00049, so the 0.054 at 20,000 draws was tail-quantile noise, not a boundary bias; (3) simulate() applies futility
  without decide()'s mde condition, so the simulated power is slightly conservative (futility can stop runs decide()
  would continue). Next read: the frozen design file after calibration.
