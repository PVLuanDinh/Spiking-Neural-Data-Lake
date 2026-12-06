# G10 capacity family, the fixture "bare fails" half (3a.2): CRITERIA (r0, 2026-12-06)

Status: criteria only, for A+B. Nothing runs before both confirm. The run also waits for G2's author's dated
line on PR 19, because it teaches a learner on cap ids (A, B). UNCERTIFIED. Contract:
g10-capacity-family-contract-DRAFT-2026-12-06.md (r3, frozen, with dated amendment 1).

## What it reads

Two things, on the testbed learner only (no port rows, no engine path):
1. **FLOOR (the bare learner fails).** A fresh testbed learner is taught one cap problem with no growth, up to
   the presentation cap. It must not solve.
2. **POSITIVE CONTROL A (the witness works on the testbed reader).** The id's witness units are installed with
   their planted outputs on a fresh testbed learner, through `direct_admit`. Outputs are held (they do not
   learn). The problem must be solved at one pass.

The engine-path check of the witness stays owed with positive control B (contract section 2, point 3).

## Fixed before the read

- Fixture seeds 7 (world 0) and 8900 (world 1), as in the testbed. These are not board seeds and claim
  nothing.
- Ids: every SERVED id of `cap4r` in that seed's world, in index order. The served set and the refused count
  come from the construction's self-check at the build sha named in the run note, never typed.
- Learner: `build(seed, "combined")` at the start of the stream. Nothing is held at problem 0, so the
  protection is idle and the cell only fixes the instrument's own learner.
- Presentation cap: 320 (80 passes of the problem's 4 items), the testbed's cap since amendment 2.
- Solved: the existing solved predicate on the problem's validation reads (stable run), as every testbed read.
- One pass: the 4 teach items presented once; PC-A is read at that epoch's end, learning on, outputs held.

## Labels

- **INSTRUMENT FAULT (stops the run, nothing read as data; B):** FLOOR solves on either seed for any id. This
  contradicts the per-id proof.
- **BLIND:** PC-A not solved at one pass on both seeds for every served id. The witness does not work on the
  testbed reader. The rung can only read "blind" (A) and no seed is claimed.
- **BOTH HALVES SHOWN (testbed):** FLOOR unsolved at the cap on every served id on both seeds, AND PC-A solved
  at one pass on every served id on both seeds. This opens positive control B on the engine path once gates 1
  and 2 are met. It is not a growth result.

## Reported, not judged

Per id: FLOOR's last validation reads, PC-A's unit count beside k (the batch size read from code), each
unit's firing on the problem's own texts, and the learner digest of the held-out learner before and after.

## Build owed before the run (not before these criteria)

Teaching needs a `Problem` for cap ids (teach, validation and future splits). Cap ids stay OUT of the
registered set until G2's author's line, so this lands with the line. The construction sha (no learner taught)
is separate and does not include it.

## Sample size (P1)

A fixture look, not a measurement. Measured SD: none. Effect: none tested; pass lines only (FLOOR unsolved at
320; PC-A solved at one pass). Target: every served `cap4r` id of worlds 0 and 1, on two fixture seeds. Looks:
one. Spending: none. Futility: BLIND or INSTRUMENT FAULT stops the line here; the family returns to A+B. Cap:
the two fixture seeds.
