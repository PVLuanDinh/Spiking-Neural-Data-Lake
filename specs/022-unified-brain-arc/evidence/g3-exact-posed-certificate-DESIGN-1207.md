# (c) In-code EXACT posed certificate: one path inside diagnose_posed (DESIGN r1, 2026-12-07, TEXT ONLY)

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

## 7. r1: A confirmed r0 for build, B confirmed for r1 with changes (2026-12-07 09:57Z). This section governs.

### 7.1 What a sensitive verdict licenses (B MEDIUM 1)

- The perturbed reads all give a CAPACITY kind (a flip between CAPACITY kinds, e.g. cone to band, is reported):
  the system **licenses**.
- Any perturbed read gives SEPARABLE_IN_CONE or UNRESOLVED: the verdict is **UNRESOLVED-SENSITIVE**. It gives no
  licence and is counted apart. A knife-edge SEPARABLE base that flips is UNRESOLVED-SENSITIVE as well.
- Reds R-SENS-CAP-FLIP-LICENSES, R-SENS-TO-SEPARABLE, R-SENS-TO-UNRESOLVED.

### 7.2 Budget covers the whole decision (B MEDIUM 2, Q1)

- One budget per decision: **600 s wall and 200,000 pivots at width 256**, perturbations included. Fixed in the
  reds commit before any candidate runs.
- Perturbations run only when the base is knife-edge: |m_cone| or |m_band - T| is at or below the resolution
  threshold, `CONE_RESOLUTION_ULPS x spacing(max(|G|max, T))`. A clear base verdict stands alone.
- Time and pivots per decision are reported as a distribution (min / median / max over the agreement table).
- A budget UNRESOLVED is never read as CAPACITY or SEPARABLE and never licenses a draw.
- Scale row (one line, owed): warm-started reuse, reached units only, or a reach-style envelope, before any live
  caller or any run with more than a handful of decisions.

### 7.3 Q2: the tool stays as a thin import (A's form; earlier records cite it by path)

