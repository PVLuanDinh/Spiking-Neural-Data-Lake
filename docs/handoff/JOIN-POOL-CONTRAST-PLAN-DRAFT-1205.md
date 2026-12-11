# Join contrast rung 5a: pool level, on continuous streams. Plan r2 (2026-12-05)

Status: r1 (3dd0e2c) CONFIRMED by reviewers C and D with changes (a)-(g), relayed 16:45Z; r2 folds them. r2 (5c49efb)
CONFIRMED by C and D (16:51Z) with two text fixes, folded below (HARM bound in the D3 form; how C1 is judged powered). Nothing runs
until the fresh dev seeds are claimed on the board through the coordinator; the D3 thread reads the plan. UNCERTIFIED.

Source: the C+D decision of 2026-12-05 11:33Z, item 5a (JOIN-CONTRAST-PREREG-DRAFT-1205.md). That decision bars the
posed one-turn route, because a joined unit's recurrent synapses never deliver inside a posed read. This rung asks
the question where they do deliver: on a continuous stream into THE reservoir's own kind of pool.

## 1. Question and what it can and cannot say

When m units JOIN the brain's reservoir pool by the pool's own join law, is anything harmed, and does the pool's
memory capacity on a continuous stream change? The comparisons are:
- the same units appended with no recurrent synapses (the membership control);
- a pool BORN at the larger size;
- the unchanged pool.

It gates on harm and may report a capacity difference. It cannot by itself license the live join as a benefit (C+D
item 5a). The live join stays unwired, and the first live join is Luan's own yes.

"Feed-only" on a continuous stream IS the unchanged pool, because fed units get no wake-tick feed. So there is no
FEED arm here.

## 2. Pools (all throwaway; the brain's own pool is never an arm)

Every pool comes from the brain's reservoir factory: `make_reservoir(seed)`, PD_POOL_CONFIG (N = 256, k = 8, w = 0.25,
g = 4), with the **constant threshold 1.0**.
- **Expiry (g):** if D3's ext-only twin ships, this read is owed again.
- **BASE:** `make_reservoir(seed)`, unchanged, N = 256.
- **JOIN:** the same pool, then m joins applied in order by `KernelLsmPool.join(sign_i, join_seed_i, row_i)`. Each
  join is drawn on the pool as it stands: the coin 2/(N+1) moves sign-matched entries to the new unit, which takes k
  synapses of its own. Signs follow G3's batch shape (`pilot_unit_sign`: the last of every 9 is inhibitory).
  join_seed_i is keyed by (seed, i). Encoder rows use the seed law, `w_in(recording_seed, 256 + m)[256 + i]`
  (prefix-stable).
- **ISOLATED (a, D):** the same pool with the same m units appended, the same encoder rows and signs, and **no
  recurrent synapses in or out**: no retargeting, the new units' own k entries at weight 0. Each unit is driven only
  by its encoder row and the stream. **JOIN vs ISOLATED is the pool-membership reading.**
- **BORN-LARGE (second control):** a pool drawn at n = 256 + m by the factory law (`_lsm_draw(realization seed,
  256 + m, k, w)`, `w_in(recording_seed, 256 + m)`). Its encoder rows are the same as JOIN's; its recurrent wiring is
  a fresh birth. Disclosed: C3 is "join vs a fresh birth", not "join vs the same pool born bigger" (the factory law
  draws a new realization at a new n).
