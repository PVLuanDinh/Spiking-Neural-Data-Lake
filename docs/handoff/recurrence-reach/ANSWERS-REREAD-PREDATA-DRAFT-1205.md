# Recurrence reach, answers re-read: pre-data DRAFT r1 (2026-12-05)

UNCERTIFIED, draft PR 31. Owed by the C+D reading of RESULT-1205.md (20:14Z). Nothing built or run.
Runs ONCE on today's posed reader as built (pre-data edit 2026-12-05 ~21:15Z below; this replaced
"after the T4 re-cut read names the reader"). `<READER>` = the PR 48 commit the shared driver runs. Seeds: brain seeds 48745-48752 (SEEDS.md line 98,
board sha256 4faf907f...e5a8e205, one read, no reserve, PENDING-REVIEW).

## Question

On problems where a posed learner is SOLVED and its answers can move at all, does the brain's
recurrent wiring (and a join-sized change of it) change answers?

## Design

- Code: posed code at `<READER>`, detached checkout, commit read from the tree; driver = run.py's
  C0 cell plus a teach-until-solved loop (written and pinned before the run, sha sent to C+D).
- Seeds: brain seeds 48745-48752 (8, fresh, board line 98), learner seeds 0, 1, 2, 3 (the factory's `seed`),
  so 32 (brain, learner) pairs per problem.
- Problems: every entry of taught_problems.PROBLEMS (the 11 of the census).
- Teaching: epochs of `learn_part_d_episode`; after each epoch an intact read of the validation split
  (`read_held`, label-free; the future split is the held-out report only). Stop at `solves_stably` (taught_problems.STABLE consecutive solved
  epoch-end reads) or at E_max = 100 epochs. Builder's choice, for C+D: E_max 100.
- Arms as in r2: NEG, ZERO, ENC0, the six single joins (seeds 7-12) and the 8-join copy, plus
  SAME: an identical re-read of the intact pool (r1, D). SAME must change zero answers, else that
  brain seed is VOID for every problem (build point 1 below).

## What counts

- A **counted cell** is a (brain seed, learner seed, problem) where the learner is fully correct on
  the validation split at the stop AND ENC0 changes at least one answer. Every other cell is NOT READ and
  listed by reason (not solved / answers cannot move).
- Per problem: **answers NOT READ** if it has fewer than 8 counted cells or they come from fewer
  than 4 brain seeds. Otherwise (r1, C+D) **REACHES ANSWERS** if reversed wiring (NEG) changes at
  least one answer in at least three quarters of the counted cells AND in at least one counted cell
  on every brain seed that has two or more counted cells (seeds with one counted cell are reported
  and do not decide; D's amendment of C's clause, flagged: C to confirm this wording); **NO ANSWER REACH** if NEG and ZERO change no answer in any
  counted cell; **MIXED** otherwise (counts toward nothing). The rate is always reported, NEG and
  ZERO separately.
- One-turn problems are a check, not a question (r1, D): any moved line or changed answer there
  under NEG or ZERO voids the HELD BY STRUCTURE label (it is re-read before use).
- Join-sized cell (report): answers changed by single joins and the 8-join copy in counted cells.
  If they change no answer anywhere, a REACHES ANSWERS label reads "REACHES ANSWERS (gross wiring
  change only; join-sized changes flip nothing)" (r1, C).
- The label is bound to `<READER>`; a later readout-encoding change re-opens it.

## What it decides

REACH_CENSUS["answers"] (feed_readout) takes the REACHES ANSWERS problems; only there may a join or
leave row's held read be cited as judging the wiring, quoting the join-sized cell. Until this runs,
joins stay off the live brain, and the first live join is Luan's own yes.

## Not here

Pool config and F32's reset are unchanged. The read-length (1 vs 2) x reset-vs-carried measurement
on posed accuracy is the posed-path owner's row.

## Confirmed (C+D, 2026-12-05 ~20:40Z); build points for the driver (D)

