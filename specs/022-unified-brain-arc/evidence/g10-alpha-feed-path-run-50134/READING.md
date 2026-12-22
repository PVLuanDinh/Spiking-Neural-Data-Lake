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

## Signed (A+B, relay 2026-12-07 04:10Z): PATH SHOWN 16/16 under its labels. Added lines

- B accepts the build as built, though it ran before review (next time the build sha goes to A+B before the run).
  The 9.1 amendments are accepted. The failed 13-epoch prediction stays (50137; held 14/16).
- FULL LABELS: "WITH error-gated label teaching on Q's reader", "should-fire planted", "parts presented in this
  process", one level, two parts, AND family, window 12, exact delivery at (2, 2), guard OFF.
- THIN-MARGIN LABEL: "PATH SHOWN (smallest read margin over all 4 combos per run 0.0019-0.0162; 6/16 dipped to
  <= 0 on GG and recovered)". Correction of the relay's wording: 0.29 is the largest end margin of any combo; the
  per-run MINIMUM over the four combos ranges 0.0019-0.0162. Per run (min, where):

  | seed | S-high | S-low |
  |---|---|---|
  | 50134 | 0.0162 others | 0.0162 others |
  | 50135 | 0.0027 others | 0.0110 others |
  | 50136 | 0.0040 GG | 0.0040 GG |
  | 50137 | 0.0058 GG | 0.0141 GG |
  | 50138 | 0.0019 GG | 0.0102 GG |
  | 50139 | 0.0104 GG | 0.0021 GG |
  | 50140 | 0.0132 others | 0.0048 others |
  | 50141 | 0.0038 others | 0.0038 others |

  ("others" = GR/RG/RR, which share one end margin per run.) B's point holds: the minimum is on the non-GG items on
  8 of 16 runs.
- A's QUESTION, why S-low is not DEADLOCK here (it was DEADLOCK by construction in the path run): the should-fire
  is PLANTED here (out[GOAL] = +1 from bind), and the start is the same (0.40). In the path run out was born 0, so
  the unit had no role (B1: no row (b) credit) and, never firing at 0.40 (GG peak 0.706), out could never learn:
  nothing moved. Here row (b) has should = True on every GG teach from the first epoch; GG's peak 0.706 < theta + m,
  so the GG rows are potentiated from the arrivals' eligibility until GG fires (inside by epoch 4, as in the row (b)
  re-run's S-low). The feed plays no part: it runs from the unit into Q's pool, never into the unit.
