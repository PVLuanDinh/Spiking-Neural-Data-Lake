# CI-IN-PROJ PRE-REGISTRATION r3 (DRAFT; text before data; NOT frozen; nothing built)

2026-11-30. r1 and r2 kept unchanged beside this file. r3 = r2 + review A's findings 1-9 and OWED notes (tagged [A#]),
on top of review B's fixes (REVIEW-B-1130.md). Owner ruling D-741. Owner instruction for this revision: "Fix those".
Base: cefb75a6. Freezes by FULL sha after both reviewers confirm the changed lines and the pilot (sec. 7).

## 0. What r3 changes and why (one line each)
- R2 TIMING DROPPED [A1]: a per-frame fixed map cannot remove frame order, and the order-blind vote cannot see order;
  the debate's real worry is information loss in 700 -> 64, now tested by R2' (PROJ-ONLY vs RAW).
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
- RS (route endpoint): a FRESH `LaminarLocalReadout(in_dim, n_classes=20, seed=s_rs)` trained post hoc, by its own local
  `observe` rule (no backprop), on FROZEN per-frame features recorded once over the SHD training split (all 20 classes),
  E = 3 passes, frame order shuffled by s_rs each pass; scored by `predict` on the scoring split; per-recording
  majority vote (ties -> lowest class id). The probe never sees the CI1 task stream [A2].
- M1 (engine endpoint): the grower's accuracy after the last CI1 task. REPORT ONLY in this pre-registration (sec. 5 R3).

## 2. Input pipeline, all pinned BEFORE the pilot [A7, A8, A9, A-OWED]
- N: per-channel mean and SD over one pass of the training split, then FROZEN; x_n = (x - mean) / SD. Used by every arm.
- P: Gaussian N(0, 1/64), one draw per seed from s_P.
- g (pool input map): u = max(P x_n, 0), then rescaled by a constant c fixed in the same training pass so the mean
  ||u|| equals 1.73, the norm the TUNED pool was tuned on (non-negative inputs in [0,1]); c frozen before scoring.
- R0 scale arm applies its factor AFTER g (to u), so no normaliser cancels it.

## 3. Arms (paired by seed, sec. 10)
- PROJ: the route; RS on phi.
- AA: PROJ with an independent second draw P_b (s_P'). Noise-floor statistic = SD over seeds of RS(PROJ) - RS(AA) [A9].
- PROJ-ONLY: RS probe on u = g(P x_n), no pool (separates projection loss from pool contribution) [A8].
- RAW: RS probe on x_n (700-wide), no projection, no pool; same probe recipe, in_dim 700 [A8].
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
- R0 OPERATING RANGE: RS(PROJ) is below RS(SCALE-0.1) or RS(SCALE-10) by more than DELTA_SCALE -> the pinned g is not
  at the pool's best scale; report, and the route result is conditional on it [A7].
- R1 VACUOUS: RS(PROJ)'s CI includes 0.05, OR M2's CI includes 0 -> step 6 cannot test the engine on this route;
  blocked on the D14 fix row, and ENC moves ahead of step 6.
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
ENC replaces PROJ only if the LOWER one-sided 95% bound of RS(ENC) - RS(PROJ) exceeds 0 AND the point estimate is at
least MARGIN, at familywise alpha 0.05 spent across looks. If powered and it fails: a measured null on the scale axis
"encoder training passes" (P8 amendment item 2), owing one re-test at 10x passes before deletion. If underpowered:
INCONCLUSIVE, not deleted.

## 7. Effect sizes (fixed now, substantive grounds) and what the pilot supplies [A5]
- MARGIN = 0.05 RS: one chance unit at 20 classes, the smallest gain that justifies a trained, drift-prone component
  over a fixed one.
- DELTA_INFO = 0.05 RS: a projection that loses more than one chance unit of what the raw frame carries is not an
  acceptable route.
- DELTA_POOL = 0.02 RS: the smallest gain over its own input for which the reservoir counts as contributing.
- DELTA_SCALE = 0.02 RS.
- k (MARGIN / AA noise floor) must be >= 2; if the pilot's floor makes k < 2, the pre-registration is re-cut before
  freeze (no confirmatory data taken).
- The pilot (disjoint seed block; no pilot data enters a decision) supplies ONLY: SD of each paired difference
  (PROJ-AA, RAW-PROJ-ONLY, PROJ-PROJ-ONLY, PROJ-SCALE-x). SD(ENC-PROJ) pre-stated as sqrt(2) x SD(PROJ), re-estimated at
  look 1; the alpha simulation includes that re-estimation [A9].
- Looks, Lan-DeMets O'Brien-Fleming spending, non-binding futility, hard seed cap, simulation guard (planted null keeps
  alpha; planted MARGIN effect crosses at power >= .8): as r2 sec. 7. Tool named by module and sha at freeze, or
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
