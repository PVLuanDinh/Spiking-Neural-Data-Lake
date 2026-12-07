# CI-IN AGN PRE-REGISTRATION r1 (FROZEN text a3: folds REVIEW-A-AGN-r1 1-6 and REVIEW-B-AGN-r1 1-7; unfrozen; nothing built or measured)

Owner, 2026-12-03 02:21Z, verbatim: "Train a class-agnostic encoder for C1" (CI1 front-end card, option 2). Reading stated to the
owner in the thread before any build: label-free per-frame target, task-1 recordings only, judged by a rerun of the CI-IN comparison.
Parent: PREREG-CI-IN-PROJ.r5.1 (frozen 0b1d3e53) and RESULT-CI-IN-PROJ-1202 (ENC adopted). Everything not named here is r5.1's.

## 0. Why, and the ambition pass (raising-ambition, self-apply)
- Why: the CI1 draft (s2, s3.5) rejects a front end fit on base-task CLASS LABELS ("NO PRETRAINED EAR AT ALL ... trained from scratch
  INSIDE the stream"); ENC is trained on task-1 labels. AGN removes the labels and keeps the stream rule.
- Axis: depth. Rung picked: a label-free, prediction-trained e-prop encoder that must beat the label-free fixed projection (PROJ) AND
  an untrained twin (UNT); AGN against the label-trained ENC is reported only. Rung above (ruled out): a label-free encoder trained on all 20 classes from held-out speakers, which hears
  future words before their tasks (CI1 s2's own objection to EAR-CLEAN). Outside judge: the frozen probe's RS on VALIDATION speakers
  the encoder never saw, against ENC and an untrained twin (UNT, the control that is not the method).

## 1. AGN (the method)
- Net: `sensorimotor/eprop_shd.EpropAudioNet(channels=700, hidden=64, num_classes=21)`, the net's default gains, alpha, v_th, kappa.
- Target, label-free: at step t (t = 0..98) the CATEGORY of frame t+1 (G1C-NEW 1b's rule on the raw frame: argmax over 20 channel groups
  of 35 channels, the last group taking the remainder, lowest index on a tie, 20 for an all-zero frame). Step 99 has no target and adds
  no gradient. The SHD utterance label is NEVER read by AGN's training path (red R-L, sec. 5).
- Rule: e-prop with a PER-STEP learning signal: the same eligibility traces as `eprop_grads`, the error err_t = softmax(logits_t) -
  onehot(target_t) at every step (the existing rule uses one label for every step; this is the only change). Built as an option of the
  one trainer (P2: one e-prop step, not a second rule). No BPTT, no weight transport beyond the rule's own W_out broadcast.
- e-prop check before any data (the invariant's bar) [B-5, B-6]: cosine > 0.5 between the per-step e-prop gradient and the reverse-mode
  BPTT gradient of the same per-step loss, for W_in and W_rec, each reported, and their product reported. Reference: the EXISTING
  `plasticity/eprop_kernel.bptt_grads`, extended by an optional per-step target (no second BPTT function; P2). Fixture, pinned: the
  first 8 task-1 recordings of seed 9395's learner-speaker order (real stretch frames, x_n with the refit N), B 8, T 100, C 700,
  H 64, K 21, per-step targets of sec. 1, net seed 9395; checked at initialisation AND on the pilot seed 9395's trained weights.
  Reds: (i) a permutation null: the e-prop gradient against BPTT of the loss on targets permuted across steps (SeedSequence([9395,
  7])) must read cosine < 0.5 for both matrices; (ii) a wrong-sign learning signal must read negative cosine. A GRADIENT_CLAIM
  entry declares the option, and gradient_claim_gate and eprop_transport_gate are quoted on the build commit [B-7].
- Training: task-1 recordings ONLY (order(s)[:2], the CI-IN class-order rule), learner speakers {0, 1, 2, 3, 7, 8}; x_n = the REFIT
  normaliser N (next bullet; its sha pinned before the pilot) on `shd_frames.stretch_frame`; 30 epochs, Adam lr 2e-3 betas 0.9/0.999, batch 64, CPU; s_agn
  seeds weights and data order; LAST epoch's weights, no selection. Output map: zbar mapped by g with AGN's own c_agn (r5.1 0c rule,
  including its fallback: if mean norm 1.73 is unreachable, the max-norm c, shortfall reported) [A-6].
- Normaliser and constants [A-2]: N is REFIT on the six learner speakers only (mean and sd per channel over their stretch frames, all
  classes, labels unused), replacing norm.npz for this pre-registration; every rescaling constant (c_agn, c_enc, c_unt, the PROJ map's
  scale) is solved on the six learner speakers only. Leakage check: no speaker-6/9 frame enters N or any constant (counted by file
  index; a planted inclusion must be detected).
- Place in the CI1 stream [A-4]: AGN is trained INSIDE the stream during task 1 (task 1's recordings, the first data any CI1 arm sees)
  and FROZEN for tasks 2..10. This is CI1 s3.5's "trained inside the stream" for task 1 and "frozen thereafter" for later tasks; it is
  NOT re-trained task by task. CI1 s3.5 gets a dated amendment naming AGN (or PROJ, sec. 4) before CI1 freezes (CI1 v6 section 0b item 1).
  Disclosed: task-1 recordings carry task-1 words, so AGN is still exposed to task-1 SOUNDS (never labels); every CI1 arm shares it.

## 2. Arms (paired by seed)
- PROJ [A-1]: r5's fixed label-free projection (700 -> 64, D = 4 draws averaged per seed, r5 sec. 0b), the front end the CI1 draft
  already allows; the real CI1 contest is AGN against PROJ. Rebuilt in the harness from r5's pilot code (input_projection.py is retired
  from the brain; it is not restored there).
- AGN (above). ENC: r5.1's encoder, retrained per seed with r5.1's settings but on the same six speakers as AGN (so the two differ
  only in target). UNT: AGN's net at its seed-s_agn initial weights, never trained (control). RAW: r5.1's raw-frame arm (context).
- Each arm's features go through the SAME pool and probe recipe as r5.1 (K = 4 segments, fresh LaminarLocalReadout, E = 30, s_rs).

## 3. Data (CI1 s2's splits; the SHD test split is NOT opened)
- Probe training: learner speakers {0, 1, 2, 3, 7, 8}, all 20 classes. SCORING: VALIDATION speakers {6, 9} (1,274 recordings), CI1's
  designated place for choices. Dev speakers 10/11 are not read. Disclosed: CI-IN r5.1 scored on the SHD test split, which the CI1 draft
  calls spent (D-340); this pre-registration does not use it.

## 4. Decision (fixed now)
- ADOPT AGN as CI1's front end iff BOTH: (a) the lower one-sided bound of RS(AGN) - RS(PROJ) is above 0 [A-1], and (b) the lower
  one-sided bound of RS(AGN) - RS(UNT) is above 0 (training charged). Otherwise CI1 uses PROJ (label-free; ENC is never CI1's front end,
  CI1 s2 forbids label-trained ears).
- Reported beside, never a gate [A-1]: RS(AGN) - RS(ENC) with its bound against -MARGIN (MARGIN = 0.05 RS, r5.1's chance unit): "what
  dropping the labels costs".
- P2's "better" [B note]: for CI1's front end, better = RS on validation speakers through the frozen probe, the benchmark (a) runs.
- Scope of adoption [A-5]: the CI1 brain's input map (make_brain(..., input_map=EncoderInput(AGN))). AGN is the SAME mechanism as ENC
  (sensorimotor/eprop_shd.EncoderInput over EpropAudioNet, one e-prop trainer), trained on a different target, so P2's one-mechanism
  rule is kept; whether the CI-IN brain's own map switches from ENC to AGN is not decided here.
- Sample size and looks [A-3, B-2] (P1 amendment: measured, sequential): n0 = the smallest n in {10, 15, 20, 25, 30} at which a
  simulation with the pilot SDs of (a) and (b) (seeds 9395-9399, SDs only) gives power >= .8 at MARGIN for each contrast under the look
  plan below; if none reaches it, n0 = 30 and the result may be INCONCLUSIVE. Looks at n0, n0 + 5, ... up to the cap 30 (seeds 9400
  onward in order), at most 5 looks; each contrast tested one-sided at alpha 0.05 / L at every look, L = the number of looks that plan
  allows (Bonferroni over looks). Adoption needs BOTH (a) and (b): an intersection-union test, so no alpha is split between them. Disclosed: power .8 per contrast
  gives a joint power near .64, so a fall-back to PROJ is NOT read as measured inferiority of AGN unless (a) is decided null.
  Futility at a look: a contrast whose upper one-sided bound (at the same per-look alpha 0.05 / L as efficacy) is below MARGIN while its
  lower bound is not above 0 is decided null for that contrast; the simulation includes these futility stops. Stop at the first look where (a) and (b) are both decided; undecided at 30: INCONCLUSIVE, never a null. The
  simulation (pilot SDs, 100,000 draws, seed 20261203) must show familywise alpha <= .05 for each contrast before the first scored seed.
- (b) fails at a decided look: AGN's training did not charge; a null on the scale axis "encoder training passes", owing one 10x re-test
  (300 epochs) before any deletion (P8 amendment).

## 5. Reds and controls (each checked before data)
- R-L (label leak), behavioural [B-1]: the ONLY label use is stream membership (task 1 = recordings of classes order(s)[:2]), which
  every CI1 arm shares by definition. Within that set, AGN trained with the labels as loaded and with the labels permuted among the
  selected recordings (SeedSequence([9395, 11])) must give the SAME weight sha256; positive control: the same permutation must CHANGE
  ENC's weight sha (ENC reads the labels). Plus the refusal test: AGN's trainer refuses a call that passes utterance labels.
- R-T (target): the per-step targets equal 1b's category of frame t+1 recomputed independently on 3 fixed recordings.
- R-E (e-prop): sec. 1's cosine check, its permutation-null red and its wrong-sign red.
- R-N (normaliser) [B-3, A-2]: sec. 1's refit N and constants; planted speaker-6/9 inclusion detected. ENC and UNT get their own c by
  the same 1.73 rule on the same learner pass [B-4].
- R5 (leakage): no scoring recording (speakers 6, 9) in any encoder's or the probe's training set; a planted overlap must be detected.
- Pilot: seeds 9395-9399 supply SDs only (never a decision), as r5.

## 6. Disclosures
- AGN's target (next-frame channel-group category) is G1C-NEW's (step 3) target. If AGN is adopted, step 3's re-open must disclose
  that the input map was trained to predict that target (it would make the leak red fire by design, and the carry question harder to
  read); step 3 stays PAUSED (T129) regardless.
- Owes: two reviewers on this file's sha before freeze; the build commits (per-step option, BPTT reference, harness) after freeze.
