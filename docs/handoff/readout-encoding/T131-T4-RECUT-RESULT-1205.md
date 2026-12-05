# T131 readout-encoding row: T4 re-cut, result of the one reading (2026-12-05)

UNCERTIFIED draft (PR 46, branch claude/project-thread-6ycc2d), not to merge. A dev gate on fixture pools and fixture
seeds: nothing here is evidence about the live brain, and nothing here is adopted. Wording about adoption waits for
reviewers C and D; any live use of a new readout encoding is Luan's own yes.

- Text: T4-RECUT-TEXT-DRAFT-1205.md frozen at commit 30861380, file sha256 (LF)
  8bf2493a420f012ca953f57500b0a39c1c79a35b936de150e2ff30d4b0fb4a84. Its title line still reads "draft r1, NOT frozen";
  the file was not edited after the freeze. Errata E3 and the dated lines before the run: CONTEST-ERRATA-1205.md.
- Build confirmed by C and D at 4dc0df9a; run at a30ecfe7 (errata lines only after the confirm).
- Seeds 48689-48712 (SEEDS.md line 95), one process each, 3 at a time, all 24 exit 0, about 5 minutes. No seed crashed
  (24 attempt markers, 24 results). The read ran once, after every seed process had exited.
- Runner hash in all 24 seed files: d6db51361649e4233e7e55747d44ff748f98d2a8a54b42ee5036d7bc0e07c253. Pinned
  (T4-RUNNER-PIN): d6db51361649e4233e7e55747d44ff748f98d2a8a54b42ee5036d7bc0e07c253. They match.
- Reader hash in all 24 seed files: 2e123eebb985a04d9d127685a5f1053e7bfb26629837cbfe79aa2499d2975373, the pinned one,
  so the other tests are carried by name from aa4640af as the text allows.
- Files: t131-t4/t4_seed_<seed>.json (with .attempt markers) and t131-t4/t4_reading.json.

## The reading, by the frozen rule

**T4 is VOID as a whole again. No arm passes; the dev-gate pick is null.** The incumbent R solved PD-P1 (held-out
accuracy at least 0.90) on 9 of 24 seeds, so there are 9 counted cells, 9 live, under the floor of 10. No seed is VOID
(no crash, no shuffled-label solve).

The text sized this on the exposed rate (R solved PD-P1 on 8 of 10 old seeds) and said fewer than 10 counted cells had
probability under 0.00001. **That rate did not hold:** on the fresh seeds R solved 9 of 24 (0.375). R's held-out
accuracy per seed ranged from 0.667 to 1.000, mean 0.872; 12 of its 15 misses are between 0.80 and 0.883.

| | counted cells | live | VOID seeds | E.S1 | Eb.S1 |
|---|---|---|---|---|---|
| PD-P1 gate | 9 | 9 | 0 | not passable (test VOID) | not passable (test VOID) |

What was measured on the gate problem, reported because it was recorded, not as a pass:
- On the 9 counted seeds both candidates solved every cell (E.S1 and Eb.S1 held-out accuracy 1.000 on all 9).
- On all 24 seeds both candidates scored 1.000; their shuffled-label runs scored at most 0.483 (none near 0.90).
- Candidate solves where R did not: 15 seeds, both arms. Fixture data, not evidence of benefit.

## Report cells (no bar; all fixture data, not evidence of benefit)

*Dated correction, 2026-12-05 (reviewer C; logic unchanged): for i.S1C0 and i.S0C0 the "held-out accuracy" below is
accuracy on taught items. Their "future" split re-presents the taught items in another order (taught_problems.py
`_episodes`); only PD-P1 is read on fresh items.*

**i.S1C0 and i.S0C0, paired difference in held-out accuracy (candidate minus R), 24 seeds, two-sided 95% t interval
(23 degrees of freedom; no seed crashed, so the n - 1 point is moot).** Printed beside every interval: held-out accuracy
moves in steps of one probe in eight, so the interval is rough, and the four intervals carry no correction; "named as
a loss" is a description, not a verdict.

| problem | R mean | arm | arm mean | solved by arm not R | solved by R not arm | difference [95% interval] | named as a loss |
|---|---|---|---|---|---|---|---|
| i.S1C0 | 0.828 | E.S1 | 1.000 | 15 | 0 | +0.172 [+0.103, +0.241] | no |
| i.S1C0 | 0.828 | Eb.S1 | 1.000 | 15 | 0 | +0.172 [+0.103, +0.241] | no |
| i.S0C0 | 0.859 | E.S1 | 1.000 | 14 | 0 | +0.141 [+0.074, +0.207] | no |
| i.S0C0 | 0.859 | Eb.S1 | 1.000 | 14 | 0 | +0.141 [+0.074, +0.207] | no |

No interval names a loss. These differences are not a benefit claim; the text says a benefit claim needs its own sized
pre-registration.

**i.S0C1 with recurrence zeroed.** Both candidates solved i.S0C1 on 24 of 24 seeds under G5's `carry` mode and on 24
of 24 under `neuter_carry` (recurrent weights zero), mean accuracy 1.000 in all four cells. So the solve does not need
the pool's recurrent weights. Whether the context turn reaches the probe some other way (for example through the
carried state of the pool's own units) is not measured here.

**Per-line rate (reviewer A's near-always-on question).** Over the 400 fixture items of each new seed's pools, summed
over the 24 seeds, ten bins of 0.1:
- 256 lines: 3885, 1080, 533, 277, 184, 106, 58, 18, 3, 0. No line fires on 0.9 or more of the items on any seed.
- 1,024 lines: at most 1 line at 0.9 or above on any seed.
- 2,048 lines: at most 1 line at 0.9 or above on any seed.
Most lines are quiet (median per seed at 0.1 or below: 163 of 256, 657 of 1,024, 1,316 of 2,048).

No zero-spike presentation was refused in any cell.

## What this result does not say

- It adopts nothing. Both pre-written gates for this row are now VOID through the incumbent, not through a candidate.
- It is not evidence of benefit: fixture pools, fixture seeds, a dev gate.
- Why R solved PD-P1 on 8 of 10 old seeds and 9 of 24 new ones is not explained here.
- Section 1 of the text stands unchanged: S2 did not pass; only S1 arms are clean and S1's step grows with width
  (forgetting risk at scale); the scale rule is open; an adoption text needs a width ladder before any live use.
