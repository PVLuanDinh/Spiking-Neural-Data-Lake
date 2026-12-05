# Recurrence reach, answers re-read: pre-data DRAFT r0 (2026-12-05)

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
- Arms as in r2: NEG, ZERO, ENC0, the six single joins (seeds 7-12) and the 8-join copy.

## What counts

- A **counted cell** is a (brain seed, learner seed, problem) where the learner is fully correct on
  the read split at the stop AND ENC0 changes at least one answer. Every other cell is NOT READ and
  listed by reason (not solved / answers cannot move).
- Per problem: **answers NOT READ** if it has fewer than 8 counted cells or they come from fewer
  than 4 brain seeds. Otherwise **REACHES ANSWERS** if NEG or ZERO changes at least one answer in
  every counted cell; **NO ANSWER REACH** if neither changes any answer in any counted cell;
  **MIXED** otherwise (counts toward nothing). Builder's choices, for C+D: the 8 / 4 floors.
- Join-sized cell (report): answers changed by single joins and the 8-join copy in counted cells.
- The label is bound to `<READER>`; a later readout-encoding change re-opens it.

## What it decides

REACH_CENSUS["answers"] (feed_readout) takes the REACHES ANSWERS problems; only there may a join or
leave row's held read be cited as judging the wiring, quoting the join-sized cell. Until this runs,
joins stay off the live brain, and the first live join is Luan's own yes.

## Not here

Pool config and F32's reset are unchanged. The read-length (1 vs 2) x reset-vs-carried measurement
on posed accuracy is the posed-path owner's row.
