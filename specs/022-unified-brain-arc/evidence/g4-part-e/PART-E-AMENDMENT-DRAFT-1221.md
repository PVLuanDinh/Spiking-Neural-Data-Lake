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

## 3. Choices 2.7 leaves open (for A + B)

1. **"Sheet side".** Read as the side of the square of equal area, sqrt(N / density). `place_labeled` draws
   a disc whose diameter is 1.128 times that, so the square side is the stricter reading.
2. **"The tangential sigma" of a mixture kernel.** Read as the record's `sigma_um` (the Gaussian
   component), the literal field. The exponential's `lambda_um` is not used. This choice decides the
   outcome, see section 4.
3. **IR1's planted model.** 20 blocks, 20 % between-block edges: the shape 2.7 measured at N = 1000 (2.12).
   2.7 fixes the same N and M but no block count.
4. **Substrate.** `place_labeled` cortex units in one map cell, centre (0, 0), at the record's pooled
   density. Units in L1 and white matter are dropped (D22: dbar's population is L2-L6). The kept units sit at
   the L2-L6 share of the pooled density. Substrate seed 10598, from G4's generator block 10500-10599
   (board claim 10400-10599; needs a keeper line). Arm seeds are G7's (dev 13200-13207, confirmatory
   13210-13217), Louvain 13900-13909, IR 13230-13237 / 13240-13247.
5. **IMPOSED columns.** Fixed columns of exactly 8: sort by x into strips of 8 x ceil(C / s) units
   (C = N / 8 columns, s = ceil(sqrt(C)) strips), sort each strip by y, cut into groups of 8. N is always a
   multiple of 8.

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
  never cited as "imposed is more modular" and never set against RULE's Q (`IMPOSED_Q_NOTE` prints beside each). Wall 226 s on 4 cloud cores. The JSON was recorded at aebf63c9a, before the label wording folds. Made-up
  numbers: this measures cost and plumbing, not H01.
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
- **k = 8 primary:** if the measured dbar is already above 7, the count-limit refusal holds at the true dbar
  ("refusal holds at the true dbar"). If it is 7 or below, the share is a lower bound and the true dbar may
  exceed 7, which would refuse k = 8 ("the true dbar may exceed 7 and refuse k = 8"). The "near-complete
  columns" label (share > 0.5) stays true at the true dbar.
- **k* secondary:** k* is sized on a lower bound, so k* - 1 >= 2 x true dbar may not hold ("the 2 x dbar
  cap may not hold").

## 5. Reds (tests/test_g4_part_e.py)

Each gate refuses a constructed bad record: a T3 or F3 record, a planted record, REFUSED / NOT READ / absent
reading, a pooled record, a missing or non-positive density, dbar or sigma. Also: main's Part B record
refuses; the N rule picks the smallest N and refuses beyond 4000 and at 1.1e5 per mm^2; the substrate holds
only L2-L6 units in one map cell and is deterministic; columns are exactly 8 and spatial; a fixture run is
marked `fixture` and never a reading.

## 6. What it waits on

A Part B READ record (PR 123 writes `dbar` on PASS), A + B on section 3, a keeper line for substrate seed 10598,
and G7 / G9 on F2 before the task half. No deciding number is produced by this build.
