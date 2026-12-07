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
