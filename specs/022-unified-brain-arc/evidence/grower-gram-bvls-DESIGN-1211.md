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

## 7. A+B confirm (relay 2026-12-11 11:28Z) and folds: r1

A and B confirmed r0 for build with **COND_CAP = 1e6**: the relative error of the Gram solve is about
eps x cond(A), with eps = 2.2e-16, so the 1e-9 bar needs cond(A) <= 1e-9 / 2.2e-16 ~ 4.5e6. 1e6 leaves margin.
(Section 2's 1e10 is superseded.) Folds:
1. Two planted reds at the cap: a fixture with cond(A) just under 1e6 passes the section 3 bars with the Gram path
   taken, and a fixture just above 1e6 falls back (byte-identical to flag off) and counts `gram_fallback`.
2. A red that the gate's cond(A) is computed on a float64 matrix.
3. Same ridge, cited: today's path solves `[S; sqrt(diag gamma)] b = [Y_c; 0]`, i.e. ||S b - Y_c||^2 + b' diag(gamma) b
   (ng_snn.py `_bounded_solve`), with the same gamma vector `_solve_beta` builds (c1 exp(-k mu) + c0). The Gram form
   solves A = S'S + diag(gamma) with that gamma, so F0 and the equivalence red compare one objective.
4. The `gram_fallback` share is reported per refit on real rows and at scale (counters on the model,
   `gram_counts = {"gram", "fallback"}`); common fallbacks are named in the report.
5. The zero-pattern floor stays fixed at 1e-12 (section 3).

### 7.1 Reds' intents (tests/test_grower_gram_refit.py), committed before the build

- F0 flag off (default) on the engine refit fixture: `_bounded_solve` beta is byte-identical to a direct `lsq_linear`
  BVLS call on the raw augmented system, then `project_to_signs`.
- E1 flag on, same fixture: Gram path taken (`gram` counted 1, `fallback` 0); section 3 bars hold.
- C1 planted cond(A) just under 1e6: Gram path taken, section 3 bars hold.
- C2 planted cond(A) just above 1e6: fallback counted, beta byte-identical to flag off.
- C3 the gate's cond is computed on a float64 matrix (spy on numpy.linalg.cond).
- C4 a Cholesky failure falls back, counted, byte-identical to flag off.
- D1 the engine threads the flag: default False on every refit model (counters stay zero); True reaches the refit
  model and counts.

## 8. Build record (2026-12-11)

- `ng_snn.COND_CAP = 1e6`, with the eps x cond formula beside it. `_bounded_solve(..., gram=False, counts=None)`: with gram on,
  float64 A = S'S + diag(gamma); if cond(A) <= COND_CAP, `bounded_solve_gram`, then `project_to_signs`; a
  Cholesky `LinAlgError` or cond above the cap runs today's code, counted `fallback`. Flag off: the function body
  below the gate is unchanged.
- `NGSNN(gram_refit=False)` carries `gram_refit` and `gram_counts`; `_solve_beta` passes both.
  `NeurogenesisSelfImprove(gram_refit=False)` threads it to both NGSNN constructions (refit and restore).
- Reds tests/test_grower_gram_refit.py: 8 pass (F0, E1, C1, C2, C3, C4, D1, plus the cap-inside-bar constant check).
  Mutants: COND_CAP 1e7 fails C2; a float32 gate fails C3.
- Related run (-n 4): test_full_history_refit, test_grower, test_ng_snn*, this file: 68 pass, 2 fail. Both fails
  are PRE-EXISTING. test_grower::test_brain_five_arm_matches_t0 is already logged for BATTERY-OWED.
  test_ng_snn_decide::test_the_prior_survives_the_engine_persistence_round_trip (restore_growth_state returns
  False) fails on the build with the change stashed and on PR 23 f9492207b (before PR 67/68). Owed for BATTERY-OWED.
- CI1: the flag stays OFF for the whole counted run. Import-diff line for the CI1 amendment s4:
  `growth/ng_snn.py _bounded_solve, flag off` (plus `growth/neurogenesis_engine.py` constructor kwarg, flag off).
- Not done here: the timing read (flag on vs off at 137 units) and the per-refit `gram_fallback` share on real rows
  and at scale (fold 4). Both are reports, outside the CI1 counted run.

### 8.1 A+B checks on the build (relay 11:37Z)

- State bytes (A). `growth_state_bytes` writes named fields only (np.savez). Neither `gram_refit` nor `gram_counts`
  is among them, so flag-off bytes are unchanged and `gram_counts` does NOT persist: a restart starts the counters at
  zero, and the flag comes from the constructor. The refit fixture's flag-off blob crc32 is 2774131907 both on
  611850094 (pre-build) and on the build. Red S1 pins it on the cloud platform (Linux x86_64), and red S2 checks that
  the blob has no gram key. Existing blob tests test_one_grower_t4_sign + test_growth_stop_wire: 11 pass.
- C1 (B). C1 already asserts the section 3 bars (`_bars`) on the near-cap fixture, beside the path check.
- Timing owed (A): report the gate's share. np.linalg.cond is a full SVD and S'S is formed twice; a Cholesky-based
  estimate is the lever if the share matters.

**Dated line 2027-01-02 (owner G3): REMOVED with the signed solve it sped up** (`gram_refit`, `COND_CAP`); see the dated
line in one-grower-t4-sign-1205.md.
