# G10 held-item margins under `combined` (2026-12-05) — report only, for the Part 2(b) debate

UNCERTIFIED draft, not to merge. Asked by the coordinator for the reviewers' round 2 on Part 2(b) (does the
smallest held margin shrink as the held set grows?). Fixture seeds 7 and 8900 only; no board seed; decides
nothing. Code: PR 44 at e321b59 (`margins5`, `held_margins`), committed before it ran. Rows:
`g10-held-margins/walk.jsonl`.

What is read: stream B under `combined` with amendment 4's 17 problems and forms; before each sitting, for
every item of every problem held so far, the drive of its answer minus the largest other drive (learning
off, class encoder, so the instrument's line sets are not written). Units: the learner's drive units.

| position (problems held) | items held | seed 7 min | seed 7 median | seed 8900 min | seed 8900 median |
|---|---|---|---|---|---|
| 1 | 4 | 0.155 | 0.164 | 0.122 | 0.159 |
| 2 | 8 | 0.041 | 0.164 | 0.061 | 0.159 |
| 3 | 12 | 0.018 | 0.164 | 0.028 | 0.159 |
| 4 | 16 | 0.0095 | 0.164 | 0.018 | 0.159 |
| 5 | 20 | 0.0063 | 0.161 | 0.012 | 0.159 |
| 6 | 24 | 0.0063 | 0.161 | 0.0089 | 0.159 |
| 8 | 32 | 0.0063 | 0.157 | 0.0089 | 0.159 |
| 12 | 48 | 0.0063 | 0.134 | 0.0089 | 0.159 |
| 13 | 52 | 0.0063 | 0.134 | 0.0089 | 0.159 |
| 14 | 56 | 0.0063 | 0.111 | 0.0089 | 0.117 |
| 16 | 64 | 0.0063 | 0.083 | 0.0089 | 0.084 |

No held item at or below 0 at any position (every held item right, as amendment 4's 0 losses say).

Section 0's code fact, checked ad hoc on the same two seeds with the same functions (not a filed row): the
largest change of any held item's margin after it was first read, over all later positions, is exactly 0.0
on both seeds. Once held, an item's margin does not move under `combined`.

Read beside the crux, deciding nothing:
- Because held margins are frozen, the smallest held margin can only fall when a newly held item's own margin
  is smaller. Here it fell 16-25 fold over the first 5-6 problems (0.155 to 0.0063; 0.122 to 0.0089) and
  then did not move over the next 10 to 11 problems.
- The median falls once problems with new answers are held (positions 14-16: 0.16 to 0.08).
- A P-R2 budget set by the smallest margin would be about 4-7% of the median margin from the fifth problem
  on, on both seeds. Whether it keeps falling over a longer stream is not shown (17 problems, two seeds).

## Sample size (P1)

A fixture read, not a measurement. measured SD: none. effect: none claimed. target: 2 fixture seeds. looks:
one. spending: none. futility: none. cap: 2 seeds.
