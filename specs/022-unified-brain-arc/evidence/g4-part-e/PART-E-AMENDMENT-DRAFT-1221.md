# DRAFT r0, pre-data -- G4 Part E: T4's wiring half as G4 runs it (2026-12-21)

Status: DRAFT, unreviewed. Owes reviewers A + B before any non-fixture run. No H01 edge or position was read
for it. Every number below is from synthetic records.

Plan rows: PLAN-FINAL G4 / T112 ("T4's wiring half"), G-R4's T4 clause, engine design d2.8 row P14c.
Frozen texts it serves, unchanged: `g4-wiring-prior.md` 3.4 and 2.14 A13; `g7-unit-label-gate.md` 2.7 and its
amendments (b), (c), (k); the 2026-10-04 D22 amendment (`dbar`).

## 1. What was unbuilt, and what this adds

On main b4480db3, G7's half of T4 is built: `instruments/unit_organization.py` has the exact-M sampler, every
arm (RULE, DIST-ONLY, FLAT-KERNEL, NO-LAYER, IMPOSED, RANDOM, RANDOM-SEQ), Louvain Q, IR1-IR3 and the
verdicts (`t4_wiring_half`). G4's half was not: nothing read a Part B record into N, M, the kernel, beta and
the substrate, and nothing called `t4_wiring_half`. Its only callers were G7's tests.

This adds `instruments/g4_part_e.py`, that glue only, and `tests/test_g4_part_e.py`. It chooses no number
the record does not carry. It runs IR1 and IR2 first and refuses on either failing.

## 2. Why the counted run cannot happen yet (blocked, not owned here)

- **Part B has no READ record.** `tools/g4_partb_campaign.json` on main reads `REFUSED_FRAME` (Dec 5).
  `run()` on it returns REFUSED (pinned by a test). The new Part B instrument (Part B-L, frame F4) is on
  draft PR 123, owned by the thread "Build a measured G4 wiring instrument". It has not read H01.
- **The Part B-L record must carry `dbar`.** D22 says T4 waits if `dbar` is absent. The old
  `build_record` writes it. The Part B-L design draft (PR 123, r5) names the kernel, density and
  `um_per_step` fields but not `dbar`. Ask for PR 123: write `dbar` (the existing `dbar()` function) into the
  record T2 and T4 read.
- **beta:** Part B2 never ran. The record's `beta_fallback` is honoured: beta = 0 and the shared-partner
  clause is reported untested. At beta = 0 RULE and DIST-ONLY are the same draw, so that contrast has zero
  variance and reads NOT MET by ruling 9. That is the untested state, not a red.

## 3. Choices 2.7 leaves open (r0 as sent; RULED by reviewer A, choice 2 settled by A + B, 2026-12-21)

1. **"Sheet side".** The side of the square of equal area, sqrt(N / density). `place_labeled` draws a disc
   whose diameter is 1.128 times that, so the square side is the stricter reading. A: CONFIRM.
