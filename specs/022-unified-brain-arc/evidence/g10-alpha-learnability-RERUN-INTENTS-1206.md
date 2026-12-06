# G10 alpha learnability RE-RUN under row (b): INTENTS r0 (pre-data, 2026-12-06)

Committed on its own, before any seed (B). Asked by A (22:29Z). Seeds: claimed by the coordinator ONLY after S1 is
read (B, A+B 22:15Z); G3 proposes no numbers. Nothing here runs on a live home.

Builds: eligibility row PR 23 23e4154e; row (b) PR 23 5786bdc9 (A+B confirmed 22:29Z). The rule used follows S1's
pick (P2). If S1 picks 1b or neither, this file goes back to A+B before any seed.

## 1. Same as learnability INTENTS r2 (af5247e6), unchanged

Sections 2-5 of g10-alpha-learnability-INTENTS-1206.md r2 hold as written: parts and the planted part answers, the
answer family and the AND label, Q = c1d with unit 40 (window 12, theta 1.0, w_in 0, feed 0.5, t_post_g 15), BOTH
starts S-high 0.80 and S-low 0.40 on every seed, E = 40, the order rule, the 4D polytope at the nine shifts of
(2, 2) with m = 0.031 (`composite_polytope_misses`), the readings and the verdict table (a seed passes only if both
starts pass; INSTRUMENT FAULT stops the read).

## 2. Changes (dated amendment, 2026-12-06)

- Build: row (b) on. Q's factory carries "credit": "unit_error_v1" and "trace": "per_event", added by the live door
  at bind; the driver checks both after bind and stops (INSTRUMENT FAULT) if either is missing.
- Planted output map: Q's unit out[GOAL] = +1.0, every other label 0.0. It sets the unit's should-fire for the
  credit only (should = out[taught label] > 0). It is disclosed.
- Guard: label_band(Q's reader learner) is read once after bind and reported. If None, every result carries
  "guard OFF".
- Labels on every result: "output map planted" (a component check, never "composition learned"), "guard OFF" when
  it applies, "parts presented in this process" (owed line (a)).
- R-START-FAILS: the existing red (8f2305e6, `test_the_polytope_reads_r1s_symmetric_interval_and_both_starts_fail_it`)
  pins that neither start is inside the polytope. It must pass at the run's sha before the first seed.
- Driver: tests/alpha_learnability.py with SEEDS, the planted out map and the two marker checks changed only, in a
  commit after the seed claim and before the run. Read once (refuses if OUT exists).
- Seed count: 8 (one board block), both starts each = 16 runs, about 30 minutes in the cloud. Then SPENT.

## 3. Prediction written before data (from the report-only dev control, spent seed 50110)

The dev control (g10-alpha-rowb-control-50110/READING.md) predicts NOT SHOWN: both starts converge to points that
meet every inequality at the pinned (2, 2) but fail GG-fires at the six shifts with a != b, and every read answers
GREET (the unit reaches the read only through the pool feed; `u.out` is not read on the posed path). This
prediction does not change sections 1-2. Whether to amend before the seed claim is A+B's call.

## 4. Not claimed

No composition claim. A learned-out arm (its own short design) is owed before any composition claim. Bare return
rows keep the read-RPE credit fault (owed row). No live use.
