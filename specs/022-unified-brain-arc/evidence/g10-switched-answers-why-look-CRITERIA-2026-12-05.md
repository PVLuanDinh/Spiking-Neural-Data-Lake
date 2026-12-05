# G10 testbed: why the switched answers are not learned under the freeze — CRITERIA, written before looking

2026-12-05. UNCERTIFIED draft, not to merge. Report-only: changes no label of amendment 2, fills no rung,
decides nothing. Fixture seeds only (7 and 8900, the nofill look's two); NO dev seed is read. Nothing below is
run until both reviewers confirm this text.

## What is already known to the author (disclosed)

- Amendment 2's dev table (24 seeds): under `protect.full` and `fillfreeze` the switched last problem is not
  solved within 320 presentations; the wrong answers are GREET and GOAL only.
- One fixture run was already seen while building (seed 7, three problems, as built): `fillfreeze` and
  `protect.full` unsolved at 320 with GREET and GOAL answering; cell `a` solved at 24. That run is the
  reproduction below for seed 7; seed 8900 has not been run.
- The nofill look: as found, problem 1 builds a margin of about +1 on the always-on filler lines for the two
  taught label neurons.
- Code as built (read, not run): the put-back restores the held lines on EVERY output neuron's row, the two
  new answers' neurons included.

## Setting

Stream A's words, world 0, the first three problems, the third taught with the switched pair (INTEROCEPT,
MEMORY); rate 0.06; cap 320 unless a line says otherwise. Cells `protect.full` and `fillfreeze`. Every variant
is a switch on the look's own learner instance, applied only from the start of the switched problem; the
instrument's cells are not changed.

## Reads, in this order

R0, reproduction. As built, both cells, both seeds: the switched problem unsolved at 320, wrong answers the old
pair. If this fails on either seed in a cell, the look says "the fixture does not show the effect in that
cell on that seed" and reads nothing further for it.

R1, the prediction that can fail (frozen-bias explanation). Two variants:
- RELEASE: from the start of the switched problem the always-on filler lines are no longer put back on any
  row (word lines of earlier problems stay held where the cell holds them).
- NEVER: the same three problems with fillers never trained (`combined` for `protect.full`; `frozenfill` rule
  from the start for `fillfreeze`).
Prediction: under RELEASE and under NEVER the switched problem is solved within 320 on both seeds. If RELEASE
leaves it unsolved on either seed, "the frozen filler lead of the old pair is what blocks" FAILS for that
cell and is reported as failed.

R2, reviewer B's hypothesis (the put-back also binds the new pair's own neurons). Two one-sided variants:
- NEW-ROWS-FREE: the put-back skips the rows of the two new answers' neurons only; the old pair's rows and
  every other row stay put back as built.
- OLD-ROWS-FREE: the put-back skips the rows of GREET and GOAL only; the new pair's rows stay put back.
Readings, fixed now: solved under NEW-ROWS-FREE and not under OLD-ROWS-FREE = B's hypothesis holds (the new
pair cannot build weight on lines that are put back on its own rows). Solved under OLD-ROWS-FREE and not under
NEW-ROWS-FREE = the old pair's frozen lead is the block and the new rows are not. Solved under both = either
release suffices. Solved under neither while RELEASE solves = both are needed. Any other pattern is reported
as unexplained.
Measured beside it, as built, per seed and cell: for each of the four neurons (GREET, GOAL, INTEROCEPT,
MEMORY) the summed weight on the always-on filler lines and on the switched problem's own word lines, before
the switched problem and at the cap; and the smallest gap, over the four items, between the correct new
answer's drive and the best old answer's drive at each of those two times.

R3, slow or blocked. As built, ONE run per cell per seed at ten times the cap (3,200 presentations). Solved =
"slow", with its cost. Unsolved = "not within 800 passes", with the gap of R2 at 320 and at 3,200: a gap that
has not shrunk by at least half is reported as "no progress seen"; otherwise "shrinking, unsolved". Never
"never".

R4, retention under each variant: items of the first two problems lost at the end (the variant that learns
the new pair is expected to pay here if it releases what protected them; reported, no prediction).

## What the look may and may not say

It may say which of the fixed readings above was seen on two fixture seeds. It may not rename any amendment 2
label, claim anything for dev seeds, or propose a rule as shown; a rule suggested by it is a candidate for a
separately pre-registered read.

## Sample size (P1)

(Heading added 19:06Z for the sample-size gate, after both reviewers confirmed the text at c89303e and before
any run; the words below are unchanged.) Two fixture seeds, no inferential claim, no interval; every
statement is "seen on both", "seen on one" or "not seen".
Fields the gate asks for, each as it applies to a report-only look: measured SD: none taken (two seeds, no
spread is read). Effect: none claimed. Target: none (no power, no test). Looks: one launch, one look.
Spending: none. Futility: a variant that shows nothing is printed as such and nothing further is tried. Cap:
the two fixture seeds.
