# Forcing rule, second gate: pre-data r1 (Dec 11)

r0 freeze-acked by C; D blocked on multiplicity; C and D agreed the fix (07:01Z), folded here as
sections 2a-2d. **FROZEN: D freeze-acked r1 at eb244b00 (07:02Z) with one change, folded in 2e; C acked
r1's content.**

**Disclosure first.** This line changes the band rule **after a FAIL**: stage 2 (forcing-stage2/
RESULT-1211.md, b70c8440; C+D signed 06:59Z) failed both candidates, mostly on multi gain 0.1 in
shallow bands of 20-40 joiners against a fixed 0.025, including depth 0 bands whose rows are the
same as BASE's. The fixed band slacks were not calibrated to band p90 noise at those sizes (stage 1's
small-band null showed noise of that size). That FAIL stands and is not re-read. This line is a
second gate on **fresh seeds**, with each band's slack set **by rule from a null, never hand-picked**.
JOIN_GROWTH_LIMIT stays 1,024, neither amendment is in effect, joins stay off, the coin stays held,
and each live join is Luan's yes.

## 1. Arms and choice (as stage 2)

- Arms on every seed: BASE, MAG_RMS, PRES (amendments as signed at 6217c54f, with the 06:49Z folds).
- Choice: one passes -> it is chosen; neither -> back to C+D; both -> PRES only because G3's owner
  signed B before the read (06:49Z); then fewer laws (PRES 1, MAG_RMS 2), then smaller |G| at 4,096.
- **Reported risk:** PRES's max I out-degree ratio to BASE rose with N in stage 2 (3.74 / 3.99 / 4.23
  at 1,024 / 2,048 / 4,096). It is reported per mark again; a ratio still rising past 4,096 reopens
  the choice (as signed).

## 2. Band slack, by rule (both streams; D: rank1's 0.05 was uncalibrated too)

For each seed, gated stream/gain (rank1 at 1.0, multi at 0.1) and band size n:

- **null(seed, stream, gain, n)** = the 97.5th percentile, over 2,000 draws, of p90(sample) - p90(born),
  where a sample is n born rates drawn **with replacement** from that seed's 256 born units (BASE pool,
  that stream and gain). With replacement so any n is defined (bands can exceed 256 joiners); rng
  numpy default_rng([seed, 2, n, 0 for rank1 / 1 for multi]).
- **band slack** = max(fixed slack, null(seed, stream, gain, n)), with fixed slack 0.05 (rank1), 0.025
  (multi).
- **Order (no candidate value opened first):** per seed, the run builds every arm's structure (pres
  and weights, hence band sizes, are structure, not values), runs BASE's born raster, computes the
  null for every band size that occurs in any arm and mark, writes `null-<seed>.json` and its sha256,
  and only then runs any candidate raster. Born rates are byte-equal across arms (coin off), which the
  run checks per seed (else that seed is VOID).

## 2a. Count rule (D's option b, C agrees)

Each band cell is still judged at its 97.5% null slack. An arm **fails the band gate only if its
breach count B exceeds c(M)**, the exact 97.5% upper bound of Binomial(M, 0.025): the smallest c with
P(X <= c) >= 0.975, computed exactly (scipy.stats.binom.ppf, checked against binom.cdf at c and c-1).
Expected M is about 100-120 (8 seeds x 2 streams x up to 7 distinct cells); the table, printed now:

| M | 60-64 | 68-88 | 92-112 | 116-124 |
|---|---|---|---|---|
| c(M) | 4 | 5 | 6 | 7 |

(exact per M: 60 4, 64 4, 68 5, 72 5, 76 5, 80 5, 84 5, 88 5, 92 6, 96 6, 100 6, 104 6, 108 6, 112 6,
116 7, 120 7, 124 7). The arm's own M and c(M) are computed exactly at run time and printed in the
null file before any candidate raster.

## 2b. M, deduplicated (C)

M = the number of **distinct (seed, stream, band unit set) cells** for that arm. With the coin off,
joiners never feed earlier units and bands 0-7 hold the same units at every mark, so such a cell is
counted once across marks (and a repeated breach of it counts once); only the 8+ band (and a merged
band that reaches it) changes with N and counts per mark. M is fixed from each arm's band structure
(structure, not values) in the null step, before any candidate raster; BASE's M is printed beside.

