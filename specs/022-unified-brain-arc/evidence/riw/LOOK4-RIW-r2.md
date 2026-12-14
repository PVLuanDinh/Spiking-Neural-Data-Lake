# RIW r2 confirmatory look 4 (2.5 n0 = 15, seeds 52010-52024) -- read 2026-12-14

Same rule as LOOK1 (t(0.99667, 14) = 3.181). 270/270 outputs, no lambda edge, no void. Hashes: pilot/R2C-LOOK4-HASHES.txt.

| cell | P = POOL - REF, mean [LB, UB] | P | A = POOL - POOL-FF, mean [LB, UB] | A |
|---|---|---|---|---|
| 64_2048 (paired) | +0.045 [0.026, 0.064] | PASS | -0.001 [-0.010, 0.007] | undecided |
| 700_2048 (paired) | +0.093 [0.085, 0.101] | PASS | +0.002 [-0.006, 0.010] | undecided |
| 64_256 | -0.004 [-0.021, 0.014] | (read at stop look) | +0.000 [-0.013, 0.013] | |
| 700_256 (REF INPUT-ONLY) | +0.042 [0.031, 0.052] | (read at stop look) | +0.003 [-0.004, 0.010] | |

Verdict: NOT STOPPED. Last look (3 n0 = 18): seeds 52025-52027; anything undecided there reads INCONCLUSIVE.
