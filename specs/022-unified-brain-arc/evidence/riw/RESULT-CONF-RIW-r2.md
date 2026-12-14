# RIW r2 confirmatory result (stop at cap, 3 n0 = 18 seeds, 52010-52027) -- 2026-12-14

Rule: r1 s6 via r2 s5; one-sided bounds at alpha 0.05/3/5 (t(0.99667, 17) = 3.089). 324/324 outputs, all on code
043413709 and harness a6eae1e2a9c9, no lambda edge, no void. Hashes: pilot/R2C-LOOK5-HASHES.txt (looks 1-4 alongside).
Disclosed: 3 look-5 runs failed with errno 28 (D: full) and were rerun on C: (rc 0); their JSONs were copied into
out_r2c with matching hashes; their feature caches sit on C: (scratchpad riw_look5), not in out_r2c.

| cell | P = POOL - REF, mean [LB, UB], mde | P | A = POOL - POOL-FF, mean [LB, UB] | A |
|---|---|---|---|---|
| 64_2048 (paired) | +0.048 [0.031, 0.065], 0.022 | **PASS** | +0.001 [-0.008, 0.010] | INCONCLUSIVE |
| 700_2048 (paired) | +0.094 [0.086, 0.102], 0.010 | **PASS** | +0.002 [-0.006, 0.010] | INCONCLUSIVE |
| 64_256 (today's width) | -0.003 [-0.018, 0.012], 0.019 | **FAIL** | -0.001 [-0.012, 0.010] | INCONCLUSIVE |
| 700_256 (REF INPUT-ONLY) | +0.043 [0.034, 0.052], 0.012 | **PASS** | +0.000 [-0.007, 0.008] | INCONCLUSIVE |

## Verdict
- Widening works: a 2048-unit pool beats a lossless copy of its own input by +0.05 (64 in) and +0.09 (700 in), and a
  256 pool on the 700-wide frame beats the raw frame by +0.04. At today's shape (64, 256) the pool still adds nothing
  over the copy (FAIL, re-confirming CI-IN's R4).
- Attribution is INCONCLUSIVE at every cell, with bounds inside +-0.01: the recurrence-lesioned pool (POOL-FF, leak
  kept) does as well as the full pool. The gain is shown to come from the pool's nonlinear expansion, not from its
  recurrence. Scale of that null (P8 amendment): RS segment-mean features, SHD validation speakers, N up to 2048.
- Not a full pass (P passes, A does not), so the brain-shape switch (44b463f9) does NOT land under the frozen rule.
  What to do with it is the owner's call.
