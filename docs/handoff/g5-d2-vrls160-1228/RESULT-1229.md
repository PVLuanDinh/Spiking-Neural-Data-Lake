# Result: G5's return-path test (D2) repeated with vrls160 (2026-12-29)

**NOT READ. The shuffled-label control failed: 0.656, and it had to stay below 0.625.** So the test shows nothing for or against vrls160, ticks4
stays, and seeds 9520-9527 are spent. All 8 brains were MET, but by the signed rule that doesn't count without the control.
A and B confirmed the reading and signed this text with the sentences that are now in it (07:52Z and 07:53Z).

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
  Both twins of a brain hear the same label draws, so the 16 cells are 8 independent twins.
- Parts were released in 8 of 8 brains, every part in one attempt; 0 of 16 parts are under 0.05 in the signed form; no null leaks or shows a signature.
- Without 9520 and 9521 (used on November 6 by a separate speech network): 6 of 6 MET. Information only.
- None of these eight is a hard brain for vrls160 (each needs at most about 25 lessons for the lead by calculation). About one used brain in six needed more than 1,000.

## Why the control failed (exploratory, after the read, no brain was run)
A shuffled twin hears a random label in each lesson. Over 2,048 lessons a text, one label still wins by a little, and the reader learns that small
majority however many lessons there are. In this block the random labels happened to agree with ii.xor's true ones more often than not: 50.5% of
the lessons. Right minus wrong is +678 of 65,536 for ii.xor, 2.6 times the usual spread; for ii.twin it is 0.3 times. Taking only the majority label for each text, without any brain, gives 0.719 and 0.594 for the two parts, 0.656 together, the same pooled score as the real twins.
It matches 11 of the 16 cells one by one; the other five
(both of 9521 and 9525, ii.xor of 9524) differ by one or two texts, each time with small majorities among the four texts, which the reader also weighs
against each other. That fits twins that answered what they heard. It is no proof that no true label reached them.

How often this happens by luck, from the label draws alone, 1,000 blocks of 8 with other seed numbers: 0.625 or more in 3.4%, 0.656 or more in 1.0%;
the mean is 0.50. A first, smaller look (350 blocks) gave 5.4% and 3.1%. The plan had expected about 5%.
Reviewer A worked it out exactly for the majority rule: the two parts want opposite answers for two of the four texts, so a block is 16 fair coins, and
0.625 or more comes up in 3.8% of blocks, 0.656 or more in 1.1%.

This explains the failure. It doesn't turn NOT READ into MET.

## Exact replay: no true label reached the twins (A's and B's terms, 2026-12-29 07:55Z to 08:01Z)
For each of the eight spent seeds the percepts were recorded with the label turn left out, in a brain that heard one constant label only. A new reader
of the same class was then taught offline with those percepts and the shuffled labels alone, 8,192 lessons a part. **It gives all 16 twin scores exactly.**
The replay can fail: with 1 lesson in 20 given its true label, 12 of 16 scores differ (the pooled score goes to 0.98). So the control also catches a leak of
that size, and the high score came from the draw of the labels alone. This explains the block. It never turns it into MET. (block/replay.py.txt, block/replay.jsonl)

## Next step: joint ruling of A (07:53Z) and B (07:52Z)
**The same test once more, unchanged, on fresh seeds; only the seed lists change,** and E or F confirms that. Terms:
1. The six held seeds first, then eight from the keeper, the lowest free numbers by the board. **Block: 9537, 9538, 9540, 9541, 9542, 9543, 9116, 9117. Reserve: 9118, 9120, 9121, 9122, 9123**
   (SEEDS.md 50a56fe1bd8e, line 294). 9000-9105 are exposed; 9106-9115 never ran, but line 49 withdraws them and the code refuses them by name.
   Disclosed by the keeper: no run used 9116-9123 (every board line, 523 branch tips, the text files under `lanes`). The unrun D5-PRE draft planned 9110-9139.
   (9119 is claimed too but never runs: it fails the committed label screen `cq_tshuf_screen`, because shifting the answers would not change Q's labels there. So the
   reserve has five seeds and not six. The screen looks at Q's labels only and says nothing about the twins.) G9 once proposed 9120-9136, one unit test uses 9123 as a planted value, and neighbouring seeds share some random numbers in curiosity, sleep and replay, which
   this test doesn't call. A run that computed "9100 + index" and wrote nothing down would be missed.
2. One repeat, one read, judged alone by the unchanged rule. Both runs stand in the same sentence, and the pooled twins of both together are printed.
3. If the control fails again, the test in this form ends: no third run, and a new form with several twins comes to A and B. Said beforehand: luck alone fails the
   control in 3 to 5 of 100 runs. A small leak, which lifts the twins' average to 0.66, would still pass the bar in about one run of four (reviewer A).
4. After the read the replay is done for the new twins too and printed. It changes no verdict, but a cell that differs comes to A and B before ticks4 is touched.
5. ticks4 stays until then. Cost: about 9 core-hours.

The twins' score can be foreseen from a seed number without a brain, as above. **So nobody may compute it for a seed that hasn't run, and no seed may be
picked or dropped for it.** It was computed here only for spent seeds and for numbers from 900,000,000 up, which no block uses.

## Correction to the plan
Point 1 under "What changes" says "any of its seven seeds"; the practice had eight, and all eight pass that rule.

## Sample size (P1)
As in PLAN-1228.md: n = 8 READ seeds, all 8 must be MET, one read. The 8 seeds ran; the block is NOT READ because of the control, so no claim is made and no further seed is added to it.
