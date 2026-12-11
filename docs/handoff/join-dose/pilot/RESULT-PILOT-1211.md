# Dose read pilot: result (2026-12-11, never counted)

Driver b6dead20 (detached checkout), seeds 48443-48446 (SEEDS.md line 136, board 5ce2ce1, DEV only),
arms COIN, NOCOIN, PLANT-FLIP, five gains, marks 256-1,024. Margin committed from BORN reads alone at
8914df0f before any arm value was opened (rank1 0.0212 = 10% of born MC 0.212; multi 0.0444 = 10%
of 0.444). Reading: `READING.json` (read.py full, margin sha checked).

## Instrument checks (section 3)

- NOCOIN exact zero: held on every seed, stream, mark and gain (0 spike differences, MC identical).
- Coin moves the born raster at 512: every seed. law_met: every join met the law. No void seed.
- Planted one-entry re-point (red, tests/test_join_dose.py): fires. PLANT-FLIP vs NOCOIN at 512:
  HARM on both streams, so the plant fires and the read may run.

## COIN - NOCOIN (five-gain mean MC_Z, frozen born readout; 4 seeds): pilot, unlabelled

The labels below were printed by the r1 rule. Under the pre-confirmatory line (item 3), pilot cells are
unlabelled; multi's "LOSS WITHIN MARGIN" would read "LOSS BEYOND MARGIN, NOT SHOWN" under the new rule.

| mark | rank1 | multi |
|---|---|---|
| 320 | -0.062 | -0.092 |
| 384 | -0.072 | -0.121 |
| 512 | -0.091 (HARM) | -0.148 (LOSS WITHIN MARGIN*) |
| 768 | -0.101 | -0.162 |
| 1,024 | -0.114 (HARM) | -0.149 (LOSS WITHIN MARGIN*) |

Gain 1.0 alone is worse at every mark (rank1 -0.134 at 512, -0.183 at 1,024; multi -0.211, -0.251).
The coin re-points ~2,000 born-pool entries by 512 and ~6,000 by 1,024 per seed. At 1,024 the loss is
about half of the born rank1 memory and a third of multi's.

*The label rule as signed (mean below 0, neither bound crosses) names multi "LOSS WITHIN MARGIN"
although its mean is over three times the margin: at four seeds the 0.025/4 bound is too wide for HARM.
Raised with C+D as a wording question; the pilot is never counted either way.

## Sizing (section 5)

From the pilot SD at 1,024: rank1 n 10, multi n 12, so n = 12 (floor 8, under cap 106). On the upper
80% SD bound (report only, the 5a form): 26 and 32.

## Questions for C+D

1. The confirmatory block: n = 12 by the signed text, or 32 by the 5a upper-bound form.
2. The "g = 4" named cell: g = 4 is the TUNED pool's synaptic scale, not one of E1's input gains
   (0.1-10). The driver names input gain 1.0 (the brain's gain) instead, as a reading, not a fold.
3. The multi label name (above).
4. Disclosure: at gain 1.0 a seed-law joiner can fire on almost every tick (unit 301 of seed 0 fired on
   600 of 600 ticks; born mean rate 0.41). CORRECTED in PRE-CONFIRMATORY-LINE-1211.md item 4: that
   is the top tenth only; the median joiner fires on 4-13% of ticks. A born entry re-pointed at a joiner then hears a
   near-constant source. Grown units may fire differently (section 6).
