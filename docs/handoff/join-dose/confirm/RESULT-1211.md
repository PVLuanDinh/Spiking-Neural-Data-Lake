# Retention dose read: confirmatory result (2026-12-11)

Seeds 48447-48478 (32, SEEDS.md line 137, board 5db531f), read once. Driver: `pilot.py --confirm` from
a detached checkout at 33d9945b (code identical to the line's 5d4ba5cd; the two later commits change
only the line's item 4 wording). Margins are the pilot's, from BORN reads at 8914df0f (rank1 0.0212,
multi 0.0444). Reader: `read.py confirm`, output `READING.json`.

## Instrument checks

NOCOIN equals the born read exactly on every seed, mark and gain. The coin moves the born raster at
512 on every seed. Every join met the law. No seed is void.

## Result: HARM in all four cells

COIN - NOCOIN, five-gain mean MC_Z on the frozen born readout, n = 32:

| cell | mean | upper bound (0.025/4) | lower bound (0.025) | label |
|---|---|---|---|---|
| rank1 @ 512 | -0.096 | -0.082 | -0.106 | HARM |
| rank1 @ 1,024 | -0.105 | -0.092 | -0.115 | HARM |
| multi @ 512 | -0.102 | -0.090 | -0.111 | HARM |
| multi @ 1,024 | -0.126 | -0.111 | -0.137 | HARM |

The born MC on these seeds is rank1 0.208 and multi 0.355. At 1,024 units, re-pointing removes about
half of rank1's memory and about a third of multi's. The loss starts at the first mark: -0.058 and
-0.064 at 320 units. Input gain 1.0 alone (report only): rank1 -0.141 at 512 and -0.160 at 1,024;
multi -0.136 and -0.195.

## Claim, in the line's scope

Re-pointing toward seed-law joiners at input gains 0.1-10 (five-gain mean) costs an already-fitted
readout on the born pool memory beyond the margin, at 512 and at 1,024 units, on E1's rank1 and multi
streams. Seed-law joiners fire unevenly (COIN at 1,024, gain 1.0, median over seed and stream:
median 0.09, p90 0.90, max 0.97; gain 0.1: median 0, p90 0.26). Grown units' rates on this pool are
not measured, so this read gives no bound, upper or lower, on the cost for grown joiners. The NOCOIN
arm's bystander read on grown units is the check.

The loss is measured on a frozen readout, so whether a sleep-time refit recovers it was not
measured.

Disclosure (C+D, 2026-12-11 ~01:02Z): the born readout fits 256 features plus bias on 299 training
rows, an overfit regime. The born MC of 0.208 / 0.355 are low-data levels, not comparable with E1's
well-posed numbers; the paired HARM stands.

Signed by C and D (2026-12-11 ~00:55Z; both recomputed the means from the arms files).

Under decision 2, a retention cost of re-pointing is Luan's trade. The live coin stays OFF
(REPOINT_RULE).
