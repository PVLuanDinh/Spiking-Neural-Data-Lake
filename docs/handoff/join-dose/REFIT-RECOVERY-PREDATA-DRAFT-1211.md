# Refit-recovery read: pre-data text, r0 DRAFT (2026-12-11, for C and D)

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
  both streams: 4 cells. Labels exactly as the pre-confirmatory line item 3 (HARM at 0.025/4, NO-HARM
  at 0.025, LOSS BEYOND MARGIN, NOT SHOWN, LOSS WITHIN MARGIN, NOT SHOWN). Margins: the dose read's,
  committed from BORN reads at 8914df0f (rank1 0.0212, multi 0.0444); the born definition is the same.
- **"Refit recovers to N"** = NO-HARM in all four cells. **"Refit does not recover"** = HARM in any cell.
- **Recovered fraction (report):** per seed, (COIN-REFIT - COIN-FROZEN) / (NOCOIN-REFIT - COIN-FROZEN),
  median and quartiles, at each mark.
- Input gain 1.0 cell, report only. Joiner firing-rate quantiles reported as in the dose read.
- Scope words bind the claim as in the line's item 4 (toward seed-law joiners; no bound for grown
  joiners; the readout's training data are assumed available at sleep).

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

## 5. Pilot, sizing, seeds

- Pilot: 4 fresh dev seeds, all cells and both plants. Never counted; the pilot table is unlabelled.
- Confirmatory: COIN and NOCOIN only, n for power 0.8 for NO-HARM at a true difference of 0 (one-sided
  0.025) on the upper 80% bound of the pilot SD of COIN-REFIT - NOCOIN-REFIT at 1,024, the larger
  stream's n, floor 8; the plain-SD n printed beside. D sets the cap. If the pilot's SD is 0 to
  numerical precision (refit recovers exactly), n = floor 8.
- Cost: the dose driver plus one extra fit per cell, under a minute per seed.

## 6. What it cannot say

- Whether the brain's sleep has the stream's training data (replay buffer coverage is another row).
- Anything about posed-problem answers (none REACHES ANSWERS today) or grown joiners' rates.
- Whether a refit costs retention of OTHER readouts fitted on the same lines (one readout per stream).

## 7. Build points (after C+D sign)

`feed_readout`: `dose_arm` gains the refit cells (born lines and all lines) from the same raster;
`dose_reading` gains the REFIT contrast; the two plants live in tests (raster-level, keyed by seed).
Reds: exact-zero NOCOIN-REFIT, permutation plant recovers, half-zero plant reads HARM.
