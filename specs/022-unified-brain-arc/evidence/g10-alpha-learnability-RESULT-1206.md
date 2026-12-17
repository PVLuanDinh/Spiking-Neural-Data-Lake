# G10 rung C alpha route: learnability check, RESULT (read once, 2026-12-06)

Intents: g10-alpha-learnability-INTENTS-1206.md r2 af5247e6 (A+B, no objection before the read). Board line
21b078c3 (seeds 50110-50117, coordinator 21:16Z). Driver: tests/alpha_learnability.py at f1c47fcd. Raw rows:
g10-alpha-learnability-50110/result.json (copy of /mnt/project-files/g10/alpha-learnability-50110/result.json).
Parts presented in this process (owed line (a) not built). Seeds 50110-50117 are SPENT.

## Overall: NOT SHOWN (16 of 16 (seed, start) = FAIL; no INSTRUMENT FAULT)

No seed passes. Under section 5 the alpha route is not shown learnable with R-STDP from either start. The
switch-on precondition "the learnability check passes" is NOT met. No re-run on new seeds without a dated
amendment and A+B (section 6).

## Per-seed table (x = [w_A:GOAL, w_B:GOAL, w_A:GREET, w_B:GREET] at epoch 40)

| seed | start | x end | inside | first inside | items right | verdict |
|---|---|---|---|---|---|---|
| 50110 | S-high | 47.08, 43.05, 43.67, 47.69 | no | never | 3/4 (GG wrong) | FAIL |
| 50110 | S-low | 0.40 x4 (never moved) | no | never | 3/4 (GG wrong) | FAIL |
| 50111 | S-high | 38.96, 37.54, 38.35, 39.77 | no | never | 3/4 | FAIL |
| 50111 | S-low | 0.40 x4 | no | never | 3/4 | FAIL |
| 50112 | S-high | 57.47, 57.08, 58.31, 58.70 | no | never | 3/4 | FAIL |
| 50112 | S-low | 0.40 x4 | no | never | 3/4 | FAIL |
| 50113 | S-high | 44.55, 42.49, 43.11, 45.17 | no | never | 3/4 | FAIL |
| 50113 | S-low | 0.40 x4 | no | never | 3/4 | FAIL |
| 50114 | S-high | 50.31, 50.63, 52.98, 52.66 | no | never | 3/4 | FAIL |
| 50114 | S-low | 0.40 x4 | no | never | 3/4 | FAIL |
| 50115 | S-high | 45.12, 47.58, 47.14, 44.68 | no | never | 3/4 | FAIL |
| 50115 | S-low | 0.40 x4 | no | never | 3/4 | FAIL |
| 50116 | S-high | 25.99, 28.91, 28.81, 25.89 | no | never | 3/4 | FAIL |
| 50116 | S-low | 0.40 x4 | no | never | 3/4 | FAIL |
| 50117 | S-high | 56.96, 57.11, 58.53, 58.38 | no | never | 3/4 | FAIL |
| 50117 | S-low | 0.40 x4 | no | never | 3/4 | FAIL |

In every run the judged composite read answered GREET on all four combinations, so GG (want GOAL) is the one
wrong item.

## Readings (section 4)

1. Failed inequalities at the end: S-low = "GG fires" only (every run). S-high = all 7 silent constraints
   (GR, RG, RR, and each single G/R alone), every run. Symmetric slice beside it, e.g. 50110 (45.07, 45.68).
2. Facts (section 4.3):
   - The 14 never-delivered rows stayed at 0.0 at every teach step in all 16 runs (no leak, no INSTRUMENT FAULT).
   - GREET rows: S-high largest value per seed 47.69, 39.77, 62.94, 49.03, 52.98, 47.14, 28.81, 62.77 (all far
     outside). S-low: GREET rows never left 0.40.
3. Trajectories (record only): S-low is exactly 0.40 on every row at every one of the 40 epochs. S-high first
   dips (e.g. 50110: 0.64, 0.25, 0.16 on w_A:GOAL over epochs 1-3; 50111 and 50116 reach 0.0) and then climbs
   on all four rows together, with GOAL and GREET rows never separating (50110 epoch 10 [1.9, 1.3, 1.3, 1.9],
   epoch 20 [9.9, 8.1, 8.2, 10.0]).

## Findings (stated, not tuned)

- F1, S-low: "learning needs a firing start" (section 5 wording). GG at 0.40 never fires, no post spike exists,
  and the rule moves nothing.
- F2, S-high: the four delivered rows run away together and never separate; the read answers GREET throughout.
  DATED CORRECTION (A+B 21:33Z): the missing magnitude bound on return rows (clip_to_sign only) explains how FAR
  the rows ran, not why they never separate. The likely cause is credit assignment: the third factor rewards the
  unit's firing whenever the READ is right, and the read answers the majority GREET (3 of 4 right), so firing on
  the wrong combinations is rewarded. Why-look criteria (report only, spent 50110 replay): 3b0778fd.
- Neither finding is a route fault: delivery, keyed rows and the H amendment behaved as built (14 rows silent).
  What failed is the learning rule on these rows.

## What follows (for A+B, not decided here)

A new design row is needed before any re-run: candidates are a magnitude bound on composite return rows (the
w_max band applied to keyed rows) and/or a rule that depresses delivered rows when the unit fires against the
taught label. Any re-run is a dated amendment with new board seeds. The live switch-on stays off.

- LABEL (2026-12-06, eligibility row r1): pre-fix (stale return trace). This reading used return-row learning under the old port rule (no decay between abutting events). It stands as a reading of the code as it was, until re-read on the fixed port.