1. If SAME's identical re-reads differ, the read is not deterministic: that brain seed is VOID for
   every problem, not only the one where it differed.
2. Each row records the posed code hash read from the tree (as the D2 sweep does).

## Shared with the steps 6-8 read-length x reset row (C+D, 2026-12-05 ~20:50Z)

This re-read and PR 48's READ-LENGTH-RESET-PREDATA-DRAFT-1205.md (r3 5241701d) share ONE seed block
(48745-48752) and ONE driver, built by the steps 6-8 thread on PR 48 from this branch's run.py and
read.py at 379e2caf; that row's R1 cell and read-only zeroed twin are this text's ZERO arm, same stop
rule (stably solved or E_max 100), learner seeds 0-3. Both texts and both readers are frozen at named
commits and the single driver hash is confirmed by C+D before any seed. Shared void: a seed voided by
either text (e.g. this text's SAME arm) is void for both.

## Pre-data edit (2026-12-05 ~21:05Z, before any seed; C+D signed the split)

"The read split" is named: "solved" and the epoch-end reads use the **validation** split; the future
split is the held-out report only. The arms line now says what build point 1 already says (a SAME
mismatch voids that brain seed for every problem). Nothing else changes.

## Pre-data edit (2026-12-05 ~21:15Z, before any seed; C+D decided)

The T4 re-cut is VOID again, so no reader is named by it. This re-read does not wait: it binds today's
posed reader as built. `<READER>` = the PR 48 commit the shared driver runs, pinned in the driver and
refused if the checkout is dirty; the census reader string (`REACH_CENSUS["reader"]`) names the same
commit. Disclosed with the result: the label holds for that reader only, and a re-read is owed after
any readout-encoding adoption. The run still waits on the steps 6-8 driver revision + reader and C+D's
confirm.

## Reader filled (2026-12-05 ~21:45Z, before any seed; C+D signed)

READER = the git tree of `src/` at PR 48 6da37b9b:
READER_SRC = 8d7c3636b388a88cbe16f4e390a42bcf0fdd1e62 (the driver pins this tree, since a file cannot
hold its own commit; any commit whose `src/` is this tree runs the same posed code; refused if dirty
or another tree). Every `<READER>` above means this tree. The census reader string
(`feed_readout.REACH_CENSUS["reader"]`) names the same tree in this commit (red:
tests/test_join_leave.py asserts the two are equal).

Disclosed: the census itself (RESULT-1205.md) ran posed code 9ae29fd4, and the pinned tree differs
from it (R4's `read_held`, D's follow-ups). So the census labels are carried to tree 8d7c3636 only by
this re-read (D): its one-turn check on that tree is the measurement that carries the BLIND labels
over. If the check reads VOID, the five one-turn labels go to NOT MEASURED; they do not stay at
9ae29fd4. The three-turn LINES labels are re-measured by this re-read's NEG/ZERO lines on the tree.

Note (C, confirmed in code by C+D): `taught_problems._episodes` draws EVERY split of a non-combo
problem from the teach items; only c1d, ac1d (and PD-P1) have items of their own. So "solved" on a
non-combo problem means recall of taught items, on validation and future alike. Logic unchanged: the
arms are compared on the same items.

The one-turn HELD BY STRUCTURE check uses every valid R1 intact unit, not only counted cells (C+D
signed). The driver issues the posed "solved" op on a stable solve so the join arms are not refused
for an open learner; a never-solved unit keeps its join arms refused and is not a counted cell.
Driver and reader: PR 48 (steps 6-8 thread); final head and hashes are named by the coordinator's go.

## Refused arms (2026-12-05 ~21:55Z, before any seed; C+D, D's form)

A refused join arm on a counted cell drops that cell from the join line only, and the label then reads
"join flips NOT READ on n cells", never "gross wiring change only". Any refused NEG or ZERO arm on a
one-turn unit makes HELD BY STRUCTURE "NOT MEASURED" for that problem (not "stands", not VOID).
