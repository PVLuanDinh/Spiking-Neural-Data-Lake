# RIW r2 confirmatory look 2 (1.5 n0 = 9, seeds 52010-52018) -- read 2026-12-14

Same rule as LOOK1 (t(0.99667, 8) = 3.632). 162/162 outputs, no lambda edge, no void. Hashes: pilot/R2C-LOOK2-HASHES.txt.

| cell | P = POOL - REF, mean [LB, UB] | P | A = POOL - POOL-FF, mean [LB, UB] | A |
|---|---|---|---|---|
| 64_2048 (paired) | +0.052 [0.022, 0.081] | PASS | -0.003 [-0.011, 0.006] | undecided |
| 700_2048 (paired) | +0.096 [0.082, 0.109] | PASS | +0.002 [-0.011, 0.014] | undecided |
| 64_256 | +0.005 [-0.023, 0.033] | (read at stop look) | +0.003 [-0.018, 0.024] | |
| 700_256 (REF INPUT-ONLY) | +0.043 [0.023, 0.062] | (read at stop look) | +0.004 [-0.008, 0.016] | |

Verdict: NOT STOPPED. P passes at both paired cells; A (required where P passes) is undecided at both, so continue
to look 3 (2 n0 = 12 seeds): run seeds 52019-52021. Disclosed: A's bounds now sit tightly around 0 (well inside
+-0.02). Under the frozen rule A is decided only when a bound clears 0, so a true A of about 0 runs to the cap (18)
and reads INCONCLUSIVE there. That is the likely end state: wider input helps the readout, recurrence is not shown
to be why.