2. **"The tangential sigma" of a mixture kernel. SETTLED (A + B, 2026-12-21): B's version with A's joint
   additions; every addition is report-only, none is a gate.** A withdrew the per-axis-SD gate.
   - **Gate:** N reads the record's `sigma_um` (`t4_inputs` returns it; `choose_n` gates on it). The kernel's
     per-axis SD, sqrt((a s^4 + 3 c l^4) / (a s^2 + c l^2)), is printed beside it (`kernel_sd_um`) as a sizing
     input and gates nothing. There is no mixture-aware gate.
   - **Tail line:** every result prints the "radial kernel mass beyond the half-side for a unit at the sheet
     centre" (`TAIL_MEASURE`, `tail_mass`) with its inputs (a, sigma, c, lambda, half-side). The two kernel parts
     are weighted by 2-D mass, a s^2 and c l^2. The bar is what 3 sigma leaves a pure 2-D Gaussian,
     e^-4.5 = 1.111 % (`TAIL_BAR`), and it holds only for this radial measure. With T3's widths at N 4000 and
     5.12e4 per mm^2 the value is 0.48 % for a pure Gaussian and 52.5 % at c / a = 1.
   - **Label:** above the bar, every kernel-dependent NOT MET is labelled "sheet small against the kernel's tail:
     under-powered, not evidence against the rule" (`TAIL_LABEL`). That covers RULE > RANDOM, RULE > RANDOM-SEQ
     and the distance term (RULE vs FLAT-KERNEL) (`KERNEL_VERDICTS`, `not_met_labels`). A MET stands. When RULE
     is not credited and a failing credit verdict carries the label, `rule_credited_label` carries it too, so the
     credit never reads as a plain False (reviewer A, a planted red).
   - **Stated pre-data (`SCOPE_LINE`, printed only when the record's own tail is above the bar):** with T3's
     widths at 5.12e4 per mm^2, the radial tail at N 4000 stays above 1.111 % for every mixture with c / a above
     about 0.0018 (reviewer B; below that it falls under the bar). It falls below only at N of about 20,000, 64,000 and 89,000 for c / a = 0.01, 0.1 and 1 (T3's
     widths, 5.12e4 per mm^2). So **for such a record, at N <= 4000, T4 can credit RULE but cannot count against it.** A labelled
     NOT MET goes to a costed larger-N row, sized by the same radial measure (`n_for_tail`, printed as
     `tail.n_for_bar`). If that cost is refused, the row says before data that it can only credit RULE.
   - **Edge length (A, joint):** every scored result prints RULE's realised mean edge length (one draw, first arm
     seed) beside the kernel's untruncated mean partner distance (`mean_partner_um`): s sqrt(pi / 2) at weight
     a s^2 and 2 l at weight c l^2. At c / a = 1 with T3's widths that distance is 186.2 um, against a realised
     90.4 um at N 4000 and 5.12e4 per mm^2 (substrate 10598, arm seed 13200; A quoted 91.7 um).
   - **Seeds:** see item 4 (10090 counted, 10598 exposed).
   - **Scope line printed only where it applies (reviewer D):** `tail.scope` is written only when the record's
     own tail is above the bar.
3. **IR1's planted model.** 20 blocks, 20 % between-block edges: the shape 2.7 measured at N = 1000 (2.12).
   2.7 fixes the same N and M but no block count. The block count stays fixed at 20 across N (B). A, B: CONFIRM.
4. **Substrate.** `place_labeled` cortex units in one map cell (g4_part_d.SITE), centre (0, 0); L1 and white
   matter dropped (D22). **A: the rule's side uses the record's L2-L6 density** (the sum of its per-band
   densities, bands 1-5), the density of the units kept. The batch is drawn at that density x total / N, so
   the disc area is exactly N / density and the drawn side (`drawn_side_um`, arithmetic by construction, not a
   measurement; reviewer D) equals the rule's side (a red). r0 used the
   pooled density, which made the realized sheet larger by 1 / sqrt(share). Every claim reads "on one
   substrate draw" (B).
   **Seeds (A, keeper):** 10598 is EXPOSED (fixtures, tests, dev; SEEDS.md line 196) and never a counted
   read. The counted read's substrate seed is **10090** (SEEDS.md line 197, single use). Enforced both ways
   (reviewers D and A, reds for each): 10090 runs only with exactly the confirmatory arm seeds 13210-13217 and
   G7's Louvain seeds, on a non-fixture record; one confirmatory seed, a dev + confirmatory mix or a Louvain
   override on 10090 is refused, and any confirmatory seed on another substrate seed is refused. IR1 and IR2 run
   before the substrate is drawn, so an instrument red spends no seed (a red). 10090 counts as spent from the
   first call that reaches the draw, whatever the run's final state (keeper note on SEEDS.md line 197).
   Arm seeds are G7's (dev 13200-13207, confirmatory 13210-13217), Louvain 13900-13909, IR 13230-13237 /
   13240-13247.
5. **IMPOSED columns.** Fixed columns of exactly k: sort by x into strips of k x ceil(C / s) units
   (C = N / k columns, s = ceil(sqrt(C)) strips), sort each strip by y, cut into groups of k. k = 8 primary,
   k* secondary (`IMPOSED-CONSTRUCTION-AMENDMENT-DRAFT-1221.md` section 7). A: CONFIRM.

## 3b. Reading PR 123's F4 record (reviewer B; this thread owns T4's consumer change)

