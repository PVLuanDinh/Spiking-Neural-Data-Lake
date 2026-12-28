# Correcting one saved answer: result of the counted row (G5, 2026-12-28)

**MET in both cells, by the frozen reader's one read.** **Signed by A and B (08:47Z, on 512973601); each recounted the 40
rows.** Their notes are in the text. Plan and freeze: ROW-PLAN-1228.md at
6c4dbb577, signed by A (07:02Z) and B (07:27Z in their file) before any seed was drawn. Seeds 261417-261436 and 9473-9492 are spent.

On c1d, with either reader, one saved answer can be corrected without moving another saved answer, singly and eight in a row, on at
least 0.7 of brains (one-sided, 5%).

| Bar | vrls160 | grown (raw, with grown units) | Needed |
|---|---|---|---|
| Seeds that pass | 20 of 20 | 20 of 20 | 18 of 20 |
| Never-taught answers changed by one correction, mean | 0.035 (0.4 of 12) | 0.049 (0.6 of 12) | at most 0.10 |
| The same after eight corrections, mean | 0.158 (1.9 of 12) | 0.242 (2.9 of 12) | at most 0.35 |

**Beside the bars**

| | vrls160 | grown |
|---|---|---|
| Single corrections clean | 640 of 640 | 640 of 640 |
| In a row clean | 160 of 160 | 160 of 160 |
| Worst single correction, never-taught answers changed | 3 of 12 | 4 of 12 |
| Worst seed after eight | 3 of 12 | 5 of 12 |
| Control `same`: never-taught changed, mean | 0.007 | 0 |
| Lessons for a single correction, median (most) | 54 (61) | 65 (288) |

No correction was refused, no saved answer was wrong before, and the control moved no saved answer. Every seed was solved, and
every grown seed had grown units (9 units on 11 seeds, up to 45), so no seed had to be named apart.

**Changes to never-taught answers add up.** Mean changed after the first to the eighth in a row, of 12: vrls160 0.35, 0.7, 1.0, 0.8, 1.1,
1.4, 1.55, 1.9; grown 0.5, 0.25, 0.5, 0.9, 1.5, 2.05, 2.45, 2.9. They had not levelled off at eight. Bar 3 says nothing about nine.
35% (vrls160) and 40% (grown) of the single corrections changed at least one.

**Later corrections in a row cost more: clearly for vrls160, more weakly for grown.** The same text took about 2.4 times (vrls160) and
1.4 times (grown) as many lessons in a row as alone (B's and A's comparison; the order of texts was fixed, so place and text are mixed
otherwise). The most was 1,020, for the sixth in a row on seed 261420. That count includes the passes over the other 31 texts. A
correction has two stops: 1,600 lessons on its own text and 50 passes. These rows don't show which would come first.

**The control on grown is no control.** That reader takes no lesson once a text leads by its margin: on used seed 9900 none of the
1,600 control lessons changed it. So its 0 means "nothing was taught". On vrls160 every control lesson changes the reader.

**The sentence for the owner:** "Correcting an answer can also change answers you never taught. In the test, about 4 in 10 corrections
changed at least one of 12 such answers (at most 4). After eight corrections, 2 to 3 of 12 had changed on average (at most 5)."

## The run
- One start, 07:19Z to 08:45Z, in the cloud, PROCS=4, from a clean checkout of 6c4dbb577. 40 of 40 jobs ended with code 0.
- Both canary rows matched byte for byte. row/block/ holds the 40 rows, their exit codes, ENV.txt and the reader's print.

## What it does not say
- Nothing about problems with fillers, larger problems, other readers, a rule change, or a live home. **`correct_posed` stays off on the
  live home;** the first live use needs the owner's own yes and DESIGN-1228.md's open limits (first: cost grows with saved texts).
- No one has said what a never-taught text should answer after a correction, so a change there is counted, not judged. No correction
  was refused, so the refusing branch has still been seen only in a test with a planted fault.
- The code is this branch's `src/` (tree a77599d13670), on batch 14, not on main. If a loaded file differs on main at a live switch, A
  and B decide what is needed.
- Earlier use of the seeds: searched as the plan's freeze section says; the PC's other lanes, binary files and run outputs were not.

## Sample size (P1)
n = 20 seeds a cell, as planned; two cells, two claims, one read, no added seed.
