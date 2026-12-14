# Refit-recovery read: pre-data text, r1 (2026-12-11, SIGNED by C and D on these folds)

r1 folds C+D's six conditions of 2026-12-11 ~00:57Z on r0 (34242a23).

Asked by the coordinator (2026-12-11 ~00:55Z) after the signed dose read (PR 31 95a519d3 / 960f0061:
HARM in all four cells on a FROZEN born readout). The question decides what Luan's trade is. Dev-only:
throwaway pools, no live brain, no lake; the live coin stays OFF (REPOINT_RULE). Nothing is built or
run before C+D sign and seeds are claimed.

## 1. Question

After seed-law joins with the coin, does a sleep-time refit of Z's readout win the lost memory back,
compared with the same refit on the same joins without the coin?

## 2. Design (same law as the dose read unless named)

- Pools, joins, seeds law, COL 8:1 signs, streams rank1/multi, five input gains, marks 256-1,024, arms
  COIN and NOCOIN: exactly as DOSE-READ r1 and its pre-confirmatory line (driver `dose_snapshots`).
- **Refit (the new arm form).** At each mark, on a fresh copy of the mark's pool, the stream runs once;
  Z's ridge readout is refit on the training half (E1's law: delays 1-5, ridge 1e-2, bias) and scored
  on the held-out half, i.e. `e1_capacity` on the mark's raster. This stands for a sleep refit that
  replays the stream's training half. Disclosed: the refit sees the same training data the born fit
  saw, so it is the BEST a replay refit can do; a sleep with less of the stream recovers at most this.
- **Feature sets.** Primary: units 0..255 (the lines today's readers read; posed readers hold only born
  lines while R2 is held). Report only: all units 0..N-1 (the joiners' lines added).
- **Cells per seed, stream, mark:** COIN-FROZEN and NOCOIN-FROZEN (the dose read's values,
  recomputed), COIN-REFIT and NOCOIN-REFIT (born lines), COIN-REFIT-ALL and NOCOIN-REFIT-ALL (report).

## 3. Measures and labels

- **Primary contrast:** COIN-REFIT - NOCOIN-REFIT (born lines, five-gain mean MC), at 512 and 1,024,
  both streams: 4 cells. Margins: the dose read's, committed from BORN reads at 8914df0f (rank1 0.0212,
  multi 0.0444); the born definition is the same. Labels, quoted word for word from the
  pre-confirmatory line (PRE-CONFIRMATORY-LINE-1211.md) item 3:
  "HARM and NO-HARM are unchanged. Then by the mean: below -margin = **LOSS BEYOND MARGIN, NOT
  SHOWN**; in [-margin, 0) with neither bound crossing = **LOSS WITHIN MARGIN**; otherwise NOT SHOWN
  (never a null)." HARM and NO-HARM are DOSE-READ r1 section 4's: HARM when the one-sided
  1 - 0.025/4 upper bound is below -margin; NO-HARM when the 97.5% lower bound is above -margin.
- **"Refit recovers to N"** = NO-HARM in all four cells. **"Refit does not recover"** = HARM in any cell.
- **Recovered fraction (report, C+D fold 2):** at 512 and 1,024 only. Per seed,
  (COIN-REFIT - COIN-FROZEN) / (NOCOIN-REFIT - COIN-FROZEN). Seeds whose frozen loss
  (NOCOIN-FROZEN - COIN-FROZEN) is below the margin are listed and excluded (not divided), and the
  excluded count is named. Reported: median, quartiles and the per-seed minimum.
- **Refit gain (report, C fold 3):** where COIN-REFIT exceeds NOCOIN-REFIT, the excess is reported as
  "refit gain", report-only. It is no credit for re-pointing; the NOCOIN arm's gain read owns that.
- **All-lines refit (D fold 5):** COIN-REFIT-ALL - NOCOIN-REFIT-ALL goes to Luan beside the primary,
  report-only, never counted.
- Input gain 1.0 cell, report only. Joiner firing-rate quantiles reported as in the dose read.
- Scope words bind the claim as in the line's item 4 (toward seed-law joiners; no bound for grown
  joiners; the readout's training data are assumed available at sleep). A "recovers" claim carries C's
  sentence (fold 1), word for word: "a recovers result makes the coin's retention cost
  refit-dependent, conditional on replay coverage and a per-readout refit at sleep; it does not by
  itself make the coin cost-free."

