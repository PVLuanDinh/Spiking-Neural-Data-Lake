# G10 rung C, DELTA held-out check: RESULT (2026-12-06, run once ~20:08Z)

Criteria: composition criterion dated amendment 1, D1-D4 (PR 28 ad0560ca, 8e803db9; A+B confirmed 20:02-20:05Z).
Build: PR 44 92b03e8b (`instruments/composition_family.py`, reds first). Command, run once:
`python -m snn_data_lake.instruments.composition_family heldout <this folder>/held-out.json`.
Rows: `g10-composition-delta/held-out.json` (sha256 prefix 4f5b82611c4c0372). Construction only: the proof
incumbent (seed 11), no learner taught, no seed spent. Platform: Linux 6.18.44, Python 3.14.6, numpy 2.5.5,
scipy 1.18.1.

## SIGNED by A+B 20:09Z: ITEM FORM REFUSED (1 of 5 pairs in band, M = 3). Fallback (c) follows.

Finding (A's wording, signed; B's is contained in it): **"Under the frozen recency rank code, a part unit fitted
with its words at ranks 2-3 (part first) did not fire when unseen words occupied ranks 0-1 (0 of 4 on held-out,
4 of 5 pairs). A part unit at ranks 0-1 (part last) carried (4 of 4)."** Sent to the encoding row (PR 46) as a
report-only observation, not as an encoding limit.

**i60 + i70 checks (A+B fold 2, run after signing, decide nothing beyond these two rules):**
- (a) Binding re-solve (B): it ran. The cone box was touched, and the 10 x re-solve moved the margin by 3.6e-10
  (margin 0.50568 vs 0.50568), so the contact is not binding and the read is usable. The count stays 1 of 5.
- (b) Leakage (A): no fit text of either part holds an i60 or i70 word (`check_fit` on both parts), and no fit
  text's input code equals any Q text's code (exact match over the full encoded code: 0 of 16). The nearest fit
  text to a Q text is L1 100 on the code (median 108), inside the other pairs' range (66-128). No leak, so the
  pair is not refused by this rule. (It is still reported, not served, by D4.)
- A why-read (per-unit fire pattern by rank, shared words with the w1 fit texts, threshold slack) is owed,
  report-only, after the (c) draft. It cannot reopen the item form.

| Pair (w0) | Verdict | Union | Part-first units, held-out fire | Part-last units, held-out fire |
|---|---|---|---|---|
| i0 + i10 | REFUSED: proof 2 | CAPACITY | 0/4, 0/4, 0/4, 0/4 | 4/4 x 4 |
| i20 + i30 | REFUSED: proof 2 | CAPACITY | 0/4 x 4 | 4/4 x 4 |
| i40 + i50 | REFUSED: proof 2 | CAPACITY | 0/4 x 4 | 4/4 x 4 |
| i60 + i70 | in band (would serve) | SEPARABLE, band margin 0.506, box contact | 4/4, 4/4, 0/4, 0/4 | 0/4, 4/4, 0/4, 4/4 |
| i80 + i90 | REFUSED: proof 2 | CAPACITY | 0/4 x 4 | 4/4 x 4 |

- Every unit was silent 16/16 on its held-out silent set. Every DELTA unit passed its exact read on its 128 fit
  texts per item (else the pair would read "no DELTA item witness").
- Proofs 1, 3, 4 and 6 behaved as written on every pair: fresh CAPACITY, both drop-one reads CAPACITY, fit-set
  exact checks clean, sham CAPACITY.
- i60 + i70 reads in band but is **reported, not served** (D4: fewer than M pairs pass). On that pair, 2 of 4
  part-first units carried and 2 of 4 part-last units did not. Why it differs from the other four is not measured.
- Per-unit counts are report-only (D4). The decision is the union certificate per pair.

## What it means, in the criteria's words

- Wider fitting, 64 contexts across both worlds with no partner word, does not make a part-FIRST item unit fire
  when the partner's items take ranks 0-1. Part-LAST units carry on 4 of 5 pairs. This matches the r3 build finding
  (36 contexts): the frozen rank code with recency makes the first word's features depend on what follows.
- No pair is re-fitted or swapped (D4).
- **Next, as ruled (A+B 20:00Z): (c) two-read.** Q's parts are presented as two separate reads and the brain
  combines the two answer drives. Label: "COMBINES EARLIER ANSWERS (parts presented separately)". The harness
  supplies the decomposition. (d) linked units stays the C2 route only where the parts' units fire in Q, which on
  this family is part-last only.
- The three PIN1 strict xfails became reds for the refused branch at PR 44 5d92b149.

Must not say: "composition fails", "the brain cannot combine", or anything about learning. This is a construction
read on one family under the frozen code. Nothing to Luan before A+B sign.
