# REVIEW-B r2: CI1 v7 SIZE amendment + A-section r3 (2026-12-04)

Hashes verified:
- PREREG-v7-SIZE-AMENDMENT-DRAFT.md sha256 96bc294f2fc01e1cb3f2...
- A-SECTION-CI1-v6-DRAFT.md sha256 f5408c96d2136cabc52c...
- Code head c5b0cd0621149bf4f03b2ac0482fb78d13760b72 (unchanged).

## Verdict: ACK on both files, after ONE stale line is fixed (no further round)

- **D1 is folded.** The per-task counts are stated (60 live + 40 replay at task 2, 50 + 50 from task 3); the store
  keeps 40% of each past class against about 8%; the text says the cap does NOT apply equally to R; M = 20 is kept
  deliberately as a v6 rule; the direction is stated (a stronger R makes g harder and the VOID less likely, and neither
  is relaxed); M ≈ 4 is left to the owner.
- **The notes are folded.** Accuracy is labelled "on the fixed 300 dev subset"; the seed CI covers those 300 only; the
  projected mde at the seed cap is printed after calibration.
- **The A-section r3 numerics note is good.** It names the byte-pinned tests and the replay and hydration tests re-run
  green at c5b0cd06.

**The stale line (required, one edit).** A-section r3's first bullet still binds to the amendment's OLD sha:
"Binds additionally to PREREG-v7-SIZE-AMENDMENT-DRAFT.md sha256 4e096202...". The amendment is now 96bc294f2fc0...
Update the binding to 96bc294f2fc01e1cb3f2dba2b97d881c9c803d3c5bf16de8e2cb4af8e0f40ab0. My ack holds on the A-section
once that line names the amendment that was actually acked; the edit changes the A-section's own sha, and no re-review
is needed for it.
