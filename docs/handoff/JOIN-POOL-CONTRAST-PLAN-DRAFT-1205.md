# Join contrast rung 5a: pool level, on continuous streams. Plan DRAFT r1 (2026-12-05)

Status: DRAFT for reviewers C and D, and for the D3 thread to read. Nothing runs until the plan is read and the dev
seeds are claimed on the board through the coordinator. UNCERTIFIED.

Source: the C+D decision of 2026-12-05 11:33Z, item 5a (JOIN-CONTRAST-PREREG-DRAFT-1205.md, "DECIDED ... no JOIN vs
FEED on one-turn posed problems"). That decision bars the posed one-turn route: a joined unit's recurrent synapses
never deliver inside a posed read. This rung asks the question where they do deliver, on a continuous stream into
THE reservoir's own kind of pool.

## 1. Question and what it can and cannot say

When m units JOIN the brain's reservoir pool by the pool's own join law, does the pool's memory capacity on a
continuous stream change, and is anything harmed, compared with:
- the unchanged pool (baseline), and
- a pool BORN at the larger size (the width control)?

It can report a capacity difference, and it gates on harm. It cannot by itself license the live join as a benefit
(C+D item 5a). The live join stays unwired; the first live join is Luan's own yes.

"Feed-only" on a continuous stream IS the unchanged pool. Fed units get no wake-tick feed, so a FEED arm here would be
the baseline under another name. The contrast is therefore two treatments plus a baseline.

## 2. Pools (all throwaway; the brain's own pool is never an arm)

Every pool comes from the brain's reservoir factory: `make_reservoir(seed)`, PD_POOL_CONFIG (N = 256, k = 8,
w = 0.25, g = 4), constant threshold 1.0. D3 ruled at 11:15Z that the constant stays; its ext-only twin is not used
here.
- **BASE**: `make_reservoir(seed)`, unchanged, N = 256.
- **JOIN**: the same pool, then m joins applied in order by `KernelLsmPool.join(sign_i, join_seed_i, row_i)`. Each
  row is drawn on the pool as it stands (the coin 2/(N+1) moves sign-matched entries to the new unit, which takes k
  synapses of its own). Signs follow G3's batch shape, the last of every 9 inhibitory (`pilot_unit_sign`).
  join_seed_i is keyed by (seed, i). Encoder rows use the seed law, `w_in(recording_seed, 256 + m)[256 + i]`
  (prefix-stable), so JOIN and BORN-LARGE share rows 0..255+m bit for bit.
- **BORN-LARGE**: a pool drawn at n = 256 + m by the same factory law (`_lsm_draw(realization seed, 256 + m, k, w)`,
  `w_in(recording_seed, 256 + m)`). It has the same encoder rows as JOIN. Only the recurrent wiring differs: born
  draw vs join retargeting.
- **Secondary arm (named now, run only if a grown population exists): JOIN-C.** As JOIN, but with option (c) rows
  (`inherited_encoder_row`) from real grown units, e.g. attempt 4's c1d units read from their birth rows. If no such
  population exists, JOIN-C is not run, and nothing is said about it.

m: **32** (one scale point, 12.5% of N). It is the P8 scale axis: a null owes ONE 10x retest at m = 320 before any
deletion proposal. The value is the builder's choice; the reviewers may move it.

## 3. Streams and measures (D3's E1 harness, unchanged)

`docs/handoff/d3/e1_run.py` (PR 34) streams and capacity function, imported or copied by name with its sha recorded:
- **rank1** and **multi**: probe_a3's law on the pool's encoder, 600 ticks, one pool tick per input.
- **wake**: the brain's default wake percepts, recorded from a throwaway brain, 600 percepts, targets = the first 4
  principal components fitted on the training half.

Measures per (stream, seed, arm):
- **MC**: ridge readout over the arm's whole raster, delays 1..5, train first half / test second half, ridge 1e-2,
  summed r^2.
