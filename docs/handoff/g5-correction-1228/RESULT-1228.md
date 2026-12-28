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