## 4. Instrument checks (seed VOID by name, or the read is not run)

- **Exact zero, NOCOIN-REFIT.** NOCOIN's born-line raster equals the born pool's bit for bit, so
  NOCOIN-REFIT equals the born MC exactly at every mark (and NOCOIN-FROZEN equals it too).
- **Coin moves the read** at 512 (as the dose read), and law_met on every join.
- **Refit can recover (negative-harm plant, dev seeds):** COIN's mark raster with its born columns
  permuted by a keyed order. The frozen read must fall (HARM vs NOCOIN-FROZEN at 512); the refit must
  equal the unpermuted COIN-REFIT within 1e-9 (ridge is permutation-equivariant). Shows a refit that
  should recover does.
- **Refit can fail (positive-harm plant, dev seeds):** COIN's mark raster with a keyed half of the born
  columns zeroed before the refit. It must read HARM vs NOCOIN-REFIT at 512 on both streams. Shows the
  read can see a loss a refit cannot win back.

Dated pre-data clarification (2026-12-11 ~00:58Z, C+D confirmed, before any pilot value): the
permutation plant's frozen reference is the UNPERMUTED COIN-FROZEN, not NOCOIN-FROZEN. The permuted
frozen read must fall from it by more than the margin, read as HARM by the section 3 label rule
(PERMUTE - COIN, frozen, at 512, both streams).

Amendment 1 (PROPOSED 2026-12-11 ~01:05Z, for C+D; pre-data, found by the build's red on dev seed 0
only, before any pilot seed was run): the positive-harm plant's half-ZEROED born columns RAISE the
refit MC at some gains (dev seed 0, NOCOIN at 256, rank1 by gain: clean 0.116/0.241/0.266/0.142/0.082,
half-zeroed 0.180/0.370/0.149/0.194/0.054). E1's refit has 257 features on 299 training rows, so
fewer features overfit less; zeroing is not a harm. Proposed instead: a keyed half of the born columns
each permuted in time (rung 5a's plant (i) law, `permuted_born_columns` at 0.5). Column count and
rates stay and the timing is gone. On the same dev fixture it lowers the refit at every gain (rank1
five-gain 0.170 -> 0.116, multi 0.333 -> 0.235). The arm is named HALFPERM. Disclosure that follows from the same
fact: the all-lines refit (up to 1,025 features on 299 rows) sits deeper in the overfit regime, so its
report-only contrast mixes the joiners' information with fewer-than-features rows; it stays
report-only.

## 5. Pilot, sizing, seeds

- Pilot: 4 fresh dev seeds, all cells and both plants. Never counted; the pilot table is unlabelled.
- Confirmatory: COIN and NOCOIN only, n for power 0.8 for NO-HARM at a true difference of 0 (one-sided
  0.025) on the upper 80% bound of the pilot SD of COIN-REFIT - NOCOIN-REFIT at 1,024, the larger
  stream's n, floor 8; the plain-SD n printed beside. Cap 64 (D fold 6): an upper-80% n above 64
  goes back to D before any claim. If the pilot's SD is 0 to
  numerical precision (refit recovers exactly), n = floor 8.
- Cost: the dose driver plus one extra fit per cell, under a minute per seed.

## 6. What it cannot say

- C's sentence (fold 1): "a recovers result makes the coin's retention cost refit-dependent,
  conditional on replay coverage and a per-readout refit at sleep; it does not by itself make the coin
  cost-free."

- Whether the brain's sleep has the stream's training data (replay buffer coverage is another row).
- Anything about posed-problem answers (none REACHES ANSWERS today) or grown joiners' rates.
- Whether a refit costs retention of OTHER readouts fitted on the same lines (one readout per stream).

## 7. Build points (after C+D sign)

`feed_readout`: `dose_arm` gains the refit cells (born lines and all lines) from the same raster;
`dose_reading` gains the REFIT contrast; the two plants live in tests (raster-level, keyed by seed).
Reds: exact-zero NOCOIN-REFIT, permutation plant recovers, half-zero plant reads HARM.
