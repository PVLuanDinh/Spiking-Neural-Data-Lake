# G10 alpha FEED-PATH run: RESULT (2026-12-07, G3, cloud)

Intents: g10-alpha-feed-path-INTENTS-1207.md r0 (4d52bd76), seed claim sec 7 (dc2dd308). Build d7bb5efc (design
r1 sec 9-10). Driver tests/alpha_feed_path.py at 080dd0de (after the claim, before the run). Seeds 50134-50141, read
ONCE, now SPENT. 16 runs (8 seeds x 2 starts), 4-process pool. Files: result.json, log.txt.

Labels on every result: "WITH error-gated label teaching on Q's reader" (never "under the brain's reward rule"),
"should-fire planted (out not on the posed read path)", "parts presented in this process", "guard OFF"
(label_band of Q's reader None on every run). Disclosure: the probe on spent seed 50110 informed the change.

## Verdict

PATH SHOWN on 16/16 (overall PATH SHOWN). On every run:
- the unit is inside the exact (2, 2) AND polytope with its own spikes right (first inside at epoch 4; margin 0.0382
  S-high, 0.0798 S-low, the row (b) re-run's end points);
- Q's end-to-end read, argmax over ALL labels, is right on all 4 combos (GG -> GOAL, GR/RG/RR -> GREET);
- markers checked, the 14 other keyed rows never moved, both parts' held digests equal before and after Q's
  teaching. No INSTRUMENT FAULT.

## Against the prediction (sec 3)

- Unit by epoch 4: held 16/16.
- PATH SHOWN on all 16: held.
- "GG margin first positive by epoch 13 on every run": held on 14/16. FAILED on seed 50137 (epoch 16 S-high,
  17 S-low). First-positive epochs: 2, 2, 5, 5, 10, 10, 16, 17, 10, 11, 11, 11, 7, 7, 5, 6.

## Beside

- The reader stops changing once every answer is right (1a deposits nothing on a right answer). The last epoch with
  a wrong answer is 4-17; epochs 18-40 have no deposits on any run.
- End margins (right label minus the top other) are THIN: 0.0019 to 0.29 across combos and runs; GG end margin
  0.0019-0.265. The gated rule stops at zero errors, so it does not build a margin. Stated plainly: the reads are
  right, but by small margins, and nothing here measures their robustness.
- GG margin trajectory: on 6 of 16 runs it dipped back to <= 0 after first turning positive and recovered before
  the end (50134, 50135, 50140 both starts).
- Seeds vary teaching order; unlike the row (b) re-run, the reader's path differs by seed (first-positive epoch
  2-17). Not a reliability estimate.

## What this shows and does not

- Shows: on this fixture, with the unit's should-fire planted and Q's reader taught by error-gated label teaching,
  the unit's spike reaches Q's answer through the existing feed and Q answers the AND of the two parts' answers on
  all four combos, from both starts, on 8 fresh seeds, with both parts held.
- Does NOT show composition learned end to end: the unit's vote is planted, the parts are presented in this
  process, delivery is pinned at (2, 2), and the reader rule is the error-gated label rule (not the brain's reward
  rule). Thin margins. No live use; the owed trial-path line is still required before any.
