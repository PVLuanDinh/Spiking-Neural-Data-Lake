# REVIEW A re-ack: PREREG-v7-SIZE-AMENDMENT-DRAFT.md (sha256 96bc294f2fc01e1c..., verified) and A-SECTION-CI1-v6-DRAFT.md (sha256 f5408c96d2136cab..., verified)

2026-12-04. Reviewer A, independent of reviewer B. Read only. Code head c5b0cd06.

## VERDICT: ACK both

- **My fix is folded.** v7 discloses R at 60 live + 40 replay at task 2 and 50 + 50 from task 3, against E's 100, with
  the store at 40% of each past class against about 8%. The A-section's J2 line carries the same capped counts.
- **Also folded:** accuracies labelled "on the fixed 300 dev subset"; the seed CI scoped to those 300; the projected mde
  at the seed cap printed after calibration, before any counted seed; the numerics note naming the byte-pinned and
  replay/hydration tests re-run green at c5b0cd06.
- **Keeping M = 20** as a v6 rule the owner did not change is correct, and leaving M of about 4 to the owner as a separate
  rule change is the right boundary.

## One wording note (not blocking, no re-review needed)
D1 states a direction: "a larger replay share makes R a stronger baseline". Under v7 R also loses 40-50% of its live data,
which pulls the other way, so the net direction on g and on the VOID is not known in advance. Suggested wording: "the
two changes pull in opposite directions (more replay share, less live data); the net effect on g and on the VOID is
unmeasured and is read from the calibration block". Neither reading relaxes a rule, so this does not block the ack.
