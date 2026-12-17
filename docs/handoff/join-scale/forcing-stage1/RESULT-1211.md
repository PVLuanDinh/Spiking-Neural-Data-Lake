# Forcing-rule stage 1: result (Dec 11, dev, report-only)

Line: FORCING-RULE-PREDATA-1211.md r1 (C+D freeze ack 06:35Z, D's folds at ae836e19). Driver 738cf24a
(feed_readout force_*, force_read.py sha256 fe476b020763), run from a detached checkout. Dev seeds
50389-50396 (SEEDS.md line 144, board b10f408), about 80 s per seed. Files here: force-*.json,
anchor.json, read.json. Nothing gates or lifts; JOIN_GROWTH_LIMIT stays 1,024.

## Anchor

BASE on 48487 reproduces the signed gain-1.0 gaps, overall and per band, every mark: max |diff| 0.0.

## Choice (section 3 rule): **MAG_RMS**

All three candidates are eligible: each removes >= 2/3 of G(BASE) at every mark and keeps dale_met,
law_met and the fixed-point check on every seed and mark. G = seed-median joiner p90 - born p90 at
gain 1.0 rank1 (share removed in brackets):

| mark | BASE | MAG | MAG_RMS | PRES |
|---|---|---|---|---|
| 1,024 | 0.029 | -0.006 (1.21) | -0.011 (1.39) | -0.005 (1.17) |
| 2,048 | 0.050 | 0.002 (0.97) | -0.006 (1.12) | -0.001 (1.02) |
| 4,096 | 0.056 | 0.003 (0.94) | -0.003 (1.06) | 0.002 (0.97) |

MAG_RMS has the largest share at 4,096 (1.06); PRES (0.97) and MAG (0.94) are more than 0.05 below
it, so the tie-break was not reached. The choice comes from the largest-share step alone.

**Named for C+D (not a re-reading):** a share above 1 means joiners now fire *below* born. The
largest-share step rewards that overshoot. By |G| at 4,096, PRES (0.002) and MAG_RMS (-0.003) are
about equally close to zero. PRES changes one law (G3 (d)) and stays inside the weight bound;
MAG_RMS changes two (Amendment 1's weight law and the bound). The frozen rule picks MAG_RMS; whether
"largest share" should have read "smallest |G|" is C+D's to say before stage 2.

## Beside the choice

| arm (4,096) | joiner signed-pre E[w^2] / born | joiner net w (median) | 8+ band gap | entries past w | max \|w\| | unbalanced joins |
|---|---|---|---|---|---|---|
| BASE | 1.01 | 0.660 | 0.058 | 0 | 0.25 | 0 |
| MAG | 2.58 | 0.158 | 0.005 | 2,207 | 1.49 | 8 |
| MAG_RMS | 1.02 | 0.083 | -0.004 | 1,854 | 0.79 | 8 |
| PRES | 1.01 | -0.004 | 0.001 | 0 | 0.25 | 2 |

- MAG and MAG_RMS factors are larger in the early joins (few I joiners, small p_I), so the largest
  weights exceed the line's at-mix figures: MAG reaches 1.49 (line said 1.125), MAG_RMS 0.79 (line
  0.71). The fixed-point check passed for every pool. A bound amendment must cover the early-join
  maxima, not the 8:1 figure.
- PRES cost (D): max I out-degree 63 / 90 / 119 at 1,024 / 2,048 / 4,096 (BASE 19 / 28 / 34); the top
  1% of I joiners supply 1.0-1.7% of all joiner input entries (BASE 0.2-0.4%). I joiners' rate
  (gain 1 rank1, 10/50/90th) at 4,096: BASE 0 / 0 / 0.78, PRES 0 / 0 / 0.73.
- Multi at gains 0.1 and 0.3 (born p90 < 0.95 on every seed): BASE 0.024-0.053; every candidate
  -0.017 to +0.004, at every mark.
- Born rows byte-equal to BASE in every arm, and born rate sums identical across arms on every seed,
  mark, stream and gain.
- dale_met true for every arm; law_met true everywhere. Unbalanced (joins before the first I joiner):
  MAG/MAG_RMS 8, PRES 2 draws.

## Next

Stage 2 gates **MAG_RMS** on fresh seeds (8 gated + 1 plant, BASE must FAIL on both streams), unless
C+D say otherwise on the named overshoot point. MAG_RMS needs no G3 owner sign; its two laws
(Amendment 1's weight law and the bound) are amended only after a stage 2 pass, by a dated amendment
signed by C+D and reported to Luan.
