# G10 rung C alpha route: learnability check, INTENTS (pre-data, written before any seed; 2026-12-06)

Design: g10-composition-alpha-route-DESIGN-1206.md r1 (A+B confirmed 1404bca4), section 7 + the 20:57Z
conditions. Route build: PR 23 49b735a0 (piece 1). This file is committed on its own, before any seed is run
(B, 20:07Z). Seeds: a board claim from the coordinator (G3 proposes no numbers). Nothing here runs on a live home.

## 1. Question

Does R-STDP on the composite rows, through the built route, land the learned weights inside the joint feasible
polytope of the pinned offset (2, 2), and does Q's judged read get every item right?

## 2. Fixture (fixed before any data)

- Brain: `make_brain(seed=0, persist=True)` in a throwaway home (`_private_brain`), multi-problem port OFF.
- Parts: A = `ii.xor`, B = `ii.twin`, bound `constructed` as in `test_g9_posed_actor._bind` (2 units each,
  first ids 0 and 10). PLANTED answer streams: each part's readout selection is planted by the run, per composite
  episode, to the label the episode's combination names. The plant is a class-level `respond` wrapper keyed on
  the part learners' identities; Q's learner is never planted. Part events are judged reads (`read_part_d_episode`,
  `read_v 2`), so the parts do not learn.
- Answer family: K = 2 delivered labels, GOAL and GREET. The four combinations (A, B) are in
  {GOAL, GREET} x {GOAL, GREET}. Q's teaching label = GOAL iff both are GOAL, else GREET (the AND of one shared
  target label, r1 scope).
- Q = `c1d`, bound `constructed` with the composite field (parts [ii.xor, ii.twin], offsets [2, 2]). One target
  unit: id 40, window 12, threshold 1.0 (theta), sign +1, frozen input `w_in` all 0.0, so b(t) = 0 on every cue
  (recorded as such). `t_post_g` = 15.0. `w_feed`: every one of the 256 pool rows = 0.5 for the unit (Q's readout
  sees the unit only through the pool feed). Arm RSTDP_BRAIN (its existing producer and rule; no new constant).
- Q's turns: one fixed cue episode, the c1d teach epoch 0 episode 0's turns, with the last label replaced by
  Q's AND label for teaching and by None for reads.
- Starting values (all 18 keyed rows, pinned): `p:GOAL` and `p:GREET` rows for p in {A, B} start at 0.80; the
  14 rows of the other 7 labels start at 0.0 and never receive an arrival in this family. All sources are sign +1.
- Schedule: E = 40 epochs. Each epoch presents the four combinations once, in an order drawn from
  `random.Random(crc32(f"{seed}:alpha-order:{epoch}"))`. Each presentation = part A read, part B read, then the Q
  teach naming those two read events (`part_events`). The fixture seed s sets Q's factory `seed` and the order.

## 3. Polytope (written now: m = 0.031, nine shifts of (2, 2), b(t) = 0, theta 1.0, tau 8, window 12)

The learned point is x = (w_GA, w_GB, w_RA, w_RB), the four delivered rows. With `psp(d) = exp(-d/8)` for d > 0,
else 0, and fire step f = max(a, b) + 1, x is INSIDE the polytope iff for every shift (a, b) in {1, 2, 3}^2:
- GG fires: `w_GA psp(f-a) + w_GB psp(f-b) >= 1 + m`;
- every other combination stays silent at every step t in 1..12: `w_XA psp(t-a) + w_YB psp(t-b) <= 1 - m` for
  (X, Y) in {(G,R), (R,G), (R,R)}, and each single arrival `w_XA psp(t-a) <= 1 - m`, `w_YB psp(t-b) <= 1 - m`.
- The symmetric slice w_GA = w_GB = w_G, w_RA = w_RB = w_R is r1's (w_G, w_R) polygon. At w_R = 0 it gives
  0.657 <= w_G <= 1.098.

The check is these inequalities evaluated at the learned x (no LP, no tolerance beyond exact float compare).

## 4. Readings (each reported for every seed; the verdicts in section 5)

1. x at the end, and whether it is inside the polytope. The binding inequality, if one fails.
2. Q's judged read on each of the four combinations at the end: a composite judged read (`read_part_d_episode`
   with the two part read events) against the AND label, as 4 right/wrong values.
3. Facts, reported and NOT pass conditions:
   - whether every non-target row (GREET rows; the 14 other rows) stayed exactly 0 or at its start at every teach
     step;
   - if a non-target row was ever above 0, its largest value, and separately whether x stayed inside the
     polytope (B, 20:56Z);
   - the 14 never-delivered rows at the end (must still be 0.0, or the route leaked: that is an instrument fault).
4. The trajectory of x per epoch (40 points), for the record only.

## 5. Verdict per seed, then overall (B's 20:57Z rule)

- PASS(seed): x inside the polytope AND all 4 items right.
- INSTRUMENT FAULT(seed): x inside the polytope AND an item wrong. The run stops and goes to A+B. This is never a
  pass.
- REPORTED, NOT A PASS (seed): x outside the polytope AND all 4 items right.
- FAIL(seed): x outside AND an item wrong.
- Overall LEARNABLE only if every seed is PASS. Any INSTRUMENT FAULT stops the read before a verdict. Otherwise the
  result is NOT SHOWN, with the per-seed table. No claim of composition follows from this check alone (r1
  section 9); a composite claim waits on it (20:57Z cond. 4).

## 6. Seeds and cost

- Seed count asked: 8 (one board block). No dev/confirmatory split: this is a planted-fixture learnability check,
  read once, not a rate estimate. A re-run on new seeds needs a dated amendment and A+B.
- Cost: per seed 40 x 4 x 3 = 480 posed events plus 4 judged composite reads, about 1-2 minutes in the cloud.

## 7. What is fixed by this file and may not move after a seed runs

Everything in sections 2-5: parts, plant, family, Q's unit and feed, starting values, E, the order rule, the
polytope, the readings and the verdict table. The driver is built after this commit and must read these values
from this file's section 2 constants as named here. Any change is a dated amendment before the next seed.

## 8. Disclosed choices (no derivation, picked here before data)

- `w_feed` 0.5, starting values 0.80 / 0.0, and E = 40 are fixture choices, not derived. 0.80 lies inside the
  w_G interval, so GG fires from the start (R-STDP needs post spikes), and the GREET rows start firing too, so
  learning must push them down.
- b(t) = 0 by construction (w_in 0). A born unit with a non-zero frozen input needs its own polytope and the
  pin re-derivation (r1 section 3) before any claim on it. This check says nothing about such units.
- Part answers are planted. This check is about Q's return rows learning the AND, not about parts that learn
  their own answers.