The F4 record (`score_h01_f4`, PR 123) writes `source: "part_b_lateral"` and `density.per_band_per_mm2`.
Agreed with PR 123's thread (2026-12-21): it also writes `frame: "f4_laminar_lateral"`, and Part E refuses an
F4 record with any other frame (a red). `wiring_prior._check` refuses it, and T2's consumers stay closed to it: since PR 123 r9 its
F4_OPEN "consumers" item keeps them closed (a red: `kernel_shape` and `attach_probabilities` refuse an F4 record). Part E reads it with its own checks (`_lateral_check`):
- a degenerate fit (a width beyond D_MAX / 3), or a record with no `degenerate` flag, is refused;
- a refused F4 density refuses T4;
- a kernel with no Gaussian part (a = 0; PR 123 exports a part under 1 % of the kernel as weight 0, fitted value
  in `rho_fitted`) is refused: the N gate's `sigma_um` is then not identified (reviewer B, 2026-12-22, a red);
- the kernel form comes from `wiring_prior.mixture_shape`, the one home of the formula, which `kernel_shape`
  also calls;
- `depth_scope` is carried, with the line "T4 applies the in-shell kernel to every L2-L6 pair: extrapolated
  in depth beyond the shell";
- every F4 read is labelled a dbar LOWER BOUND (PR 123 r8);
- `f4_open_for_t4` is built from the record's own `why` list (key = text before the colon): the density bears
  on T4; the consumer change is closed for T4 by this reader; `um_per_step` (if an older record lists it) does
  not bear on T4. An item Part E does not know refuses T4 (reviewer B, a red).

There is a cross red: a record with the keys `score_h01_f4` writes is accepted. PR 123 owes the reverse red
once both land. A run on `synthetic_record()` is marked `fixture` (B).

## 4. Findings (fixtures only)

- **F1. The N rule refuses at plausible inputs.** With T3's 3-D sigma (42.8 um) standing in for the
  tangential sigma: N = 2000 at Dec 5's projected 2.7e4 per mm^2 (side 272 um >= 257 um). At the adopted
  assumed density 1.1e5 per mm^2 no N passes (largest side 191 um), and if lambda (104 um) were "the
  sigma", none passes at either density. So T4's wiring half reads REFUSED unless the measured tangential
  sigma is under 64 um (at 2.7e4) or 32 um (at 1.1e5). 2.7 forbids improvising a larger N. Recorded now so
  nobody reads a REFUSED later as a surprise.
  Added 2026-12-21: PR 123's measured density proposal is about 5.0e4 per mm^2 (full-depth strips). There
  the sides are 141 / 200 / 283 um, so N = 4000 if the tangential sigma is at most 47.1 um, else REFUSED;
  T3's 3-D sigma 42.8 um would pass with about 10 % margin. PR 123 now writes `dbar` (only on PASS).
