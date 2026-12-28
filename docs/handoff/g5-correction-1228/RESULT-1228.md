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
saved texts only if one moved. That mix was not one of the ways measured above. Look 3 measures it as built.

## Look 3: the built `correct_posed`
Running. To be filled when all 48 runs are in, whatever they say.

Rows: rows/looks12.jsonl (one line a run; `sum.py.txt` prints this table).

## Sample size (P1)
No claim. The looks only size a counted test on fresh seeds.
