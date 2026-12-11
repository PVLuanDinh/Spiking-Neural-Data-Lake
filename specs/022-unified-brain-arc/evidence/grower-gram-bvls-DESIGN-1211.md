# Grower signed refit in Gram form: design r0 (2026-12-11, PR 23 owner; for reviewers A and B)

Basis: A+B finding relayed 2026-12-11 11:25Z. The base grower refit at 137 units takes 417 s with the
full-history flag OFF, and 94 % of that is `ng_snn._bounded_solve`, PR 23's signed BVLS (548 `lsq_linear`
calls on the raw augmented design). This row is about cost only. The objective, bounds and Dale rule do not change.

## 1. Lever

`_bounded_solve(S, Y, gamma, signs)` today runs BVLS per output column on `[S; sqrt(diag gamma)] b = [Y_c; 0]`
(rows n + L). Proposed form: A = S'S + diag(gamma) = L L' (Cholesky), then BVLS per column on `L' b = L^-1 S'Y_c`
(rows L). This is the same objective up to a constant, with the same bounds. It reuses `bounded_solve_gram`
(PR 67/68, ng_snn.py:288) unchanged, so there is one Gram code path for both refits.

## 2. Conditioning gate (the Gram form squares cond)

- The gamma floor bounds cond(A): gamma >= c0 = 1e-4 (default), so cond(A) <= (||S||_2^2 + max gamma) / c0.
- Gate: compute cond(A) with `np.linalg.cond` (O(L^3), next to the solve). If cond(A) > COND_CAP, or the Cholesky raises,
  use today's raw `lsq_linear` path. Counted by name (`gram_fallback`), never silent.
- COND_CAP proposed 1e10. In float64 the Gram solve's relative error is then about cond(A) x eps ~ 2e-6 in the worst
  case, which is still inside the equivalence tolerance in section 3. Q1 to A+B: this cap, or a tighter one such as 1e8.

## 3. Equivalence red (stated tolerances)

On the grower fixtures (the T4 sign fixtures, plus a planted near-collinear pair), with the flag on vs today's path:
- max |b_gram - b_raw| <= 1e-9 x max(1, max |b_raw|);
- relative objective difference <= 1e-12;
- after `project_to_signs`, the zero / nonzero pattern is equal wherever |b| > 1e-12. Entries below that are
  BVLS tie dust. Dev saw 2 pattern flips at |b| ~ 1e-20 in a 300-unit synthetic.
- Plus a red where the gate falls back: a planted cond(A) above the cap goes to `lsq_linear` and is counted.

Dev (synthetic only, /tmp, not a timing claim): 137 units x 1,000 rows x 10 outputs gave max |db| ~ 1e-14 and
relative objective 0, at cond(A) 7e3-7e4. 300 x 2,000 gave cond 3e5 and max |db| 1e-13.

## 4. Door

Constructor flag `gram_refit` on the grower model, default OFF. With it off, `_bounded_solve` runs today's code
unchanged. Red F0: on the PR 23 refit fixture, flag-off beta is byte-identical to a direct `lsq_linear` call on the raw
augmented system (the same calls as today, compared with `tobytes()`). The flag stays OFF for the whole CI1 counted run
(CI1 work, relayed 11:27Z): the Gram solve is not byte-identical, so flag-on could move unit counts and the x1.78 wall
row. Switching it on for CI1 needs its own dated amendment ruled by A+B before the freeze; it is considered only if the
PENDING-LOCK reading breaks the 4-day wall budget.

CI1 amendment s4 import-diff list gets one line: `growth/ng_snn.py _bounded_solve, flag off`.

## 5. Timing (CI1 calendar)

The flag changes the composed grower's refit time in the CI1 amendment's PENDING-LOCK wall. The timing read runs only
in the slot the CI1 work names. The CI1 work chose slot (a): the flag-off commit lands on the composed tree
(land-g3-main-1210) before the BUILD freeze and before the PENDING-LOCK dev-seed run (that wrapper logs the tree HEAD);
any commit there after the BUILD pin voids the pin. It reports the 137-unit refit
flag off vs on (same fixture, same box, idle) and the fallback count. Nothing here is a CI1 claim.

## 6. Order

r0 confirm by A+B -> reds' intents in their own commit -> build on PR 23 -> sha to A+B -> the same commit(s) onto the
composed tree before the freeze -> timing (flag on vs off) only as a report, never inside the CI1 counted run.
