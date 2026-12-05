# E2 PREREG -- SNDL's e-prop SHD learner on FULL SHD against the outside judge at the same width (TEXT, pre-data)

Author g5-builder-2, 2026-11-05 ~23:4x CT. Status: DRAFT for g5-reviewer grill + GO. Binding only once GO'd; every later
change is a dated amendment appended BEFORE the data it governs (D-239). No E2 code has run; no E2 data exists.
Sources: E2-ARMS-DRAFT.md; lanes\showcase\SHD-DIAGNOSIS-2026-11-05.md (ranks, s5); ticket issues\02; PREREG-E1.md + E1
results (#8284 arm 4, #8293 arm 5, #8299 arm 1, #8304 arm 2, #8308/#8310 arm 3; arms 6-8 pending at write).

## 0. What E1 established (the reason E2 exists)
E1 verdict (reviewer #8310, readings 1-4): instrument PASS; the learner FITS (arm 1 fit 100.0 %) and TRANSFERS (probe
26.0 % > 8.59 % band); reading 4 does NOT hold: BPTT twin probe 23.0 % vs e-prop 26.0 % (-3.0 pp) and real-batch
cosine(e-prop, BPTT) 0.994-0.998. So the local rule is NOT the bottleneck at this width: the gap from the pilot's 41.2 %
to the outside judge's 77.69 % is SETUP (budget, data, representation, constants). E2 measures how much of it closes.

## 1. Question and outside judge
Q: with SNDL's own e-prop learner (no BPTT learning path; e-prop invariant), at hidden 64, how close does a
pre-registered setup get to Vassallo & Taherinejad 2026 (arXiv 2601.00668) Table I row 8, FC-64, online three-factor
local rule, weights only: **77.69 +/- 2.14 % SHD test** (60 epochs, batch 16, lr 1e-4, 116 pooled channels, absolute
10 ms bins, tau_out >= 1 s)? The judge is a REPORTED number (not reproduced), a non-method control in P8's sense;
E2-6 additionally replicates its configuration in-house. Reported, never merged: test accuracy vs 77.69 (gap in pp),
epochs to plateau, wall time, peak RSS.

## 2. Data and splits
- TRAIN file D:\AI-project\data\shd\shd_train.h5.gz (md5 per D-280). Speakers {0,1,2,3,6,7,8,9,10,11}.
- E2 train = every TRAIN recording of speakers {0,1,2,3,6,7,8,9}; E2 dev = every TRAIN recording of speakers {10,11}
  (the E1 probe speakers; held-out speakers, as the pilot). Counts and the two id lists' sha256 are posted BEFORE any
  training. Dev is used for early stopping, the lr pick and the base pick; never for a reported claim.
- Official TEST file D:\AI-project\data\shd\shd_test.h5.gz: read ONCE, at the very end (s7), for the frozen final
  configuration's seeds and the two references. No other E2 code path opens it.
- Frames built only by shared\shd_frames.py at sha fa48d79d2dd0 (stretch / absolute 10 ms over [0, 1.0 s) / pool 116)
  through the float64 time path; the truncated fraction (events and recordings past 1.0 s) of TRAIN and DEV is posted
  before the first absolute-bin arm. The TEST file is NOT opened for this (B2): its truncated fraction is computed
  inside the single final read (s7) and reported there. No E2 code path opens the TEST file before s7 (no header or
  shape read either); the only exception anywhere is shared\test_shd_frames.py's D-288 one-recording shape test, which
  is not E2 code and reads no label.

## 3. Learner and fixed settings (unless an arm changes exactly one)
EpropAudioNet (sensorimotor/eprop_shd.py at the run tree's sha, asserted via snn_data_lake.__file__), `eprop_grads`,
per-step softmax CE summed over bins, Adam betas (0.9, 0.999), hidden 64, batch 16, init seed per seed index, recurrent.
BASE = the E1 config picked by s4's rule; lr = the E2-0 pick.
Scorers: S_sum = argmax sum_t (y_t + b_out); S_final = argmax (y_T + b_out) (shd_frames.readouts). PRIMARY scorer per
arm = S_final when kappa >= 0.99, else S_sum (diagnosis s5 confound); both always reported.

## 4. Base pick from E1 (rule fixed now; E1 arms 6-8 fill it when posted)
Among E1 arms {1, 6, 7, 8}, BASE = the arm with the highest probe accuracy under its own primary scorer, provided its
lead over arm 1 exceeds E1's pre-registered probe difference margin evaluated at the two arms' OBSERVED probe accuracies
(PREREG-E1's binomial margin formula, n = 200 per arm, one-sided 99 %) instead of the worst-case 11.6 pp (m1);
otherwise BASE = arm 1 (frames A, kappa 0.9). DISCLOSED (m1): arms 6 and 8 are primary-scored by S_final and arms 1 and
7 by S_sum, so the pick compares accuracies under different scorers; both scorers are posted for every arm beside the
pick. Arm 7 is read only against arm 8 (E1 PREREG). The pick is posted as a dated amendment, citing the E1 result posts,
BEFORE E2-0 runs.

## 5. Arms (each a SINGLE change vs its stated baseline). HEAVY = full E2 train for more than 10 epochs; the size
estimate: E1 ran ~0.11-0.13 s/update at hidden 64 batch 16 (3,750 updates in 412-503 s); ~6,900 train recs / 16 =
~430 updates/epoch -> ~50-60 s/epoch + dev eval -> ~1 h per 60-epoch arm per seed. Peak RSS is MEASURED by a 20-update
profile on full-train frames before E2-0 (D-262: > 4 GB -> heavy regardless of duration).
| # | arm | single change | baseline | budget | class |
|---|---|---|---|---|---|
| E2-0a/b/c/d | lr pick | Adam lr in {1e-4, 3e-4, 1e-3, 2e-3} (one arm each; 2e-3 = the module default and BASE's own lr, B4). PICK RULE: argmax of the dev primary-scorer accuracy at epoch 10; tie (equal to 0.1 pp) -> the smaller lr. Dev-only selection | -- | 10 epochs, dev read at epoch 10 | LIGHT if profile RSS <= 4 GB, else HEAVY |
| E2-P | pilot-like reference (B3) | BASE at lr 2e-3 trained 2 epochs on E2 train (the pilot's budget), same seed indices as E2-1 | -- | 2 epochs | LIGHT if profile RSS <= 4 GB, else HEAVY |
| E2-1 | full-budget baseline | BASE + E2-0 lr, cap 60 epochs, early stop (s6) | -- | <= 60 epochs | **HEAVY** |
| E2-2a/b/c | membrane decay | alpha in {0.95, 0.98, 0.99} (EpropAudioNet alpha=) | E2-1 | <= 60 epochs | **HEAVY** |
| E2-3 | channel pooling | 700 -> 116 (shd_frames.pool_channels; channels=116) | E2-1 | <= 60 epochs | **HEAVY** |
| E2-6 | published-config replication | ALL of Vassallo row 8 at once: feed-forward (W_rec zeroed and its update masked in the harness; no src change), 116 channels, absolute 10 ms bins, kappa = exp(-0.010/1.0) (tau_out 1.0 s, the judge's lower bound), per-step CE, lr 1e-4, batch 16, 60 epochs. Judge settings NOT KNOWN from its text (m4), taken from BASE: hidden membrane alpha / tau_m, weight init (g_in, g_out), threshold v_th, surrogate height (SNDL 0.3 vs the judge's 0.3/v_th), Adam betas | stand-alone | 60 epochs, no early stop (as the judge) | **HEAVY** |
| E2-R1 | logistic reference | multinomial logistic regression on the BASE frames flattened (identical frames) | -- | fit to convergence | LIGHT |
| E2-R2 | count reference | linear classifier on per-recording spike COUNTS per channel (no time); reproduces the Cramer 2020 floor (56-60 %) on SNDL's split | -- | fit to convergence | LIGHT |
| E2-RED | broken arm | BASE with lr = 0 on ALL params, 2 epochs of full train, dev scored | -- | 2 epochs | LIGHT |
Excluded from E2 (each changes `eprop_grads`, i.e. SRC: own row + review + fresh cosine): rate regularization
(diagnosis rank 6b), ALIF + refractory (rank 7). Recorded, not run.
References R1/R2: sklearn if importable in .venv-lake (checked before freeze, posted), else a numpy softmax regression
(L2 1e-4, full-batch gradient descent until the loss changes < 1e-6 per step or 5,000 steps). Installs are owner-gated.

## 5a. Run order (D-295: headline first) and execution
- Order: (1) E2-0, its four lrs in parallel, 10 epochs; (2) E2-1 = the headline best-config arm (BASE + E2-0's lr),
  seeds 0-3; (3) E2-RED, R1, R2, E2-P (light); (4) E2-6; (5) E2-2a/b/c, E2-3 as time allows. An arm not run by the
  showcase deadline is reported "NOT RUN" (every run arm is reported; none is dropped after seeing data). The Holm
  family (s7) is the set of comparative arms that RAN, m = that count, fixed before their first look.
- Execution clause: seeds and arms may run as PARALLEL single-thread processes (torch.set_num_threads(1), one process per
  arm x seed) with identical config. This is an execution detail: each process reads its own frames, seed and rng
  streams, so its result does not depend on what runs beside it; each process's config, seed, sha of the harness and
  peak RSS are logged. HEAVY processes run under the integrator's HEAVY-RUN.lock.
- CONCURRENCY LIMIT (F2, #8320; group host rule "1 heavy run at a time"): N parallel HEAVY processes count as ONE heavy
  run ONLY if the orchestrator rules so (a D-row) before launch; without that ruling they run SERIALLY. Under the ruling,
  N_max = min(8, floor((avail_MB - 6144) / (1.25 x P_MB))), where P_MB = the peak RSS measured by the 20-update profile
  on full-train frames (posted before E2-0; full-train frames are ~0.97 GB uint16 per process) and avail_MB = available
  physical memory read at launch; AND the launch is refused unless commit stays < 70 % with N x P_MB added and the
  nonpaged gate is green. N_max is posted with its inputs before the first parallel launch; the in-run abort guards
  (D-32 85 % commit, D-118 nonpaged, D-129 88 %) still apply and an aborted look is VOID for those processes.

## 5b. OPTIONAL declared variant E2-G (a DIFFERENT setup from the batch-16 judge)
- Change vs E2-1: CUDA device, batch B = 128, Adam lr = lr_pick x sqrt(128 / 16) (square-root scaling, stated before
  data), same epoch cap and early-stop rule, seeds 0-3.
- ENTERS only if g5-integrator's GPU probe (posted before E2-G) shows a real speed-up: wall time per full E2-train
  epoch <= 0.5 x the CPU batch-16 time measured in E2-1. Otherwise E2-G is not run, and that is reported.
- Labelled everywhere "different setup (batch 128, CUDA)": it is NOT in the Holm family, NOT eligible as FINAL CONFIG,
  and NOT compared against the judge as like-for-like. If run, it enters the single TEST read as a labelled variant.
  Disclosed: CUDA kernels are not bit-deterministic across runs, so its seeds are reproducible in distribution only.

## 6. Training rule (every trained arm)
- Epoch = one pass over E2 train in a per-epoch shuffled order (rng seed = 9400 + seed index).
- After every epoch: dev accuracy (both scorers), train accuracy on a fixed 800-recording train probe (drawn once, rng
  9401, posted by sha), loss, wall time, peak RSS.
- EARLY STOP: stop when the dev primary-scorer accuracy has not exceeded its running best by > 0.5 pp for 10
  consecutive epochs, or at the cap of 60 epochs. The reported checkpoint = the best-dev epoch's state (sha256 posted).
- E2-6 runs the full 60 epochs with no early stop (the judge's protocol); its best-dev checkpoint is also reported.

## 7. Seeds (P1 amendment: measured SD, sequential) and the single TEST read
- SD pilot: E2-1 with 3 seeds (seed indices 0-2). sigma = the sample SD of their best-dev accuracy. DISCLOSED (m3):
  sigma is the SD of E2-1's LEVEL, while the tests use PAIRED differences over matched seed indices; with positive
  between-arm correlation the paired SD is smaller, so n is plausibly conservative. E2-1's 3 pilot seeds ARE reused as
  the first 3 matched seeds of every comparison (P1: stated, not hidden; they also set sigma).
- Comparative claims (an arm vs E2-1): two-sided paired difference over matched seed indices; target effect 3.0 pp;
  n per arm from sigma by power 0.8 at alpha 0.05 two-sided, minimum 3, hard cap SEED_CAP = 4 (D-295, orchestrator,
  owner: showcase tomorrow). A cap below the power n is DISCLOSED as an underpowered look, and a null there reads
  "inconclusive", never "no effect". With n <= 4 the two looks are n = 3 and n = 4.
- Each arm's per-seed figure is its BEST-DEV accuracy, the maximum over up to 60 epoch reads on the same dev set
  (m2): an optimistic bias of roughly equal size across arms, DISCLOSED; the single TEST read is not affected by it.
- Sequential: look 1 at n = 3, look 2 at n = 4 (SEED_CAP); Lan-DeMets O'Brien-Fleming spending at information
  fraction 3/4 for look 1 and 1 for look 2 (F1, #8320); futility at look 1 if the observed difference is < 0 pp
  (non-binding). Each look's arithmetic is posted.
- MULTIPLICITY (B1): the four comparative arms (E2-2a, E2-2b, E2-2c, E2-3) form ONE family. At each look, the look's
  O'Brien-Fleming nominal alpha is split across the arms still open by HOLM's step-down (sort the p-values ascending;
  compare the k-th to alpha_look / (m - k + 1), m = arms open at that look; stop at the first non-rejection). An arm
  rejected at look 1 stays rejected; the others go to look 2.
- FINAL CONFIG = E2-1, or, among the E2-2/E2-3 arms that survive Holm with a POSITIVE mean difference, the one with
  the largest dev mean. The pick uses DEV only; stated as a dated amendment before the TEST read.
- TEST READ (ONCE, the only time E2 opens the TEST file): the FINAL CONFIG's seeds, E2-P's seeds (pilot-like, same seed
  indices), E2-6's seeds and R1/R2, each scored on the official TEST file in ONE process; TEST truncation fraction
  computed there (B2); mean +/- SD across seeds; gap to 77.69 pp. No configuration choice may follow it.

## 8. Reachable red, controls, verdicts (written before data)
- E2-RED must score dev inside the binomial 99 % one-sided chance band for the dev count (computed and posted with the
  dev count); outside -> E2 VOID (instrument).
- R2 must land within 56-60 % +/- its binomial 99 % band on SNDL's split; outside -> reported as "Cramer floor not
  reproduced on this split", and the "below a time-free classifier" claim is not used.
- Verdicts (reported, the judge is never merged): CLOSED (final-config TEST mean >= 75.55 %, i.e. within the judge's
  -1 SD); NARROWED (final-config TEST mean exceeds E2-P's TEST mean, same read, same scorer, same seed indices, by a
  paired difference significant at alpha 0.05 two-sided); NOT NARROWED (otherwise). Like with like (B3): the pilot's
  reported 41.2 % was measured on the owner's M2 on a split and scorer not on this host (diagnosis s1 "owed"), so it is
  quoted DESCRIPTIVELY only, never in a verdict.
- E2-6 reading: within 77.69 +/- 2 x (2.14 + its own seed SD) -> "judge reproduced in-house with SNDL's code";
  far below -> "implementation gap, not configuration" (diagnosis s5).

## 9. Ambition record (raising-ambition self-apply)
- Axis: Depth. Rungs: (1) one full-SHD run of the pilot config at 60 epochs; (2) the single-change arms + in-house
  replication of the judge's configuration + two non-spiking references, sequential seeds, one TEST read; (3) also the
  src-changing arms (rate reg, ALIF) and a learned per-neuron alpha.
- PICKED: rung 2. Rung 3 RULED OUT: those arms change `eprop_grads` (src), which owes its own row, review and a fresh
  e-prop/BPTT cosine (e-prop invariant), and D-282 asks for presentation results first.
- Outside judge: Vassallo row 8 (77.69 %), plus R2's published Cramer floor and E2-RED's chance band.

## 10. Where things land
Harness under lanes\tickets\SHOWCASE-EXP\e2\ (no src change, no lake write, no Brain constructed). HEAVY arms are run
by g5-integrator under HEAVY-RUN.lock; LIGHT arms by a builder under LIGHTRUN (lock check in its own call, avail RAM >
6,144 MB, leakwatch not WARN-by-level, never beside another LIGHTRUN or inside a wpr window). Results: board `post --kind
result --cite` per arm; g5-reviewer re-derives every number before any slide use.

## Revision log (pre-GO; no data exists)
- r1 2026-11-05 ~23:2x: b7ccbdbfc65c, submitted #8311.
- r2 2026-11-05 ~23:4x: folds g5-reviewer #8312. B1 Holm over the 4 comparative arms inside the OBF looks, dev-only
  pick (s7). B2 TEST never opened before s7; TEST truncation computed in the final read (s2, s7). B3 NARROWED vs a
  pilot-like arm E2-P scored in the same TEST read; the 41.2 % is descriptive only (s5, s8). B4 lr set includes 2e-3,
  pick rule argmax dev at epoch 10, tie -> smaller lr (s5). m1 base pick uses the observed-accuracy margin, scorers
  differ disclosed (s4). m2 best-dev bias disclosed (s7). m3 level SD vs paired test, pilot seeds reused, stated (s7).
  m4 judge unknowns listed for E2-6 (s5). m5 SEED_CAP set by the orchestrator before E2-1 (s7).
- r3 2026-11-06 ~00:0x: D-295 (orchestrator; owner: showcase tomorrow). SEED_CAP = 4, underpowered nulls read
  "inconclusive" (s7). Headline-first run order, every run arm reported, Holm family = comparative arms that ran (s5a).
  Parallel single-thread execution clause (s5a). Optional declared variant E2-G: CUDA batch 128, lr x sqrt(8), entry
  gated by the integrator's GPU probe (>= 2x faster per epoch), outside the Holm family and the final pick (s5b).
- r4 2026-11-06 ~00:1x: g5-reviewer CONDITIONAL GO #8320 fixes. F1 look 2 at n = 4, OBF fraction 3/4 (s7). F2
  concurrency limit: parallel HEAVY processes = one heavy run only by orchestrator ruling, else serial; N_max formula
  from the measured profile peak RSS, avail RAM floor 6,144 MB, commit < 70 %, nonpaged gate (s5a).

## Amendment A1 (2026-11-06 ~00:0x, g5-integrator, run-owner D-295/D-296): s4 BASE PICK, posted BEFORE E2-0 (no E2 data exists)
Inputs = E1 final evals (E1-RESULT.md 062c563c3d82; arms 1/6/7 re-derived #8301/#8317/#8327, arm 8 #8330), probe under
each arm's PRIMARY scorer (S_final if kappa >= 0.99, else S_sum): arm 1 S_sum 26.00 %; arm 7 S_sum 25.00 %; arm 8
S_final 22.50 %; arm 6 S_final 16.50 %. Both scorers for every arm (m1): arm 1 26.00/24.50, arm 6 16.00/16.50, arm 7
25.00/23.00, arm 8 18.50/22.50 (S_sum/S_final). The highest is arm 1 itself, so no lead-over-arm-1 test applies:
**BASE = arm 1 (frames A stretch, kappa 0.9)**; primary scorer S_sum.
Execution facts fixed here, before data: init seed = 9500 + seed index (s3 "init seed per seed index" unspecified
before); per-epoch shuffle default_rng([9400 + seed index, epoch]) (s6's 9400 + seed index, epoch-mixed); train probe =
800 E2-train recordings drawn once by default_rng(9401); E2-0 runs seed index 0; frames from D-296's memmap
(framesA_f32.npy, MANIFEST checks asserted in every log head); one torch thread per process; within a batch the memmap
rows are gathered in file order (the batch's loss/grads are sums over its samples: the order changes only float
summation order, disclosed). Harness: e2\e2_run.py (sha in the GO request and every log head).

## Amendment A2 "STEP 1" (2026-11-06, g5-builder-2; D-297, owner verbatim "Yes, start step 1"): GPU single-change arms, TEXT BEFORE ANY STEP-1 DATA
No step-1 arm has run; no step-1 frames other than the existing frames-A memmap exist. Binding only after g5-reviewer GO.
Where A2 and s5-s8 differ, A2 governs the step-1 arms only; E2-0/E2-1/E2-P/E2-RED/E2-G as already run are unchanged.

### A2.1 Base (a DIFFERENT setup from the batch-16 judge)
BASE-G = E2-G as run (GO #8354; e2g_run.py 967c93c07843 importing e2_run.py 55de6effccc8): CUDA, batch 128, lr =
3e-4 x sqrt(128/16) = 8.485e-4 (computed in code), frames A (stretch, 700 ch), kappa 0.9, hidden 64, recurrent, init
9500 + s, shuffle [9400 + s, ep], cap 60, s6 early stop, primary scorer S_sum. Its best-dev S_sum per seed (out\E2-G_s*\
log.jsonl final rows): s0 42.53, s1 43.65, s2 48.18, s3 46.95; mean 45.33 %, sample SD 2.67 pp. Every step-1 arm is
labelled "different setup (batch 128, GPU)" and is never compared like-for-like with the judge (batch 16, CPU) or with
E2-1. Disclosed as in #8354: d1 batch 128 drops the 97-recording remainder each epoch; d2 CUDA checkpoints are scored on
the device they were trained on; CUDA kernels are not bit-deterministic (seeds reproducible in distribution only).

### A2.2 Arms (each a SINGLE change vs BASE-G unless stated; seeds 0-3; every other setting = BASE-G)
| # | change | frames / net |
|---|---|---|
| S1a | absolute 10 ms bins over [0, 1.0 s) (frames B) | full-train frames-B float32 memmap built by g5-builder-1 ONLY through shared\shd_frames.absolute_frame at fa48d79d2dd0 (float64 time path), MANIFEST + sha asserted in every log head; mismatch = VOID. The TRAIN and DEV truncated fractions (events and recordings at t >= 1.0 s) are posted from the MANIFEST BEFORE S1a's first epoch |
| S1b | 700 -> 116 channel pooling (Vassallo 2026 grouping: sums of 6 adjacent channels; channels 696-699 join group 115, as disclosed in shd_frames) | frames A pooled with shd_frames.pool_channels semantics; if pooling runs on device, the first 50 train rows are asserted values-identical to shd_frames.pool_channels before epoch 1 (mismatch = VOID); EpropAudioNet(channels=116) |
| S1c | long readout: kappa = exp(-BIN_S / TAU_OUT_S) with BIN_S = 0.010 s (shd_frames.BIN_S) and TAU_OUT_S = 1.0 s (the judge's stated lower bound tau_out >= 1 s) = 0.990050; computed IN CODE from those two named constants and logged, never typed | frames A. DISCLOSED: on stretch frames one bin spans (t1 - t0)/100 = 2.3-13.7 ms per recording, so the effective tau_out on frames A is 0.23-1.37 s, not 1 s; the 10 ms bin is used so S1c is exactly the c-component of S1d (where the bin IS 10 ms), and so S1c's kappa equals E2-6's |
| S1d | a + b + c combined (THE CANDIDATE): frames B, pooled to 116, kappa 0.990050 | as S1a + S1b + S1c |
| S1d-L | lr check on S1d: lr in {4.243e-4, 8.485e-4, 1.697e-3} (= 8.485e-4 x {0.5, 1, 2}, computed in code) | seed index 0, full s6 rule; PICK = argmax best-dev primary-scorer accuracy; tie (<= 0.1 pp) -> 8.485e-4. If the pick != 8.485e-4, S1d is ALSO run at the pick, seeds 0-3, as arm "S1d@lr" (a candidate for A2.5; outside the Holm family because its lr no longer follows BASE-G's rule) |
| S1-RED | S1d with lr = 0 on ALL params, 2 epochs, seed 0, dev scored | reachable red: must land inside s8's binomial 99 % one-sided chance band for n_dev = 1787; outside -> every step-1 result VOID (instrument) |

Primary scorer by the existing s3 rule: kappa >= 0.99 -> S_final, so S1c, S1d, S1d-L and S1d@lr are primary-scored by
S_final and S1a, S1b by S_sum. DISCLOSED: S1c's change therefore carries its scorer with it (by a rule fixed before
data); both scorers are posted for every arm and seed, and the S_sum-vs-S_sum paired difference is posted beside every
primary comparison (descriptive, outside Holm).

### A2.3 Training and execution
- s6 applies unchanged: per-epoch dev (both scorers), 800-recording train probe, early stop at no > 0.5 pp gain over
  the running best for 10 epochs, cap 60, best-dev checkpoint + sha256.
- Harness: e2g_run.py extended by ONE posted diff + new sha that adds only --frames {A,B}, --pool {700,116}, --kappa-tau
  (the S1c formula) and --lr-mult, each defaulting to BASE-G's behaviour; the GO for A2 covers that sha only.
- Concurrency (D-296): processes launched together by g5-integrator under ONE HEAVY-RUN.lock = one heavy run, nothing
  else beside it. N = min(8, floor((avail_MB - 6144) / (1.25 x P_MB)), floor((VRAM_free_MB - 1024) / V_MB)), re-read per
  batch; P_MB = the measured private RSS per GPU process and V_MB = the measured peak VRAM per process (E2-G's measured
  figures, else the first step-1 process's, posted before the parallel launch; RTX 5070, 12 GB). Any process seeing
  avail < 6144 MB -> stop launching; commit < 70 % with N x P_MB added; nonpaged gate green. The abort guards (D-32,
  D-118, D-129) apply; an aborted process's arm-seed is VOID and reported. Not ready in time -> serial.
- Order: S1-RED + S1d-L first (one launch), then S1d, S1a, S1b, S1c (the candidate first), then S1d@lr if owed. An arm
  not run by the showcase deadline is reported "NOT RUN"; none is dropped after seeing data.

### A2.4 Comparisons (dev only)
- Family = {S1a, S1b, S1c, S1d} that ran, each vs BASE-G: two-sided paired difference of best-dev primary-scorer
  accuracy over matched seed indices 0-3 (BASE-G's 4 completed seeds are the pairs). ONE look at n = 4 (SEED_CAP, D-295;
  all seeds of an arm launch together, so no interim look exists and the P1 sequential design reduces to its cap). Holm
  step-down at alpha 0.05 over m = the arms that ran.
- Power DISCLOSED: BASE-G's level SD is 2.67 pp; at a 3.0 pp effect, power 0.8 asks for more than 4 seeds unless the
  paired SD is far below 2.67, so n = 4 is UNDERPOWERED for 3 pp effects: a null reads "inconclusive", never "no effect".
- Each per-seed figure is a best-dev maximum over up to 60 reads (s7 m2 bias, disclosed; TEST is not affected).

### A2.5 Choice and the ONE TEST read
- CHOSEN = the arm with the largest dev mean (primary scorer) among {BASE-G, S1a, S1b, S1c, S1d, S1d@lr} that ran with
  all 4 seeds. DEV ONLY; posted as a dated note BEFORE the TEST read. Holm significance governs only the CLAIM "arm X
  improves on BASE-G", not the choice (a choice made on dev leaves the TEST estimate of the chosen arm unbiased).
- This read REPLACES s7's TEST read and is E2's only TEST read: ONE process; the chosen arm's 4 seed checkpoints on the
  official TEST file, frames built by shd_frames at fa48d79d2dd0 in the chosen representation (TEST truncation fraction
  computed there, B2), on the training device (d2); mean +/- SD; gap to 77.69 pp labelled "different setup (batch 128,
  GPU)". As labelled references in the same process (no choice may follow): the E2-1 and E2-P seed checkpoints that
  exist at that time, each scored in its own representation. NARROWED (s8) is read only if E2-P's seeds exist.
- The figure "55-75 %" quoted for the candidate is an ESTIMATE (diagnosis / orchestrator), not a pre-registered
  prediction: no verdict uses it, and it is never shown as a result.

### A2.6 Ambition record (self-apply)
Axis Depth. Rungs: (1) S1d alone; (2) the four single-change arms + the combination + an lr check + a red, one TEST read
on a dev-chosen config; (3) also the judge's feed-forward wiring and a learned tau_out. PICKED rung 2. Rung 3 RULED OUT:
feed-forward is E2-6's full-replication arm (P2: one home), and a learned tau_out changes eprop_grads (src: own row,
review, fresh e-prop/BPTT cosine). Outside judge: Vassallo row 8 (77.69 %, labelled different setup), S1-RED's chance
band, BASE-G's measured seeds.
Process fact disclosed: A2 was appended while HEAVY-RUN.lock was live, so no board claim could be taken (D-20b forbids
board python under the lock); the edit is an append after A1, the prior bytes unchanged.

## Amendment A3 "STEP 2: WIDTH" (2026-11-06 ~01:1x, g5-builder-3; D-298, owner verbatim "We can start step 2 with more neurons, I don't care how many"): TEXT BEFORE ANY STEP-2 DATA
No step-2 arm has run. Binding only after GO from g5-reviewer AND g5-reviewer-2. Appended to PREREG-E2.md ffdf071ce693
(25,969 B, 0 CR); prior bytes unchanged. Where A3 and A2 differ, A3 governs the step-2 arms and the A2.5 widening below
only. Deltas against A2 by section number; everything not named here follows A2.

### A3.0 Capability facts (read-only; origin/main 847706a7 == int3 265b8193 for both files, `git diff --stat` empty)
- Width is a constructor argument, no src change: `EpropAudioNet(..., hidden=...)` eprop_shd.py:178, stored :192. Init
  is width-normalized: W_in x g_in/sqrt(n_in) :202, W_rec x g_rec/sqrt(h) :203, W_out x g_out/sqrt(h) :205. Measured
  (#8360, synthetic input): init spike rate 0.079-0.102 at every width 64-1024, at both 700 and 116 channels.
- The net is RECURRENT: W_rec :207 (zero diagonal :204), used in the e-prop loop :275, :296, gradient :315.
- ALIF and firing-rate regularization are ABSENT from eprop_shd.py (Grep; known positive `eps_rec` fires at :281, :309,
  :311). Rate reg is also absent from reasoning/eprop.py and training/eprop_lm_alif.py (known positive "eligib": 19 and
  34 hits). Both need src (separate row, A3.6); step 2 does not wait for them.

### A3.1 Base (fixed now, before data)
BASE-W = A2.5's CHOSEN arm if its dated dev-only note is posted before step 2's first launch; otherwise BASE-G (A2.1).
The base used is written in every step-2 log head ("base": name + runner flags). Primary scorer follows BASE-W's kappa by
the s3 rule (S_final if kappa >= 0.99, else S_sum); both scorers posted for every arm and seed.

### A3.2 Arms (each a SINGLE change vs BASE-W: `hidden` only; seeds 0-3; every other setting = BASE-W, lr included)
| # | change |
|---|---|
| W128 / W256 / W512 / W1024 | hidden = 128 / 256 / 512 / 1024 (BASE-W hidden = 64; 1024 is 16x, past the P8 10x bar) |
| W-RED | W1024 with lr = 0 on ALL params, 2 epochs, seed 0, dev scored. Must land inside the 99 % one-sided chance band for n_dev = 1787 (6.20 %, #8356/#8366); outside -> every step-2 result VOID (instrument) |
| W-CTRL (non-vacuity) | the step-2 runner at --hidden 64 with BASE-W flags reproduces BASE-W's seed-0 init_sha BEFORE any W arm launches (width is the only change); every W log head records hidden, param count and W_rec shape (h, h); mismatch = VOID |
| W-L (optional, outside Holm) | only if time remains after all W arms: lr x {0.5, 2} on the dev-best width, seed 0, s6 rule. Descriptive only; never enters CHOSEN |
DISCLOSED: lr is held at BASE-W's value at every width (single change); width x lr is untested in the claim, so a W null
can be an lr mismatch and reads "inconclusive" (A3.4), never "width does not help".

### A3.3 Execution
- Runner: A2.3's knob diff of e2g_run.py plus ONE flag `--hidden H` (default e2_run.HIDDEN = 64), constructing
  EpropAudioNet exactly as the knob path does with only `hidden` changed (requested of g5-builder-2, 2026-11-06). The A3
  GO covers only the sha reviewer-2 agrees (A2 C2). No second runner.
- Sizing (LIGHTRUN #8359/#8360, synthetic input, B 128, T 100; train 6369 -> 49 updates/epoch):
  | hidden | ms/update 700 ch | ms/update 116 ch | step-only peak VRAM MB 700 / 116 | est. train s/epoch, 700 ch |
  |---|---|---|---|---|
  | 64 | 53.5 | launch-bound (96.8 noisy) | 134 / 23 | 2.6 (E2-G measured ~4 incl. eval) |
  | 128 | 92.1 | 70.7 | 221 / 46 | 4.5 |
  | 256 | 180.4 | 82.0 | 425 / 152 | 8.8 |
  | 512 | 444.4 | 233.3 | 884 / 558 | 21.8 |
  | 1024 | 1235.0 | 822.4 | 2479 / 2147 | 60.5 |
  Per-process VRAM ~ E2-G's measured 2311 MB (h64, 700 ch, frames on GPU) + the step delta: ~2.4 / 2.6 / 3.1 / 4.7 GB at
  h128/256/512/1024, 700 ch; ~1.8 GB less at 116 ch (frames 0.36 GB). RAM side: E2-G's host PRIVATE was 4.4 GB per
  process (#8356), not psutil RSS 3542; g5-integrator measures private per width before launch and sizes N by A2.3's
  formula (expected N = 1 at h1024).
- Order: W-CTRL, W-RED (~2.5 min), then ASCENDING width W128 -> W256 -> W512 -> W1024, all 4 seeds of a width before the
  next. Reason, stated before data: a deadline cut then loses the top of the curve, never the curve. Estimate: W1024 up
  to ~1 h per seed at the cap of 60 (E2-G's early stop ended at 18-34 epochs). An arm not run by the showcase deadline is
  reported "NOT RUN"; none is dropped after seeing data (A2.3's clause).
- One heavy run at a time under HEAVY-RUN.lock (g5-integrator); s6 training rule unchanged.

### A3.4 Comparisons (dev only), P1 sample size, P8 null scale
- Family = {W128, W256, W512, W1024} that ran with 4 seeds, each vs BASE-W: two-sided paired difference of best-dev
  primary-scorer accuracy over matched seed indices 0-3; ONE look at n = 4 (SEED_CAP, D-295; an arm's seeds launch as one
  block, no interim look); Holm step-down at alpha 0.05 over the arms that ran. A trend across widths is descriptive only.
- Sample size (P1): measured SD = BASE-W's level SD (BASE-G 2.67 pp, A2.1), a conservative proxy for the paired SD;
  claimed effect 3.0 pp (s7). At n = 4, two-sided 0.05, power 0.8: mde ~ (t.975,3 + t.80,3) x SD / sqrt(4) =
  (3.182 + 0.978) x 2.67 / 2 ~ 5.6 pp > 3.0 pp -> UNDERPOWERED: a null reads "inconclusive", never "no effect".
- Null scale (P8 amendment): the sweep IS the scale axis (units = hidden). Each width posts one NULL-RECORD line: units =
  hidden, updates = epochs_run x 49, seeds = 4, mde at n = 4 from the measured paired SD, re-test state. A "wider does
  not help" reading is credited only at the largest width that completed 4 seeds. Step 2 deletes nothing.

### A3.5 Widening A2.5 (the ONE TEST read stays ONE)
- CHOSEN (A2.5) becomes: the arm with the largest dev mean (primary scorer) among A2.5's set PLUS {W128, W256, W512,
  W1024} that ran with all 4 seeds. DEV ONLY, posted as a dated note BEFORE the TEST read.
- E2's single TEST read waits until every step-2 arm has finished or been declared NOT RUN (g5-integrator ACK by
  SendMessage 2026-11-06 ~01:1x, board ack owed after its lock releases). If the A2.5 read has already happened when A3
  is GO'd, step 2 gets NO TEST read and is reported dev-only (no extra read, ever).
- A width arm in the TEST read is scored in BASE-W's representation (frames, pooling, kappa), on its training device
  (d2), labelled "different setup (batch 128, GPU)". Published local-rule widths are CONTEXT only, never a verdict:
  64 hidden 77.7 %, 128 hidden 79-86 %, recurrent e-prop 450 hidden 80.8 % (lanes\showcase\COMPARISON-RESEARCH-2026-11-05.md).

### A3.6 Ambition record (self-apply) + the src row
Axis Depth. Rungs: (1) width arms only; (2) width arms + a reachable red at the largest width + the init-sha
non-vacuity control + measured sizing + the shared single TEST read; (3) width x {ALIF, rate regularization, learned
tau}. PICKED rung 2. Rung 3 RULED OUT: ALIF and rate reg change eprop_grads (src: own row, red first, own review, fresh
e-prop/BPTT cosine per the e-prop invariant, one change per commit), and D-298 says step 2 must not block on src. That
row is ticket lanes\tickets\SRC-ALIF-RATEREG-SHD.md. Outside judge: the published local-rule widths (context), W-RED's
chance band, BASE-W's measured seeds.
Process fact disclosed: A3 was appended while HEAVY-RUN.lock was live (01:00), so no board claim could be taken (D-20b);
an append after A2, prior bytes unchanged (prefix 25,969 B = ffdf071ce693).

### A3.7 Review folds (2026-11-06, g5-builder-3; g5-reviewer GO cond. (b), g5-reviewer-2 conditional GO F1/F2; before any step-2 data; append, prefix 33,501 B = f9fb2755d744 unchanged)
- F1 / (b), added to A3.4 (P8 item 4 disclosure): if BASE-W = A2.5's CHOSEN, BASE-W was picked as the dev-mean MAX over
  the step-1 arms, so its best-dev seed figures carry a selection (winner's-curse) bias UPWARD. Every W-vs-BASE-W paired
  difference is therefore biased TOWARD ZERO or negative (conservative against width): a W null there is doubly
  "inconclusive", and a W positive survives that bias. The single TEST read is unaffected (the chosen arm's TEST estimate
  stays unbiased). If BASE-W = BASE-G, no step-1 selection applies.
- F2, added to A3.3: NOT-RUN CUTOFF, fixed now, before the first W launch: at 2026-11-06 07:30 CT, every W arm without
  4 completed seeds (done rows in its 4 log.jsonl) is "NOT RUN" for CHOSEN and the claim, whatever its partial dev
  curves show; running processes may finish, but their results are reported descriptively only. The orchestrator may
  set an EARLIER cutoff only by a dated note posted BEFORE the first W launch; no change after it. W-L never enters
  CHOSEN (A3.2).
- Owed measurement (reviewer-2 m1; not a gate, no verdict depends on it): before any slide says "the local rule matches
  backprop" for hidden > 64, the e-prop vs BPTT hidden-gradient cosine is measured at W256 and W1024 on ~10 real TRAIN
  batches (LIGHTRUN, D-262 conditions); until then that claim is stated for hidden 64 only (E1 arm 3).

## Amendment A4 "EXPLORATORY: ALIF + RATE REG" (2026-11-06, g5-builder-3; D-304, owner verbatim "Design all of this as well to see if we can boost results, I don't need a lot of testing"): TEXT BEFORE ANY A4 DATA
EXPLORATORY: no claim, no Holm family, never enters CHOSEN (A2.5/A3.5), NO TEST read. Dev only. Binding after
g5-reviewer-2 code-review AGREE of the src sha + GO of this text. Append; prefix 35,056 B = 3a48ecb2c729 unchanged.

### A4.1 Src (branch claude/b3-alif-rr-1106, own worktree D:\AI-project\lanes\sndl-b3-alif-1106; never int3 tonight)
- eprop_shd.EpropAudioNet gains `beta`, `adapt_decay`, `c_reg`, `f_target` (defaults 0 / 0.95 / 0 / 0 = the exact LIF
  path, bit-identical grads). ALIF: threshold v_th * (1 + beta * a), a <- adapt_decay * a + z; e-prop eligibility with
  the adaptive term e = psi * (eps_v - beff * eps_a), eps_a <- psi * eps_v + (rho - psi * beff) * eps_a (Bellec 2020).
  Rate reg: loss += 0.5 c_reg B T sum_j (f_j - f_target)^2; local gradient c_reg (f_j - f_target) sum_t,b e_ji(t). No BPTT
  path; no `.backward()`.
- Recurrence (D-304 item 3): ALREADY PRESENT (W_rec, A3.0); no change, no arm.
- Tests: tests/test_eprop_shd_alif_ratereg.py, one per mechanism: e-prop vs an independent autograd BPTT of the same
  ALIF/rate loss, cosine > EPROP_BPTT_COSINE_FLOOR (0.5), plus non-vacuity (ALIF lowers the rate, changes the grad,
  `readouts` reproduces the reference forward). Red shown FAIL on the unchanged int3 src first.
- SCORER (binding): shd_frames.readouts restates the FIXED-threshold LIF and is WRONG for beta > 0. ALIF arms are scored
  ONLY through `net.readouts(x)` -> (S_sum, latent, S_final). Runner check before epoch 1: at beta = 0, net.readouts'
  S_sum and S_final equal shd_frames.readouts on the first 256 dev rows (bit-equal); mismatch = VOID.

### A4.2 Arms (single change vs BASE-X = A2.5 CHOSEN if posted before A4's first launch, else BASE-G; seeds 0-1; GPU b128)
| # | change | values (fixed now; exploratory picks, disclosed as guesses, not derived) |
|---|---|---|
| X-ALIF | beta, adapt_decay | adapt_decay = exp(-BIN_S / TAU_A_S), BIN_S = 0.010 s (shd_frames.BIN_S), TAU_A_S = 0.2 s -> 0.951229 (computed in code); beta = 0.1 (steady-state a ~ f/(1-rho) ~ 5 at the observed rate ~0.25 -> threshold +~50 %) |
| X-RR | c_reg, f_target | c_reg = 1.0, f_target = 0.10 (E2-G's observed rate 0.25-0.29 per bin, pulled down) |
Everything else = BASE-X (lr, hidden, frames, pooling, kappa, s6 early stop, cap 60). Both scorers posted; primary by
s3's kappa rule. Reading: dev mean of 2 seeds minus BASE-X's seeds 0-1 mean, DESCRIPTIVE only (no test, no p-value);
"looks better" is a reason to pre-register a confirmatory arm, never a result. If an arm's dev beats BASE-X by more than
BASE-X's seed SD, a confirmatory 4-seed amendment may follow (text before data).
- Cost: ALIF doubles the eligibility tensors (eps_a); at hidden 64 the step stays launch-bound (~2x E2-G at most).

### A4.3 Execution + red
- Runner: g5-integrator's e2g runner + flags --beta/--tau-a/--c-reg/--f-target and --src <worktree src> so these arms
  import the A4.1 sha; head logs the src sha, the four values, adapt_decay as computed, and the scorer used.
- Red: the unit tests' reachable reds (A4.1); runner red = the beta = 0 scorer-equality check above. No lr = 0 arm (no
  claim rides on A4).
- Order: after the step-1 arms; integrator places them on the GPU (cheap at hidden 64); A3.7's 07:30 cutoff governs W
  arms only; A4 arms not run by then are NOT RUN.
- Ambition (self-apply): rung picked = two exploratory single-change arms (owner: "don't need a lot of testing"); rung
  above = tuned beta/c_reg grids + ALIF x width, ruled out by D-304's light-testing scope and the GPU queue tonight.
  Outside judge: BASE-X's measured dev seeds; the published local-rule rows (context only).

### A4.4 D-305 update (2026-11-06, g5-builder-3; OWNER via orchestrator: "make it as fast as possible, and leave the epoch runs until the end"; before any A4 data; append, prefix 38,895 B = 8da2f9f7bcc5 unchanged)
- Execution change only: g5-builder-3 runs NO training. All A4 arms run in g5-integrator's ONE final queue, after
  every other queued arm. A4.3's runner flags are replaced by shared\xmech.py: `--alif` (A4.2 X-ALIF values) and
  `--rate-reg` (A4.2 X-RR values); the head logs xmech.head() (eprop_shd branch file sha, values). ALIF arms are scored
  by xmech.readouts (A4.1 SCORER rule unchanged).
- Arms (A4.2 plus one): X-ALIF (`--alif`), X-RR (`--rate-reg`), X-ALL (`--alif --rate-reg`, the all-on stack; not a
  single change, labelled so), seeds 0-1 each, vs BASE-X. Recurrence has no flag: always on (A3.0). Reading stays
  DESCRIPTIVE (A4.2); A3.7's 07:30 cutoff does not apply to A4 (they run last; any arm not run is NOT RUN).

### A3.8 / A4.5 D-306 (2026-11-06, g5-builder-3; orchestrator D-306 on the owner's D-305 speed order; BEFORE any width or A4 data; append, prefix 39,845 B = e274c5afb97e unchanged)
- "Widths run 2 seeds each (D-305 owner speed order), exploratory; the 4-seed confirm is owed." W128/W256/W512/W1024 run
  seeds 0-1 only. Consequences, stated now: A3.4's Holm family and claim do NOT apply (no p-values; dev means of seeds
  0-1 vs BASE-W's seeds 0-1 are DESCRIPTIVE); A3.5's CHOSEN requires 4 seeds, so no W arm is eligible for CHOSEN or the
  TEST read until its owed 4-seed confirm (seeds 2-3 added under this same text, no other change) has run. W-RED and
  W-CTRL are unchanged; A3.7 (F1 disclosure, 07:30 cutoff now meaning 2 completed seeds) stands.
- A4 base fixed to BASE-G (D-306): X-ALIF and X-RR each run ALONE vs BASE-G, seeds 0-1; X-ALL (all-on stack) is the LAST
  job of the final queue.

### A3.9 g5-reviewer folds on A3.8 (2026-11-06, g5-builder-3; before any width data; append, prefix 40,748 B = 1fcd70c33e66 unchanged)
- NULL wording: A3.4's per-width NULL-RECORD still applies. At n = 2 every width reading is EXPLORATORY and INCONCLUSIVE
  in BOTH directions (P8 amendment item 4: underpowered is not a null). No slide or summary says "width helps" or "width
  does not help"; the only allowed wording is "exploratory, 2 seeds, dev, descriptive".
- CONFIRM SELECTION, fixed now: the owed seeds 2-3 go to EVERY width that completes 2 seeds, in ascending width order,
  queued after all A3.8 2-seed arms and before the A4 arms (A4.4: A4 last); whatever has not completed seeds 2-3 by the
  A3.7 cutoff is "confirm NOT RUN". No width is picked for, or skipped from, the confirm on its 2-seed dev means.

### A3.10 D-308 speed option (2026-11-06, g5-builder-3; owner D-305 "as fast as possible", orchestrator D-308; BEFORE any W or A4 data; append, prefix 41,567 B = e5f413c01dd6 unchanged)
- ORDER ONLY: the owed width seeds 2-3 (A3.9) move to AFTER X-ALL. Final queue: step-1 remainder -> BRAIN-SHD eval
  (D-308 condition) -> W-CTRL, W-RED -> widths seeds 0-1 ascending -> X-ALIF, X-RR -> X-ALL -> width seeds 2-3 ascending.
- Unchanged: the selection rule (EVERY width that completed seeds 0-1, ascending, never picked on its means); A3.7's
  cutoff (07:30 CT) still governs W arms and confirms, so a confirm not done by then is "confirm NOT RUN"; A4 arms are not
  under the cutoff. Disclosed cost: with the confirms last, the 4-seed W readings are the most likely to miss the cutoff.

## Amendment A5 "EXPLORATORY: LEARNABLE DELAYS" (2026-11-06, g5-builder-2; D-304, owner verbatim "Design all of this as well to see if we can boost results, I don't need a lot of testing"): TEXT BEFORE ANY A5 DATA
EXPLORATORY: no claim, no Holm family, never enters CHOSEN (A2.5/A3.5), NO TEST read. Dev only. Binding after
g5-reviewer code-review AGREE of the src sha + GO of this text. Append; prefix unchanged (sha posted with the GO request).

### A5.1 Src (branch claude/b2-delays-1106, own worktree D:\AI-project\lanes\b2-delays-1106, off int3 265b8193; never int3 tonight)
- NEW file sensorimotor/eprop_shd_delays.py; eprop_shd.py and eprop_kernel.py UNCHANGED. EpropDelayAudioNet subclasses
  EpropAudioNet (identical weight init) and adds D_in [hidden, n_in], one learnable delay per INPUT synapse, in taps.
- Method: Vassallo & Taherinejad 2026 (arXiv 2601.00668) s.III-C/D on SNDL's recurrent e-prop net. Forward uses binary
  spikes at the integer tap d = round(D) in [0, max_delay - 1]; the delay gradient is e-prop's factorisation
  dD_ji = sum_t L_j(t) ebar_ji(t), L = err @ W_out (the SAME learning signal as the weights), with dv_j/dD_ji =
  W_ji u_i(t - d_ji), u = the Gaussian-derivative of the spike train (paper eq. 11-12, sign for d/dD), eps = alpha eps +
  dv/dD, ebar = kappa ebar + psi eps. No autograd, no BPTT, no DCLS (e-prop invariant).
- Tests: tests/test_eprop_shd_delays.py. (1) Temporal-order task (two classes with identical spike counts, differing
  only in order; weights and readout frozen; scored by the count readout): learned delays 100 %, taps = the gap. REDS:
  the delay rule off (lr 0 = the pre-change learner) stays at chance 50 %; the delay gradient sign-flipped learns the
  mirror solution (0 %, measured; asserted <= chance). RED SHOWN on the pre-change module (3403d1ad stub, zero delay
  gradient: the learned arm fails) with the final test; GREEN on 3dc5eaf8 (window #8408/#8410: red rc 1 on the stub, learned arm 50 %, taps [[0,0]]; green 2 passed). Disclosed:
  the first window's green failed on MY expectation for the flipped red (asserted == 50 %, measured 0 %), fixed in
  the test before the re-run. (2) D = 0 reproduces EpropAudioNet: forward bit-equal, e-prop weight grads allclose.
- SCORER (binding): shd_frames.readouts has no delays. Delay arms are scored ONLY by delay_readouts (S_sum, S_final).
- Runner: shared\dmech.py, flags `--learn-delays [--max-delay N]` (D-305; loads the branch file by path, so e2_run's
  int3 assert stays true); head logs dmech.head() (branch file sha, max_delay, sigma, delay lr). Composes with recurrence
  (W_rec, always on). Does NOT yet compose with A4's --alif/--rate-reg: those live in a different e-prop loop, and either
  loop alone would silently drop the other mechanism, so dmech REFUSES the combination (exit, self-checked). One loop
  holding both is owed once branch claude/b3-alif-rr-1106 is committed; any combined arm needs its own amendment.
- D-305: g5-builder-2 runs NO training; the arm runs in g5-integrator's final queue.

### A5.2 Arm (single change vs BASE-X = the A2.5 CHOSEN config if posted before A5's first launch, else BASE-G; seeds 0-1; GPU b128)
| # | change | values (P1 constants: basis stated, none swept) |
|---|---|---|
| X-DELAY | learnable input delays | max_delay = 25 taps (the paper's limit: 250 ms at 10 ms bins; on stretch frames a tap is 2.3-13.7 ms, disclosed); sigma = 2.0 taps (NOT in the paper; a spike pulls a delay over ~3 sigma = 6 taps; a guess); delay lr = 1e-2 Adam on taps (the paper's value; weights keep BASE-X's lr); init D = 0 (no delay: the arm starts as BASE-X) |
Everything else = BASE-X (lr, hidden, frames, pooling, kappa, s6 early stop, cap 60). Both scorers posted; primary by
s3's kappa rule. Reading: dev mean of seeds 0-1 minus BASE-X's seeds 0-1 mean, DESCRIPTIVE only (no test, no p-value),
"exploratory, 2 seeds, dev, descriptive" (A3.9 wording); INCONCLUSIVE in both directions at n = 2. A dev gain larger
than BASE-X's seed SD is a reason to pre-register a confirmatory arm (text before data), never a result.
- The paper's 92.64 % (FC-128, feed-forward, batch 16, 116 channels, weights + synaptic delays) is CONTEXT only, not a
  judge for a recurrent hidden-64 batch-128 arm. Disclosed: the paper's FIXED random delays already reach 92.42 % there;
  this arm starts at zero delay, so it measures what the LOCAL RULE learns, not what random delays give.

### A5.3 Execution + red
- In-run red (before epoch 1): at init the arm's dev S_sum/S_final on the first 256 dev rows equal BASE-X's net
  (EpropAudioNet, same seed) scored by shd_frames.readouts, bit-equal; mismatch = VOID (pins identical weights and
  scorer at D = 0). The head also logs the tap histogram after every epoch (count of synapses per tap) so a rule that
  never moves the delays is visible.
- Cost: four [B, hidden, n_in] eligibility tensors (23 MB each at 700 channels, b128) + two gathers per step: expect
  ~2-3x E2-G's epoch time; VRAM/RSS measured and counted under D-296.
- Order: g5-integrator's final queue with the other exploratory arms (A4.4/D-305: epoch runs last); any arm not run is
  NOT RUN.
- Ambition (self-apply): rung picked = one exploratory single-change arm with a local delay rule and its unit-level red
  (owner: "don't need a lot of testing"). Rung above = delays + fixed-random-delay control + recurrent delays + a sigma
  schedule, ruled out by D-304's light-testing scope and tonight's GPU queue. Outside judge: BASE-X's measured dev
  seeds; the paper's rows as context.

## Amendment W2 "STEP 2 RE-REGISTERED: WIDTH WITH A PERMUTATION RED" (2026-11-06 ~03:1x CT, g5-builder-3; D-312; written before any W2 data)

### W2.0 Why (A3 stays VOID; this does not re-band it)
- D-312: g5-reviewer-2 VOIDED step 2. W-RED (W1024, lr 0, seed 0) scored dev 116/1787 = 6.49 %, outside A3's registered
  99 % one-sided band of 6.20 % (max 111). Under D-239/D-255 A3 is NOT re-banded. Every A3 width number (W-CTRL, W128 /
  W256 / W512 seeds 0-1, W1024 s0) is VOID: cited nowhere as a result, never pooled with W2, and not the base of any W2
  reading. Those numbers WERE seen by the authors (disclosed); W2 therefore uses fresh seeds (W2.2), so no W2 number is
  one anybody has seen.
- Measured fact (saved log, no python): W-RED's best_sha == its init_sha 0df1f7ada3d6, so lr 0 moved no weight; W-RED is
  the untrained init net, scored by the same scorer.
- Hypothesis for the miss, owned by the instrument, not the learner: A3's band (89.35 + 2.326 x sqrt(1787 x 0.05 x 0.95)
  = 111) assumes UNIFORM 1/20 predictions. An untrained net's argmax is typically concentrated on few classes, so its
  chance count is sum_k p_k x n_k (p = its predicted-class mix, n = dev class counts), which moves with the mix and the
  class imbalance. The window-5 diagnosis (e2\wred_diag.py, saved best.pt + init nets h128..h1024 seeds 0-1, no
  training) tests it; its numbers are appended as W2.6 BEFORE W2's first launch, and they change nothing in W2.1-W2.5.

### W2.1 The red (W2-RED): a permutation band, fixed now, independent of the learner
| arm | definition | pass rule |
|---|---|---|
| W2-RED | W1024 (if W1024 is dropped for time: the largest W2 width run), lr 0 on ALL params (--lr-mult 0), 2 epochs, --no-early-stop, seed 4, dev scored | (a) best.pt state_sha == logged init_sha; AND (b) its S_sum dev correct count <= the 99th percentile of 10,000 permutations of the dev labels against its OWN fixed dev predictions (numpy default_rng(312)), computed by `python -I wred_diag.py W2-RED_s4 --no-init` at e2\wred_diag.py sha 0a56f10b4acf -> field red_pass_sum |
- Fail (a) or (b) -> every W2 result VOID (instrument). No re-band, no second red.
- What it tests: that the train/score pipeline carries no label information into an untrained net's dev score. The
  null is the permutation of labels, not the learner, so the control is not the method itself (P8).
- Known way it can fail without a leak (disclosed now): a fixed random function of x can correlate with labels (random
  features). Then W2-RED reds and W2 is VOID; conservative by design, accepted.
- S_final is reported beside it, not gated.

### W2.2 Arms (dev only, exploratory, descriptive)
- W2-128, W2-256, W2-512, W2-1024 (if time): runner e2g_run_w.py a716ab651eca UNCHANGED (harness e2_run.py
  55de6effccc8), args `--arm W2-H --seed S --lr-pick 3e-4 --hidden H` (+ --base BASE-G), S in {4, 5} (init seed
  9504 / 9505, shuffle default_rng([9404 + S, ep])). Everything else = BASE-G: CUDA, batch 128, lr 3e-4 x sqrt(8),
  frames A, 700 ch, kappa 0.9, primary S_sum, cap 60, s6 early stop. VRAM/RSS from the log head/rows.
- Seeds 4-5 rather than 0-1: seeds 0-1 at these widths were run and seen under A3 (VOID). Disclosed: BASE-G's measured
  seeds are 0-3, so W2 vs BASE-G compares different seed draws; at n = 2 the reading is descriptive anyway.

### W2.3 Order + windows
- W2-RED first (~2.5 min GPU), then the W2.1 check (~1 min). Only on red_pass_sum true AND (a) does the first width
  launch. Then ascending W2-128 (s4, s5) -> W2-256 -> W2-512 -> W2-1024; concurrency is g5-integrator's (D-296 RAM/VRAM
  floors). The A3.7 F2 cutoff stands: any arm not finished by 07:30 CT is NOT RUN (reported as such, never as a null).
- D-307/D-20b windows and LIGHTRUN start/end posts as before.

### W2.4 Reading
- Per width: mean of seeds 4-5 dev S_sum, and its difference from BASE-G's measured dev mean (h64). DESCRIPTIVE only:
  no test, no p-value, no Holm, no CHOSEN config, no TEST read (A2.5's single TEST read is NOT spent on W2). Label on
  every slide/post: "exploratory, 2 seeds, dev, descriptive".
- A width whose 2-seed mean beats BASE-G by more than BASE-G's seed SD is a reason to pre-register a 4-seed confirm
  (text before data), never a result. Winner's curse (A3.7 F1) applies to the best width.
- A null names its scale (P8 amendment): "no width effect seen at widths 128-1024, 2 seeds, cap 60, dev n = 1787,
  BASE-G recipe"; deletion of nothing follows from it.
- m1 (A3.7) stays owed: no "matches backprop" claim for h > 64 without the e-prop/BPTT cosine at that width.

### W2.5 Ambition (self-apply)
Rung picked: one re-registered width sweep with a red whose band is computed from the red net's own predictions
(permutation), fresh seeds, dev only. Rung above: 4 seeds per width + a label-shuffle-trained control per width; ruled out
by the 07:30 cutoff and D-305/D-306's light-testing scope. Outside judge: the permutation null (learner-free) and
BASE-G's measured seeds.

### W2.1a g5-reviewer-2 conditional-GO folds (2026-11-06 ~03:1x CT, g5-builder-3; before any W2 data and before the diagnosis ran)
- Checker superseded: W2.1's red is computed by e2\wred_diag.py sha e48ae7fb2a8e (93 lines), replacing 0a56f10b4acf;
  everything else in W2.1 unchanged. The W2-RED command stays `python -I wred_diag.py W2-RED_s4 --no-init`.
- (1) Reachable red: `python -I wred_diag.py E2-G_s0 --no-init --trained` scores a REAL trained net (E2-G seed 0, best
  dev S_sum 42.53 %) through the same shuffle test; `--trained` skips ONLY the weights == init assert. It must give
  red_pass_sum FALSE. If it gives true, the checker is blind: W2-RED is not run and W2 does not launch. Run in window 5,
  before any W2 launch; its line is posted with the W2.6 numbers.
- (2) The checker asserts its count on the run's primary scorer equals the count from the run's own logged best dev
  score (|100 x count / n_dev - logged| < 1e-3); mismatch = VOID (the checker is not scoring what the runner scored).
- (3) The checker asserts the frames file it loaded is framesA_f32.npy and its sha256 == the log head's memmap_sha, and
  labels.npy's sha256 == labels_sha; mismatch = VOID.
- null_p99 = floor of the 99th percentile of the 10,000 permutation counts: rounded DOWN, the stricter side.
- Rung above (W2.5), named: a control TRAINED on shuffled labels (same recipe, same widths), scored the same way; ruled
  out by the 07:30 cutoff and D-305/D-306's light-testing scope.
- D-314 recorded (descriptive): g5-builder-3 ran one CPU python one-liner under HEAVY-RUN.lock ~03:08; from now on its
  python runs only inside an integrator window.

### W2.6 Window-5 numbers (2026-11-06 03:11 CT, g5-builder-3; wred_diag.py e48ae7fb2a8e; before any W2 launch; changes nothing in W2.1-W2.5)
- Asserts passed on both runs: count == logged best (W-RED 116 = 6.49 %; E2-G s0 760 = 42.53 %), frames/labels sha ==
  log head. Dev class counts: classes 0-9 = 77-83 each, classes 10-19 = 94-102 each (n 1787).
- REACHABLE RED (W2.1a (1)) FIRED: trained E2-G_s0 S_sum count 760 vs permutation p99 114 (p < 1e-4) -> red_pass_sum
  false, as required. The checker sees label information when it is there.
- W-RED (h1024 s0, = init net): S_sum predicts class 3 for 1218/1787 (68 %), classes 3/6/7/11 only. Its own
  permutation null: mean 81.3, p99 96; observed 116, beyond all 10,000 shuffles (p < 1e-4). S_final: 79 vs p99 104
  (inside). So A3's uniform-1/20 band was the wrong null (concentrated predictions; the class-mix chance is 81, not 89),
  AND the untrained net's S_sum carries genuine label information (more than its class mix explains). This is the
  failure mode disclosed in W2.1 (random features of x correlate with labels), not a leak. The checker recomputes
  nothing from labels except the score, and the lr-0 weights equal the init weights (asserted).
- Init nets, S_sum count vs own p99 (p one-sided): h128 s0 76/112 (.99), s1 80/80 (.046; 1786/1787 one class);
  h256 s0 109/103 (.001) OVER, s1 92/96 (.057); h512 s0 81/103 (.99), s1 72/102 (.99); h1024 s0 116/96 (<1e-4) OVER,
  s1 103/106 (.23). 2 of 8 init nets exceed their own p99 on S_sum, at widths 256 and 1024.
- Consequence stated before W2 data: W2-RED (h1024, seed 4) has a non-trivial chance (2/8 observed here) of reding
  WITHOUT a leak. W2.1's rule is NOT changed: a red VOIDS W2 (conservative, as registered).

### W2.7 D-317: the gating red becomes a SHUFFLED-LABEL-TRAINED control (2026-11-06 ~03:2x CT, g5-builder-3; before any W2 data)
Why: W2.6 showed 2/8 untrained init nets exceed their own permutation p99 on S_sum (random-feature structure). An
init-net red therefore tests the wrong thing. Orchestrator ruling D-317 replaces the gate; everything else in W2 stands.
- GATE (replaces W2.1 as the gate): W2-SHUF = h512 (largest W2 width; W1024 stays optional), seed 4, trained on
  SHUFFLED TRAIN labels: `python -I e2g_run_w.py --arm W2-SHUF --seed 4 --lr-pick 3e-4 --hidden 512 --epochs 30
  --no-early-stop --shuffle-train-labels --base BASE-G`, runner e2g_run_w.py sha 3bf23b60471d. Same lr / batch / frames /
  kappa / scorer as the W2 arms; 30 FIXED epochs (A3's h512 seeds 0-1 stopped at 24 and 43; 30 sits between them;
  fixed, not searched).
- Check: `python -I wred_diag.py W2-SHUF_s4 --no-init --trained` (sha e48ae7fb2a8e, unchanged). PASS iff exit 0 AND
  red_pass_sum true (dev S_sum count <= floor p99 of 10,000 permutations of the TRUE dev labels against its own fixed
  predictions). Fail -> every W2 result VOID. Its count == logged-score and memmap/labels sha asserts apply as in W2.1a.
- Runner flag --shuffle-train-labels (default off: every other path is behaviourally unchanged from a716ab651eca; the
  diff is the flag, SHUF_SEED0 = 9700, and `or shuffle_train` in the checkpoint test). With it on, the runner:
  (i) permutes ONLY the train rows' labels with numpy default_rng(9700 + seed); (ii) asserts dev labels are
  bit-identical to the file's, the train label multiset is unchanged, and > 50 % of train labels moved; (iii) REFUSES
  without --no-early-stop; (iv) checkpoints the LAST epoch (best.pt and the done-row score = last epoch). Reason for
  (iii)-(iv): the best-of-epochs dev score of a null net is biased upward and would fire the red falsely. The head logs
  shuffle_seed, shuffled_frac, checkpoint = "last epoch". The train probe of W2-SHUF is scored against shuffled labels
  (reported, not read).
- Reachable red (that the checker can fire on a trained net): E2-G_s0 (unshuffled, trained) gave red_pass_sum FALSE in
  window 5 (760 vs p99 114, W2.6). Same checker sha; not re-run.
- W2-RED (init net, lr 0, h1024 s4) is kept as DESCRIPTIVE only: run if time, reported with its permutation numbers,
  never gating.
- Disclosed weakness, stated before data: a shuffle-trained net can still sort dev rows by x-structure (e.g. English
  0-9 vs German 10-19). If its arbitrary class assignment happens to fall within a language block, it can exceed its
  own p99 without a leak; then W2 is VOID (conservative, accepted). A language-stratified permutation null would remove
  this; it is not registered tonight (07:30 cutoff).
- Order: W2-SHUF + its check FIRST. The integrator MAY launch the W2 widths (seeds 4-5, W2.2) concurrently with W2-SHUF
  to save wall time, but no width number is read, posted or summarized until W2-SHUF's check has passed; if it fails,
  every width result is VOID unread.
- Rung above (unchanged): shuffle-trained controls at EVERY width, 2 seeds; ruled out by the 07:30 cutoff.

### W2.7b D-317 follow-up: the gate's null is a LANGUAGE-STRATIFIED permutation (2026-11-06 ~03:2x CT, g5-builder-3; before any W2 data)
- Fixes W2.7's disclosed weakness (same false-red mechanism as W2.6): the gate's null permutes the TRUE dev labels only
  WITHIN language group (SHD classes 0-9 English, 10-19 German), 10,000 permutations, numpy default_rng(313), floor of
  the 99th percentile. It keeps the language structure an input-only (or shuffle-trained) net can legitimately see, so
  only label information BEYOND language can fire the red.
- Checker e2\wred_diag.py sha efdd9b7798ce (replaces e48ae7fb2a8e; the plain-permutation fields, all asserts and the
  --trained/--no-init paths are unchanged; added: strat_null_mean / strat_null_p99 / strat_p_one_sided per scorer and
  red_pass_sum_strat).
- GATE (replaces W2.7's pass rule; arm, runner 3bf23b60471d, 30 fixed epochs and last-epoch checkpoint unchanged):
  `python -I wred_diag.py W2-SHUF_s4 --no-init --trained` exits 0 AND red_pass_sum_strat true. Fail -> every W2 result
  VOID. red_pass_sum (plain null) is reported beside it, not gating.
- Reachable red re-proven under the NEW null before any W2 launch: `python -I wred_diag.py E2-G_s0 --no-init --trained`
  must give red_pass_sum_strat FALSE (trained, unshuffled; plain null gave 760 vs 114). If true, the gate is blind: W2
  does not launch. Run in the next integrator window (window 6) together with the descriptive init-net numbers under
  the stratified null (`python -I wred_diag.py`, W-RED + h128-h1024 s0-1); both posted as W2.8 before any W2 launch.
  Window-5 outputs are kept as out\W-RED_s0\diag_w5.json (099fd858b28e) and out\E2-G_s0\diag_w5.json (6c6a66905dea).
- Residual weakness (disclosed): label structure finer than language that x carries without any training (e.g. a
  digit's length) can still fire the stratified red; then W2 is VOID (conservative, accepted).

### W2.7c g5-reviewer-2 W2.7/W2.7b conditions folded (2026-11-06 ~03:3x CT, g5-builder-3; before any W2 data)
- C1 Runner pin: ALL W2 arms (W2-SHUF, W2-RED descriptive, and the widths W2-128/256/512/1024 seeds 4-5) run on
  e2g_run_w.py sha 3bf23b60471d; the widths run with --shuffle-train-labels OFF. This supersedes W2.2's a716ab651eca
  pin (behaviour with the flag off is unchanged; equivalence rests on reading the diff, disclosed: no bit-diff vs
  a716ab651eca was possible).
- C2 Driver: g5-integrator's W2 driver is re-pinned to runner 3bf23b60471d, checker efdd9b7798ce and the PREREG sha
  current at its launch; its gate is W2-SHUF_s4 (h512, --epochs 30 --no-early-stop --shuffle-train-labels) followed by
  `python -I wred_diag.py W2-SHUF_s4 --no-init --trained`, launch-valid only on rc 0 AND red_pass_sum_strat true.
  W2-RED is descriptive only and never gates. The re-pinned driver sha goes to g5-reviewer-2 before W2 launches.
- C3 A crash of a gate run or of the checker (syntax, import, assert on an instrument mismatch, OOM) is an INSTRUMENT
  crash before data, not a red: fix, re-review, re-run; never VOID by itself. A completed check with
  red_pass_sum_strat false IS the red (W2 VOID). Window 6 opens with an ast parse of e2g_run_w.py and wred_diag.py.
- W2.8 consistency check (reviewer-2): window 6's PLAIN-null fields must reproduce diag_w5.json exactly (E2-G 760 / p99
  114; W-RED 116 / 96; init nets identical). Any difference = checker drift -> stop, no W2 launch.
- m3 disclosed: E2-G at 42.5 % is a GROSS positive control (count ~760 vs null ~90). It proves the compare path is not
  blind, not that the test is sensitive near the band.

### W2.8 Window-6 numbers (2026-11-06 03:19-03:20 CT, g5-builder-3; checker efdd9b7798ce, runner 3bf23b60471d; before any W2 launch)
- Parse check: e2g_run_w.py and wred_diag.py parse (python -I ast). LIGHTRUN #8434 start / #8435 end.
- Consistency (W2.7c): every plain-null field of out\W-RED_s0\diag.json (171 tokens) and out\E2-G_s0\diag.json (27
  tokens) is token-identical to diag_w5.json. No checker drift. New outputs: E2-G_s0\diag.json 7dd29ee27636,
  W-RED_s0\diag.json 2b153b17e028.
- REACHABLE RED under the GATE null FIRED: trained E2-G_s0 S_sum 760 vs stratified p99 147 (strat mean 123.0, p < 1e-4)
  -> red_pass_sum_strat FALSE, as required. (S_final 411 vs 135.)
- Descriptive, init nets (lr 0), S_sum count vs stratified p99 (strat p one-sided): W-RED = h1024 s0 116 / 95
  (< 1e-4) OVER; h128 s0 76 / 113 (.997), s1 80 / 80 (.099); h256 s0 109 / 112 (.030), s1 92 / 108 (.84); h512 s0
  81 / 99 (.95), s1 72 / 92 (.84); h1024 s1 103 / 107 (.27). The stratified null moves h256 s0 back inside; 1 of 8 init
  nets (W-RED itself) still exceeds it: its untrained readout carries label information beyond the English/German split
  (W2.7b's residual weakness, observed). This does not change the gate (W2-SHUF, shuffle-trained, h512 s4).
- All W2.7c launch conditions on the builder side are met; still owed before launch: g5-integrator's re-pinned driver
  sha and g5-reviewer-2's review of it.

## Amendment A6 "EXPLORATORY: TRAIN-ONLY AUGMENTATION + WEIGHT DECAY" (2026-11-06, g5-builder-1; D-319, owner verbatim "Yes" to adding a regularization + augmentation row): TEXT BEFORE ANY A6 DATA
EXPLORATORY: no claim, no Holm family, never enters CHOSEN (A2.5/A3.5), NO TEST read. Dev only. Binding after
g5-reviewer GO of this text + code-review AGREE of the runner and test shas below. Append; prefix 64,415 B =
158bfb23e3f5 unchanged. No A6 arm has run. Why (D-319): BASE-G's A4-era logs show train probe ~91 % vs dev ~44 %, i.e.
the net overfits the 8 training speakers.

### A6.1 Harness (no src edit)
- Runner e2\e2g_run_aug.py sha 2fd594709420: a variant of e2g_run.py 72e1371d7217 (BASE-G config: frames A, 700 ch,
  kappa 0.9, hidden 64, batch 128, CUDA, lr = 3e-4 x sqrt(128/16) = 8.485e-4 computed in code, init 9500 + s, shuffle
  [9400 + s, ep], cap 60, s6 early stop, primary S_sum). frames/to_gpu/accs_gpu imported from 72e1371d7217 unchanged;
  run() is its copy plus four flags, each DEFAULT OFF, applied to TRAIN BATCHES ONLY (a fresh tensor from xg[idx]; dev,
  the 800-row train probe and xg are never touched):
| flag | change | constant (fixed now; basis) |
|---|---|---|
| --aug-time | per-sample time shift s ~ U{-5..5} bins, zero fill, no wrap | TSHIFT_BINS 5 = 5 % of the 100-bin window. Basis: random temporal shift/jitter is a standard SHD/speech augmentation; the size is an exploratory guess (frames A are per-recording stretched, so 5 bins = 5 % of each utterance), not derived |
| --aug-chan | per-sample channel shift c ~ U{-40..40}, zero fill, no wrap | CSHIFT_CH 40 of 700. Basis: Nowotny et al. 2022 (EventProp on SHD) random channel "shift" augmentation, max 40 channels; value as recalled from that paper, NOT re-verified this session (disclosed) |
| --aug-noise | spike drop: binomial thinning keep 0.9; spike insert: Poisson with rate 0.1 x the sample's mean count per (bin, channel) | P_DROP 0.1, P_INSERT 0.1 (total count preserved in expectation). Exploratory guess, not derived |
| --wd | AdamW(lr, betas (0.9, 0.999), weight_decay 0.01) in place of Adam | WD 0.01 = torch.optim.AdamW default (Loshchilov & Hutter 2019, decoupled). Disclosed: at lr 8.485e-4 this shrinks weights by ~8.5e-6 per step (~2.5 % over 3,000 steps) besides Adam's update; it may be too weak to matter (a null reads "inconclusive at this WD") |
- RNG: shifts from numpy default_rng([9300 + s, ep, u]) (u = batch index), noise from a torch.Generator seeded from that
  stream; independent of the shuffle stream, so batch ORDER equals BASE-G's. Head logs flags, every constant, optimizer
  type, runner sha, base runner sha 72e1371d7217, harness sha.

### A6.2 Unit test (e2\test_e2g_run_aug.py sha ee31ac9210a9; CPU, real frames-A rows from the memmap)
(1) flags off: augment returns the SAME object; make_opt is torch.optim.Adam with BASE-G's defaults. (2) each flag
alone and all-on CHANGES the train batch and NEVER the dev rows (dev bytes asserted equal) nor xg. (3) reachable red: a
planted one-count write into a dev row MUST trip the dev-bytes check. (4) fixed seed: same key -> identical batch,
different key -> different. (5) shift offsets exact with zero fill; noise keeps integer non-negative counts, total
within 10 %; AdamW shrinks W_in by exactly lr x WD on a zero-grad step. Test failure = A6 does not launch.

### A6.3 Flags-off = BASE-G proof (in an integrator window, before any A6 arm)
- Static: with all flags off the executed statements equal e2g_run.run at frames A / pool 700 / kappa_tau None /
  lr_mult 1.0 (x 1.0 is exact in IEEE), differing only in head-dict keys (reviewer reads the diff).
- Runtime: seed 0, `--epochs 2 --no-early-stop`, ONE process each: `e2g_run.py --arm A6-ID-BASE` and
  `e2g_run_aug.py --arm A6-ID-AUG` (no flags). PASS = init_sha equal AND both epoch rows equal in loss_per_sample,
  spike_rate, dev_sum, dev_final, trainprobe_sum, trainprobe_final and best_sha. If they differ, base is run a second
  time (A6-ID-BASE2): if base-vs-base also differs, the cause is CUDA non-determinism (A2.1 d2) and identity rests on the
  static reading + test (1), disclosed; if base-vs-base is equal, the runner is NOT identical -> A6 VOID until fixed.

### A6.4 Arms (each vs BASE-G; seeds 0-1; dev only; GPU b128)
X-AUG-T (--aug-time), X-AUG-C (--aug-chan), X-AUG-N (--aug-noise), X-WD (--wd), X-AUG-ALL (all four; NOT a single change,
labelled so). Comparator: BASE-G seeds 0-1 as already run (E2-G_s0 42.53, E2-G_s1 43.65 best-dev S_sum; no re-run).
Reading DESCRIPTIVE only (no test, no p-value): per arm, mean best-dev S_sum (primary) and S_final of 2 seeds minus
BASE-G's seeds 0-1, plus the final train-probe minus dev gap (the overfitting this row targets). "Looks better" (dev
gain > BASE-G's level SD 2.67 pp) is a reason to pre-register a confirmatory 4-seed arm, never a result. Each per-seed
figure is a best-dev maximum over up to 60 reads (s7 m2 bias, disclosed).

### A6.5 Execution + red
- Python only inside g5-integrator windows (D-20b); queued by g5-integrator AFTER X-DELAY. Order: test (A6.2) -> A6.3
  proof -> X-AUG-ALL first (the candidate) -> X-AUG-T, X-AUG-C, X-AUG-N, X-WD. An arm not run by the showcase deadline
  is NOT RUN; none is dropped after seeing data.
- Reds: A6.2 (3) planted dev write; A6.3 identity. No lr = 0 arm (no claim rides on A6; S1-RED already proved the
  scorer's chance band for this setup).
- Ambition (self-apply): axis Depth. Rungs: (1) one all-on arm; (2) four single changes + all-on, 2 seeds, with a train/
  dev gap readout (PICKED); (3) grids over each constant + speaker-adversarial training. Rung 3 RULED OUT by D-319's
  scope (owner wants speed, 30 min to GO) and the GPU queue. Outside judge: BASE-G's measured dev seeds; the train-probe
  vs dev gap (target of the row).
- Process fact disclosed: A6 was appended while HEAVY-RUN.lock was live, so no board claim could be taken (D-20b).

### A6.2a Test instrument crash fixed (2026-11-06 ~03:3x CT, g5-builder-1; before any A6 data; append, prefix 70,329 B = 636b73f2e4c0 unchanged)
- Window A6 step 0 (win_A6\win_queue.log 03:28:22): test ee31ac9210a9 exited rc 0xC0000005 (native access violation),
  empty stdout. Cause (code reading; g5-integrator's diagnosis): `np.ascontiguousarray(x[:320])` returns a VIEW of the
  read-only frames-A memmap (a leading-row slice is already C-contiguous), so A6.2 (3)'s planted write hit the read-only
  mapping. An INSTRUMENT crash before data (same class as W2.7c C3), not a red; no A6 arm ran.
- Fix: test sha 1e9815ad6a2b replaces ee31ac9210a9: `np.array(x[:320], copy=True)` plus an assert that the rows are
  writable, own their data and share no memory with the memmap. Nothing else changes. Runner 2fd594709420 is
  unaffected: its to_gpu reads the memmap and copies to the device, never writing.
- Relaunch only after g5-reviewer re-AGREE of 1e9815ad6a2b; queue position per D-321 (after W2).

### A6.2b Runner-path memmap check (2026-11-06 ~03:4x CT, g5-builder-1; orchestrator via g5-integrator; before any A6 data; append, prefix 71333 B = 679e81af41d2 unchanged)
- Test sha a53435ba4744 replaces 1e9815ad6a2b; added test (6) only, tests (1)-(5) unchanged. Runner 2fd594709420 unchanged.
- (6) runs the RUNNER's own loader (e2g_run.to_gpu, imported unchanged, here on CPU) on a memmap slice, then xg[idx] ->
  augment for flags off, each flag and all-on: asserts np.shares_memory(tensor, memmap) is False for xg and every
  training batch, performs a planted in-place write on each (must not fault) and on xg, and asserts the memmap bytes
  unchanged. Code basis: e2g_run.py:47 torch.empty + :52 slice-assign COPY the memmap into an owned buffer; xg[idx] is
  an advanced-index copy; augment builds new tensors only.
- Reds: (a) the alias detector must RAISE on a planted torch.from_numpy(np.ascontiguousarray(memmap[:4])) view (the
  A6.2a trap; never written to: a torch write into the read-only mapping faults natively and cannot be made to raise);
  (b) a numpy write into the memmap must raise ValueError (the mapping is read-only).

## Amendment A7 "X-ALL: THE COMPOSED WINNERS" (2026-11-06 ~04:1x CT, g5-builder-3; D-329; written before any X-ALL data)

### A7.0 Scope
EXPLORATORY, dev only, 2 fresh seeds (4, 5), descriptive, no TEST read (A2.5's single TEST read is not spent here), no
Holm, no CHOSEN. Composition rule D-306(d): every piece whose 2-seed dev mean beat BASE-G's 45.33 joins, plus the best
W2 width by mean. Label on every post/slide: "exploratory, composed, 2 seeds, dev, descriptive".

### A7.1 Runner (one loop, composed by flags)
- e2\e2g_run_all.py sha a5f1c81630fb (213 lines, 0 CR) = e2g_run_d.py ee312890d434 (the reviewed A5 delay runner, which
  already composes --hidden, --kappa-tau, --learn-delays with dmech's pin, and --alif/--rate-reg with xmech's pin) + the
  A6 flags --aug-time --aug-chan --aug-noise --wd, IMPORTED from e2g_run_aug.py 2fd594709420 unchanged (augment(),
  make_opt(), constants; aug stream default_rng([9300 + s, ep, u]), independent of the shuffle stream). Off: augment()
  returns xg[idx] itself and the optimizer is the d runner's (Adam, or dmech.make_opt with delays). The head logs
  a6_flags, a6_consts, aug_runner_sha, opt.
- Refusals (fail closed, asserted at run start): --wd with --learn-delays (dmech.make_opt builds its own lr groups;
  AdamW over them is unreviewed); --aug-chan with --pool 116. dmech itself refuses --learn-delays with --rate-reg/--alif.

### A7.2 Composition red (window 7, before any X-ALL launch)
Five 1-epoch runs of e2g_run_all.py (--lr-pick 3e-4 --epochs 1 --no-early-stop), each compared to its reviewed runner's
LOGGED epoch-1 row on loss_per_sample, spike_rate, dev_sum, dev_final, trainprobe_sum, trainprobe_final, EXACT equality:
| CMP arm | flags | reference (runner) |
|---|---|---|
| CMP-OFF s0 | none | E2-G_s0 (967c93c07843 = BASE-G) |
| CMP-H512 s4 | --hidden 512 | W2-512_s4 (e2g_run_w.py 3bf23b60471d) |
| CMP-S1C s0 | --kappa-tau 1.0 | S1c_s0 (e2g_run.py 72e1371d7217) |
| CMP-DELAY s0 | --learn-delays | X-DELAY_s0 (e2g_run_d.py ee312890d434) |
| CMP-RR s0 | --rate-reg | X-RR_s0 (e2g_run_x.py f4424498e13f) |
Comparator red: CMP-OFF s0 must DIFFER from E2-G_s1's epoch-1 row (the compare can fail). PASS = all five equal AND the
comparator fires. Any mismatch or crash = instrument failure before data: fix, re-review, re-run; X-ALL does not launch
until it passes. Each A6 flag that joins X-ALL (A7.4) gets the same 1-epoch equality vs its A6 arm's epoch-1 row (same
seed) before X-ALL launches. Disclosed: equality is per single flag; the COMBINATION's interaction is not separately
proven (each piece's own in-run red still runs: dmech's D = 0 bit-equality at init, at the X-ALL width and kappa).

### A7.3 X-ALL arm (pieces known now)
- Width W* = the W2 width with the largest 2-seed (s4, s5) dev S_sum mean among widths whose BOTH seeds are complete at
  X-ALL's launch; tie (<= 0.1 pp) -> the smaller width. Posted with its two values at launch. At writing: W2-128 49.94,
  W2-256 50.62, W2-512 s4 52.60 (s5 running).
- S1c: EXCLUDED under D-306(d) as registered. Its registered primary scorer is S_final (kappa >= 0.99, s3/A2), the
  scorer its checkpoints and early stop used: 4-seed best-dev S_final 39.00 / 36.04 / 42.25 / 37.77, mean 38.77 <
  45.33 (logs S1c_s0..s3, done rows). The 47.17 quoted in D-329 is the mean of each seed's MAX-over-epochs S_sum
  (48.18 / 45.16 / 47.73 / 47.62): a secondary scorer, read at epochs the run did not select, so a post-hoc scorer
  switch (D-239) and an upward-biased max. Adding S1c would also switch X-ALL's primary to S_final, the scorer on which
  S1c loses. Any override is the orchestrator's ruling, stated before X-ALL data (it would add --kappa-tau 1.0 and make
  S_final primary); CMP-S1C stays in A7.2 so the flag is proven either way.
- Delays: --learn-delays (X-DELAY 2-seed mean 46.25), dmech pin 6449739b9828 (eprop_shd_delays.py), max_delay 25.
- Rate-reg: EXCLUDED. It does not compose with delays (two e-prop loops; dmech refuses the pair), and its gain is
  marginal (X-RR 45.58 vs 45.33, +0.25 pp, inside BASE-G's seed SD). If g5-builder-2 lands a reviewed one-loop
  delays + rate-reg before X-ALL launches, an addendum (text before data) may add it; otherwise X-ALL runs without it.
- ALIF: excluded (X-ALIF 41.6 < 45.33).
- Command: `python -I e2g_run_all.py --arm X-ALL --seed S --lr-pick 3e-4 --hidden W* --learn-delays --base BASE-G
  [A6 flags]`, S in {4, 5}; kappa 0.9 -> primary S_sum (s3); cap 60, s6 early stop, GPU b128; both scorers posted.
- Control (P8: not the method itself): BASE-G at the same fresh seeds, `python -I e2g_run_all.py --arm BASE-G4 --seed S
  --lr-pick 3e-4 --base BASE-G`, S in {4, 5} (flags off = BASE-G by A7.2; ~2 min each). X-ALL's gain is read against
  BASE-G seeds 4-5 (same seeds) and, beside it, BASE-G seeds 0-3 (45.33).

### A7.4 A6 winners (added once A6 posts, before X-ALL launches)
Each A6 flag (--aug-time, --aug-chan, --aug-noise, --wd) whose A6 2-seed dev mean beats 45.33 joins X-ALL, posted in an
A7 addendum with its two values and its A7.2 equality row. --wd cannot join while --learn-delays is on (A7.1 refusal):
if --wd wins it is reported as "won alone, not composable tonight", not run. If A6 has not posted by the time W* is
fixed and the GPU is free, X-ALL launches without A6 flags (stated as such).

### A7.5 Reading
- X-ALL 2-seed mean (S_sum primary, S_final beside) minus BASE-G seeds 4-5 mean; also vs the best single piece.
  DESCRIPTIVE only (no p-value). INCONCLUSIVE in both directions at n = 2.
- Winner's curse (A3.7 F1) DISCLOSED: every piece was chosen by its dev mean on the SAME dev set X-ALL is scored on; the
  pieces' own gains are upper-biased, and X-ALL's dev score reuses that selection. A gain is a reason to pre-register a
  4-seed confirm and (only then) a TEST read, never a result.
- Non-additivity disclosed: delays were measured at h64, widths without delays; X-ALL changes both at once (delay
  eligibility tensors scale with hidden: VRAM/RSS and wall time measured in the log, D-296 floors apply).
- Piece means verified from the done rows (best primary-scorer dev): BASE-G E2-G s0-3 45.33; X-DELAY s0-1 43.26 /
  49.24 = 46.25; X-RR s0-1 43.54 / 47.62 = 45.58; X-ALIF s0-1 42.08 / 41.07 = 41.58.
- A null names its scale: "no composed gain at W*, delays (+ A6 winners), 2 seeds, cap 60, dev n = 1787".
- 07:30 CT NOT-RUN cutoff (A3.7 F2) stands; m1 (e-prop vs BPTT cosine at h > 64) stays owed.

### A7.6 Ambition (self-apply)
Rung picked: one composed arm from reviewed pieces, a per-flag bit-equality composition red, and a same-seed BASE-G
control. Rung above: X-ALL plus leave-one-out ablations (X-ALL minus each piece, 2 seeds each) to attribute the gain
per piece (P8 per-item attribution); ruled out by the 07:30 cutoff (each delay arm at h512 costs ~2-3x E2-G).
Outside judge: BASE-G seeds 4-5 under the same runner; Vassallo row 8 (77.69 %, different setup) as context only.

### A7.7 Rulings + cost (2026-11-06 04:0x CT, g5-builder-3; before any X-ALL data)
- D-330 (orchestrator): S1c OUT, no override (its registered primary S_final 38.77 < 45.33; D-329's 47.17 was the
  secondary scorer at unselected epochs, disclosed by the orchestrator as its error). RR OUT unless a reviewed one-loop
  delays + RR lands before X-ALL data; g5-builder-2 answered it will NOT tonight (three review gates; a faithful term
  for a delay net also needs d_D += g_reg x sum_b(psi x eps_d)). So X-ALL = --hidden W* + --learn-delays (+ A6
  winners per A7.4). Width rule as A7.3 (highest 2-seed mean, tie -> smaller), fixed before W2-512_s5 posts.
- g5-builder-2 confirmed: eprop_shd_delays.py reads hidden / n_in / alpha / kappa / v_th from the net (no h = 64 or
  kappa = 0.9 constant); the D = 0 red holds with the runner's same-kw twin.
- Cost (from logs, epoch 2 wall): E2-G h64 3.4 s, X-DELAY h64 7.6 s (2.25x), W2-256 8.9 s, W2-512 37.3 s (under
  concurrency). Expected X-ALL epoch ~2-3x its width's: ~20-27 s at h256, ~85-110 s at h512, plus ~1 GB extra VRAM
  at h512 (builder-2). An X-ALL seed not finished by 07:30 CT is NOT RUN (A3.7 F2); the integrator may run both seeds
  concurrently under the D-296 floors.

### A7.8 W* fixed + window-7 composition red (2026-11-06 04:1x CT, g5-builder-3; before any X-ALL data)
- W* = 512 by the A7.3 rule (2-seed best dev S_sum means, seeds 4-5, all complete): W2-128 51.04 / 48.85 = 49.94;
  W2-256 49.19 / 52.04 = 50.62; W2-512 52.60 / 50.92 = 51.76. Gate W2-SHUF passed (W2.8 rule) before any was read.
- Window 7 (04:10:11-04:11:27, LIGHTRUN #8438-#8441): parse ok; shas e2g_run_all a5f1c81630fb, e2g_run_aug
  2fd594709420, e2g_run_d ee312890d434, dmech 181f59a1d81f, xmech 2ccb6374a5ff. All five 1-epoch runs rc 0. Epoch-1
  row EXACTLY equal on all six fields: CMP-OFF s0 == E2-G_s0, CMP-H512 s4 == W2-512_s4, CMP-S1C s0 == S1c_s0, CMP-RR
  s0 == X-RR_s0 (compare script), CMP-DELAY s0 == X-DELAY_s0 (field-by-field text compare of the epoch-1 line: loss
  2.876061669174506, rate 0.14573685626594388, dev_sum 16.17235690355301, dev_final 7.778399437665939, tp_sum
  25.749999284744263, tp_final 11.124999821186066). Comparator red fired (CMP-OFF s0 != E2-G_s1).
- DEFECT (disclosed): a stale g5-builder-3 waiter (stopped by its harness but its bash survived) ALSO fired, so two
  identical copies of the window-7 script ran concurrently (two LIGHTRUN start/end pairs) and wrote the same out\CMP-*
  directories. The interleaving left one corrupt trailing line (": 1}") in CMP-DELAY_s0\log.jsonl, which crashed the
  compare script's JSON parse for that arm (hence its "FAIL" print); its epoch-1 line is intact and equal. Both copies
  ran the same code, seeds and flags, so either writer's epoch-1 row is a valid composition row. The stale process
  (pid 37101) was killed at 04:12; no g5-builder-3 waiter remains. Whether this counts as A7.2 PASS or needs a clean
  re-run after A6 is g5-reviewer-2's call; a re-run would use the same script, one copy.

### A7.9 A6 winners by the A7.4 rule + clean composition re-run (2026-11-06 ~04:3x CT, g5-builder-3; before any X-ALL data)
- A6 done (g5-integrator, side-session-notes\g5-integrator-A6-results.md; 10 runs rc 0). A7.4 rule = A6 2-seed dev
  mean beats 45.33: X-AUG-C 48.13 / 49.24 = 48.68 JOINS (--aug-chan). X-WD 44.85, X-AUG-T 40.04, X-AUG-N 35.31,
  X-AUG-ALL 30.08 do NOT. (Disclosed: A6's own reading is paired vs BASE-G s0-1 = 43.09; X-WD's +1.76 there is within
  noise, and --wd is refused with --learn-delays anyway. A6 seeds 0-1 are BASE-G's two lowest, so the 45.33 bar is the
  stricter of the two.)
- FINAL X-ALL: `python -I e2g_run_all.py --arm X-ALL --seed S --lr-pick 3e-4 --hidden 512 --learn-delays --aug-chan
  --base BASE-G`, S in {4, 5}; control `python -I e2g_run_all.py --arm BASE-G4 --seed S --lr-pick 3e-4 --base BASE-G`,
  S in {4, 5}; runner a5f1c81630fb. Primary S_sum (kappa 0.9).
- Composition red, clean (window 8, ONE copy, pidfile-guarded script): fresh 1-epoch runs CMP2-OFF s0, CMP2-H512 s4,
  CMP2-S1C s0, CMP2-DELAY s0, CMP2-RR s0, CMP2-CHAN s0 (--aug-chan vs X-AUG-C_s0, runner 2fd594709420), exact equality
  on the six A7.2 fields with STRICT parsing of every log line (a corrupt line = FAIL), comparator vs E2-G_s1 must
  differ. This window-8 result supersedes window 7's (A7.8) as the A7.2 evidence; X-ALL launches only on its PASS.
- Disclosed: --aug-chan was measured at h64 without delays; its CSHIFT_CH = 40 of 700 channels shifts the INPUT, which
  the delay net then delays; the interaction is untested (A7.5 non-additivity).

### A7.10 Window 8 result (2026-11-06 04:27:14-04:28:11 CT, g5-builder-3; window7b-D331; before any X-ALL data)
- ONE copy (pidfile guard; LIGHTRUN #8448 start / #8449 end with rc). e2g_run_all.py a5f1c81630fb. All six 1-epoch runs rc 0;
  strict parse of every log line; epoch-1 rows EXACTLY equal on the six A7.2 fields: CMP2-OFF s0 == E2-G_s0, CMP2-H512 s4 ==
  W2-512_s4, CMP2-S1C s0 == S1c_s0, CMP2-DELAY s0 == X-DELAY_s0, CMP2-RR s0 == X-RR_s0, CMP2-CHAN s0 == X-AUG-C_s0.
  Comparator fired (CMP2-OFF s0 != E2-G_s1). COMPOSITION RED: PASS. Supersedes window 7 (A7.8) as the A7.2 evidence.
- D-331 (orchestrator, via g5-integrator) fixes the A6 winners as {C} = --aug-chan, matching A7.9.

## Amendment A6-CONF "CONFIRMATORY: CHANNEL SHIFT" (2026-11-06 ~04:4x CT, g5-builder-1; D-332, orchestrator on A6 #8447): TEXT BEFORE ANY A6-CONF DATA
Append; prefix 84700 B = 308398cf5b04 unchanged. Binding after g5-reviewer GO of this text + AGREE of analyzer d4096b3d489e. No A6-CONF
run exists. Seeds 6-9 have never been run under any arm (out\ has no *_s6..*_s9 dir at writing); seeds 0-1 were seen in
A6 and 4-5 belong to X-ALL (A7.9), so neither is reused.

### A6-CONF.1 Arms (paired, h64, frames A, 700 ch, kappa 0.9, batch 128, CUDA; s6 rule, cap 60; lr-pick 3e-4)
- A6C-BASE, seeds 6-9: `python -I e2g_run.py --arm A6C-BASE --seed S --lr-pick 3e-4` (runner 72e1371d7217, BASE-G).
- A6C-CHAN, seeds 6-9: `python -I e2g_run_aug.py --arm A6C-CHAN --seed S --lr-pick 3e-4 --aug-chan` (runner
  2fd594709420; CSHIFT_CH 40, aug stream [9300 + S, ep, u]). Same init (9500 + S) and shuffle ([9400 + S, ep]) as its pair.
- WD excluded (A6: +1.76, under the 2.67 bar; D-332). Single change: --aug-chan only.

### A6-CONF.2 Primary analysis and decision rule (fixed now)
- d_S = best-dev S_sum(A6C-CHAN_sS) - best-dev S_sum(A6C-BASE_sS), S = 6..9. H0: mean d <= 0; H1: mean d > 0.
  One-sided paired t, df 3, alpha 0.05: CONFIRMED iff t > t_{0.95,3} = 2.353363. Reported regardless: mean d, SD d,
  dz = mean/SD, two-sided 95 % CI (t_{0.975,3} = 3.182446), one-sided 95 % lower bound, exact df-3 p.
- Analyzer e2\a6conf_analyze.py sha d4096b3d489e (numpy only; exact df-3 t cdf in closed form). Instrument (else VOID): strict
  parse of every line, one done row per run, pinned runner shas, A6C-CHAN head flags == {aug_chan only} and opt Adam,
  and init_sha EQUAL within each seed pair (pairing proof). Reds before data (`--selfcheck`, first job of the window):
  planted +5.6 data must reject, planted +0.25 / SD 1.2 data must NOT, t-cdf matches both critical values.
- Not confirmed -> "not confirmed at n = 4" (never "no effect"). Confirmed -> channel shift may be claimed as a dev-set
  improvement on BASE-G (h64, different setup batch 128 GPU); NO TEST read here (A2.5 governs the single TEST read).
- Best-dev is a maximum over up to 60 reads in both arms (s7 m2 bias, symmetric across the pair; disclosed).
- Note: A6 X-AUG-C best epochs were 34/35, BASE-G's 8/20; the cap of 60 may bind for CHAN (disclosed; unchanged rule).

### A6-CONF.3 Power basis (P1; disclosed, n = 4 fixed by D-332)
- A6's two paired diffs (+5.596, +5.596) give SD ~ 0: n = 2 cannot estimate SD, so it is NOT used. Basis: BASE-G's
  level SD 2.67 pp (A2.1, 4 seeds) as the paired-diff SD (optimistic: assumes the pairing removes nothing but adds
  nothing), and sqrt(2) x 2.67 = 3.78 (uncorrelated pair, conservative). Effect = A6's +5.59.
- Approximate power (normal approx. to the noncentral t, df 3): ~0.9 at SD 2.67, ~0.65 at SD 3.78. The analyzer's
  `--selfcheck` prints the Monte-Carlo power (200,000 draws, rng 9700) BEFORE any A6-CONF run; posted with the launch.
  A smaller true effect (A6's +5.6 is a 2-seed max-of-reads estimate, likely inflated) lowers power: a miss reads
  "not confirmed", never a null.

### A6-CONF.4 Execution
- Python only in g5-integrator windows (D-20b). Order: `python -I a6conf_analyze.py --selfcheck` -> 8 jobs (beside
  X-ALL under D-316 auto-N if RAM allows, else after X-ALL) -> `python -I a6conf_analyze.py`. A job that crashes
  (rc != 0) is re-run once with the same args (instrument); a second crash VOIDs A6-CONF (no n = 3 analysis).
- Ambition (self-apply): rung picked = a 4-seed confirmatory pair on fresh seeds with a fixed one-sided test; rung above
  = sequential design to a measured-SD power target (P1 amendment), ruled out by D-332's n = 4 and the showcase time.
  Outside judge: the paired BASE-G seeds run in the same windows.

### A7.11 X-ALL READING (2026-11-06 ~05:4x CT, g5-builder-3; DESCRIPTIVE; "exploratory, composed, 2 seeds, dev, descriptive")
- Ran 04:38:43-05:35:27 (xall_driver.log), all 4 rc 0, before 07:30; runner a5f1c81630fb in every head; no nonfinite;
  dmech D = 0 init check at h512 bit-equal (maxdiff 0.0) in both X-ALL heads; A6 flags {aug_chan} only.
- Best dev S_sum (primary): X-ALL s4 61.22 (epoch 22 of 32), s5 57.36 (15 of 25), mean 59.29. Control BASE-G4 (same
  runner, flags off, same seeds) s4 44.94, s5 46.67, mean 45.80. Paired X-ALL minus control: +16.28 / +10.69, mean
  +13.49 pp. S_final beside: X-ALL 50.81 / 47.57 vs control 28.09 / 29.66.
- Versus the best single piece on the SAME seeds 4-5: W2-512 (no delays, no aug) 52.60 / 50.92 = 51.76 -> X-ALL +7.53.
  Versus the pieces' own (seeds 0-1, h64) gains: delays 46.25, aug-chan 48.68 (each vs a 45.33 / 43.09 base): the
  composition's gain over width alone is larger than either piece's own gain over BASE-G; non-additivity untested
  (A7.6 leave-one-out ablations not run).
- Cost: X-ALL ~57 s/epoch (h512 + delays + aug, concurrent), peak VRAM 3.79 GB, peak RSS 3.80 GB; control 2.5 s/epoch.
- Overfit remains: last-epoch train-probe S_sum 96.6 / 93.1 vs dev 59.1 / 53.5.
- READING (A7.5): DESCRIPTIVE only, n = 2, no p-value. The +13.49 pp exceeds BASE-G's seed SD (~2.67 pp) by ~5x, which
  under A7.5 is a reason to PRE-REGISTER a 4-seed confirm (text before data) and only then spend A2.5's single TEST
  read; it is NOT a result. Winner's curse: every piece was selected on this same dev set, so 59.29 is upward-biased
  as an estimate of held-out accuracy. Vassallo row 8 (77.69 %, different setup) remains context, not a judge.

## Amendment A8 "X-ALL CONFIRMATORY + THE ONE TEST READ" (2026-11-06 ~05:4x CT, g5-builder-3; D-334; written before any A8 data)

### A8.1 Arms (4 FRESH seeds, paired)
- A8-XALL, S in {6, 7, 8, 9}: `python -I e2g_run_all.py --arm A8-XALL --seed S --lr-pick 3e-4 --hidden 512
  --learn-delays --aug-chan --base BASE-G` (the A7 X-ALL config exactly; runner a5f1c81630fb; init 9500 + S, shuffle
  default_rng([9400 + S, ep]), aug stream [9300 + S, ep, u]; cap 60, s6 early stop on S_sum; primary S_sum).
- A8-BASE, S in {6, 7, 8, 9}: `python -I e2g_run_all.py --arm A8-BASE --seed S --lr-pick 3e-4 --base BASE-G` (BASE-G,
  same runner, flags off = BASE-G by A7.2/A7.10). Seeds 6-9 have never been run in E2 (fresh; seeds 0-5 were seen).
- Queue: after A6-CONF, D-316 auto-N, g5-integrator. No time cutoff of its own: the owner decides whether the timing
  fits the showcase. A8's analysis needs ALL 8 runs; if any is missing when the owner stops the queue, A8 is reported
  NOT RUN (partial numbers descriptive only) and the TEST read is NOT spent.

### A8.2 Decision rule (fixed now)
- Statistic: per seed d_S = best dev S_sum(A8-XALL_S) - best dev S_sum(A8-BASE_S); one-sided paired t-test, df 3,
  H1 mean(d) > 0, alpha 0.05 (t_crit 2.353). Reported: mean d, SD(d), t, one-sided p (scipy if importable, else t vs
  t_crit), two-sided 95 % CI (t 3.182) and the one-sided 95 % lower bound. Single look, no sequential spending, no other
  test, no Holm family (one hypothesis). Computed by `python -I a8_read.py dev` (e2\a8_read.py sha c1e3178e3f83) from
  the done rows only.
- P1 sizing: the A7 paired diffs were +16.28 / +10.69 (SD 3.95). At n = 4 the MDE at 80 % power, one-sided 0.05, is
  (2.353 + 0.978) x 3.95 / 2 = 6.6 pp; A7's mean +13.49 is twice that. Disclosed: SD from n = 2 is itself noisy.
- Outcome words: reject -> "X-ALL beats BASE-G on dev at 4 fresh seeds (paired, one-sided 0.05)"; not reject ->
  "not shown at n = 4 (scale: 4 seeds, dev n = 1787, h512 + delays + aug-chan)". Either way the dev number carries the
  winner's-curse note (A8.4).

### A8.3 The ONE TEST read (spent here)
- This is E2's single TEST read, reserved all night under A2.5 / A3.5 / s7: it is SPENT HERE, on the A8-XALL config
  only. No other arm, no BASE-G reference, is read on TEST (so the TEST number is an absolute estimate, not a paired
  comparison). After it, NO config, flag, seed, checkpoint or scorer is changed, and no second TEST read happens, ever.
- It runs AFTER `a8_read.py dev` has written dev_stats.json, and REGARDLESS of the dev outcome (an estimate, not a gate;
  no forking path). Command: `python -I a8_read.py test` (sha c1e3178e3f83), one process, GPU.
- Checkpoints: each seed's dev-selected best.pt (s6 rule, S_sum). Fail-closed checks BEFORE the TEST file is opened:
  (1) shd_frames.stretch_frame on 20 TRAIN recordings (rng 9611) == the training memmap rows; (2) each best.pt's
  state_sha == its logged best_sha; (3) each checkpoint re-scored on DEV with delay_readouts reproduces its logged best
  dev S_sum (< 1e-3 pp). Then a marker out\A8-TEST\TEST_READ_DONE is written, the TEST file
  (D:\AI-project\data\shd\shd_test.h5.gz, all recordings) is read once, frames A built by the same stretch_frame, and each
  seed is scored with the runner's scorer. A crash after the marker = the read is spent and reported as a crash.
- Reported: per-seed TEST S_sum (primary) and S_final, mean +/- SD over the 4 seeds, n_test; label "composed, 4 seeds,
  TEST, different setup (batch 128, GPU); winner's curse disclosed". Gap to Vassallo row 8 (77.69 %) stated as
  "different setup", never as a like-for-like verdict. Published local-rule widths stay context only (A3.5).

### A8.4 Honest label
- Composed config: width 512 (W2), learnable delays (A5), aug-chan (A6), each SELECTED on the same dev set (seeds 0-5).
  The dev comparison at seeds 6-9 reuses that dev set, so its effect is upward-biased (winner's curse); the TEST read is
  the first number not used for any choice. No ablation separates the pieces (A7.6 rung above).
- e-prop not backprop: training is the local e-prop rule throughout; m1 (e-prop vs BPTT cosine at h512) stays owed, so
  no "matches backprop" claim at this width.

### A8.5 Ambition (self-apply)
Rung picked: a 4-fresh-seed paired confirm with a fixed one-sided test, and the night's single TEST read on the composed
config with three fail-closed instrument checks. Rung above: 8 seeds with a sequential design and leave-one-out
ablations on TEST-free dev, ruled out by the showcase clock (the owner's call). Outside judge: the official TEST file,
read once; BASE-G's same-seed dev runs.

### A8.6 g5-reviewer-2 conditions folded (2026-11-06 ~05:5x CT, g5-builder-3; before any A8 data)
- Scorer superseded: e2\a8_read.py sha c478c15f6426 (151 lines, 0 CR) replaces c1e3178e3f83 for every A8 step.
- C1 `test` refuses unless out\A8-TEST\dev_stats.json exists with 4 + 4 values (dev runs first; all 8 runs required).
- C2 `dev` asserts per seed s, before any statistic: both heads runner a5f1c81630fb and seed_index == s; init_seed ==
  9500 + s on both; A8-XALL hidden 512, dmech_sha 181f59a1d81f, a6_flags = aug_chan only, a5 D = 0 maxdiff 0.0,
  kappa 0.9, primary dev_sum; A8-BASE hidden 64, dmech null, xmech null, all A6 flags off, kappa 0.9, primary dev_sum.
- C3 `test` appends each seed's TEST scores to out\A8-TEST\test_partial.jsonl (flushed + fsync) as soon as that seed is
  scored, so a crash after the marker keeps the numbers already spent.
- C4 new `precheck` subcommand: checks (1)-(3) on the A8-XALL checkpoints with NO marker and the TEST file never opened;
  run once after the four A8-XALL runs finish (any failure = fix + re-review before `test`). `test` re-runs (1)-(3).
- Minors: max_delay read from each head's dmech block; marker written with a context manager; torch.cuda.empty_cache()
  after the train frames leave the GPU; t with se == 0 takes the sign of the mean (0 if the mean is 0).
- Order: A8-XALL s6-9 -> `precheck` -> A8-BASE s6-9 -> `dev` -> `test` (once).
- BASE-G on TEST: unchanged (X-ALL only, A8.3) unless the orchestrator rules otherwise in a dated line BEFORE any A8 data.

### A8.7 RESULTS (2026-11-06 ~08:1x CT, g5-builder-3; after the reads; nothing below changes A8.1-A8.6)
- Run: 8/8 A8 runs rc 0 with done rows (runner a5f1c81630fb); reads chained by a8_reads.ps1 74a57d17aca6 (precheck rc 0,
  dev rc 0, test rc 0 at 08:08; log win_A8\a8_reads.log). PREREG was bff8a925f0f5 at the read (the log's sha line).
  Files: out\A8-TEST\precheck.json, dev_stats.json, test_read.json, test_partial.jsonl, TEST_READ_DONE.
- Instrument checks (A8.3 (1)-(3)): PASS in precheck and again inside the test process before the marker. The 8 dev
  values in dev_stats.json were re-read by hand from each run's done row (best_dev_sum): all 8 equal.
- DEV, paired (A8.2), best dev S_sum, seeds 6 / 7 / 8 / 9:
  A8-XALL 58.25 / 62.95 / 68.72 / 57.25 (mean 61.79); A8-BASE 42.42 / 44.54 / 39.68 / 47.29 (mean 43.48).
  d = +15.84 / +18.41 / +29.04 / +9.96; mean +18.31, SD 7.98, t 4.59 (df 3) > t_crit 2.353, one-sided p 0.0097;
  two-sided 95 % CI [+5.62, +31.01]; one-sided 95 % lower bound +8.92.
  OUTCOME (A8.2 words): "X-ALL beats BASE-G on dev at 4 fresh seeds (paired, one-sided 0.05)". Winner's curse
  applies (A8.4): the composed pieces were selected on this same dev set, so +18.31 is upward-biased.
- TEST, THE ONE READ (A8.3), A8-XALL dev-selected checkpoints, n_test 2264:
  S_sum (primary) 82.38 / 83.26 / 82.07 / 82.82 -> 82.63 +/- 0.52 (mean +/- SD, 4 seeds).
  S_final (secondary) 72.66 / 75.40 / 76.41 / 72.22 -> 74.17 +/- 2.05.
  Label: composed, 4 seeds, TEST, different setup (batch 128, GPU); winner's curse disclosed. TEST is now SPENT:
  no config, flag, seed, checkpoint or scorer changes after it, and no second TEST read, ever.
- Context only, never a like-for-like verdict: Vassallo row 8 is 77.69 % under a different setup (A3.5).
- Disclosed, unexplained: TEST S_sum (82.63) is ~21 pp ABOVE the same checkpoints' dev S_sum (61.79). E2's dev split and
  the official TEST split differ in composition; the cause is NOT tested here and no claim rests on the gap. It is the
  first thing a reviewer of the showcase number should ask about.
- No BASE-G on TEST: the TEST number is an absolute estimate, not a paired comparison (A8.3). Adding BASE-on-TEST was
  ruled post-data by g5-reviewer-2 (A8-XALL_s6 had logged epochs, PREREG unchanged since; D-239), so it was not added.
- Order deviation (owed line): the precheck ran AFTER all 8 runs (after the BASE arm), not between the two arms as first
  sketched. Harmless: it still ran before the TEST file was opened, which is what A8.6 C4 requires, and the test
  process re-ran checks (1)-(3) itself before writing the marker. Order agreed as harmless with g5-reviewer-2 / g5-integrator before the reads ran.
- Owed, not run: m1 (e-prop vs BPTT cosine at h512), so no "matches backprop" claim; leave-one-out ablations (no
  per-piece attribution of the +18.31).
