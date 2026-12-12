# PREREG-RIW r2 DRAFT: reservoir input widening, closed-form ridge instrument

Status: DRAFT, not frozen. Written 2026-12-12 AFTER seeing r1's pilot IDENTITY-red failure at (700, 2048)
(RESULT-PILOT-RIW.md) and r1's pilot SDs; no other r1 number was used, and r1's arm MEANS remain unread. The instrument
change was ruled by reviewers A and B (2026-12-12 16:16Z, coordinator relay) under Luan's standing research-and-debate
rule; their eight joint conditions are tagged [C1..C8]. Owes: both reviewers confirm this text, a board claim of fresh
seeds, then a freeze by sha before any pilot seed.

Everything in PREREG-RIW r1 (frozen, sha256 f0f4cb21...) holds EXCEPT where this text says otherwise: cells, arms,
input law, fan-in, pools, data split (learner speakers fit, validation speakers 6 and 9 scored, test split never read),
DELTA_POOL 0.02, DELTA_ATTR 0.02, the outcome table, the NULL-RECORD and its 10x axis (N), P4d's never-delete rule.

## 0. Why r2
r1's pilot stopped the row: the IDENTITY red did not fire at (700, 2048) (+0.0116 vs < 0.01). Sizing on r1 SDs only
showed the instrument itself is too noisy: the online probe's training path leaves paired SDs of 0.02-0.05 even on one
probe draw; the red at 0.01 could not reach a 0.8 pass chance at any affordable n, and attribution at (700, 2048)
(SD 0.048) needed about 74 seeds against s6's cap of 30. r2 swaps the instrument for a deterministic one.

## 1. Instrument [C1, C2]
- RIDGE readout: one-vs-rest multi-output ridge regression on one-hot class targets (20 classes), argmax per recording,
  ties to the lowest class; closed form (X^T X + lambda I)^-1 X^T Y via Cholesky on float64; features = the same graded
  per-recording K = 4 segment means r1 uses, each feature column z-scored with mean and SD from the TRAINING rows only.
- lambda: nested 5-fold CV on the training (learner-speaker) rows only, folds by speaker where possible, over the fixed
  grid {1e-2, 1e-1, 1, 10, 100, 1e3, 1e4} x (number of features / 1024); the grid point with the best mean CV accuracy,
  ties to the larger lambda. The SAME rule in every arm and every width; never chosen per arm by score [C2].
- Claim label [C1], carried in every result sentence: "information linearly readable from the pool's state by a
  closed-form ridge readout", NOT what the brain's online learner extracts. The live online readout is a separate,
  owed transfer row.

## 2. Decided contrast [C3]
- PRIMARY per cell: P_c = LB(RS(POOL_c) - RS(IDENTITY_c)) > DELTA_POOL, IDENTITY_c = u through a fixed random
  orthonormal N x N_IN map rescaled to POOL's mean feature-row norm (r1 s11), at every cell with N >= N_IN; at
  (700, 256) REF stays INPUT-ONLY (no lossless same-width copy; expected INCONCLUSIVE, r1 s4 a7).
- ATTRIBUTION unchanged: A_c = LB(RS(POOL) - RS(POOL-FF)) > 0, INCONCLUSIVE when underpowered.
- Secondary, decides nothing: POOL - WIDTH-COPY and POOL - INPUT-ONLY.

## 3. Reds and controls (pilot seeds, before any registered seed; each must fire or the row stops) [C3, C4, C7]
- IDENTITY red: one-sided upper 95% bound over pilot seeds of RS(IDENTITY) - RS(WIDTH-COPY) <= DELTA_POOL (0.02),
  at every cell with N >= N_IN; the lower bound is reported too. Two lossless copies differ in duplicated columns,
  which changes ridge's effective strength, so this stays a red.
- LEAK red (positive control, every width): unchanged from r1 (built on REF, amp per cell by r1's s5 rule re-run on
  the dev seed 9599 under the ridge instrument); fires if the pilot mean gain >= DELTA_POOL.
- DETERMINISM red: every arm re-run once on one pilot seed must reproduce RS byte-equal (and the readout weights'
  crc32). Planted mutant: the same arm with the readout switched back to the online probe must FAIL this red.
- STOP [C7]: if any red fails, the row stops for a new design; no further instrument swap, no third pilot.

## 4. Bridge cell, report-only [C5]
At (64, 2048) on the pilot seeds: POOL - IDENTITY under the online probe (r1 instrument) and under ridge; report
whether they move in the same direction. Decides nothing.

## 5. Sample size [C6]
- Pilot: fresh seeds claimed on SEEDS.md before any run (beyond 9699; claim pending), n_pilot = 10 (the IDENTITY red's
  UB at 0.02 needs it: at r1's online-probe SDs it passes with chance 0.93 at (64, 2048) and 0.36 at (700, 2048); a
  deterministic readout is expected to cut those SDs, and the pilot reports the pass chance at its own SDs). If the
  ridge pilot SDs give a red pass chance below 0.8 at true bias 0, the row stops BEFORE the confirmatory campaign and
  reports (no n raised after a fail).
- Confirmatory n0, looks, alpha, futility, stop rule, cap and the UNREACHABLE-n branch: r1 s6 unchanged, computed from
  the ridge pilot SDs only.
- Disclosed: r1 pilot (seeds 9600-9604) and r2 sizing (RESULT-PILOT-RIW.md, this s0); r1 means never read.

## 6. Cost [C8]
The pool simulations are unchanged; the online probe (which dominated r1's per-run time) is replaced by a closed-form
solve. Wall time per seed under ridge is measured on dev seed 9599 before the freeze and stated in the freeze record;
the pool-feature pass is cached per seed and arm so the determinism re-run and the bridge reuse it.

## 7. Code
- riw.py gains `--readout ridge|online` (default online keeps r1's frozen behaviour); feature matrices cached per
  (seed, arm, cell) so the probe choice does not re-run the pool.
- No brain-side change; the widened-brain switch (44b463f9) still lands only after a full pass.
