# Result of the 2,560-unit re-test, 2026-12-28 (signed by A and B, confirmed by C and D)

Plan: `RETEST-2560-PREDATA-1228.md` d2, signed by A and B and confirmed by C and D at PR 34 7f942de30. Run at that commit in
one cloud container, 03:09Z to 04:05Z, 4 processes. Seeds 52860-52891 (D3) and 52892-52899 (D2), now SPENT. Every
seed started once and finished; none was repeated. The reader ran once. Rows, start log and both outputs:
`retest2560_rows/`.

## Labels, from the frozen reader

| Method | Label | Main number |
|---|---|---|
| per-tick threshold rule | **NULL REPEATED** | minus twin: rank1 -0.052 [-0.063, -0.041], multi -0.037 [-0.054, -0.019] |
| ext-only twin | **INCONCLUSIVE** | minus its own fixed threshold at the brain's spread W: +0.086 [+0.011, +0.161], line +0.10 |
| criticality mask | **NULL REPEATED** | all 8 seeds below the band; largest upper bound 0.786, band from 0.95 |

- **Per-tick rule.** It still beats constant 1.0 (rank1 +1.300, multi +0.970), so the measure works, but the simpler twin does
  the same job slightly better on both streams, though not at every gain (D: rank1 at 0.1 is +0.001, multi at 1 and 10 is
  +0.017 and +0.033; none near 0.10). Detectable effects 0.016 and 0.025, line 0.10. Both upper bounds are below
  zero. As predicted.
- **Mask.** As predicted by C and D.
- **Twin.** D's prediction (the advantage vanishes at W) is **not confirmed**. The seeds spread more than planned: the half
  width is 0.075, against 0.031 at 256 units, so the read could not settle a mean near 0.09. The control passed (+0.398 at
  spread 0.30). The other spreads do not form a trend: 0.000 at 0, +0.044 at 0.05, -0.106 [-0.159, -0.052] at 0.15.
- **Twin against constant 1.0** (reported, no line registered): worse at every spread, by 1.257 [1.157, 1.357] at W. At 256
  units it was worse by 0.289; both the pool (256 to 2,560) and the run length (600 to 6,000 ticks) changed in between,
  and the whole score grew: the twin keeps about half of constant 1.0's memory at both sizes (0.318 of 0.607; 1.139 of 2.395) (C).
  This part first evens out each tick's strength. In the C4 part of the same run, where the input's strength carries the
  answer, the twin beats constant 1.0 on both streams at all five gains, by +0.30 to +2.94 (A).

## B's two lines

(a) The readout's ridge stayed at 1e-2 while the rows grew tenfold, so it is relatively weaker. It is the same for every arm.
(b) Mean memory as a share of the most it can reach (`shares.out`): the highest is 0.64 (rank1, gain 0.1, per-tick and twin
alike). No arm is near the 85-95% zone, so no difference was squeezed by the ceiling.

## What follows (section 4 of the plan)

1. **Per-tick rule:** deleted in its own commit after the signatures. Only its classes, constant and tests go. The module,
   the hook and the dormancy row stay for the twin. Last commit that holds it: named in that commit.
2. **Mask:** the record closes. There is no code.
3. **Twin:** returns to the reviewers, no deletion. Lines proposed for the records once signed:

       RETEST-RECORD: d3-per-tick-threshold | axis=units | units=2560 | result=null | of=specs/022-unified-brain-arc/evidence/d3-per-tick-null-record.md
       RETEST-RECORD: d2-criticality-mask | axis=units | units=2560 | result=null | of=specs/022-unified-brain-arc/evidence/d2-criticality-mask-null-record.md

   None for the twin: an inconclusive read is not a re-test result.

## The twin: what could settle it (for A and B)

- **T1, recommended: one fresh, registered harm read.** Twin minus constant 1.0 at spread W, 2,560 units, line -0.10: harm if
  the 95% upper bound is below -0.10. This is C's losing position from 2026-12-05. P8 item 4 lets a harm past its registered
  line delete without another re-test. It asks the question that matters for use: is the twin worse than what the brain has
  now? This run cannot serve as that read, because no harm line was registered for it. With this spread between seeds (sd
  about 0.28), 16 fresh seeds are far more than enough; about 10 core-minutes.
- **T2: more seeds on the same question** (twin against its own fixed threshold at W). With sd 0.21, showing an upper bound
  below 0.10 needs a true effect well under it; if the true effect is near +0.09, no reasonable number of seeds settles it.
- **T3: keep the twin dormant** with a new dated reason and expiry. It keeps the hook in the live class for a rule nobody
  plans to use.

## Not shown

Nothing here is about another weight scale, posed problems or real input. "Memory" is the capacity score on synthetic streams.
