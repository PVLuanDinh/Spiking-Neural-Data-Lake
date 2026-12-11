# Forcing rule, second gate: pre-data DRAFT r0 (Dec 11)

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

## 3. Overall cells (unchanged fixed slacks)

The overall cell per stream keeps the fixed slack: joiner p90 <= born p90 + 0.05 (rank1) and + 0.025
(multi), so a whole-population shift like seed 50402's still fails.

## 4. Everything else as stage 2

- Instrument: BASE must FAIL rank1 at one mark or more, else VOID (multi's BASE result reported only).
- Multi gain 0.1 gated for every candidate at every mark where born p90 < 0.95 on every seed.
- x3 plant on each candidate's joiner rows must FAIL at 1,024 on both streams (judged by the same
  band rule, with nulls from the plant seed's BASE born pool), else that candidate is VOID.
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
