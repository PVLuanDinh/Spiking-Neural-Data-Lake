# REVIEW A, KERNEL lens (first kernel review) r3, plus the design-deletion check, of CI1 PREREG-DRAFT.v6-DRAFT.md (sha256 d5657c47e3ab...)

2026-12-03. Reviewer A, independent of reviewer B. Text only; nothing else edited.

## VERDICT: CONFIRM (kernel); design deletions CONFIRMED. One build-time note, not blocking.

## Checked
- **Design deletions.** "PROJ sees no data before the stream" now appears only inside the withdrawal note (0b item 1,
  K-2), not as a claim. "c solved on the learner speakers" is gone.
- **Stitching fix.** Every un-journaled replay event consumes a pseq through the same write-ahead sink, so hydration's
  existing gap rule breaks the chain. The switch is named as new code, `Brain.set_percept_origin("replay")`, unset by
  default with the default brain byte-identical. Reds: replay counts are equal across a reopen, no replay event is in the
  journal, and no hydrated pair spans a replay segment, with a planted no-gap variant that must produce one. The same
  design is in CI0 (3045f0ec6dce, R-O1(iv)).
- **Pool reset scope.** The reset happens only in the one-seed invariance record, never in a counted run.
- **B's note.** N and c of PROJ come from ONE fit pass over task 1's recordings before task 1's first wake tick, then are
  frozen. Consistent with K-2.

## Build-time note (not blocking; belongs with the driver's red)
A deliberate replay skip must not look like a failed write.
- The text says a refused journal write makes `observe` raise today.
- `_record_percept`'s docstring says an uncertain failed write latches every learner kind closed.
So under the replay token the sink must return "consumed, not written" as SUCCESS. It must not set `_r2_fault`, must not
raise in `observe`, and must not count as a refusal. Add one red half: after a replay segment, `_r2_fault` is None, the
latch is open, and the next live percept journals normally.
