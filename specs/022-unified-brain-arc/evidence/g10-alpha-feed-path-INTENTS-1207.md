# G10 alpha FEED-PATH run: INTENTS r0 (pre-data, 2026-12-07, G3)

Committed on its own, before the seed claim and before the driver (B). Design: g10-alpha-feed-path-DESIGN-1207.md
r1 sec 9 (A+B 03:54Z, O3), built d7bb5efc (sec 10). Nothing here runs on a live home.

## 1. Fixture (the row (b) re-run's, unchanged except the marker)

- Parts {ii.xor, ii.twin}, planted part answers; Q = c1d, unit 40 (window 12, theta 1.0, w_in 0, feed 0.5,
  t_post_g 15); keyed rows at the starts S-high 0.80 / S-low 0.40; the 14 other keyed rows 0.0 (fault if moved);
  E = 40; order rule crc32("{seed}:alpha-order:{epoch}"); delivery pinned at (2, 2).
- Should-fire planted: the unit's out[GOAL] = +1.0, others 0.0. Q's factory has NO "answer" marker: the out is not
  on the read; the unit reaches Q's reader only through the existing feed.
- Q's factory adds `"reader_teach": "label_1a"`. The driver checks after bind: credit unit_error_v1, trace
  per_event, reader_teach label_1a, no answer key (any miss = INSTRUMENT FAULT).

## 2. Verdict per run (both starts judged; written before data)

- Unit: inside the exact (2, 2) AND polytope (m 0.031, tol 1e-9) and the unit's own spikes right on all 4 combos;
  polytope/spike disagreement = INSTRUMENT FAULT.
- Read: Q's end-to-end read on all 4 combos, argmax over ALL labels (GG must answer GOAL above every other label,
  ARM included; GR/RG/RR must answer GREET).
- Tiers: PATH SHOWN = unit passes AND read right x4. UNIT LEARNABLE, PATH NOT SHOWN = unit passes, read wrong on
  at least one combo. NOT SHOWN = unit fails. Overall = the weakest over all 16 runs (8 seeds x 2 starts).
- Nothing turned by epoch 40 = NOT SHOWN for the read; no retune, no extension.
- Faults also: a part's held digest differs before vs after Q's teaching (R-PARTS-HELD in the run); other keyed rows
  moved.

## 3. Prediction (written before data)

- The unit reaches the AND polytope by epoch 4 on both starts (the row (b) re-run, same fixture).
- From the design's arithmetic (sec 5 O3; probe on spent 50110): each wrong GG teach moves Q's GG margin (GOAL minus
  the top other label) by about +0.42; right answers deposit nothing. Upper estimate from the probe's end state
  (deficit 5.57): GG turns by about epoch 13. From a fresh reader the deficit starts smaller, so earlier.
  Predicted: PATH SHOWN on all 16 runs, GG margin first positive by epoch 13 on every run.

## 4. Beside (reported every run, not judged)

- Q's GG margin trajectory: GOAL minus the top other label, at every GG teach (pre-teach), its first-positive epoch
  and its end value; per-combo end margins (right label minus the top other).
- Count of reader deposits (wrong-answer teaches) per epoch.
- Labels on every result: "WITH error-gated label teaching on Q's reader" (never "under the brain's reward rule"),
  "should-fire planted (out not on the posed read path)", "parts presented in this process", "guard OFF" when
  label_band of Q's reader is None. Disclosure: the probe on spent seed 50110 informed the change.

## 5. Seeds and run

- 8 fresh seeds, claimed by G3 (board line through the coordinator), one block above the last spent block.
  Read ONCE (driver refuses if OUT exists), then SPENT. Driver: tests/alpha_feed_path.py, written after the claim.

## 6. Not claimed

No composition claim (parts planted, should-fire planted, delivery pinned, parts presented in this process). No
live use; the owed trial-path line (composite teaching through the trial path) is still required before any.

## 7. Seed claim (dated 2026-12-07 04:10Z)

SEEDS 50134-50141 (8): G10 alpha feed-path run, intents r0 4d52bd76, build PR 23 d7bb5efc, owner G3, cloud. Claimed by G3
(coordinator 03:54Z: claim own fresh dev seeds; board line through the coordinator). Checked: no seed use of
50134-50141 on any origin branch; follows 50126-50133 (SPENT); clear of 9800-9899, 9920/9921, 9400-9415. Used ONCE
for 16 runs, then SPENT.
