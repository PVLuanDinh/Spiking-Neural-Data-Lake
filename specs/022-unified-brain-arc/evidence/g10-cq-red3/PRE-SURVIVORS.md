# cq.and red 3: pre-estimate survivor table (dated 2026-12-15, before TUNE's first run)

Design: `g10-composite-answer-label-DESIGN-1215.md` section 10, r3.4 (CONFIRMED by lenses A and B).
Driver: `tests/cq_red3.py` at draft PR 99 head 01081bb4b (out step through PR 98's factory key, absent at x1).
Seeds: exposed scratch 9991, 9993, 9994 (SEEDS.md line 164). A filter, not evidence: x1, and x2/x4 at born 0.3,
outcomes on these seeds were seen in scratch. Records: `pre.jsonl` (72 = 12 points x 3 seeds x 2 problems).

Cell = cq.and checks 1-8 ("-" = failed), then N (null arm passes) or n (fails), then @ the first 8/8 epoch.

| point | 9991 | 9993 | 9994 |
|---|---|---|---|
| T240-x1-b0.2 | 12345678 n @25 | 12345678 N @15 | 1-3-5--- N @none |
| T240-x1-b0.3 | 12345678 N @21 | 12345678 N @11 | 1-3-5--- N @none |
| T240-x2-b0.2 | 12345678 N @13 | 12345678 N @9 | -2345678 N @26 |
| **T240-x2-b0.3** | 12345678 N @11 | 12345678 N @7 | 12345678 N @24 |
| T240-x4-b0.2 | -2345678 N @7 | -2345678 N @6 | -2345678 N @15 |
| T240-x4-b0.3 | -2345678 N @5 | -2345678 N @5 | -2345678 N @14 |
| T320-x1-b0.2 | 12345678 n @25 | 12345678 N @15 | 1-3-5--8 N @none |
| T320-x1-b0.3 | 12345678 N @21 | 12345678 N @11 | 1-3-5--8 N @none |
| T320-x2-b0.2 | 12345678 N @13 | 12345678 N @9 | -2345678 N @26 |
| **T320-x2-b0.3** | 12345678 N @11 | 12345678 N @7 | 12345678 N @24 |
| T320-x4-b0.2 | -2345678 N @7 | -2345678 N @6 | -2345678 N @15 |
| T320-x4-b0.3 | -2345678 N @5 | -2345678 N @5 | -2345678 N @14 |

**Survivors (go to TUNE, in picking order): T240-x2-b0.3-w0.35, T320-x2-b0.3-w0.35.**

Read: x1 loses the reader-out race on 9994; x4 fails check 1 (headroom under 2 erosion deposits) everywhere; born 0.2
at x2 fails check 1 on 9994. One null fails (T240/T320-x1-b0.2 on 9991). TUNE seeds (screen): 9968-9971, 9973,
9974, 9976, 9977; JUDGE: 9978-9980, 9983, 9984, 9986-9988.

## TUNE (dated 2026-12-15, before JUDGE's first run)

Seeds 9968-9971, 9973, 9974, 9976, 9977 (screened; SEEDS.md line 165). Records `tune.jsonl` (32), driver head 01081bb4b.
Both survivors pass every check and the null arm on 8 of 8 seeds (first 8/8 epoch 10, 11, 17, 19, 12, 10, 10, 21,
identical at 240 and 320 teaches). **Pick by the rule (smallest Q_TEACHES first): T240-x2-b0.3-w0.35**, i.e.
Q_TEACHES 240, out step x2 (PR 98's key 2.0), born out 0.3 on GREET, w0 0.35. It runs once on JUDGE.

## JUDGE (run once, 2026-12-15): PASSED 8 of 8

Seeds 9978-9980, 9983, 9984, 9986-9988, point T240-x2-b0.3-w0.35, records `judge.jsonl` (16), driver head 01081bb4b.
Every seed passes checks 1-8 and its null arm (exercised, neither signature). Lowest lead minus m_out 0.196-0.223
(2 erosion deposits = 0.107); erosion deposit matches the computed value and no clipped credit step on all 16.
First 8/8 epoch 8, 28, 2, 13, 23, 19, 16, 15 of 30: seed 9979 settles at epoch 28, so the 240-teach margin is
thin (disclosed; red 3's check 4 asks only the last 2 epochs).
Label: "role planted (NOT_AND), vote learned, out step tuned"; planted parts; a red, not a counted run.
