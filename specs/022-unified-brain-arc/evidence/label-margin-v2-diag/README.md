# label_margin_v2 row, step (1): diagnosis (report-only, dev, no seed claimed)

**State.** Dev seed 0's staged state from PR 58 02f46ea5: `preclaim-seed0/0-GROWTH.rows.jsonl`, cut after the
`draw:2` row and replayed until "oak fox" was admitted. Problem i.S1C0 has 9 labels and 256 synapses. The
taught stream has 4 items (oak fox, elm owl, oak owl, elm fox); the held read has 8 items.

**What ran.** Script `l2_diag.py.txt`, run from a PR 58 worktree. It reads the exact certificate at recert:2:
SEPARABLE_IN_CONE, margin 0.37719, with D1 = 0.2112. The separator is clipped to the band at 4.0; 12 of its
synapses sit on the band. Then, from epoch 51 to epoch 400, under the same band and cap, it runs two rules:
(a) label_margin_v1 as built, and (b) the centred thin step from PR 58 (`centred_label_1a`). Raw rows are in
`v1.json.gz` and `centred.json.gz`.

| per epoch | v1 | centred |
|---|---|---|
| held read all 8 right, any epoch | never (4-7/8) | never (4-7/8) |
| **stuck** (band weight with sign opposite the separator's) | **0 at every epoch** | **0 at every epoch** |
| weights on the band (of 2,304) | 0 -> max 30 (first at ~175) | 0 -> max 20 |
| distance to the band-clipped separator (Frobenius) | 25.6 -> 31.9 (moves AWAY) | 25.6 -> 19.8-20.3 (closes, then flat from ~300) |
| cosine to the separator | 0.44 -> 0.38 | 0.44 -> 0.81 |
| error-gated steps, total | 1,500 (3-6 per epoch) | 1,397 |
| items stepped | all 4 taught items, every epoch: oak fox 584, elm owl 360, oak owl 330, elm fox 226 | same 4: 560 / 282 / 351 / 204 |

**Reading (dev, report-only).**
1. The failure is not stuck coordinates. No weight on the band ever opposes the separator's sign, so the band is
   not trapping the rule on the wrong side.
2. v1's one-sided +1 thin step drifts away from the separator. The weights grow along shared directions:
   cosine falls and distance rises, while the same 4 items step every epoch.
3. The centred step moves toward the separator, reaching cosine 0.81, but stalls at about distance 20 from
   epoch ~300. A fixed step keeps overshooting on the 4 items that all keep firing the gate. That fits a constant
   step size, not a direction error.
4. "oak fox", the item the admitted unit fires on, takes the most steps under both rules.

This is consistent with A+B's candidate: a two-sided step, potentiating the target and depressing the strongest
wrong label, with a decaying step size projected onto the band. It is not evidence for it.

## G1 on the three r1 variants (dev, report-only, design sec 9 minimality order)

Same staged state, epochs 51-400, band 4.0, registered cap. Teaches reach 3,200 at epoch 400, below the cap.
Script `l2_v2dev.py.txt`; rows in `g1-variant-{a,b,c}.json.gz`. t0 = 256 where the variant decays.

| variant | G1 verdict | held read right (epochs at 4/5/6/7 of 8) | right at 400 | gated steps t | cosine to separator | distance | stuck | max \|w\| at 400 |
|---|---|---|---|---|---|---|---|---|
| (a) decay only | NOT SOLVED | 99 / 127 / 92 / 32 | 4 | 2,084 | 0.44 -> 0.39 | 25.6 -> 31.4 | 0 | 4.0 (25 on band) |
| (b) runner-up only | NOT SOLVED | 3 / 27 / 228 / 92 | 6 | 1,206 | 0.44 -> 0.38 | 25.6 -> 26.9 | 0 | 2.34 (never on band) |
| (c) both | NOT SOLVED | 2 / 0 / 317 / 31 | 6 | 1,337 | 0.44 -> 0.40 | 25.6 -> 26.4 | 0 | 2.34 (never on band) |

**No variant passes G1, so by the pre-stated rule none goes to G2 or G3, and the row stops here.** The t0
sensitivity was owed only for a picked variant, so it was not run.

What the rows show (dev, report-only):
- The two-sided step (b, c) settles: the held read stays at 6/8 for most epochs and the weights never reach the
  band.
- None of the three moves toward the band-clipped separator. Cosine falls for all three; only the centred step
  in the diagnosis raised it (to 0.81).
- So the trouble is not the step size alone. With the error gate on the teach stream, the rules settle at a
  point that does not separate all 8 held items. The separator from the certificate is fitted on the held read's
  own keys (epoch 0's episodes). The rules are taught on each epoch's stream.

Not run yet: B's report-only fresh reader with both units present from epoch 0 to 400. It is cheap, and it waits
on A+B saying it is still wanted.
