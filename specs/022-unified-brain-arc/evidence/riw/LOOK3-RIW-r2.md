# RIW r2 confirmatory look 3 (2 n0 = 12, seeds 52010-52021) -- read 2026-12-14

Same rule as LOOK1 (t(0.99667, 11) = 3.334). 216/216 outputs, no lambda edge, no void. Hashes: pilot/R2C-LOOK3-HASHES.txt.

| cell | P = POOL - REF, mean [LB, UB] | P | A = POOL - POOL-FF, mean [LB, UB] | A |
|---|---|---|---|---|
| 64_2048 (paired) | +0.049 [0.026, 0.072] | PASS | +0.000 [-0.010, 0.011] | undecided |
| 700_2048 (paired) | +0.093 [0.083, 0.104] | PASS | +0.000 [-0.009, 0.009] | undecided |
| 64_256 | -0.002 [-0.025, 0.021] | (read at stop look) | +0.001 [-0.015, 0.017] | |
| 700_256 (REF INPUT-ONLY) | +0.042 [0.029, 0.056] | (read at stop look) | +0.003 [-0.006, 0.011] | |

Verdict: NOT STOPPED (A undecided at both paired cells). Continue to look 4 (2.5 n0 = 15): seeds 52022-52024.