tests/branch_k_exact_lp.py re-exports the src core. Red R-TOOL-SAME-OBJECT: `tool.exact_cone_read is
cc.exact_cone_read` (and `exact_lp_max`). Red R-CALLERS-IMPORT-SRC (B): every current caller (branch_k_exact_read,
branch_k_xor_sensitivity, unit_source_step0, test_branch_k_exact_lp) reaches the src function. Disclosed:
branch_k_exact_read's pivot counter patched `tool._pivot`; after the move it patches the src module's `_pivot`
(spent reads' rows stay as recorded).

### 7.4 Q3: the 14 directions (named, seeded, recorded, fixed in the reds commit)

Two magnitudes, (a) 1 ulp per coordinate (`numpy.nextafter`) and (b) relative 1e-9, times 7 directions:
1. phi rows (psp) up; 2. phi rows down; 3. margin target T up; 4. T down; 5. w_max up; 6. w_max down;
7. one random joint direction over psp, T and w_max, signs drawn from `random.Random(crc32("exact-sens:" +
digest of the system))`.
Every perturbed read records its direction, magnitude and kind in the result.

### 7.5 Q4: FREE arms

Unmarked FREE arms (RSTDP_BRAIN, RSTDP_BRAIN_SHUF, RSTDP_BRAIN_PRODNEUTER) are out of scope. They read UNRESOLVED
with `why: "CONE_FREE: unmarked FREE arm outside the exact row (no claim leans on it)"` without running the exact
core, counted apart. This changes what those arms read today (the float path could say SEPARABLE_IN_CONE on
them), and the change is disclosed. A marked RSTDP_BRAIN reads STRUCT under PR 57. One parity case is owed for it
once PR 57 is in this stack.

### 7.6 Reds added in r1

10-12. R-SENS-* (7.1). 13. R-BUDGET-INCLUDES-PERTURBATIONS: a knife-edge planted system whose perturbations
overrun the pivot cap reads UNRESOLVED over budget. 14. R-CLEAR-NO-PERTURB: a clear base runs no perturbation.
15. R-TOOL-SAME-OBJECT, 16. R-CALLERS-IMPORT-SRC (7.3). 17. R-FREE-OUT-OF-SCOPE (7.5).
18. R-DIRECTIONS-FIXED: the 14 directions and their seed rule equal the list in 7.4.

## 8. Build record (2026-12-07, on r1 ec85fe20, reds 5fd82b52). No run, no seed.

**Built.** The exact core now lives in `capacity_certificate` (exact_lp_max, warm start, checks,
`exact_cone_decide`, `exact_cone_read`). `cone_core` is one decision: resolution rule, then FREE scope, then
`exact_cone_decide` (exact step 1, then the exact band). HiGHS only proposes a starting basis. Budget
`EXACT_BUDGET` = 600 s / 200,000 pivots per decision, checked at every pivot and shared with the perturbed
reads. Over budget gives UNRESOLVED "exact certificate over budget" with `over_budget` true.
`sensitivity_verdict` and the 14 perturbations are built as 7.1-7.4 (T is nudged after it is computed; joint
signs come from `Random(crc32("exact-sens:" + system digest))`). The row records `exact_pivots`,
`exact_seconds`, `system_size`, `start1`/`start_band`, `m_cone_exact`/`m_band_exact`, `sensitivity` and
`sensitivity_verdict`. `needed_w` is still a float report, given only beside a band reading that is not a
witness. tests/branch_k_exact_lp.py is a thin re-export. tests/branch_k_exact_read.py now patches `cc._pivot`
(disclosed in 7.3).

**Reds.** 17 of 18 pass. That includes R-PARITY-TWIN: SEPARABLE_IN_CONE, decided_by exact, margin
0.50793157, real read right. R-EXACT-NO-FLOAT-VERDICT also passes with HiGHS returning status 2 everywhere.
Branch K suites: 3 old reds were changed, each with a dated line in the test:
- r2_1 and r2_6 now read `decided_by` "exact", where they read "step 2" / "bounded check" before;
- r2_1's certificate source is now "exact dual", where it was a float snap before;
- r2_3's planted case used FREE signs and now reads CONE_FREE. The box-only miss it pinned cannot happen any
  more, because the exact path has no c box.

Related suites: 307 pass and 41 xfail. One failure was already there before this build
(test_canonical_adapter_ready::test_a_fully_bound..., a SimpleNamespace without `arm`; it fails the same way
on 5fd82b52).

**FINDING, HELD for A+B: R-PARITY-XOR conflicts with 7.1/7.2 as written.** The red is strict xfail with
the reason.
- The exact path reads xor RSTDP_D **CAPACITY_IN_CONE**: m_cone = -1.98e-10 exactly, the same as the dev
  tool. It took 40 pivots and 0.03 s.
- The 7.2 trigger (CONE_RESOLUTION_ULPS x spacing(max(|G|, T)), about 1e-15) calls this base clear, so no
  perturbation runs. That trigger misses a case already measured as sensitive (a36b0c58: 1-ulp psp nudges
  flip m_cone).
- Forced with the trigger off (dev, report only), all 14 xor reads are CAPACITY: 9 IN_CONE and 5 IN_BAND
  (psp+ ulp, psp- ulp, joint ulp, psp+ rel1e-9, joint rel1e-9). The system licenses, but R-SENS row 1 keeps
  the base kind, so the read stays IN_CONE.
- The signed reading (270e00df) is "CAPACITY_IN_BAND (IN_CONE knife-edge)". The red expects that, and no
  rule in r1 produces it.
- Forced on twin, all 14 reads are SEPARABLE, so it holds.
- Cost, forced: xor 856 pivots / 11 s; twin 1,170 pivots / 20 s (base 3 s).

Choices for A+B:
- (a) **Always run the 14 reads** on any CAPACITY or SEPARABLE base, cheap at this size and inside the
  budget. When reads flip between CAPACITY kinds, report the weakest kind that holds on every read
  (IN_BAND, because IN_CONE implies IN_BAND) and record the base kind beside it. This amends R-SENS row 1
  (kind IN_BAND, base IN_CONE recorded) and makes R-PARITY-XOR pass as written. Recommended: it matches
  the signed reading.
- (b) Keep the base kind and widen the trigger to a relative one (for example |m| <= 1e-9 x max(|G|, T)).
  R-PARITY-XOR then changes to "CAPACITY_IN_CONE, licenses, 5 flips".
- (c) Keep r1 as written. xor reads IN_CONE with no sensitivity record, against the signed reading.

Step 0's agreement table waits for this ruling and A+B's go.

## 9. Dated amendment of R-SENS row 1 (A+B ruling via coordinator, 2026-12-07 10:11Z, PRE-DATA)

This section replaces 7.1 and 7.2's trigger. A and B agreed on how a result is reported and what it licenses.
On when to perturb, A's stricter form was taken: guessing which margins are clear was already wrong once on
xor.
- **Always perturb.** Any CAPACITY or SEPARABLE base runs the base read plus all 14 perturbations.
- **Same side on every read: licenses.** The kind reported is the **weakest** kind seen on any read
  (CAPACITY_IN_CONE, then CAPACITY_IN_BAND, then CAPACITY_AT_RESOLUTION, weakest last). `base_kind` and
  `sensitivity_split` (counts over the 14 perturbed reads) go beside it.
- **Any read crosses sides, or reads UNRESOLVED:** the result is UNRESOLVED-SENSITIVE. It is not certified for
  c1, licenses nothing and is counted apart.
- **Budget** covers the perturbations. Going over reads UNRESOLVED "exact certificate over budget".
- **Reds re-pinned or added:**
  - R-SENS row 1 becomes IN_CONE + 14 x IN_BAND -> CAPACITY_IN_BAND.
  - R-CLEAR-NO-PERTURB is replaced by R-ALWAYS-PERTURB.
  - Added: R-SENS-CROSSING-SIDES and R-BUDGET-INCLUDES-PERTURBATIONS (pivot cap at half the full
    decision).
  - R-PARITY-XOR is re-pinned to "CAPACITY_IN_BAND, licenses, base IN_CONE, 9/5 split recorded".
- **Scale line.** One decision costs about 15 times one read. B's relative trigger, |m| <= 1e-6 x max(|G|,T),
  goes into the narrowing row as the first candidate for loop-scale cost.
- **Step 0 stop rule.** If the in-code result and branch_k_exact_lp disagree on side, the row stops. If they
  disagree on kind only (same side), the difference is reported and explained, and the row goes on.

## 10. Agreement table signed; cost fold (ii); re-pick prediction (2026-12-07 11:12Z, A+B, PRE-DATA)

- **Agreement table SIGNED.** 90504985, labels fixed: ac1d = "in-code UNRESOLVED (budget); tool
  CAPACITY_IN_BAND in 112 s for one read", counted apart. aii is UNRESOLVED on both. Neither is licensed.
  ac1d is not a stop.
- **Cost fold (ii), accepted by both.**
  - `perturb_until_crossing` stops at the first perturbed read that leaves the base's side. That is a read
    that is not a CAPACITY kind on a CAPACITY base, or not SEPARABLE on a SEPARABLE base; the licence is
    gone at that point.
  - When every read stays on the side, all 14 run, because weakest-kind reporting needs them all.
  - The row records `sensitivity_reads_run`.
  - Red R-EARLY-STOP-SAME-VERDICT: the early stop gives the same verdict as the full run, and the same
    split when nothing crosses.
- **Refused for this pick.**
  - (i) Raising the budget: it was fixed before data, so it goes to the narrowing row.
  - (iii) A's always-perturb stands as ruled at 10:11Z. B's relative trigger stays the first candidate in
    the narrowing row.
- **Re-pick, unchanged.** Same rule (first in CANDIDATES with c1-c4 all true), same list and order, same
  binds, 600 s budget. The step 0 tool now also records a licence row beside c1: base kind, verdict, split,
  reads run, seconds, pivots, margin and T. This is recording only.
- **PREDICTION, written before the run:** c1 holds on 5 candidates (i.S1C0, i.S1C1, U, U_S, i.S0C1), and the
  pick is **i.S1C0**.
- **Report-only beside the pick.**
  - ac1d is re-run under (ii), with a note on whether it decides inside 600 s. All 14 of its reads must run
    if they stay CAPACITY, so the fold alone does not cut its cost.
  - Would ac1d rank above the winner if it were licensed? The rule ranks by list order, and ac1d is 6th.
