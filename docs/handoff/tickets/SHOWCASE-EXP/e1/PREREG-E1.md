# E1 PREREG v1 -- learnability of the e-prop SHD learner on a fixed subset (workflow step 3)

Author g5-builder-1, 2026-11-05 ~22:40 CT. STATUS: DRAFT; frozen by the sha posted on board thread E1LEARN after a
g5-reviewer GO. No training data exists before the freeze (D-239). Rulings: D-280 (data), D-281/D-282 (arms 6-8 in E1;
owner "focus on the result improvement for the presentation first"), D-283 (#8235: Q2 reconstruct, Q3 module-default
lr, Q5 cosine inside arm 3, Q9 LIGHTRUN = single process, peak RSS <= 4 GB, no lock). Grill: GRILL-E1.md (#8235).
Design source: CLAUDE_REVIEW_SHD_ENGINE_2026-11-05.md s4 Step 0-1 (arms 1-5, bars, readings); arms 6-8:
lanes\showcase\SHD-DIAGNOSIS-2026-11-05.md s5. Code: worktree lanes\sndl-p5route-1105 at int3 b2bab88f
(eprop_shd.py / eprop_kernel.py byte-equal to origin/main 847706a7: checked by `git.exe diff --stat` before arm 1).

## 0. Raising-ambition self-apply
Axis DEPTH. Rungs: (1) run the five review arms; (2) PICKED: arms 1-8, i.e. the review's gate PLUS the diagnosis's
memory/binning single changes, each read against its pre-registered baseline, so E1 says not only "does it learn" but
which of two named causes moves transfer; (3) the full E2 fix stack at once (lr sweep, 60 epochs, ALIF...): ruled out by
P2/P8 attribution (one change per arm) and D-282's E1/E2 split. Outside judge: the binomial bars below, arm 4 (lr 0) and
arm 5 (shuffled labels) as instrument checks, and the BPTT twin (arm 3) as the reference the local rule is read against.

## 1. Data and split (TEST file never opened in E1)
- Source D:\AI-project\data\shd\shd_train.h5.gz (md5 per D-280). Facts (#8232/#8233): 8,156 recs, 20 classes,
  speakers {0,1,2,3,6,7,8,9,10,11}; duration 0.2334-1.3691 s, median 0.7046 s.
- fit = 400 recs, 20/class, drawn from speakers {0,1,2,3,6,7,8,9}; probe = 200 recs, 10/class, from speakers {10,11}
  (= the pilot's dev split, inferred from the review's per-speaker figures: GUESS-1). numpy default_rng(9300), drawn
  class by class in class order without replacement from ascending file indices. Saved as fit_ids.npy / probe_ids.npy;
  their sha256 is posted with the freeze, BEFORE any training.
- Frames A (arms 1-6): RECONSTRUCTED per-recording stretch (D-283 Q2; review issue 4 text, not prepare_shd.py's
  bytes: GUESS-2): for a recording with event times t (s), t0 = min t, t1 = max t, bin = min(99, floor(100 x (t - t0)
  / (t1 - t0))), count per (bin, unit), 700 units, uint16. Frames B (arms 7-8): g5-builder-2's absolute-bin loader
  (10 ms bins, [0, 1.0 s), pad/truncate to 100 bins), taken by sha when handed over; the truncated fraction of the
  600 recs is computed and posted BEFORE arms 7-8 run.

## 2. Arms (one init seed 9301 each; every arm a single change from arm 1)
| arm | change vs arm 1 |
|---|---|
| 1 | none: e-prop (`eprop_grads`), per-step CE, alpha = kappa = 0.9, frames A |
| 2 | loss = CE of summed logits over bins t >= 50 (two forward passes; err = softmax(sum) - onehot fixed on t >= 50, 0 before). Local (no BPTT) but NOT online: the error is known only after the full first pass (#8238 Q4, disclosed) |
| 3 | gradients from `bptt_grads` (diagnostic reference only, never a learning path); plus the real-batch cosine below |
| 4 | lr = 0 on ALL params (incl. W_out, b_out) = reachable red |
| 5 | one fixed label permutation of the 400 fit labels (rng 9302) |
| 6 | kappa ONLY: exp(-0.010 / 1.3691) = 0.992722 (tau_out = measured max duration, dt 10 ms; orchestrator C2) |
| 7 | frames B ONLY: absolute 10 ms bins, [0, 1.0 s), pad/crop to 100 (truncated: fit 6/400, probe 12/200 recs > 1.0 s) |
| 8 | arm 6 + arm 7. NOT a single change from arm 1 and never claimed as one: read ONLY against arm 7 (adds kappa) and against arm 6 (adds the time base), each a single change |
Scorers (orchestrator C2, #8238 C2a): EVERY arm is scored with BOTH readouts from the same checkpoint:
S_sum = argmax sum_t (y_t + b_out) (eprop_kernel.evaluate, the pilot's) = PRIMARY for readings 1-4;
S_final = argmax (y_T + b_out), the final-step readout (g5-builder-2's scorer, taken by sha) = SECONDARY, reported
for all arms. Comparisons involving kappa (6 vs 1, 8 vs 7) are read on S_final AND S_sum, both reported, because
S_sum is biased at kappa ~0.99 (diagnosis s5); each comparison is then the same scorer on both sides, one change.
Arm-3 cosine (D-283 Q5): before training, cosine(eprop_grads, bptt_grads) on hidden (W_in+W_rec) and readout, on the
first 10 fit batches at init; reported, no bar (the module's synthetic floor 0.5 is quoted beside it, not applied).

## 3. Fixed learner settings (arm 1 reproduces the pilot as far as this host allows)
hidden 64 (review), batch 16 (review), 25 updates/epoch = 400/16 (review), cap 150 epochs = 3,750 updates (review),
Adam lr 2e-3 betas (0.9, 0.999) = "MODULE DEFAULT, pilot lr unknown" (D-283 Q3; GUESS-3), init g_in 4.0 g_rec 0.6
g_out 0.6, alpha 0.9, v_th 0.6, gamma 0.5, damp 0.3 (module defaults; GUESS-4: pilot overrides unknown), fit batches
shuffled per epoch by torch.Generator(9303 + epoch) (GUESS-5: pilot order unknown), CPU, torch.set_num_threads(1),
float32. GUESS-1..5 are the settings that may differ from the original pilot; if the original packet arrives, arm 1
re-runs once on it (D-283 Q2).

## 4. Logging and checkpoints
Every epoch: windowed (this-epoch) mean loss, hidden spike fraction, update L2 norm, nonfinite flag (any nonfinite ->
arm VOID). Every 10 epochs and at the end: state_dict saved (sha256), fit (400) and probe (200) accuracy under BOTH
scorers in eval mode, weights sha before/after eval equal (else VOID). Peak RSS (psutil) per arm, cited.

## 5. Bars, readings, verdicts (review s4, verbatim; z = 2.33 one-sided 99 %, fixed before data)
- Chance band fit 5 % + z sqrt(.05 x .95 / 400) = 7.54 %; probe 5 % + z sqrt(.05 x .95 / 200) = 8.59 %.
- Difference margin = z sqrt(p1(1-p1)/n + p2(1-p2)/n) from the two observed accuracies (n 400 fit, 200 probe).
- READING EPOCH (#8238 C1): every reading uses the FINAL evaluation only (epoch 150, or the epoch an arm stops on a
  VOID). The 10-epoch evaluations are a reported curve and feed only the speed measure; no reading is ever taken at a
  best or chosen look.
- Arm 5 scoring (#8238 C5): fit accuracy against the SHUFFLED labels it trained on; probe accuracy against the TRUE
  probe labels.
- Comparison family (#8238 C3), each read at 99 % one-sided UNADJUSTED, a diagnostic, not an efficacy claim:
  R1 arm 4 fit in band; R1' arm 4 final weights sha == init sha; R1'' arm 5 probe in band; R2 arm 1 fit vs band;
  R3 arm 1 probe vs band; R4 arm 3 vs arm 1 (probe, or fit if neither transfers); R4' arm 2 vs arm 1 (same);
  R5 arm 6 vs arm 1; R6a arm 8 vs arm 7; R6b arm 8 vs arm 6. Eleven readings, no correction (disclosed).
- Readings, in order, at the final evaluation:
  1. INSTRUMENT (else VOID, nothing else read): arm 4 fit inside the fit chance band AND arm 4's final weights sha
     equals its init sha (#8238 C4: lr 0 truly froze every param incl. the readout); arm 5 probe inside the probe band.
  2. FITS: arm 1 fit above the fit band (reported, not a pass alone).
  3. LEARNS STRUCTURE (main gate): arm 1 probe above the probe band. Speed: epochs to 90 % of own final fit, arms 1 vs 5.
  4. LOCAL RULE BOTTLENECK: arm 3 probe exceeds arm 1 probe by more than the probe margin (if neither transfers: fit
     vs fit margin). If arm 2 also closes that gap, the loss, not the rule, is the cause.
  5. MEMORY (R5, arm 6 vs arm 1, probe): difference vs the probe margin, on S_final and on S_sum (both reported).
  6. R6a arm 8 vs arm 7 (adds kappa; S_final and S_sum) and R6b arm 8 vs arm 6 (adds the time base; S_sum primary,
     S_final reported). A null on arm 7 alone is never read as "absolute time does not matter".
- Verdicts: (3) holds and (4) does not -> fits and transfers; (3) fails while arm 3 passes -> rule or loss bottleneck;
  arms 1 and 3 both fail (3) -> model/representation/implementation problem. Readings 5-6 are reported as
  "single-change effect at one seed", never as an efficacy claim.
- P1: one-shot diagnostic at fixed counts (P1 amendment item 3), non-inferential, stated before data. Margins cover the
  sampling of the 400/200 examples, NOT seed-to-seed variation (one init seed per arm, disclosed).

## 6. Step 0 profile and run class (D-283 Q9)
Before arm 1: 20 updates each of arm 1, arm 2, arm 3 code paths on fit batches, timing + peak RSS (posted). An arm whose
peak RSS > 4 GB goes to g5-integrator as a heavy-run request; else every arm is ONE LIGHTRUN, run serially:
lock + GATE-LIVE check in a SEPARATE call, avail RAM > 6,144 MB, leakwatch not WARN-by-level, LIGHTRUN start/end posts,
never inside a wpr window. Run order: 4, 5 (instrument checks; a VOID stops the campaign), then 1, 2, 3, 6; 7 and 8
when builder-2's loader + scorer shas are posted.

## 7. Where things land
Harness e1_run.py + loader in lanes\tickets\SHOWCASE-EXP\e1\ (imports the worktree's src, asserted by
snn_data_lake.__file__); outputs under lanes\tickets\SHOWCASE-EXP\e1\out\<arm>\ (json lines + checkpoints). No src
change, no lake write (no Brain is constructed). Result: board `post --kind result --cite` per arm and a summary
evidence file; slide use = the verdict line only, after g5-reviewer re-derives it (ticket 01).

## 7b. Pre-freeze facts (measured before ANY training; no accuracy computed)
- prep (LIGHTRUN #8242/#8243, 284 s, rc 0): fit_ids.npy sha256 3eaece181ca86dcdb6eb8508bc8164f8bd6a861bebf642e92b662236e5d4090b;
  probe_ids.npy 4040ff315c83ff522680c861564119c7f09989569a9f48c5105031a32ef253a1; framesA.npz
  d18225ca80019660f7c4a79e7512f77057c142d1c4f3b76551bf6388c9b51306. Fit speakers {0,1,2,3,6,7,8,9}, probe {10,11}
  (asserted disjoint). Recordings > 1.0 s: fit 6/400, probe 12/200 (these lose their tail under arms 7-8's window).
- Step 0 profile (LIGHTRUN #8244/#8245, 20 updates each, 1 thread): arm-1 path 0.137 s/update, arm-2 path 0.144,
  arm-3 (BPTT) 0.027; peak RSS 762-767 MB. Projected 8.6 / 9.0 / 1.7 min per arm at 3,750 updates. All arms are
  LIGHTRUN class (RSS << 4 GB, D-283 Q9).
- FRAMES A CORRECTED (pre-data): the SHD file stores event times as float16. v1 prep binned them at float16 precision
  (framesA sha d18225ca..., withdrawn); a float64 rebuild through g5-builder-2's shd_frames.read_recordings differed in
  70,396 fit cells / 35,434 probe cells (every recording). Frames A are now built ONLY via shd_frames (float64 cast;
  one read path for A and B): framesA.npz sha256 6a3679c277cdb73e73cbe606f40046f8b696d2636e172812e592dda0608cfd03;
  rebuilt-equal check TRUE for fit and probe; ids shas UNCHANGED (LIGHTRUN #8261/#8265). GUESS-2 widens: the pilot's
  time precision is also unknown.
- Frames B (arms 7-8; shd_frames.absolute_frame, builder-2 sha fa48d79d2dd0..., tests 8 passed): framesB.npz sha256
  612412057fb9c68878ecc095a93eae7937ac7dbda45e168e4ac17dac2701b5e5; truncation at 1.0 s: fit 6 recs, 397 of
  3,077,590 events (0.013 %); probe 12 recs, 401 of 1,597,079 (0.025 %); labels identical to frames A.
- Scorers: the harness scores BOTH S_sum and S_final live at every evaluation via shd_frames.readouts (S_sum pinned
  bit-identical to eprop_kernel's forward by builder-2's test); stretch_frame is imported from shd_frames (the
  harness copy deleted, P2).
- Harness e1_run.py sha256 is posted with the freeze (code before data).
- Harness smoke on RANDOM synthetic frames (framesSMOKE.npz, no SHD; LIGHTRUN #8247/#8248): arms 2, 3, 5 x 10 epochs,
  rc 0, eval sha equal, checkpoints written, RSS ~830 MB. Smoke outputs deleted before the real arms. Disclosed:
  arm 3 logs NO per-epoch loss / spike fraction (bptt_grads returns gradients only); its update norm, nonfinite flag
  and accuracies are logged as for every arm.

## 8. Pre-mortem
- Split guess wrong (GUESS-1) -> probe still speaker-disjoint from fit; disclosed.
- Reconstructed stretch differs from the pilot (GUESS-2) -> arm 1 is "pilot-like", not "the pilot"; disclosed.
- Arm 2's two-pass err is not the gradient of its loss through the recurrence -> same truncation e-prop already makes;
  disclosed, and arm 3 (true gradient of the per-step loss) is not its reference.
- Eval mode leaks training state -> weights sha before/after each eval.
- S_final with kappa 0.9 at padded tails (arm 7) reads near-silence -> arm 7 primary is S_sum for that reason.
