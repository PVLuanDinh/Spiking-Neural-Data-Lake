# CI-IN-PROJ PRE-REGISTRATION r4 (FROZEN; text before data; nothing built)

2026-12-01. r3.1 stays frozen (sha256 c708a12d...) and is SUPERSEDED, not edited: its sec. 7 re-cut trigger fired on
the pilot (k = 0.05 / 0.0319 = 1.57 < 2; FREEZE-CI-IN-PROJ.md pilot addendum). Owner pick for the re-cut, verbatim:
"1st card" = "Score whole recordings". r4 = r3.1 with the RS endpoint changes listed in sec. 0a; every other rule,
bound, arm and margin is r3.1's, unchanged. Reviews of r4 (reviewer A thread message 2026-12-01 03:51 UTC;
REVIEW-B-r4-1201.md): fix the listed wording, then freeze with no further review [R4A/R4B tags]. New freeze record;
NEW pilot on seed block 9100-9104; the r3.1 pilot data (seeds 9000-9004) informs nothing in r4 beyond triggering it.

## 0a. What r4 changes and why (complete list) [R4A, R4B]
1. RS reads ONE vector per recording (4 segment means, concatenated in time order) instead of a per-frame probe with a
   vote [owner re-cut pick]. Reason: the per-frame probe sat near chance (pilot PROJ 0.098, RAW 0.145, chance 0.05) and
   its projection-draw noise (0.032) left k < 2; segment-averaged state is the standard reservoir readout. Expected, not
   claimed: higher RS and lower noise.
2. Probe passes E: 3 -> 30. Reason: the training set shrinks from ~475,000 frames to ~4,750 recordings (pilot scale),
   so 3 passes would give the probe ~1% of its former number of updates; 30 passes give 143,000 updates, the same order
   as the old per-frame regime, fixed before the pilot.
3. Probe width n4: 700 -> 2800 in EVERY probe arm, so no arm's input (largest: RAW at 4 x 700 = 2800) is squeezed by
   the probe's fixed random layer; this removes a bias toward green on R2' [R4 fix 1].
4. Scoring: argmax of `predict` per scoring recording, ties to the lowest class id (no vote) [R4 fix 4].
5. RE-CUT CAP [R4 fix 3]: this is the LAST self-chosen re-cut. If the new pilot gives k < 2, nothing is re-cut by the
   thread; the result goes to the owner, who decides.
6. k is computed from the POINT estimate of the pilot's SD of RS(PROJ) - RS(AA) (k = 0.05 / SD), stated before the
   pilot [R4 advisory].
- Disclosed consequence: segment features keep coarse frame order (4 segments) in every arm, so the route endpoint now
  sees order at segment resolution. R2 (timing) stays dropped because using order is out of scope for this row's
  questions, not because it is impossible: a per-frame fixed map preserves order, and what the pool adds, order
  included, is tested by R4 [R4 advisory].

## 0. What r3 changed and why (kept from r3.1, one line each)
- R2 TIMING DROPPED [A1, B3.N3]: on the PROJ-ONLY path a per-frame fixed map cannot remove frame order and the
  order-blind vote cannot see it. The pool path CAN see order, but with carriers reset per recording (sec. 1) what the
  pool adds over its input, order included, is tested by R4. The debate's real worry, information loss in 700 -> 64,
  is tested by R2' (PROJ-ONLY vs RAW).
- RS is a POST-HOC PROBE on frozen states over all 20 classes, never trained through the CI1 stream [A2].
- R3 replaced by a one-seed byte-equality record; no seeds spent [A3].
- Drift section moved OUT: nothing drifts under this pre-registration (ENC frozen, pool not learning) [A4].
- MARGIN and every DELTA pre-stated on substantive grounds; the pilot supplies SDs only [A5].

## 1. Route under test and endpoints
Raw SHD stretch frame (700 channels; `shd_frames.stretch_frame`, the sha-pinned E2 formula, 100 bins per recording,
ROW-PROPOSAL s2 [A-OWED]) -> normaliser N -> projection P (700 x 64) -> input map g -> the landed reservoir (N_IN 64,
N 256, TUNED k 8, w 0.25, lambda 0.9, g 4, T_in 1, built "carried", window 0) on the dedicated CI1 brain only; default
brain byte-identical.
- Reservoir state per frame = phi, the value `pool.percept(u)` returns (each unit's mean activity over its T_in counted
  steps, recurrent_pool percept docstring) [A9].
- RECORDING RULE [B3.N2]: when features are recorded (training and scoring splits, every arm), the pool's carriers are
  reset at each recording start (`reset_carriers`, recurrent_pool.py), so phi never carries another recording's state.
  Recordings are visited in the s_order order, IDENTICAL in every arm (PROJ, AA, PROJ-ONLY, RAW, SCALE-x, ENC).
  Disclosed: this differs from the brain's carried default (window 0); the brain-level carried question stays with
  step 3 (G1C-NEW).
