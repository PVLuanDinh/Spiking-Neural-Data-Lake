# T131 readout-encoding dev contest: result of the one reading (2026-12-05)

UNCERTIFIED draft (PR 46, branch claude/project-thread-6ycc2d), not to merge. A dev contest on FIXTURE pools and fixture
seeds: nothing here is evidence about the live brain, and nothing here is adopted. Wording about adoption waits for
reviewers C and D; any live use of a new readout encoding is Luan's own yes.

- Frozen text: CONTEST-TEXT-DRAFT-1205.md at 91bf5b8b. Errata, pre-data: CONTEST-ERRATA-1205.md at 8a0d09f4
  (E1 the runner's path; E2 T7 (b) read on the drive on every presentation). Both confirmed by C and D before seed 48282.
- Seeds 48282-48291 (SEEDS.md board claim), one process each, one attempt, all ten exit 0. One read. Files:
  t131-contest/seed_<seed>.json and t131-contest/reading.json.
- Runner hash found in all ten seed files: c97e1aafb1d74bdb7598c5881927702cff4ad79c2ba1821e62d1080cbfe45ad3.
  Pinned in the errata: c97e1aafb1d74bdb7598c5881927702cff4ad79c2ba1821e62d1080cbfe45ad3. They match. (The read itself
  only checks the ten files against each other.)
- Run in the cloud, 4 processes, about 24 minutes for the ten seeds.

## The reading, by the pre-written rule

**No arm is adoptable. T4 is VOID as a whole.** The entry rule counts a T4 cell only if the incumbent R solves it, and
T4 is VOID under ten counted cells. R solved 8 of 30 cells: PD-P1 on 8 of 10 seeds (not 48287, 48288), c1d on 0 of 10,
i.S0C1 on 0 of 10. By decision rule 1 a VOID test cannot be passed by any arm, and "a new dated text is needed for it".
The reading's `adopt` is null.

No seed is VOID for T1, T2, T3, T5 or T7. T0 (the incumbent byte-identical at 256, with its planted red) holds on all
ten seeds. No zero-spike presentation was refused in any arm at any width (all counts empty).

| arm | T1 | T2 | T3 | T4 | T5 | T6 | T7a | T7b | T7c | T8 |
|---|---|---|---|---|---|---|---|---|---|---|
| E.S1 | pass | pass | pass | VOID | pass | pass | pass | pass | pass | pass |
| E.S2 | pass | pass | pass | VOID | pass | pass | FAIL | pass | pass | pass |
| Eb.S1 | pass | pass | pass | VOID | pass | pass | pass | pass | pass | pass |
| Eb.S2 | pass | pass | FAIL | VOID | pass | pass | FAIL | pass | FAIL | pass |

## What each test measured

- **T3 (window, gate 0.8 / 0.2).** Test accuracy, mean (lowest seed), at 256 / 1,024 / 2,048 lines. R: 0.494 (0.455) /
  0.505 (0.445) / 0.501 (0.450), so the red side holds on every seed. E.S1: 0.990 (0.920) / 0.994 (0.935) / 0.994
  (0.935). E.S2: 0.990 (0.925) / 0.994 (0.940) / 0.994 (0.940). Eb.S1: 0.990 (0.920) / 0.993 (0.930) / 0.994 (0.935).
  Eb.S2: 0.964 (0.805) / 0.965 (0.765) / 0.962 (0.820); it is below 0.90 on seed 48284 (0.805, 0.765, 0.820) and on
  48287 (0.890, 0.920, 0.885). Ceiling RIDGE: 0.996 (0.990) / 1.000 / 1.000; VOTE 0.999 / 1.000 / 1.000. Shuffled
  labels: the highest any arm reached is 0.56.
- **T4 (regression).** Among the 8 counted cells every arm solves every one, and no shuffled-label run solves any.
  Reported without a bar, under the fixed line "fixture data, not evidence of benefit": cells a candidate solves that R
  does not: i.S0C1 on 10 of 10 seeds in all four arms; PD-P1 on 48287 and 48288 in all four arms; c1d on 2 of 10 seeds
  (E.S1 and Eb.S1: 48285, 48291; E.S2: 48285, 48288; Eb.S2: 48285, 48288, 48289).
- **T5 (lines read).** Lines carrying 95% of the read, median at 256 / 1,024 / 2,048: R 13 / 13 / 13 (the recorded
  window; R fails the bar on every seed, so the red holds). E.S1 23.75 / 94 / 188; E.S2 26 / 107.5 / 217; Eb.S1 24 / 94
  / 187.75; Eb.S2 26 / 107.75 / 217.25. Median active lines: 29 / 116.5 / 232.
- **T7 (scale), at 256 and 2,048.** Presentations to reach 0.90:
  - E.S1 and Eb.S1: 50 or 100 at both widths on every seed.
  - E.S2: 100-150 at 256; at 2,048: 200-300 on eight seeds, 50 on one, **750 on seed 48284** (against 100 at 256: above
    400 and more than twice the smaller, so (a) fails on that seed).
  - Eb.S2: 100-300 at 256; at 2,048: 50-300 on nine seeds, 750 on seed 48284 (against 300; (a) fails). (c) fails on
    48284: after first reaching 0.90 its accuracy is below 0.85 at 58 of the later epoch ends at 256 and 55 at 2,048.
  - (b), under erratum E2: the own-target drive change is above zero on every last-epoch presentation in every arm and
    below zero on every one in every sign-flipped run. Smallest / largest change, real run: S1 arms 1.36 / 3.27 at 256
    and 13.9 / 19.6 at 2,048; E.S2 exactly 0.0467 at both widths; Eb.S2 exactly 0.0935 at both widths. Lost answers:
    0 in every run.
  - **T7 (b) is now an exact property of the code and cannot separate the candidates** (reviewer C). T7 (a) and (c)
    carry the scale question.
  - Bias weight's share of the winning drive (median, 2,048): Eb.S1 about 0.006; Eb.S2 about 0.55-0.57.
  - As the frozen text said in advance, T7 on the gate data is a weak test of scale.
- **Report cells (no bar).** Weak planted signal (0.7 / 0.3), final accuracy at 256 / 2,048: E.S1 0.949 / 0.964; E.S2
  0.951 / 0.964; Eb.S1 0.948 / 0.964; Eb.S2 0.931 / 0.906; RIDGE 0.935 / 1.000; VOTE 0.986 / 1.000. Real pool line as
  the label (one line per seed, rate 0.47-0.56), mean accuracy at 256: R 0.615; E.S1 0.839; E.S2 0.851; Eb.S1 0.842;
  Eb.S2 0.852, under the frozen caveat that a reader may fail this cell for reasons unrelated to its window.

## What this result does not say

- It does not adopt anything. T4 is VOID, so the pre-written rule gives no adoptable arm; a new dated text for T4 is
  the next step if the row continues, and it must be written before any further seed.
- It is not evidence of benefit on the live brain: fixture pools, fixture seeds, a dev contest.
- Why R solves no c1d or i.S0C1 cell through this path, and PD-P1 on only 8 seeds, is not explained here.
- The S1 step grows with the active count (the own-target change is about 1.4-3.3 at 256 and 14-20 at 2,048); the
  frozen text's scale rule is to be re-read at the next width.
- Owed lines (battery log) stand: an O(F) deposit, the refuse-by-name list, the carrier probe twin, the full battery.
