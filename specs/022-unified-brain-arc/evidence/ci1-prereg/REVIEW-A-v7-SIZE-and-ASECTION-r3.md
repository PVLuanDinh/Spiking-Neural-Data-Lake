# REVIEW A of PREREG-v7-SIZE-AMENDMENT-DRAFT.md (sha256 4e096202f9cf6863..., verified) and A-SECTION-CI1-v6-DRAFT.md r3 (sha256 11fcdff2b9edfb07..., verified)

2026-12-04. Reviewer A, independent of reviewer B. Read only, no runs. Build head named: c5b0cd06.

## VERDICT: ACK both, after one disclosure fix (text only; no re-review needed from A)

## What is sound
- **The change is legitimate.** It is the owner's ruling ("1"), uses v6 s9's owner-reserved cost knob, and was made BEFORE
  any calibration datum, on a timing probe that read no CI1 outcome. Frozen v6 is untouched, and every rule, claim,
  effect, arm, seed block and red stands.
- **The caps are fair to the paired comparison.**
  - Each task keeps the first 50 per class in v6's seeded order, and every arm of a seed gets the same list.
  - The dev subset is a fixed 300 (15 per class), seed-independent, so every arm, seed and boundary scores the same
    recordings.
- **The power cost is disclosed honestly** (SE about 1.2 to about 2.9 pp, larger mde), and the v6 rule that an mde above
  3 pp makes a null INCONCLUSIVE, never a refutation, still binds.
- **r3** re-pins the head, carries J2 onto the capped list, and replaces J6's eval cost.

## Fix before the acks bind: the replay-bias numbers are now wrong
The A-section's J2 fold still discloses "about 40 of ~500 at task 2, about half by task 10". Under the caps (100 live per
task, M = 20 per class):
- task 2: store 40, n_replay = min(40, 50) = 40, so R sees **60** live against E's 100;
- tasks 3-10: store 80 or more, n_replay = 50, so R sees **50** live, half, from task 3 on.
- M = 20 of the 50 recordings seen per class means the replay store now holds **40%** of each past class's data, against
  about 8% at full size.
Replace the J2 numbers with these, and add one line to the v7 "Disclosed consequences". The handicap on R (and so on M2's
VOID floor) now arrives at task 2-3, not by task 10, and replay covers a much larger share of each past class. Both move
the R-vs-E and R-vs-P_NAIVE readings, so they belong in the disclosure, not only in the code.

## Notes (no action required)
- **342cdc05 (math.sumprod) changes numerics on the DEFAULT brain path** (`_mathutils.dot`, `growing_learner._cosine`,
  `EncoderInput.apply`), not only CI1's. The re-pin keeps every seed on one head, which is enough for CI1. For the branch,
  name the determinism and replay gates that ran green on it, since any byte-equality pin recorded at an earlier head
  (CI-IN results, invariance records) is head-specific from here on.
- **The fixed dev subset makes every reading conditional on those 300 recordings.** That is fine for a paired comparison.
  Say "on the fixed 300-recording dev subset" beside reported ACC, so no number reads as a full-dev figure.
