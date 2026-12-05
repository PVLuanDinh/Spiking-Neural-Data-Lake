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
