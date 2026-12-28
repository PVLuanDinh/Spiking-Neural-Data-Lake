# Correcting one saved answer: the counted row (G5, 2026-12-28)

DRAFT r0, for reviewers A and B. Not frozen: no block is claimed, and the scripts refuse every block seed until it is.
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
   seeds pass. A seed whose problem ends unsolved, or that reads a saved answer wrong before any correction, counts as failed.
2. **Never-taught answers, one correction.** Changed on average, over the seeds: at most 0.20 of them.
3. **Never-taught answers, after eight.** Changed on average, over the seeds: at most 0.40 of them.

Order: VOID, NOT MET (names every failing bar), MET. `row/read.py.txt` reads the block once. Its `--selftest` plants each fault and
fails each bar alone.

**Where bars 2 and 3 come from.** Set after the practice numbers below, so they are a guard against something worse than practice,
not a finding. They do not say that such changes are right: no one has said what a never-taught text should answer after a
correction. **The sentence for the owner, whatever the verdict:** "Correcting an answer can also change answers you never
taught; in the test it changed X of 12 for one correction and Y of 12 after eight."

## Practice (used seeds, never evidence)
rows/rehearsal.jsonl, `row.py.txt` itself. TABLE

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
1. A and B on this text. 2. The seed keeper claims 20 + 20 seeds (proposed: vrls160 261417-261436; grown 9610-9629, since the growth
door takes only 9000-9999). 3. Freeze: BLOCK in both scripts, VRLS and GROWN in run.sh.txt, PINS and SRC_TREE filled, nothing else
changed. 4. A and B sign the freeze. 5. One run (TIME in the cloud), one read, both sign the result.
