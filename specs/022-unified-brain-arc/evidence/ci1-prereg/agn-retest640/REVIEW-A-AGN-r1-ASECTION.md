# REVIEW A of A-SECTION-AGN-r1-DRAFT.md (the permutation-null red, and the rest of the A-section)

2026-12-03. Reviewer A, design lens, independent of reviewer B. Read only; nothing edited.

## 1. The permutation-null red: ACK, with a narrower reading than the builder's

The builder's mechanism is right. At initialisation the readout is near-uniform and the eligibility traces vary slowly
(kappa), so the summed W_in / W_rec gradient is roughly (W_out^T * sum over t of err_t) x (a slowly varying trace). That
depends on each recording's target COUNTS. A within-recording step permutation preserves those counts, so the permuted-target
BPTT gradient nearly equals the true one (0.90 / 0.95). On trained weights the error depends on step alignment, and the null
separates (0.06 / -0.05).

But this makes the init CHECK vacuous, not just the init red. The 0.997 / 0.998 cosine at init would also be reached with
time-misaligned targets, so it is no evidence that the per-step alignment is right. Required wording change:
- Mark the init row "non-discriminating for per-step alignment (count-preserving null reads 0.90 / 0.95)".
- The TRAINED row (0.995 / 0.995, null 0.06 / -0.05, wrong-sign -0.995) is the only operative e-prop evidence.
That still clears the invariant's bar, so the e-prop check passes on the trained checkpoint.

Recommended, not blocking: a quick run that tests the builder's explanation. At init, run a COUNT-CHANGING null (targets
permuted ACROSS recordings, so per-recording counts change). If the explanation holds, its cosine should fall well below
the 0.90 / 0.95 read under the count-preserving null. Report it either way.

## 2. Other A-section items

1. **The bound sha does not match what was reported.** The A-section binds to sha256 0b24d0d0...; the coordinator relayed
   the frozen candidate as 288ca8e4e54d. On disk, PREREG-CI-IN-AGN.r1-DRAFT.md hashes to 0B24D0D0B83B, and no file in the
   folder hashes to 288ca8e4. The freeze record and both reviewer acks must name the on-disk sha. Reconcile before the
   decision read.
2. **The header contradicts itself.** It reads "FROZEN text a3 ... unfrozen". Use one status word.
3. **The harness sha is not filled in.** It says "sha256 recorded at the pilot start" but gives no value. Put the actual
   sha in the A-section before any decision seed.
4. **The R-L run length.** R-L ran 1 epoch per arm. That is fine as a behavioural check, since equal sha is structural, but
   say it is 1 epoch, not the 30-epoch training.
5. **Fine:**
   - The refit normaliser: 0 scoring-speaker recordings, 0 zero-SD channels, planted inclusion detected.
   - R-T 3/3.
   - R-L: AGN's sha is equal under label permutation, and ENC's differs (positive control).
   - The wrong-sign red fires at both checkpoints.
   - The pilot is SDs only.

## Verdict
ACK the permutation-null judgement as narrowed in section 1. Before any decision seed: fix items 1 and 3; items 2 and 4
are wording.
