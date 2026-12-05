# REVIEW A re-check of PREREG-CI-IN-AGN.r1-DRAFT.md, draft a2 (sha256 d235e6621faf...)

2026-12-03. Reviewer A, design lens, independent of reviewer B. Read only; the draft is not edited.

## VERDICT: CONFIRM after 3 text-only fixes (no further review needed from A)

All six A items are folded correctly:
- A-1: the PROJ arm is added, adoption requires AGN to beat both PROJ and UNT, AGN-ENC is report-only, and the fallback is PROJ.
- A-2: N and every c are refit on the six learner speakers, with a planted-inclusion check.
- A-3: n0 is derived by simulation from the pilot SDs, looks are capped at 30, alpha is fixed per look before data,
  intersection-union is stated, and the familywise check runs before the first scored seed.
- A-4: AGN is trained inside the stream during task 1 and frozen after, and the CI1 s3.5 amendment is named as owed.
- A-5: adoption is scoped to the CI1 brain, with the same EncoderInput mechanism.
- A-6: per-arm c with r5.1's fallback.

Reviewer B's items are also present: the behavioural label red, the pinned BPTT fixture, the permutation null, and the gate quotes.

## Remaining (text only)
1. **Stale normaliser pin contradicts the refit.** Sec. 1 "Training" still says "x_n = the frozen normaliser N (norm.npz,
   sha de83e4da)", while the next bullet says N is refit on the six learner speakers and replaces norm.npz. Change the
   Training line to the refit N, and pin the refit N's sha before the pilot.
2. **Sec. 0's rung text still describes the old decision** ("judged non-inferior to the label-trained one"). It should read
   "judged better than the fixed label-free projection and than an untrained twin", with AGN-ENC as report-only.
3. **State the futility bound's level.** The futility rule ("upper one-sided bound below MARGIN") should name its level:
   the same alpha/L as the efficacy test at that look. The section-4 simulation should include the futility stops.
