# Retention dose read: pre-data text, r1 (2026-12-11, SIGNED by C and D on these folds)

Status: r1 folds C+D's conditions of 2026-12-11 ~00:39Z (r0 was the draft); signed on them. Nothing is
built or run before the pilot seeds are claimed.
Asked for by C+D's ruling of 2026-12-11 (item 4) on the connection-picking checks (PR 31 c919c183),
after the coin rescale landed (6b029126, 66f561f5). Source proposal: PR 65 acef352fa, note r2.1 R5 (a).
Dev-only: throwaway pools, no live brain, no lake.

## 1. Question

At the size where the arithmetic puts the damage, does the join coin (re-pointing old entries) cost an
already-fitted readout its memory, compared with the same joins that re-point nothing? This is the
retention half of "does re-pointing earn its place"; read (b), the NOCOIN contrast arm, is the gain half.

## 2. Design

- **Pool and problem Z.** Per seed s, the born pool `make_reservoir(s)` (TUNED, 256 units, constant host).
  Z = the D3 E1 memory streams `rank1` and `multi` (the 5a rung's streams, `feed_readout.pool_cell`),
  five gains, one fresh pool per gain as in E1. Z's ridge readout is fitted ONCE on the born pool's
  raster over units 0..255 (training half), then frozen. Joined units get weight 0 in it, by name.
- **Joins.** Seed-law joins (`draw_join` with join seed = s x 10^4 + j, encoder row `w_in(s, N + 1)[N]`)
  under COL's 8:1 sign mix, from 256 up to N = 1,024 (the live growth limit; no read crosses it, since
  the mean-weight drift ruling is still owed). Rescaled coin as built (amendment r1).
- **Arms (paired: same seed, same draws).**
  - COIN: each join drawn and applied with the coin as built.
  - NOCOIN: the same joins with `coin=False`. Row N is drawn first from the stream, so both arms draw
    identical rows N and weights; only the re-point list differs (empty).
  - PLANT-FLIP (positive control, dev seeds only): COIN, then each re-pointed entry's weight negated after
    the join (a test-only subclass; the planted harm of the contrast draft's R2).
- **Marks.** Z is re-read at N = 256 (pre-join), 320, 384, 512, 768 and 1,024: learning off, readout
  frozen, on a reset copy of the pool (carriers at rest), held-out half of each stream.
- **Measure.** Per seed, per stream and per mark: MC_Z(arm, N) - MC_Z(born), averaged over the five gains.
  Primary contrast: COIN - NOCOIN at N = 1,024; co-primary at N = 512 (the first doubling). Both are
  reported at every mark. Beside every five-gain average, the cell at TUNED's own gain (g = 4) is
  reported by name.

## 3. Instrument checks (each must hold, or the seed is VOID by name)

- **Exact zero, NOCOIN.** With no old row changed and zero readout weight on joiners, the born units'
  rasters equal the never-joined pool's on the same input, bit for bit, so MC_Z(NOCOIN, N) = MC_Z(born)
  exactly at every mark. Any difference voids the seed and stops the read (the instrument or the note's
  derivation is wrong). Smoke check of the derivation (2026-12-11, dev fixture only, no stream of
  this read): born pool + 128 joins to N = 384, 40 cycled-fixture percepts: born-unit raster identical
  to the never-joined pool with the coin off (0 spike differences), 346 differences with the coin on
  (`nocoin_exact_zero_check_1211.py`).
- **Coin moves something.** COIN's born-unit raster differs from NOCOIN's at N = 512 on every seed
  (else the read is blind at that seed: VOID).
- **Planted re-point (kept red, r0 section 7).** One re-pointed entry planted into a NOCOIN pool breaks
  its exact zero; the check must see it.
- **Plant fires.** On the dev seeds, PLANT-FLIP reads HARM at N = 512 against NOCOIN. If it does not,
  the read is not run.
- **law_met.** Any join row with `law_met: false` voids its seed (TUNED pools are not expected to reach
  M = 0; such joins are never pooled with law-meeting ones).

## 4. Labels (the D3 / 5a form; margin per stream)

Margin = min(0.10, 10% of the born pool's MC_Z), per stream, computed from the pilot's BORN reads
alone and committed, with its own sha, before any pilot COIN or NOCOIN value is opened.
Cells: 2 streams x 2 marks (512, 1,024) = 4. Multiplicity (C+D fold b, chosen): a HARM label uses a
one-sided alpha of 0.025/4 per cell (Bonferroni), so its bound is the 1 - 0.025/4 one-sided bound;
NO-HARM uses the 97.5% bounds and must hold in all four cells (an intersection, no correction needed).
- **HARM**: upper bound (at 0.025/4) < -margin.
- **NO-HARM**: lower bound > -margin.
- **LOSS WITHIN MARGIN**: mean < 0 but neither bound crosses.
- **NOT SHOWN**: otherwise (underpowered: INCONCLUSIVE, never a null, P8 amendment).
Both streams and both co-primary marks are labelled. Re-pointing "costs nothing to dose 1,024" needs
NO-HARM on both streams at both marks. Any HARM is reported to Luan: under decision 2 a retention cost of
re-pointing is Luan's trade.

## 5. Sizing and seeds

- Pilot: 4 fresh dev seeds (to claim via the coordinator), all three arms. It fixes the margins and the
  paired SD and checks the instrument. It is never counted.
- Confirmatory: n from the pilot SD for power 0.8 for NO-HARM at a TRUE DIFFERENCE OF 0 (one-sided
  0.025, margin as above), per stream at N = 1,024, the larger n wins; the cap is set by D with the pilot.
  A block of n fresh seeds is claimed before the run. COIN and NOCOIN only.
- n is sized at 1,024 only. The co-primary at 512 is unsized: it may read NOT SHOWN, which is never a
  null.
- Cost: no teaching, no grown unit. About 768 joins and 6 reads x 5 gains x 2 streams per arm and seed;
  the join itself is milliseconds after the incremental compile, so the reads dominate (to be timed on
  the pilot).

## 6. What it can and cannot say

- Seed-law joiners are not grown units and may fire differently. This read shows what re-pointing does
  at dose; the bystander read of (b) covers grown units at the contrast's small dose.
- It reads MC on E1's synthetic streams, not a posed problem's answers (no posed read REACHES ANSWERS
  yet: answers re-read, PR 31 67c7eac2).
- It says nothing about the mean-weight drift from AMENDMENT 1's sign forcing beyond 1,024 (owed ruling).

## 7. Build points (after C+D sign)

`feed_readout`: a dose driver over `pool_cell`'s streams with a frozen born readout (5a refits; this
does not), the mark loop, the PLANT-FLIP subclass in tests only, and a reader that applies section 4.
Reds: exact-zero NOCOIN (and a planted one-entry re-point that breaks it), plant fires, law_met refusal.
