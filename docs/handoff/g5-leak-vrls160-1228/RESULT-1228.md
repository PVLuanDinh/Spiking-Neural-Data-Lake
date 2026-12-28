# The slow-leak practice look with the repaired reader: what it showed (G5, 2026-12-28)

Used seeds 261003-261010, never evidence. Plan: PLAN-1228.md. Rows: rows/look.jsonl. 16 of 16 jobs ended clean.
Mean share right of 32 held questions, 8 seeds. "Solved" = 29 of 32 or more.

| Lessons | 64 fillers: base | slow | slow solves | 16 fillers: base | slow |
|---|---|---|---|---|---|
| 240 | 0.676 | 0.895 | 6 of 8 | 0.961 | 1.000 |
| 480 | 0.672 | 0.965 | 7 of 8 | 0.988 | 1.000 |
| 800 | 0.676 | 0.973 | 7 of 8 | 0.996 | 1.000 |
| 1,200 | 0.684 | 0.984 | 8 of 8 | 1.000 | 1.000 |
| 1,600 | 0.695 | 0.988 | 8 of 8 | 1.000 | 1.000 |

**By the rule written before the run, L = 480 lessons.** Base at 64 fillers is far below 0.90 there, so the gain can still be
shown. No curve goes down after L. More lessons do not repair base: at 1,600 it still solves 2 of 8 seeds.
At 480 the slow arm was better on 7 seeds, equal on 1 (both perfect) and worse on none.

**A correction to PLAN.** It says the no-harm margin is 0.05. That is the parked R row's margin. The signed vrls row used 0.03
(slow at least base minus 0.03, and never asked for more than 0.95). The counted plan uses the signed row's.

## Sample size (P1)
No claim. The spread at 480 lessons sizes the counted row: ROW-PLAN-1228.md.
