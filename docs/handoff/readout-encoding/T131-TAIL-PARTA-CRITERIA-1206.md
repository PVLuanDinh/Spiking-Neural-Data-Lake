# T131 tail row, part A: mechanism read criteria (2026-12-06), written before any measure is computed

UNCERTIFIED draft (PR 46), not to merge. Dev only, on spent seeds; no fresh seed is read. This file follows the frozen
tail row text (T131-TAIL-ROW-PREREG-DRAFT-1206.md r1, frozen at 74c9d9ad, section 1). Nothing below has been computed
yet. The only numbers taken from data are the seed lists, which come from the committed ladder files.

## Seeds and sets

- **All 244 spent ladder seeds 49143-49386.** Rung read: 2,048 lines (8 pools of 256). Each seed is re-run with the
  ladder's own cell (`ladder_cell`, runner pinned at a30e23fe, reader 2e123eeb), and the measures below are taken from
  the instrumented re-run.
- **Losers L (15):** plain B60 drop above 0.10 at 2,048 in the committed files: 49143, 49146, 49194, 49202, 49204,
  49229, 49241, 49244, 49272, 49280, 49282, 49283, 49304, 49324, 49379.
- **Intervention control Z (19):** the first 19 seeds by number with zero loss at every rung (drop at most 0 and lost
  items = 0 at 256, 2,048 and 16,384): 49149, 49170, 49178, 49179, 49182, 49183, 49193, 49196, 49205, 49208, 49213,
  49215, 49216, 49223, 49246, 49276, 49279, 49285, 49299. Z is used only as the intervention control.
- **Re-run check.** Before any measure is read, the re-run's plain B60 drop at 2,048 must equal the committed file's
  value on every one of the 244 seeds. Any mismatch stops part A and is reported (an instrument fault, not a finding).

## Measures (per seed, at 2,048), with direction fixed now