- **MC-born**: the same readout over units 0..255 only (BASE's units), for JOIN and BORN-LARGE.
- **Firing rate**: mean spikes per unit per tick, and the fraction of silent units.

## 4. Contrasts and decision rule (paired by seed)

- **H (harm gate, primary): JOIN-born vs BASE, on MC-born.** Joining must not degrade the born units' memory: JOIN's
  MC-born is non-inferior to BASE's MC at margin **0.10** (D3's wake margin, reused; the builder's choice). It is
  read on every stream, and a loss on any stream fails the gate. A rate guard rides with it: JOIN's mean rate within
  x0.5..x2 of BASE's, and no rise in silent units above 10 points.
- **C1 (report): JOIN vs BASE, on MC.** The capacity difference from adding m units by join.
- **C2 (report): JOIN vs BORN-LARGE, on MC.** Is a joined unit as good as a born one? JOIN below BORN-LARGE by more
  than 0.10 reads "join wiring costs capacity vs birth".
- Readings: H fails -> **HARM** (the join as designed degrades the pool; the live join stays unwired and the join law
  goes back to the debate). H holds -> C1 and C2 are reported with CIs. No outcome here licenses the live join as a
  benefit (item 1).
- P8: a powered null on C1 (no capacity difference) writes a NULL-RECORD with axis m and owes the m = 320 retest. An
  unpowered read is INCONCLUSIVE.

## 5. Seeds and sizing

- **Pilot**: 4 dev seeds (to be claimed; proposed from a free dev range, named by the coordinator). It gives the SD of
  the paired H and C1 differences per stream. Nothing is decided on it.
- **Sizing (P1)**: a one-sided non-inferiority paired t at alpha .05 / power .8 on H, with margin 0.10 and the pilot SD,
  corrected over the three streams (Bonferroni, 0.05/3). The count is written as a dated line before the
  confirmatory block is claimed. If the count exceeds a cap of 106 seeds (D3's E1 campaign cap, reused), the read is
  INCONCLUSIVE by design.
- **Determinism**: each cell's raster digest is recorded; two seeds re-run byte-identical before the block.
- Cost: one 600-tick run of a 288-unit pool is CPU seconds; the wake stream needs a throwaway brain per seed
  (~minutes).

## 6. Reds (reachable before the plan freezes)

- A planted harm (JOIN with every retargeted entry's weight zeroed) fails H.
- JOIN with m = 0 equals BASE bit for bit (raster digests).
- BORN-LARGE rows 0..255 of w_in equal BASE's (prefix law); its recurrent draw differs (it is a new realization).
- A join row's digest and unit_crc check pass on every applied join (join.v2).

## 7. Open values for C and D

m = 32; margin 0.10; the rate guard bands; cap 106; JOIN-C's source; whether BORN-LARGE should also be read with its
born units' wiring held equal to BASE (not possible by the factory law: a new realization at a new n). That last
point is disclosed: C2 is "join vs a fresh birth", not "join vs the same pool born bigger".

---

# Rung 5b: posed, on the three-turn i.* family. Text DRAFT r0 (2026-12-05; nothing runs, prerequisites open)

## What the posed path does on a three-turn episode (landing holder's read-only check, relayed 11:41Z)

Checked at F32 9f57c8d3, readout/posed_problem.py `PosedActor._effect` lines 663-772; landing runs the same loop.
- **Pool state is carried across the turns of one episode.** `pool.reset_carriers()` runs once at the start of the
  event (line 684). Then `pool_features(pool, text, feed=feed)` runs per turn, with no reset between turns.
- **Context turns step the pool.** Every turn is one percept, one tick, of that turn's 52-code.
- **The read uses the PROBE turn's features alone.** `features` is overwritten each turn, and the learner sees only
  the last turn's 256-vector. Earlier turns reach the read only through carried pool state.
- **The grown units' feed is recomputed per turn**, not accumulated.
- **What this allows.** On the three-turn i.* family a joined unit's outgoing synapses CAN reach born units at turns 2
  and 3. Fixture: 1 to 62 of 8,192 born cells changed at a second turn, 0 at the first.
- **The effect is shallow, stated now:** at most two ticks of recurrent delivery before the probe read. A null here
  speaks only to a two-tick join, never to the join at depth.

## Problem pair and arms

A = i.S0C1 first (B = i.S0C0 by the A3 written rule). Arms as frozen r2: FEED, JOIN, JOIN-RAND, JOIN-PERM, paired by
seed, A's growth the shared prefix (A1 condition 1), with the A2 feed law and its folds.

## Prerequisites (from others, before any text freezes)

1. **The adapter diagnosing with history** (G3 thread; read by A and B). Today i.S0C1 is refused by the adapter (8
   taught episodes read as 4 texts twice under history=False). The screen's certificate call must then pass
   history_texts as the adapter does, so STATE / STATE+CAPACITY become reachable.
2. **A JOIN-arm reader.** On PR 31 no readout widening exists: the learner sees a 256-vector, and nothing grows a
   neuron's synapse count (finding 2). The "readout widening law" for the rank-coded learner is its own row (C+D item
   6). Until it exists, JOIN on the posed path can only mean pool membership seen through the born 256 features at
   turns 2-3, and that is the only JOIN this rung would measure. Say so in the frozen text.
3. **The certificate's meaning.** If a history-aware read would change the certificate's meaning, a new pinned
   two-turn problem comes under its own amendment instead of i.S0C1.

Nothing is drafted further until prerequisite 1 has a sha, so the screen's call can be written against it.
