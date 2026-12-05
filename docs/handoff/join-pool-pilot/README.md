# Rung 5a pilot (seeds 48310-48313, SEEDS.md line 72; run commit cc25185c; 2026-12-05 ~17:00Z)

60 cells (4 seeds x 3 streams x (4 arms + planted-harm JOIN)), file pilot-cc25185c.jsonl. Wall time 189-233 s per seed,
4 in parallel. No WAKE_SHORT. The pilot decides nothing.

| stream | H: JOIN-born - BASE, mean (sd) | planted harm - BASE, mean | C1: JOIN - ISOLATED, mean (sd) | MC scale (BASE) |
|---|---|---|---|---|
| rank1 | +0.003 (0.100) | -0.030 | +0.031 (0.088) | 0.20-0.38 |
| multi | -0.025 (0.012) | -0.025 | -0.047 (0.030) | 0.37-0.41 |
| wake (4,800) | +0.129 (1.190) | +0.320 | +0.126 (1.097) | 13.5-19.1 |

Rates: JOIN within 3% of BASE on every stream and seed; silent fraction moved by at most 1.1 points.

**Sizing line** (`pool_sizing`, one-sided 0.025 per stream, joint power 0.8, margin 0.10, cap 106): rank1 **13**, multi
**2**, wake **REPORT_ONLY**. Not yet sent for a block. See findings.

## Findings for C and D (before any confirmatory block)

1. **Red (e) FAILS: the planted harm does not fail the gate.** With the pilot labels (sized=False), planted-harm vs BASE
   reads INCONCLUSIVE on rank1 and wake and NO-HARM on multi. Under plan section 6 the plan goes back to C and D. The
   planted form is weak: zeroing the retargeted entries removes only about 2/(N+1) of sign-matched entries per join,
   roughly 6% of entries over 32 joins, and the x4 on the joined units' own rows reaches no born unit's input. A
   harm that touches born units harder is needed: e.g. zero the retargeted entries AND invert or scale the born
   rows' remaining weights, or retarget at a higher coin. That form is for the reviewers.
2. **The D3-form HARM bound makes the margin irrelevant to HARM.** On multi, a loss of 0.025 (sd 0.012) already reads
   HARM at n = 4 (upper bound below 0), although it lies well inside the 0.10 margin. The real JOIN arm reads HARM on
   multi, and the planted harm NO-HARM, on the same seeds. The pilot decides nothing, but this is how the
   confirmatory read would behave: any detectable loss is HARM. C and D signed the D3 form; whether that is intended
   for a 0.10 non-inferiority margin is their call.
3. **Wake's MC is on another scale.** Wake MC sums r^2 over 4 channels x 5 delays (about 13-19), so a margin of 0.10
   is under 1% of it. With sd 1.19 the stream is REPORT_ONLY under the cap. A per-stream margin, as a fraction of
   BASE's MC, would make the three streams comparable. That is a value for the reviewers.
4. **multi's n = 2 is a floor artefact.** Its pilot sd (0.012) is tiny against the margin, so the iteration stops at
   n = 2. A floor (at least the pilot's 4, or a fixed minimum such as 8) needs stating.
5. **BORN_LARGE is a fresh realization** and swings widely against BASE (e.g. multi 0.30-0.49 vs 0.37-0.41). C3 will
   be noisy, as disclosed.

## Withdrawn sizing (D3 author check, 17:02Z)

This pilot drove every arm at gain 1.0 only; E1's margin is defined on MC averaged over gains
0.1-10. The sizing line above is WITHDRAWN and not to be read until C+D rule (see the plan's
"D3 author check" section). No host line was recorded.
