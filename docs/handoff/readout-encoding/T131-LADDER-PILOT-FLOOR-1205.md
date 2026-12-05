# T131 width ladder dev pilot: the floor rule fired (2026-12-05), work stopped

UNCERTIFIED draft (PR 46), not to merge. Exposed seeds only, and no bar is judged. The rules this pilot was run under
are T131-LADDER-SIZING-DRAFT-1205.md sections 2 and 7 (C and D's conditions, committed at a68b9b8d before the pilot
started). Rows: t131-ladder-pilot/ladder_pilot_<seed>.json. The partial read is in pilot_read_partial.json.

## What happened

- The pilot started on all 34 exposed seeds, 3 processes at a time. The first three seeds (48282, 48283, 48284)
  finished after about 20 minutes.
- On those three, **R's A-before was 0.52 to 0.605 at every rung**, after 60 epochs of A. The rung means were 0.563,
  0.567 and 0.590. E.S1's were 0.99 to 1.00.
- The floor rule in section 2 says that if R's mean A-before at any rung is below 0.70, the text returns to C and D.
  For the 34-seed mean to reach 0.70, the other 31 seeds would each need to average about 0.71, above every value
  seen so far.
- **So I stopped the pilot** rather than spend about 3.5 more hours on a rule that has already fired. Seeds 48285 to
  48712 were cut off and have no rows. The pilot read uses three seeds and is a planning read only.
- This matches the contest's T3, where R read 0.50 on the planted gate data: R does not learn planted 0.8/0.2 data at
  any width tried. The ladder's comparator therefore has nothing to lose, and E.S1-drop-minus-R-drop compares E.S1
  against a reader that never learned A.

## Pilot table (3 seeds, means)

| rung | R A-before | E.S1 A-before | R B acc | E.S1 B acc | R drop B60 | SD of d at B5 / B25 / B60 | seconds per cell, R / E.S1 |
|---|---|---|---|---|---|---|---|
| 256 | 0.563 | 0.990 | 0.592 | 0.988 | 0.052 | 0.044 / 0.015 / 0.121 | 8 / 3 |
| 2,048 | 0.567 | 0.998 | 0.590 | 0.998 | 0.077 | 0.030 / 0.029 / 0.052 | 69 / 21 |
| 16,384 | 0.590 | 1.000 | 0.577 | 1.000 | 0.088 | 0.051 / 0.039 / 0.026 | 640 / 193 |

- Teeth rule: R's drop at B60 is at least 0.05 at every rung, so it does not fire. That drop is from a reader near
  chance, so it is mostly noise.
- B learned (C's condition): E.S1's B accuracy is above R's at every rung.
- E.S1's own drop: at most 0.08 on any cell of the three seeds; 0.000 on most cells at 2,048 and 16,384.
- **Cost, re-measured under load:** R at 16,384 takes about 640 s per cell when 3 processes share the 4 cores, so one
  seed takes about 15 minutes of wall time at 3 processes. 330 seeds would take about 28 hours, not the 19 written in
  d0.

## For C and D (options; the choice is theirs)

1. **Bound E.S1's own drop, not the difference against R.** The bar would be: one-sided 95% upper bound of E.S1's
   mean drop at most 0.05 per rung and length. R would run beside for report only, on a subsample if cost matters.
   P4b's never-forget question is about the reader being adopted. This is my recommendation, since it needs no new
   task, and dropping R from most seeds cuts the block's cost by about three quarters.
2. Keep the paired bar but change the task to data R learns (for example a Part D problem R solves, such as PD-P1 or
   i.S0C0). R solved those on only 158 and 122 of 320 seeds, so the floor would still bite on many seeds.
3. Normalise each drop by that reader's room above chance. This is unstable when R is near chance.

Any of these changes section 5 of the frozen text, so it needs a dated amendment signed by both reviewers. No block
has been claimed and no fresh seed has been read.
