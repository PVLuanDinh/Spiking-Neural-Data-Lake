# PREREG-RIW r2 (FROZEN, see FREEZE-RIW-r2.md): reservoir input widening, closed-form ridge instrument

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
- SOLVE FORM [r2-f4]: primal (X^T X + lambda I) when n_features <= n_train_rows, else dual (K = Z Z^T + lambda I,
  W = Z^T alpha); both are the same solution. AGREEMENT red: on dev seed 9599 at (64, 2048), primal and dual weights agree
  to max relative difference <= 1e-9. The 9599 cost is measured with the form each cell will run.
- FOLDS pinned [r2-f3]: the six learner speakers sorted ascending {0,1,2,3,7,8} map to fold (index mod 5), so speakers 0
  and 8 share fold 0; if a training set has fewer than 5 distinct speakers, folds are row index mod 5 in the stored
  recording order.
- lambda: nested 5-fold CV on the training (learner-speaker) rows only, the folds above, over the fixed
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
- IDENTITY red, BOTH SIDES [r2-f2]: over pilot seeds, the one-sided upper 95% bound of RS(IDENTITY) - RS(WIDTH-COPY)
  <= DELTA_POOL (0.02) AND the one-sided lower 95% bound >= -DELTA_POOL / 2 (-0.01), at every cell with N >= N_IN (a
  weak IDENTITY would inflate POOL's gain). The s5 pass-chance rule covers both sides. Two lossless copies differ in duplicated columns,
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
- SEEDS (SEEDS.md line 153, board repo commit ac9eac5, 2026-12-12): dev 9599 (unchanged); pilot 52000-52009; confirmatory
  52010-52099 (hard upper bound 52099, replacing r1's 9610-9699); the sample-size simulation's numpy seed 52100.
- Pilot: n_pilot = 10 (the IDENTITY red's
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

## 7. Code [r2-f1, r2-f5]
- A NEW file pilot/riw_r2.py imports riw.py; the frozen riw.py (sha256 32b3d3df448a) is untouched. riw_r2.py adds
  `--readout ridge|online`, an IDENTITY run arm, a per-(seed, arm, cell) feature cache (out_r2/feat/*.npz) so the
  readout choice never re-runs the pool, `rerun` (determinism red) and `--mutant` (online probe; must fail it).
- RUNTIME (2026-12-13, Python 3.15t on main): r2 runs on branch claude/riw-r2-315, head 043413709 = main c25b0747a
  plus the pool-parameter commit (cherry-picked from 9df8384d; replace_encoder kept main's journalled swap and
  swapped_encoder now checks the pool's own width), venv D:\AI-project\venvs\.venv-lake-315t, RIW_WORKTREE pointing the
  frozen guard at that worktree; scratch NORD_HOME with SNDL_LIVE_HOME_GUARD=1. tests/test_pool_width.py passes there
  (the parent crc pins hold); launcher pilot/run_r2_cal_315.sh. r1's numbers (3.14t) are not pooled with r2's.
- Every result records a platform key (OS, CPU model, numpy and BLAS build, thread count); determinism is claimed
  same-platform only.
- No brain-side change; the widened-brain switch (44b463f9) still lands only after a full pass.

## 8. Pre-freeze calibration amendments (2026-12-13; dev seed 9599 only; both reviewers signed)
Calibration 1 (out_r2_315, 3.15t, head 043413709): primal/dual agree to 4.1e-10; determinism rerun byte-equal; the
online-probe mutant is caught; arms cost about 5,600 CPU-s per seed. Two defects found, fixed by the rules below.
- GRADED LEAK [r2-g1] (replaces the amp leak under ridge): per-column z-scoring makes a planted label column perfectly
  readable at any amp >= 0.01 (gain about 0.5; 0.0 at amp 1e-6), so amp has NO effect under z-scoring. The leak instead
  marks ONE column per recording at fixed amp 0.1: the true class with probability q, else a uniformly drawn class
  (seeded per recording, rs.sub("s_leakq", seed), same draw for fit and score rows), on the same base (REF). Grid
  q in {0.02, 0.05, 0.1, 0.2, 0.4}; selection rule unchanged on q (smallest q whose gain and the next q's gain are both
  >= DELTA_POOL + 0.02 = 0.04, both one harness sha, gain >= floor + DELTA_POOL; floor = q 0). The whole q curve is
  reported per cell; it must rise steadily (roughly q x 19/20 of the headroom) -- a step or a non-monotone curve brings
  the row back to the reviewers before the freeze. The gain at the smallest grid q must be < 0.04; if it is not, the grid
  is extended downward by halving (0.01, 0.005, ...) until it is, before the freeze. The gain at the picked q is
  recorded per cell against DELTA_POOL 0.02.
- LAMBDA GRID [r2-g2]: grid {1e-2 ... 1e6} x (n_features / 1024). On 9599, if any arm picks either edge, the grid is
  extended by x10 at that edge and re-run, until no arm on 9599 picks an edge; then frozen. Edge hits are reported per
  seed and arm in the pilot and the campaign and never re-tuned; a decided contrast involving an edge-pinned arm reads
  INCONCLUSIVE. Disclosed: the top-edge picks in IDENTITY / WIDTH-COPY at (700, 2048) come from collinearity
  (duplicated or rotated input columns).
- The step-control picks are quarantined (pilot/leak_amps_r2.INVALID-step-control.txt) and used for nothing.
- 2026-12-13 13:0xZ, calibration 2 (out_r2_315b), both reviewers: lambda accepted (no edge on the 9-point grid).
  MONOTONE rule: a q curve counts as non-monotone only if a step DROPS by more than 0.005 (a quarter of DELTA_POOL); all
  four calibration-2 curves pass. Disclosed: the curve is convex (near 0 to q 0.1, 0.015-0.038 at q 0.2, 0.10-0.13 at
  q 0.4), as expected under ridge shrinkage; the leak's resolution is coarse: the gain reaches 0.04 only around
  q >= 0.25. GRID extended to q in {0.02, 0.05, 0.1, 0.2, 0.3, 0.4, 0.6, 0.8} before the re-run, selection rule
  unchanged; if no q qualifies the row comes back. IDENTITY red at (700, 2048) stays at 0.02; EXPECTED RISK: its dev-seed
  value is +0.018. If it fails in the pilot, the s3 stop rule applies (no third pilot), reported as a finding (likely
  duplicated columns changing ridge's effective strength); the next design compares against a de-duplicated reference.
- 2026-12-13 13:1xZ, calibration 3 (q 0.3/0.6/0.8 into out_r2_315b/q): every cell qualifies at q 0.3 (gains 0.072 /
  0.072 / 0.060 / 0.056 at (64,256) / (64,2048) / (700,256) / (700,2048); floors 0.002 / 0.001 / -0.002 / 0.001; all
  curves monotone under the 0.005 rule; one harness sha a6eae1e2a9c9). Frozen picks: pilot/leak_q_r2.txt.
