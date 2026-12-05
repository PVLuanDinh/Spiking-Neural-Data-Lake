# EAR-CLEAN PREREG FIX DRAFT: the incumbent-score code path, a known positive, and a clean ear (D-392, D-410, D-358)

Draft by builder-1, 2026-11-07 16:50 CST by the system clock, at the orchestrator's D-426 ask. TEXT ONLY: no python was run for it, nothing is
measured. The integrator owns the EAR-CLEAN row and reads this first, then g5-reviewer (kernel), reviewer-2 (enforcer). It is the PREREG fix D-410 asks
for BEFORE any `port_run score` number is a bar again; it is not a PREREG of the whole row and decides nothing about the E2-PORT swap (HELD, D-408).
Every code cite below was READ in this call from: lanes\tickets\SHOWCASE-EXP\e2port\port_run.py, toframe.py, out\score.json, PREREG.md; SHOWCASE-EXP\shared\shd_frames.py;
SHOWCASE-EXP\e2\e2_run.py; lanes\e2port-1106\src\snn_data_lake\sensorimotor\eprop_shd.py and plasticity\eprop_kernel.py. Line numbers are as read; the build re-derives them.

## 0. The finding that must be explained (reviewer-2 #9226, D-410)
`out\score.json` (sha12 8953f8a92279) records, for the default ear on E2 dev (n 1787): `incumbent.stretch = 99.10464882850647` and
`incumbent.toframe = 99.10464882850647`, to every digit, while `frames_byte_equal_stretch_vs_toframe = 0` (no recording's two frame arrays are equal).
99.10464882850647 = 100 x 1771 / 1787: the SAME COUNT of correct recordings (1,771; 16 wrong) on both frame sets. D-410: before a `port_run` score is a bar again,
the PREREG names the code path that produces the incumbent number, with a known positive, else the bar is VOID.

## (a) The code path, by static read (a hypothesis table, not a runtime result)
The incumbent number is computed LIVE, by two separate calls, in `port_run.py:swap_decision`:
1. `port_run.py:146` `enc = EpropAudioEncoder.load(DEFAULT_EAR, ...)` (the default ear, `models/eprop_shd.pt`, sha256 prefix 6b32f9eb38beeca3 pinned at :25/:145; `max_delay == 0` asserted at :147).
2. `port_run.py:149` `st = np.stack([E.shd_frames.stretch_frame(...)])` for the 1,787 dev recordings read by `read_dev` (:182-193) from the TRAIN file; `:150` asserts `st == xg` (the memmap rows).
3. `port_run.py:152` `tf16 = np.stack([toframe.toframe_frame(...)])`, int16, asserted equal to the tonic-pinned bytes (:154); `:155` `tf = tf16.astype(np.float32)`.
4. `port_run.py:156` `inc = {"stretch": dev_acc(enc.net, xg, yg), "toframe": dev_acc(enc.net, torch.from_numpy(tf).to(dev), yg)}`.
5. `port_run.py:88-91` `dev_acc` -> `net(xg[a:a+256])[0]` -> `E.shd_frames.accuracy(s, yg)` = `100 * mean(argmax == y)` (`shd_frames.py:100-101`).
Tested against the three explanations D-410 and reviewer-2 name:
- (H1) "a logged / cached constant": NOT supported. `port_run.py` contains no literal 99.1 (Select-String count 0), reads no stored incumbent value, and `score.json` is written FROM
  this computation (:219-221). The number depends on the checkpoint and the two tensors passed at :156.
- (H2) "both paths ignore the frames": NOT supported by the read. The frames are the argument `x` of `net(...)`; the input layer `flatten_frames` is a reshape to [B, T, n_in]
  (`eprop_kernel.py`, `flatten_frames`, "ONE body for both modalities"), then `x @ W_in` (`shd_frames.py:90` shows the same recurrence). There is no binarization, clip or normalization to hide a difference.
  This is a STATIC statement; the runtime proof is (b).
- (H3) "near-identical frames, saturated net": CONSISTENT with the code, and the leading hypothesis. The two builders agree on almost every bin and differ only at the edges:
  `shd_frames.stretch_frame` (:48-56) puts event k in bin `floor(100 (t - t0) / span)`, CLIPPING the last event (t = t1) into bin 99 (`np.minimum`, :54);
  `toframe.toframe_frame` (toframe.py:16-31, tonic 1.6.0 semantics) uses `w = (t[-1]-t[0]) // 100` in integer microseconds, windows `[starts, starts+w)` and drops "the tail past
  starts[-1] + w" (toframe.py header), and truncates float16 times to microseconds in float32 (:18-21). So every recording differs by at least the last spike and by sub-microsecond bin edges
  (hence 0 of 1,787 byte-equal), by a handful of spikes out of thousands, in int16 vs uint16 counts. The default ear was TRAINED on dev speakers 10/11 (D-358; tonic `train=True`,
  `eprop_shd.py:433`), so it has memorized them; a memorizing net's 16 errors are its hardest recordings and are stable under a few-spike perturbation. Identical counts are then EXPECTED.
- What the static read CANNOT settle: whether the 16 wrong recordings are the SAME recordings on both frame sets, and how many spikes it takes to move the score. That is (b).

## (b) The KNOWN POSITIVE (must pass on the SAME code path, in the same process, or the bar is VOID)
Run through `port_run.py:dev_acc` on the default ear, exactly the calls of :156, and log for EVERY frame set: the sha256 of the exact tensor bytes handed to the net, its `data_ptr`,
the correct COUNT, the per-recording prediction vector (sha256 and the list of wrong ids), and max |S_sum difference| against the stretch run.
- B1 (frames reach the net): the stretch and toframe tensors have DIFFERENT byte shas and data_ptrs, and max |score difference| over the 1,787 recordings is > 0. If the scores are bit-equal
  everywhere, H2 is not excluded and the bar is VOID. If the PREDICTIONS are equal and the scores differ, H3 is shown (saturation, not a constant, not ignored frames).
- B2 (a planted change moves the score): on the stretch tensor apply, in this order and each as its own run, (i) a fixed seeded PERMUTATION of the 700 channels (seed 9810, numpy default_rng, fixed here),
  (ii) time reversal of the 100 bins, (iii) a zeroed block (channels 0-349). Each must lower the incumbent accuracy by >= 5 pp (the RED_MARGIN of port_run.py:22). A planted change that does not
  move the score = the instrument is blind = VOID. A planted change is applied to the frames, never to the weights.
- B3 (sensitivity ladder, DESCRIPTIVE): remove a random 0.1%, 1%, 5%, 20% of spikes from the stretch frames (seeds 9811 + k for ladder step k, fixed here) and report the accuracy curve. Purpose: calibrate H3. If removing 1% of spikes
  moves nothing, then the stretch-vs-toframe edge differences (far below 1%) cannot be expected to, and equal scores are no evidence of a defect.
- B4 (what the max-of-two control is worth, a consequence to state NOW): if H3 holds, "stretch vs toframe" is NOT a format control for this ear (the two builders are the same up to edge spikes), so A4's
  "incumbent = max of the two frame formats" guarded against nothing. The format-sensitive control is `shd_frames.absolute_frame` (10 ms absolute bins over [0, 1.0 s), events >= 1.0 s dropped and COUNTED,
  shd_frames.py:59-65). EAR-CLEAN's bar is scored on all three builders, the max kept as A4 did, with the dropped-event count reported.
- The known positive runs on the SAME tree, venv and GPU as the score, with the header asserts of the D14 plan (every module `__file__` under the tree's src, the script's own sha12, the pyd sha12, the
  checkpoint sha256 prefix 6b32f9eb38beeca3, `dev_ids_sha` a1faaff3475c...). The contaminated default stays REPORT-ONLY (D-358/A3); B1-B4 make its number a stated instrument fact, not a bar.

## (c) A clean ear: the plan (excludes dev speakers 10 and 11, D-358)
- Facts (read): the SHD train file holds 8,156 recordings from speakers {0,1,2,3,6,7,8,9,10,11} (no 4 or 5); counts 913, 903, 998, 722, 447, 770, 789, 827, 789 (speaker 10), 998 (speaker 11)
  (data\shd\memmap\MANIFEST.json). E2's split: TRAIN_SPK = (0,1,2,3,6,7,8,9) = 6,369 recordings (train_ids_sha 7edc52366ca5...), DEV_SPK = (10,11) = 1,787 (dev_ids_sha a1faaff3475c...) (`e2_run.py:37`, :71-72,
  e2 log head `n_train 6369`). The TEST file is spent (D-340) and never opened.