- **F2. IMPOSED always refused under 2.7's construction (FIXED 2026-12-21).** Its common allotment gave a
  column's first arrival an edge with no earlier mate. Reviewers C + D settled the erratum and the count
  limit (`IMPOSED-CONSTRUCTION-AMENDMENT-DRAFT-1221.md` section 7; pointer amendment (m) in G7's file).
  `run()` now reports `imposed_primary` (k = 8, share, label or named refusal cause) and
  `imposed_secondary` (k*, labelled, never decides), each with the IMPOSED-RANDOM control.
- **F3. Fixture run at full size** (synthetic record: T3's widths, 2.7e4 per mm^2, dbar 8.0, beta
  fallback; dev seeds 13200-13207; record `fixture-synthetic-n2000-1221.json`, re-run after the IMPOSED
  fix): N = 2000, M = 8000, IR1 and IR2 hold (NMI 0.959-0.975), RULE credited (t 14.4 vs RANDOM, 6.0 vs
  RANDOM-SEQ), distance term t 4.7, layer term t 0.17. Mean Q: RULE 0.351, RANDOM 0.327, RANDOM-SEQ 0.339.
  IMPOSED primary (k = 8): REFUSED by the count limit (M 8000 > 7000, share 1.14), labelled NOT RUN at the
  engine's column size. Secondary k* = 20 (share 0.42): IMPOSED and IMPOSED-RANDOM have IDENTICAL Q on all 8
  seeds (0.98999): one allotment puts the same number of edges in each column and Louvain's partition is the
  columns, so Q is fixed by the construction. Q cannot tell IMPOSED from
  its random control; the task half (G9) is the comparison that can. Reviewer D's wording, binding: IMPOSED-arm Q
  values are report-only, set by the construction (Louvain recovers the fixed columns whatever the rule does),
  never cited as "imposed is more modular" and never set against RULE's Q (`IMPOSED_Q_NOTE` prints beside each). Wall about 190 s on 4 cloud cores. The JSON names its code commit (`code_commit`, reviewer B) and was re-recorded after the A, B, C and D folds (tail 0.63 % at this pure-Gaussian fixture, under the bar, so no label; RULE mean edge 50.1 um vs kernel mean partner 53.6 um). Made-up
  numbers: this measures cost and plumbing, not H01.
- **F5 (WITHDRAWN with the SD gate, 2026-12-21).** Under the per-axis SD a real exponential share refused at
  N <= 4000 (SD 60, 115 and 168 um at c / a = 0.01, 0.1 and 1). The settled rule gates on `sigma_um`, so T4
  runs; the same fact now reads as the tail line in section 3 item 2. The larger-N row is sized by the radial
  tail (about 20k, 64k and 89k), not by 6 x SD (6.6k, 25k and 52k).
- **F4.** At mean degree 8, RANDOM's Q is already 0.33 (sparse graphs are modular by chance). That is why
  2.7's red is "vs random attachment", never "vs zero". The narrow licence of a PASS (2.7) stands.

## 4b. dbar as a LOWER BOUND (reviewer B, 2026-12-21; PR 123 `f4_dbar_by_z`)

H01's slab is 167.6 um thick in z, so partners outside it are cut off and the measured dbar is biased low. PR
123 writes `dbar["lower_bound"]` (central-third degree above the outer thirds) and `dbar["label"]` with the
breakdown, and takes dbar right after `validate_planted_f4` whatever the H01 verdict. Part E still needs a
PASS record for its kernel, so a non-PASS read leaves T4 REFUSED whatever dbar says. When `lower_bound` is
true, Part E carries PR 123's sentence (`dbar_record_label`) and prints `DBAR_LOWER_LABEL` beside every result.
What a lower-bound dbar does:
- **M and the allotment:** M = round(N x dbar / 2) is a lower bound, so every arm is sparser than H01, and q =
  M // (N - 1) is too. Sparser graphs are more modular by chance (RANDOM's Q rises), so the RULE vs RANDOM
  margin is read at a density H01 does not have. Reported, not corrected: no correction factor is measured.
- **k = 8 primary:** a COUNT-LIMIT refusal (measured dbar already above 7) holds at the true dbar. A
  kernel-underflow refusal is not about dbar, and the lower bound says nothing about it. If the primary
  is scored, the share is a lower bound and the true dbar may exceed 7, which would refuse k = 8. The
  "near-complete columns" label (share > 0.5) stays true at the true dbar. The refusal cause is the sampler's
  own message, carried from `t4_wiring_half`'s new `why` map (reviewer A), never re-derived.
- **Which records:** an H01-read record (one that names its artifact sha) is ALWAYS labelled a lower bound,
  whatever its `lower_bound` flag says (reviewer A: the slab can only bias dbar down). Only a synthetic
  fixture can lack the label.
- **k* secondary:** k* is sized on a lower bound, so k* - 1 >= 2 x true dbar may not hold ("the 2 x dbar
  cap may not hold").

## 5. Reds (tests/test_g4_part_e.py)

Each gate refuses a constructed bad record: a T3 or F3 record, a planted record, REFUSED / NOT READ / absent
reading, a pooled record, a missing or non-positive density, dbar or sigma. Also: main's Part B record
refuses; the N rule picks the smallest N on `sigma_um` and refuses beyond 4000 and at 1.1e5 per mm^2; the SD
is reported and gates nothing; the tail line, its N-for-bar sizing (20k / 64k / 89k) and the labels on
kernel-dependent NOT MET verdicts; the substrate holds
only L2-L6 units in one map cell and is deterministic; columns are exactly 8 and spatial; a fixture run is
marked `fixture` and never a reading.

## 6. What it waits on

A Part B READ record (PR 123 writes `dbar` on PASS), A + B on section 3 (choice 2 settled 2026-12-21),
and G7 / G9 on F2 before the task half. No deciding number is produced by this build.
