# Exam X1 B0: the planted 6-rule pre-estimate (read once, 2026-12-15)

Design: G10 held-out exam (PR 106, sec 11 A4, 12 A-4 / B-6). Build notes NOTE 3. Fixture seeds only: 9901, 9902,
9903, 9991 (exposed fixtures inside G3's SEED_BLOCK, in no block). No counted seed. Code `g5_part_d2.py` sha256
6eda8b665cb2... at branch claude/g5-exam-b3a-1215 2ad2b5ed (B1 = PR 109 7ba29211 merged); rule and read rule
(`hx_b0_read`) committed before the run. Runner `one.py.txt` (rules from `instruments/hx_exam.RULES`). Rows `rows/`,
read `read.json`. Cloud linux, python 3.15.0b4 free-threaded.

**Pins (inherited, unchanged):** PLANTED parts, Q born out 0.3 toward GREET, out step x2, w0 0.35, label_1a, one cap
of 240 teaches (30 epochs of the 8 demos). Read regime B-M3: a label-free read of the demos (`validation`) after
every teach epoch, stable solve = `solves_stably` (last 10 epoch reads); then the held-out (`future`) read.

**Rule:** a rule FAILS if PLANTED misses the stable demo solve or any held-out item on more than 1 of its 4 seeds.

## Result: no rule fails (24 of 24 seeds: stable demo solve and 8/8 held-out)

| rule | missed | dw signature (ii.xor, ii.twin), every seed | first all-right demo read (epoch) |
|---|---|---|---|
| OR | none | (-1, -1) | 0, 9, 1, 14 |
| NOR | none | (+1, +1) | 1, 10, 1, 14 |
| X_AND_NOT_T | none | (+1, -1) | 0, 11, 1, 12 |
| NOT_X_AND_T | none | (-1, +1) | 1, 9, 2, 15 |
| X_OR_NOT_T | none | (+1, -1) | 1, 10, 1, 14 |
| NOT_X_OR_T | none | (-1, +1) | 1, 9, 1, 12 |

(Epochs listed for seeds 9901, 9902, 9903, 9991.) Signature = sign of w[part:GOAL] - w[part:GREET] at >= 2 credit
steps, MEASURED (sec 11 B-M2's line was a prediction). Each rule's signature is the same on all 4 seeds.

## Findings for B2 / B5 (no change made here)

1. **The learner-free TSHUF label screen fires on 6 of 24 seeds** (9902 under X_AND_NOT_T, NOT_X_AND_T,
   X_OR_NOT_T, NOT_X_OR_T; 9991 under NOT_X_AND_T, X_OR_NOT_T): the shift-4 delivery's labels equal the truth, so
   `cq_seed_met` reads NOT READ there. B0's rule does not use that verdict, but a counted block that screens seeds
   per rule loses power, and the screen depends on the rule (scorer-side, sec 12 A-1). The counted block's size and
   reserve should be set with a per-rule screen rate of about 1 in 4.
2. **Demo solve comes late on 9902 and 9991** (epoch 9-15 of 30), leaving 5-11 epochs of margin over the 10 stable
   reads at the 240 cap. The cap holds on these seeds; it is the closest margin seen.
3. **The planted role is NOT_AND for every rule** (out born on GREET); no rule lost it.
4. Signatures differ by rule, so a CQ_SIGNATURES entry per rule is now measured, not assumed.
