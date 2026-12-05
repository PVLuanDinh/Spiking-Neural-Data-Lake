# CI-IN-PROJ PRE-REGISTRATION r1 (DRAFT; text before data; NOT frozen; nothing built)

2026-11-30, thread "Finish SNDL Engine". OWNER RULING 2026-11-30 23:17 UTC: Luan, verbatim "Yes", replying to
"Go with the projection first?". Recorded as D-741 in DELEGATED-DECISIONS-1028.md (owner allowed the write).
Sources: RECUT-HYBRID-1130.md, DEBATE-ROUTE-1130.md (judge verdict sec. 3 is the seed of this text).
Freezes at the post-D14 head (origin/main f15bc8bd or later) by FULL sha, after both reviews, before any data.

## 1. Route under test
Raw SHD frame (700 channels, one time bin) -> FIXED random projection P (700 x 64, seed fixed and recorded in the lake
beside the reservoir binding) -> the landed reservoir (N_IN 64, N 256, TUNED config unchanged) and the percept -> the
grower as classifier (D-442). P is built on the dedicated CI1 brain only; the default brain stays byte-identical.

## 2. Arms (paired by seed)
- PROJ: the route above.
- ENC: a clean e-prop encoder 700 -> 64 trained on CI1 task-1 classes only (2 classes), speakers per sec. 3, then
  frozen; same downstream. (This arm only exists to answer the switch question; it is not built before PROJ's pilot.)
- SHUF (control): PROJ with time bins shuffled within each recording before projection.
- RAW (vacuity floor, D-442): a label readout over raw percepts with no reservoir and no grower.
- NEUTER-RES / NEUTER-FEED / NEUTER-RET (P4d): PROJ with the reservoir removed, the feed cut, the return path cut.

## 3. Data
SHD (Cramer et al. 2019, arXiv 1910.07407). Held-out speakers for scoring; dev speakers 10 and 11 appear in NO
training set of any arm (D-358). No checkpoint trained on SHD train=True (models/eprop_shd.pt) is loaded anywhere.

## 4. Measurements
- M1 joint 20-class accuracy on held-out speakers, per arm, per seed.
- M2 (A-pilot, CI1 protocol) replay's gain over the forgetting floor, per seed.
- M3 bytes/event of the journal codec (D-450 rule: >= 10x or STOP to the owner).

## 5. Reds (each must be shown reachable by a planted input before data)
- R1 VACUOUS: PROJ's seed CI on M1 includes 0.05 (chance at 20 classes), OR M2's CI includes 0. Consequence: step 6
  cannot test the engine on this route; the ENC row moves ahead of step 6.
- R2 TIMING: SHUF is not below PROJ on M1 (paired, one-sided). Consequence: the projection path is not using timing;
  reported, and ENC moves ahead of step 6.
- R3 ENGINE: any NEUTER arm is not below PROJ on M1. Reported as the P4d engine-works red (EXPECTED RED today: the
  grower does not read reservoir state and reservoir->grower harm is measured 3x, A47 / D14-DIAG / D-700). A red here
  does not delete the owner-drawn reservoir (P4d); it is carried to the D14 fix row.

## 6. Switch rule (P2 / P8)
ENC replaces PROJ only if ENC - PROJ on M1 exceeds MARGIN with the paired CI excluding 0. Otherwise the ENC row is
deleted as a P8 null (one 10x re-test per the P8 amendment before deletion).

## 7. Sample size and margin (P1 amendment: measured, sequential)
OPEN, filled from a pilot before the freeze: per-seed SD of M1 and M2 on PROJ; MARGIN (proposed 0.03, the project's
usual practical bound, to be confirmed against the pilot SD); looks, boundaries and the seed cap from the project's
sequential-design tooling. No number in this section is a result.

## 8. Drift tools (owner's NEU-256 instruments, representational_drift.py)
Used in the ENC row only: after each CI1 task, pv_correlation and readout_null_split against the grower's beta, with
random_readout_null_fractions as the control; red = drift outside null(beta) above the control. Under PROJ nothing
drifts, so no monitor is registered there. Procrustes compensation is NOT in this pre-registration.

## 9. Disclosures
- Step 3 (G1C-NEW) was registered at T_in 8; the tuned pool uses T_in 1 (D-476). Unchanged by this row.
- R3 is expected red; stated before data.
- Written by the thread session; owes two independent reviews before the freeze.
