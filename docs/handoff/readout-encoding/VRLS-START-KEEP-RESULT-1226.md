# Does the repaired vrls keep the other seven problems? What the look said (T131, 2026-12-26)

SIGNED by A (10:43Z, at 909ad93f8, own refit of all 672 pairs with the same counts) and by B (joint text, 10:44Z). Plan: `VRLS-START-KEEP-PLAN-1226.md` at f2402465b4a03f2b62b42d1a5c4a7c4bf6d2d863. Offline refits on spent seeds 261200-261295, exploratory, read once.

## Reading: TO A AND B. Six seeds of 96 are lost on f16, none on the other six problems
The bar was 0 to 4 to go on, 5 to 12 to come back, more than 12 to stop. Nothing is designed or claimed until A and B rule.

Seeds solved of 96, by the start P = I/s:

| Problem | s = 1 (today) | 160 (printed only) | **1,600 (judged)** | 16,000 (printed only) |
|---|---|---|---|---|
| i.S0C0, i.S1C0, i.S0C1, i.S1C1, ii.twin (each) | 96 | 96 | **96** | 96 |
| ii.xor | 96 | 96 | **96** | 92 |
| f16 | 96 | 96 | **90** | 62 |
| f16, held answers right | 1.0000 | 0.9997 | **0.9876** | 0.9567 |
| f16, taught episodes right | 1.0000 | 0.9999 | **0.9912** | 0.9551 |

- The six seeds are near misses: 30 of 32 held answers right on five of them and 29 on one ("solved" needs 31). On f16, 65 seeds have no error at 1,600,
  25 have one, 5 have two and one has three.
- The loss looks real rather than noise: held and taught answers both fall step by step as the start gets stronger, as the plan feared. ticks4 solves 2 of 96 here.
- Six of 96 is 6%, with a 95% interval of 2% to 13%.

## The power a fresh block would have (asked for by the plan)
The chance that the new reader passes the signed "no worse" count on f16, by how often it truly loses a seed:

| Fresh seeds (most lost allowed) | 6% | 8% | 10% | 12% |
|---|---|---|---|---|
| 96 (12) | 0.99 | 0.96 | 0.84 | 0.63 |
| 128 (19) | 1.00 | 1.00 | 0.97 | 0.87 |
| 160 (25) | 1.00 | 1.00 | 0.99 | 0.93 |

## What stands behind the refits
- They repeat vrls's own answers in the block on all 672 problem-seed pairs, with 0 differences. On these seven problems vrls gets everything right, so that proves
  less than it did on c1d: slightly wrong percepts could pass too. What makes the plain read stand for the lesson's percept is the bind. Its one constructed unit
  has weight 0 everywhere, so nothing carried from one lesson to the next can move the membrane. The c1d repeat, with errors to match, supports it (B).
- 672 jobs, all exit 0, 3.8 core-hours of the 6 allowed. No score was opened before the last job ended. Rows: `vrls-c1d-look-1226/keep-1226/`.

## The trade, for A and B
Start 1,600 gains 0.060 (first half) and 0.055 (second half) of the untaught texts on c1d and costs about 1.2% of the answers on f16. Start 160 costs almost nothing on f16, and the first look had
printed 0.047 and 0.035 for it on c1d (its row "0.1 x lessons"). But only 1,600 was judged and the ruling says that no second value is tried, so this text does
not propose 160: taking it now would be a choice made after seeing the scores.

## The ruling (A and B, joint, 10:44Z)
Design the reader with P = I/160. A and B lifted their own "no second value" line for it, after seeing its scores, and say so. No other value follows, whatever a fresh block
says. The refits claim nothing for it. The design: `VRLS160-DESIGN-1226.md`.
