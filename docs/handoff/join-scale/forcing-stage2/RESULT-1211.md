# Forcing-rule stage 2: result (Dec 11)

Line: FORCING-RULE-AMENDMENTS-CONDITIONAL-1211.md section C (C+D signed 06:49Z; G3's owner signed B
06:49Z). Driver 0920b7d8 (feed_readout force_*/stage2_reading, stage2_read.py sha256 aeee298303bd),
detached checkout. Seeds 50397-50404 gated, 50405 plant (SEEDS.md line 145, board df248ee). About
67 s per seed. Read with `--pres-signed` (G3's owner signed before the read). Files: s2-*.json,
plant-50405.json, read.json.

## Verdict: **neither candidate passes. No choice, no lift; back to C+D.**

JOIN_GROWTH_LIMIT stays 1,024. Neither conditional amendment takes effect. Joins stay off, the coin
stays held, live joins are Luan's yes.

- Instrument check: BASE FAILS rank1 (and multi), so the read is not VOID. Multi gain 0.1 readable
  at every mark (born p90 < 0.95 on every seed).
- Plants: x3 FAILS at 1,024 on both streams for both candidates, so neither candidate is VOID.
- Soundness: dale_met, law_met, born rows byte-equal to make_reservoir(seed)'s, and born rate sums
  equal to BASE's on every seed, mark, stream and gain, for both candidates.
- **MAG_RMS: FAIL at 1,024 / 2,048 / 4,096**, 38 breaches: rank1 3 (all seed 50398, band "2-3",
  +0.061 at each mark), multi 35.
- **PRES: FAIL at 1,024 / 2,048 / 4,096**, 42 breaches, **all multi gain 0.1; no rank1 breach.**

## Where the breaches are

| arm | multi "0-0" | "1-1" | "2-3" | "4-7" | "8-" | overall | rank1 |
|---|---|---|---|---|---|---|---|
| MAG_RMS | 9 | 9 | 9 | 0 | 4 | 4 | 3 |
| PRES | 9 | 15 | 6 | 5 | 4 | 3 | 0 |

Named finding (a description, not a re-label; the FAIL stands): most multi breaches sit in shallow
bands of 20-40 joiners, against slack 0.025. Depth 0 rows are the same in BASE and MAG_RMS (no signed
pre except self), and the depth 0 breaches repeat BASE's own values: seed 50398 "0-0" reads +0.071 in
all three arms. So the multi band gate at 0.025 fails cells the candidates do not change. Stage 1's
small-band null already showed band p90 noise of this size. Overall multi breaches come from one seed
mostly (50402: +0.039/+0.037/+0.040 MAG_RMS, +0.042/+0.033/+0.035 PRES; BASE there is larger still).

## Medians beside the gate (gain 1.0 rank1 / gain 0.1 multi, overall gap; max in brackets)

| mark | BASE | MAG_RMS | PRES |
|---|---|---|---|
| 1,024 | .042 (.055) / .036 (.063) | .009 (.019) / .004 (.039) | .009 (.025) / .011 (.042) |
| 2,048 | .050 (.071) / .049 (.085) | .007 (.024) / .005 (.037) | .007 (.026) / .004 (.033) |
| 4,096 | .059 (.081) / .059 (.092) | .005 (.029) / .007 (.040) | .007 (.031) / .003 (.035) |

Both candidates cut the overall drift by about 80-90% on both streams, as stage 1 showed.

## Report-only

- Overshoot side (gap + 0.05, per cell): minimum 0.004 (MAG_RMS), 0.006 (PRES); median 0.056 both.
  No cell has joiners more than 0.05 below born.
- PRES / BASE max I out-degree ratio (seed median): 3.74 / 3.99 / 4.23 at 1,024 / 2,048 / 4,096.
  **It rises with N**, which by the line reopens the choice if it keeps rising past 4,096; stage 1's
  ~3.3x reading came from 3 marks on other seeds.
- Leave-path note: under PRES an I joiner draws ~4x BASE's out-degree, so a leave of one removes that
  much more inhibition from later joiners; any leave rule for PRES pools must read this.
- Joiner autapses (sum over 8 seeds): BASE 85 / 135 / 175, MAG_RMS the same, PRES 95 / 143 / 188.
  PRES does **not** remove autapses: a redrawn self-entry can draw self again from its class (small
  classes early), so C's "removes most joiner autapses" does not hold as built. The B text needs that
  sentence corrected.
- MAG_RMS max |w| 0.76 (inside A2's 1.0); unbalanced joins 8 (MAG_RMS), 2 draws (PRES).

## For C+D

The pre-registered gate failed both candidates, mainly on multi gain 0.1 in small bands. Whether a
re-read should change the multi band rule (slack, minimum band size or an overall-only multi cell) is
a new pre-data line, on fresh seeds; this result is not re-read under a changed rule.
