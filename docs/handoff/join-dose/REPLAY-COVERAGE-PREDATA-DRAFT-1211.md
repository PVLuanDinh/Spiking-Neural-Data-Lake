# Replay-coverage read: pre-data text, r2 (2026-12-11, C+D ruling ~01:34Z; for their signature)

r2 changes (C+D ruling on the uncounted pilot, PR 31 9f655c45; written before any confirmatory seed):
1. The primary stays COIN-REFIT(f) - NOCOIN-FROZEN, but only at f in {1.0, 0.9}: 4 cells, HARM at
   one-sided 0.025/4, NO-HARM at 0.025; f* is read from these two. The join-only contrast
   COIN-REFIT(f) - NOCOIN-REFIT(f) and the separator NOCOIN-REFIT(f) - NOCOIN-FROZEN are co-reported
   at every f.
2. f 0.5 / 0.25 / 0.1 are report-only, still run on every confirmatory seed. Timing, disclosed: this
   change came after the uncounted pilot and before any confirmatory data, because those cells are set
   by the feature count (at most 150 training rows against 257 features), not by the join.
3. Dev finding, D's wording (not a signed live rule): "A refit after a join must have more training
   rows than readout features (with this ridge). Below that, a partial refit loses more than keeping
   the frozen readout, join or not (dev pilot on 4 seeds here, re-read on the confirmatory seeds at
   f 0.5 to 0.1, report-only). Otherwise the readout stays frozen." It replaces the r1 "0.86" wording.
4. Sizing on the f 0.9 cell, upper 80% pilot SD, larger stream wins (replaces r1's f 0.5): rank1 sd
   0.0293 -> n 47; multi sd 0.0240 -> n 9; n = 47 (under cap 64; plain SD 17 / 3).
5. HALFPERM moves to the confirmatory seeds: at f 1.0 it must read HARM against NOCOIN-FROZEN on both
   streams, or the whole read is VOID. Reason, named: on the pilot, rank1's HALFPERM read only "LOSS
   BEYOND MARGIN, NOT SHOWN" at 4 seeds (multi HARM).

r1 (signed 82bf6d31) follows; where r2 above differs, r2 governs.

# r1 text

r1 folds C+D's six conditions of 2026-12-11 ~01:29Z on r0 (ce695c22). Part (A) accepted as drafted.

Asked for by the coordinator (2026-12-11 ~01:28Z) after the signed refit-recovery read (PR 31
96ba975e / e70c6913), whose open question for live use is replay coverage: does sleep hold enough of
each readout's training data to refit it? Dev-only measurement plus a desk inventory; no live brain, no
lake write. The live coin stays OFF (REPOINT_RULE). Nothing is built or run before C+D sign and seeds
are claimed.

## 0. Who already owns what (checked first)

- **R2 / T103 owns replay itself** (PLAN-FINAL:1208-1226; pre-registration
  specs/022-unified-brain-arc/evidence/r2-typed-replay-hydration.md). It hydrates bounded sleep replay
  from typed lake records (event identity, cursor, recency/uniform baseline). Its inventory (section 1)
  already names two stores: the interaction learner's ring (saved whole in `interaction_learner.json`)
  and the grower's `(percept, category)` buffer, `buffer_cap` 1000, process-local, not in the lake;
  "no percept or transition record exists in the lake" (r2 section 1 item 8). It does NOT measure how
  much training data a refit after a reservoir join needs. This read takes no part of R2's build; it
  measures a requirement R2 would have to meet before any live join with the coin.
- **R3 / T104** reads replay's contribution to learning, not refit sufficiency.
- **GAP4** holds the posed problems' episode grid (the posed readers' teaching data).
- **Journal piece 2** keeps the journal out of memory; it changes where events live, not how many.
- **"R2" in the join notes** ("joins stay off until readout widening (R2)") is the readout-widening
  row, a different R2. This text says "readout widening" for it.
No existing row owns "coverage needed for a refit after a join". This read fills that gap and cites R2
for everything about how replay is held.

