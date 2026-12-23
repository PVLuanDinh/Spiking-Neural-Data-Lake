# G10 alpha row (b) learnability RE-RUN: RESULT (2026-12-07, G3, cloud)

Intents: g10-alpha-learnability-RERUN-INTENTS-1206.md (c625bae5 + amendments d262a335; board line sec 6
af2be2c1). Rule: row (b)'s own `unit_error_v1` (row (b) design sec 11, A+B 00:19Z). Driver: tests/alpha_learnability.py
at 9f9372a9 (edits after the claim, before the run). Seeds 50118-50125 (SEEDS.md line 115), read ONCE; now SPENT.
R-START-FAILS passed at the run's sha. Files: result.json, log.txt.

Labels on every result: "should-fire planted (out not on the posed read path)", "parts presented in this
process", "guard OFF" (label_band of Q's reader learner = None on every run).

## Verdict (judged rule, amendments 1 + 2)

LEARNABLE: 16/16 (seed, start) PASS. Every run ends inside the exact (2, 2) polytope (m = 0.031, tol 1e-9) and the
unit's own spike is right on all four items (GG fires, GR/RG/RR silent). Polytope and spike verdicts agree on every
run (no INSTRUMENT FAULT). The 14 other keyed rows never moved. Markers credit/trace present on every bind.

| start | x_end (w_GA, w_GB, w_RA, w_RB) | achieved margin at (2,2) | first inside | runs |
|---|---|---|---|---|
| S-high 0.80 | (0.588, 0.588, 0.482, 0.482) | 0.0382 | epoch 4, stays | 6 seeds |
| S-high 0.80 | (0.588, 0.588, 0.429, 0.429) | 0.0382 | epoch 4, stays | 50119, 50123 |
| S-low 0.40 | (0.612, 0.612, 0.400, 0.400) | 0.0798 | epoch 4, stays | 8 seeds |

Unit peaks (GG, GR, RG, RR): S-high 1.038 / 0.945 / 0.945 / 0.851 (0.898 / 0.758 on 50119, 50123);
S-low 1.080 / 0.893 / 0.893 / 0.706.

## Beside (not judged)

- Nine shifts of r2: OUTSIDE on all 16. Every run misses only "GG fires" at the 6 shifts with a != b. Label: "not
  robust to +/-1 delivery timing" (delivery is pinned at (2, 2), R-OFFSET-EXACT).
- Q's reader read: GREET on all four items, all 16 runs. Label: "Q reader not trained on the unit (feed path
  unlearned)".

## Against the prediction (re-run intents sec 3, written before amendment 1)

Sec 3 predicted NOT SHOWN under r2's nine-shift rule, with the points inside at the pinned (2, 2) and reads GREET.
Both halves came out as predicted: inside at (2, 2), out at the shifts, reads GREET. The judged rule became the exact
(2, 2) polytope by amendment 1 (pre-data, A+B 22:35Z), so the verdict is LEARNABLE. The dev control on spent seed
50110 (c8f320e1) read the same endpoints.

## What this shows and does not

- Shows: with the should-fire vote planted, row (b)'s unit-own credit drives Q's composite return rows into the
  AND polytope at the pinned delivery, from both starts, on 8 fresh seeds.
- Does NOT show composition. Not claimed: "composition learned". The vote is planted; Q's reader does not read the
  unit (NAMED OWED STEP before any rung C read: Q's reader learns the unit's feed); no robustness to delivery
  timing; guard OFF; parts presented in this process. Bare return rows keep the read-RPE fault (owed row).
  No live use.
- Next: the unit-to-answer path re-run (own intents: PLAIN + band primary, 1a + 1b beside on the same seeds, A's
  1a deadlock prediction with a fixed-epoch DEADLOCK stop, m_out derived with its reason), then its seed claim.

## Signed (A+B, 2026-12-07 00:33Z): LEARNABLE 16/16; both recomputed the margins. Added lines

- (A+B) Same end point on every seed. The outcome is effectively deterministic on this fixture: every seed lands
  on the same end points per start, with only two S-high GREET values (0.482; 0.429 on 50119, 50123). Seeds vary
  the teaching order, not the result. The "0 of 8, below about 31%" bound (INTENTS r2) must NOT be read as 8
  independent tests. This shows the mechanism exists; it is not a reliability estimate.
- (A) Diff scope of 9f9372a9 (landed before the run, after the claim): tests/alpha_learnability.py only (+86/-14);
  SEEDS, the planted should-fire map, the credit/trace marker checks, the guard read, the amendment 1/2 judging
  and the beside fields. No intents value changed (STARTS, EPOCHS, PARTS, Q, COMBOS, unit constants, the order
  rule are byte-identical).
