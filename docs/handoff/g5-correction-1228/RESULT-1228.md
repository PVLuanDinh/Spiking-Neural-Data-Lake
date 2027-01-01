# The correction rule, item step: what the looks showed (G5, 2026-12-28)

DRAFT. Spent seeds 261300-261315, 16 seeds x 32 corrections. A practice look, never evidence. Rules: PLAN-1228.md.
CLEAN = the text reads its new answer and no other saved answer changed. Bar: 29 of 32 clean on 14 of 16 seeds, c1d only.

## Looks 1 and 2: the ways, on copies of a taught reader
| Problem, reader | Way | Seeds at the bar | Clean of 32, by seed | Other saved answers moved, mean (most) | Never-taught answers changed, mean |
|---|---|---|---|---|---|
| c1d, vrls160 | plain | 16 of 16 | 32 on every seed | 0 (0) | 0.64 of 20 |
| c1d, vrls160 | replace / rebuild | 16 of 16 each | 32 on every seed | 0 (0) | 1.43 / 1.45 of 20 |
| c1d, vrls160 | replay | 0 of 16 | 0, once 1 (text not fixed) | 0 (0) | 0.59 of 20 |
| c1d, raw | plain | 0 of 16 | 3 to 14 | 2.92 (15) | 4.50 of 20 |
| c1d, raw | replay | 16 of 16 | 32 on every seed | 0 (0) | 1.22 of 20 |
| c1d, ticks4 | plain | 0 of 16 | 0 to 17 | 2.41 (15) | 8.06 of 20 |
| c1d, ticks4 | replay | 16 of 16 | 32 on every seed | 0 (0) | 1.80 of 20 |

Control `same` on c1d: no other saved answer moved for any reader. Lessons, median: vrls160 plain 54, raw and ticks4 replay 96.

**f16, vrls160, reported only.** plain fixed every text and was clean 32 of 32 on 9 of 16 seeds; the others were 31, 31, 29, 28, 20, 16
and 6. The `same` control moved answers on the same seeds (13 and 17 of 32 clean at worst), so part of this is any extra lesson,
not the correction. replace, replay and rebuild left the text unfixed: it has one past lesson, too little to swing it.
Two seeds (261304, 261309) start with 1 and 4 wrong saved answers.

**Reading.** No single way passes on all three readers, so the built correction is plain first, then passes over the other
saved texts only if one moved. That mix was not one of the ways measured above, so look 3 measures it as built.

## Look 3: the built `correct_posed` (commit 897a23a7c)
Every answer was read again after each call, apart from the call's own count.

| Reader | `one`: clean of 32 | `pile`: clean of 8, in a row | Refused (`correct_held`) | Never-taught answers changed: per correction, after the pile of 8 | Lessons, median (most) |
|---|---|---|---|---|---|
| vrls160 | 32 on all 16 seeds | 8 on all 16 seeds | 0 | 0.64 of 20; 1 to 7 of 20 | 54 (59) |
| raw | 32 on all 16 seeds | 8 on all 16 seeds | 0 | 2.24 of 20; 2 to 9 of 20 | 64 (257) |

Both readers meet the bar on both parts. ticks4 ran on 2 seeds (32 and 32 clean, 8 and 8) and was then dropped.

**What it does not show.** No correction was refused, so the held branch was seen only in a test with a planted fault. c1d only, no
grown units, spent seeds. Never-taught answers do change, and corrections add up: after eight, up to 9 of 20 on raw. A limit on
that is owed before live use.

Two faults of mine on the way, neither in a counted row: the first script version (PLAN, "Fault in this script"), and a queue
restart without the source path, where every job stopped with an error before writing a row.

Rows: rows/looks12.jsonl and rows/look3.jsonl (one line a run; `sum.py.txt` prints the tables).

## Sample size (P1)
No claim. The looks only size a counted test on fresh seeds.

## Looks 4 and 5: a problem that grew units (used seeds 9900-9907)
c1d on raw, taught and grown by the engine's own loop (9 units, once 18). Look 4: 32 of 32 and 8 of 8 clean on all 8 seeds, nothing
refused. Look 5 added settling passes: also clean, fewer never-taught changes for one correction, the same after eight. Numbers and the
counted row: ROW-PLAN-1228.md. "Never taught" there counts 12 texts a seed (`never_taught()`); look 3 above counted 20.

## Look 6: all 32 texts corrected, one after the other (used seeds, practice, no bar)
`look6.py.txt`, 8 seeds x 2 orders of the texts for each reader, 1,024 corrections. `sum6.py.txt rows/look6.jsonl` prints the table.

| In a row | vrls160: never-taught changed, mean of 12 (fwd / rev) | own lessons, median | grown: never-taught changed | own lessons |
|---|---|---|---|---|
| 1 | 0.8 / 1.0 | 54 / 55 | 0.9 / 0.8 | 2 / 2.5 |
| 8 | 3.0 / 2.0 | 63.5 / 66 | 3.2 / 2.4 | 5 / 2.5 |
| 16 | 4.6 / 4.9 | 86.5 / 94 | 6.5 / 5.9 | 6 / 2 |
| 24 | 5.5 / 5.6 | 118 / 129.5 | 9.4 / 9.2 | 4 / 2.5 |
| 32 | 8.4 / 6.9 | 163 / 172 | 11.1 / 11.6 | 2 / 2 |

- **It refuses rarely.** 4 of 1,024 were refused: grown seed 9901 (17th and 28th in one order, 27th in the other) and vrls160 seed 261304
  (32nd). Each time the stop was 50 passes over the other texts, never the 1,600 lessons on the text (most used: 412).
- **A refusal harms nothing,** and the next correction works. This is the first time the refusing branch ran without a planted fault.
- **No saved answer moved** in any step, refused or not.
- **Never-taught answers keep changing,** in both orders. At 32 every saved answer is the opposite of what was taught first, so nearly 12 of
  12 changed (grown) is what the corrected rule asks for. vrls160 follows less: 7 to 8 of 12. In between, no count says which
  changes are right.
- **The cost:** on vrls160 the lessons on the text itself triple from the first to the last. On grown they stay small.

What this leaves for live use: a caller must show a refusal to the teacher, and should tell them that untaught answers move. The
rule step (PR 257) is the way to say what those answers should be.