- The clean ear is trained ONLY on the 6,369 train-pool recordings, with the default asset's architecture (h128, `max_delay 0`) and the default recipe AS THE CODE DEFINES IT TODAY
  (`eprop_shd.py` `build_parser` :802 and `train_and_eval` :487, argv printed in full in the log). DISCLOSED GAP: the exact command and epoch count that produced `models/eprop_shd.pt` were not found
  (only its architecture is in the checkpoint), so the clean ear is "the default recipe retrained clean", not provably the asset minus dev.
- Frames: the default ear was trained on tonic ToFrame(n_time_bins=100) frames (`eprop_shd.py:462`); tonic is not in the 3.14t venv, so the clean ear trains on `toframe.py` frames. The pin of
  `toframe.py` against real tonic is today over the 1,787 DEV recordings only (`pin_toframe.json`); the train pool needs the SAME byte-equality pin over all 6,369 recordings (run in .venv-nmnist, planted
  one-bin shift must compare unequal) BEFORE training. That pin is an owed step, not a given.
- Model selection (the bias E2 admitted, PREREG C4): the best epoch is chosen on a VALIDATION slice of the train pool (two held-out train speakers, named from the printed speaker list, e.g. 6 and 9; the
  remaining six train), NEVER on dev. Dev is read once per seed at the end. Seeds: 4 clean seeds, init seeds named in the A-section and checked against the SHOWCASE-EXP seed map
  (init 9500+s, shuffle 9400+s, aug 9300+s, label shuffle 9700+s; a base such as 9800+s is proposed, the build enumerates and prints the map and any collision moves the base before data).
