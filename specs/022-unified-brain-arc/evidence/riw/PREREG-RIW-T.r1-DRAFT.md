# PREREG RIW-T r1 (DRAFT, not frozen) -- does the pool's recurrence carry time? -- 2026-12-14

## 0. Why this row exists
RIW r2 (RESULT-CONF-RIW-r2.md, 18 seeds) decided: the widened pool beats a lossless copy of its input (P PASS at
(64,2048) +0.048 and (700,2048) +0.094), but A = POOL - POOL-FF (recurrence removed, leak kept) is INCONCLUSIVE at
every cell, with bounds inside +-0.01. r2's features are 4 segment means per channel (riw.py seg_mean). A feedforward
pool given the segment means of its input already holds the clip's coarse time course, so r2's instrument could not
show what recurrence adds by construction. Owner standing rule (12-11, relayed 12-14): land neither shape yet; run a
short timing test where recurrence should matter. The widened-shape switch (44b463f9) stays held until this row ends.

## 1. Question and decided contrast
Q: does the pool's recurrence carry information about the clip forward in time, beyond what the leak alone carries?
- FEATURES (the only change from r2's instrument): the pool state at ONE frame, the SNAPSHOT, instead of seg_mean.
  Two delays: D0 = the clip's last frame; D25 = after 25 appended zero-input frames (u = 0; carriers not reset).
- Arms: POOL (carried), POOL-FF (front_end: recurrence removed, leak kept). Same pools, seeds, W_in, splits, ridge
  readout, lambda grid and CV as r2 (riw_r2.py, code 043413709).
- Decided contrast, per cell and delay: A_T(D) = LB(RS(POOL) - RS(POOL-FF)) > DELTA_T = 0.02 at D25.
  D0 is reported and decides nothing (both arms see the last input frame directly there).
- Cells: (64, 2048) and (700, 2048) only (where r2's P passed). (64,256) and (700,256) are not run.

## 2. Reds and controls (pilot; each must fire or the row stops, no instrument swap)
- MEMORY-VISIBLE red (positive control, the instrument can see memory at all): arm TRACE = the full-clip mean of u
  (perfect memory of the clip, same feature width, norm-matched to POOL's snapshot row norm) vs arm LAST = u at the
  snapshot frame (zero memory; at D25 it is all zeros, so its readout is the class prior). Fires if the pilot mean of
  RS(TRACE) - RS(LAST) at D25 >= 0.05 at both cells.
- LABEL-PERMUTATION null (the contrast is not biased): A_T(D25) recomputed with training labels permuted (sub-seed
  s_perm, fixed per seed) must have |pilot mean| <= 0.01 and two-sided 95% bounds inside +-0.02.
- DECAY red (the delay is long enough to matter, so D25 is not a second D0): RS(POOL-FF, D25) must be at least 0.02
  below RS(POOL-FF, D0) on the pilot mean. If the leak alone keeps everything over 25 frames, D25 cannot separate
  recurrence from leak, and the row stops for a longer delay chosen on the dev seed (D in {50, 100}), not on pilot data.
- DETERMINISM red: unchanged from r2 (byte-equal rerun on one pilot seed; the online-probe mutant must fail it).
- Lambda edges: reported per seed and arm; a decided contrast on an edge-pinned arm reads INCONCLUSIVE.

## 3. Sample size and sequence
Pilot 10 seeds; n0 by the r1 s6 simulation (20,000 draws, power 0.8 at effect DELTA_T + 0.02, alpha 0.05/2/5 per look:
2 cells x 1 decided delay), looks n0 x {1, 1.5, 2, 2.5, 3}, cap 3 n0, unreachable n (> 30) goes to the owner.
Seeds: a new block registered in SEEDS.md before freeze (proposed: dev 9599, pilot 52200-52209, confirmatory
52210-52299, sim 52300).

## 4. What each outcome does (decided now, not after the data)
- A_T(D25) PASS at a cell: recurrence earns its place there; with r2's P PASS at that cell, the widened shape
  (44b463f9) at that cell is a full pass and lands on the next main push.
- A_T(D25) FAIL or INCONCLUSIVE at both cells, all reds fired: recurrence is not shown at N = 2048, ridge snapshot
  readout, SHD validation speakers, delays 0 and 25 frames. Per the P8 amendment, deletion waits for one 10x re-test
  (axis N: 20,480 units) on a quiet night; the shape question then goes to the owner with both results.
- Any red fails: the row stops and reports; no further instrument swap.

## 5. Raising ambition (self-apply)
Rung picked: a delayed snapshot readout on the same data and harness (one feature change, reuses r2's whole
calibration). Rung above, ruled out for now: a sequence-order task (clip vs time-reversed clip), which needs new
data handling and a new reference arm; it runs only if this row is INCONCLUSIVE with all reds fired. Outside judge
(P8 control that is not the method): the TRACE/LAST pair and the label-permutation null.

## 6. Code
riw_r2.py gains --feature snapshot --delay D and arms TRACE, LAST (harness-only, outside the brain tree). No brain
change. Cost estimate: about the r2 pilot's arm time x 2 arms x 2 delays, minus the IDENTITY/WIDTH-COPY/LIN-EXP arms.
Disk: D: has 7.4 MB free; outputs go to C: until D: is cleared.
