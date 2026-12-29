# The slow leak read again with the repaired reader: result (G5, 2026-12-28)

**MET, by the frozen reader's one read. Signed by A and B (2026-12-28, on 8f7ae95ed); each recounted the 48 rows.** Plan: ROW-PLAN-1228.md r2 at a6c6278a0, signed by A
(05:34Z) and B (05:36Z) before any seed was drawn. Block 261401-261416 is spent.

The slow leak's gain and no-harm, on i.S1C0 with a 256-unit pool after a restart, hold for `event.v3/vrls160` at 480 lessons.

| Bar | Result | Needed |
|---|---|---|
| Slow mean, 64 fillers | 0.936 (95% interval 0.902 to 0.969: met with little room) | at least 0.90 |
| Mean gain, 64 fillers | 0.654 to 0.936, +0.281 (95% interval +0.18 to +0.38) | at least +0.10 |
| Sign test over seeds | 13 up, 1 down, 2 equal; p = 0.0009 | below 0.05 |
| No harm, 16 fillers | 0.984 to 1.000 | at least 0.95 |
| Shuffled control | 0.482 base, 0.523 slow | at most 0.625 |

**Read 0.936 with its limit (added 2026-12-29, reviewer B):** it is for four filler words at one fixed length. With 24 filler words, still at 64 fillers, the slow quarter
gets 0.822 in practice (spent seeds, 1,600 lessons; today's pool 0.491). A later registered read with 24 filler words, mixed lengths and new words is in draft PR 311: MET only for new
brains, for reads from rest, and for events of up to about 80 steps.

| Seed | 64 fillers: base, slow (of 32) | 16 fillers: base, slow |
|---|---|---|
| 261401 | 30, 32 | 32, 32 |
| 261402 | 32, 32 | 32, 32 |
| 261403 | 17, 29 | 32, 32 |
| 261404 | 32, 31 | 29, 32 |
| 261405 | 19, 30 | 32, 32 |
| 261406 | 20, 31 | 31, 32 |
| 261407 | 14, 30 | 32, 32 |
| 261408 | 20, 30 | 30, 32 |
| 261409 | 18, 28 | 32, 32 |
| 261410 | 15, 26 | 31, 32 |
| 261411 | 17, 32 | 32, 32 |
| 261412 | 26, 30 | 32, 32 |
| 261413 | 32, 32 | 32, 32 |
| 261414 | 14, 27 | 32, 32 |
| 261415 | 14, 27 | 31, 32 |
| 261416 | 15, 32 | 32, 32 |

**The slow leak does not make the problem perfect.** With it, 12 of 16 seeds reach 29 of 32 (the "solved" mark), against 4 without.
Seed 261404 lost one answer. The mean, 0.936, is a little below practice (0.965) and 0.036 above its bar.

## The run
- One start, 05:38Z to about 06:11Z, in the cloud, PROCS=4, from a clean checkout of a6c6278a0. 48 of 48 jobs ended with code 0. It took
  33 minutes, not the 15 the plan guessed.
- The three fixture rows and the repeat of gain.f64 261401 matched byte for byte.
- Rehearsal jobs of another row were paused in memory on the same machine; they used no processor time.
- block/ holds the 48 rows and their exit codes, ENV.txt, the repeat and the reader's print.

## What it does not say
- Nothing about other problems, larger pools, other readers or a live home. **The mask stays off everywhere.** A pass meets row 3 of
  docs/handoff/G5-LEAK-MASK-OWED-1224.md only; rows 1 and 2, and the owner's own yes, stand between it and any home.
- The run used batch 14's code (`src/` tree e96954284f89, commit 4f9157675). Batches 13 to 15 reached main together on 2026-12-28 as
  0b5926467, whose `src/` differs in 13 files. The row loads some of them (engine/brain.py, substrate/home.py). So its scripts ran
  again on 0b5926467 with the fixture seed and the 8 used practice seeds: **all 27 rows are the same, byte for byte.** No block
  seed was drawn again. **A and B, 2026-12-28 16:46Z: enough, the result stands for main 0b5926467.** A asked for proof of which code
  ran. The first run had not noted it, so all 27 rows ran once more (16:49Z to 17:22Z): HEAD 0b5926467, `src/` tree 24ce0e4f42cb, no
  local change in `src/`, and each main process listed the files it had loaded. All 197 Python modules lie in that worktree's `src/` and
  equal main's, 7 of the 13 changed files among them; the one other module is the compiled `_native`, whose sources did not
  change. The 27 rows are the same again. Whoever switches the mask on for a home runs these rows once more on that code.
- Earlier use of the seeds was searched for in main, this branch, the lanes' text files, the memory folders and all 486 branch heads.
  The PC's other lanes, binary files and run outputs were not searched.

## Sample size (P1)
n = 16 seeds, as planned; one read, no added seed.