## 2e. Counting by mark, cumulatively (D, 07:02Z)

Each deduplicated band cell is assigned to the **first mark where it exists** (bands 0-7 at 1,024;
each mark's 8+ cells at that mark). Mark m passes for an arm if it has no overall breach and
**B_m <= c(M_m)**, where M_m = the number of that arm's cells assigned to marks up to m (all seeds and
gated streams), and B_m = the breaches among them. Each M_m and c(M_m) is written into the null
summary before any candidate raster. This nests like lift_to; 4,096 sees the whole read.

**Two phases** so M_m spans all seeds before any candidate value: phase 1 (`--null`) builds every
arm's structure on every seed, runs BASE's born rasters, computes the nulls and writes
`null-<seed>.json`; then `null-summary.json` (M_m and c(M_m) per arm and mark, with each null file's
sha256) is written. Phase 2 refuses to start without the summary, rebuilds the structures, checks
their cell digests against phase 1, and only then runs candidate rasters.

## 2c. Disclosures (C+D)

- Within a band, joiner rates are correlated through shared inputs, so their true p90 spread is wider
  than the independent-sample null; and cells within a seed share inputs, so the breach-count variance
  is wider than binomial. Both err toward FAIL.
- The null holds born p90 fixed (it resamples only the band side), slightly too narrow: errs toward
  FAIL.

## 2d. Quantile method

The gate's p90 and the null's p90 both use numpy.quantile with its default method "linear" (numpy
2.5.5 on the run host), named here and checked in a red.

## 3. Overall cells (unchanged fixed slacks)

The overall cell per stream keeps the fixed slack: joiner p90 <= born p90 + 0.05 (rank1) and + 0.025
(multi), so a whole-population shift like seed 50402's still fails. **Any overall breach fails the
mark** (no count rule for overall cells).

A mark passes for an arm as in 2e. lift_to: the largest mark with every mark up to it passing.

## 4. Everything else as stage 2

- Instrument: BASE must FAIL rank1 at one mark or more, else VOID (multi's BASE result reported only).
- Multi gain 0.1 gated for every candidate at every mark where born p90 < 0.95 on every seed.
- x3 plant on each candidate's joiner rows must FAIL at 1,024 on both streams, under the same rule
  (overall cells, or a band count above c(M) with M from the plant seed's structure and nulls from
  its BASE born pool), else that candidate is VOID.
- 48487 anchor: BASE reproduces the signed drift file's gain 1.0 gaps within 1e-9, else VOID.
- Same marks (1,024 / 2,048 / 4,096), gains, cells, merged bands (20+ joiners, fixed merge), lift_to
  (largest mark with every mark up to it passing), born byte-equal checks.
- Fresh seeds: 8 gated + 1 plant.

## 5. Report-only

- Depth 0 rows as a within-arm noise anchor: depth 0 band gap per arm vs its null percentile (rows of
  depth 0 are unchanged by MAG_RMS and nearly so by PRES).
- Overshoot side per cell; PRES/BASE max I out-degree ratio per mark; joiner autapses per arm.
- Beside any verdict: the overall drift cut (stage 2: about 80-90% on both streams, overshoot <= 0.006).

## 6. Dated corrections (06:59Z, written into the amendments file)

- B's sentence "PRES removes most joiner autapses" is wrong: PRES keeps them (95 / 143 / 188 vs
  BASE 85 / 135 / 175 in stage 2): a redrawn self-entry can draw self again from its class.
- The static eigenvalue red's self-weight bound is re-checked on PRES pools (block lower triangular
  under PRES too, since every pre is <= j; diagonal = autapse weights, |w| <= w < the born top).
- **Recorded losing position:** C's position that multi bands keep the fixed 0.025 slack.

## 7. Build

Driver change: the null step and band slacks in stage2_reading (per-band slack read from the null
file), the order guard, the anchor, and reds: a planted wide band passes at its null slack while a
planted shift beyond it fails; the overall cell ignores the null; the null file's sha is recorded
before candidate rasters; born rates byte-equal per seed. Built after C+D freeze this text.
