# REVIEW-B on PREREG-CI-IN-AGN.r1-DRAFT.md (2026-12-03)

Reviewer B, with the lens asked for: P8 plus the e-prop invariant. Read-only. I read the draft in full, checked
`sensorimotor/eprop_shd.eprop_grads` at 3572b8b5, and read the e-prop SCOPE paragraph of POLICIES.md at cefb75a6. I did
not read the other reviewer's output.

## Verdict: FIX FIRST

The method is in-policy:
- It changes only the learning signal of the one e-prop step. In `eprop_grads`, err is already computed per step against
  a constant onehot, so a per-step target is a natural option of the same function (P2: one rule).
- It uses no BPTT for training, and its only feedback is the existing W_out broadcast.

Four items are blocking: the label-leak red is too weak, the seed count breaks the P1 amendment, the normaliser was fit
on the scoring speakers, and UNT's output scale is undefined. Three smaller items tighten the e-prop check.

## Required

1. **R-L is a refusal test, not a leak test, and labels already pick the training set.**
   - "The trainer must REFUSE a call that passes labels" only shows that one argument is refused. It does not show labels
     cannot reach the path. The task-1 set is itself chosen by CLASS LABEL (order(s)[:2]): label use as stream membership
     is legitimate and matches CI1's in-stream rule, but it means labels are present in the pipeline.
   - Replace R-L, or add to it, a behavioural invariance red. Train AGN on the same seed twice, once with each training
     recording's utterance label as loaded and once with those labels permuted among the task-1 recordings. The weights'
     sha256 must be byte-equal.
   - Positive control: the same permutation must CHANGE ENC's weights, which proves the check can see a label path.
   - Disclose in sec. 1 that set membership is chosen by label, and that this is the only way labels act on AGN.
2. **The seed count and looks break the P1 amendment.**
   - "One evaluation at n = 15, no looks" is not derived from a measured SD (P1 amendment item 1).
   - "Underpowered -> add seeds in blocks of 5 up to 30, alpha split over the looks taken" adds looks AFTER a reading.
     That is the unregistered-look case the amendment voids.
   - Fix: derive n from the pilot's (9395-9399) paired SDs of AGN − ENC and AGN − UNT, at power .8 for MARGIN (for (a))
     and for a stated effect (for (b)). Register the looks now (e.g. 15, 20, 25, 30). Fix the per-look alpha now
     (Bonferroni over the four looks, .0125 one-sided, or OBF). Register a non-binding futility bound and the cap. Add the
     simulation guard (a planted null keeps alpha; a planted MARGIN effect is detected at power .8).
   - State that (a) AND (b) form an intersection-union test, so neither condition needs a multiplicity correction against
     the other.
   - Include the e-prop gradient check's runtime in the plan's wall-time estimate.
3. **The normaliser was fit on the scoring speakers.** N (norm.npz, de83e4da) was fit on the SHD train split minus
   speakers 10/11, which includes VALIDATION speakers 6 and 9, which this plan scores on. R5 promises that no scoring
   recording enters any training set. Pick one:
   - refit N (and every c) on the learner speakers {0, 1, 2, 3, 7, 8} only, and pin the new sha; or
   - keep de83e4da and add it to R5 as a disclosed unsupervised overlap, with the reason it cannot inflate RS(AGN) −
     RS(ENC). It is shared by every arm, so it largely cancels; say so and leave it in R5's planted-overlap list.
4. **UNT's output scale is undefined.** g needs a c fitted so that the mean ||u|| is 1.73 (r5.1 0c). Only c_agn is named.
   State that UNT and ENC each get their own c, fitted by the same rule on the same learner-speaker pass. Otherwise an
   unscaled UNT can lose (b) for scale reasons alone, which is r4's R0 hazard again.

## e-prop check (R-E): tighten before freeze

5. **Pin the cosine fixture and the reference.**
   - Fixture: real stretch frames on a stated number of task-1 recordings, with the real per-step 1b targets, plus net
     seed, B, T = 100, C = 700, H = 64, K = 21. Use real frames, not a synthetic toy: alignment depends on the regime.
   - Reference: `plasticity/eprop_kernel.py::bptt_grads` (the one EXACT_GRADIENT REFERENCE named in POLICIES' SCOPE),
     extended for per-step targets and sharing no gradient code with the e-prop path. eprop_shd at 3572b8b5 carries only
     a BPTT comment header and no function. Building a second BPTT here would be a P2 duplicate.
   - Run the check at initialisation AND on the trained weights of one pilot seed. e-prop/BPTT alignment can drift during
     training, and the claim is about the rule as trained.
6. **Strengthen the red.** A sign-flipped learning signal gives cosine ≈ −c, so it fails trivially. Add a permutation
   null as the red: permute the learning signal L_j(t) across units j, or the targets across time, and it must fall below
   0.5. Report the coherence product, so the reading is RULE_JUDGED, not INSTRUMENT_FALSIFIED (SCOPE paragraph).
7. **Census.** Add the per-step option's GRADIENT_CLAIM entry, and run `gates/gradient_claim_gate.py` and
   `gates/eprop_transport_gate.py` on the build commit, with their outputs quoted in the build record. The W_out broadcast
   is the rule's existing feedback, so the transport gate should report no new finding; show that it does.

## Notes (fold at freeze)

- Scoring on validation speakers {6, 9} instead of the spent test split (D-340) is right. Disclose that this choice
  spends one validation read, which CI1's own later choices will share.
- "Adopt ... by P2, as the brain's one input map" on non-inferiority: P2 needs a benchmark showing it is better. Here
  "better" is label-freedom plus non-inferior RS; say that explicitly. Name what is retired: ENC as the input map. The
  constant-label mode of `eprop_grads` stays while other consumers use it.
- R-T and sec. 6's step-3 disclosure are good as written.
