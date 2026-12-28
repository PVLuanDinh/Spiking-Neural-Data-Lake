# Result of the ext-only twin's harm read, 2026-12-28 (with A, B, C and D; nothing deleted yet)

Plan: `TWIN-HARM-PREDATA-1228.md` r1, signed by A and B, code confirmed by C, run at PR 34 adc26bdc9 in one cloud container,
04:26Z to 04:28Z, 4 processes. Seeds 54500-54515, now SPENT. Every seed started once and finished; none was repeated. The
reader ran once; a separate recount gave the same numbers. Rows, start log and output: `twin_harm_rows/`.

**VERDICT: HARM.** The twin is harmful at the brain's measured spread, gain 1, with its calibrated constant 99416.

| Cells | Twin minus constant 1.0 | Line |
|---|---|---|
| multi, strength evened out, spread W 0.0423, gain 1 | **-1.094 [-1.223, -0.964]**, sd 0.243, all 16 seeds between -1.54 and -0.63 | upper bound below -0.10 |
| control: rank1, gain 1 | +1.058 [+1.019, +1.098] | lower bound above 0 |

Mean memory at W: twin 1.288, constant 1.0 2.382.

**Closing sentence (B).** The twin is worse than constant 1.0 where every tick's strength is nearly even, and better where the
input's strength carries the answer (C4 of the re-test: both streams, all five gains, +0.30 to +2.94).

**Why it loses (C).** The loss belongs to the threshold's level, not to the adapting: in the re-test a fixed threshold at the
twin's mean (5.09) lost as much (1.053 against 2.395).

**It reopens** on real recorded input whose strength carries information, or with another constant. Another constant needs its
own text, which says why that constant and names the plain fixed threshold at the same level as the rival (B).

**What follows, once A and B have signed this:** both rules go in one commit, by the full list in section 4 of
`RETEST-2560-PREDATA-1228.md`: the per-tick rule on its repeated null, the twin on this harm (P8 amendment item 4). The restore
refusal in `engine/brain.py` stays. C and D read that commit.
