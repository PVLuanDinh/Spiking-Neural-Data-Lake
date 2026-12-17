# G3 unit-source part 2, STEP 0' step 1: the judged-fixture pick (2026-12-07, dev, report-only, builder's reading)

**Label: "Step 0' pick, dev brain seed 0, throwaway homes, no seeds; builder's reading".** This is a STOP point.
No src code was written. Tool: `tests/unit_source_step0.py --pick` at 052ce399. Rows: `pick.jsonl` (8 candidates
plus the pick line). Rule (design sec 6 / 11.2 / 12): the first candidate in list order with c1-c4 all true.
Check 3 runs under RSTDP_D (label_margin_v1 is not in src at d61aea55). Each candidate is bound alone with the
silent seed unit for c1/c3, and c2/c4 are read against the solved set (ii.xor, ii.twin, c1d).

## Result: **PICK = None.** No candidate passes c1.

| candidate | c1 in-code certificate (RSTDP_D, seed unit) | c2 no shared text/code | c3 bare fails at 200 (held right / items; first all-right epoch) | c4 P0-1 EXISTS (min margin) |
|---|---|---|---|---|
| i.S1C0 | UNRESOLVED (margin below the band threshold; bounded exact check found no certificate) | True | True (6/8; 154) | True (0.847) |
| i.S1C1 | UNRESOLVED (margin below the band threshold; bounded exact check found no certificate) | True | True (6/8; None) | True (0.847) |
| aii | UNRESOLVED (band LP status 2; bounded exact check found no certificate) | True | True (2/4; None) | True (0.136) |
| U | UNRESOLVED (margin below the band threshold; bounded exact check found no certificate) | True | True (6/8; 198) | True (0.847) |
| U_S | UNRESOLVED (margin below the band threshold; bounded exact check found no certificate) | True | True (5/8; None) | True (0.847) |
| ac1d | UNRESOLVED (margin below the band threshold; bounded exact check found no certificate) | True | True (16/32; None) | True (0.704) |
| i.S0C1 | UNRESOLVED (margin below the band threshold; bounded exact check found no certificate) | True | True (7/8; 168) | True (0.847) |
| i.S0C0 | SEPARABLE_IN_CONE (None) | True | True (6/8; None) | True (0.847) |

## Reading

1. **The in-code certificate licenses growth on no registered problem.** 7 of 8 read UNRESOLVED, mostly "margin
   below the band threshold; bounded exact check found no certificate". i.S0C0 reads SEPARABLE_IN_CONE. Under
   part 1's gate (5.1 / 13.2), no candidate would get a single licensed draw.
2. **Checks 2-4 pass everywhere.** No text clashes with the solved set. The bare reader under RSTDP_D fails all 8
   at epoch 200. A selective input row EXISTS on every item of every candidate (margin 0.136 to 0.847 theta).
3. **Instability beside (not judged):** i.S1C0, U and i.S0C1 were all right once (epochs 154, 198, 168) and lost it
   by epoch 200. i.S0C0 is separable in the cone but never all right in 200 epochs: a learning miss, not capacity
   (the same reading as Step 0).
4. So the gate (c) now comes **before** (a)+(b) can be exercised. The listed problems fail on the bare reader,
   but the in-code certificate cannot say why (CAPACITY vs learning), so the loop never licenses a draw.

## What the reading asks of A+B (no step taken)

- (c) the **in-code exact certificate route** (bring the exact-LP dev tool, or its bounded band check, into src
  under review), so that UNRESOLVED-by-float-tolerance can become CAPACITY_IN_BAND / SEPARABLE where it is
  exact. Then re-run this pick unchanged (same list, same rule, recorded).
- Or a dated ruling that the exact dev tool's verdict may license a dev-fixture draw (dev only, never live).
- Builder's recommendation: (c) as its own small row (design + reds + its own Step 0 on these 8 candidates). The
  pick is re-run unchanged after it lands. No candidate list change.
