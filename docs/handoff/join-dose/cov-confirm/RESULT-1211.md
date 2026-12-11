# Replay-coverage read: confirmatory result (2026-12-11)

Seeds 50334-50380 (47, SEEDS.md line 141, board 4901e1b), read once, from a detached checkout at
64db0a76 (r2, signed by C+D). Arms COIN, NOCOIN, HALFPERM at the 1,024 mark. Margins: the dose read's,
sha 8914df0f (rank1 0.0212, multi 0.0444). Reader `read.py cov`, output `READING.json`.

## Checks: all hold

No seed is void. f = 1 reproduces the refit read exactly, NOCOIN is exact, and law_met holds.
HALFPERM at f 1.0 reads HARM against NOCOIN-FROZEN on both streams (r2 item 5), so the read is not void.

## Result: f* = 1.0

COIN-REFIT(f) - NOCOIN-FROZEN, five-gain mean, n = 47 (lower bound 0.025, upper bound 0.025/4):

| cell | mean | lower | upper | label |
|---|---|---|---|---|
| rank1 f 1.0 | -0.003 | -0.016 | +0.013 | NO-HARM |
| rank1 f 0.9 | -0.014 | -0.026 | +0.002 | LOSS WITHIN MARGIN |
| multi f 1.0 | +0.014 | +0.001 | +0.030 | NO-HARM |
| multi f 0.9 | -0.013 | -0.025 | +0.003 | NO-HARM |

f* = 1.0: only the full training half recovers within the margin on both streams. At f 0.9, rank1's
97.5% lower bound (-0.026) passes its margin (0.021). Nearly all of that loss is data-only: the no-join
refit at f 0.9 loses -0.013 by itself, against -0.001 join-only.

## Co-reported at every f (report only)

| f | rank1: join-only / data-only | multi: join-only / data-only |
|---|---|---|
| 1.0 | -0.003 / 0.000 | +0.014 / 0.000 |
| 0.9 | -0.001 / -0.013 | +0.010 / -0.022 |
| 0.5 | -0.007 / -0.113 | +0.004 / -0.158 |
| 0.25 | -0.009 / -0.129 | -0.001 / -0.209 |
| 0.1 | -0.003 / -0.111 | -0.001 / -0.220 |

Recovered fraction (one seed excluded per stream by name: rank1 50344, multi 50380), median (minimum,
seeds below 0.5): rank1 0.89 (0.59, 0) at f 1.0 and 0.80 (0.48, 1) at 0.9; multi 1.17 (0.46, 3) and
0.94 (-0.03, 7). From f 0.5 down the median is at or below 0 on both streams.

D's dev finding (r2 item 3) is re-read on 47 seeds: below the feature count (f 0.5 to 0.1, at most 150
rows against 257 features), a partial refit loses 0.11 to 0.22, far more than keeping the frozen
readout, and the join adds almost nothing to that (join-only within ±0.01).

## Claim, in scope

On E1's rank1 and multi streams at 1,024 units, a born-line refit after seed-law joins with the coin
wins the loss back to within the margin only from the full training half (f* = 1.0 of the tested
1.0 / 0.9). f* is bound by this fit's 299 training rows, 257 features and ridge 1e-2: a count for E1 on
this pool, never a live coverage rule. E1's streams are stationary, so this tests amount, not recency.
Seed-law joiners; no bound for grown joiners. Real coverage on the live brain is not measured (the lake
holds no percept or transition record; R2/T103 owns replay). The live coin stays OFF (REPOINT_RULE).

Signed by C and D (2026-12-11 ~01:42Z); both reproduced f* = 1.0.

## Note for Luan (C+D joint text)

"The refit wins the join's loss back only on the readout's whole training set (f = 1.0, NO-HARM on both
streams). At 90% it stays within the margin on multi and loses up to the margin on rank1, and that loss
comes from the reduced data, not from the join. At half the training set or less, a refit holds no more
than leaving the readout frozen, and on multi it loses up to twice as much (−0.15 to −0.22 against
−0.11). So a sleep refit after a join should run only when the readout's replayed training data has
more rows than the readout has features. Full coverage wins the loss back within margin on both
streams; 90% wins back nearly all of it, with the residual from the reduced data, not the join. With
fewer rows than features, the readout should stay frozen. The rows-to-features boundary (about 0.86
here) rests on the tested points 0.9 (wins) and 0.5 (loses); coverage between them was not tested."

- Tail: multi at f 0.9 has a minimum recovered fraction of −0.03, with 7 seeds below 0.5.
- Scope: seed-law joiners, born lines, ridge 1e-2, 299 training rows, stationary streams.
