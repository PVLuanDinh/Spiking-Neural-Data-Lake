# Result: G5's return-path test (D2) repeated with vrls160 (2026-12-29)

**NOT READ. The shuffled-label control failed: 0.656, and it had to stay below 0.625.** So the test shows nothing for or against vrls160, ticks4
stays, and seeds 9520-9527 are spent. All 8 brains were MET, but by the signed rule that doesn't count without the control.
Not signed yet; A and B have the cells.

Frozen commit b0f204a8f8cf7a2b1dabe254767534374b6b45a6, plan sha d411f8f4976a, signed by A and B, confirmed by E and F. One run, 05:29Z to 07:44Z, no stop,
no error, no reserve seed. One read at 07:45Z by `read.py.txt` (block/READ.json). Rows: `g5/d2-vrls160-1228/block-1229.tgz` in the project folder,
sha256 417dcdb016d5afbc.

## Cells
Lead = among taught labels / signed form, part ii.xor (ii.twin: 1.000 on every seed). "Heard" = right minus wrong labels for each of the four texts, of 2,048.

| Seed | Lead | cq.and: INTACT / NEUTER / RESET / TSHUF | cq.null INTACT | Twin ii.xor | Twin ii.twin | Heard, ii.xor | Heard, ii.twin |
|---|---|---|---|---|---|---|---|
| 9520 | 0.989 / 0.495 | 1.0 / 0.5 / 0.5 / 0.5 MET | 0.5 | 1.0 | 0.5 | +66, +18, +24, +18 | -66, +18, -24, +18 |
| 9521 | 0.972 / 0.486 | 1.0 / 0.5 / 0.5 / 0.5 MET | 0.5 | 1.0 | 0.5 | +46, +16, -2, +8 | +46, -16, +2, +8 |
| 9522 | 0.945 / 0.473 | 1.0 / 0.5 / 0.5 / 0.0 MET | 0.5 | 0.75 | 0.75 | +26, -28, +112, +30 | -26, +28, +112, +30 |
| 9523 | 0.974 / 0.487 | 1.0 / 0.5 / 0.5 / 0.5 MET | 0.5 | 0.75 | 0.25 | +60, -84, +80, +38 | +60, -84, -80, -38 |
| 9524 | 0.983 / 0.492 | 1.0 / 0.5 / 0.5 / 0.0 MET | 0.5 | 1.0 | 0.5 | -26, +58, +86, -2 | +26, +58, -86, -2 |
| 9525 | 0.972 / 0.486 | 1.0 / 0.5 / 0.5 / 0.0 MET | 0.5 | 0.5 | 0.5 | +34, +4, -26, +46 | -34, +4, +26, +46 |
| 9526 | 0.988 / 0.494 | 1.0 / 0.5 / 0.5 / 0.0 MET | 0.5 | 1.0 | 0.5 | +24, +10, +44, +12 | -24, -10, +44, +12 |
| 9527 | 0.974 / 0.487 | 1.0 / 0.5 / 0.5 / 0.5 MET | 0.5 | 0.25 | 0.75 | +20, -12, -6, -16 | +20, -12, +6, +16 |

- Pooled twins 0.65625 over 16 cells: ii.xor 0.781, ii.twin 0.531. The null halves hold the same twins, so they give the same number.
- Parts were released in 8 of 8 brains, every part in one attempt; 0 of 16 parts are under 0.05 in the signed form; no null leaks or shows a signature.
- Without 9520 and 9521 (used on November 6 by a separate speech network): 6 of 6 MET. Information only.
- None of these eight is a hard brain for vrls160 (each needs at most about 25 lessons for the lead by calculation). About one used brain in six needed more than 1,000.

## Why the control failed (exploratory, after the read, no brain was run)
A shuffled twin hears a random label in each lesson. Over 2,048 lessons a text, one label still wins by a little, and the reader learns that small
majority however many lessons there are. In this block the random labels happened to agree with ii.xor's true ones more often than not: 50.5% of
the lessons. Taking only the majority label for each text, without any brain, gives 0.719 and 0.594 for the two parts, 0.656 together, the same pooled score as the real twins.
It matches 11 of the 16 cells one by one; the other five
(both of 9521 and 9525, ii.xor of 9524) differ by one or two texts, each time with small majorities among the four texts, which the reader also weighs
against each other. That fits twins that answered what they heard. It is no proof that no true label reached them.

How often this happens by luck, from the label draws alone, 1,000 blocks of 8 with other seed numbers: 0.625 or more in 3.4%, 0.656 or more in 1.0%;
the mean is 0.50. A first, smaller look (350 blocks) gave 5.4% and 3.1%. The plan had expected about 5%.

This explains the failure. It doesn't turn NOT READ into MET.

## Proposal to A and B (nothing runs before their joint ruling)
1. **Recommended: the same test once more, unchanged, on fresh seeds.** 8 seeds and a reserve of 6; six held seeds never ran (9537, 9538, 9540-9543), so the keeper
   finds 8 more. Only the seed lists change. About 2.3 hours. Both runs are reported together. If the control fails again, luck is a poor
   explanation (1 in 30 for one run, about 1 in 850 for two) and the test stops. A true leak would push the twins towards 1.0 and fail both runs.
2. **Several twins for each part** (four different label draws, their mean against the same bar). A failure by luck becomes very rare, but it needs new code, its
   review, and about 5 hours a run.

The twins' score can be foreseen from a seed number without a brain, as above. **So nobody may compute it for a seed that hasn't run, and no seed may be
picked or dropped for it.** It was computed here only for spent seeds and for numbers from 900,000,000 up, which no block uses.

## Correction to the plan
Point 1 under "What changes" says "any of its seven seeds"; the practice had eight, and all eight pass that rule.

## Sample size (P1)
As in PLAN-1228.md: n = 8 READ seeds, all 8 must be MET, one read. The 8 seeds ran; the block is NOT READ because of the control, so no claim is made and no further seed is added to it.