## 1. Questions

- **(A, desk)** For each fitted readout of `Brain.reservoir` (feed_readout.RESERVOIR_READ_SITES, 21
  sites), what training data does a sleep refit have today: where it lives, how much, bounded by what?
- **(B, dev)** On the dose read's pools, what fraction f of a readout's training half must a refit see
  to win the coin's loss back to within the margin?

## 2. Part A: inventory (no run)

One row per RESERVOIR_READ_SITES entry that fits weights: (site, readout kind, training data source,
retained across a sleep or restart yes/no, bound (ring size / buffer_cap / episode grid), refit path
exists yes/no, owner). Read from code at a named commit; "unknown" is allowed, by name. Recorded as a
table in this read's record; no code change.

## 3. Part B: coverage curve (dev seeds)

- Pools, joins, arms, streams, gains and seeds law as the dose read (DOSE-READ r1 + pre-confirmatory
  line) at the 1,024 mark only.
- **Refit at coverage f:** Z's ridge refit (E1 law) on the LAST round(f x 299) rows of the training
  half (R2's recency baseline), scored on the full held-out half. f in {1.0, 0.9, 0.5, 0.25, 0.1}
  (0.9 added, fold 1). Born lines only.
- **Primary contrast:** COIN-REFIT(f) - NOCOIN-FROZEN (the memory the brain would hold with no join and
  no refit), per stream and f: 10 cells. Labels: the pre-confirmatory line item 3 rule, with HARM's
  one-sided alpha 0.025/10 (Bonferroni over 10 cells, fold 1) and NO-HARM at 0.025 per cell.
- **Separator (report):** NOCOIN-REFIT(f) - NOCOIN-FROZEN, the cost of refitting from less data with
  no join at all. At f < 0.86 the refit has fewer rows than features (257), so it loses for data
  reasons alone; this column says how much.
- **Join-only contrast (report, fold 4):** COIN-REFIT(f) - NOCOIN-REFIT(f) at each f.
- **Coverage threshold f* (fold 3):** the smallest tested f such that every tested f at or above it
  reads NO-HARM on both streams. If none: "no tested coverage
  recovers", never extrapolated. f* is a dev number for this pool and these streams, not a live bound.
- Report: recovered fraction at each f (as the refit read: exclusions by name, minimum, count below
  0.5), and the input gain 1.0 cell beside, report-only.
- Margins: the dose read's, sha 8914df0f.

## 4. Checks (seed VOID by name, or the read is not run)

- f = 1.0 reproduces the refit read's COIN-REFIT exactly (same raster, same rows).
- NOCOIN-REFIT(1.0) equals the born MC exactly.
- Monotone plant: HALFPERM (the refit read's) at f = 1.0 reads HARM against NOCOIN-FROZEN on both
  streams.
- A row-subset red: refitting on rows from the held-out half is refused (no test leakage).

## 5. Pilot, sizing, seeds

Pilot 4 fresh dev seeds, never counted. Confirmatory n is sized at f = 0.5, fixed now (fold 2), on the
upper 80% pilot SD of that cell's primary contrast, larger stream wins, floor 8, cap 64 (above 64 goes back to D). Cost: one
1,024 mark, four refits per cell, under a minute per seed.

## 6. What it cannot say

- f* is bound by this fit's 299 training rows, 257 features and ridge 1e-2: a count for E1 on this
  pool, never a live coverage rule (fold 5).
- E1's streams are stationary, so this read tests the AMOUNT of training data, not its recency. A
  recent-only buffer on non-stationary input is not covered (fold 6).

- Real coverage on the live brain: the lake holds no percept or transition record (R2 section 1); the
  ring and buffer are process-local. Part A says what exists; whether it is enough for a given site
  needs that site's own f*.
- Posed answers (none REACHES ANSWERS today), grown joiners, other readouts on the same lines.
- The overfit regime of every refit here (fewer rows than features below f 0.86) makes f* specific to
  E1's ridge (1e-2); a stronger ridge could move it (report, not tuned).
