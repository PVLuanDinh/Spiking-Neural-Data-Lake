# Why really taught ii.xor and ii.twin stop at 2/4 (A+B 2026-12-07 04:58Z step 2): report-only, dev

Scripts tests/alpha_parts_whylook.py (rows.json) and tests/alpha_parts_eligibility_probe.py. Build 52dbc85e,
brain seed 0, throwaway non-port Brains, the fixture's constructed parts (2 units, w_in 0.1 x 52, theta
0.5, window 12; _bind default feed 0.0), 200 epochs, held reads every epoch. No seeds.

| part | arm | feed | first all-right epoch | answers at 200 |
|---|---|---|---|---|
| ii.xor | RSTDP_BRAIN (fixture arm, reward on the answer) | 0.0 / 0.5 | never | GOAL x4 |
| ii.xor | RSTDP_D (label-taught) | 0.0 / 0.5 | never | GOAL x4 |
| ii.twin | RSTDP_BRAIN | 0.0 / 0.5 | never | GREET x4 |
| ii.twin | RSTDP_D | 0.0 / 0.5 | 116 | right x4 |

Findings:
1. The 2/4 is a constant answer: each part answers ONE label on all four items (xor GOAL, twin GREET), so
   it is right on the two items carrying that label.
2. Fixture arm (RSTDP_BRAIN): learning stops. The label neurons' |w| sums are identical at epochs 50 and 200
   on both parts (the reward-on-answer factor goes quiet once the answer's outcome is predicted), and the
   other label is never answered, so never deposited on: the exploration failure already found on Q's
   reader (feed-path probe, 50110). Not a capacity limit.
3. Label-taught arm: ii.twin is reachable (solved at epoch 116). ii.xor is not: on the posed code the four
   items fall into two near-identical pairs. The GOAL neuron's eligibility rows differ by at most 1.5e-5
   inside pairs (item 1 ~ item 4, item 2 ~ item 3) and by 0.119 across pairs. ii.xor gives opposite labels
   inside each pair, ii.twin the same label. So the reader's rank code (recency: it mostly sees the first
   word pair's order) carries almost no xor information; xor needs a selective grown unit.
4. Feed 0.0 vs 0.5 changes nothing: the constructed units are not selective (same w_in on every line), so
   they add the same drive to every item.
5. Untraced: under RSTDP_D on ii.xor the label neurons' |w| sums do not change between epochs 1 and 200 (to
   2 decimals). Mechanism not traced here; owed if the label arm is used for xor.

So "likely the unit-source block" holds for ii.xor (needs a selective unit; the constructed units are not
one); ii.twin fails only under the fixture's reward-on-answer arm. Consequence for (a) with real parts:
ii.twin can be a real taught part under a label arm now; ii.xor needs a selective unit first (unit-source
row, or the cone branch K licensing growth once built), and its fixture arm needs the exploration fix.
