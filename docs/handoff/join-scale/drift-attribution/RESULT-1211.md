# Drift attribution diagnostic: result (Dec 11, report-only)

Line: DRIFT-ATTRIBUTION-PREDATA-1211.md r1 (C+D freeze ack 06:22Z at c5168884, folds after).
Driver 8eac9f28 (feed_readout attr_*, attr_read.py sha256 037a761689ff), run from a detached checkout.
Dev seeds 50381-50388 (SEEDS.md line 143, board 5d840bc). About 85 s per seed. Files: attr-*.json,
anchor.json, read.json in this folder. Nothing here gates or lifts; JOIN_GROWTH_LIMIT stays 1,024.

## Anchor (section 4)

BASE on 48487 reproduces the signed drift file's gain-1.0 gaps, overall and per band, at all three
marks: max |diff| 0.0. Not VOID.

## Reading (section 5): **forcing, at every mark**

G = seed-median overall gap (joiner p90 - born p90), gain 1.0, rank1. Share = 1 - G(arm)/G(BASE).

| mark | G BASE | UNSIGNED | ENC-MATCHED | ROW-MATCHED | BOTH | reading |
|---|---|---|---|---|---|---|
| 1,024 | 0.046 | 0.001 (0.98) | 0.043 (0.05) | 0.047 (-0.02) | 0.002 (0.96) | forcing |
| 2,048 | 0.052 | 0.008 (0.85) | 0.053 (-0.02) | 0.052 (0.00) | 0.005 (0.90) | forcing |
| 4,096 | 0.066 | 0.006 (0.91) | 0.069 (-0.05) | 0.067 (-0.01) | 0.007 (0.90) | forcing |

- As the line says (C, 06:22Z): UNSIGNED removes forcing at every depth, so "forcing" includes chain
  gain carried through forced entries. It does not separate the two.
- Encoder row and row scale explain nothing at any mark. Unit kind: one kind everywhere (born 256 and
  every joiner pure LIF, model id 0; self_w none), so it does not enter.
- Multi where readable (3c: gains 0.1 and 0.3, born p90 < 0.95 on every seed) agrees: BASE 0.042-0.060,
  UNSIGNED 0.003-0.012, ENC/ROW within 0.004 of BASE.

## Row description (3a, BASE, seed medians)

| rows | net signed w | sum \|w\| | positive share | signed-pre entries (of 8) | encoder L2 |
|---|---|---|---|---|---|
| born | 0.016 | 1.006 | 0.50 | 0 | 0.994 |
| joiners at 1,024 / 2,048 / 4,096 | 0.43 / 0.57 / 0.67 | 1.00 | 0.75 / 0.75 / 0.88 | 4.5 / 6 / 7 | 0.99 |
| depth 0 | 0.011 | 1.024 | 0.50 | 0 | 0.984 |
| depth 1 | 0.149 | 1.011 | 0.53 | 1 | 1.000 |
| depth 8+ at 4,096 | 0.686 | 1.001 | 0.88 | 7 | 0.996 |

Joiner rows have the born rows' size and encoder scale but are net excitatory, and more so as N grows
(more of their pres are joiners, 8 of 9 of them E). Spearman of a joiner's own rate with its own row
measures is weak (net w about 0.08, others <= 0.04): the excess is a population effect of excitatory
joiner-to-joiner wiring, not of single rows.

## Depth table (3f, median gap per unmerged depth band, gain 1.0 rank1)

| arm | 0 | 1 | 2-3 | 4-7 | 8+ (1,024 / 2,048 / 4,096) |
|---|---|---|---|---|---|
| BASE | -0.010 | 0.029 | 0.004 | 0.033 | 0.054 / 0.055 / 0.068 |
| UNSIGNED | -0.010 | 0.018 | 0.025 | 0.014 | -0.004 / 0.004 / 0.005 |
| BOTH | -0.013 | 0.012 | 0.027 | 0.005-0.011 | 0.002 / 0.004 / 0.006 |

BASE rises toward the deep band, which carries the excess and grows with N; UNSIGNED flattens the
deep band to about zero. Bands 0-7 are the same units at every mark (joiners do not feed earlier
ones with the coin off), so they repeat across marks.

## Beside the reading

- **Depth 0 noise call: NOT noise-compatible by the rule**, by a narrow and repeated count: one seed
  of 8 (50381, 38 joiners, gap +0.091, null percentile 0.996) sits above the null's 97.5th, counted
  at all three marks (3 of 24, rule needs fewer than 1 in 10). It is the same band each time, so it
  is 1 of 8 distinct bands. Depth 0 median gap -0.010.
- Small-band null over all bands: 32-34 of 79 bands sit above the null's 97.5th, nearly all deep.
- Thin band alone (3e): 50383 "1-1" (19 joiners) gap -0.028, merged with its "0-0" (31, gap 0.000).
- Law per arm: BASE law_met and dale_met true on every seed and mark; UNSIGNED dale_met false
  everywhere (diagnostic only; a forcing change needs its own law amendment).
- ROW-MATCHED put 0-418 entries past w (factor about 1.004; reported, no effect on its reading).

## What this names

The next line to write is a **forcing-rule** line (the way entries from signed pres take their sign,
given unsigned born units and 8:1 E:I joiners), not an encoder-law or row-scale line. That line is
separate, needs its own pre-data text and law amendment, and goes to C+D. Joins stay off; the coin
path stays held.
