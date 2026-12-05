# CI-IN-PROJ PRE-REGISTRATION r2 (DRAFT; text before data; NOT frozen; nothing built)

2026-11-30. r1 kept unchanged beside this file. r2 folds REVIEW-B-1130.md fixes 1-14 (each tagged [B#]).
Owner ruling D-741 (Luan, "Yes" to "Go with the projection first?"). Basis: DEBATE-ROUTE-1130.md judge verdict sec. 3.
Base: cefb75a6 (= f15bc8bd + .gitattributes + certification json) [B11]. Freezes by FULL sha after the second
independent review and the pilot (sec. 7), before any confirmatory data.

## 1. Route under test, and the two endpoints [B1]
Raw SHD frame (700 channels, one bin) -> projection P (700 x 64) -> the landed reservoir (N_IN 64, N 256, TUNED
k 8, w 0.25, lambda 0.9, g 4, T_in 1, unchanged) on the dedicated CI1 brain only; default brain byte-identical.
Fix 1 option (i) is taken: the ROUTE question is decided on reservoir state, the ENGINE question on the grower.
- RS (deciding endpoint, route questions): accuracy of ONE named local readout over the reservoir's state, the same
  readout and hyper-parameters in every arm: `readout/laminar_local_readout.LaminarLocalReadout(in_dim=256,
  n_classes=20, seed=<sub-seed>)`, trained by its own local `observe` rule (no backprop), scored by `predict`.
- M1 (engine endpoint, report + R3 only): the grower's accuracy (D-442 classifier). The grower reads the percept, not
  reservoir state, at this base; M1 therefore decides nothing about the route [B1, B8].

## 2. Projection P [B6, B13d]
Gaussian entries N(0, 1/64) (variance scaled by output width), drawn from sub-seed s_P (sec. 10), one P per seed
(the draw is a factor, not a constant). Input normalization: per-frame counts divided by the running mean frame norm
of the training stream, so ||P x|| lands in the TUNED pool's operating range; a planted 10x scale arm must change RS
(scale red, sec. 5 R0) or the operating-range claim is void.

## 3. Arms (paired by seed, sec. 10)
- PROJ: the route, P drawn from s_P.
- AA: PROJ with an independent second draw P_b (s_P'); PROJ - AA is the noise floor [B6].
- ENC: clean e-prop encoder 700 -> 64 trained on CI1 task-1 classes only, frozen, same downstream; built only after
  the pilot; leakage red R5.
- SHUF: PROJ with time bins permuted within each recording, applied to the frame stream BEFORE both the reservoir and
  the grower [B2]; recording boundaries, the grower's chain break (D-442 item 2 / K1) and labels unchanged; permutation
  from sub-seed s_S.
- RAW: LaminarLocalReadout(in_dim=700, n_classes=20) over raw frames, no reservoir, no grower; same training data [B3].
- NEUTER-RES / NEUTER-FEED / NEUTER-RET (P4d): reservoir removed / feed cut / return cut; read on M1.

## 4. Data and units [B9]
- SHD (Cramer et al. 2019, arXiv 1910.07407). File sha256 and loader (tonic version) PINNED at freeze: OWED.
- Speakers: dev speakers 10 and 11 in no arm (D-358). Training = SHD train split minus 10/11; scoring = SHD official
  test split. Exact speaker ids per split listed at freeze from the loader: OWED.
- Frame: bin width OWED from the CI-IN frame source (`shd_frames.stretch_frame`) at freeze; 700 channels in file order.
- Unit of RS and M1: per RECORDING, majority vote over its frames (ties to the lowest class id); classes balanced in the
  scoring set by recording count (checked at freeze; chance 0.05 holds only then).
- Read point: after the LAST CI1 task. M2 (replay gain over forgetting floor) = as defined in the frozen CI1 text,
  cited by sha at freeze: OWED.

## 5. Reds (each with its planted reachability check before data) [B4, B7, B8]
All "not below" reds use a pre-set bound on the paired one-sided 95% CI; an underpowered reading is INCONCLUSIVE,
never red or green (P1 amendment item 2, P8 amendment item 4). DELTA values in sec. 7.
- R0 SCALE: the planted 10x-scale arm does not move RS beyond DELTA_SCALE -> the operating-range claim is void, report.
- R1 VACUOUS: RS(PROJ) CI includes 0.05, OR M2's CI includes 0 -> step 6 cannot test the engine on this route;
  consequence: blocked on the D14 fix row AND ENC moves ahead of step 6 [B8].
- R2 TIMING: upper CI of RS(PROJ) - RS(SHUF) below DELTA_T -> the route discards timing; ENC moves ahead of step 6.
- R3 ENGINE (any-of-three, each at its own bound, per-arm attribution reported): upper CI of M1(PROJ) - M1(NEUTER-x)
  below DELTA_E. EXPECTED RED, stated before data (grower does not read reservoir state; harm A47 / D14-DIAG / D-700);
  consequence: carried to the D14 fix row; never deletes the owner-drawn reservoir (P4d).
- R4 VACUITY vs RAW [B3]: upper CI of RS(PROJ) - RS(RAW) below DELTA_V -> the reservoir route adds nothing over raw
  input; report, and the CI1 claim on this route is blocked.
- R5 ENC LEAKAGE [B14]: ENC's training set contains any scoring-speaker or speaker-10/11 recording (checked by
  recording id; a planted overlap must red) -> ENC void.

## 6. Switch rule (the one CLAIM test) [B7, B14]
ENC replaces PROJ only if RS(ENC) - RS(PROJ) > MARGIN with the paired one-sided CI excluding 0 at familywise alpha
0.05 spent across looks. MARGIN > k x the AA noise floor (k fixed in sec. 7). Otherwise: if powered, ENC is a measured
null on the named scale axis (training-set size, P8 amendment item 2) and owes one 10x re-test before deletion; if
underpowered, INCONCLUSIVE, not deleted. Reds are each read at their own pre-set bounds (no correction loosens them).

## 7. Sample size, margins, looks (P1 amendment) [B5, B6, B12]
OWED from a pilot on a disjoint seed block, before freeze (no pilot data enters a decision):
- SD of the PAIRED DIFFERENCE for each decision endpoint (PROJ-AA, PROJ-SHUF, PROJ-RAW, PROJ-NEUTER-x). ENC is not
  built before the pilot: SD_diff(ENC-PROJ) is pre-stated as sqrt(2) x SD(PROJ) and re-estimated at look 1.
- MARGIN, DELTA_T, DELTA_E, DELTA_V, DELTA_SCALE, and k (MARGIN / AA floor); 0.03 is NOT adopted by default
  (60% of chance at 20 classes).
- Fixed-sample target at power .8 after multiplicity; named looks; Lan-DeMets O'Brien-Fleming spending; non-binding
  futility bound; hard seed cap.
- Simulation guard: a planted null keeps alpha; a planted MARGIN-sized effect crosses with power >= .8.
- Tool: NAMED at freeze by module and sha. `g1c_sequential` is unpushed (D-476), so either it lands first or the run
  is one-shot under P1 amendment item 3 with power stated.

## 8. Drift tools (owner's NEU-256 instruments)
ENC row only: after each CI1 task, pv_correlation and readout_null_split against the RS readout's weights, with
random_readout_null_fractions as control; red = drift outside the readout's null space above the control. Not
registered under PROJ (nothing drifts). Procrustes not in this pre-registration.

## 9. Codec
D-450 / D-453 unchanged: >= 10x on 1,000 real percepts or STOP to the owner.

## 10. Seeds [B10]
One cell seed s fixes, through named derived sub-seeds (crc32 of "<name>:<s>"): s_P (P), s_P' (AA's P_b), s_pool
(reservoir init), s_grow (grower init), s_rs (readout init), s_order (data order), s_S (SHUF permutation). Arms share
every sub-seed except the manipulated one. Pilot block and confirmatory block are disjoint and named at freeze.

## 11. Freeze record pins [B11]
Full base sha; driver and harness sha; BLAS threads = 1; CPU vs CUDA and the torch build; the five asset env vars
(SNN_EPROP_CKPT, SNN_PERCEPTION_PACK, SNN_EPROP_AUDIO_CKPT, SNN_SHD_PACK, SNN_PC_CKPT) set to nonexistent paths;
`--prereg-sha` and `--driver-sha` printed by the reporting tool; determinism check = one seed run twice, byte-equal RS
and M1.

## 12. Disclosures
- R3 expected red. Step 3 registered at T_in 8 vs TUNED T_in 1 (D-476), unchanged here.
- Reviewer B disclosed being briefed first as reviewer A; it followed B's stricter isolation (REVIEW-B-1130.md).
- Written by the thread session; owes the second independent review of r2.
