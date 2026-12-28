# Correcting one saved answer: the counted row (G5, 2026-12-28)

r1, plan and freeze in one, for reviewers A and B: a signature on this commit signs both. No block seed is drawn before both
have signed.
It answers limits 2, 3 and 4 of DESIGN-1228.md. A pass turns nothing on: live use needs the owner's own yes.

## Question
A teacher says that one saved text of a solved problem has the other answer. Does `Brain.correct_posed` change that answer and no
other saved answer, one at a time and eight in a row? How many answers that nobody taught change with it?

## What runs
`row/row.py.txt`, one job a seed. Two cells, each with its own 20 fresh seeds and its own verdict. Neither can carry the other.

| Cell | Reader | How the brain gets the problem (c1d, 32 texts) |
|---|---|---|
| vrls160 | `event.v3/vrls160` | 1,600 lessons through the posed door, no unit |
| grown | `event.v1/raw` | the engine's own loop teaches it, grows units on failure, and stops when its check says solved |

From the solved state, going back to it before each step of `one` and `same`:
- `one`: each of the 32 texts corrected. Clean = journaled as `correct`, that text reads the new answer, no other saved answer moved.
  Every answer is read again by the script, apart from the call's own count.
- `same`, the control: 50 more lessons of the answer the text already has. Printed beside, never judged.
- `pile`: every fourth text corrected, eight in a row, without going back.

"Never taught" = the problem's held-out texts that no lesson used, 12 a seed, as `never_taught()` lists them.

## Bars, for each cell
1. **Clean.** A seed passes with at least 29 of 32 clean in `one` and at least 7 of 8 in `pile` (the looks' bars). At least 18 of 20
   seeds pass. A seed whose problem ends unsolved, that reads a saved answer wrong before any correction, or (grown) that needed no unit, counts
   as failed.
2. **Never-taught answers, one correction.** Changed on average, over the seeds: at most 0.10 of them.
3. **Never-taught answers, after eight.** Changed on average, over the seeds: at most 0.35 of them.

Order: VOID, NOT MET (names every failing bar), MET. `row/read.py.txt` reads the block once. Its `--selftest` plants each fault and
fails each bar alone.

**Where bars 2 and 3 come from.** Set after the practice numbers below, so they are a guard against something worse than practice,
not a finding. They do not say that such changes are right: no one has said what a never-taught text should answer after a
correction. **The sentence for the owner, whatever the verdict:** "Correcting an answer can also change answers you never
taught; in the test it changed X of 12 for one correction and Y of 12 after eight."

## Practice (used seeds, never evidence)
rows/rehearsal.jsonl: `row.py.txt` itself on 24 used seeds, all ended clean.

| Cell | Seeds that pass | Worst seed: `one`, `pile` | Never taught, one correction | After eight | Control `same` |
|---|---|---|---|---|---|
| vrls160 (261300-261315) | 16 of 16 | 32 of 32, 8 of 8 | 0.033 (0.4 of 12) | 0.203 (2.4 of 12; most 5) | 0.002 |
| grown (9900-9907, 9 or 18 units) | 8 of 8 | 32 of 32, 8 of 8 | 0.055 (0.7 of 12) | 0.250 (3 of 12; most 6) | 0 |

No correction was refused, no saved answer was wrong before, and the control moved no saved answer.

**Tried and left out** (look5.py.txt, rows/look5.jsonl; the rule-step thread's finding): more passes over all saved texts until one
pass teaches nothing. On the 8 grown seeds it cut the changes from 0.055 to 0.025 for one correction, but after eight they
stayed the same (24 and 25 changes over the 8 seeds). It would change confirmed code for no gain where changes add up.

## What a verdict may say
MET: "on c1d, with this reader, one saved answer can be corrected without moving another saved answer, singly and eight in a row,
on at least 0.7 of brains (one-sided, 5%)", with the never-taught counts beside it. Nothing about problems with fillers, larger
problems, other readers, a rule change, or a live home. NOT MET: that reader leaves `correct_posed`'s list until a new design
passes.

## Sample size (P1)
n = 20 seeds a cell. If only 0.7 of brains were clean, 18 or more of 20 would pass with probability 0.035. If 0.95 are, the chance to
pass bar 1 is 0.92; if 0.98 are, 0.99. Practice: every seed passed. Two cells, two claims, no pooled claim. One read, no early
stop, no added seeds.

## If the run stops
- **A stop from outside** (signals 1, 2, 9 or 15, full memory or disk, a lost machine): all 40 jobs run again on the same seeds in a
  new OUT. The first folder stays unread, and the result names every start.
- **Anything else** (a job that ends without a row, a canary that differs) is our own error: VOID, to A and B first, with no score
  looked at and no second start before they answer.
- No score is opened before the file DONE exists.

## The code under test
`src/` of this branch, the code E and F confirmed at f314fdabe (batch 18 carries it). If a loaded file differs on main at the time
of a live switch, A and B decide what is needed. The rule-step thread plans to let `_correct_lessons` take several texts; with
one text the lessons must stay the same, in the same order.

## Order
1. A and B sign this commit. 2. One run, about 90 minutes in the cloud. 3. One read. 4. Both sign the result.

## Freeze
- **Block:** vrls160 261417-261436; grown 9473-9492 (the growth door takes only 9000-9999). Both are held on SEEDS.md for this row.
- **Are they free?** The keeper read main and PR 251. This thread searched the heads of all 486 branches on 2026-12-28: no use of
  261417-261436. 9473-9492 appear only as G3's spares list (PR 172), never needed. Old image-network plans use `9400 + seed
  index` as a shuffle number; no index near 73 was found. The PC's other lanes, binary files and run outputs were not searched.
- **SRC_TREE** a77599d13670 is `src/` of this branch, on batch 14. It is not on main.
- The two canary rows (grown 9900, vrls160 261300) ran twice, byte for byte the same.
