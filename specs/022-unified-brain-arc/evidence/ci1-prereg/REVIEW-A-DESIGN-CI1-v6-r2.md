# REVIEW A, DESIGN lens, re-check of CI1 PREREG-DRAFT.v6-DRAFT.md section 0b (sha256 742a70339674...)

2026-12-03. Reviewer A, independent of reviewer B. Text only; nothing else edited.

## VERDICT: CONFIRM after 2 stale-sentence deletions (text only; no re-review needed from A)

## Folded as intended
- **P2 ruling:** one input-map class with a schema field, one schema-dispatched restore, and input_projection.py ported as
  schema ci_in.projection.v1, not restored as a second path. The four reds and the dormancy disposition are stated.
- **E-3 scope:** every claim is scoped to the grower and replay, and no sentence credits the front end or the pool.
- **2b:** disclose, with the store-audit row listing the four restored fields and CI0's R-9' as its red. Also present: the
  one-seed restored-vs-reset invariance record with a planted phi -> grower stub, and the binding tripwire.
- **Replay design:** one design shared with CI0 item 14. The store is persisted, replay events are never journaled, the
  ledger is rebuilt at reopen, and the reds are counts equal across a reopen plus no replay event in the journal.
- **Later AGN:** only through a new version before data.
- **CI0 seed block** added to the disjointness scan; the RIW dependency is kept.
- **N and c of PROJ fit in-stream on task 1** (K-2). A good fix: it keeps the front end inside the stream rule of s2.

## Remaining (text only)
1. **Delete the withdrawn sentence.** The "Grower width" paragraph still ends with "PROJ sees no data before the stream
   (seeded), so no task-1 bias is introduced by the front end." Item 1 says that sentence is withdrawn; delete it there.
   Replace it, if wanted, with: "PROJ's N and c are fit on task 1's recordings (K-2); the front end reaches no scored learner,
   so that task-1 fit cannot bias the claim."
2. **Fix the RESULT paragraph's c.** It still says "map g with its own c solved on the learner speakers". That contradicts
   K-2's in-stream task-1 fit. Change it to "N and c fit in-stream on task 1 (below)".
