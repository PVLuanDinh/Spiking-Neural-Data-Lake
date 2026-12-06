# G10 capacity family, the fixture "bare fails" half (3a.2): CRITERIA (r1, 2026-12-06)

Status: criteria only. r0 CONFIRMED by A+B (relayed Dec 6 01:33Z) with A's three conditions, folded here as
r1 (marked "r1"). Nothing runs before both confirm r1. The run also waits for G2's author's dated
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
- Ids: every SERVED id of `cap4r` (21 per world) AND of `cap4` (11 per world; r1, A's condition 3: the
  reuse control needs its own floor and witness check) in that seed's world, in index order. The served set and the refused count
  come from the construction's self-check at the build sha named in the run note, never typed.
- Learner: `build(seed, "combined")` at the start of the stream. Nothing is held at problem 0, so the
  protection is idle and the cell only fixes the instrument's own learner.
- Presentation cap: 320 (80 passes of the problem's 4 items), the testbed's cap since amendment 2.
- Solved (FLOOR): the existing solved predicate on the problem's validation reads (stable run), as every
  testbed read.
- Solved at one pass (PC-A; r1, A's condition 1): the testbed's solved predicate needs a stable run across
  reads, which one read can never meet. So PC-A's predicate is its own: the 4 teach items presented once, then
  ONE read of all 4 items at that epoch's end (learning on, outputs held); solved = all 4 items right at that
  read. A red pins it: a read with 3 of 4 right is not solved, and the stable-run predicate is not used.

## Labels

- **INSTRUMENT FAULT (stops the run, nothing read as data; B):** FLOOR solves on either seed for any id. This
  contradicts the per-id proof.
- **BLIND (r1, A's condition 2: all-or-nothing, the mirror of BOTH HALVES SHOWN):** PC-A not solved at one
  pass for ANY single (seed, id), in either family. One failing (seed, id) is enough. The witness does not
  work on the testbed reader for that id. The rung can only read "blind" (A) and no seed is claimed.
- **BOTH HALVES SHOWN (testbed):** FLOOR unsolved at the cap on every served id of both families on both
  seeds, AND PC-A solved at one pass on every served id of both families on both seeds. This opens positive control B on the engine path once gates 1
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
320; PC-A solved at one pass). Target: every served `cap4r` id (21) and `cap4` id (11) of worlds 0 and 1, on two fixture seeds (64
(seed, id) pairs per half). Looks:
one. Spending: none. Futility: BLIND or INSTRUMENT FAULT stops the line here; the family returns to A+B. Cap:
the two fixture seeds.

## r1 note: what this half does not read

On a stack-ON learner the loop's re-diagnosis with units can end UNRESOLVED (the grown separator is derived
for the stack OFF only). That is the port's concern (positive control B), not this half: FLOOR admits nothing
and PC-A installs units without a diagnosis. Ruled by A+B (round 2, 01:37Z; contract amendment 2, point 5):
PC-B counts a solve after any number of batches, and a terminal UNRESOLVED after any admission on a stack-ON
learner reads "REFUSED (instrument cannot read units on stack-ON; carried certificate owed)", never a learner
failure. Nothing here depends on it.