- **H1a, B errors (C's hypothesis, A/B interference).** The number of B presentations, over the 60 B epochs, whose
  answer before the deposit is wrong (so the presentation deposits). Direction: higher means tail.
- **H1b, conflict proximity.** For each A item, the cosine between its pool-line vector (the 2,048 pool lines only,
  not the planted blocks) and its nearest B item whose label differs. The measure is the mean over A items. Direction:
  higher means tail.
- **H1 disclosure (from the frozen text).** C reported the drop's correlation with the seed's own B60 accuracy before
  this file. B60 accuracy is not a measure here, and it is not used in any rule below.
- **H2, step size (report-only).** The per-seed own-target drive change per lesson on the last A epoch, as recorded in
  the ladder files. No AUC rule applies.
- **H3, where the margin goes (report-only, descriptive).** For each A item, the change in margin (target drive minus
  the strongest wrong drive) from the end of A to the end of B60, split into contributions from planted block 1,
  planted block 2 and the pool lines. Each line's contribution is its weight change times its code at the kernel.
  Reported as mean shares on L and on Z. It is not eligible for the AUC rule, because the sum of its parts is the
  margin change itself, which tracks the drop by construction.
- **H4, label mix.** The absolute difference between task B's share of label A and 0.5. Task A's share is reported.
  Direction: higher means tail.

## Rule for "explained on dev" (from the frozen text, made concrete)

1. **AUC.** For each of H1a, H1b and H4: the AUC of tail seeds (drop above 0.10 at 2,048, n = 15) against non-tail
   seeds (n = 229), over all 244 seeds, in the fixed direction. A measure qualifies only at AUC of at least 0.90.
2. **Intervention.** Each qualifying measure gets its ONE intervention, fixed now:
   - H1a or H1b qualifies, so **I1: no pool-line learning during B.** After every B presentation, the pool lines'
     weights are restored to their end-of-A values; only the planted lines learn during B.
   - H4 qualifies, so **I2: balanced B.** Task B is subsampled to equal label counts (dropping the last items of the
     larger label by index) before B is taught.
   - If H1a and H1b both qualify, I1 runs once.
3. **An intervention passes only if all of these hold:**
   - on at least 12 of the 15 losers, the plain B60 drop is at most 0.05;
   - on each of those seeds counted, plain B60 accuracy is at least 0.90;
   - the twin keeps its teeth over the 15 losers (mean B60 drop at least 0.30, one-sided 95% t lower bound above
     0.05), with the same intervention applied to the twin;
   - on each of the 19 Z seeds, the plain B60 drop stays at most 0.05.
4. **Labels.**
   - A measure whose intervention passes reads "EXPLAINED ON DEV (dev label, not evidence)".
   - If no measure qualifies, or no intervention passes, the result reads "UNEXPLAINED ON DEV".
   - With more than one intervention passing, all are reported, and neither is preferred by this file.
5. **Multiplicity (disclosed).** Three AUC tests and at most two interventions are run, and no correction is applied,
   because the label is a dev label and any fix must pass part B on fresh seeds.

## Futility and what follows

- Part A ends after these four hypotheses and at most two interventions. A new hypothesis after a look needs a dated
  line and returns to C and D.
- If an intervention passes, it may be named as a candidate fix by a dated line in the frozen text (section 2,
  candidate). It is then built as a new reader version, with its own pinned build, build review and T131 carry, before
  any part B seed. Part B's seeds are never shown to part A.
- If UNEXPLAINED ON DEV, part B runs on E.S1 as built, which is expected to fail the bar (record line D).

## Sample size (P1)

- Measured SD: not applicable; the read uses all 244 spent seeds with fixed sets (L = 15, Z = 19).
- Effect: AUC of at least 0.90 per qualifying measure; an intervention must fix 12 of 15.
- Target: a dev label only, no power target. No fresh seeds.
- Looks: one, after the re-run check passes.
- Spending: none (dev, no confirmatory claim).
- Futility: after the four hypotheses (above).
- Cap: 244 seeds; nothing is extended.

## Build and cost

- Script: a dev script committed as `t131-tail-a/tail_parta.py.txt`, matching the earlier look scripts and kept out of
  the P4c tree. It imports the pinned runner's functions unchanged. Rows go to `t131-tail-a/`.
- Cost: about 20-40 s per seed at 2,048 for the instrumented re-run of all 244 seeds (about 40 minutes at 3
  processes). The interventions add about 34 seeds times 2 cells.
- The script and this file are committed before the first measure is read. Results go to C and D through the
  coordinator before any word to Luan.

## Dated line 1 (2026-12-06 ~12:15Z, after part A; C and D's conditions 1 and 2, written before either is run)

**Separation controls** (dev, at 2,048, on L = 15 and Z = 19, with the same form and bars as rule 3: at least 12 of 15
losers with drop at most 0.05 and B60 at least 0.90; the twin's teeth over L with the same arm applied; every Z seed at
most 0.05). Let c = |nA - nB| in task B (I2 removed c items).

- **(b) Count-matched removal.** Remove c B items while keeping B's label share: round(c x nA / 200) items of label A
  and the rest of label B, chosen by `random.Random(seed + 20)`. Imbalance is kept, volume is cut as in I2.
- **(a1) Oversample to balance (C's preferred arm).** Append c copies of minority-label B items, drawn by
  `random.Random(seed + 21)` without replacement while possible. Nothing is removed.
- **(a2) Relabel to balance (D).** Flip the label of c // 2 majority-label B items, chosen by `random.Random(seed + 22)`.
  All 200 items are kept, and features are unchanged, so relabelled items carry the other label's planted signal
  (C: this changes which items are right). Reported beside a1.
- **Reading:**
  - a balance arm (a1 or a2) passes and (b) fails: the label is upgraded to "EXPLAINED ON DEV by H4 (label mix)";
  - (b) passes: the cause is B's volume or error deposits (H1a), and the fix design targets that;
  - both pass or neither does: reported as found, and the label stays as ruled.

**Dose read** (dev, report-only, E.S1 only until a fix exists). Pre-named seeds: the first 20 non-tail seeds by number
whose task B label share is within 0.02 of 0.5 at 2,048: 49145, 49149, 49150, 49151, 49154, 49155, 49167, 49168,
49170, 49177, 49178, 49183, 49186, 49187, 49190, 49192, 49193, 49196, 49199, 49203.
- Impose a B share s of label A, for s in {0.65, 0.75, 0.90}, by keeping every label-A B item and keeping the first
  round(nA x (1 - s) / s) label-B items by index. The B item count falls as s rises, and it is reported.
- Report per s: the plain B60 drop (mean, largest, seeds above 0.10), B60 accuracy and the B item count.

The script modes (b, a1, a2, dose65, dose75, dose90) are added to t131-tail-a/tail_parta.py.txt in the same commit as
this line.

## Dated line 2 (2026-12-06 ~13:20Z; C and D's union of 13:11Z, item 4, written before any R row is read)

**R dose read (report-only, C).** The incumbent R (SpikingInteractionLearner, the pinned runner's `make("R", ...)`) on
the same 20 pre-named seeds of dated line 1, at B shares 0.65 and 0.75 only (script modes Rdose65, Rdose75), 2,048
lines, plain cell only, same A 60 epochs and B60 as E.S1. Margins by group are not read for R. Reported per share:
A-before (plain and balanced, with per-label recall), A drop (plain and balanced), B60 plain and balanced accuracy, and
B's majority-answer share.
- **Readability rule:** if R's mean balanced A-before is below 0.70 (the ladder floor rule's level), the R read is
  "NOT READABLE": R's A is too near chance to show a loss. It is never called "safe". Collapse on B (majority-answer
  share at least 0.95 with B balanced at most 0.55) is reported either way.
- Every new row from this commit on carries balanced accuracy and per-label recall (item 1). The smoke check ran on
  seed 7300 (the contest smoke seed), not a board seed.
