# T131 width ladder: result of the one reading (2026-12-06)

UNCERTIFIED draft (PR 46, branch claude/project-thread-6ycc2d), not to merge. Fixture pools and fixture seeds. Nothing is
adopted by this note, and any live use of the event code is Luan's own yes. Reviewers C and D SIGNED the reading
(2026-12-06 10:55Z): all three rungs pass and the claim binds to 16,384 lines on fixture pools; both recomputed it from
the 244 files.

- Text: section 5 of T131-CONFIRMATORY-PREREG-DRAFT-1205.md (frozen at b34a8360), as amended by amendment 1 with F1
  form Y (T131-LADDER-SIZING-DRAFT-1205.md sections 7-10). Dated errata lines in CONTEST-ERRATA-1205.md cover the
  stricter binding reading, the piece-1 check and the no-edit fallback.
- Seeds 49143-49386 (SEEDS.md line 103), 244 seeds. R ran report-only on 49143-49166. The run took 8 pieces between
  23:02Z Dec 5 and 11:00Z Dec 6, each under 2 hours.
  - 244 finished, 0 crashed, 0 cut-offs.
  - The count check matched after every piece (finished files = .attempt files, no .cutoffs, no leftover temporary
    homes).
  - The driver behaved as written, so the no-edit fallback was never used.
  - The last seed ran in a short eighth piece because of the 20-minute no-start rule.
- Runner hash in all 244 files: a30e23fe... = LADDER-RUNNER-PIN. Reader 2e123eeb... = the pin. No presentation was
  refused. The read ran once, after every seed had exited.
- Files: t131-ladder/ladder_seed_<seed>.json (plus attempt markers), t131-ladder/ladder_reading.json,
  t131-ladder/piece*.out.

## The reading, by the pre-written rule

**All three rungs PASS. The claim binds to 16,384 lines.** At B60, every rung has B learned (E.S1's mean plain B
accuracy is at least 0.90) and the twin has teeth. The one-sided 95% upper bound of E.S1's mean plain drop is at most
0.05.

| rung | status | plain drop B60: mean / SD / upper bound | mean B acc B60 (min) | twin drop B60: mean / lower bound | seeds with net drop > 0 / items lost | largest single drop |
|---|---|---|---|---|---|---|
| 256 | PASS | +0.026 / 0.042 / +0.031 | 0.989 (0.91) | 0.935 / 0.928 | 182 / 1,568 | 0.195 |
| 2,048 | PASS | +0.013 / 0.043 / +0.017 | 0.997 (0.90) | 0.942 / 0.931 | 51 / 726 | 0.24 |
| 16,384 | PASS | +0.016 / 0.058 / +0.022 | 0.997 (0.92) | 0.939 / 0.927 | 34 / 859 | 0.33 |

- No seed has B accuracy below 0.90 at B60 at any rung. The sensitivity line (the bar without such seeds) therefore
  equals the bar. It is a sensitivity line only, never the decision (C).
- B25 named cell: it would not have qualified at any rung. The twin's drop at B25 is 0.091 / 0.049 / 0.036 (no
  teeth). Its upper bounds are -0.005 / -0.002 / -0.001.
- Report cells:
  - B5 and B25 plain drops are -0.007 to -0.002 (A improves during B).
  - Mean plain B accuracy is 0.63 / 0.72 / 0.77 at B5 and 0.945 / 0.994 / 0.997 at B25.
  - The twin's B accuracy is about 0.04 at B5 and about 0.27 at B25.
- R (report-only, first 24 seeds, near chance on this data, not a comparator): A-before 0.59 at every rung; drop at
  B60 0.074 / 0.071 / 0.068.

## Sentences this result must carry (C and D, written before the run)

- (C) A pass means no loss beyond 0.05, never "never forgets". In this block 220 / 53 / 34 of 244 seeds lost at least
  one item (at 256 / 2,048 / 16,384), and per-item losses stand beside the bar (above). (Corrected after D's check:
  the table's 182 / 51 / 34 counts seeds with a positive NET drop, not seeds that lost an item.)
- (D) At these SDs the bar almost surely passes if the mean stays near zero, so the result's weight rests on the teeth
  rule and the B-learned rule. Both held at every rung, by wide margins.

## Flag for C and D: the tail widens with width (post hoc, not in the rule, reported because it is plain in the data)

- As width grows, FEWER seeds lose anything (182, then 51, then 34), but the seeds that do lose, lose MORE:

| rung | seeds with drop > 0.05 | > 0.10 | > 0.20 | top 5 drops |
|---|---|---|---|---|
| 256 | 46 | 16 | 0 | 0.16, 0.16, 0.165, 0.195, 0.195 |
| 2,048 | 26 | 15 | 3 | 0.17, 0.20, 0.205, 0.24, 0.24 |
| 16,384 | 22 | 19 | 7 | 0.23, 0.245, 0.31, 0.32, 0.33 |

- The SD of the drop rises from 0.042 to 0.058. In the 34-seed pilot it was 0.013 at 16,384, so the pilot did not
  see this tail.
- The losses are seed-specific. Of the 19 seeds above 0.10 at 16,384, 15 are also above 0.10 at 2,048 and 15 at 256
  (strict >; corrected from 16 after C and D's recount).
- The mean stays near +0.02, so the bar passes as written. But a per-seed loss of up to a third of the taught items
  at 16,384 is the forgetting risk that S1's growing step was suspected of (the T4 ruling at 19:26Z Dec 5). This
  result does not rule it out for single seeds, and it grows from 2,048 to 16,384.
- Reading it as a scale trend is not licensed: both trend rules are report-only and no rule for the tail was written
  in advance. A sized look at the tail (which seeds, why, and whether it keeps growing above 16,384) would need its
  own text.

## What this result does not say

- **It licenses no live use.** First live use of E.S1 stays Luan's own yes, after the owed pre-adoption items (O(F)
  deposit, refuse-by-name for the five dropped base behaviours, carrier-probe twin, ENCODING constant).
- The claim binds to 16,384 lines on fixture pools. Millions of units need their own rung.
- It is not a benefit claim, and it is not "never forgets".
- R is not a comparator here.

## Reviewers' rulings on the flag (C and D, 2026-12-06 10:55Z)

- The flag opens a row, because it touches P4b. A sixth pre-adoption item is added: **"E.S1 per-seed loss tail row"**.
  There is no first live use at any width until that row is pre-registered and read.
- The row needs a per-seed bound fixed first, a mechanism read on the named losing seeds (spent seeds as dev), and the
  next rung up. Draft: T131-TAIL-ROW-PREREG-DRAFT-1206.md.
- Post-hoc pointers, hypotheses only:
  - C: the drop tracks the seed's own B accuracy (correlation -0.81 / -0.85 / -0.87), not the step-to-margin ratio,
    which suggests seed-specific A/B interference.
  - D: step size barely varies within a rung and does not track the drop (correlation -0.07 / -0.09), so the cause
    is unknown.
- No re-read of this block.
