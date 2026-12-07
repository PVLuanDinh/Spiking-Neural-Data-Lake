# (c) In-code EXACT posed certificate: one path inside diagnose_posed (DESIGN r0, 2026-12-07, TEXT ONLY)

**Status:** draft r0 for A+B via the coordinator. Nothing built or run, no seed. Branch `claude/project-thread-9fzoz5`
(PR 58). This follows the Step 0' pick (PICK = None, f47df27d) and A+B's 09:55Z choice of route (c). Both reviewers
refused the dev-tool licence.

## 1. What changes

`capacity_certificate.cone_core` decides today with float HiGHS LPs (tolerance `READER["tol"]`): step 1 (no box)
and step 2 (band). Only the bounded Farkas check (`_bounded_check`) is exact. So a system whose float LP status
is 2, or whose float margin lands just under the threshold, reads UNRESOLVED even where the exact answer is
decided. That is xor RSTDP_D (in-code UNRESOLVED; exact dev tool CAPACITY_IN_BAND, robust, 270e00df) and 7 of 8
pick candidates.

**Change:** `cone_core`'s step 1 and step 2 decisions come from an exact rational LP (the method of
tests/branch_k_exact_lp.py: Fraction tableau, HiGHS basis as a warm start only, checked exactly; cold two-phase
as the fallback). That code moves into src as part of `capacity_certificate` (one module, P2). The test-side
tool then becomes a thin import of it, or is deleted with a dated P3 line if nothing else uses it.

- **Exact by construction (1).** Every verdict (CAPACITY_IN_CONE, CAPACITY_IN_BAND, SEPARABLE_IN_CONE) is read
  from an exact optimum or an exact Farkas certificate checked in Fractions. A float status or a float margin
  never decides. Knife-edge systems keep the existing `_resolution_merge` rule (CONE_RESOLUTION_ULPS = 4 ->
  CAPACITY_AT_RESOLUTION) ahead of the LPs, unchanged.
- **One path (2).** The float LPs stay only as the warm-start source. There is no second diagnose and no flag:
  `diagnose_posed` -> `_branch_k` -> `cone_core` is the one path, and its float decision lines are removed.
- **No threshold moves (5).** The band threshold T = max(D1 one deposit, floor x scale), `w_max`
  (canonical_out_w_max), the margin cap and the D1 floors are read exactly as today (converted to Fraction from
  their float values, recorded).
- **Inputs.** The exact LP takes the same float inputs (psp, E rows, w0, w_max), each converted exactly with
  `Fraction(float)`. So "exact" means exact on the float data the read produced. The sensitivity check (section
  3) covers what that leaves open.

## 2. Cost bound (6)

- **Budget:** 600 s wall and 200,000 pivots per certificate at width 256, whichever comes first, pre-written.
  Over budget -> UNRESOLVED with `why: "exact certificate over budget"`, counted in its own column, and never
  read as CAPACITY or SEPARABLE.
- Reported per certificate: seconds, pivots, which start decided (verified / dual simplex / cold), and the system
  size (rows x columns).
- **Scale line:** the cone system has `n_labels x items` variables and `items x (labels - 1)` margin rows, plus
  2 band rows per weight. Exact pivots on dense Fraction tableaux grow worse than linearly in that size, and the
  item count grows with the problem (all units drive every key under a1; under a2, units in scope). This does
  not reach Luan's scale as is. A later **narrowing row** (warm start from the last certificate, rows restricted
  to reached units / the support of the previous witness) is owed before any live use at scale and goes on the
  adoption checklist.

## 3. Measured sensitivity (4)

For each certificate in Step 0 (and in every later pick): re-run the exact read with each float input perturbed
(a) by 1 ulp, in the same deterministic set of 7 perturbations as tests/branch_k_xor_sensitivity.py (all-up,
all-down, 5 keyed random), and (b) by a relative 1e-9 in the same 7 patterns. **If any verdict kind flips, that
system is "not certified"** (column `sensitive`). For the pick's c1 it counts as not CAPACITY.

## 4. Step 0 (STOP point, before the pick is re-run)

1. **Parity reds first** (they must pass on the new path before any agreement read):
   - R-PARITY-XOR: xor RSTDP_D in-code = CAPACITY_IN_BAND, robust (no flip across the 14 perturbations), as
     signed at 270e00df;
   - R-PARITY-TWIN: twin RSTDP_D in-code = SEPARABLE_IN_CONE with exact m_band = 0.50793157... (matches
     gate10-branch-k-exact-read, 8 digits).
2. **Agreement table** on the 8 pick candidates (same binds as f47df27d: brain seed 0, RSTDP_D, silent seed unit):
   the new in-code verdict next to the dev tool's verdict (`branch_k_exact_lp.exact_cone_read` at f47df27d's tree,
   report-only), with time, pivots and sensitivity. **Any disagreement stops the row until it is explained.**
3. Report to A+B and stop.
4. Then (7): re-run the pick unchanged (same list, same rule, same tool except c1 now reading the exact path).
   A candidate read SEPARABLE is not a growth fixture, and that is a result. If PICK = None again, it goes to the
   encoding/cue owner with each candidate's reasons.

Interim (8): until this lands, the dev tool may be cited beside the pick as report-only. It licenses nothing.

## 5. Reds (written first)

1. R-EXACT-ONE-PATH: `diagnose_posed`'s branch K decision calls the exact core. A static scan finds no float
   status or float margin comparison deciding a kind in `cone_core`.
2. R-EXACT-NO-FLOAT-VERDICT: a planted system whose float LP returns status 2 but whose exact optimum is positive
   reads SEPARABLE_IN_CONE (or CAPACITY when exactly infeasible), never UNRESOLVED-by-status.
3. R-EXACT-THRESHOLDS-UNCHANGED: T, w_max, the margin cap and the D1 floor recorded on the row equal today's
   values bit for bit.
4. R-EXACT-RESOLUTION-FIRST: a planted 3-ulp merge still reads CAPACITY_AT_RESOLUTION before any LP runs.
5. R-EXACT-BUDGET: a planted system with a pivot cap of 1 reads UNRESOLVED "exact certificate over budget",
   counted apart.
6. R-PARITY-XOR and 7. R-PARITY-TWIN (section 4.1).
8. R-SENSITIVITY: the 14-perturbation runner flips a knife-edge planted system and marks it `sensitive`. c1 of
   the pick refuses a sensitive CAPACITY.
9. R-ONE-MODULE: the exact core lives in `capacity_certificate` only. The tests/ tool imports it (or is gone)
   and carries no second implementation.

## 6. Open questions for A+B

- Q1: the budget (600 s / 200,000 pivots at 256). Proposed, not derived; fixed in the reds commit.
- Q2: delete tests/branch_k_exact_lp.py after the move (dated P3 line), or keep it as a thin import for its
  existing reads' replays?
- Q3: section 3's perturbation set (7 ulp + 7 relative-1e-9 patterns, the existing sensitivity runner's form).
  Enough, or one per input coordinate where cheap?
- Q4: the RSTDP_BRAIN arm (free signs) made the dev tool's exact read exceed 25 min on xor. Does this row cover
  only STRUCT arms (RSTDP_D, RSTDP_BYPASS) under the budget and leave FREE arms on the budget's UNRESOLVED, or
  must FREE arms fit too?
