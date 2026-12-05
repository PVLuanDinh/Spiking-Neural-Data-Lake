# G1C-NEW PRE-REGISTRATION v26 (FROZEN text, A-section owed; was: DRAFT for review, NOT frozen; v26 = v25 (sha12 aa03d0f705d0) + the PIN CHANGE of section 0a, owner-ordered 2026-12-02: "Re-cut the test for the brain as built"; v24 sha12 D5F0EAD54637 folded per CHALLENGE #10849 (t1110-reviewer-b) and the non-blocking notes of AGREE #10851 (t1110-reviewer), see the v25 fold index at the end; earlier folds kept): carried vs settled reservoir state on the CI-IN raw-frame stream

Author: g1c-new-prereg (v1-v3), t1110-builder (v4 to v25), 2026-11-10. Replaces PREREG-NEW-DRAFT.md (reviewed REWRITE, OPENCODE-REVIEW-1109 section 5.1; left unedited). Built from seed v2
(PREREG-SEED.md, sha12 6e29a32b87bb), D-446, D-453. Code facts read at origin/main f93f94f9 (`recurrent_pool.py` KernelLsmPool: THR 1.0, DELAY 1,
V_RESET 0, REFRAC 0, S_SETTLE 64, WINDOW 256, `percept_drive` = mean of fired masks over T_in ticks; units that fire reset to 0). Facts not read at that sha
are marked UNVERIFIED. Docs-only with respect to the brain: nothing was run on it, no pytest, no repo edit. Off-brain reads that WERE run and are disclosed: the delay-line probe (section 4) and read-only counts on shd_train.h5 (section 8).

## 0a. v26 PIN CHANGE: the brain as built (owner, 2026-12-02, verbatim: "Re-cut the test for the brain as built")
v25 section 4 says: "if the pinned live values differ from (8, 0.9), this PREREG is not run as written: a NEW version re-derives them before the
A-section." They differ, and the CI-IN input route changed, so this is that new version. Every item below SUPERSEDES the v25 text it names; where a
v25 sentence states 8, 40, 136, 512, W = 17, bin 17, 10 ms or raw-frame drive, read the value given here. Nothing else changes.
1. **Live pin, read at origin/main cefb75a6:** the brain's pool is `make_reservoir` = `make_pool("lsm", PD_POOL_CONFIG, ...)` with PD_POOL_CONFIG =
   carried_state_campaign.TUNED = (k 8, w 0.25, lambda 0.9, g 4, **T_in 1**), N 256, N_IN 64, built "carried", window 0. **(T_in, lambda) = (1, 0.9).**
   Unit of measurement stays kernel ticks; at T_in 1 one frame = one tick, so the 64-frame span is 64 ticks.
2. **The CI-IN stream as built:** a frame is `shd_frames.stretch_frame` (sha fa48d79d...; 100 bins per recording stretched over the utterance, 700
   channels), NOT 10 ms bins. Categories (1b) are computed from that raw 700-channel frame, unchanged otherwise. The POOL'S drive is the CI-IN input map:
   u_t = EncoderInput.apply(frame_t) (sensorimotor/eprop_shd.EncoderInput; branch claude/project-thread-gseyoc 3572b8b5): the frozen e-prop encoder of
   CI-IN RESULT-1202 (one recurrent layer of 64 units, task-1 classes, 30 epochs), its normaliser N and its c_enc. ONE encoder for every recording: the
   one trained by the confirmatory harness for seed 9300 (pilot/conf_enc.py, retrained identically on CPU), its weight sha pinned in the A-section; its
   recurrent state is reset at every recording start, like the pool's in both arms.