- The clean incumbent number = the mean (and each seed) of the clean ear's dev accuracy on the best of the three frame builders (B4), seed SD reported. This replaces the contaminated 99.10 as a bar.
- The swap rule's margin: A4's 0.06 pp ("one recording") was set against a single contaminated number. A margin defined from the clean ear's own seed SD would read the clean scores before the rule is
  fixed, so it is NOT used. Proposed instead: margin = 1 SD of the A8-BASE s6-s9 dev spread already on record (A3 (iii), the clean reference that exists), read from `e2\out\A8-BASE_s*\log.jsonl`
  BEFORE the clean ear trains. This is my proposal with a known source, not a ruling. [ORCHESTRATOR/enforcer to rule]
- UNRESOLVED BIAS to state in the words (reviewer-2's check 6a spirit): the candidate (ckpt_s7, 62.95) was chosen as the best epoch ON dev (`best_dev_sum`), so its dev number is optimistic; the clean ear's is
  not. The net direction FAVOURS the swap. No untouched data exist (TEST spent), so this cannot be removed by reading; it can be removed only by re-selecting the candidate's epoch on the train-pool validation
  slice (a heavy E2 re-run) or by splitting dev by speaker (10: 789, 11: 998) and reading the candidate on the speaker it did not select on, which it did (both speakers fed `best_dev_sum`). Options for the owner: (1) accept
  the bias and word the verdict "fired on E2 dev, biased toward the swap" (A4 C4's form); (2) re-run E2 selection on validation. [OWNER/ORCHESTRATOR]
- The words for a clean bar are fixed here (port_run.py:174-179 `swap_words` owes them): TRUE -> "the pre-registered swap rule fired on E2 dev (n 1787) against a clean ear; the candidate's dev number is
  dev-selected"; FALSE -> "the swap rule did not fire against a clean ear".

## (d) A consequence for CI1, found while reading (not part of EAR-CLEAN's own scope)
A clean ear in this sense is clean with respect to SPEAKERS only. It is trained on ALL 20 class labels, so as a front end for the class-incremental campaign it would carry future-class information into every
task: the rehearsal-free claim would be void. CI1 therefore cannot use EAR-CLEAN's ear as a front end unless it is trained only on the first task's classes (or without labels). CI1's PREREG draft is amended
accordingly (option (b) removed, option (a) "train from scratch inside the stream" kept).

## (e) Order and gates (v2, 2026-11-07 16:54 CST: reordered per reviewer-2 #9889; text before data)
1. FIRST a dated A-section (pure append to the EAR-CLEAN PREREG) freezing, BEFORE any known-positive run: the code-path table (a); B1-B4 with their numeric rules (B1: byte-sha and data_ptr differ AND max |score difference| > 0;
   B2: each planted change lowers the incumbent by >= 5 pp; B3: the ladder fractions 0.1/1/5/20%, descriptive; B4: three builders, max kept, dropped-event count reported); the planted-change SEEDS and constants named in
   this draft's (b) (permutation seed 9810 for numpy default_rng over the 700 channels; spike-removal seeds 9811 + k for ladder step k = 0..3; time reversal = flip of the 100-bin axis; zeroed block = channels 0-349); the
   clean-ear seeds, validation speakers, margin rule and words of (c). Acked by the integrator, g5-reviewer, reviewer-2 on that sha.
2. THEN the known positive B1-B4 on the default ear (LIGHT, one process, GPU as the score used; throwaway home; LIGHTRUN posts), the numbers read against the frozen rules; the bar is "named" or VOID.
3. The train-pool pin of `toframe.py` vs real tonic (6,369 recordings, .venv-nmnist) with its planted-shift red, BEFORE training.
4. Clean-ear training (HEAVY or GPU per the pilot; integrator window), then the clean score and the swap rule applied exactly as frozen in step 1.
Reviews: integrator (row owner) first; g5-reviewer (the dev_acc/frames path, the pin); reviewer-2 (D-410, check 6a bias, the margin); orchestrator on the owner options.
Nothing here promotes E2-PORT; it stays HELD until a clean bar exists (D-408/D-410).