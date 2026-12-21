# RIW-T dev-seed checks, round 1 (seed 9599, PREREG-RIW-T r3.2 section 2) -- 2026-12-14

Harness riw_t.py sha 8c9595e5096d. Run 09:33-11:15Z under HEAVY-RUN.lock (riw-t-dev). Raw JSON: C:\Users\vinhl\riw-t\dev\round1\.
Rows: 40,760 train / 10,192 validation snapshots per cell; future-lag rows 33,498 / 8,453 (64) and 32,781 / 8,295 (700).

| check | 64_2048 | 700_2048 | verdict |
|---|---|---|---|
| ACTIVITY (rows active / non-constant cols) | 1.00 / 0.95 both arms | 0.99 / 1.00 both arms | pass |
| LAMBDA edges | none | none | pass |
| R2_0 POOL / FF | 0.855 / 0.858 | 0.429 / 0.433 | pass (> 0.05) |
| RATE POOL / FF | 0.999 | 1.004 | pass, no reference swap |
| PLANT dose gains a=0.01..0.3 | 0.55, 0.84, 1.00, 1.03, 1.04, 1.04 | 0.003, 0.013, 0.059, 0.19, 0.35, 0.46 | 700: a_lo = 0.05, a_hi = 0.15. 64: NO grid point in [0.05, 0.15] -- overshoots (see below) |
| ANCHOR MC(POOL) / MC(FF), conditional | 0.331 / 0.269 | 0.133 / 0.118 | DELTA_MC 0.10 = 37% / 85% of dev MC(FF); fixed |
| COST, one seed | 25 min | 101 min | 2 cells in parallel, 6 BLAS threads each |

Reds computed early on the dev seed (they are judged on the pilot):
- FUTURE-LAG POOL - FF: 0.003 / 0.00003 (would pass). t+1 mutant: 0.86 / 0.33 (reddens).
- Graded mutant 0.9 phi_t + 0.1 phi_{t+1}: 0.0115 / 0.0103 -- BELOW 0.02, so on the pilot it would stop the row.
- PLANT-FUTURE (lag 3 / lag 12 at a_hi): -0.001 / -0.003 (64), 0.009 / -0.0004 (700) -- pass.
- PLANT-X derangement: 0.003 / -0.005 (no gain, as built). Permutation A: -0.0001 / -0.0002.

Dev contrast seen (not a decision; dev seed is never scored): A_MC 0.063 (64) and 0.015 (700). The pool's extra
memory is mostly lag 1 (0.154 vs 0.113 at 64). DELTA_MC is NOT changed in response; disclosed here because it was seen.

## Two pre-freeze problems, and the proposed folds (for reviewer confirm)
1. 64-cell plant dose: section 2 says a row stops when no grid a reaches [0.05, 0.15]. The rule was written for an
   instrument too insensitive to see planted memory; here the 64 cell is MORE sensitive (gain 0.55 already at 0.01).
   Fold: extend the grid downward (0.001, 0.002, 0.005) before freeze; the stop clause keeps its meaning for the
   insensitive direction. Round 2 measures it.
2. Graded mutant weight 0.1 lacks power (0.011 < 0.02). Fold: pick the graded weight from {0.2, 0.3, 0.5} as the
   smallest whose dev future-lag gain is >= 0.04 (2x the red threshold) in both cells; pinned at freeze.
   Round 2 measures it (harness sha bba6cd250ddc adds the mix grid on the dev seed only).

Projection: pilot of 10 seeds at 2 cells, 2-3 seeds at a time, about 8-12 h of machine time. A cap campaign at
3 n0 = 30 seeds is about 3x that.

# Round 2 (harness sha bba6cd250ddc, finished 2026-12-15 06:11Z; raw JSON C:\Users\vinhl\riw-t\dev\)
Every round-1 number reproduced exactly (determinism across the two runs, same seed).

Graded mutant, dev future-lag gain over FF (64 / 700): mix 0.1 0.011/0.010; 0.2 0.055/0.031; 0.3 0.140/0.047;
0.5 0.433/0.169. Pre-stated rule (smallest of {0.2, 0.3, 0.5} with >= 0.04 in both cells) picks w = 0.3.

Plant dose gains, extended grid a = 0.001, 0.002, 0.005, 0.01, ...:
- 64_2048: -0.216, -0.115, 0.277, 0.550, 0.836, 1.003 ... NON-MONOTONE and NEGATIVE at the two smallest doses;
  no grid point lands in [0.05, 0.15]. A planted memory should never lower MC: the negative gains are an
  instrument artifact, cause not yet known (suspect: the plant turns the ~5% constant spike columns, which z-score
  to exactly 0, into unit-scaled columns).
- 700_2048: ~0, ~0, 0.0007, 0.003, 0.013, 0.059, 0.190 ... monotone; a_lo = 0.05 (0.059), a_hi = 0.15.
Open for the reviewer confirm: how the 64 cell's plant red is defined (section 2's stop clause read literally stops
the 64 cell's row; the artifact may also touch the plant's meaning at the doses used).

# Round 3 (harness sha 5c7dec03c283: plant only into fold-wise non-constant columns, graded mutant w = 0.3;
# finished 2026-12-15 15:30Z; raw JSON C:\Users\vinhl\riw-t\dev\)
Decided numbers unchanged from rounds 1-2 (A_MC 0.0625 / 0.0154; the decided path does not use the plant).
Plant dose gains a = 0.001 ... 0.3:
- 64_2048: -0.002, 0.000, 0.012, 0.050, 0.332, 0.697, 0.931, 1.006, 1.026 -- monotone now; the artifact is gone.
  a_lo = 0.01 (gain 0.0503, inside [0.05, 0.15] at the lower edge -- disclosed), a_hi = 0.03.
- 700_2048: unchanged (no constant columns): a_lo = 0.05 (0.059), a_hi = 0.15.
Graded mutant 0.7 phi_t + 0.3 phi_{t+1}: future-lag 0.140 / 0.047 (> 0.02). t+1 mutant 0.860 / 0.332.
FUTURE-LAG POOL 0.003 / 0.000; PLANT-FUTURE lag 3: -0.001 / 0.009, lag 12: 0.000 / -0.000; PLANT-X -0.003 / -0.005;
permutation A -0.0001 / -0.0002. Every section-2 check passes. Cost per seed: 23 min (64) and 95 min (700).
