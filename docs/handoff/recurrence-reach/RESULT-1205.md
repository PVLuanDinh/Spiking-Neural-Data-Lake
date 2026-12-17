# Recurrence reach: result r1 (2026-12-05, pre-data text r2 at 1964d28b, driver 328fb71d)

UNCERTIFIED, draft PR 31. Posed code 9ae29fd4 (clean tree), brain seeds 100-107, 10 teach
epochs, 11 problems, 0 bind errors, the R2 latch never closed, no seed VOID (ENC0 moved lines and
NEG/ZERO had other params and moved lines at T_in 2 on every seed and problem). Rows: out/,
reader read.py, its output READ-OUTPUT.txt.

| Problems | Turns | Label | NEG lines moved (min-max over seeds) | answers changed |
|---|---|---|---|---|
| ii.xor, ii.twin, aii, c1d, ac1d | 1 | **BLIND** | 0 (0 membrane values too) | 0 |
| i.S0C0, i.S1C0, i.S0C1, i.S1C1, U, U_S | 3 | **REACHES LINES, answers NOT READ** | 170-242 of 2048 (ZERO 96-151) | NOT READ (see below) |

Answers (r1, C+D reading 20:14Z): no learner is solved in any of the 88 cells. The encoder control
(ENC0) changes an answer in only 14 of the 48 three-turn cells (17 of 40 one-turn); elsewhere the
unsolved learner gives one constant answer, so answers are NOT READ wherever ENC0 flips none (34
three-turn cells). Report only (C's post-hoc count): in the 14 live three-turn cells, reversed or
zeroed wiring changes an answer in 13. The answers question is owed to a re-read with solved
learners (ANSWERS-REREAD-PREDATA-DRAFT-1205.md), run once after the T4 re-cut read names the reader.

Held read today (merged (a2), C+D): on the five 1-turn problems it is HELD BY STRUCTURE / NOT READ,
pinned by a red that fails when read length or carry changes, so the label is re-read then; on the
six 3-turn problems it is reported, not counted. In both cases a join or leave row's held read
judges nothing about the wiring today and may not be cited as no-harm evidence; a lost held item
still holds the join or leave. The transaction stays as built; today's protection for a join is the
pool-level m=320 read plus the wait while a problem is open. No change to the pool config or F32's
reset on this evidence (the read-length x reset-vs-carried row on posed accuracy is the posed-path
owner's).

Cause, 1-turn problems: carried with no reset (C1) moves 63-100 of 1024 lines (c1d/ac1d 778-1023 of
8192) and T_in 2 (C2) moves 21-93 (c1d/ac1d 390-582), so each change alone restores reach; scaling
the weights x16 (C3) moves 0. By the text's rule the block is the first tick after a reset: with
T_in 1 the read is that tick, and no earlier spike exists for recurrence to deliver. Magnitude is
not the cause.

Join-sized cell (report): on 1-turn problems, single joins and the 8-join copy move 0 lines. On
3-turn problems a single join moves at most 2-9 born lines, the 8-join copy 0-27 of 2048, and
answers changed in 2 of 48 (seed, problem) cells (i.S1C0 seed 100: 3; i.S1C1 seed 103: 2).

Disclosures:
- The learners are not solved: intact correct is near chance (for example ii.xor 0-2 of 4, i.* about
  4 of 8). Answer counts are from 10-epoch unsolved learners, learner seed 0 on every brain seed.
- The six 3-turn problems read the same turn texts on a seed, so their line counts are identical;
  only answers differ.
- REACHES LINES is bound to the reader at 9ae29fd4 and is re-read after any readout-encoding change
  (T131).
