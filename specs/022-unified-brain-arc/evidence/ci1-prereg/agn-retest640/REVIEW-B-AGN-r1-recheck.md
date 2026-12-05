# REVIEW-B re-check of PREREG-CI-IN-AGN.r1-DRAFT.md a2 (sha256 prefix d235e6621faf, verified) (2026-12-03)

Reviewer B, read-only. I re-checked a2 against REVIEW-B-AGN-r1.md items 1-7, and also read A's folds where they touch my
lens (A-1 the PROJ arm, A-3 looks, A-4 the stream placement).

## Verdict: CONFIRM. Freeze after ONE required one-line edit (R1); no further review round

| B item | a2 |
|---|---|
| 1 behavioural label red | FIXED (sec. 5 R-L). Labels as loaded vs permuted must give the same AGN sha; the positive control changes ENC's sha; the only label use is stream membership, stated. |
| 2 P1 amendment | FIXED (sec. 4). n0 is derived by simulation from pilot SDs; looks n0..30 in steps of 5; Bonferroni over the looks; futility rule; IUT stated; familywise alpha checked by simulation before the first scored seed; undecided at the cap is INCONCLUSIVE. |
| 3 normaliser fit on scoring speakers | FIXED in the R-N bullet (refit on the six learner speakers, planted inclusion detected). The training bullet still contradicts it; see R1. |
| 4 per-arm c | FIXED (R-N; A-6 adds r5.1's fallback). |
| 5 fixture and reference | FIXED. 8 real task-1 recordings with the refit N and pinned shapes and seeds; the reference is the existing `eprop_kernel.bptt_grads` extended by an optional per-step target; checked at initialisation and on trained weights. |
| 6 permutation-null red | FIXED (targets permuted across steps, SeedSequence([9395, 7]), plus the product reported). |
| 7 census | FIXED (GRADIENT_CLAIM entry, both gates quoted on the build commit). |

A-1 makes the decision stronger in my lens. The contest is now AGN vs PROJ, a superiority test with lower bound > 0. ENC
is report-only, so the label-trained ear can never become CI1's front end.

## Required (one line)

R1. **Stale normaliser line.** The sec. 1 "Training" bullet still reads "x_n = the frozen normaliser N (norm.npz, sha
de83e4da)", while the next bullet says N is REFIT on the six learner speakers, "replacing norm.npz for this
pre-registration". Change the Training bullet to name the refit N (its sha pinned at build), so the harness cannot load
de83e4da.

## Notes (fold at freeze if wanted, not blocking)

- **R-E in sec. 5** lists only "the cosine check and its wrong-sign red". Add "and its permutation-null red", so the list
  of reds matches sec. 1.
- **Futility level.** "Upper one-sided bound below MARGIN" should name its level: the same alpha / L as the efficacy test
  at that look. Under the P1 amendment, futility is taken only at a look whose mde is ≤ MARGIN. Since n0 is chosen for
  power .8 at MARGIN, every look from n0 onward should meet this; say so in one clause.
- **Joint power.** n0 gives power ≥ .8 for EACH contrast. Under the IUT, the probability that both pass together is lower
  (about .64 if the two are independent). That is acceptable, because a failure falls back to PROJ, not to a null. State
  it so that a "PROJ by failure of (a)" is not read as a measured inferiority.
