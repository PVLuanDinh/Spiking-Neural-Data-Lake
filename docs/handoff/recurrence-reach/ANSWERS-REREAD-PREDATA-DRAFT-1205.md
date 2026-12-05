# Recurrence reach, answers re-read: pre-data DRAFT r1 (2026-12-05)

UNCERTIFIED, draft PR 31. Owed by the C+D reading of RESULT-1205.md (20:14Z). Nothing built or run.
Runs ONCE, after the T4 re-cut read names the reader (D's timing). Two blanks are filled then:
`<READER>` (posed code commit the T4 read names) and `<SEEDS>` (fresh board seeds, claimed through
the coordinator).

## Question

On problems where a posed learner is SOLVED and its answers can move at all, does the brain's
recurrent wiring (and a join-sized change of it) change answers?

## Design

- Code: posed code at `<READER>`, detached checkout, commit read from the tree; driver = run.py's
  C0 cell plus a teach-until-solved loop (written and pinned before the run, sha sent to C+D).
- Seeds: brain seeds `<SEEDS>` (proposed 8, fresh), learner seeds 0, 1, 2, 3 (the factory's `seed`),
  so 32 (brain, learner) pairs per problem.
- Problems: every entry of taught_problems.PROBLEMS (the 11 of the census).
- Teaching: epochs of `learn_part_d_episode`; after each epoch an intact read of the read split
  (`read_held`, label-free). Stop at `solves_stably` (taught_problems.STABLE consecutive solved
  epoch-end reads) or at E_max = 100 epochs. Builder's choice, for C+D: E_max 100.
- Arms as in r2: NEG, ZERO, ENC0, the six single joins (seeds 7-12) and the 8-join copy, plus
  SAME: an identical re-read of the intact pool (r1, D). SAME must change zero answers, else that
  seed is VOID for the problem.

## What counts

- A **counted cell** is a (brain seed, learner seed, problem) where the learner is fully correct on
  the read split at the stop AND ENC0 changes at least one answer. Every other cell is NOT READ and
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
