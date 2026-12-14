# RIW r2 confirmatory look 1 (n0 = 6, seeds 52010-52015) -- read 2026-12-14

Rule: r1 s6 via r2 s5. One-sided bounds at alpha 0.05/3/5 per look (t(0.99667, 5) = 4.456). P decided when its bound
clears DELTA_POOL 0.02 either way (fail side counts only if the look's mde <= 0.04); A decided when its bound clears 0.
STOP at the first look where both PAIRED cells (64,2048) and (700,2048) are decided on P and, where P passes, on A.
108/108 outputs, no lambda edge, no void. Hashes: pilot/R2C-LOOK1-HASHES.txt.

| cell | P = POOL - REF, mean [LB, UB] | P | A = POOL - POOL-FF, mean [LB, UB] | A |
|---|---|---|---|---|
| 64_2048 (paired) | +0.047 [0.006, 0.088] | undecided | -0.000 [-0.012, 0.012] | undecided |
| 700_2048 (paired) | +0.095 [0.077, 0.113] | PASS | +0.001 [-0.018, 0.019] | undecided |
| 64_256 | -0.004 [-0.020, 0.012] | (read at stop look) | -0.002 [-0.038, 0.035] | |
| 700_256 (REF INPUT-ONLY) | +0.046 [0.020, 0.073] | (read at stop look) | +0.007 [-0.013, 0.027] | |

Verdict: NOT STOPPED. Continue to look 2 (1.5 n0 = 9 seeds): run seeds 52016-52018.
Not a decision, noted for the next look: A sits near 0 in every cell, so whatever the widened pool gains over the
copy reference is not yet attributable to recurrence (POOL-FF, the leak-only lesion, matches POOL so far).
