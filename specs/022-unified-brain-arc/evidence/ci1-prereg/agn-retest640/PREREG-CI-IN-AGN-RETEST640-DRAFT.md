# CI-IN AGN 10x RE-TEST at 640 encoder units (P8 amendment item 2) -- DRAFT r3 (folds reviewers A and B on r0 and r1; W_in settled by arithmetic and a numpy check), not frozen

Re-tests the decided null of contrast (b) in PREREG-CI-IN-AGN.r1 (frozen sha256 0b24d0d0...8d2c):
NULL-RECORD: ci-in-agn-encoder | units=64 | ticks=30 | seeds=10 | mde=0.04000 | retest=PENDING since ce73e828...
(specs/022-unified-brain-arc/evidence/ci-in-agn-encoder.md). Axis: encoder UNITS 64 -> 640 (author proposal in
RESULT-CI-IN-AGN-LOOK1-1203.md, panel-ruled, run with the reservoir input widening). Same endpoint, bar and control.
One run; its null is final (P8 honesty guard), its charge is credited at 640 units only.

## 1. What changes (only these)
- Net: EpropAudioNet(channels=700, hidden=640, num_classes=21) for AGN and UNT (every arm at 640).
- Pool: the brain's reservoir at the same N = 256 and config, input width n_in = 640, DENSE W_in (256 x 640), built by
  recurrent_pool.make_pool(..., n=256, n_in=640) at 9df8384d760fa557b3c3de6f3f647246c17a64ba
  (claude/project-thread-gbg03i), pinned by full sha at freeze (or 44b463f9's make_reservoir(seed, shape=[256, 640,
  None]) if that lands first, re-pinned by full sha); the harness asserts the constructor equals make_reservoir at
  n_in = 64 (the widening's crc32 pin). The output map's c rule is r1's, unchanged (mean ||u|| = 1.73 per arm).
  Why dense (reviewer A's arithmetic, which settles r1/r2): w_in entries are N(0,1)/8 at any n_in, so a pool unit's
  drive variance is (1/64) x the sum of u_j^2 over the inputs it reaches. With ||u|| fixed by c: tuned 64 = ||u||^2/64;
  dense 640 = ||u||^2/64 (the same); k_in = 64 of 640 = ||u||^2/640 (0.1x). Measured (numpy, 500 random sparse u at
  ||u|| = 1.73, 256 units): drive std 0.222 (64 tuned), 0.217 (640 dense), 0.069 (640, k_in 64), 0.217 (640, k_in 64,
  ||u|| x sqrt(10)). So dense with the registered c rule keeps the tuned drive variance; reviewer B's k_in 64 + norm
  x sqrt(10) is equivalent in variance but changes the registered c target, so dense is chosen. Predicted drive ratio
  640/64 = 1.0; the timing probe's measured mean |W_in u| per arm confirms it before freeze. Disclosed: dense sums 10x
  more inputs of ~sqrt(10)-smaller size, so the drive's distribution is closer to Gaussian than at 64 at equal variance.
- Seeds: a fresh block 9420 onward (9395-9419 spent by r1).

## 2. What does not change
Target (AGN's 21-way label-free target), data split (learner speakers {0,1,2,3,7,8}, scored on {6,9}; the SHD test
split never read), 30 epochs, LR, batch, probe, RS endpoint, MARGIN = 0.05 RS, the planted reds of r1 s3 (permutation
null, label-membership, wrong-sign) re-run at 640 before data, and the e-prop bar (cosine > 0.5 vs BPTT) at 640; the init row is marked NON-DISCRIMINATING.
The e-prop bar carries r1's A-section judgement (reviewer A): the init cosine is non-discriminating; the operative check
is the TRAINED-checkpoint cosine (> 0.5 vs BPTT), with the permutation null and the wrong-sign red, all at 640.

## 3. Decision
- Preconditions before any scored seed (reviewer B item 2): (i) OPERATING RANGE: the pool's mean firing rate over the
  200 check recordings, per arm at 640, lies inside the band [0.5x, 2x] of the same quantity in the 64 regime (UNT at 64,
  seed 9400); outside it, the run halts as a harness defect, never a null. Planted red: SCALE x10 on W_in must leave the
  band (and SCALE x0.1). (ii) Both arms' RS above chance by MARGIN on the pilot seed; else halt.
- Own-target ceiling (reviewer B item 1, condition 2 of B's axis ruling): AGN-640's next-frame accuracy on the same 200
  learner recordings outside task 1 (pilot/agn_target_check.py's set) at epoch 1 vs epoch 30, over seeds 9420-9424,
  reported. Registered consequence: if AGN-640 stalls within 0.02 of r1's 64-unit plateau (~0.17), a null is
  TARGET-limited, recorded as a STRUCTURAL argument (P8 amendment item 4), not as "scale exhausted".
- Contrast (b) only: lower one-sided bound of RS(AGN) - RS(UNT) above 0 = training CHARGED at 640 (a scale-dependent
  finding, P8 item 2; credited at 640 only; the module's disposition stays its own row's call).
- Sequential plan as r1: n0 = 10, looks at 10, 15, 20, 25, 30 seeds, one-sided alpha 0.05 / 5 per look, futility as r1
  (upper bound below MARGIN while lower not above 0 = decided null). Undecided at 30 = INCONCLUSIVE, never a null.
  Simulation with r1's look-1 SD of (b) (0.034; disclosed: measured at 64 units) must show familywise alpha <= .05
  before the first scored seed; the observed SD at 640 is printed at every look.
- P1 amendment item 2: futility is taken only at a look whose mde is <= MARGIN. Pre-registered mde with r1's SD 0.034
  is about 0.034 at n = 10 (one-sided alpha 0.01, power .8), so every planned look qualifies; the mde from the OBSERVED
  640-unit SD is printed at every look, and futility is NOT taken at a look where it exceeds MARGIN.
- A decided null at 640 is the second null: the method is final-null (P8 item 2, a second null applies item 5).
  Deletion target (reviewer B item 4; P8 item 5, "removed, not parked"): the per-step e-prop option a7b52b6e
  (eprop_kernel.step_targets and the [B, T] target path of eprop_grads / bptt_grads, tests/test_eprop_perstep.py) has AGN
  as its only consumer, so a final null deletes it with its GRADIENT_CLAIM row and reds, plus the AGN harness; the AGN
  target and the AGN arm of CI-IN go with it. A charge keeps it (scale-dependent finding, credited at 640).
- Writes one RETEST-RECORD line into the evidence file, referencing this file's frozen sha.

## 4. Disclosures
- A charge at 640 does NOT make AGN CI1's front end: r1's adoption needed (a) AND (b); (a) is not re-tested here, and
  CI1 changes only through a new version before data.
- c and mean_norm_reached are reported per arm and seed: with 640 sparse spike channels the max-norm fallback (r5.1 0c)
  may trigger at a different rate in AGN than in UNT.
- The widening probe's wider-feature penalty does not bear: the probe always reads 4 x 256 phi; any width effect lowers
  both arms alike and cancels in (b), PROVIDED the pool stays responsive (precondition (i)).
- c fixes ||u||; with dense W_in that also fixes the per-unit drive variance at the tuned value (s1). The drive each
  unit sees (mean |W_in u| per arm) is printed by the probe and at every seed and is shared by both arms; the
  firing-rate band (precondition (i)) is the runtime check.

## 5. Cost (probe owed)
At 64 units: UNT 2,156 s, AGN 2,684 s per run (pool + probe ~2,100 s). The 640-unit training cost is measured by one
1-epoch probe of each arm (pilot/agn_probe640.py, output dir TIMING-ONLY-NOT-A-RESULT, never a result) when the lock holders allow.

Owes: the probe, then both reviewers' acks on the frozen sha before the first scored seed.

## 6. r4 addendum (harness built 2026-12-05; not frozen)
- Harness `pilot/agn640.py` (imports agn.py read-only; changes only s1's two items): `range` (s3 (i): per-arm pool mean
  firing rate at 640 over 200 learner recordings vs UNT at 64 seed 9400, band [0.5x, 2x]; planted reds SCALE x10 and
  x0.1 on W_in must each leave the band, else HALT), `ceiling` (own-target next-frame accuracy, epochs 1 and 30, seeds
  9420-9424, flag `target_limited` = |mean epoch-30 - 0.17| <= 0.02), `sim`, and `run` (arms AGN/UNT only, seeds >= 9420,
  REFUSED until FREEZE-AGN-RETEST640.md names this file's sha256; prints and stores mean |W_in u| and pool rate per run).
- `sim` RESULT (100,000 draws, rng 20261205, SD of (b) 0.034 from r1's look 1 at 64 units): familywise alpha 0.0118
  (<= .05), power at MARGIN 0.997, mde at n = 10 = 0.040 (t quantiles, one-sided 0.01, power .8). CORRECTION to s3's
  "about 0.034": that figure used normal quantiles; with t at 9 df the mde is 0.040, still <= MARGIN 0.05, so every look
  still qualifies for futility. The observed 640-unit SD replaces 0.034 at every look.
- Owed before freeze: `range` and `ceiling` and the timing probe (heavy, lock turn), both reviewers' acks.