- RS (route endpoint) [r4]: each recording's 100 per-frame features f_t (phi for pool arms, u for PROJ-ONLY, x_n for
  RAW) are averaged within K = 4 consecutive segments of 25 frames each and concatenated in time order into ONE vector
  per recording (4 x 256 = 1024 for pool arms, 4 x 64 = 256 for PROJ-ONLY, 4 x 700 = 2800 for RAW). A FRESH
  `LaminarLocalReadout(in_dim, n_classes=20, n4=2800, seed=s_rs)` (n4 = 2800 in EVERY probe arm, n23 default 64)
  is trained post hoc by its own local `observe` rule (no backprop) on these FROZEN per-recording vectors over the
  training set (sec. 4: SHD train split minus speakers 10/11), all 20 classes, E = 30 passes, recording order shuffled
  by s_rs each pass; scored as the argmax of `predict` per scoring recording, ties to the lowest class id (no vote).
  The probe never sees the CI1 task stream [A2]. K, the segment rule, n4 and E are fixed here, before the new pilot.
- M1 (engine endpoint): the grower's accuracy after the last CI1 task. REPORT ONLY in this pre-registration (sec. 5 R3).

## 2. Input pipeline, all pinned BEFORE the pilot [A7, A8, A9, A-OWED]
- N: per-channel mean and SD over one pass of the training set (SHD train split minus speakers 10/11), then FROZEN;
  x_n = (x - mean) / SD, and a channel whose training SD is 0 gets x_n = 0 [A3 minor, B3.N5]. Used by every arm.
- P: Gaussian N(0, 1/64), one draw per seed from s_P.
- g (pool input map) [B3.N6]: u = clip(c * max(P x_n, 0), 0, 1), with the scalar c solved once on the same training
  pass so that the mean ||u|| is 1.73 (the norm of the TUNED fixtures, recurrent_pool.py fixture); c frozen before
  scoring. Every entry of u lies in [0, 1], as in the fixtures; the fixtures clip per vector, the target here is a mean
  norm (disclosed).
- R0 scale arm applies its factor AFTER g (to u), so no normaliser cancels it.