3. **No warm-up fits inside a recording at T_in 1** [R-A1, R-A2, R-A3, R-B3, R-B4]: v25's rule W x T_in >= 14 / |ln lambda| = 132.9 ticks gives
   W = 133 frames > the 100 frames of a recording. Therefore:
   - **Drive (defined at the POOL, [R-B1]):** the drive of frame t is u_t, computed ONCE per recording by running the encoder over that recording's
     frames 0..99 from a reset encoder state; that one precomputed u sequence is what the pool receives. "Zero drive" means u = 0 at the pool (no frame
     goes through the encoder). In the driven form both pools receive the SAME precomputed u values, byte-identical, so d_driven measures the pool only.
   - **Impulse frame:** the FIRST frame k >= 0 of the recording whose u_k is not all-zero (the drive, not the raw frame). Its u_k is the encoder's output
     after frames 0..k of that recording (the encoder's own history, stated); a recording with no such frame is EXCLUDED and replaced as in v25.
   - **Primary POOL-IR reading (zero start):** both pools start from the ZERO pool state and frames 0..k-1 are NOT fed to the pools: the impulse u_k
     arrives at a zero pool, which is a pure impulse response. Disclosed: the arms themselves feed frames 0..k-1 first, so the arms' pool is not at zero
     at frame k; the warmed reading below brackets that.
   - **Warmed reading (start-state check, reported beside):** a 133-frame pool warm-up made of the last 33 frames of one recording followed by all
     100 frames of a second [R-A re-read]: for the p-th POOL-IR recording (p = 1..20) these are the recordings at positions 47 + 2(p - 1) and
     48 + 2(p - 1) of the section-8 order (unused by the primary, never one of the 46), fixed here before data, so every POOL-IR recording borrows
     alike and none borrows from another POOL-IR or scored recording (each recording's u computed by its own reset encoder run), then
     the impulse recording's frames 0..k-1, then the impulse. The pool carries state across those recordings, which NO arm ever does: this start state is
     OFF-DISTRIBUTION by construction and is used only as the start-state check. v25's 1-frame agreement rule and start_state=dependent field apply to the
     pair unchanged. L_IR_eff still takes the larger of the four readings including the warmed one: intended, because it widens the span section 5 reads.
4. **Delay-line controls re-measured at T_in 1 before freeze** (probe_tin1.py, sha12 16a5c3fd643e, derived from pool_ir_delay_probe.py by scaling every delay to
   frame lag x T_in; kernel_tick.py sha12 2ea5a109cff9, kernel_state.py sha12 1d5fa87e3284, from cefb75a6): single delay **5 ticks** reads lags exactly **[5]**; tapped delays
   **1..5 ticks** read **[1, 2, 3, 4, 5]**, L_IR 5; the recurrent self-edge red (delay 3, weight 1.0) reads a strict superset of {5} (lags 5, 8, ..., 62);
   driven single [5] and tapped [1..5]; sparse 10 units [5], 4 units []; no-impulse twin 0 everywhere. **Sub-threshold control re-weighted:** at T_in 1
   an impulse makes ONE delivery per frame, so its weight is **0.854 x threshold** (the total the 8 deliveries of 0.15 summed to at T_in 8): zero-drive
   reads [] and driven reads [6, ..., 64] (minimum lag 6; the long tail is a cascade quoted as read, not asserted). PROBE OK. The registered pass criteria of
   v25 section 4 are unchanged in form; only the delays, the tick counts and the sub-threshold weight change, as stated here.
5. **Tick counts:** every v25 count of 8 ticks per frame becomes 1 (lag span 64 ticks; the 512-tick and 136-tick figures are void). The Settled arm's
   S_SETTLE = 64 uncounted ticks per percept is a pool constant and is unchanged.
6. **Honest prior, stated before data (owner was told):** CI-IN RESULT-1202 measured the pool adding +0.008 over its own input (R4 red, N_IN 64, N 256),
   and POOL-IR-2 (D-535) found no carried memory beyond the input. A null here is the expected outcome; it is recorded with its scale (units 256, ticks per
   run, seeds) and owes one 10x re-test on the named axis before any deletion (P8 amendment; v25 section 9 unchanged).
7. **ENCODER-IR, reported beside L_IR_eff [R-B2]:** the encoder is recurrent, so u itself carries frame history. Two encoder copies from the state after
   frames 0..k-1 of the impulse recording: one receives frame k, the other a zero input (x_n = 0); then both receive x_n = 0 for 64 frames. d_enc(L) =
   fraction of the 64 encoder outputs whose u differs at lag L; trace present iff d_enc(L) >= 0.02 in >= 80% of the R impulses (v25's rule); L_ENC by the
   same consecutive definition. The pool IR already excludes the encoder's memory by construction (zero drive is u = 0, driven is
   byte-identical u), so ENCODER-IR is context, reported beside: it says how much history the input itself carries into BOTH arms. Its "zero input"
   x_n = 0 is the normalised MEAN frame, not silence (the same in both copies; stated) [R-A notes, R-B N2, N3]. A driven ENCODER-IR is not added (context only; the pool's driven reading is the decisive one).
8. **Claim reworded [R-B2]:** a PASS licenses only "carried POOL state improves prospective prediction of the next frame's category through this fixed
   decoder on the CI-IN stream, beyond what the input map's own memory supplies to both arms, for this one pool realization and this one encoder
   realization". Disclosed [R-A note]: the encoder's memory reaches BOTH arms (Settled too, through u_{t-1}), so it can lift the history reading in both
   alike; Gate 1 is pool-free and computed on raw-frame categories, so it is not affected.
9. **Settled integration time, disclosed, not re-derived [R-B5]:** S_SETTLE stays 64 uncounted ticks (a pool constant), so at T_in 1 Settled integrates
   65 ticks on the current frame against Carried's 1 counted tick (72:8 at T_in 8). D therefore confounds history with integration time, biased TOWARD
   Settled: a Carried PASS is conservative, a null is less informative than at T_in 8. The NULL-RECORD (v25 section 9) states this beside the scale.
10. **Leakage [R-B6]:** the encoder was trained on the CI1 task-1 classes of seed 9300 drawn from SHD train minus speakers 10/11; the 8(d) leakage
   judgement reports how many of the 20 POOL-IR and 26 scored shd_train recordings are in that training set (counted by file index before freeze).
   Expected 0 by construction: section 8 draws all 46 from the dev speakers 10 and 11, which no encoder training set contains (CI-IN r5 sec. 4); the
   count is still made, and a planted overlap must be detected.
11. **Encoder pin [R-A note, R-B7]:** the confirmatory run did not save weights. The encoder is retrained on CPU with the seed-9300 settings twice; the two
   weight sha256 must be equal (determinism), and its RS on seed 9300 must equal the confirmatory out_conf/9300_ENC_d1.json value exactly (the identity
   check against the run that was measured). The pinned sha is the one used.
12. **Run base [R-B8]:** the harness runs on branch claude/project-thread-gseyoc at its closing-record commit ce73e828f009b4a8cea068e0a63bc0e182c89044 (PR #14) [R-B N1], which is NOT on origin/main.
   Under the P4c amendment the result is claimable for main only after that PR lands.
13. **Done before freeze (2026-12-02, recorded in V26-RECORDING-CHECK.out):**
   - Item 11: the seed-9300 encoder retrained on CPU twice is bit-identical (sha256 over little-endian float32 state_dict bytes
     fc01e0ee7e15fd8d...; EncoderInput's record hash over float.hex 3c8c00604116...; file out_pin/9300_ENC_1796236760.pt), and its RS on seed 9300
     equals the confirmatory value exactly (0.7033625057577153; task-1 classes [4, 19]; c_enc 0.04359454758148504). THIS encoder is pinned.
   - Item 3 on the u drive: the section-8 order (dev speakers 10/11, 1,787 indices, dev_ids_sha12 a1faaff3475c reproduced) gives the same first 46
     recordings with none excluded; every one has a non-zero u at frame 0, so the impulse frame is k = 0 for all 46 (no frames precede the impulse in the
     primary zero-start reading).
   - Item 10: overlap of the 46 with the encoder's training set = 0; a planted overlap is detected.
   **Still owed:** the SD pilot (v25 section 8) on this stream, run by the production harness after the A-section (v25 procedure), and both reviewers'
   confirmation of section 0a.

## 0. Placement and the disclosed prior
- Placement (D-453 addendum 23:41:58; ROW-ORDER v15 665f02aac111): **D14 -> CI-IN -> G1C-NEW -> CI1 v1.** The pool under test is D14's pool on the CI-IN brain, so
  no recording exists before D14 and CI-IN land. G1C-NEW runs before CI1 v1's first run; it is a cheap read that tells CI1 what the carried reservoir does with
  history.
- **Disclosed prior (2026-10-03, g1c-carried-state.md :471):** primary D = accuracy(Carried) - accuracy(Settled) = **-0.0074**, sd 0.0191, **t = -2.14**, S = 31
  (8 / 22 / 1 seeds up / down / tie): carried was WORSE than settled. The stream-history reading (e1)-(e1-0) was +0.0011, sd 0.0111, NOT met, so the null was
  worded **stream-null**: the live stream had no usable one-step history. D14 nevertheless defaults the reservoir to CARRIED. This test is NEW (different stream),
  not a re-test of that null; that null is not scale-re-testable (D-446 item 1).
- Disclosure: the 10-03 sd (0.0191) is the planning SD below. It comes from a different stream and is UNVERIFIED for CI-IN.
- Data rule: SHD **TEST split is spent**; only dev-split recordings are used. A recording used to measure POOL-IR impulses is not scored for the primary (the SD pilot reads D on them, section 8). The NULL-RECORD format (P8 amendment item 1) is in section 9.

## 1. Question and claim
Primary endpoint: D = accuracy(Carried) - accuracy(Settled), same recording, same reference readout, one value per recording (definitions in 1b). A PASS licenses
only "carried state improves prospective prediction of the next frame's category through this fixed decoder on the CI-IN frame stream, for this one pool
realization (one seed for all recordings)" and nothing wider. Claimed effect Delta = **0.0100** accuracy (author-stated smallest effect of interest; the owner
may veto; it is near the 10-03 mde 0.0088 at S = 31).

## 1b. Stream, target, readout, arms at a recording boundary (v5; D-239: this text is the definition, not a pointer to g1c)
The 10-03 g1c endpoint was defined on a live 256-event percept stream with categories; a CI-IN recording is 100 frames of ONE SHD utterance with one label.
So the words "segment", "next category" and "history" are defined here for CI-IN, as author choices (listed in 8b; the owner may veto before freeze).
- **Percept and category.** A percept is one CI-IN frame t (t = 0..99; 10 ms bins, C channels; the build reads C from CI-IN, UNVERIFIED here, 700 for raw SHD).
  Its category c_t is the index (0..19) of the channel group with the largest spike count in frame t (20 consecutive groups of C/20 channels, the remainder
  to the last group; the lowest index on a tie); an all-zero frame is category 20. The SHD utterance label is NOT a target and is never read. **Frame count (v6):** every CI-IN recording is exactly 100 frames: spike bins beyond index 99 are discarded (3 of the 46 listed recordings run past 100 bins, per reviewer #10514), missing bins are silent frames (category 20); the converter and its sha are pinned in the post-freeze A-section (section 4). The share of silent frames and of trailing silent frames is reported per recording.
  Reason: a deterministic, label-free, per-frame summary with 21 classes; UNVERIFIED that it carries prospective structure, which Gate 1 measures.
- **Target and scored predictions.** At frame t >= 1 the readout predicts c_t from information available after frame t-1. Scored predictions per recording = frames
  1..99 (99); a None prediction (before the first fit, or an unseen category) is a miss. accuracy = hits / 99. A "segment" is the whole recording.
- **Reference readout (restated from G1B 2.2, the pre-existing instrument, with one registered change (the rounded argmax and tie rule below); not re-fit to this stream):** online ridge. At t >= 1 it predicts argmax(x @ W) over the
  categories seen at the last refit, sorted ascending, taking the argmax over the scores rounded to 9 decimals (np.round(scores, 9)) with the lowest category winning a tie (the known answers of section 5 depend on this: a one-ulp perturbation of the solve otherwise moves them), from x = [phi_{t-1}, 1]; phi_{t-1} = the pool's percept_drive (mean fired mask over
  T_in ticks) after frame t-1 in the arm's form; after predicting it adds the pair (XtX += outer(x, x), Xty[c_t] += x) in float64; after every 20th pair it
  refits W = solve(XtX + P, [Xty[k] for k in the sorted seen categories]), P = 1.0 I with 0 at the bias; one BLAS thread. **The readout is FRESH for every
  recording and every arm** (state never crosses a recording or an arm), so it is trained only on the recording it is scored on, earlier frames only
  (prequential), and never on any other scored recording; there is no in-sample scoring and no leakage across the 26.
- **Arms at a recording boundary.** Both arms start every recording from the ZERO pool state (membranes 0, nothing in flight, refractory 0). Carried never resets
  inside the recording; Settled resets before every percept (section 6). Neither carries state across recordings.
- **Gate 1's e1 and e2 (pool-free, same ridge, same scoring; v6 changes the contrast, see section 3):** e1 predicts c_t from x = [onehot_21(c_{t-1}), 1]; e2 predicts c_t from
  x = [onehot_21(c_{t-1}), onehot_21(c_{t-2}), 1] (the c_{t-2} block is all zero at t = 1). History-beyond-lag-1 reading per recording = accuracy(e2) - accuracy(e1).
- **Within-recording frame shuffle** (Gate 1's red, and D_shuf in section 6): the 100 frames of the recording are permuted (whole frames move), categories are
  RECOMPUTED from the shuffled frames, and the same readout is scored on the shuffled stream against its own c_t. The SHD label is not involved, so the shuffle
  changes the next-frame dependency and nothing else. K = 4 shuffles per recording; the mean over the K is used.
- **Seeds (literal, fixed here; v9):** numpy.random.SeedSequence([TAG, idx, ...]) fed to numpy.random.default_rng (PCG64). Draw order within a recording: all categories first (rng.integers(0, 20,
  size = the number needed)), then each frame's spikes in frame order (rng.choice(channels of the category's group, size = min(20, group size), replace = False)). A within-recording shuffle (k = 0, 1, 2, 3) is
  rng.permutation(100) from SeedSequence([303, file_index, k]) for D_shuf (recordings used by the primary) and SeedSequence([313, file_index, k]) for Gate 1's red (scored recordings 1-13), file_index the
  shd_train.h5 index of section 8; Gate 1's red re-run: TAG 1313. Gate 1 positive control, synthetic recording i = 1..13: SeedSequence([101, i]) (no re-run is registered). Gate 2 plant, i = 1..26: SeedSequence([202, i])
  (no plant re-run is registered). Gate 2 far-lag red, i = 1..26: SeedSequence([212, i]) (re-run 2212). Gate 2 dependency-removed red, i = 1..26: SeedSequence([222, i]) (re-run 2222). Planted look-ahead case (section 4), both legs: SeedSequence([232, i]). Oracle iid reading (section 5): SeedSequence([242, i]) (a known-answer test, no re-run). Delay-line control drive
  masks: SeedSequence([404, case, i]) and impulse masks SeedSequence([505, case, i]) (Bernoulli draws: rng.random(N) < 0.5 for impulses and rng.random((64, N)) < 0.25 for the drive; exact unit counts round(10 N / 256) and round(4 N / 256) for the sparse cases, floor(x + 0.5), not Python's round (half to even), 10 and 4 at N = 256, drawn with rng.choice(N, count, replace = False); the sparse bracket was checked for N from 101 to 20,000 (it held for every N >= 101 checked), and a smaller N is a new version), case = 1 single, 2 tapped, 3 single driven, 4 tapped driven, 5 sparse-10, 6 sparse-4, 7 sub-threshold, 8 recurrent self-edge red, i = 1..20 the impulse index. On a plant the first L_plant categories are drawn iid uniform; on the dependency-removed plant all 100 are. No TAG is used with both a two-element key and a three-element key ending in 0, because SeedSequence([T, x, 0]) equals SeedSequence([T, x]); the shuffle TAGs 303, 313 and 1313 and the control TAGs 404 and 505 use three-element keys only. Every use has its own TAG (the two legs of the planted look-ahead case share TAG 232, and the plant and the oracle's positive control share TAG 202: each pair is one use), so no two
  uses share a stream.

## 2. Order of readings (all fixed before any primary data)
1. **Gate 1** (section 3) is POOL-FREE and is computed FIRST on scored recordings 1-13, before any pool output exists for a scored recording. Its positive control, and the other pool-free known answers (section 5), are re-read on the pinned harness BEFORE that read of scored recordings 1-13, which is the first CI-IN datum. It is a **reported-beside reading, not a gate** (as g1c 2.6: "it only
words a primary null; it is not a precondition"): it never stops POOL-IR, Gate 2 or the primary, and it words no cause (section 3). It reads the STREAM of scored recordings 1-13 only; those 13 stay read if the
run later stops at the pilot. 2. **POOL-IR** (section 4) on the 20 POOL-IR recordings. 3. **Gate 2** (section 5) with its oracle control and its always-run red (red (a) is drawn before the A-section on the build's harness and its result is read here on the pinned harness, section 4), together with the **Settled red** of section 6.
4. **SD pilot** (section 8): Carried and Settled on the 20 POOL-IR recordings, BEFORE any pool output on a scored recording. 5. The **primary** (section 7) runs on pool output computed afterwards, if POOL-IR's
controls are valid, Gate 2 is valid, NOT-RUN or NOT MET with its oracle valid (section 5), the always-run red, the oracle's known-answer reading (where it runs), the far-lag red (where it runs) and the Settled red passed, and SD_pilot <= 0.019052 (section 8); its looks (section 8) are at
n = 6, 13, 19, 26 of the pool data. Gate 1 spends no primary alpha (it reads the stream, not the pool; the two readings share recordings 1-13, disclosed). A gate that fails does not become VOID unless its own
positive control or its red fails. A VOID ends the run: nothing downstream runs, and the VOID's RUN-RECORD is the only terminal record.

## 3. GATE 1 (a reported-beside reading since v7, not a gate; v8: it words no cause): history BEYOND LAG 1 in the CI-IN category sequence
- **Why the contrast changed (v6).** The readout predicts c_t from phi_{t-1}, and the Settled arm builds phi_{t-1} from frame t-1 alone (64 settle ticks on that percept), so frame t-1 is
  visible to BOTH arms. Only history at lag 2 and beyond can separate Carried from Settled. v5's e1 - e1-0 was a lag-1 contrast that Settled already has and would nearly always read MET. Gate 1 is
  **accuracy(e2) - accuracy(e1)** (1b).
- Reading: per recording, accuracy(e2) - accuracy(e1). Paired one-sided t over the first 13 scored recordings (Gate 1's n = 13), alpha = .05, one evaluation, no look structure. MET iff t > t_crit(12) = 1.7823
  (if the build's T_BAR helper disagrees, the larger value is used and both reported; if the SD of the 13 differences is 0, t = 0 when the mean is 0 and +/- infinity by sign otherwise). Planning SD: **UNVERIFIED for
  this contrast** (0.0111 from g1c :470 was measured on e1 - e1-0 on a different stream, a placeholder). mde_obs = (1.7823 + 0.8726) x SD_obs / sqrt(13). delta_G1 = **0.0100** (author-set; owner window closes
  at freeze, 8b).
- **Disclosed outcome probabilities and bias (P1).** Reviewer runs on NON-dev raw SHD (10 ms bins, 700 channels, not CI-IN; none of the 46 recordings; not reproduced here): #10565 (speakers 0 and 1, 60 recordings each,
  2000 draws of 13) read INCONCLUSIVE .82 / .90, MET .09 / .10, informative-null .09 / .002; #10595's four samples read INCONCLUSIVE .87-.92, MET .07-.13, informative-null .005-.03, and the SDs and speaker 0's .09
  quoted in v7 did NOT reproduce, so both runs are quoted as a range, not as a result. #10593's synthetic simulation shows e2 - e1 is biased NEGATIVE under lag-1 persistence (persistence .3: -0.018, MET .000;
  .5: -0.022, MET .000; lag-2 planted on 30% of frames: +0.023, MET .68; iid: MET .06), so MET is unreachable under persistence and a NOT MET carries no cause. **Hence Gate 1 words nothing**: it is reported
  beside every record as one of MET, NOT MET with mde_obs <= delta_G1 ("no history detected at this size", NOT a sensitivity statement: the estimator is biased, above), NOT MET with mde_obs > delta_G1 ("not detected, underpowered") or NOT READ, and the PREREG makes
  no "stream-null" or "pool-null" cause claim from it. (v7's wording matrix is withdrawn.)
- **Positive control (R-b6 shape):** 13 synthetic recordings (seeds in 1b) in which c_0 and c_1 are uniform and c_t = (c_{t-2} + 1) mod 20 for t >= 2 (each frame carries 20 spikes on random channels of group c_t,
  all channels if the group is smaller): e2 sees c_{t-2}, e1 sees only c_{t-1}. Reviewer #10595's opus read it MET (t = 15.2; the value registered in section 5 is t = 15.167). It must read MET on the registered t; it proves the harness runs, not sensitivity at
  delta_G1 = 0.0100. If it does not read MET, Gate 1 is NOT READ (blind). (v7's quoted accuracies were measured on a Gate 2-shaped plant, not on this control, and are withdrawn.)
- **Reachable red:** the same 13 CI-IN recordings with frames shuffled within each recording (1b, TAG 313) must read NOT MET. If the shuffled stream reads MET, Gate 1 is NOT READ. By chance this red reads MET with
  probability at most about .05 under a true null: ONE re-run on fresh shuffle seeds (TAG 1313), registered here, is allowed; a second MET is NOT READ (probability about .0025). That is Gate 1's own NOT READ
  rate, reported separately from the VOID rates of section 5.
- **Reported beside:** the share of silent frames (category 20) and of trailing silent frames per recording (a long silent tail predicts 20 from 20 and can inflate e1 and e2 alike), and the reading with category-20
  targets excluded from scoring; never decisive. Gate 1 reads the CATEGORY sequence (the 21-class frame summary of 1b), not the full frame content that the pool sees.

## 4. POOL-IR: the pre-registered impulse-response measurement (the ONLY source of any lag)
No lag in this document comes from arithmetic. Not lag 1, not lag 5, not 0.9^8 = 0.43 (that figure is only the subthreshold leak per frame, a lower bound; the
pool is R_B3, k 32, where recurrent reverberation may carry longer).
- **Object:** D14's KernelLsmPool on the CI-IN brain (T_in = 8 kernel ticks per frame, lambda 0.9 per kernel tick as in D14 PREREG; UNVERIFIED here, the build
  reads the values from the live config and states them). Units, k and seeds are read from the same config.
- **Unit of measurement: kernel ticks**, reported also in frames (1 frame = T_in ticks). Lags are measured out to **64 frames** (512 ticks at T_in = 8; the span
  is 64, not 32, so Gate 2's red in section 5 has headroom beyond L_IR).
- **Start state (fixed here):** both pools start from the ZERO state (every membrane 0, no charge in flight, refractory 0), then BOTH receive the same
  warm-up of W = **17** frames (136 ticks) of the real CI-IN drive taken from the frames of the impulse frame's own recording immediately before it; the state at
  the end of the warm-up is identical in the two pools. The primary POOL-IR reading is this WARMED start (the impulse frame is at index >= 17 of its recording, so the real carried pool there is itself warm). A zero-state-start
  impulse is also run and reported beside it; it enters through L_IR_eff's maximum below and through the four-reading trace-gone check of section 5. W is DERIVED, not picked (v5 corrects v4's W = 16, which failed its own rule): the rule is
  W x T_in >= 14 / |ln lambda| ticks, so 14 / 0.10536 = 132.9 ticks at lambda 0.9, hence W = 17 (136 ticks; 16 x 8 = 128 < 132.9). Over 136 ticks the leak alone
  retains 0.9^136 = 6.0e-7 of a start-state difference, below one fixed-point step 2^-16 = 1.5e-5 for frac_bits <= 16 at unit scale, and for frac_bits <= 20 (2^-20 = 9.5e-7 exceeds the 6.0e-7 residue; the pin list states <= 20) (16 ln 2 / |ln 0.9| = 105 ticks
  would suffice for that; the 14 is the larger rule). Recurrent reverberation could outlast the leak; it is not assumed absent, which is why the zero-state
  start is reported beside and the warmed and zero-state values must agree to within 1 frame (compared pairwise: zero-drive with zero-drive, driven with driven), else the pool is recorded with the field start_state=dependent (not VOID; the gap measures dependence on the start state, not the warm-up length needed) and L_IR_eff takes the
  larger of the four readings (warmed and zero-state starts, each zero-drive and driven). UNVERIFIED: the live lambda and T_in (the build reads them from the D14 config; W = 17 is registered for (T_in, lambda) = (8, 0.9) only, and any other pin needs a new version). **Wherever this text writes 17 for the warm-up (impulse index >= 17, the 17-frame warm-up, bin 17), it is W = 17 for the pin (8, 0.9)**; a different pin needs a new version (the 46 listed recordings were checked for bin 17 only). The
  impulse-frame rule below decides which frame is the impulse: the first non-zero frame at index >= W, excluded only if none exists within frames 0..99; there is no second exclusion rule.
- **Impulse frame rule:** the impulse frame of a recording is the FIRST frame with index >= 17 whose drive is not all-zero (a silent frame cannot be an impulse).
  The 17 frames immediately before it are the warm-up, so every impulse has a full W = 17 frames of its own recording before it. A recording with no non-zero
  frame at index >= 17, within frames 0..99 (1b), or that fails CI-IN conversion, is EXCLUDED and replaced by the next unused index from the 47th onward in the order of section 8 (so the pilot always has 20) (counted and
  reported; replacements never come from the scored 26).
- **Protocol:** two pools from that identical warmed state, one frame-pulse apart: the IMPULSED pool receives one real CI-IN frame drive for T_in ticks at
  frame 0, the BASE pool receives zero drive; both then receive zero drive for 64 frames. Same realization, same seed, no reset between. R = 20 impulses,
  **one per recording, 20 distinct unscored dev recordings** (R UNVERIFIED as sufficient; the build states the measured spread).
- **Quantity:** d(L) = fraction of pool units whose frame output (mean fired mask over that frame's T_in ticks, the value the readout sees) differs between the
  IMPULSED and BASE pool at frame lag L (L = 1 is the frame right after the impulse frame). Also logged per tick: units whose membrane or fired bit differs.
- **"Trace present" threshold, fixed here before data:** trace present at lag L iff d(L) >= **0.02** (at least ceil(0.02 N) units, 6 of 256 at N = 256) in at least 80% of the R impulses.
  Rationale: below ~6 units the difference is inside what one boundary spike can produce; UNVERIFIED as a calibrated floor, which is why the controls below must
  fire first.
- **L_IR** = the largest L <= 64 such that trace is present at every lag 1..L (consecutive). L_IR = 0 if trace is absent already at lag 1.
- **Driven impulse response (v5; the zero-drive reading cannot see sub-threshold charge that matters only when the next frame's drive arrives):** the identical
  protocol, except that after the impulse frame BOTH pools receive the SAME real drive, the frames that follow the impulse frame in the impulse recording (zero
  drive once the recording's frames end), out to 64 frames; d_driven(L) and L_IR_driven by the same 0.02 / 80% rule. **L_IR_eff = max(L_IR, L_IR_driven)** feeds
  section 5. The delay-line controls run in the driven form too, with the same expected sets (single {5}, tapped L_IR 5). The control drive is pinned: 25%-density random masks per frame, SeedSequence([404, case, i]) in production (case and i as in section 1b) (the probe used here has the same shape from default_rng(0), with impulse masks of density 0.5 likewise); the sub-threshold criterion below belongs to that drive, and the real-pool driven reading uses the impulse recording's own following frames. The probe ran that: with identical ongoing
  25%-density drive on bank A in both pools, **single delay 40 reads [5]; tapped reads [1, 2, 3, 4, 5]**. Sparse-impulse controls near the cut (exact unit counts):
  a 10-unit impulse (10 / 256 = 0.039) read present at lag 5 and a 4-unit impulse (0.0156) read absent, bracketing the 0.02 cut (arithmetic of the cut at 5.12 units; the 5-6 unit boundary itself is untested). **Sub-threshold control (v6; the driven reading must see what the zero-drive reading cannot):** bank A to B at weight 0.15 x threshold (8 delivery ticks sum to about 0.854 x threshold after decay), so an impulse alone cannot fire B: **registered pass criterion: the zero-drive reading == [] and the driven reading is non-empty with minimum lag >= 6**; read: zero-drive [], driven [6, 7, 8], the lags 7-8 being a cascade quoted as read, not asserted. Probe: PROBE OK on the f93f94f9 kernel (probe sha12 a26c4e8143dd at v8). Disclosed: the probe's 20 impulses are random draws on a deterministic kernel, so its 80% rule is exercised, not statistically informative.
- **Positive control (delay lines; own reads, because a lone delay at lag 5 has trace at lag 5 only and so reads L_IR = 0 under the consecutive definition):**
  two feed-forward harness banks, bank A (receives the impulse drive) to bank B (the read bank, no outgoing edges, no recurrence: a recurrent or self-edge
  delay line would re-fire and show trace at lags 5, 10, 15 ...). (i) **Single delay:** A to B identity edges, one delay of 40 ticks = frame lag **5**. Read:
  the set of lags with trace present (same 0.02 / 80% rule, over bank B's units) must be exactly {5}; lags 1-4 and 6-64 absent. (ii) **Tapped delay:** A to B
  identity edges at delays 8, 16, 24, 32, 40 ticks (frame lags 1-5). Read: the standard L_IR must be **5** and trace absent at every lag 6-64. If (i) or (ii)
  misses after the first CI-IN datum, POOL-IR is blind and nothing downstream is read (VOID by instrument); before it, the bug/pin rule of this section applies. Both are checked before the first CI-IN datum.
- **Code path for a delay longer than KernelLsmPool.DELAY = 1 (read at origin/main f93f94f9, `kernel_tick.py` and `recurrent_pool.py`):** DELAY is a class
  constant (`recurrent_pool.py` :580) and `KernelLsmPool._edges` returns `np.full(units * fan_in, self.DELAY)` (:613), so the real pool cannot carry a delay
  of 40. The delay representation is the `delay` array of `Synapses(pre, post, weight, delay, n_units, p_parts, frac_bits, max_delay)` (`kernel_tick.py` :153):
  bundles keyed (pre, partition, delay), per-partition rings of `max_delay + 1` slots, delays must be >= 1 and <= `max_delay` (`compile_bundles` :91 refuses
  otherwise), delivery at tick + delay (`_route` :237). So the controls run through a **harness-built `Synapses` with delay = 8..40 handed to `KernelTick`
  (:179) directly**, not through KernelLsmPool; subclassing KernelLsmPool to override DELAY is NOT used, because other pool code states "every delay is 1"
  (:846, :1170). **HARNESS PROBE (v4, extended in v5):** `D:\AI-project\lanes\tickets\G1C-RETEST\pool_ir_delay_probe.py` (sha12 a26c4e8143dd at v8; re-cited if edited), run 2026-11-10 against
  kernel_state.py and kernel_tick.py exported from origin/main f93f94f9 (`.venv-lake` python, -I). Bank A (units 0..255, driven through `tick(ext_q)`) to bank B (units
  256..511, read bank) by identity edges with the delays above, T_in = 8, decay 0.9, threshold 1.0, R = 20 impulses per case, 80% rule. Result: **(i) single delay 40
  reads lags exactly [5]; (ii) tapped delays 8-40 read lags [1, 2, 3, 4, 5], L_IR 5, absent at 6-64**; the red that fires: a recurrent self-edge on bank B reads
  lags 5..64 (more lags than {5}, asserted as a strict superset; v4 asserted only != [5]). The no-impulse twin reading 0 everywhere is a determinism check (zero by
  construction), not a red. **Still UNVERIFIED / owed to the build:** the probe uses synthetic random frames, not CI-IN drive; the production harness (a
  registered module with a red-first test, not a ticket-folder script) is built after this registration; **its sha; the kernel_state.py and kernel_tick.py shas; the probe sha; the live lambda, T_in, frac_bits (W = 17 holds for frac_bits <= 20: 2^-20 = 9.5e-7 exceeds the 6.0e-7 residue), units N, k, fan_in, pool seed, the D14 pool object's config hash (weights identity), recurrent_pool.py's sha, the D14 and CI-IN brain commits, and C; the numpy version, BLAS library and thread/CPU path (the known answers of section 5 hold on that setup and under the rounded argmax of 1b), the CI-IN converter sha and its 100-frame rule; W = 17 (checked), the red-first test id and result of the planted look-ahead case (the dependency-removed red must read MET on the planted case, SeedSequence([232, i]), i = 1..26, built with two leaks, the Carried path seeing frame t and the oracle's features seeing c_t itself, each of which must read MET, and NOT MET without it, which for the Carried leg is the production red of section 5 on TAG 222 with its registered re-run 2222 and for the oracle leg is the TAG 242 known-answer reading; red (a) is drawn (TAG 222, and 2222 if needed) BEFORE the A-section (its latest revision wherever the A-section is read) on the build's harness, section 2's step 3 reads that result on the pinned harness, and the re-run, if needed, is always taken before the A-section (no re-run is deferred past the first CI-IN datum); the A-section pins the planted-case MET and every TAG 222 / 2222 draw of red (a) taken BEFORE it, each with the sha it ran on (the pool-free known answers, namely the oracle's TAG 242 readings and the TAG 202 oracle control at L_plant 2..9 and Gate 1's positive control, are reproduced by the build before the A-section; the oracle readings are read again at Gate 2 at the measured L_plant); every Gate 2 red draw taken at step 3, after the A-section, is written to the evidence file as a GATE2-DRAW line (section 9) with its sha; every such draw, on any harness sha, counts toward the one-re-run rule of its own red (a bug fix after a MET does not reset it); after a first MET of a red on any sha the only further draw of that red is its re-run TAG; a harness fix to a new sha before the first CI-IN datum re-draws that red on the new sha with every earlier MET still counting toward its one re-run (a first MET on sha1 leaves only the re-run TAG on sha2); after the first CI-IN datum any harness change is VOID; the result on the pinned production sha is THE one result of that red carried to step 3, and a second MET is VOID), and the red-first tests of the pilot module (its output has exactly one field, SD_pilot; a planted SD_pilot above the cut halts before any scored pool output), the leakage finding with its judge (8(d)) and the bug-versus-pin judgement for any control miss, read by both reviewers before the acks, are pinned in an A-section appended to this PREREG after the harness is built and acked and BEFORE the first CI-IN datum (the Gate 1 read of scored recordings 1-13, or the first POOL-IR impulse); a
  harness change after data is VOID** (D-239 allows code after text, not after data). Procedure: the builder appends the A-section; the frozen text is LF-only (its byte length and sha12 are stated in the freeze post: a document cannot contain its own length) and the A-section binds to it by the sha12 of the frozen file's exact bytes, checked as the hash of the appended file's byte prefix; BOTH reviewers ack the A-section on its own sha; it is the only addition to this frozen text; an A-section may be revised BEFORE the first CI-IN datum (the Gate 1 read of scored recordings 1-13, or the first POOL-IR impulse) (each revision a new sha needing both acks) and never after. The A-section pins values, shas, test results and TWO recorded judgements (the leakage finding of section 8(d): manifest-checked clean, vacuous with the reason, or void, and who judged it; and, for any control miss, bug versus pinned-value cause) and never redefines a frame, a category or a rule. The impulse measurement on the real pool and the negative control below use
  KernelLsmPool unchanged.
- **The controls, W, the tick counts and the sub-threshold weight are registered for the pin (T_in, lambda) = (8, 0.9) ONLY (v15; replaces v14's recomputation rules).** The control delays 8..40 and 40 ticks, KT_i = 72,
  ticks = 800 and 7,200, W = 17 and the sub-threshold weight 0.15 are those values. A 12-cell grid test of the probe's controls by t1110-reviewer's opus (T_in in {1, 2, 4, 8} x lambda in {.5, .7, .9}, #10757, with the
  recomputation rules of v14) showed the single, tapped, driven, sparse and recurrent controls hold in all 12 cells, but the sub-threshold DRIVEN reading comes back empty at (4, .5), (8, .5) and (8, .7), and W would
  exceed the 100 frames at T_in 1 (133) and be tight at T_in 2 (67); so no generalisation is registered. The live (T_in, lambda) is UNVERIFIED until D14 lands; if the pinned live values differ from (8, 0.9), this
  PREREG is not run as written: a NEW version re-derives them before the A-section. Wherever this text says a fix is re-pinned by a revised A-section and no A-section exists yet, the fix is made and then pinned in the first A-section. A builder may fix only harness BUGS with the registered formulas, seeds, values and criteria unchanged (whether a miss is a bug or is caused by the pinned values is the second recorded A-section judgement, proposed by the builder and acked by both reviewers); a control miss caused by the
  pinned values needs a new version; a miss at harness-build time on the production seeds caused by a bug is fixed by the builder, the fix pinned by a revised A-section (new sha, both acks) while no CI-IN datum has been read, and after the first CI-IN datum it is a VOID (section 10). N may differ
  from 256: the cuts and the sparse counts scale with N (8b). The recurrent self-edge case is bank B self edges with delay 3 ticks and weight 1.0 (as the probe); the sub-threshold case is a single delay of 40 ticks; the control drive amplitude is rint(mask x threshold x 2^frac_bits) x 2 (twice threshold, so a driven unit fires every tick) with p_parts = 4, as the probe; the zero-drive and driven legs of case 7 share the same impulse masks (a production rule: the probe draws fresh masks per leg, so the probe does not support it); cases 5, 6 and 8 use the single 40-tick A-to-B delay as the probe, and case 8 adds self edges (delay 3, weight 1.0) on bank B.
- **Controls that can fire, and the attribution reading (v6).** (i) The no-impulse twin (an impulse of nothing) must read d(L) = 0 at every lag in every reading: a determinism check, zero by
  construction, VOID if not. (ii) **Leak-only attribution, never VOID and never decisive:** the same pool with recurrent weights zeroed is run in both forms and its L_IR and L_IR_driven are
  reported beside the full pool's; recurrent carry is attributed as the difference, not asserted. v5's bound "leak-only must read no greater than 1, else VOID" is withdrawn: zero-drive
  leak-only has no spikes after the impulse and reads 0 by construction, and driven leak-only can legitimately keep 0.9^16 = 0.185 of a threshold at lag 2, enough to flip units near threshold,
  so the bound had no derivation and a named cause that nothing tested.
- **Rule when no carry is measured (L_IR_eff = 0):** this is an EMPIRICAL null of POOL-IR at the 0.02 cut, NOT "structural": P8 amendment item 4 reserves structural for zero call sites, constant input or no synapses,
  and the pool has synapses. It is recorded with the d(L) and d_driven(L) curves and the passing controls, never VOID. Gate 2's plant, oracle and far red are NOT-RUN (no lag to plant), but **the dependency-removed red of
  section 5 STILL RUNS** (it needs no lag), so a PASS is never licensed without a harness-leak check. **The primary STILL RUNS** (it is the test; skipping it on an instrument that may not see the mechanism would
  be the fault P8 names): a primary PASS is reported with the disclosure "no frame-scale carry was measured"; an uncrossed cap is **INCONCLUSIVE-by-instrument** (Gate 2 unchecked), and this row OVERRIDES
  every other null wording (sections 9 and 10). Reported to D14 A8.2 (owner-wait exception, D-453 item 3) as a finding to weigh, not a verdict.

## 5. GATE 2: a reachable known positive inside the measured span, an oracle control, and a red that always runs
- **Lag convention (v6; fixes an off-by-one both reviewers found).** POOL-IR lag L means L frames after the impulse frame. The readout predicts c_t from phi_{t-1}, and Settled already builds phi_{t-1} from frame
  t-1 alone, so a plant at lag L_plant needs the pool to carry frame t - L_plant forward for L_plant - 1 frames: the CARRY lag is L_plant - 1. A lag-1 plant is fully visible to Settled (D about 0) and would VOID a
  working harness. Hence **L_plant = 1 + ceil(L_cap / 2)**, where **L_cap = min(L_IR_eff, 16)** (the cap keeps a chaotic-divergence reading in the driven form from pushing the plant to where few frames carry a
  dependency; L_plant <= 9; an author number, 8b), from section 4 only. UNVERIFIED that half is detectable, which the run itself answers. If L_IR_eff = 0, the plant, the oracle and the far red are NOT-RUN.
- **Plant (all choices fixed here, none after data):** 26 synthetic CI-IN-shaped recordings (SeedSequence([202, i]), i = 1..26; 100 frames; C channels as CI-IN). The first L_plant categories are uniform over 0..19;
  thereafter c_t = (c_{t - L_plant} + 1) mod 20 with probability 1; each frame carries 20 spikes on random channels of group c_t (all channels if the group is smaller). Instrument: the section 1b readout, Carried and
  Settled arms on the real pool, D per recording. **Plant MET iff the one-sided paired t of D over the 26 recordings exceeds t_crit(25) = 1.7081 (alpha .05, fixed sample, one evaluation, no looks; the SD = 0 rule of section 3 applies).**
- **Oracle control (v8; narrowed in v9).** On the same plant, a readout-only oracle x = [onehot_21(c_{t - L_plant}), 1] through the same ridge, scored against e1 on the plant (accuracy(oracle) - accuracy(e1), same t
  rule). It needs no pool and no arm, so it checks only the plant generator, the ridge and the scoring (a blind plant or readout harness), and it has a reachable red (on an iid plant of its own, SeedSequence([242, i]), i = 1..26, the oracle's features onehot(c_{t - L_plant}) at the measured L_plant, zero for t < L_plant as in e2, must read NOT MET against e1. On those REGISTERED seeds the reading is fixed for each L_plant, so it is a pool-free KNOWN-ANSWER test, not a chance draw: t1110-reviewer's reimplementation of the 1b readout reads NOT MET at every L_plant 2..9 (t = .232, .139, .307, .827, .000, -.096, -.676, -.269), and the harness build must reproduce these eight t values to three decimals under the rounded-argmax rule of 1b (a mismatch at three decimals is a harness defect even if every L reads NOT MET, and a MET at any L likewise); a defect found before the first CI-IN datum is explained and fixed, the fix re-pinned by a revised A-section, never re-drawn on fresh seeds; after the first CI-IN datum it is a VOID. Known answers registered the same way, each to three decimals: the oracle control on the TAG 202 plant reads t = 21.921, 23.400, 28.405, 55.511, 59.903, 56.334, 58.843, 46.968 at L_plant 2..9 (MET at every L), and Gate 1's positive control reads t = 15.167 (MET); Gate 1's own rule of section 3 (a control that fails to read MET makes Gate 1 NOT READ) stays for a failed reading, and a reading that is MET at a different t is a harness defect, because the same ridge serves the primary. The oracle reading has no re-run. It is read at Gate 2 when L_plant is known and is NOT-RUN at L_IR_eff = 0, where L_plant is undefined; the planted look-ahead test of section 4 has an oracle leg, whose reading without the leak is this known-answer reading) and reads MET almost surely in a working harness (its VOID-by-blind rate
  is about 0 there). **If the oracle does not read MET: VOID.** If the oracle reads MET and the plant (Carried - Settled) does NOT: Gate 2 is **NOT MET with its oracle valid**, which is NOT a VOID and is not proof the
  pool is weak either (a weak real carry that a 257-feature ridge cannot read from about 80 samples, or a fault on the pool or arm path, are both possible; the arm-path check is section 6's Settled red (ii)). The
  primary runs, a PASS is reported with that disclosure, and an uncrossed cap is INCONCLUSIVE-by-instrument (section 4's override).
- **Reachable reds (constructed inputs that must fail; same readout, arms, n = 26 and t rule).** (a) **Dependency-removed red, ALWAYS run (even when L_IR_eff = 0):** categories iid uniform, no dependency
  (SeedSequence([222, i])). It must read NOT MET. On iid targets a reset or window fault makes Settled equal Carried (D = 0, t = 0), so this red cannot catch those (section 6's Settled red does); the one leak it
  CAN catch is look-ahead or target leakage into the Carried path (phi_{t-1} seeing frame t), and a type-I draw (about .05). If it reads MET the harness leaks and every reading is VOID. The production harness owes a
  planted look-ahead case on which this red reads MET (red-first), or the red fails only by chance (P8). (b) **Far-lag red (when L_IR_eff >= 1):** the same plant at CARRY lag **L_red = L_IR_eff + max(8, L_IR_eff)**
  on the UNCAPPED measured value (plant lag L_red + 1; SeedSequence([212, i])); L_red is fixed by this formula, not searched. It runs only if POOL-IR measured the trace GONE at carry lag L_red and at every lag from
  L_red to 64 (in all four readings: warmed and zero-state starts, zero-drive and driven), stated as d(L) <= **1 / N** (one unit; 0.004 at N = 256) in at least 80% of the R impulses; otherwise (b) is NOT-RUN and the
  report says so (it never runs at L_IR_eff >= 33, where L_red exceeds 64). Trace present at 0.02 does not mean the trace is gone, so the margin is a measurement. (b) must read NOT MET; MET is a harness leak and
  VOIDs every reading. Disclosed: a large L_red leaves few dependent frames (L_IR_eff 30 gives plant lag 61 and 39 dependent frames), so (b) is weak there. Also disclosed: no positive control covers the cause 'real carry below the 1/N trace-gone cut', which cannot be separated from a harness leak; a MET of (b) is worded a leak for want of a better-tested cause.
- **Chance and re-runs.** Under a true null each red reads MET with probability about .05, so a VOID can be spurious: ONE re-run of a failed red on fresh seeds (TAG 2222 for (a), 2212 for (b)), registered here, is
  allowed; a second MET is VOID. Per red about .05 before the re-run and .0025 after (the re-run also means a real leak that reads MET once is caught only if it reads MET twice); with both reds running about .10 and .005, with only (a) running (L_IR_eff = 0 or (b) NOT-RUN) .05 and .0025; the oracle's iid reading adds no chance of a spurious VOID, being a known-answer test (above). Gate 1's red is
  separate (section 3). UNVERIFIED and not estimable before the production harness and CI-IN exist: the probability that the plant reads MET at L_plant 2-5 (the pool's carry at that lag is what POOL-IR measures);
  disclosed (#10565, opus run, not reproduced): at L_plant 2-3 Settled's accuracy is already well above chance, which shrinks D and the plant's power; the t is registered, not tuned.
- The red for the Settled arm is in section 6.

## 6. The arms, and the pinned Settled window
- **Carried:** never resets. **Settled:** resets before every percept, runs S_SETTLE = 64 uncounted ticks on the CURRENT percept's drive, then T_in = 8 counted
  ticks (`percept_drive`, form "settled"), so it holds nothing from earlier percepts.
- **Window pinned: window = 0 for both arms.** The code default is WINDOW = 256 and a CI-IN recording has 100 bins, so at the default the Settled arm would run
  as Carried for every percept and never reset, making the arms identical.
- **Red that Settled resets (constructed, must fail):** (i) with window = 256 on a 100-bin recording, Settled features must equal Carried features exactly;
  that planted configuration must be detected and REFUSE (the arms-identical check fires). (ii) with window = 0, Settled row i must equal an independent
  derivation (fresh KernelState, 64 settle ticks, T_in counted ticks on percept i only) and must differ from Carried in at least one row of a POOL-IR recording (never a scored recording, so the pilot ordering holds): (ii) is run on POOL-IR slots 1..20 in order and uses the FIRST slot on which the arms differ in at least one row (the independent derivation of (ii) is taken on that same slot); if the arms never differ on any of the 20, the red fails and the run is VOID (identical arms are the fault this red exists to catch). Failing either is VOID.
- **KP1 on the Settled arm (g5 B2):** Settled rebuilds the KernelTick each percept, so D14's KP1 rule TI == KT - 1 cannot hold over a window. Fixed here: Settled's
  reach is counted **per percept**, KT_i == 64 + 8 = 72 with TI restarting at each rebuild, summed over rebuilds. The Carried arm keeps KP1 as frozen.
- **Control that is not the method:** the Settled arm; the within-recording frame shuffle D_shuf (1b: Carried - Settled on shuffled frames, expected near 0 and
  below the primary); and the frame-shuffled stream of Gate 1's red. **Named test (v5):** the paired one-sided t of (D - D_shuf) over the recordings used, at alpha
  .05 against t_crit(n - 1) at the stopping n (SD = 0 rule of section 3); it is a reported-beside reading and DOES NOT overturn a PASS or a null. It only words the PASS: if met, the
  PASS reads "not within-frame order" (Schreiber and Schmitz 2000: never "not history"); if not met, the PASS is reported as "advantage not separable from
  within-frame order", still a PASS of the section 1 claim. (v4's sentence that a D not exceeding D_shuf "is not a carried-state effect" is withdrawn.) Section 10 carries the row.
- **Attribution (neuter per part, reported, never decisive):** Carried-NoRec (recurrent weights zeroed, leak only) vs Carried vs Settled separates recurrent
  carry from membrane leak; the 64 uncounted settle ticks are held fixed (they are the Settled arm's definition).

## 7. Primary, decision, reported beside
D per recording through the reference readout; one-sided paired t over recordings against the boundary of section 8 (SD of D = 0: t = 0 when the mean is 0, +/- infinity by sign otherwise, as in section 3); mean, one-sided lower bound and per-seed
up / down / tie reported against Delta. **Harm reading:** at the stopping look t < -t_crit(n - 1) (t_crit(25) = 1.7081 at n = 26; unadjusted, descriptive, never a stop) is a harm-direction reading on
carried state (the 10-03 sign; descriptive, not P8 item 4's measured harm), reported to D14 A8.2; the sequential boundaries below are benefit-only and not simulated for harm stops (UNVERIFIED). **The harm reading never changes the disposition** (the pool is an owner-drawn part; nothing is deleted by this PREREG): when it fires together with a null or an INCONCLUSIVE, the disposition stands and the harm reading is reported beside it to D14 A8.2. They do co-occur: simulated at the 10-03 effect -0.0074 and SD 0.0191, a null (mde_cap <= Delta) .284 and a harm reading .326 with the SD pilot (.53 and .61 without it).

## 8. Sample size (P1): sequential
- **Planning SD:** 0.0191 accuracy units, the paired SD of D on the 31 recordings of g1c (:471). **Accuracy units, not seconds** (the withdrawn draft's 1.728 s
  was a timing figure). UNVERIFIED on CI-IN; one pre-registered re-check at look 1 reports the observed SD but never changes the cap.
- **Deviation from seed v2 (PREREG-SEED.md :59, disclosed under P1):** the seed asks for a pilot SD measured on the NEW stream. The PLANNING SD here is the 10-03 SD (a different stream), because the draft is
  written before D14 and CI-IN land. v8 adds the pilot the seed asked for: an SD pilot on the 20 POOL-IR recordings of the CI-IN stream (the SD pilot bullet below), run before any pool output on a scored recording,
  which costs no further recordings. The look-1 re-check of the planning SD stays as a report, never changing the cap.
- **Fixed-sample target** at Delta = 0.0100, one-sided .05, power .8: **n = 24** (Monte Carlo on the t statistic, 200,000 paths; exact t-power would be
  confirmed by the build).
- **Looks (seed blocks = recordings):** 6, 13, 19, 26. **Alpha spending:** O'Brien-Fleming-type Lan-DeMets, one-sided total .05, spend(f) = 2[1 - Phi(1.96 /
  sqrt f)] with the one-sided z of **1.96** (2[1 - Phi(1.96)] = .05 at f = 1; the earlier text said 1.645, which spends .0999 total). Boundaries on the t statistic, **REGISTERED AS FINAL** (Monte Carlo calibrated, 200,000 paths; t1110-reviewer-b's read #10482 reproduced them; the build re-runs the
  simulation only as an assertion, false-positive rate .05 +/- .005 and power >= .80 over at least 100,000 paths per assertion with the seed pinned in the A-section (a small run could fail the tolerance by chance), and never changes these values; an independent 200,000-path calibration by t1110-reviewer's opus read gave 11.4 / 2.97 / 2.23 / 1.81, and both sets satisfy the assertions; a third, 400,000-path calibration by t1110-reviewer's opus read gave 11.17 / 3.00 / 2.23 / 1.79 with false-positive rate .0495 and power .811-.813, also acceptable; two further 200,000-path calibrations by t1110-reviewer's opus gave 10.97 / 3.02 / 2.23 / 1.795 and 9.58 / 2.99 / 2.24 / 1.80, false-positive rate .049-.050): look 1 (n 6) 9.12 (no practical stop); look 2 (n 13) 3.00; look 3 (n 19) 2.18; look 4 (n 26) 1.82.
- **Hard cap = 26**, the final look. The ratio 26 / 24 = 1.0833 is just that division, a derived number, not a sourced group-sequential inflation factor.
  Simulated (planned SD, 100,000 paths): power at the cap **0.813**, false-positive rate under the null
  **0.050**. Both must be re-run by the build before data on the sequential design WITHOUT the pilot, i.e. conditional on no STOP (.812 / .050); failing power >= .80 or false-positive .05 +/- .005 there voids the registration (the tolerance is .005, not an exact .05). The unconditional figures with the pilot are the table's below.
- **Futility (non-binding):** a futility stop is taken only at a look whose mde at the planning SD is at or below Delta. Mde by look (n 6, 13, 19, 26) =
  0.0194, 0.0132, 0.0109, **0.0093**: only look 4 qualifies (look 3's 0.0109 > 0.0100), so no early futility stop exists; the futility bound is EMPTY by P1's rule (look 4 is the cap, where a stop at t < 0 changes nothing). These futility mdes are the fixed-sample z approximation 2.487 x SD / sqrt(n), used ONLY for futility
  eligibility; the null decision uses mde_cap of the next bullet.
- **Outcome probabilities, every outcome included (v9; P1; builder Monte Carlo, 200,000 paths per cell, the registered boundaries, mde_cap from each path's OBSERVED SD, the SD pilot on 20 further draws with STOP
  if SD_pilot > 0.019052; the no-pilot figures at SD 0.0191 were independently reproduced by t1110-reviewer's and t1110-reviewer-b's opus reads, and the STOP column by theirs, #10623/#10621).**
  | planning/true SD of D | true effect | STOP (pilot) | PASS | null (mde_cap <= Delta) | INCONCLUSIVE | harm reading (no cross) | PASS given no STOP |
  |---|---|---|---|---|---|---|---|
  | 0.0150 | 0 | .043 | .047 | .884 | .026 | .048 | .049 |
  | 0.0150 | +0.0100 | .044 | .903 | .049 | .004 | .000 | .944 |
  | 0.0191 | 0 | .463 | .027 | .266 | .244 | .027 | .050 |
  | 0.0191 | +0.0100 (Delta) | .461 | .437 | .040 | .061 | .000 | .812 |
  | 0.0191 | -0.0074 (10-03) | .464 | .000 | .284 | .252 | .326 | .000 |
  | 0.0225 | 0 | .807 | .010 | .027 | .157 | .009 | .051 |
  | 0.0225 | +0.0100 | .804 | .136 | .006 | .055 | .000 | .692 |
  | 0.0225 | -0.0074 | .806 | .000 | .030 | .165 | .096 | .001 |
  | 0.0300 | 0 | .990 | .000 | .000 | .010 | .001 | .046 |
  | 0.0300 | +0.0100 | .990 | .005 | .000 | .005 | .000 | .487 |
  | 0.0300 | -0.0074 | .990 | .000 | .000 | .010 | .004 | .003 |
  The earlier figure "power .813 at SD 0.0191" holds only CONDITIONAL on not stopping (last column); unconditionally, inside this registration, PASS at SD 0.0191 and effect Delta is **.437**. The pilot bound is the SD
  at which the registered design is a coin flip, so at the planning SD itself STOP is .46: disclosed. A null (mde_cap <= Delta) is declared at a true effect Delta with probability .040 at SD 0.0191 (.073 without
  the pilot; the price of the mde_cap rule), disclosed. These probabilities carry no cause claim: a null is recorded at the measured scale whatever Gate 1 reads (section 9).
- **Binomial floor (v6 disclosure; P1).** A recording has 99 scored predictions, so if exactly one arm hits on a fraction q of frames the SD of per-recording D is at least sqrt(q / 99) if frames are independent (autocorrelation below zero would lower it): 0.0225 at q = .05,
  0.0318 at q = .10, above the planning 0.0191 (from a different stream of unknown unit size). The table shows the consequence: without a pilot the run would end INCONCLUSIVE at SD 0.0225 and no effect with probability .81 (.95 at SD 0.0300) after spending the scored recordings; with the pilot it STOPS instead with probability .807 (.990) before any pool output on a scored recording. The remedy is the pilot below.
- **SD pilot (v9; P1: the sample size is measured, not assumed).** After POOL-IR, Gate 2 and the Settled red, and BEFORE any pool output on a scored recording (Gate 1, a stream-only reading, has already read scored
  recordings 1-13 and stays read if the run stops), Carried and Settled are run on the 20 POOL-IR recordings (unscored for the primary; their D never enters it). **The pilot code outputs ONLY SD_pilot**, the paired SD
  of D over the 20; the pilot's mean D is not recorded or read (sealed), so Delta and every rule cannot drift on it. **If SD_pilot > 0.019052** (the SD at which mde_cap = Delta, below; the exact value is 0.019053 to six places, 0.0190530 with t_.80(25) at full precision and 0.0190532 with 0.8562; 0.019052 is below both, so a borderline SD stops rather than runs), the registered cap of 26 cannot
  establish a null, so the run STOPS: a NEW PREREG (not an A-section: an A-section cannot change n, looks or boundaries, pins values, shas, results and two recorded judgements only and may be revised only before the first CI-IN datum, section 4) re-registers
  with **n = the smallest n for which mde_cap(SD_up) <= Delta under the same four-look Lan-DeMets O'Brien-Fleming design** (z 1.96, looks at ceil(6/26 n), ceil(13/26 n), ceil(19/26 n), n; SD_up = SD_pilot x sqrt(19 / chi2_.20(19)) = 1.177 x SD_pilot, the 80% one-sided upper confidence bound on the SD (chi2_.20(19) = 13.716), because the plain SD_pilot would put the new design at a coin flip again; mde_cap = (b_final + t_.80(n - 1)) x SD_up / sqrt(n); b_final from a 200,000-path calibration fixed and registered final in that PREREG after its own review, since the calibrations differ at look 1; no second pilot is run). n is found by search: start with b_4 = 1.82, calibrate b_final at that n, re-check mde_cap(SD_up) <= Delta, iterate until n is stable (Monte Carlo noise can move n by one; the larger n is taken); an n above the supply of 1,741 unlisted recordings less replacements is a STOP into yet another new PREREG (it does not bind: n is about 144 to 158 at SD_pilot .040, depending on b_final). The chi-square bound assumes a normal D; D is a difference of discrete accuracies, which is disclosed. The new PREREG re-derives exactly: n, the looks, the boundaries, the SD cut, t_crit(n - 1), t_.80(n - 1), the extra scored recordings (the next ones from the 47th onward in crc32 order, after POOL-IR and scored replacements), and the outcome table; it keeps every other number, pin and rule (Delta, delta_G1, the readout, the controls, the Gate 2 plant n = 26, which is fixed and does not follow a new cap), and reuses POOL-IR's L_IR_eff and Gate 2's results because they do not depend on n (re-executed in the new PREREG if any pin changed; its red draws start with their own registered TAGs and re-runs and inherit no count: within one PREREG a bug fix never resets a count, a new PREREG starts its own). SD_pilot exactly at
  the bound runs. An SD from 20 recordings has about 16% relative error, a disclosed noise, not corrected. The planning SD 0.0191 is itself above the cut, so at the planning SD the registered design cannot establish a null and the pilot is a coin flip there (STOP .46); the pilot cell is therefore a real owner decision (with the pilot ON, unconditional PASS power at Delta is .437). The owner may veto the pilot at freeze (8b); the default is the pilot ON.
- **An uncrossed cap is NOT a null by itself (the futility bound is empty, above).** It reports its mde (observed SD and planning SD); P8 item 4 decides: a null only if
  **SD_obs <= 0.019052, else INCONCLUSIVE** (the operative rule: it is mde_cap <= Delta with the cut rounded down, so a borderline SD is INCONCLUSIVE, never a null), where mde_cap = (b_4 + t_.80(25)) x SD_obs / sqrt(26) = (1.82 + 0.8562) x SD_obs / 5.099, b_4 the final boundary, SD_obs the
  paired SD of D over the recordings used (the OBSERVED SD decides; the planning-SD value is reported beside). At the planning SD 0.0191 mde_cap = **0.01002**, above Delta
  0.0100 by 0.00002, so a null at the cap needs SD_obs <= 0.019052; otherwise INCONCLUSIVE. This is deliberately conservative and is disclosed rather than tuned. It stops only at a look, on a written boundary; seeds added after an unregistered look void the reading. The rule "one pre-registered run, its null is FINAL" from the withdrawn draft is dropped.
- **Recording supply, NAMED (v4):** the dev pool is the SHD train file `data/SHD/shd_train.h5` speakers **10 and 11** = **1,787 recordings** (789 + 998), the dev split as CI1 PREREG fixes it (dev_ids_sha **a1faaff3475c**, recomputed 2026-11-10 read-only: sha256 of the ascending int64 file indices of speakers 10 and 11, first 12 hex = a1faaff3475c, matching CI1). Order: sort those 1,787 indices by (zlib.crc32(b'g1c-new-v4:<index>'), index) ascending. **POOL-IR = the first 20; scored recordings = the next 26 in that order (scored block k = the k-th); Gate 1's n = 13 are the first 13 of these 26 (scored blocks 1-13); replacements for any excluded recording = the 47th onward, used in order of occurrence.** A scored recording that fails CI-IN conversion, or has no non-zero frame at index >= 17 within frames 0..99, is EXCLUDED before any D is computed and replaced by the next unused index from the 47th onward (counted and reported). **A replacement occupies the SLOT of the recording it replaces** (POOL-IR slot j or scored block k), so Gate 1's n = 13 and each look's block stay the first 13 / 6 / 13 / 19 / 26 slots. Resulting lists (file indices): POOL-IR [7942, 4256, 3608, 7317, 5861, 2389, 306, 6292, 3708, 6275, 1072, 6075, 32, 1676, 2737, 6471, 6496, 2189, 106, 4156] (list sha12 **60b7a0f4fc1a**, sha256 of the int64 little-endian bytes, first 12 hex); scored [6092, 3508, 3251, 402, 3408, 6192, 7117, 7513, 3655, 1776, 5269, 5034, 1795, 7517, 3008, 6592, 6728, 2633, 2885, 5534, 36, 6071, 5938, 3355, 1823, 7417] (list sha12 **a43eb1bc2c41**). Disjoint (checked); 46 >= 46 so the supply line is met on the file as counted. Speaker mix: POOL-IR 6 of speaker 10 and 14 of speaker 11; scored 14 and 12. The crc32 order is a fixed hash, not a stratified draw, so class balance is whatever it is (POOL-IR 20 labels span 11 distinct classes; scored 26 span 13), disclosed rather than tuned. Every listed recording has non-zero spikes in 10 ms bin 17 (POOL-IR 12 to 393, scored 4 to 460 spikes; read 2026-11-10 from shd_train.h5 spike times with floor(t / 0.01)), so under the impulse rule (index >= 17) the first candidate frame is used; the CI-IN binning itself is UNVERIFIED (CI-IN does not exist yet), so this check is repeated by the build on real CI-IN frames.
- **Consequences for the other dev users, disclosed:** (a) these 46 are spent for G1C-NEW; CI1 v1 (PREREG-DRAFT, dev reported-only) must exclude the 46 file indices or disclose the overlap; the orchestrator rules (D-467, #10468) that this is carried as an owed A-section on CI1 (A-SECTIONS-OWED) and is NOT a precondition of this freeze; if CI1 v1 freezes without it the overlap stays disclosed here. Per reviewer #10486 shd_test.h5 also holds speakers 10 and 11 (not re-read here); this PREREG reads shd_train.h5 only, so dev/test separation rests on the file boundary. (b) the default ear `models/eprop_shd.pt` saw speakers 10 and 11 (D-358, CI1 PREREG): G1C-NEW uses the CI-IN raw-frame stream and the reference readout, no pretrained ear, so no future-label contamination enters; if the build finds any ear weights in the path the registration is void. (c) which of the 1,787 recordings maps to a CI-IN recording is UNVERIFIED until CI-IN lands (one SHD sample = one CI-IN recording is assumed). (d) UNVERIFIED leakage chain: if D14's pool or the CI-IN brain was trained or tuned on any of the 46 listed recordings, the registration is void. The build checks by comparing the 46 file indices with the recording ids in D14's and CI-IN's training manifests, and states the result before any datum; UNVERIFIED that such manifests exist; if the pool or brain was trained or tuned on data and no manifest exists, the check cannot be run and the registration is void; if neither was trained or tuned on any recording, the check is recorded as vacuous. D14's selection of lambda and T_in counts as tuning, so 'vacuous' applies only if neither was trained or tuned on any recording at all, selection included; the judgement is made in the A-section (pre-data, acked by both reviewers) by the orchestrator, reading the D14 and CI-IN records that exist by then, and repeated at the A-section ack; if the records the check needs do not exist then, the check cannot be run and the registration is void.

## 8b. The author-chosen numbers, each with its reason (v5)
Every number and definition below is the author's, not derived from data; each has its reason and what would overturn it; none is tuned on data. (v4 said "five numbers"
and listed six rows; this is the full list.)
| Number or choice | Value | Reason | Overturn / owner |
|---|---|---|---|
| Delta | 0.0100 | One accuracy point, chosen as the smallest effect of interest (a size, not a detection threshold); it sits just above the 10-03 mde 0.0088 (S = 31), a coincidence of scale, not a derivation; the 10-03 observed effect was -0.0074, so the claim is a reversal of sign. Not derivable: no cost model maps accuracy to value here. | Owner veto; a power change re-simulates section 8. |
| delta_G1 | 0.0100 | Equal in size to Delta by choice so the gates read at one resolution; no mapping claimed; it only decides whether a Gate 1 NOT MET is reported as detected-at-size or underpowered. | Owner veto. |
| Trace threshold | d(L) >= 0.02 in >= 80% of R | 0.02 x 256 = 5.12, i.e. >= 6 units: below ceil(0.02 N) units (6 at N = 256, 3 at N = 101) one boundary spike can change a frame mean. The 80% is the repo's usual majority-of-runs bar; neither is derived. Bracketed by the probe's sparse controls (10 units present, 4 absent). | The cut is never moved after data; if d(L) hugs it, the curve is recorded. |
| Trace-gone cut | d(L_red) <= 1 / N | The smallest non-zero difference the quantity can take (one unit; 0.004 at N = 256). | same |
| R | 20 | An author choice with no derivation (a round count of impulses; the 46-recording supply was sized from it, not it from the supply); 80% of 20 is 16 impulses. The build states the measured spread; any lag decided by a 1-impulse change is reported. | Owner may order R = 40 (supply 66), which changes the lists, the pilot's df and the STOP table and therefore needs a new version of this PREREG. |
| W | 17 | DERIVED in section 4 from the rule W x T_in >= 14 / \|ln lambda\| (132.9 ticks, 17 x 8 = 136); the factor 14 is itself an author choice: e^-14 = 8.3e-7 sits 18x below one fixed-point step 2^-16. | Fixed for (T_in, lambda) = (8, 0.9); any other pin is a new version (section 4). |
| Warm-up agreement | 1 frame | Warmed vs zero-state L_IR within one frame, zero-drive and driven compared separately; a tolerance, not derived. | Enters through L_IR_eff's maximum and the trace-gone check. |
| Span | 64 frames | Twice the 32 of v2 so Gate 2's red has headroom beyond L_IR. | Owner veto. |
| L_plant, L_red | 1 + ceil(L_cap / 2) with L_cap = min(L_IR_eff, 16) (carry lag ceil(L_cap / 2)); far-red carry lag L_IR_eff + max(8, L_IR_eff) on the UNCAPPED measured value, not run if above 64, plant lag one more | Plant inside the span, not at the edge; red far enough that trace can be shown gone. | Not moved after data. |
| Category map | 20 channel groups + silent | Deterministic, label-free frame summary (1b). | Owner veto before freeze. |
| Shuffles and synthetic n | K = 4; Gate 1 control 13, Gate 2 plant 26 | K as g1c's; n equal to the real Gate 1 and to the registered cap of 26 at this PREREG; they stay 13 and 26 in a re-registration (Gate 2's results are reused). | Owner veto. |
| Looks | n = 6, 13, 19, 26 | Seed-v2 shape; boundaries registered final in section 8. | Re-simulation before any datum. |
| Plant-lag cap | L_cap = min(L_IR_eff, 16) | A chaotic-divergence reading in the driven form could push the plant lag to 33 or more, leaving few dependent frames; an author number. | Owner veto. |
| SD pilot | on; 20 POOL-IR recordings; stop if SD_pilot > 0.019052 | Spends no pool output on a scored recording on a design the pilot shows cannot decide (section 8). | Owner veto. |
| Cut scaling | fractions of units | the trace cut is the fixed fraction 0.02 (unit count ceil(0.02 N) = 6 at N = 256); the trace-gone cut is 1 / N (one unit; 0.004 at N = 256). The A-section pins N and states both counts and the sparse-control counts (10/256 and 4/256 of N, rounded); the 6-of-256 and 1-of-256 wordings in section 4 are the N = 256 counts. | The build states the rescaled counts before data. |
| Literal seeds | TAGs 101, 202, 212/2212, 222/2222, 232, 242, 303, 313/1313, 404, 505 | Arbitrary distinct labels, fixed before data. | None. |
| Refit period, ridge penalty | 20, 1.0 | Inherited from G1B 2.2's reference readout, a fixed estimator setting. | Not changed. |

Owner windows (v11): every owner-veto or option cell in this table (Delta, delta_G1, Span, the category map, K and the synthetic n, R = 20 versus 40, the SD pilot, the plant-lag cap) closes at freeze, and the stated default stands for every cell without an owner reply; the freeze post records whether any owner reply exists. The freeze record owes a field citing the orchestrator's D-row for the freeze order, which also acknowledges the registered red re-draw rule of section 4 (re-draw on a fixed sha with every earlier MET counting; carrying a NOT MET over was not adopted; this is part of the freeze D-row, not a second precondition). **The P4d / live-path ruling of section 9 is the ONLY precondition of the freeze (its items (d), (f), a keep-live (c) and an (e) that accepts red commits need an owner answer or a landed amendment before freeze; the owner cells are not preconditions: the stated defaults stand without an owner reply; the leakage judgement is made in the A-section, section 4).**

## 9. What a null means: its scale axis, named in advance (this section is the NULL-RECORD format; section 0 points here)
- **Every null writes one NULL-RECORD (P8 amendment item 1 and its owner-drawn-P4d-part clause).** A null is a cap uncrossed with SD_obs <= 0.019052 (section 8) with no override row. The line goes into a file the
  gate scans, `specs/022-unified-brain-arc/evidence/g1c-new-carried-state.md` (null_scale_gate.py reads only `specs/**/evidence/*.md` and `docs/*.md`; a copy under lanes/tickets is not checked), in the gate's
  literal form (src/snn_data_lake/gates/null_scale_gate.py parse_null and _check_retest_ref, read at origin/main f93f94f9). The gate refuses an unknown key BEFORE retest=, and a tail after retest=PENDING reds R-FIELD
  (only a REF value folds a tail into itself), so nothing is appended; the other values go on a SEPARATE line. **In the evidence file the NULL-RECORD, the RETEST-RECORD and the rewritten REF line are each written BARE, on their own line, with no backticks, code fence, emphasis or blockquote marker, no trailing period and no tail**; after writing, the build checks that the gate reads exactly one NULL-RECORD (and, after the rewrite, that the REF line and its RETEST-RECORD resolve)
  (the gate's RECORD_RE does not match a backticked line and silently skips it; a fenced line is an example, never a record). The form, shown here in backticks only because this file is not in gate scope:
  `NULL-RECORD: g1c-new-carried-state | units=<N> | ticks=800 | seeds=1 | mde=<mde_cap at the observed SD, a number> | retest=PENDING since <sha>`
  followed by `NULL-DETAIL: recordings used = n (<= 26); planning-SD mde 0.01002; L_IR, L_IR_driven, L_IR_eff; SD_pilot; start_state; Gate 1 reading as reported (section 3); the harm reading (fired or not); Carried
  ticks per recording 800, Settled 72 ticks per percept x 100 = 7,200`. units = the pool's N (256 from g1c; the live value is pinned, section 4); ticks counts the Carried arm only (the re-test axis is units); seeds = 1
  (one realization); mde = mde_cap, computed with the final boundary b_4 = 1.82, not t_.95(25) = 1.708: conservative and different from P8 item 1's fixed-sample definition, disclosed.
- **The retest value and the P4d / live-path ruling (v13; a FREEZE PRECONDITION).** The gate-legal values for a fresh null are REF:<path>#<method> (needs a RETEST-RECORD for the method with of= pointing
  back: it exists only after a 10x re-test has run, so it cannot be written green now, and the triage file is P8 item 5's one-time retroactive list), `PENDING since <sha>`, `STRUCTURAL: <reason>` (false here:
  the pool has synapses) and `NOT-NEEDED: harm <reason>`. **A null writes PENDING whether or not the harm reading fired; NOT-NEEDED: harm is NEVER written** (under P8 item 4 it licenses deletion without a
  re-test, contradicting the owner-drawn-part rule); the harm reading goes on the NULL-DETAIL line. **The since sha is the arc's base commit on origin/main**: a 40-hex ancestor of the commit that lands the
  record that does NOT yet hold it, AT OR AFTER the newest closing-record commit that the landing commit descends from (a since before that reds R-EXPIRED at once; a commit cannot contain its own sha, and a
  since that postdates its own PENDING record reds as a forward edit, POLICIES P8 Mechanization paragraph). **A re-replay moves the base, so the since is re-pinned to the new base at every re-replay (a pre-push action; the one rewrite of the null line after landing is PENDING-to-REF)** (or no closing record followed by a non-merge commit lies between since and HEAD, the way the gate counts; when 'the arc's base commit' and 'at or after the newest closing-record commit' conflict, the lower bound wins), and `null_scale_gate --assert` is green before the push. **No dormancy EXEMPT row is written** while recurrent_pool stays reachable: the dormancy gate's stale-EXEMPT assert fails a
  row keyed to a reachable module and its phantom-row check fails a key that names no brain module, so no EXEMPT row can pass. The item-3 clock runs from the record alone: the gate reds from the first non-merge
  commit after the next commit that closes the arc (the certification commit whose subject says closing), and clears only when the null line itself is rewritten from PENDING to retest=REF:<evidence path>#g1c-new-carried-state (the rewrite is pre-authorised here as the last step of the re-test route), after a 10 x N unit re-test (2,560 at N = 256) has been recorded in the same evidence file as `RETEST-RECORD: g1c-new-carried-state | axis=units | units=<integer >= 10 x N> | result=<null or charges> | of=specs/022-unified-brain-arc/evidence/g1c-new-carried-state.md` (the gate requires axis, a result of null or charges, and of= equal to the NULL-RECORD's own repo path), after which the null line reads retest=REF:specs/022-unified-brain-arc/evidence/g1c-new-carried-state.md#g1c-new-carried-state (the REF path is the in-scope file that holds the RETEST-RECORD); a RETEST-RECORD alone does not clear the red, because the gate reads one only for a REF value. Until the rewrite lands every commit after the closing record is red, so next-arc pushes are blocked under 'assert green before push'; or a landed
  amendment says otherwise. **The ruling (the orchestrator's or owner's, or a landed gate or policy amendment for owner-drawn parts) is recorded in the freeze D-row BEFORE the freeze and states: (a) who decided;
  (b) that the null line stays retest=PENDING since <arc base> until the PENDING-to-REF rewrite above or an amendment; (c) the nulled implementation, KernelLsmPool's carried-form default (a form= default), and its live-path status, including callers that pass
  form=carried explicitly (as read by the reviewers at f93f94f9, NOT exhaustive: the ruling owes a grep of the repo at the freeze sha that finds every construction site of KernelLsmPool, LsmPool, make_pool, _hosted and _float_twin and every use of the carried form (the quoted literal, a form variable, FIT_FORMS, PD_POOL_MODES, carried_form), records the command it used (the reviewers' runs at f93f94f9, 49 hits in 7 files for one pattern and 131 hits in 10 files for another, are examples, not a registered command), names every hit and classifies each as one of (i) explicit carried callers (instruments/g5_readout_cells.py PD_POOL_MODES and its users g5_part_d_cells.py and readout/posed_problem.py, pool_selection.py, and calls inside recurrent_pool.py), (ii) the carried defaults (LsmPool, make_pool, _FloatTwin, _float_twin, _hosted, KernelLsmPool, check_r_b5_persistence(carried_form='carried')) and (iii) callers that take the default with no form argument, which a default change DOES reach and an explicit-callers-only status would take off the default (memory_diagnostic.py :1777, pool_selection.py :409 and :774/:790, recurrent_pool.py :1265 _float_twin and :1797 / :1816), and (iv) variable-form callers (the form is passed as a variable: carried_state_controls.py, carried_state_stages.py and carried_state_campaign.py reach the pool through pool_selection specs; carried_state_report.py; memory_diagnostic.py :898; recurrent_pool.py calls with a form variable), explicit non-carried callers (recurrent_pool.py :1019 'settled', :1798 and pool_selection.py :775 'reset'), and comment or non-pool hits, each listed with its disposition); explicit carried callers (i) are not taken off by a default change, while default-takers (iii) are reached by it; (d) that no EXEMPT row is written; (e) how the next-arc red is met (a 10 x N re-test in the next arc, or the amendment), whether red intermediate commits are accepted for the re-test's own PREREG and harness commits (every next-arc commit is red from the first non-merge commit after the closing record, which breaks one-change-per-commit-with-full-gate-green) or those commits land before the closing record, and what a re-test with result=charges does to the pool (P8 item 2: a scale-dependent finding goes with the wire disposition); and
  (f) that section 7's pre-registered harm reading is descriptive for an owner-drawn part (P8 item 4's harm clause would otherwise license deletion without a re-test). It decides only what happens after a null,
  never the record line (the one allowed rewrite is the PENDING-to-REF step above): a ruling that needs a different line or a different disposition (for example against (d), which section 9's record rules presuppose, or against (f), which section 7 and the harm row presuppose) requires a new version of this PREREG before freeze. Items (d) and (f) depart from POLICIES (P8 item 3's literal dormancy EXEMPT entry; P8 item 4's harm clause) and POLICIES outranks any ruling, so they need the OWNER or a landed amendment; (a) and (b) may be the orchestrator's, and (c) and (e) too only on their in-policy branches ((c) takes the carried form off every live path, P8 item 3 'leaves every live path at once' and P4d 'implementation is reverted'; (e) lands the re-test, its RETEST-RECORD and the PENDING-to-REF rewrite before this arc's closing record (e1), or makes that rewrite the first non-merge commit after the closing record (e2); every non-merge commit after the closing record whose tree still has PENDING is red whatever the since says); a (c) that keeps the carried form live, and an (e) that accepts red intermediate commits (it breaks one-change-per-commit-with-full-gate-green), need the OWNER or a landed amendment like (d) and (f). 'Every live path' means a call path from dormancy_gate's live roots (_LIVE_ROOTS, _ENTRYPOINTS, _external_roots) at the ruling's sha, or from D14's pool construction, that builds a pool with form=carried, explicitly or by default, judged per grep hit; module reachability is necessary, not sufficient (recurrent_pool is reachable through engine.brain -> growth_loop -> inseparable_mapping -> carried_state_campaign -> recurrent_pool, and a default change never cuts that import chain).** The evidence file never uses the gate's STATEMENT_RE, which is
  `(delet(ed|ion|e|ing|es)|retir(ed|e|ing|es)|remov(ed|e|es|ing|al)) on (its|a|the|their) (own )?null` case-insensitively: every listed verb form followed by "on a null", "on the null", "on its null", "on its own
  null", "on their null" or "on their own null" (also "on a own null" and "on the own null"; there is no word boundary, so "undeleted on a null" and "on the null-scale" match too; it matches per paragraph after stripping asterisks, underscores and backticks, so a phrase split across lines matches, and it reds R-UNRECORDED in any heading section that has no NULL-RECORD; never copy these example strings into the evidence file).
- **Every other terminal disposition writes one RUN-RECORD line** (prefix RUN-RECORD, never NULL-RECORD, so the gate's parser does not read it as a null; P8 item 4: INCONCLUSIVE is not a null):
  `RUN-RECORD: <disposition> | <the NULL-DETAIL fields>` for a plain INCONCLUSIVE, an INCONCLUSIVE-by-instrument (an override row), the pilot STOP, a pre-datum refusal (any refusal reason of the A-section row of section 10), a PASS and a VOID, in the same evidence file; several of these conditions at once write ONE RUN-RECORD naming all. An L_IR_eff = 0 POOL-IR
  measurement is NOT a record of its own: it is the field `pool_ir=0` on the one terminal record of the run.
- **Sample-size section (v22).** The evidence file carries a 'Sample size (P1)' section reproducing this PREREG's section 8 fields (planning SD, effect and mde, the fixed-sample target n, looks and alpha spending, the futility bound, the hard cap). sample_size_gate treats ANY specs/**/evidence/*.md that says pre-?regist or prereg (a STOP RUN-RECORD saying a new PREREG is needed triggers it) as a pre-registration, and a heading alone fails R-FIELD: the section must contain all seven field words (SD, effect or mde, target, look(s), spending or O'Brien or Pocock, futility, cap) as bare words (identifiers such as SD_obs, SD_pilot or mde_cap do not match the gate's word-boundary patterns; 'standard deviation' also counts), as read by t1110-reviewer and t1110-reviewer-b at f93f94f9; the ruling's grep step also re-reads the gate at the freeze sha.
- **Gate 2 draws (v20).** Every red draw (red (a) TAG 222 / 2222, red (b) TAG 212 / 2212; the oracle's TAG 242 known-answer reading, the TAG 202 control and Gate 1's control are written the same way) is written as one line `GATE2-DRAW: <red: red-a, red-b, oracle (TAG 242), oracle-control (TAG 202), gate1-control (TAG 101) or gate1-red> | tag=<TAG> | sha=<harness sha12> | L=<plant lag of that draw, or n/a> | reading=<MET or NOT MET> | t=<value>` in the same evidence file; its prefix is neither NULL-RECORD nor RETEST-RECORD, so the gate's RECORD_RE does not read it (written bare, like the other lines); draws taken before the A-section are pinned there in the same form (red-a's lines, re-run included, all predate the A-section and are copied here at step 3; Gate 1's red, TAG 313 / 1313, writes the same form with <red> = gate1-red). The one-re-run rule is audited from these lines.
- **Scale axes (a null names both).** The re-test axis (P8 item 2) is **pool units** (a 10x re-test = 10 x N units, 2,560 at N = 256); the second named axis is the stream (recordings, n <= 26, and frames per recording, 100). Gate 1
  cannot tell a pool-null from a stream-null (it is underpowered and biased, section 3), so this PREREG makes **no cause claim** ("pool-null" or "stream-null") from any null; stream length is not a carry-span axis
  (D-446). lambda and T_in are D14's selected parameters, not scaled here. POOL-IR's L_IR and L_IR_driven are reported beside every null as the measured carry span in ticks.
- **Precedence.** The L_IR_eff = 0 row and the Gate 2 NOT MET (oracle valid) row of section 10 make an uncrossed cap INCONCLUSIVE-by-instrument; they override the null rows and write a RUN-RECORD, not a NULL-RECORD; any VOID row overrides 'primary RUNS' (a VOID ends the run, section 2).
- **What a null does to the pool (P4d, POLICIES at f93f94f9: the implementation "is reverted, it is not claimed, and the owner decides").** What a null refuses is the claim that carried state helps: the
  carried-form default, a form= parameter of KernelLsmPool (recurrent_pool.py, as read by both reviewers). form='carried' is ALREADY the default at f93f94f9, so there is no earlier settled default to revert to,
  and what P4d's "reverted" means for a parameter default (a changed default or an explicit-callers-only status; leaving it live departs from P4d and P8 item 3 and needs the owner) is a decision the freeze D-row ruling records in (c) and (e); this PREREG does not assert
  it. The pool and its forms stay in the code; the owner decides on the evidence via D14 A8.2. This PREREG deletes nothing. An L_IR_eff = 0 result is an EMPIRICAL null of POOL-IR (section 4), not structural. This
  PREREG file lives under lanes/tickets, outside the gate's scope; the evidence file above carries the literal records.

## 10. Dispositions at a glance
| Outcome | Record |
|---|---|
| Gate 1's positive control fails, or its red reads MET twice (one re-run allowed) | Gate 1 NOT READ (reported beside only; the deciding reading of Gate 1's control is the pinned re-read before the Gate 1 read of scored recordings 1-13, section 2: a NOT MET there is NOT READ, a MET at a t other than 15.167 is a harness defect; earlier build-time readings are diagnostics); everything else still runs |
| After the first CI-IN datum, a POOL-IR delay-line control (single, tapped, driven, sparse or sub-threshold) misses (before it, a miss from a bug is fixed by the builder, the fix pinned by a revised A-section with a new sha and both acks, and one caused by the pinned values is the refusal row below), or the recurrent self-edge red (case 8) does not read a strict superset of {5}, or the no-impulse twin reads non-zero | VOID by instrument; nothing downstream is read; RUN-RECORD |
| Warmed and zero-state L_IR differ by more than 1 frame | field start_state=dependent on NULL-DETAIL (a null) or on the RUN-RECORD, never on the NULL-RECORD line; L_IR_eff takes the larger of the four readings; not VOID |
| SD_pilot > 0.019052 | STOP before any pool output on a scored recording; a NEW PREREG with n from SD_up (section 8); the pilot's mean D is sealed; RUN-RECORD |
| L_IR_eff = 0 (controls valid) | field pool_ir=0 on the terminal record; plant, oracle and far red NOT-RUN, dependency-removed red RUNS (Carried - Settled reading only); primary RUNS; PASS reported with the no-carry disclosure; an uncrossed cap = INCONCLUSIVE-by-instrument (overrides the null rows; RUN-RECORD) |
| Gate 2 oracle control does not read MET | VOID by instrument (harness blind); RUN-RECORD |
| Gate 2 plant NOT MET, oracle MET | NOT MET with oracle valid: not a VOID, not proof the pool is weak; primary RUNS; PASS reported with the disclosure; an uncrossed cap = INCONCLUSIVE-by-instrument (overrides the null rows; RUN-RECORD) |
| A pool-free known-answer test (the oracle's TAG 242 readings, the TAG 202 oracle control, or Gate 1's positive control) does not reproduce its registered t values (TAG 242: all NOT MET; the TAG 202 control: all MET; Gate 1's control: a MET at a t other than 15.167 is the defect, while a control that does not read MET is Gate 1 NOT READ under the row 'Gate 1's positive control fails'); a mismatch caused by the numpy/BLAS/thread setup is also this row (re-pin a setup that reproduces it; if none reproduces it, the refusal row applies) | before the first CI-IN datum: a harness defect, fixed and re-pinned by a revised A-section, no record; after it: VOID + RUN-RECORD |
| A Gate 2 red (dependency-removed, or far-lag when it runs) reads MET twice (one re-run allowed each), or the Settled red fails | VOID by instrument; RUN-RECORD |
| Primary crosses at a look | PASS (claim scoped as section 1); D - D_shuf test words it (section 6), never overturns it; RUN-RECORD |
| Cap uncrossed, SD_obs <= 0.019052 at n = 26, no override row | null at the named scales (section 9): NULL-RECORD (retest=PENDING since <sha>) + NULL-DETAIL; no cause claim |
| Cap uncrossed, SD_obs > 0.019052 | INCONCLUSIVE (RUN-RECORD; INCONCLUSIVE-by-instrument when an override row applies) |
| Harm reading at the stopping look (t < -t_crit(n - 1)) | reported beside the disposition to D14 A8.2; never changes it |
| The live pinned (T_in, lambda) differs from (8, 0.9), or frac_bits > 20, or N < 101, or a POOL-IR control miss is judged caused by the pinned values (not a bug; Gate 1's pool-free control is the Gate 1 row's), when the A-section is built | not run as written; the A-section is refused; a NEW version of this PREREG re-derives the controls and W; RUN-RECORD with the refusal reason (no datum has been taken, but the pre-datum refusal is recorded like the other pre-datum stops) |
| Replacement supply runs out (effectively unreachable: 1,741 spare) | STOP; a new PREREG; RUN-RECORD |
| The build's re-simulation assertion (power >= .80, false-positive .05 +/- .005, design without the pilot) fails | VOID (registration) before any datum; RUN-RECORD |
| Harness, kernel, pool-code, pool-config or numpy/BLAS/thread-path pin differs from the A-section pin; or the planted look-ahead test (both legs: the Carried path seeing frame t, and the oracle seeing c_t), or a pool-free known-answer test (the registered t values: TAG 242, TAG 202, Gate 1's control), or the pilot module's red-first tests (one-field output; a planted SD_pilot above the cut halts before any scored pool output), are missing, or (planted look-ahead and pilot tests) fail to fire, or (known-answer tests) do not reproduce their registered values (for Gate 1's control only a MET at t != 15.167 counts, a NOT MET being the Gate 1 NOT READ row), on the pinned harness at or after the first CI-IN datum (a failure found before it is a build defect, fixed and re-pinned by a revised A-section, no record) | VOID; RUN-RECORD |
| A manifest shows the 46 recordings were used to train or tune D14's pool or the CI-IN brain; OR the pool or brain was trained or tuned on data and no manifest exists; OR ear weights are in the path | VOID (registration); RUN-RECORD |

## 11. Defects of OPENCODE-REVIEW-1109 section 5.1 and where each is fixed
1 lag measured not assumed: section 4/5. 2 disclosure: section 0. 3 placement: section 0. 4 reachable red: sections 3, 5, 6. 5 scale axis: section 9. 6 memory
shorter than one frame: section 4. 7 window pinned: section 6. 8 thresholds stated here: sections 3, 4, 5. Minor: SD in accuracy units, derived cap, no "FINAL"
single run, per-part attribution, data rule: sections 8, 6, 0.

## Fold index (v3 against v2 sha12 171ee5361743; review REVIEW-v2-171ee5361743.md)
| Item | v2 line | What changed |
|---|---|---|
| title | 1 | v2 to v3, fold pointer |
| a spending formula | 99 | z 1.645 to 1.96 in spend(f); boundaries unchanged (they already matched 1.96) |
| b delay-line control | 53, 55 | control gets its own reads: single delay = lag set exactly {5}; tapped delay (8..40 ticks) = L_IR 5; feed-forward banks A to B so no re-firing; code path named: harness `Synapses` delay array into `KernelTick`, not KernelLsmPool (DELAY = 1, :580/:613); harness UNVERIFIED, must be built |
| b consequence | 44, 46, 53 | span 32 to 64 frames (512 ticks) so Gate 2's red has headroom; L_IR cap 32 to 64 |
| c Gate 2 red | 68 to 70 | L_red = L_IR + max(8, L_IR), accepted only if POOL-IR shows trace gone (d <= 0.004); fallback dependency-removed plant; MET at a not-gone lag is a pool finding, not a VOID |
| d start state | 45 | zero state then identical 16-frame warm-up on the impulse frame's recording; zero-state start reported beside; one impulse per recording, 20 distinct recordings |
| e seed deviation | 96 (seed :59) | disclosed as P1 deviation with reason, consequence, and owner option of the seed's pilot (+8 recordings) |
| f Gate 1 power | 32 | no comparison to Delta; delta_G1 = 0.0100 declared for Gate 1's own contrast; disclosed 10-03 history effect +0.0011 is below mde 0.0077 |
| Also: cap | 102 | "1.083 inflation factor" reworded: 26/24, derived, not sourced |
| Also: supply | 111 | 20 POOL-IR + 26 scored (Gate 1 within them) = at least 46, 20 disjoint; SHD train file 8156 recordings, speakers 10 and 11 = 1787; dev subset and CI-IN unit UNVERIFIED; count command given |

## v4 fold index (against v3 sha12 f07b32d57453; builder-queue items 1-4 of brief-builder.md)
| Item | Where | What changed |
|---|---|---|
| 1 dev list | section 8 | named: SHD train speakers 10 and 11 (1,787; dev_ids_sha a1faaff3475c matches CI1), crc32 order, POOL-IR 20 sha12 60b7a0f4fc1a + scored 26 sha12 a43eb1bc2c41, disjoint, supply 46 met; spent-dev consequence for CI1 and the ear contamination disclosed |
| 2 harness | section 4 | probe built and run on origin/main f93f94f9 kernel: single delay reads {5}, tapped reads L_IR 5, recurrent red fires, no-impulse red reads 0; production harness owed after freeze |
| 3 early impulses | section 4 | impulse = first non-silent frame with index >= 16; a recording with fewer than 17 frames is excluded and replaced |
| 4 numbers | section 4, 8b | W = 16 derived from 0.9^128; Delta, delta_G1, trace cut, trace-gone cut, R each with a stated reason and an overturn rule |

## v5 fold index (against v4 sha12 CDE8F828A49B; reviewer-b CHALLENGE #10482 B1-B4 F1-F8, reviewer CHALLENGE #10486 B1-B5 F6-F14)
| Finding | Where | What changed |
|---|---|---|
| rb B1, r (target undefined) | 1b new | percept = frame, category = dominant channel group (21 classes), target = next-frame category, readout and e1/e1-0 and shuffle defined here, no pointer to g1c |
| rb B2 (readout fit/score) | 1b | fresh readout per recording and arm, prequential, no cross-recording training, no in-sample scoring |
| rb B3, r B5 (CI1 ack) | 8 consequences | orchestrator ruling #10468 recorded: owed A-section on CI1, not a freeze precondition |
| rb B4, r B1 (L_IR = 0 causal claim) | 4, 9, 10 | measured L_IR = 0 is an empirical null (not structural); driven impulse response added with its own controls; primary still runs; null = INCONCLUSIVE-by-instrument |
| rb F1, r F7 (W) | 4, 8b | W = 17 (14 / |ln 0.9| = 132.9; 136 ticks); impulse index >= 17; bin 17 recounted non-zero for all 46 |
| rb F2, r F6 (boundaries) | 8 | registered final; build asserts only |
| rb F3 (gate order), r | 2, 3 | Gate 1 pool-free on scored 1-13 first; primary pool data only after; no alpha spent |
| rb F4, r B4 (mde basis) | 3, 8, 9, 10 | Gate 1 mde 0.0082 t-based; null rule mde_cap = (1.82 + 0.8562) x SD_obs / sqrt(26); 0.01002 at planning SD, so SD_obs <= 0.01905 needed; disclosed |
| rb F5, r B2 (Gate 2 plant) | 5 | n 26, lag rule, categories, 20 spikes, readout, t_crit(25) = 1.7081 one evaluation, TAG2 re-run |
| rb F6, r F13 (missing rows) | 10 | rows for negative control, warm-up, empirical null, sha mismatch |
| rb F7, r F9 (t_crit) | 7 | t_crit(n - 1), 1.7081 at n = 26 |
| rb F8 (controls near the cut) | 4 | sparse 10-unit and 4-unit controls run in the probe |
| r B3 (D_shuf) | 6, 10 | named test, reported-beside, never overturns a PASS |
| r F8 (harness sha) | 4 | pinned in an A-section before any datum; mismatch VOID |
| r F10, F11 | 1b, 8 | zero-state start per recording; scored-recording exclusion and replacement rule |
| r F12 (reds VOID by chance) | 3, 5 | ~10% stated; one registered re-run each |
| r F14 | 8 | 'Gate 1's n = 13 are the first 13 of the 26' restored |
| notes | header, 8b, 8, probe | off-brain runs disclosed; 8b lists all author numbers; one pool realization in the claim; leakage chain (d); shd_test caveat; probe r1 asserts a strict superset; r2 relabelled a determinism check; the v4 'two L_IR agree within 1 frame' rule listed here as an earlier unlisted fold |

## v6 fold index (against v5 sha12 F6EC9A1B5916; reviewer-b CHALLENGE #10513 K1-K3 F4-F10, reviewer CHALLENGE #10514 B-1, B-2, F-3 to F-10)
| Finding | Where | What changed |
|---|---|---|
| rb K1, r B-1 (Gate 2 off-by-one) | 5 | lag convention stated; L_plant = 1 + ceil(L_IR_eff / 2); red's carry lag L_red, plant lag L_red + 1; trace-gone read at carry lag |
| rb K2, r F-4 (negative control) | 4, 10 | leak-only bound withdrawn; leak-only is an attribution reading, never VOID; no-impulse twin kept as the determinism check |
| rb K3, r F-10 (P1, binomial floor) | 8 | outcome table with INCONCLUSIVE at SD 0.0191 / 0.0225 / 0.0300; binomial-floor disclosure; the pilot stays an owner option, window closes at freeze |
| rb F4, r B-2 (seeds) | 1b, 3, 5, 8b | literal TAGs, bit generator, index meaning, draws; distinct TAG per use |
| rb F5, r F-5 (Gate 1 contrast) | 1b, 3, 10 | Gate 1 = e2 - e1 (history past lag 1); lag-1 e1 - e1-0 dropped; disclosed expectation NOT MET; reported-beside silent-frame share |
| rb F6, r F-3 (sub-threshold control) | 4 | probe case at weight 0.15 x threshold: zero-drive reads none, driven reads [6, 7, 8]; PROBE OK |
| rb F7 (replacement slot) | 8 | a replacement occupies the excluded recording's slot |
| rb F8, r F-7 (A-section pin and procedure) | 4 | pin list extended (lambda, T_in, N, k, seed, C, converter sha, W); procedure stated |
| rb F9, r F-9 (harm and null both fire) | 7, 10 | harm reading never changes the disposition; row added; co-occurrence simulated |
| rb F10 | 2 | 'unless its own positive control or its red fails' |
| r F-6 (frame count) | 1b, 4, 8 | exactly 100 frames, truncate past 99, pad silent; exclusion rule restated |
| r F-8 (which L_IR) | 4, 10 | START-STATE DEPENDENT label; L_IR_eff = max of four readings |
| r B5 (owner windows) | 8b | all close at freeze, defaults stand, stated |
| notes | 3, 4, 7, 8, 8b | T_BAR mismatch rule, SD = 0 rule, bound .019053, 0.5% double-MET, sparse bracket wording, probe determinism disclosure, Delta and R wording, factor 14 flagged, boundary calibration difference disclosed, 'grower D' sentence removed |

## v7 fold index (against v6 sha12 8ED970977918; reviewer CHALLENGE #10565 B1, B2, F3-F9 + notes)
| Finding | Where | What changed |
|---|---|---|
| B1, F9 (Gate 1 power; does the run continue) | 2, 3, 9, 10 | Gate 1 is a WORDING reading, not a gate (g1c 2.5/2.6 shape); POOL-IR, Gate 2 and the primary always run; measured outcome probabilities disclosed (INCONCLUSIVE likeliest); the placeholder-SD power claim withdrawn; null wording matrix |
| B2 (two plant-lag rules) | 8b | 8b row now 1 + ceil(L_IR_eff / 2) with carry lag |
| F3 (which values agree; never decisive) | 4, 8b | pairwise (zero-drive with zero-drive, driven with driven); the zero-state reading enters only through L_IR_eff's max |
| F4 (trace-gone readings) | 4 | all four readings |
| F5 (sub-threshold pass criterion) | 4 | registered: zero-drive == [] and driven non-empty with min lag >= 6; probe asserts that, its comment corrected |
| F6 (false control claims) | 3, 5 | measured ranges quoted, expectations not asserted; Settled above chance at L_plant 2-3 disclosed for Gate 2 |
| F7 (cuts tied to N = 256) | 8b | cut-scaling row: fractions, rescaled with the live N |
| F8 (scope of stream-null) | 3 | names the category sequence |
| notes | 3, 5, 8b, history | 'exactly one arm hits'; red at most about .05; v5 fold-index row restored to its original .01905; the freeze record cites the orchestrator's D-row |

## v8 fold index (against v7 sha12 C529B90E2059; reviewer-b CHALLENGE #10593 BLOCK + F-A..F-I + notes, reviewer CHALLENGE #10595 B1 + F2-F8 + notes)
| Finding (label as posted) | Where | What changed |
|---|---|---|
| rb BLOCK (NULL-RECORD for every null) | 9, 10 | every null writes a NULL-RECORD naming pool units AND stream axes; no cause claim; fields listed |
| rb F-A (stream-null biased) | 3, 9 | Gate 1 words nothing; wording matrix withdrawn; bias and non-dev ranges disclosed; both runs quoted as a range |
| rb F-B (PASS with Gate 2 NOT-RUN) | 4, 5, 10 | dependency-removed red always runs |
| rb F-C (oracle control) | 5, 10 | readout-only oracle; blind = VOID only if the oracle fails; plant NOT MET with oracle MET is a finding, not VOID |
| rb F-D (L_IR_eff chaos, L_plant up to 33) | 5, 8b | L_cap = min(L_IR_eff, 16); plant lag <= 9 |
| rb F-E, r notes (seeds) | 1b, 8b | red has TAG 212; D_shuf 303 and Gate 1 red 313; draw order, permutation call, k = 0..3, iid plant draws, control-drive TAG 404 |
| rb F-F (A-section procedure, probe sha) | 4 | byte-prefix hash binding, revision rule, frac_bits pinned, values only; probe sha12 cited in text |
| rb F-G, r F2, F5, F3-old (stale text) | 3, 4, 5, 7, 8, 8b | delta_G1 row, pool-null column relabelled, futility fragment, VOID rates per red, zero-state entry points, 'pool-null .53' |
| rb F-H, r F7 (K3, owner cells, D-row) | 8, 8b | SD pilot on the 20 POOL-IR recordings, stop before scored recordings if SD_pilot > 0.019053; every owner cell closes at freeze; freeze record owes the D-row field |
| rb F-I (drive pin) | 4 | control drive pinned (25% masks, TAG 404); criterion tied to it |
| r B1 (precedence) | 4, 9, 10 | the L_IR_eff = 0 and Gate 2 NOT MET rows override the null rows |
| r F3 (probability split), F4, F8 | 2, 5, 8 | no cause split needed (no cause claim); primary condition restated; Gate 2 MET probability stated as not estimable, disclosed |
| r F6 (1/N) | 5, 8b | trace-gone cut d(L) <= 1 / N; trace cut the fixed fraction 0.02 with unit counts |
| notes | 3, 4, 5, 8 | 0.854; probe docstring; large-L_red weakness; sqrt(q/99) independence caveat; 1b A-section scope; Gate 1 control quoted from #10595 |

## v9 fold index (against v8 sha12 83F9E03AFCC9; reviewer-b CHALLENGE #10621 N1-N16, reviewer CHALLENGE #10624 B1 + F2-F10 + notes)
| Finding (label as posted) | Where | What changed |
|---|---|---|
| rb N1, r B1 (STOP outcome missing; .813 conditional) | 8 | table has a STOP column and a PASS-given-no-STOP column, rows re-simulated (200,000 paths); unconditional PASS .437 at SD 0.0191 and effect Delta stated |
| rb N2, N8, r F2 (re-registration, sealed mean) | 8, 10 | STOP = a NEW PREREG, n from SD_pilot alone, pilot mean D sealed (code outputs SD only), POOL-IR and Gate 2 reused if pins unchanged |
| rb N3, r F3 (Gate 1 'before any scored recording') | 2, 8 | wording is 'before any pool output on a scored recording'; Gate 1 stream-only read of 1-13 stays read |
| rb N4, r F5 (shared TAG, orphan re-run TAG) | 1b, 5, 8b | far red 212/2212, dependency-removed red 222/2222; no plant re-run registered |
| rb N5, r F7 (what the dependency-removed red can catch) | 5 | reworded as a look-ahead / target-leakage check; planted look-ahead case owed to the production harness; reset/window leaks left to the Settled red |
| rb N6, r F4 (two plant-lag rules; L_red basis) | 5, 8b | 8b uses L_cap; far red on the uncapped measured value, not run above 64 |
| rb N7, r notes (INCONCLUSIVE is not a null) | 9, 10 | INSTRUMENT-UNCHECKED-RECORD prefix |
| rb N9 | 8 | 'Deviation from seed v2' bullet rewritten around the pilot |
| rb N10 | 3 | 'no history detected at this size' marked not a sensitivity statement |
| rb N11, r F8 (oracle scope) | 5 | narrowed to plant generator + ridge + scoring; arm-path check named (Settled red ii); NOT MET with oracle valid not proof of a weak pool |
| rb N12, r F6 (dead clauses; L_red searched) | 5 | L_red fixed by formula; (b) NOT-RUN if trace not gone; dead 'MET where trace was not gone' deleted |
| rb N13 (drive seed vs probe) | 4 | production seed vs probe default_rng(0) stated; i defined |
| rb N14 | 4 | byte length and sha12 stated in the freeze post |
| rb N15 | 9 | re-test axis = pool units (2,560) |
| rb N16 | 2 | order list places the Settled red and the oracle |
| r F9 (pin list omits the object under test) | 4, 10 | recurrent_pool.py sha, pool config hash, fan_in, D14 and CI-IN brain commits pinned; VOID row extended |
| r F10 (NULL-RECORD seeds, format location) | 0, 9 | pool seeds = 1 field; section 9 is the format, section 0 points to it |
| r F5 (.10/.005 when both reds run) | 5 | one-red rates stated |
| r notes ('stop before 26', 'fewer than 26' cannot occur) | 8, 10 | deleted |

## v10 fold index (against v9 sha12 053C9C751857; reviewer-b CHALLENGE #10647 A-G + H-L, reviewer CHALLENGE #10652 B1 + F2-F7 + N8-N16)
| Finding (label as posted) | Where | What changed |
|---|---|---|
| rb A, r B1 (NULL-RECORD would not parse) | 9 | literal gate form read from null_scale_gate.py; extra fields on a NULL-DETAIL line; evidence path named; retest= left as an OWED ruling with a REF default (PENDING since <sha> is the alternative) |
| rb B, r F4 (assertion vs pilot) | 8 | the .8 / .05 assertion runs on the design WITHOUT the pilot (conditional on no STOP, .812 / .050) |
| rb C, r F3 (stale .53 / .61) | 7 | .284 / .326 with the pilot, .53 / .61 without |
| rb D, r F2 (stale .81 / .95) | 8 | restated against the pilot (STOP .807 / .990) |
| rb E, r F5 (STOP re-registration impossible as worded; n rule) | 8, 8b | n rule named; list of what the new PREREG re-derives; Gate 2 plant n fixed at 26 |
| rb F, r N9 (planted look-ahead and pilot tests) | 4, 10 | test ids and results pinned before the acks; missing or non-firing = VOID row |
| rb G, r F6 (orphan TAG 1101) | 1b, 8b | deleted; no re-run of the Gate 1 positive control |
| rb H (shared control drive TAG) | 1b, 4, 8b | case index added; impulse masks pinned (TAG 505, density 0.5) |
| rb J (planning SD above the cut) | 8 | stated; the pilot cell is a real owner decision |
| rb K, r N15 (ticks) | 9 | Carried 800 and Settled 7,200 both given on the NULL-DETAIL line |
| rb L | 10 | RUN-RECORD labels on the override rows |
| r F7 (STATEMENT_RE) | 9 | 'kept on a null' wording; this file is outside gate scope, the evidence file carries the records |
| r disposition-walk gaps | 9, 10 | RUN-RECORD for plain INCONCLUSIVE, STOP, the L_IR_eff = 0 measurement, PASS and VOID |
| r N8 ('futility' wording) | 4, 5, 8 | 'an uncrossed cap' |
| r N10 (rounding of the SD cut) | 8, 10 | rounded DOWN to 0.019052; the exact value stated |
| r N11 (SD = 0 rule) | 5, 7 | stated for Gate 2 and the primary |
| r N12 | 0 | 'not scored for the primary' |
| r N13 | 6 | the Settled red (ii) runs on POOL-IR slot 1, never a scored recording |
| r N14 | 4 | conversion failure excludes POOL-IR slots too |
| r N16 | 4 | leakage-check method stated (training manifests), void if none exist |

## v11 fold index (against v10 sha12 105F7BBABD21; reviewer-b CHALLENGE #10677 BLOCK 1 + 2-10, reviewer CHALLENGE #10680 B1 + F2-F7 + notes)
| Finding (label as posted) | Where | What changed |
|---|---|---|
| rb BLOCK 1, r B1 (REF default cannot be written green) | 9, 8b | REF default removed; PENDING since <40-hex sha> is the only plain-null value, its item-3 clock and the 2,560-unit named retest stated; the orchestrator/owner ruling or a gate amendment is a FREEZE PRECONDITION |
| rb 2 (extra key after retest folds in) | 9 | reworded: the parser refuses unknown keys only before retest=; nothing is appended |
| r F2 (P4d reading) | 9 | 'pool kept; carried default not claimed; the owner decides via D14 A8.2'; the 'default stands' claim removed |
| rb 3, r F3 (two records; one name) | 9, 10 | L_IR_eff = 0 is a field pool_ir=0 on the one terminal record; 'INCONCLUSIVE-by-instrument' everywhere |
| r F4 (two null rules) | 8, 10 | SD_obs <= 0.019052 is the only operative rule; the arithmetic restated |
| r F5 (literal 17) | 4 | 17 means W everywhere; the build rechecks bin W |
| r F6 (void if no manifest) | 4 | void only if the pool or brain was trained or tuned and no manifest exists; else vacuous |
| r F7, rb 5 (pilot test row, seeds of the look-ahead test) | 4, 10 | pilot red-first tests and the planted look-ahead seeds (TAG 222) in the VOID row |
| rb 6 (rows for leakage and ear weights) | 10 | row added |
| rb 7 (new-n rule coin flip; calibration) | 8 | n from SD_up = 1.177 x SD_pilot (80% upper bound); b_final registered final in the new PREREG after review; no second pilot |
| rb 8, r notes (mask draws; D - D_shuf SD = 0; slot 1) | 1b, 6 | rng.choice for exact counts; SD = 0 rule; slot 1 unless replaced, degenerate-recording rule |
| rb 9, r notes (units, mde basis, ticks) | 9 | units=<N>; mde basis b_4 = 1.82 disclosed; ticks counts the Carried arm only |
| rb 10 (STATEMENT_RE) | 9, 7 | prose rule for the evidence file; 'nothing is deleted by this PREREG' |

## v12 fold index (against v11 sha12 DA077AF2D8F2; reviewer-b CHALLENGE #10706 BLOCK-A, FIX-1..7 + notes, reviewer CHALLENGE #10717 B1, B2, F3-F8 + notes)
| Finding (label as posted) | Where | What changed |
|---|---|---|
| rb BLOCK-A, r B1 (a commit cannot contain its own sha) | 9 | since = the arc's base commit on origin/main (an ancestor that does not yet hold the record), same sha in the scale-retest EXEMPT row |
| rb FIX-1, r B2 (NOT-NEEDED: harm vs PENDING) | 9 | a null writes PENDING whether or not harm fired; NOT-NEEDED: harm never written; the harm reading goes on NULL-DETAIL |
| rb FIX-6, r F3 (what 'implementation' means) | 9 | the nulled thing is the carried-form default (form= parameter), not a module; carried default reverts to settled, pool and both forms stay, owner decides via A8.2; the ruling must name it |
| r F4 (ruling scope) | 9 | the ruling decides only what happens after a null, never the record line; a different line needs a new version |
| rb FIX-3, r F5 (slot fallback unreachable) | 6 | (ii) runs on POOL-IR slots 1..20 in order, first slot where the arms differ; VOID if never |
| rb FIX-4, r F6 (two exclusion rules) | 4 | one rule: the impulse-frame rule; parenthesis replaced, 'fewer than 18' dropped |
| rb FIX-5, r F7 (leakage row) | 4, 10 | three OR'd clauses; D14's selection of lambda and T_in counts as tuning; the orchestrator judges in the freeze D-row |
| rb FIX-2 (look-ahead test TAG) | 1b, 4, 8b | own TAG 232 |
| rb FIX-7, r notes (2,560 hard-coded) | 9 | 10 x N (2,560 at N = 256) |
| r F8, rb notes (new-n circular; chi-square assumption) | 8 | search procedure, cap from the supply, normality disclosure |
| rb notes, r notes (STATEMENT_RE family; backticks; tail after PENDING) | 9 | whole family listed from the gate's regex; record written bare, no backticks or fence, no tail |
| r notes (start_state field; mask draws; pilot halt test; calibration) | 1b, 8, 10, 4 | start_state a field; Bernoulli draws named; planted-SD_pilot halt test in the A-section list; third calibration disclosed |

## v13 fold index (against v12 sha12 C1A8D21D203D; reviewer-b CHALLENGE #10730 items 1-6, reviewer CHALLENGE #10735 B1, B2, F3-F5 + notes)
| Finding (label as posted) | Where | What changed |
|---|---|---|
| r B1, rb 2 (no EXEMPT row can pass the dormancy gate) | 9 | NO EXEMPT row while recurrent_pool stays reachable; the clock runs from the record alone; how the red is met is in the ruling |
| r B2 (leakage judgement is a second freeze precondition) | 4, 8b | the judgement moves into the A-section (pre-data, acked by both); the freeze precondition is the P4d / live-path ruling only |
| r F3, rb 2 (ruling scope; relabel) | 9, 8b | the P4d consequence stated; the ruling records (a)-(f); relabelled 'P4d / live-path ruling'; callers with form=carried named |
| r F4 (STATEMENT_RE verbs) | 9 | the regex quoted, every verb form and the optional 'own' |
| r F5, rb 1 (lower bound; re-replay) | 9 | since at or after the newest closing-record commit; re-pinned at every re-replay; gate --assert green before push |
| rb 3 (false-positive tolerance) | 8 | 'power >= .80 or false-positive .05 +/- .005' |
| rb 4 (look-ahead 'without' leg) | 4 | the without leg is the production red on TAG 222 with its re-run; TAG 232 index range given |
| rb 5 (start_state on the NULL-RECORD line) | 10, 4 | on NULL-DETAIL or the RUN-RECORD, never the NULL-RECORD line; label wording unified |
| rb 6, r N6, N7 (rows; wording; clock timing; slot wording; case number) | 6, 1b, 8, 9, 10 | row for the build assertion failing; supply STOP; larger n on oscillation; case 8 added; slot wording; clock fires from the first non-merge commit after the closing certification commit |
| r N7 (R = 40 option) | 8b | needs a new version |
| r N8 (calibrations) | 8 | two further calibrations disclosed |
| r residue (harm bar vs P8 item 4) | 9 | item (f) of the ruling |

## v14 fold index (against v13 sha12 1351DA87BE29; reviewer-b CHALLENGE #10744 A-E + F-L, reviewer CHALLENGE #10746 B1, B2, F3-F6 + N7-N12)
| Finding (label as posted) | Where | What changed |
|---|---|---|
| r B1, r N7 (PENDING never clears on a RETEST-RECORD alone) | 9 | the PENDING-to-REF rewrite is pre-authorised as the last step of the re-test route; (b) reworded; next-arc pushes blocked until it lands |
| r B2 (T_in = 8 hard-wired) | 4 | every tick count restated as a function of T_in and lambda; production controls re-run on pinned values; a miss before the A-section is a harness defect, after it a VOID (SUPERSEDED by v15: the recomputation rules were withdrawn) |
| rb A (the settled revert is a decision, not a P4d consequence) | 9 | rewritten: form='carried' is already the default; what 'reverted' means is the ruling's decision (c), (e) |
| rb B, r F5 ((d) and (f) depart from POLICIES) | 9 | (d) and (f) need the OWNER or a landed amendment; (a)-(c), (e) may be the orchestrator's (SUPERSEDED by v15/v16/v17: (c) and (e) only on their in-policy branches) |
| rb C, r F3 (leakage judgement vs 'values only') | 4 | the A-section may pin ONE recorded judgement; the leakage finding and its judge added to the pin list |
| rb D, r F6 (re-simulation path count and seed) | 8 | at least 100,000 paths per assertion, seed pinned in the A-section |
| rb E (stale 'as of v11') | 8b | 'as of v14' |
| rb F | 8b | the ruling is the ONLY precondition; owner cells are not preconditions |
| rb G | 9 | the lower bound wins; closing record counted only when a non-merge commit follows it |
| rb H, r F4 (look-ahead without leg) | 4 | the A-section pins only the planted-case MET; the without leg is the same single draw read at Gate 2 |
| rb I, L (record on VOID rows; supply row) | 10 | RUN-RECORD named; supply row added |
| rb K (control seeds vs probe) | 4 | stated who fixes a miss and when |
| r N8, N10, N11 | 5, 9 | single draw caveat; future caller wording; Mechanization-paragraph citation |
| r residue ('grown or tuned') | 4 | 'trained or tuned' |

## v15 fold index (against v14 sha12 53C886E82739; reviewer-b CHALLENGE #10755 F1-F5 + notes + the conditional block, reviewer CHALLENGE #10757 B1, F2-F7 + notes)
| Finding (label as posted) | Where | What changed |
|---|---|---|
| r B1, rb conditional block, r F7 (T_in / lambda grid; W at T_in 1 or 2) | 4 | v14's recomputation rules withdrawn; controls, W, ticks and the sub-threshold weight registered for (T_in, lambda) = (8, 0.9) ONLY; another pin needs a new version; the 12-cell finding disclosed |
| rb F1 (limit on the builder's fix; without-leg re-run) | 4 | the builder may fix harness bugs only, registered formulas unchanged; a build-time MET on the without leg uses up the 2222 re-run, a second MET is VOID |
| rb F2, r F5 (REF rewrite fields) | 9 | the exact RETEST-RECORD form with axis, units, result and of=; the REF path is the file holding it |
| rb F3, r F4 (leaving the carried form live departs from POLICIES) | 9 | (c) is the orchestrator's only if it takes the carried form off every live path; otherwise the owner or an amendment |
| r F3 (callers and defaults named) | 9 | g5_readout_cells.py, memory_diagnostic.py, and the carried defaults in LsmPool, make_pool, _FloatTwin, _float_twin, _hosted, KernelLsmPool listed for (c) |
| rb F4, F5 (sparse counts; control parameters) | 4, 8b | sparse counts scale with N; the recurrent self-edge (delay 3, weight 1.0) and the sub-threshold delay (40) pinned |
| r F2, N12 ('measured harm' wording) | 7 | 'harm-direction reading' |
| r F6 ('pins values only') | 8 | values, shas, results and one recorded judgement |
| rb notes (red intermediate commits; owner answer before freeze; RUN-RECORD on the pin row) | 9, 8b, 10 | (e) covers red intermediate commits and a charged re-test; (d), (f) and a keep-live (c) need an owner answer before freeze; RUN-RECORD named |

## v16 fold index (against v15 sha12 218F15FD14AC; reviewer-b CHALLENGE #10764 F-A..F-G + N-1..N-6, reviewer CHALLENGE #10766 B1, F3-F6 + N7-N12)
| Finding (label as posted) | Where | What changed |
|---|---|---|
| r B1, rb F-A (W row and pin list still recompute) | 8b, 4 | 'fixed for (8, 0.9); any other pin = a new version'; 'W = 17 (checked)' |
| rb F-B, r N9 (sparse counts at other N) | 1b | round(10N/256), round(4N/256), N >= 101 precondition |
| rb F-C, r F5 (no row for a live pin other than (8, 0.9)) | 10 | row added: not run, A-section refused, new version, no evidence record |
| rb F-D (e)'s red-commit branch departs from an invariant | 9, 8b | (c) and (e) are the orchestrator's only on their in-policy branches; the others need the owner or an amendment |
| rb F-E, r F3 (caller list incomplete) | 9 | non-exhaustive; the ruling owes a git grep at the freeze sha; explicit callers, defaults and default-takers kept apart |
| r F4 ('every live path' undefined) | 9 | defined from dormancy_gate's live roots at the ruling's sha plus D14's pool construction |
| rb F-F (self-edge red has no disposition) | 4 | pass criterion is the probe's strict superset of {5}; row 1 of section 10 now lists the red failing to fire as a VOID |
| rb F-G, r F6 (without-leg timing) | 4 | one TAG 222 / 2222 result, whenever first taken, carried to step 3; a bug fix does not reset the re-run |
| rb N-1 (who classifies a miss) | 4 | one more recorded A-section judgement |
| rb N-2 (drive amplitude, p_parts, case 7 masks) | 4 | pinned as the probe |
| rb N-3, r N7 (stale 'as of v14') | 8b | 'as of v16' |
| rb N-4 (bare-line rule) | 9 | extended to the RETEST-RECORD and the rewritten REF line |
| rb N-5 (STATEMENT_RE gloss) | 9 | no word boundary stated |
| rb N-6 (re-pin vs rewrite) | 9 | pre-push re-pin vs the one post-landing rewrite |
| r N8, N10, N11 | 8, 4, v14 index | n about 144 to 158; frac_bits <= 20 for W = 17; v14 row marked superseded |

## v17 fold index (against v16 sha12 A19D57C1033E; reviewer-b CHALLENGE #10773 fixes 1-4 + notes, reviewer CHALLENGE #10775 F1-F6 + N1-N6; the v16 index said 'row 1 of section 10' for the self-edge red, it is row 2)
| Finding (label as posted) | Where | What changed |
|---|---|---|
| rb 1, r F1 (one vs two judgements) | 4, 8 | two recorded judgements (leakage; bug-versus-pin), both on the pin list; the pinned-value outcome has a row |
| rb 2, r F6 (build-time draw not tied to a harness sha) | 4 | the A-section pins any TAG 222 / 2222 result with the harness sha it ran on; a draw on another sha does not count |
| rb 3, r F2 (no row for the other new-version conditions; no record) | 10, 9 | one widened row (pin, frac_bits > 20, N < 101, pinned-value miss) writing a RUN-RECORD; pre-datum refusal added to the RUN-RECORD list |
| rb 4 (e)'s in-policy branch still allows red commits | 9 | (e1) re-test, RETEST-RECORD and the rewrite land before the closing record, or (e2) the rewrite is the first non-merge commit after it |
| r F3 (the grep is not literal), N6 | 9 | the command is written out; hits classified (i)/(ii)/(iii); non-pool form= hits dismissed; default-takers listed with lines |
| r F4 (oracle has no red) | 5, 4 | the oracle on the TAG 222 iid plant must read NOT MET; on the A-section list |
| r F5 ('every live path' on modules) | 9 | a call path building a pool with form=carried, judged per hit; module reachability necessary, not sufficient |
| rb notes (rounding; case 7 masks; delays; STATEMENT_RE gloss) | 1b, 4, 9 | floor(x + 0.5); production masks shared and the probe does not support it; 40-tick delay; gloss extended |
| r N1, N4 (bracket wording; bare-line markers) | 1b, 9 | 'checked 101..5000'; no emphasis/blockquote/trailing period; build checks the gate's count |
| fold-index slips | history | the v14 row marked superseded; the v16 row slip noted in this heading |

## v18 fold index (against v17 sha12 C0D053A66F08; reviewer-b CHALLENGE #10782 items 1-2, reviewer CHALLENGE #10783 B1, F2-F5 + N6-N10)
| Finding (label as posted) | Where | What changed |
|---|---|---|
| r B1 ('does not count' vs 'does not reset') | 4 | every TAG 222 / 2222 draw on the real D14 pool, on any harness sha, is pinned with its sha and counts toward the one-re-run rule; a bug fix does not reset it |
| rb 1, r F3 (oracle red can fail by chance; shares TAG 222; no row) | 1b, 5, 8b, 10 | own TAG 242 / re-run 2242 (SUPERSEDED by v19: TAG 242 removed, the oracle reading shares red (a)'s TAG 222 draw), a second MET is VOID, an extra type-I draw stated; the oracle's iid red-first test and MET-twice in section 10 |
| rb 2 (stale 'as of v16', third time) | 8b | version-free: 'no owner reply is recorded when the freeze post is made; the freeze post restates the status' |
| r F2 (rows overlap on a build-time miss) | 10 | 'After the A-section pins' on the VOID row; before it, bug = builder fixes, pinned-value cause = the refusal row |
| r F4 (the grep matches ~505 hits) | 9 | pattern narrowed; class (iv) comment or non-pool hits listed and dismissed; the f93f94f9 dismissal list dropped (SUPERSEDED by v19: no registered pattern) |
| r F5 (N6 clause contradicts (iii)) | 9 | explicit callers (i) are not taken off by a default change; default-takers (iii) are reached by it |
| r N6, N7, N8 | 9, 4, 1b | refusal reasons referenced; trace-cut rationale in ceil(0.02 N); N 101..20,000 |
| reviewer's process request | whole file | a grep sweep of every count and rule phrase touched (judgement, does not count, reset, re-run, record, as of v, recompute) before posting |

## v19 fold index (against v18 sha12 C5E719199090; reviewer-b CHALLENGE #10791 items 1-6 + notes, reviewer CHALLENGE #10793 F1-F5 + N6-N11)
| Finding (label as posted) | Where | What changed |
|---|---|---|
| r F1 (a Gate 2 draw cannot go into the A-section) | 4 | draws before the A-section are pinned there; a Gate 2 draw goes into the evidence file's Gate 2 record with its sha; all count toward the one re-run |
| rb 3 (oracle red: planted leak undefined; re-run loophole), r F2, F4, rb 2 (shape), rb 1 (chance totals, L_IR_eff = 0) | 4, 5, 8b, 10 | the oracle iid reading is folded into red (a) on the SAME TAG 222 draw (no TAG 242, no re-run of its own, no loophole) (SUPERSEDED by v20: on literal seeds the oracle reading is deterministic, so it has its own TAG 242 / 2242 again); the planted look-ahead case has two legs; the oracle is NOT-RUN at L_IR_eff = 0; chance bounds restated (about .10 / .01 for red (a), about .15 / .015 with all three reds) |
| r F3 (oracle lag at L_IR_eff = 0; rows 332, 157, 166) | 4, 5, 10 | oracle NOT-RUN with the plant and far red at L_IR_eff = 0 |
| rb 5, r N10 (TAG 222 redraw on a new sha) | 4 | after a first MET on any sha the only further draw allowed is TAG 2222 |
| rb 4, r F5 (the grep misses/over-claims) | 9 | no registered pattern: the ruling records the command it used; classes (i)-(iv) corrected (variable-form and explicit non-carried callers in (iv); carried_state_* files moved to (iv)); :1797 / :1816 added to (iii) |
| rb 6 (fold-index header vs rows) | v19 | this index gives a row for each of #10783's N6-N11 |
| r N6 | 1b | trace cut as ceil(0.02 N) here too |
| r N8 (primary preconditions) | 2 | the oracle reading and the far-lag red listed |
| r N9 (re-run if any pin changed) | 8 | re-executed in the new PREREG with its own TAGs and re-runs, no inherited count |
| r N11 (VOID ends the run) | 2 | stated |
| rb note ('no owner reply recorded' states a future fact) | 8b | 'the freeze post records whether any owner reply exists' |

## v20 fold index (against v19 sha12 998A8CB22F12; reviewer-b CHALLENGE #10801 F1-F5 + notes, reviewer CHALLENGE #10804 B1, F2, F3 + N4-N8)
| Finding (label as posted) | Where | What changed |
|---|---|---|
| r B1 (the oracle reading on the literal TAG 222 seeds is deterministic: MET at L 4, 7, 8, 9, so red (a) gets a guaranteed first MET and the re-run is spent before data) | 1b, 5, 8b, 10 | the oracle's iid reading has its OWN TAG 242 / re-run 2242 again, taken only at Gate 2, a chance draw of its own (SUPERSEDED by v21: a known-answer test, no re-run); chance totals restated (about .14 / .0075 with all three; .10 / .005; .05 / .0025) |
| r F2, rb F4 (L_plant unknown before the A-section) | 4, 5 | the oracle reading is never pinned in the A-section; it is taken at Gate 2 and recorded as a GATE2-DRAW line |
| r F3, rb F1 (the Gate 2 record is undefined) | 9 | the GATE2-DRAW line form defined (not matched by RECORD_RE); pre-A-section draws pinned in it in the same form |
| rb F2 (three rules disagree on the window) | 4, 10 | one rule: a bug-caused miss is fixed with a revised A-section while no CI-IN impulse has run; after the first CI-IN impulse any harness change is VOID; row 329 reads 'After the first CI-IN impulse' (SUPERSEDED by v21: the cut is the first CI-IN datum) |
| rb F3 (.05 / .0025 only for L_IR_eff = 0; the three-red total) | 5 | restated by case |
| rb F5 (a MET then a re-run NOT MET on sha1, then a fix) | 4 | the earlier sha's result carries when the fix precedes the first CI-IN impulse (SUPERSEDED by v21: the red is re-drawn on the new sha, earlier MET counting) |
| r N4, N5, N6, N8 | 5, 9, v20 | numbers fixed; 'any VOID row overrides primary RUNS'; oracle features zero for t < L_plant as in e2; this index maps each |
| rb notes (row 343 qualifier; 'every use has its own TAG'; 'inherit no count'; superseded rows) | 10, 1b, 8, history | stated; legs of the planted case are one use; within one PREREG a bug fix never resets a count; v18 and v19 rows marked SUPERSEDED |

## v21 fold index (against v20 sha12 95C65A5ADCC3; reviewer CHALLENGE #10811 F1-F3 + N4-N7 + the pre-existing leftover; reviewer-b's v20 read had not posted when v21 was built)
| Finding (label as posted) | Where | What changed |
|---|---|---|
| r F1 (the oracle reading on the registered seeds is fixed: a known answer, not a .05 draw) | 1b, 5, 8b, 9, 10, 4 | TAG 242 is a pool-free KNOWN-ANSWER test (the 8 NOT MET t values quoted; the build must reproduce NOT MET at every L_plant 2..9); a MET is a harness defect, never re-drawn; TAG 2242 and its re-run dropped; chance totals back to .10 / .005 and .05 / .0025; a section-10 row and a row-346 clause added |
| r F2 (carry vs production-sha rule) | 4 | a fix to a new sha before the first CI-IN datum re-draws that red on the new sha with every earlier MET still counting |
| r F3 (two windows) | 4, 8, 10 | one cut everywhere: the first CI-IN datum (the Gate 1 read of scored recordings 1-13, or the first POOL-IR impulse) |
| r N4 | 4 | the oracle leg's without-leak reading is the TAG 242 known-answer reading |
| r N5 | 9 | <red> values red-a, red-b, oracle; a step-3 red-a line only for a re-run |
| r N6 | 1b | plant and oracle positive control share TAG 202 (one use) |
| r N7 | 9 | 'Sample size (P1)' heading if the evidence file names the PREREG |
| r leftover (two pre-datum conditions at once) | 9 | one RUN-RECORD naming all |

## v22 fold index (against v21 sha12 5CF934BC1772; reviewer-b CHALLENGE #10820 F1-F5 + N1-N5, reviewer CHALLENGE #10822 F1, F2, F5, F6, F7 + N8-N11)
| Finding (label as posted) | Where | What changed |
|---|---|---|
| r F1, F2 (the known answers depend on tie-breaking and the numpy/BLAS setup) | 1b, 4 | argmax over np.round(scores, 9), lowest category on a tie, registered in the readout; the A-section pins numpy, BLAS and the thread/CPU path |
| rb F1, N4 (register the t values) | 5 | the eight TAG 242 t values must reproduce to three decimals; the TAG 202 control values and Gate 1's 15.17 registered as known answers (the one-decimal and two-decimal values SUPERSEDED by v23: all to three decimals); 'never re-drawn on fresh seeds' |
| rb F2, r N11 (the oracle read 'only at Gate 2' vs reproduced at build; 'before the A-section') | 4, 5 | reproduced by the build before the A-section, read again at Gate 2; 'before the first CI-IN datum' |
| rb F3, r F5, F6 (the windows in rows 337 and 346, and the POOL-IR miss sentence) | 4, 10 | one window: before the first CI-IN datum a defect is fixed and re-pinned, no record; after it, VOID + RUN-RECORD; 'do not fire' replaced for the known-answer test |
| rb F4, r N10 (red (a)'s timing) | 2, 4, 9 | drawn before the A-section on the build's harness, read at step 3 on the pinned harness; a not-yet-taken re-run is drawn at step 3 (SUPERSEDED by v23: no re-run is deferred); the pre-A-section draws are copied into the evidence file |
| rb F5, r F7 (sample_size_gate) | 9 | the evidence file carries a 'Sample size (P1)' section with the seven field words; R2 fires on any prereg word |
| rb N1, N2, r N8 (Gate 1 red line form; no L field) | 9 | gate1-red label; L=<L_plant or n/a> field |
| rb N3 (red (b) cause untested) | 5 | disclosure sentence |
| rb (carry choice) | 8b | the freeze D-row acknowledges the re-draw rule |
| r N9 (fold-index hygiene) | v20, v21 rows | marked SUPERSEDED; row-346 slip corrected |

## v23 fold index (against v22 sha12 F68CD364AC79; reviewer CHALLENGE #10831 F1-F3 + N4-N7, reviewer-b CHALLENGE #10833 F1, F2 + N1-N9)
| Finding (label as posted) | Where | What changed |
|---|---|---|
| rb F1, r N4 (registered at 1 dp and 2 dp but the rule is 3 dp) | 5 | the TAG 202 values and Gate 1's 15.167 written to three decimals |
| rb F2, r F1, F2 (Gate 1's t and the TAG 202 values: no disposition; not reproduced before the A-section) | 4, 5, 10 | all three pool-free known answers are reproduced by the build before the A-section; a mismatch is a harness defect (before the first CI-IN datum fixed and re-pinned, after it VOID + RUN-RECORD); Gate 1's 'fails to read MET -> NOT READ' stays for a failed reading |
| r F3 (numpy/BLAS pin has no row) | 10 | added to the pin-mismatch row |
| rb N2 (a deferred re-run) | 4, 9 | the re-run, if needed, is always taken before the A-section; no step-3 red-a line |
| rb N3, r N5 (the D-row 'versus') | 8b | 'carrying a NOT MET over was not adopted' |
| rb N4 (the gate's word-boundary patterns) | 9 | bare words, identifiers do not match |
| r N6 | 9 | L = the plant lag of that draw |
| rb N5, N7, N8, N9 | 1b, 4 | 'no two uses share a stream'; frac_bits <= 20 in the derivation; provenance wording; no two-element [TAG, idx] draw because SeedSequence([T, x, 0]) equals SeedSequence([T, x]) (SUPERSEDED by v24) |

## v24 fold index (against v23 sha12 EA6A54902E13; reviewer-b CHALLENGE #10840 items 1-4 + N5-N9; reviewer-b's v22 N1 and N6 are item 6 below; the v23 index did not map them)
| Finding (label as posted) | Where | What changed |
|---|---|---|
| rb 1 (a failed Gate 1 control has two dispositions; no timing) | 2, 10 | row 'known-answer test' now fires only on a MET at a t other than 15.167; a control that does not read MET stays Gate 1 NOT READ; the known answers, Gate 1's control included, are re-read on the pinned harness before the Gate 1 read of scored 1-13 |
| rb 2 (the two-element draw sentence is false) | 1b | scoped, then restated by the rule in the r F2 row below |
| rb 3 (row 346 narrows to the oracle) | 10 | 'for a known-answer test' |
| rb 4 ((d), (f) change a disposition, not only a line) | 9 | 'a different line or a different disposition' |
| rb 5 ('It has no re-run') | 5 | 'The oracle reading has no re-run' |
| rb 6, v22 N1, N6 ('revised A-section' before any exists) | 4 | the fix is made and pinned in the first A-section |
| rb 7 (line forms for the TAG 202 and Gate 1 controls) | 9 | labels oracle-control and gate1-control; written the same way |
| rb 8 (fold-index hygiene) | v22 row | marked SUPERSEDED |
| rb 9 (D-row is not a second precondition) | 8b | stated |
| r F1 (rows 337 and 346 vs row 330 for Gate 1's control) | 10 | row 346 and row 337 limit Gate 1's control to a MET at t != 15.167, a NOT MET being the first row; row 330 says a build-time NOT MET is NOT READ too |
| r F2 (the two-element draw sentence is false) | 1b | 'No TAG is used with both a two-element key and a three-element key ending in 0' |
| r N3, N4, N7 | 10, 3 | 'for a known-answer test'; Gate 1's 15.2 points to the registered 15.167; a numpy/BLAS/thread mismatch is the known-answer row (re-pin a setup that reproduces it), not the refusal row |

## v25 fold index (against v24 sha12 D5F0EAD54637; reviewer-b CHALLENGE #10849 FIX-1, FIX-2 + notes; reviewer AGREE #10851 non-blocking notes 1-8)
| Finding (label as posted) | Where | What changed |
|---|---|---|
| rb FIX-1 (row 346: 'fail to fire' lets a NOT MET control count as VOID) | 10 | 'fail to fire' limited to the planted look-ahead and pilot tests; the known-answer tests 'do not reproduce'; Gate 1's control only a MET at t != 15.167 |
| rb FIX-2 (a second deciding moment 'at build time') | 10 | one deciding reading: the pinned re-read before the Gate 1 read of scored 1-13; earlier build-time readings are diagnostics |
| rb [6] (a re-draw between A-section v1 and a revision) | 4 | 'the A-section' means its latest revision |
| r note 1 (rows 142/343 read globally) | 4, 10 | POOL-IR controls; Gate 1's pool-free control is the Gate 1 row's |
| r notes 2, 3, 7 | 10 | 'if none reproduces it, the refusal row applies'; 'at or after the first CI-IN datum'; the Gate 1 row cited by text |
| r notes 4, 5, 8 | history, 1b | v23 row marked SUPERSEDED; the 'next-but-one' pointer fixed; the control TAGs 404 and 505 named as three-element only |
