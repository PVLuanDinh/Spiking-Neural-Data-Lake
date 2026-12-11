# Forcing rule gate 2: result (Dec 11)

Line: FORCING-GATE2-PREDATA-1211.md r1 (frozen; D's 2e fold at bf89c3fa). Driver 0fcf0918
(feed_readout gate2_*, gate2_read.py sha256 9e9688796527), detached checkout, two phases in order:
nulls for all seeds, then null-summary.json (M_m, c(M_m), null shas), then candidate rasters. Seeds
50406-50413 gated, 50414 plant (SEEDS.md line 146, board ed20da3). Before the claimed seeds, the
runner was smoke-run end to end on dev seeds 0 (gated) and 1 (plant), not counted. Files here.

## Verdict: **neither candidate passes. No choice, no lift; back to C+D.**

JOIN_GROWTH_LIMIT stays 1,024; neither amendment takes effect; joins stay off, the coin stays held,
live joins are Luan's yes.

- Anchor 48487: max |diff| 0.0. Instrument: BASE FAILS rank1 at every mark (not VOID). Plants: x3
  FAILS on both streams for both candidates (neither VOID). Born rates byte-equal to phase 1 in every
  arm, mark and seed.
- Multi gain 0.1 gated (born p90 0.33-0.43 on every seed). M_m = 80 / 100 / 116, c(M_m) = 5 / 6 / 7
  (same for every arm).
- **Band cells pass for both candidates at every mark:** MAG_RMS B = 0 / 3 / 6, PRES B = 1 / 4 / 6,
  all at or under c(M_m). (BASE rank1 alone: B = 4 / 10 / 17 of 40 / 50 / 58, c 3 / 4 / 4.)
- **Both fail on overall multi cells (fixed slack 0.025, any-breach rule), on three seeds:**

| seed | mark | BASE | MAG_RMS | PRES |
|---|---|---|---|---|
| 50410 | 1,024 / 2,048 / 4,096 | .067 / .075 / .077 | .034 / .038 / .027 | .033 / .030 / .023 |
| 50412 | 1,024 / 2,048 / 4,096 | .071 / .098 / .095 | .031 / .050 / .042 | .028 / .052 / .042 |
| 50413 | 1,024 / 2,048 / 4,096 | .073 / .095 / .112 | .040 / .050 / .058 | .035 / .045 / .057 |

(PRES passes 50410 at 4,096 only.) No overall rank1 breach for either candidate.

## Beside the FAIL

Overall gap medians, rank1 gain 1.0 / multi gain 0.1 (max in brackets):

| mark | BASE | MAG_RMS | PRES |
|---|---|---|---|
| 1,024 | .040 (.063) / .047 (.073) | .004 (.032) / .008 (.040) | .012 (.031) / .003 (.035) |
| 2,048 | .062 (.075) / .052 (.098) | .015 (.037) / .004 (.050) | .018 (.035) / .003 (.052) |
| 4,096 | .071 (.086) / .057 (.112) | .009 (.028) / -.001 (.058) | .016 (.028) / -.002 (.057) |

Both cut the median drift by about 75-100% on both streams, and roughly halve it on the three
failing seeds; on those seeds the multi excess left (up to +0.058) is past the fixed 0.025.

## Report-only

- PRES / BASE max I out-degree ratio: 3.71 / 4.05 / 4.13 (stage 2: 3.74 / 3.99 / 4.23). Rising again
  through 4,096 on fresh seeds.
- Joiner autapses (8 seeds): BASE 94 / 141 / 193, MAG_RMS the same, PRES 83 / 120 / 161.
- Overshoot side: the lowest overall gap is -0.042 (MAG_RMS) and -0.041 (PRES), so no cell has
  joiners more than 0.05 below born.

## For C+D

Under the frozen gate both candidates fail on the overall multi gain-0.1 cell alone (fixed 0.025, a
whole-population excess on 3 of 8 seeds); the band rule (null slack, count by mark) passes both. Not
re-read. Whether 0.025 on the multi overall cell is the right bar, or the remaining multi excess is a
real residual of both rules, is C+D's to say; any change is a new pre-data line on fresh seeds.