## 3. Arms (paired by seed, sec. 10)
- PROJ: the route; RS on phi.
- AA: PROJ with an independent second draw P_b (s_P'). Noise-floor statistic = SD over seeds of RS(PROJ) - RS(AA) [A9].
- PROJ-ONLY: RS probe on u = g(P x_n), no pool (separates projection loss from pool contribution) [A8].
- RAW: RS probe on x_n segment means (4 x 700 = 2800), no projection, no pool; same probe recipe [A8, r4].
- SCALE-0.1 / SCALE-10: PROJ with u scaled by 0.1 and 10 [A7].
- ENC: clean e-prop encoder 700 -> 64 (hidden width H = 128, trained on task-1 classes only, sub-seed s_enc, then
  frozen), output through g into the same pool; RS on phi. Built only after the pilot.

## 4. Data and splits [A-OWED]
- SHD (arXiv 1910.07407); file sha256 and loader (tonic version) pinned BEFORE the pilot.
- Before the pilot, the loader reports per-split speaker ids and per-class recording counts. Speakers 10 and 11 are
  excluded from every training set (D-358). Scoring = the official test split with speakers 10/11 removed if present;
  the count of removed recordings is reported. If train and test share speakers, R5 is checked by RECORDING id only.
- Classes balanced in the scoring split by recording count (checked; chance = 0.05 only then).
- M2 = as defined in the frozen CI1 text, cited by sha at freeze.

## 5. Reds and records (each with its planted reachability check before data)
All bounds are on the paired one-sided 95% CI; an underpowered reading is INCONCLUSIVE (P1 amendment item 2,
P8 amendment item 4). Values in sec. 7 are fixed now.
- R0 OPERATING RANGE [B3.N4]: the LOWER one-sided 95% bound of RS(SCALE-x) - RS(PROJ) is above DELTA_SCALE for
  x = 0.1 or 10 -> the pinned g is not at the pool's best scale; report, and the route result is conditional on it.
- R1 VACUOUS [B3.N4]: the LOWER one-sided 95% bound of RS(PROJ) is at or below 0.05, OR the lower bound of M2 is at or
  below 0 -> step 6 cannot test the engine on this route; blocked on the D14 fix row, and ENC moves ahead of step 6.
- R2' PROJECTION LOSS (replaces R2) [A1, A8]: lower CI of RS(RAW) - RS(PROJ-ONLY) above DELTA_INFO -> the 700 -> 64
  projection discards class information the raw frame carries; ENC moves ahead of step 6.
- R3 DISCONNECT RECORD (replaces the R3 test) [A3]: on ONE seed, M1 under PROJ, AA, ENC-stub and each NEUTER arm is
  byte-equal (the grower reads the raw 700-wide frame, not the pool). Recorded as the measured disconnect and carried to
  the D14 fix row; no CI, no seeds spent. Planted check: a stub that routes phi into the grower must break byte-equality.
- R4 POOL ADDS NOTHING: upper CI of RS(PROJ) - RS(PROJ-ONLY) below DELTA_POOL -> the reservoir adds nothing over its
  own input; report; the CI1 engine claim on this route is blocked until the D14 fix row. (Expected from POOL-IR-2;
  stated before data.)
- R5 ENC LEAKAGE: ENC's training set contains any scoring-split or speaker-10/11 recording id (planted overlap must red)
  -> ENC void.

## 6. Switch rule (the one CLAIM test) [A5, A6, A9]
OWNER PICK, option 1 [A3.1, B3.N1(a)]: ENC replaces PROJ only if the LOWER one-sided bound of RS(ENC) - RS(PROJ)
exceeds 0, at familywise alpha 0.05 spent across looks. No point-estimate clause. The design is powered (>= .8) to
detect a true effect of MARGIN = 0.05. "Powered" for the null branch means: the minimum detectable effect (one-sided
.05, power .8) at the seeds reached is <= MARGIN. If powered and it fails: a measured null on the scale axis "encoder
training passes" (P8 amendment item 2), owing one re-test at 10x passes before deletion. If not powered: INCONCLUSIVE,
not deleted. The sec. 7 simulation uses exactly this rule.

## 7. Effect sizes (fixed now, substantive grounds) and what the pilot supplies [A5]
- MARGIN = 0.05 RS: one chance unit at 20 classes, the smallest gain that justifies a trained, drift-prone component
  over a fixed one.
- DELTA_INFO = 0.05 RS: a projection that loses more than one chance unit of what the raw frame carries is not an
  acceptable route.
- DELTA_POOL = 0.02 RS: the smallest gain over its own input for which the reservoir counts as contributing.
- DELTA_SCALE = 0.02 RS.
- k (MARGIN / AA noise floor) must be >= 2; if the pilot's floor makes k < 2 (point SD, sec. 0a item 6), the result goes to the owner (re-cut cap, sec. 0a item 5) before
  freeze (no confirmatory data taken).
- The pilot (disjoint seed block; no pilot data enters a decision) supplies ONLY: SD of each paired difference
  (PROJ-AA, RAW-PROJ-ONLY, PROJ-PROJ-ONLY, PROJ-SCALE-x). SD(ENC-PROJ) pre-stated as sqrt(2) x SD(PROJ), re-estimated at
  look 1; the alpha simulation includes that re-estimation [A9].
- Looks, Lan-DeMets O'Brien-Fleming spending, non-binding futility, hard seed cap: as r2 sec. 7. Simulation guard,
  using the sec. 6 rule exactly (lower bound > 0, no point-estimate clause): a planted null keeps familywise alpha
  <= .05, and a planted true effect of MARGIN = 0.05 crosses with power >= .8. Tool named by module and sha at freeze, or
  one-shot under P1 amendment item 3.

## 8. Drift tools (owner's NEU-256 instruments) [A4]
Not registered here: under this pre-registration no representation changes (P fixed, ENC frozen after task 1, pool
non-learning), so `readout_null_split` would see zero change (it raises on that) and no red is reachable. They are
registered in the later row where an encoder keeps learning across CI1 tasks, with a planted-drift red that must fire.

## 9. Codec
D-450 / D-453 unchanged.

## 10. Seeds
As r2 sec. 10, plus s_enc (ENC training) [A9]. Sub-seeds: s_P, s_P', s_pool, s_grow, s_rs, s_order, s_enc.

## 11. Freeze record pins
As r2 sec. 11. Additionally pinned BEFORE the pilot: stretch_frame formula sha, N, c, the loader, the SHD file sha.

## 12. Disclosures
- `shd_frames.stretch_frame` is a harness callable that does not exist in src yet; it is built in the harness commit.
- R3 and R4 are expected to read the disconnect / "adds nothing"; stated before data.
- Step 3 T_in 8 vs TUNED T_in 1 (D-476): unchanged.
- Review A saw r2's [B#] tags and memory titles but not REVIEW-B-1130.md (its own disclosure).
- RS PROBE LIMIT [B3.N8]: the probe's hidden sizes are fixed (n4 2800, n23 64) across in_dim 2800 (RAW), 256 (PROJ-ONLY)
  and 1024 (phi) [r4], so R2' and R4 compare feature sets through a probe whose input fan-in differs. This is a limitation
  of RS, not of the route. n4 = 2800 means no arm is squeezed by the fixed L4 layer (RAW, the widest, is 2800) [R4 fix 1]; fan-in still differs, as stated.
- Recording-start reset of the pool (sec. 1) departs from the brain's carried default; disclosed above.
