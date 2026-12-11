# Drift read result (coin-off joins), Dec 11

Line: docs/handoff/join-scale/DRIFT-READ-LINE-1211.md r1 (C+D folds), run from a detached
checkout at 33098a13. Seeds 48487-48494 gated, 48495 x3 plant (board claim via coordinator).
Reader: `drift_read.py --read` -> read.json (this folder). Host: py 3.14t, numpy 2.5.5, BLAS threads 1.

## Verdict

**FAIL. No lift (JOIN_GROWTH_LIMIT stays 1,024).**

- by_mark: 1,024 FAIL, 2,048 FAIL, 4,096 FAIL; lift_to = none.
- Plant: x3 wrap fires at 1,024 (seed 48495, rank1 gain 1.0: joiner p90 0.889 vs born 0.758), so the read is not VOID.
- Gated cells 288; law_not_met none; breaches 39, all on the rank1 stream
  (10 at 1,024, 14 at 2,048, 15 at 4,096), on 6 of 8 seeds (48487, 48488, 48490, 48492, 48493, 48494).
- Largest breach: joiner p90 - born p90 = +0.084 (slack 0.05).

Breaches at 1,024 (gain 1.0, rank1): 48487 band 1-1 +0.076; 48490 2-3 +0.064; 48492 2-3 +0.053;
48493 all +0.057, 0-0 +0.060, 8- +0.065; 48494 all +0.057, 1-1 +0.061, 2-3 +0.060, 8- +0.063.

## Reported beside the gate (not gated)

Medians over 8 seeds, gain 1.0, rank1 (born p90 0.726):

| mark | joiner p90 | gap median | gap max | longest chain | joiner-fed joiners (sum) | joiners above born p99 (median) |
|---|---|---|---|---|---|---|
| 1,024 | 0.757 | +0.031 | +0.057 | 29 | 180 | 16 |
| 2,048 | 0.774 | +0.047 | +0.073 | 43 | 2,101 | 45 |
| 4,096 | 0.782 | +0.052 | +0.083 | 59 | 10,137 | 113.5 |

- Deepest unmerged band is "8-" in every cell; no unreached joiners.
- The excess is present in the shallow bands too (depth 0 and 1 breach at 1,024), so it is not a
  chain-depth effect alone. It grows with N (median gap +0.031 -> +0.052).
- multi saturates at gain >= 1.0 (born p90 = 1.000, gap <= 0.002): the gate cannot see drift there.
  At gains 0.1/0.3 multi gaps are larger (median up to +0.064, max +0.129), rank1 up to +0.050/+0.075.
  Other gains are report-only by the line.

## What this means

- JOIN_GROWTH_LIMIT stays 1,024 for coin-off joins. No code change.
- Even a pass would only have been a precondition. Any live join still needs the NOCOIN contrast
  and Luan's yes, each time. The coin path stays held (ROUND2-RULING-1211.md).
