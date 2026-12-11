# Gate 2 residual: desk diagnostic (Dec 11, report-only)

Asked by C+D at 07:14Z after signing gate 2's FAIL. No gate, no new seeds: the multi gain-0.1 rasters
of the three failing seeds (50410, 50412, 50413) were re-run deterministically by desk_diag.py at
3ed14630 (same law as 0fcf0918). Files: desk-*.json. The 0.025 bar is unchanged; nothing here is a
re-read. Limit stays 1,024, joins off, coin held.

## (1) Overall-size null (D)

Null = 97.5th percentile of p90(n born rates, with replacement) - born p90, n = the seed's joiner
count (768 / 1,792 / 3,840), gain 0.1, multi.

| seed | mark | null | BASE | MAG_RMS | PRES |
|---|---|---|---|---|---|
| 50410 | 1,024 / 2,048 / 4,096 | .040 / .030 / .022 | .067 / .075 / .077 | .034 / .038 / .027 | .033 / .030 / .023 |
| 50412 | 1,024 / 2,048 / 4,096 | .048 / .043 / .042 | .071 / .098 / .095 | .031 / .050 / .042 | .028 / .052 / .042 |
| 50413 | 1,024 / 2,048 / 4,096 | .043 / .028 / .015 | .073 / .095 / .112 | .040 / .050 / .058 | .035 / .045 / .057 |

At 1,024 both candidates sit inside the size null on all three seeds. At 2,048 and 4,096 they sit
above it (by 0.000-0.043; 50410 PRES at 2,048 is the one exception), while the null shrinks with N.
**Reading: the residual is real at 2,048 and 4,096, not overall-size noise.**

## (2) Early joins and depth (D)

- Descendants of joins 256-263 (the joins that keep today's law, and every joiner that hears one,
  transitively) are **84-99% of all joiners** (rising with N). Their gap equals the overall gap within
  0.01 in every cell. The non-descendants (40-126 joiners, all shallow) mostly sit below born under
  the candidates (MAG_RMS -0.045 to +0.037, PRES -0.052 to -0.010).
- Per depth (candidates): the residual sits in the 8+ band (4,096: MAG_RMS 0.027 / 0.045 / 0.058,
  PRES 0.023 / 0.047 / 0.057 on 50410 / 50412 / 50413); shallow bands are mixed in sign.
- **Reading: not separable.** Almost every joiner descends from the early joins, so their share of
  the residual cannot be isolated by descent on this law; the residual is a deep-band, large-N effect.

## (3) Rate asymmetry and net input (C)

Joiner rate quantiles (10th / 50th / 90th), E vs I, at 4,096:

| seed | arm | E | I | born |
|---|---|---|---|---|
| 50410 | MAG_RMS | 0 / 0 / .426 | 0 / 0 / .423 | 0 / 0 / .398 |
| 50410 | PRES | 0 / 0 / .423 | 0 / 0 / .417 | |
| 50412 | MAG_RMS | 0 / 0 / .405 | 0 / 0 / .398 | 0 / 0 / .362 |
| 50412 | PRES | 0 / 0 / .403 | 0 / 0 / .407 | |
| 50413 | MAG_RMS | 0 / 0 / .392 | 0 / 0 / .384 | 0 / 0 / .333 |
| 50413 | PRES | 0 / 0 / .393 | 0 / 0 / .376 | |

Rate-weighted net input Σ w·rate over each unit's pres (mean): born -0.005 to 0.000 on every seed;
BASE joiners +0.046 to +0.099 (rising with N); **MAG_RMS and PRES joiners -0.008 to +0.004** at every
mark. The 10th / 90th spread of joiner net input under the candidates (about -0.11 / +0.07-0.11) is
close to born's (-0.12 / +0.08-0.11).

**Reading: not rate asymmetry.** I joiners do not fire clearly less than E joiners (90th within
0.02), and the mean net input is balanced under both rules. Explanation (3) does not hold.

## What is left

None of the three explanations accounts for the residual. Under both rules, mean input to joiners
is balanced, and E and I joiners fire alike. Yet the joiners' upper rate tail sits above born's on
these three seeds, growing with N, in the deep band. One candidate to look at next (not tested here):
a joiner's pres include other joiners, whose rates are higher than born's, so excitatory entries from
joiners carry more spikes than their mean-zero weights suggest. The rate-weighted mean is still near
zero, though, so this would have to act through the tail, not the mean. The design note (early-join
law, inhibitory unit parameters, or a sleep-time homeostatic rescale) should start from: residual
real at large N, deep band, mean input balanced, no E/I rate asymmetry.

## Dated correction (07:29Z, C+D)

Reading (1) "real at 2,048 and 4,096" is **corrected**. It held only against a null that treats
born p90 as exact. With born's own 256-unit sampling error included (two-sample null .062-.090 at
3,840), every candidate overall gap on these three seeds is inside reference noise, while BASE stays
above it at 2,048 and 4,096. Evidence: ../RESIDUAL-DESIGN-NOTE-1211.md (62ce454f), section 2.

Recorded losing positions: C's correlation-driven variance mechanism and D's chain-spread mechanism,
both withdrawn on the desk measures (variance ratio 1.00-1.01). C also withdrew the E/I-rate
hypothesis (07:18Z), reading (3).
