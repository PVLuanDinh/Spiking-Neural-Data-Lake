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

## Dated amendment 1 (2026-12-06, A+B, relayed 02:19Z): PC-A's construction, after the signed why-look

Grounds: the signed BLIND reading (PR 28 ca3de0a6) and the signed why-look (PR 28 83e0623f / 091aa108): covered
items were planted at about 1e-6 x drive and uncovered items were right by small fresh margins, both inside one
learning-on pass's measured deposit of up to +/-0.031; arm A4 removed both on all 64 pairs (smallest margin
after the pass 0.116). The 7 / 8900 rows are never re-read.

1. **Full cover.** One witness unit per item, all four items, whatever the fresh learner reads; no item relies on
   its fresh margin. Four units stays within k = 9. Same LP and silence rule as the construction's witness.
2. **Margin.** Each unit's outputs are planted so that its item's admitted margin is at least 0.1 x the largest
   absolute drive on that item before admission, unchanged from A4. Reason, from the measured deposits: about
   0.12 against a largest one-pass move of 0.031, roughly 3.7-4x headroom; a smaller value fitted to 0.031 would
   be tuning on exposed seeds. The check is one-sided with a relative tolerance of 1e-6, and each row carries
   the bound and the tolerance. Each row prints every item's bound-to-0.031 ratio. An item whose bound is 0.031
   or less is reported "MARGIN AT OR BELOW THE MEASURED DEPOSIT" and its (seed, id) does not count as a PC-A pass
   (it never passes silently).
3. **The pass and the read stay.** The same learning-on pass, outputs held, and the one-read rule. The static
   read (A0: admission, one learning-off read, no pass) is reported beside it on its own fresh learner.
4. **Scope.** This changes PC-A's construction only. The contract's existence witness (section 2) is
   unchanged.
5. **Seeds and run.** Four FRESH fixture seeds, two per committed world (0 and 1), from a board line marked
   FIXTURE, never 7 or 8900: SEEDS.md line 106 = 49502-49505 (owner RSI thread, claims nothing; SEEDS.md 106
   lines, sha256 e8c9738645e01f40ea4eb17a23e3f9ad252f785ce49241e58ff625d4bbd28363; the board's census found no
   prior use). Assignment, fixed here before the run: 49502 and 49503 on world 0, 49504 and 49505 on world 1. Every served id of both families: 128 (seed, id) pairs. FLOOR and its
   fault rule, the labels (INSTRUMENT FAULT / BLIND / BOTH HALVES SHOWN / INCOMPLETE) and the stop rules are
   r1's. Its own command and rows file (g10-capacity-bare-fails-a1/rows.jsonl). Run once, only after A+B confirm
   this amendment and its build sha, and after the seeds are written into the build.
6. **Purity digest (owed work from the why-look's A3 note).** `track_active` rewrites `_fixture_active` and
   `_fixture_filler` on every encode. From code: on the testbed every deposit comes through `interact`, which
   encodes its own stimulus first, so a value a read leaves behind is overwritten before any deposit or
   attribution reads it; nothing later consumes it. So the rows record a purity digest (weights and learning
   state only) beside the full digest, and a red pins that a learning-off read on the combined cell leaves the
   purity digest equal. (Outside the testbed, engine/staged_sleep_bout.py deposits without an encode; it never
   runs on the testbed learner.)
   Owed line (G3 author's answer, relayed 02:20Z): G3's held_digest hashes every learner instance attribute
   minus a closed exclusion list, so these two fields would be in it, and a learning-off read that rewrites them
   would make G3's solve snapshot refuse (a spurious refusal, never a silent pass). No PR 23 snapshot runs on
   the combined cell today, and ArmLearner's fork probe would refuse such a learner at pose. If combined-cell
   learners ever go through the solve snapshot, the fix is on the testbed side: move those caches out of the
   encoded state, or an exclusion list with a red that they cannot change any read. Nothing is built for it now.

**Build:** PR 44 `47ad8c77` + `4165931d` (GRADIENT_CLAIM row for `learning_digest`). `pca_a1_row`,
`learning_digest`, `run_bare_fails_a1`; commands `barefailsa1 OUT SEED WORLD` and `readbarefailsa1 ROWS`;
`BF_A1_FIXTURE` = the assignment above; reds in tests/test_capacity_bare_fails_a1.py (written first). NOT RUN.

**Confirmed by A+B (relayed 02:26Z) with one condition, folded before the run:** the purity digest is built by
subtraction, not by a keep-list: `learning_digest` = `learner_state` (every learner attribute, the plasticity
stack's rules and the RNG; only the instrument's own switch closures left out; an unknown value type refuses)
minus exactly `_fixture_active` and `_fixture_filler`. Reds first: the subtraction identity, and six stack fields
(E/I control, homeostatic cell, intrinsic, short-term, BCM meta, consolidation cascade) that the old keep-list
could not see (all six failed on it). The learning-off read red still holds under the new digest.
`learner_digest` is unchanged (spent rows cite it). **Run build re-pinned: PR 44 `80aa4908`.**
