# Widening diagnostics and the one placement attempt: RESULT (2026-12-05)

Frozen text: PLACEMENT-TEST-AND-DIAGNOSTICS-1205.md at 82cd7797, confirmed by C and D before the placement run. Data:
diag_47400-47404.json, place_47410-47419.json (this folder). Runner widening_runs.py as frozen (pinned at f517a617fbc7; promoted 2026-12-10 to snn_data_lake.instruments.widening_runs). **The freeze was not
blind:** one pre-freeze look on the exposed seed 7300 pointed toward failure (k = 4 accuracy 0.47); no bar changed.
Both reviewers predicted, before the run, that the reachable bar fails.

## Diagnostics (seeds 47400-47404; widths 256 / 1,024 / 2,048 are concatenated-pool stand-ins)
- C's reading CONFIRMED. Features are binary (share of values exactly 0 or 1 = 1.0 on all 15 rows). Median nonzero
  features F: 28-31 at 256, 112-118 at 1,024, 229-237 at 2,048. On every item, the 50 latest-ranked lines are all
  silent and are exactly the 50 highest-index silent lines (silent_read_share 1.0 on all 15 rows).
- Lines carrying 95% of the winning neuron's drive: median 24-25 before teaching and 12-13 after, at EVERY width.
  Effective line count after teaching 7.8-9.1. The read window does not grow with width.
- Truncation to each item's last 32 ranks: answers changed 0, 0, 0, 0, 2 of 200 at 256; 0, 0, 0, 3, 0 at 1,024;
  0, 1, 0, 0, 0 at 2,048.
- From code, no run: `_psp(dt)` is 0.0 for dt <= 0, so with t_post pinned at 256 every rank >= 256 has a kernel of
  exactly zero.

## Placement attempt (seeds 47410-47419, one attempt)
| arm | accuracy min / max / mean (10 seeds) | bar | outcome |
|---|---|---|---|
| neutrality, all k | byte-identical on all 30 runs | exact | PASS |
| reachable k = 4 | 0.675 / 0.915 / 0.773 | >= 0.90 every seed | FAIL (1 of 10 seeds clears) |
| reachable k = 32 | 0.58 / 0.745 / 0.665 | >= 0.90 every seed | FAIL (0 of 10) |
| k = 1 constant check | 0.46 / 0.535 / 0.506 | <= 0.65 | pass |
| control k = 4, shuffled | 0.475 / 0.535 / 0.506 | <= 0.65 | pass |
| control k = 32, shuffled | 0.475 / 0.545 / 0.506 | <= 0.65 | pass |
Joined lines' median share of the winning drive after teaching: about 0.19-0.22 at k = 1 and 0.40-0.44 at k = 4 and 32,
the same in the shuffled controls. So the share measures weight on the window, not information.
The reachable arms are above chance and the controls are at chance, so the k = 1 and control bars carry information
here (it is not the all-at-chance outcome).

## Reading (as C and D set it before the run)
FAIL. The law stays: **W1 is not neutral; every join is judged by the transaction alone.** Read narrowly: a binary line
is not readable through rank timing inside a block at this kernel to the 0.90 bar (partly readable: 0.77 at k = 4).
This goes to the readout encoding row as a motivating case only. It is not evidence about joins or W1, nor for or
against any encoding candidate. PlacementLearner stays dormant on this draft branch.
