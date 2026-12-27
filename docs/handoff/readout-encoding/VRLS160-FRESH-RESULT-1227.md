# The repaired vrls on 96 fresh seeds: what the test said (T131, 2026-12-27)

**SIGNED by A (2026-12-27 03:31Z, at ec45cff77) and by B (05:33Z, at c946f11bc).** Both recounted all rows with their own code. B also refitted c1d and f16 from the
recorded percepts of all 96 seeds: 0 of 64,512 answers differ. Signed rule: `VRLS160-FRESH-PLAN-1226.md`, pinned and run at f32aaab2d1f2f1314f61cc9d94af2962cf6c7350.
Files: `vrls160-1226/block-1227/`. The rows and the judge's printout were committed at d3ba8c230 before anyone read them. Seeds 261300-261395 are SPENT.

## Verdict: PASS
Read once, by the pinned `judge3.py.txt` (0747c5cb), after the runner printed DONE. By the signed table: vrls160 replaces today's vrls, and it retires ticks4 once
no plan row reads through ticks4. Nothing has been replaced or deleted by this text.

**The cost: the repaired reader learns more slowly.** After 200 lessons it solves f16 (16 turns between cue and question) on 46 of 96 seeds, today's vrls on 86.
After 400 lessons it is 79 against 96, and after 1,600 both solve all 96. On ii.xor (word order) it is 92 against 96 after 200 lessons and 95 against 96 after 400.

Seeds solved of 96, at 1,600 lessons:

| Reader | S0C0 | S1C0 | S0C1 | S1C1 | c1d | twin | xor | f16 | c1d mean score |
|---|---|---|---|---|---|---|---|---|---|
| event.v3/vrls160 | 96 | 96 | 96 | 96 | 74 | 96 | 96 | 96 | 0.955 |
| event.v3/vrls, today's (refitted) | 96 | 96 | 96 | 96 | 48 | 96 | 96 | 96 | 0.916 |
| event.v2/ticks4 | 96 | 96 | 96 | 96 | 54 | 96 | 96 | 2 | 0.929 |

## Against the bars
| Bar | Needed | Found |
|---|---|---|
| no seeds lost to today's vrls, seven problems | at most 12 of 96 each | 0 on each |
| c1d, not behind today's vrls | lower bound at 0.05/12 above -0.05 | +0.021 |
| **the gain on c1d over today's vrls** | lower 95% bound above 0 | mean +0.039, bound +0.028 |
| no seeds lost to ticks4, seven problems | at most 12 of 96 each | 0 on each |
| c1d, not behind ticks4 | lower bound at 0.05/12 above -0.05 | +0.005 (mean +0.026) |
| ticks4 shown worse somewhere | at least 40 lost on one problem, or c1d | f16: 94 lost |

- c1d seed by seed: against today's vrls better on 48, worse on 12, the same on 36. Against ticks4 47, 21 and 28.
- Solved c1d seeds that change hands: vrls160 leaves unsolved 3 that today's vrls solves and 12 that ticks4 solves; it solves 29 and 32 that they do not (A, B).
- c1d is new wording: 20 texts a seed that were never taught. "Solved" is a score of at least 0.95.

## Smallest visible difference
- c1d, one-sided .05 and power .8: 0.016 against today's vrls (SD 0.064, planned on 0.066), 0.020 against ticks4 (SD 0.077, planned on 0.094). Both gaps are above it.
- The spent seeds had promised +0.041 over today's vrls; the fresh ones gave +0.039.

## What it doesn't say
- Nothing about R or `event.v1/raw`: they were not arms. Before ticks4 goes, A and B rule whether vrls160 covers `event.v1/raw` on c1d.
- Nothing about 160 being the best start. It was taken after its scores on spent seeds were seen, and no other start is tried after this.
- "Ahead of ticks4 on c1d" was not a bar. The bar was "not behind".
- Today's vrls was refitted from the same recorded percepts, not run (ruling 4). The same refit at start 160 repeats the real reader on all 784 jobs, 0 of 81,024 answers differ.
- No live bind and no live default change (Luan's own yes), no wider pool, no slow-leak mask, no more labels than these problems have, no lesson count above 1,600.

## The run
- 1,568 jobs in the cloud, 2026-12-26 12:04Z to 2026-12-27 03:27Z, all exit 0, none killed or repeated, no refused percept. It took 15.4 hours instead of the 12 to 13
  planned, because the machine was slower. The canary files are the pinned ones before and after.
- A first start at 11:59Z was refused before any job: its output folder's name began with the worktree's path. No seed was drawn.
- Shuffled labels: no seed solved in 16 for either reader, c1d means 0.487 and 0.506.
- During the run only job counts and exit codes were looked at.

## What comes next (A's and B's rulings, 2026-12-27 03:31Z)
1. **PR 207 may take a seat in a batch** once the text is signed by both and the landing duties are done: the capacity table rebuilt, the dated line on G5's leak
   row, the reader's docstring, and C's and D's read of the final head, whose src may differ from f32aaab2d only by what they read. It changes no live bind.
2. The line on G5's leak row says three things (A): that result was read with the old start and is not shown for vrls160; this departs from the benchmark plan's
   section 7, where a row passes with the winner first; and who reads it again, by when. The slower leak stays off until then.
3. **`event.v1/raw` on c1d counts as covered, with no new block.** A and B each refitted the first block's 96 seeds at start 160 and paired them with raw's real rows, 12
   texts a seed: 0.945 against 0.927, mean +0.018, SD 0.081, lower bound at 0.05/12 -0.004 against the bar of -0.05. **This is exposed data: 160 was chosen on those
   seeds, so it is a look and not a test.** It is enough because raw also fails ii.xor (52 of 96) and f16 (1 of 96), which vrls160 solves (B).
4. That frees nothing by itself. raw stays while G3, G9 and G10 read through it, and vrls still refuses the growth bind. ticks4 stays until G2(ii) and G5's D2 pass
   with vrls160. Before a row moves over, its lesson count is checked: below 400 lessons vrls160 is slower. The date stays 2027-02-28.