- **JOIN-C (named, run only if a grown population exists):** JOIN with option (c) rows (`inherited_encoder_row`) from
  real grown units (e.g. the G9 c1d dev check's units, from their birth rows). If no such population exists it is
  not run and nothing is said about it.

**m = 32** (12.5% of N; it stands). It is the P8 scale axis: a powered null owes ONE 10x retest at m = 320 before any
deletion proposal.

## 3. Streams and measures (D3's E1 harness)

`docs/handoff/d3/e1_run.py` (PR 34), with its streams and capacity function imported or copied by name and its sha
recorded.
- **rank1** and **multi:** probe_a3's law on the pool's encoder, 600 ticks, one pool tick per input.
- **wake:** the brain's default wake percepts, recorded from a throwaway brain, with targets = the first 4 principal
  components fitted on the training half. Its length is fixed by the rule in section 5.

Measures per (stream, seed, arm):
- **MC:** ridge readout over the arm's whole raster; delays 1..5; train on the first half, test on the second; ridge
  1e-2; summed r^2.
- **MC-born:** the same readout over units 0..255 only (BASE's units), for JOIN, ISOLATED and BORN-LARGE.
- **Firing rate:** mean spikes per unit per tick, and the fraction of silent units.

## 4. Contrasts and labels (paired by seed)

- **H (harm gate, primary): JOIN's MC-born vs BASE's MC**, per stream, at margin **0.10** (it stands).
  - **HARM** only on a futility stop, or when the one-sided 97.5% upper bound of the difference (JOIN-born - BASE)
    itself is below 0. This is the D3 form C and D signed (fix 1, 16:51Z); r2's earlier "+ 0.10" form is withdrawn.
    The read is fixed-sample, so no futility stop arises.
  - **NO-HARM** when the one-sided 97.5% lower bound of (JOIN-born - BASE) is above -0.10.
  - Otherwise **"NO-HARM NOT SHOWN (powered)"** when the stream was sized, and INCONCLUSIVE when it was not (b).
  - A rate guard rides with H: JOIN's mean rate within x0.5..x2 of BASE's, and silent units up by no more than 10
    points. A guard breach reads HARM.
- **C1 (membership, report): JOIN vs ISOLATED, on MC.** This is what recurrent membership adds beyond the appended
  units' own drive.
- **C2 (report): JOIN vs BASE, on MC.** The capacity difference from adding m units by join.
- **C3 (report): JOIN vs BORN-LARGE, on MC.** JOIN below BORN-LARGE by more than 0.10 reads "join wiring costs
  capacity vs birth".
- **HARM on any stream:** the join as designed degrades the pool. The live join stays unwired and the join law goes
  back to the debate. No outcome here licenses the live join as a benefit.
- **How C1 is judged powered (fix 2, 16:51Z).** Sizing is on H only. So at the final n, C1's minimum detectable
  effect, (t_0.975 + t_0.8) x sd / sqrt(n), is printed and compared with 0.10. C1 reads DIFFERENT when its two-sided
  95% CI excludes 0. Otherwise it reads a powered NULL only when that detectable effect is at most 0.10, and
  INCONCLUSIVE when it is larger (`feed_readout.pool_c1_reading`).
- **P8:** a powered null on C1 writes a NULL-RECORD with axis m and owes the m = 320 retest. An unpowered read is
  INCONCLUSIVE.
- **For the result text (D):** ISOLATED's born units equal BASE's bit for bit (a red, section 6). So the harm gate is
  JOIN's born units against BASE alone.

## 5. Seeds and sizing

- **Pilot:** **4 fresh dev seeds** (f), claimed on the board through the coordinator, not D3's blocks. They give the
  SD of the paired H, C1, C2 and C3 differences per stream. Nothing is decided on the pilot.
- **Sizing (c):** one-sided alpha 0.025 per stream, as D3 used, with no Bonferroni. Each stream is sized so that the
  joint power over the sized streams is 0.8; with S sized streams, per-stream power is 0.8^(1/S). The paired
  non-inferiority n uses margin 0.10 and the pilot SD. Cap: **106 seeds** for the confirmatory block, written as a
  dated line before the block is claimed.
- **The wake stream, decided now (d):** D3 needed 923 seeds at 600 percepts for this margin. So wake runs at
  **4,800 percepts from the start** (D3's long wake read length). On the pilot, any stream (wake included) whose n
  exceeds the cap is declared **report-only before the block is claimed**: it is read, but it is not part of H's
  label or the joint power. If no stream can be sized under the cap, the rung reads **INCONCLUSIVE by design** and
  the block is not claimed.
- **Seed count to claim (f):** 4 pilot seeds now; the confirmatory block (at most 106) only after the pilot's sizing
  line.
- **Determinism:** each cell's raster digest is recorded, and two pilot seeds are re-run byte-identical before the
  block.
- Cost: a 600-tick run of a 288-unit pool takes CPU seconds. Wake at 4,800 percepts needs a throwaway brain per seed:
  D3 reports roughly 6 h for 131 seeds across 4 workers.

## 6. Reds (shown on the pilot seeds before the block)

- **(e) Planted harm:** JOIN with every retargeted entry's weight zeroed, plus the joined units' outgoing weights
  scaled x4, must read HARM (or breach the rate guard) on the pilot seeds. If the planted harm does not fail the gate
  there, the plan goes back to C and D before any block.
- JOIN with m = 0 equals BASE bit for bit (raster digests).
- ISOLATED's born units equal BASE's born units bit for bit (no synapse reaches them).
- BORN-LARGE's w_in rows 0..255 equal BASE's (prefix law); its recurrent draw differs (a new realization).
- Every applied join row passes its digest and unit_crc check (join.v2).

## 7. Values

Stand: m = 32, margin 0.10, cap 106. The builder's choices, open to the reviewers: the rate-guard bands, the planted
harm's form (zeroed retargets + x4 outgoing), and JOIN-C's source.

---

# Rung 5b: DECIDED 2026-12-05 ~16:47Z by reviewers C and D (three rounds, both signed); supersedes the r0 draft

1. **Nothing of 5b is built or pinned now.**
2. **Step 1** is the small c1d population check under G9's name on Luan's machine: seeds 9960 and 9961 (9962-9963
   only if G9 asks), pinned PR 31 21b526d / PR 23 6213f824. The invocation and expected files are in
   docs/handoff/join-contrast-pilot/README.md. The G9/step 4 device thread runs it in the first heavy slot after the
   widening run releases HEAVY-RUN.lock (claimed to about Dec 6 15:00Z), on a scratch home.
3. **If that forms a population**, two fixture-only checks run on a two-turn c1d, a NEW problem id (each item shown for
   two turns, the same text as context and then as probe):
   - (a) **R-RECURRENT-VISIBLE:** born cells are visible at the probe turn.
   - (b) **The repeat does not wreck the read:** report changed cells per item versus plain c1d, and whether
     differently-labelled items become identical at the probe turn. The certificate alone cannot see this (C).
4. **Pinning the two-turn variant** takes a dated amendment that answers the fairness objection. It needs a control
   separating the join from delayed feed, and a win reads only as "recurrence helps at one tick on a held item".
5. **First use** is G9's recurrence legs. The join's membership reading stays rung 5a's JOIN vs ISOLATED. G9 A6/A7, and
   A8's in-pool wiring leg, stay NOT READ until then (the G9 thread wrote this as R1.20, PR 29 9dccd423).

**Recorded for Luan (reviewer D):** after this text, the live join still has no route to a benefit licence.

Background kept from r0 (the landing holder's read-only check, 11:41Z): on the posed path, pool state is carried
across the turns of one episode; context turns step it; and the read uses the probe turn's features alone. So a
joined unit's synapses can reach born units only from the second turn on: at most two ticks on the three-turn i.*
family, one tick on a two-turn item.

## Rung 5a runner (built, not run on any claimed seed)

`feed_readout.pool_arm` (BASE / JOIN / ISOLATED / BORN_LARGE, `planted_harm`), `pool_stream` (E1's rank1/multi law on
each arm's own encoder), `pool_raster`, `pool_cell` (MC, MC-born, rate, silent, raster digest), and `e1_capacity`
(copied by name from PR 34 e1_run.py at 57448fdd, file sha256 2674cd2f...ce02850). Reds in
tests/test_join_pool_contrast.py on fixture brain seed 0: m = 0 equals BASE bit for bit; ISOLATED's born units equal
BASE's; JOIN reaches born units; BORN_LARGE shares only the encoder prefix; the planted harm changes the born units;
an unknown arm refuses. Also built: `wake_stream` (E1's wake recorder at 4,800 percepts, copied by name),
`pool_harm_label` (H with the D3-form bound and the rate guard), `pool_c1_reading` (C1 with its detectable effect)
and `pool_sizing` (per-stream n at 0.025, joint power 0.8, REPORT_ONLY above the cap of 106, INCONCLUSIVE when no
stream fits), each red-tested on constructed rows. Code check on fixture seed 0, multi stream: these are not data and
decide nothing.

## Pilot seed claim (2026-12-05 16:53Z)

Board SEEDS.md **line 72: seeds 48310-48313**, dev pilot only. The coordinator grep-checked them against origin/main
and every claimed, exposed or reserved range; the line flips from PENDING-REVIEW to CLAIMED on C+D's confirm of r2
and C's fixes (9195962). Run commit: this line's commit. Each seed runs `feed_readout.pool_seed_cells(seed)` (m = 32)
in its own process: one result file per seed, a done marker, restart-safe. The pilot decides nothing. Its output is
the per-stream SD of H's difference and the sizing line (`pool_sizing`), sent to the coordinator before any
confirmatory block is asked for. The planted-harm red (e) is read on these seeds.

## D3 author check of the runner (relayed 17:02Z), done before reading any pilot row

- (a) Per-arm streams: SATISFIED. `pool_stream` builds patterns from each arm's own `pool.w_in`
  (prefix-stable `w_in(rec, 256+m)`, same rng `seed*1000+17`), so JOIN/BORN_LARGE are driven
  through their own encoder; `run()` taking no pool is avoided by our own step loop.
- (b) Source pins: `e1_capacity`, the stream law and the wake recorder were copied from PR 34
  `e1_run.py` at 57448fdd (file sha256 2674cd2f...ce02850). PR 34 is now at 72303f687be8
  (000f60ea/493372d5); the only diff is the removed adaptive arm (`_adapt_pool` now refuses).
  Capacity, stream and wake code are unchanged. Our pool-argument step loop is its own copy:
  `pool_raster` source sha256 ee87334a1d80 (e1_capacity 8d1088e2b54a, pool_stream 97131c9d39f9,
  wake_stream 44f7e858734f, all `inspect.getsource` at e7ce2f6d).
- (c) Gains: NOT SATISFIED. E1 runs every stream at GAINS (0.1, 0.3, 1, 3, 10) and its readers
  average MC over them; the 0.10 margin lives on that scale. Our runner drives at gain 1.0 only.
  **The pilot (cc25185c, 48310-48313) ran without (c). Its sizing line (rank1 13, multi 2, wake
  REPORT_ONLY) is WITHDRAWN and not to be read until C+D rule.** Options for C+D: add the five
  gains and average as E1 does (cost x5, ~17 min/seed), or keep gain 1.0 and re-derive the margin
  on the gain-1.0 scale. Builder's recommendation: the five gains, so the margin keeps its E1
  meaning; the re-run would use fresh pilot seeds or the same four (C+D's call).
- (d) Wake 4,800 percepts: as in the plan (WAKE_PERCEPTS).
- Smaller items: wake is recorded once per seed and shared by all arms (yes); pilot ran with
  OMP/OPENBLAS=1 but wrote NO host line (E1 writes `host()` first; owed in the re-run);
  seeds are <= 999,999 (yes); C1 partly measures the 32 extra readout features, which the
  BORN_LARGE arm controls for (disclosed).
- C+D (17:04Z) asked for a red on (a): `test_every_arm_feeds_born_units_bases_drive_bit_for_bit`
  (tests/test_join_pool_contrast.py) checks that JOIN, ISOLATED and BORN_LARGE get BASE's
  targets and BASE's drive on units 0-255 bit for bit, for rank1 and multi. It passes on the
  runner code the pilot used (cc25185c has the same pool_stream). Pairing held in the pilot;
  the red is new.

## Amendment A1 (2026-12-05 17:09Z, pre-confirmatory; C+D decided over two rounds)

**Disclosed: the label rule changed AFTER the pilot (cc25185c) showed the real JOIN arm reading
HARM on multi under the D3 form.** The pilot is not void on streams; it is kept as a gain-1.0
record and sizes nothing. The old planted harm is dropped: its x4 sat on the joined unit's
incoming row, while the plan said outgoing.

1. **Precondition per stream.** C found the gate may be blind to recurrent wiring: BASE MC is
   0.20-0.41 on rank1/multi against maxima of 5 and 20, and delays 1-5 can ride on membrane leak.
   So BASE vs ZERO_REC (BASE with every recurrent weight zeroed) must read HARM under the gate
   (item 3) on the pilot seeds, or that stream is NOT READ for H. Printed beside it are the
   zeroed-recurrence capacity, its detectable effect, and a raw-input readout (the same capacity
   readout on the stream's drive vectors, no pool). These let NOT READ be told apart as "blind to
   wiring" or "too noisy at eight seeds".
2. **Plants, fixed before any run, no tuning on any seed.**
   - (i) Instrument plant: the JOIN raster's born columns (0-255), each permuted in time by a
     seed-keyed draw, at doses 25/50/100% of born columns. The column order is
     default_rng([seed,1,0]) and column c uses default_rng([seed,1,1+c]); doses are nested. At
     100% it must read HARM on every sized stream.
   - (ii) Mechanism ladder: after the 32 joins, zero 12.5/25/50/100% of the recurrent entries into
     units 0-255, by one keyed coin per entry, default_rng([seed,2,0]); doses are nested. 100% must
     read HARM (red); the lower doses report the detection floor.
   - (iii) Every retargeted entry scaled x4/x16/x64 (a cell retargeted twice scales once):
     report-only.
   - One revision at most; a second failure reads INCONCLUSIVE by design. Because HARM now means
     beyond the margin, the precondition and both 100% plants must show a loss larger than the
     margin at pilot n = 8. A stream failing that reads NOT READ, not "plant failed".
3. **Labels, tested in this order** (d = treated - BASE, one-sided bounds at 0.025):
   - rate/silent guard breach = HARM. The guard uses five-gain means of rate and silent fraction
     and applies to JOIN and its plants; ZERO_REC is read on MC alone. Both are the builder's
     choices.
   - upper bound < -margin = HARM.
   - upper bound < 0 and lower bound > -margin = LOSS WITHIN MARGIN. The gate passes and the size
     is reported, but an m = 320 read is OWED before any live-join ask.
   - lower bound > -margin (upper bound not below 0) = NO-HARM.
   - otherwise NOT SHOWN.
4. **Margin per stream** = 10% of BASE's five-gain mean MC on that stream, never looser than 0.10
   on rank1 and multi. It is frozen as numbers from the re-run pilot's BASE arm only and printed
   as a fraction of BASE's MC. Disclosed: D3 used an absolute 0.10 margin on wake. A stream that
   cannot be sized under cap 106 at its margin is report-only; the rung may read INCONCLUSIVE by
   design. The losing option was 0.10 absolute.
5. **n.** Floor 8. Sizing uses the upper 80% confidence bound of the pilot SD,
   sd * sqrt((n-1)/chi2_0.2(n-1)): x1.73 at four seeds, **x1.353 at eight**. n is raised until
   C1's detectable effect (on its own upper-bound SD) is inside the margin on each sized stream;
   if that passes the cap, C1 is INCONCLUSIVE and n stays at H's. The same seeds serve all
   streams. Disclosed: pool_sizing assumes a true difference of zero.
6. **Re-run pilot: seeds 48310-48317.** 48310-48313 are the old pilot; 48314-48317 are fresh
   (SEEDS.md line 73, claimed 17:10Z, board sha256 9b30aaed...0b9b0bc6).
   - Five gains (0.1, 0.3, 1, 3, 10), a fresh pool per gain as in E1.
   - The gain-1.0 cells on 48310-48313 must reproduce the recorded digests; the old rows are kept.
   - Host line first; precondition and plants in the same re-run.
   - The confirmatory block is fresh and comes only after the sizing line.
7. **C3** is report-only, with its interval and detectable effect and no "costs capacity" label.
   BORN_LARGE's swing is printed beside H. Disclosed: C2 compares 288 vs 256 features on about
   295 training rows, and multi JOIN minus ISOLATED was negative on all four seeds at gain 1.0
   (decides nothing).

Runner (feed_readout, this commit):
- pool_arm(arm="ZERO_REC" | plant=("mech", f) | ("scale", x)), permuted_born_columns, pool_cell
  at POOL_GAINS (per-gain lists plus gain means; digest = gain 1.0), raw_input_cell.
- Readings: harm_label, pool_h_reading, pool_permute_reading, pool_margin, sd_upper,
  pool_sizing(sd_h, sd_c1, margins, n_pilot), pool_host, pool_seed_cells (wake recorded once per
  seed, shared).
- Reds in tests/test_join_pool_contrast.py: drive pairing bit for bit, ZERO_REC has no recurrence,
  mech dose 1.0 zeroes every entry into 0-255 and doses are nested, scale is exact, permutation is
  nested and keeps column rates, gain 1.0 = the gain-free raster, label order, margin rule, the
  1.73/1.35 factors, sizing floor/C1 raise/REPORT_ONLY.
- Nothing has run on 48310-48317.

A1 confirmed by C+D 17:15Z (text at 7c150a2a; the five builder choices accepted). Re-run started 17:16Z at
7c150a2a on 48310-48317. Reading fix owed by C+D, made before any row was read (it changes no
recorded row): pool_h_reading now returns the capacity-only label and the guard result separately. The
precondition and plant reds are judged on the capacity label, `harm_from` says MC or guard, and
rate/silent per seed and gain are printed beside the guard, with per-gain breaches marked
(report-only). C's note: rank1's margin may come out near 0.03 and go report-only under the cap;
that is allowed and prompts no margin change after the re-run.

## Confirmatory pre-data line (2026-12-05 17:35Z; C+D confirmed the re-run e89a0731 at 17:31Z)

1. **Sizing as numbers.**
   - n = 43, seeds **48400-48442** (SEEDS.md line 78, claimed 17:32Z; board 78 lines, sha256
     2538162542840ea105ca8c81d0e2ef466c02ba29b6124638b9c86b97cc9e51d0). Pilot seeds 48310-48317
     are excluded.
   - Margins frozen from the re-run pilot's BASE arm: rank1 **0.0224** (0.022427042924816665),
     multi **0.0348** (0.03481107064181281). Both are 10% of BASE's five-gain MC.
2. **Wake is not part of H.** Zeroing recurrence raises wake MC by 0.57, and the raw input (15.8)
   beats the pool (13.97), so the measure reads input passing through, not wiring. Wake is
   **dropped from this run** (not recorded); the re-run pilot's wake cells stay on record.
3. **Floors as measured at eight seeds.**
   - The gate can show a capacity loss beyond 10%.
   - It cannot show wiring damage at the size a 32-unit join makes: zeroing 12.5% of born
     recurrent entries costs 0.018 on rank1 and 0.009 on multi, both inside the margin.
   - On multi, removing half of all recurrent entries into born units costs 0.026, inside 0.035.
     So a NO-HARM on multi cannot exclude a loss of half the recurrent entries.
   - **rank1 carries the gate.**
4. Plant (ii) at 100% and the precondition are the same measurement (identical to the last
   digit: with every entry into units 0-255 zeroed, those units see only their drive, as in
   ZERO_REC), so they count as **one red, not two**.
5. **Expected outcome, stated up front:** NO-HARM at m = 32 is close to foregone. It reads only
   as "32 joins cost less than 10% of capacity on two synthetic streams".
6. **The m = 320 read is owed before any live-join ask, whatever label comes out** (C's rule; the
   stricter one). JOIN and ISOLATED at m = 320 run in this block as report-only cells, to give
   the spread for a later sized read. Paired reads skip them.
   - Timing on fixture seed 0: about 15 s per m = 320 cell over five gains. The full drive-only
     seed costs an estimated 1.5-2 min, so 43 seeds at 4 in parallel take about 20 min, inside
     the 2-hour cloud limit in one launch, restart-safe through per-seed done markers.
7. **H per gain** is printed report-only (`pool_h_by_gain`): on multi, recurrence matters only at
   the three lower gains, so the five-gain mean dilutes the read.
8. **Reading code frozen before the block:**
   - docs/handoff/join-pool-confirm/read.py and feed_readout at this commit.
   - The driver is docs/handoff/join-pool-confirm/one.py; it refuses any seed outside
     48400-48442.
   - On the block, each stream's gate also needs the precondition (ZERO_REC capacity HARM) and
     plant (i) at 100% to read HARM again, else that stream is NOT READ.
   - The labels are A1 item 3's. C1's reading is as in the plan, at n = 43.
- Report-only lead, not this rung's: scaling the retargeted entries raises capacity sharply (+0.7
  at x64, three times BASE on rank1). The pool may be weakly coupled as drawn. This goes to the
  reservoir/criticality row owners.
- **No outcome of this run licenses the live join, which stays Luan's own yes.**

- 17:35Z: C and D both confirmed d11e0c59; confirmatory run launched 17:35Z at d11e0c59.
- **HOLD (C+D, 17:35Z):** the posed learner's readout was measured to read only about a dozen of its
  256 lines, the highest-index silent ones (PR 33 cd4a1ec5,
  docs/handoff/phase-b/widening/RESULT-1205.md). Joined units have the highest indices, so they
  would land in that window by position alone. **Rung 5b, the join deciding block 772000-772063,
  and any posed join contrast are on hold** until a new readout-encoding row decides (drafted in
  another cloud thread). Rung 5a is unaffected: its readout is linear over all units.

## m = 320 sized read, pre-data line DRAFT (2026-12-05 17:55Z; not confirmed, nothing claimed or run)

- **Arms:** the same as rung 5a, with m = 320 throughout. BASE, JOIN, ISOLATED, BORN_LARGE (n =
  576), ZERO_REC, plant (i) on the JOIN raster, and plants (ii)/(iii) on the m = 320 JOIN. Streams
  rank1 and multi only (wake stays out, same reason). `pool_seed_cells(seed, m=320,
  streams=("rank1","multi"))`. Labels as in A1 item 3; the block gate is as in the confirmatory
  line, item 8.
- **Margins:** unchanged and frozen: rank1 0.0224, multi 0.0348. BASE does not depend on m, so
  these are still 10% of BASE's five-gain MC.
- **Sizing input:** the m = 320 report cells of the confirmatory block 48400-48442 (n = 43,
  docs/handoff/join-pool-confirm/). The SD upper 80% bound factor at 43 seeds is 1.109.
  - H SD (JOIN mc_born - BASE, five-gain mean): rank1 0.0370, multi 0.0386.
  - C1 SD (JOIN - ISOLATED): rank1 0.0289, multi 0.0386.
- **Form A, five-gain mean (the A1 rule as it stands):** rank1 37, multi 18, so **n = 37**. C1
  needs no raise. Per-gain H is printed report-only.
- **Form B, per-gain bar (the coordinator's question to C+D):** each of the 10 stream x gain
  cells is a sized H with the stream's margin, at joint power 0.8 (0.8^(1/10) per cell). Per-gain
  SDs at m = 320 run 0.038-0.112, against margins of 0.022-0.035.
  - Uncapped n at the stream margin: rank1 151 / 263 / 387 / 141 / 110 at gains 0.1 / 0.3 / 1 /
    3 / 10; multi 126 / 203 / 159 / 70 / 26.
  - At 10% of each gain's own BASE MC: rank1 191 / 96 / 204 / 407 / 613; multi 217 / 101 / 112 /
    81 / 35.
  - Under cap 106, only multi at gains 3 and 10 can be sized (47, 18), so n = 55. **Every rank1
    gain would be report-only, and rank1 carries the gate.** Form B as a powered NO-HARM is
    infeasible under the cap. Lifting the cap to 387 seeds is about 2.2 h at 4 in parallel: two
    chunked launches, and a cap change.
- **Builder's recommendation, Form A+:**
  - Size by Form A (n = 37).
  - Add a one-sided per-gain HARM bar: if at any gain on a READ stream the upper bound of d is
    below -margin, the stream reads **HARM AT GAIN g** and bars the live-join ask, whatever the
    mean says.
  - A HARM bar needs no power, so it costs no seeds. What it can do: catch a loss like rank1's
    gain-1.0 d -0.031 if it grows past the margin at m = 320. What it can't do: show that no such
    loss exists at any gain (that is Form B's job). Both are disclosed.
  - The ten per-gain bars raise the false-HARM rate, which is the conservative direction for a
    harm gate. That is disclosed too, with no correction.
- **Carried in:** at m = 32, rank1 at gain 1.0 alone read d -0.031 [-0.056, -0.006]. At m = 320
  on the same 43 seeds (report cells), rank1 at gain 1.0 read d -0.013 (SD 0.100).
- **Seeds:** 37 fresh (Form A or A+), plus the claim. The cost estimate is about 2.5 min per seed
  with m = 320 everywhere, so about 25 min at 4 in parallel, one launch. Under Form B, 55 under
  the cap; 387 without it.
- Unchanged: no outcome licenses the live join, which stays Luan's own yes.

## m = 320 sized read, pre-data line r2 (2026-12-05 18:05Z; merged form signed by C and D 17:54Z; replaces the 17:55Z draft)

1. **Seeds:** a fresh block, to be claimed. 48400-48442 are exposed for m = 320 (their m = 320
   report cells sized this line), and 48310-48317 are excluded.
2. **Primary: two co-primaries per stream, both required for NO-HARM** (D's form):
   - (P1) the five-gain mean on the frozen margins, rank1 0.0224 and multi 0.0348;
   - (P2) gain 1.0 alone.
   - A stream reads NO-HARM only if both read NO-HARM. It reads HARM if either reads HARM (or the
     guard breaks). LOSS WITHIN MARGIN on either, with no HARM, gives LOSS WITHIN MARGIN.
     Otherwise NOT SHOWN.
   - Disclosed (C): gain 1.0 was made primary after seeing the m = 32 loss (rank1 gain 1.0, d
     -0.031 [-0.056, -0.006], one of ten report-only cells, so about a one-in-five chance
     finding). The other gains are report-only. C's "gain 1.0 only" is the losing position.
3. **Gain-1.0 margins** = 10% of BASE's gain-1.0 MC, frozen from block 48400-48442's BASE arm:
   rank1 **0.0310** (0.030959471330219375), multi **0.0417** (0.041701867007496916).
4. **Sizing**, from block 48400-48442's m = 320 cells (n 43, upper 80% SD bound x1.109, one-sided
   0.025, cap 106):
   - SD of H: rank1 P1 0.0370, P2 0.0997; multi P1 0.0386, P2 0.0987.
   - **Power is stated for the joint requirement:** all sized reads at once, both streams and both
     reads, at 0.8 joint, i.e. 0.8^(1/S) per read for S sized reads. This treats the reads as
     independent; they are positively correlated, so the joint power is if anything higher.
   - With all four reads sized (S = 4), rank1 P2 needs **165** seeds, past the cap. Under the cap
     rule it is **declared report-only before the claim**. Then S = 3, and n = rank1 P1 42, multi
     P1 20, multi P2 **83**, so **n = 83**.
   - Consequence, stated now: **rank1 cannot read NO-HARM** (P2 not sized), so its best reading is
     NOT SHOWN, while HARM stays readable. Multi can read NO-HARM. The rung may read INCONCLUSIVE
     on rank1 by design.
   - **Option for C+D (not taken without their word): lift the cap to 165**, so S = 4 and both
     streams can read NO-HARM at joint power 0.8. Measured cost on fixture seed 0 is 31 s per
     stream for this cell set, about 65 s per seed, so 165 seeds take about 45 min at 4 in
     parallel (83 seeds about 23 min). Either fits one launch under the 2-hour limit.
   - C1 (JOIN - ISOLATED at m = 320, declared secondary, on the five-gain mean margins): SDs
     rank1 0.0289, multi 0.0386; needs n 18 / 14, inside either n. No raise.
5. **Gates on the block, at gain 1.0 as well as on the mean:** the zero-recurrence precondition
   and plant (i) at 100% must read HARM at gain 1 and on the five-gain mean, else that stream is
   NOT READ.
6. **Arms:** BASE, JOIN (m 320), ISOLATED (m 320), BORN_LARGE (n 576), ZERO_REC and the raw-input
   readout, at the five gains. `pool_seed_cells(seed, m=320, streams=("rank1","multi"),
   report_m=(32,), plants=False)`; plants (ii)/(iii) are dropped from this run.
   - Labels as in A1 item 3. The **rate guard is per gain and binding** (`guard_per_gain=True`).
   - **m = 32 JOIN (and ISOLATED) cells on the same seeds are one pre-registered replication of
     the gain-1.0 loss**, paired by seed: rank1 gain 1.0, m = 32 JOIN mc_born - BASE, read with
     the A1 labels at the gain-1.0 margin.
   - C1 at m = 320 is a declared secondary.
7. **Stated up front:**
   - At 320 joins about nine in ten born entries are re-pointed to joined units, so the arm is "a
     pool mostly rewired through joined units".
   - It has 576 readout features on about 295 training rows, so JOIN vs BASE on total capacity is
     not like for like; JOIN vs ISOLATED is. H stays on mc_born (units 0-255) against BASE.
   - D's note: born capacity at m = 320 moved -0.004 / -0.001 on block 48400-48442, no worse than
     at m = 32.
8. **Expiry:** this read is owed again if D3's twin replaces the constant threshold. No outcome
   licenses the live join, which stays Luan's own yes.

Runner at this commit: `pool_h_reading(m=, gain=, guard_per_gain=)`, `pool_permute_reading(m=,
gain=)`, per-gain plant (i) values (`permute_mc_born_by_gain`), `pool_seed_cells(plants=)`, with a
red (one-gain read, m filter, binding per-gain guard). The driver and frozen reader
(docs/handoff/join-pool-m320/) are written after the claim names the block; nothing runs before
C+D confirm this line and the claim lands.

### Cap escalation for the m = 320 read (2026-12-05 18:00Z, written before the block is claimed; C+D confirmed r2 and said lift, 17:59Z)

- The cap of 106 was a cost bound carried over from D3's campaign. Here the cost is minutes
  (about 65 s per seed).
- It was lifted **after** the sizing showed which read fell outside it: rank1 gain 1.0, which
  needs 165.
- **165 is the cap for this read only.** With S = 4, all four co-primary reads are sized at joint
  power 0.8, so **n = 165**.
- **No further raise** once any seed of the block has run. A stream that still falls short reads
  NOT SHOWN.
- The driver refuses any seed outside the claimed block, and the reader's sha is frozen before the
  run.
- D accepts the margins frozen from the 43-seed BASE arm (no JOIN data used).
- Block claimed 18:06Z: **48500-48664** (165 seeds), SEEDS.md line 86; board 87 lines, sha256
  f1bf01196bae279ed2227e8c678432377c0d44a82b39dc0338db2aeeed4032f9. BLOCK is set in the driver and
  reader at this commit; nothing has run on the block.
