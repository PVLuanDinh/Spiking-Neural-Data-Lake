# REVIEW-B on A-SECTION-AGN-r1-DRAFT.md (2026-12-03)

Reviewer B, read-only. Checked the frozen file: PREREG-CI-IN-AGN.r1-DRAFT.md hashes to sha256 0b24d0d0b83b..., matching
FREEZE-CI-IN-AGN-r1.md and the A-section's binding. The relay quoted "288ca8e4e54d"; that prefix does not match the
file on disk. 0b24d0d0 is the frozen text.

## The permutation-null judgement: ACK, with a reframing and one condition

I accept the outcome:
- The e-prop invariant is met on TRAINED weights. There, cos = 0.995 / 0.995 > 0.5, and both reds fire: the null at
  0.06 / −0.05, wrong-sign at −0.995 / −0.995.
- The init reading is not a method defect.

I do NOT accept the word "vacuous". The red did its job at init: it showed that the init cosine cannot tell the real
per-step targets from step-permuted ones. That is the high-coherence case in the POLICIES e-prop SCOPE paragraph (the
null stops being a null; INSTRUMENT_FALSIFIED). Record it that way:
- The init cosine (0.997 / 0.998) is NON-DISCRIMINATING and is not evidence for the rule.
- The invariant's claim rests on the trained checkpoint ALONE, where the null separates.
- Nothing is weakened: the frozen text required the check at both checkpoints, and the result at init is "uninformative",
  not "passed".

Condition: the builder's mechanism (at init the gradient tracks each recording's target COUNTS, which a within-recording
permutation preserves) is a hypothesis, not a finding. Either label it UNVERIFIED in the A-section, or check it once at
init with a count-BREAKING null: targets permuted ACROSS the 8 recordings of the batch, step aligned. If the hypothesis
holds, that null should fall below 0.5 at init. Either is acceptable. Do not state the mechanism as fact without the check.

## Other items to complete before both acks

1. **R5 result missing.** The frozen sec. 5 requires that no speaker-6/9 recording appears in ANY encoder's training set
   (AGN, ENC, UNT has none, PROJ's scale fit) or in the probe's, with a planted overlap detected. The A-section reports
   only the normaliser's check. Add the R5 count and its planted detection.
2. **Normaliser check by file index.** The frozen text says leakage is "counted by file index; a planted inclusion must be
   detected". The A-section detects the plant by "changes the mean", which is a different and weaker detector. Report the
   index count, giving 0, with the planted 50 recordings counted as 50.
3. **Transport gate, assert mode.** The frozen text says both gates are "quoted on the build commit". eprop_transport_gate
   is reported as "self-check OK", which only proves its reds fire. Quote its `--assert` run on a7b52b6e (zero governed
   findings), and gradient_claim_gate's output line, verbatim.
4. **Pins left blank or truncated.** Write the harness pilot/agn.py sha256 into the A-section; "recorded at the pilot
   start" is not a pin. Also give the full frames sha (184259b6...) and the a7b52b6e full sha. The pilot is already
   running on that harness, so its sha must be the one pinned.
5. **R-L epochs (note).** 1 epoch exercises one data-order draw. If the per-epoch reshuffle path could read labels, it
   would first act in epoch 2. A 2-epoch rerun of the label-permutation red is cheap and covers it; recommended, not
   blocking.
6. **Per-arm constants (note).** c_agn, c_enc, c_unt and the PROJ scale are solved per seed at run time. Record in the
   A-section that each run's c, and whether the 1.73 fallback triggered, is written to that run's output JSON.

## Verdict on the A-section

FIX FIRST. Items 1-4, plus the reframing and either form of the condition. After that, ACK with no further round. The
permutation-null outcome itself is acked as above.
