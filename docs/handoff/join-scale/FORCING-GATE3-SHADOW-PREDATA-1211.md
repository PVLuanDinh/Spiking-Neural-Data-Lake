# Forcing rule, third gate: shadow-born reference, pre-data r0 (Dec 11)

Drafted on C+D's joint conditions of 07:29Z. **FROZEN: C and D freeze-acked r0 (fd1a4a51) at 07:31Z,
answering both opens as drafted; folds below (section 3 band text, section 4 multi rule).**

**Disclosure first.** This is the **third gate** on this question, after two FAILs:

- Stage 2 (forcing-stage2/RESULT-1211.md, b70c8440) and gate 2 (forcing-gate2/RESULT-1211.md,
  eefabdda) both failed both candidates. C+D signed both FAILs. Neither is re-read, and both stand.
- **The reference changes, for a reason found in the reference itself.** RESIDUAL-DESIGN-NOTE-1211.md
  (62ce454f) gives the desk evidence, and C+D accepted it 07:29Z.
  - The born comparator is one 256-unit sample of the encoder law. On 50413 the born encoder
    row-sum mean is -.125, about 2 SE low.
  - At gain 0.1 the rate is set mostly by the encoder drive.
  - Gate 2's null held born p90 fixed. A two-sample null is .062-.090 at 3,840. Every candidate
    overall gap on the three failing seeds sits inside it, and BASE stays above it at 2,048 and 4,096.
- **DESK-DIAG reading (1) is corrected.** "Real at 2,048 / 4,096" held only against a null that
  treats born p90 as exact.
- **Recorded losing positions:** C's correlation-driven variance mechanism and D's chain-spread
  mechanism. Both were withdrawn on the desk measures: deep-band input variance ratio 1.00-1.01, and
  under MAG_RMS the deep-band variance is about 0.3x born's.
- **Fallback, named as weak:** C's item 5, an overall slack of max(.025, two-sample null), with a
  bar of about .06-.09. It is used only if the shadow cannot be built (section 8), and then by its
  own C+D line.

JOIN_GROWTH_LIMIT stays 1,024. Neither amendment is in effect, joins stay off, the coin stays held,
and each live join is Luan's yes.

## 1. Arms and choice (as gate 2)

- Arms: BASE, MAG_RMS, PRES, as signed at 6217c54f with the 06:49Z folds.
- Choice rule: as gate 2 section 1.
- PRES/BASE max-I out-degree ratio: reported per mark. If it is still rising past 4,096, the choice
  reopens (as signed).

## 2. Shadow units (C+D condition 1)

Per seed, n_max = 3,840 shadow units. The shadow set is the same for every arm.

- **Law: pure born law.**
  - Shadows are unsigned.
  - Each shadow has k = 8 pres drawn from born units 0..255 only.
  - Weights are uniform(-w, w) with w = 0.25.
  - Pre choice uses born's own rule (replacement and self as in the born graph draw, with no self,
    since a shadow is not a born index).
  - Unit kind: pure LIF, the born params.
- **Keys.**
  - Pres and weights come from shadow i's own stream: Python random.Random keyed by the first
    uint64 of numpy SeedSequence([seed, 3, 1, i]). This is the born draw's own generator and row
    call order (k pairs of randrange(256), uniform(-w, w)), which red (iii) needs (build note).
  - Encoder rows are fresh born-law draws, N(0, 1)/8 x 64. They come from their own stream,
    default_rng([seed, 3, 0]).standard_normal((3840, 64)) / 8, in order.
  - Shadows never take joiners' rows: rows 256.. of w_in(recording_seed) are the joiners' draws.
- **Nesting.** Shadows 0..n-1 serve every cell of size n, the same way joiners nest by join order.
  Overall cells use n = the joiner count at the mark (768 / 1,792 / 3,840). A band cell uses n = that
  band's joiner count (the first n shadows).
- **Run.**
  - Shadow pool = the BASE born pool plus the n_max shadow rows appended. Shadows read born spikes
    only.
  - Nothing reads a shadow: no born row or joiner row names a shadow index, and the shadow pool holds
    no joiners.
  - It runs on the same stream and gain as BASE's born raster.
- **Reds (build).**
  - (i) The born raster from the shadow pool is byte-equal to BASE's born raster, per seed, stream
    and gain. Otherwise the seed is VOID.
  - (ii) Every arm's joiner raster is byte-equal with and without the shadow build in the process.
    This is a planted check that the shadow build mutates no shared pool or rng.
  - (iii) The shadow row function, given born's key and indices, reproduces born rows 0..255
    byte-equal. This proves "born law" by construction, not by description.
  - (iv) A shadow's pres all lie in 0..255.
  - (v) Shadow encoder rows are not equal to any w_in(recording_seed) row 256..4,095.

## 3. Gap and slack (C+D condition 2)

- **Gap** = p90(joiners) - p90(shadows at the same n), per seed, stream and gain, for each overall cell
  and each band cell.
- **Overall cells.**
  - slack = max(fixed, two-sample null).
  - Fixed is .05 for rank1 at gain 1.0 and .025 for multi at gain 0.1.
  - The two-sample null is the 97.5th percentile, over 2,000 draws, of p90(n draws) - p90(n draws).
    Both sides are drawn with replacement from that cell's n shadow rates, using
    default_rng([seed, 3, 2, n, stream_idx]).
  - Any overall breach fails the mark.
- **Band cells.** As gate 2's 2a, 2b and 2e: dedup by unit set, the exact Binomial count bound
  c(M_m), and cumulative counting by mark. Each band's slack is max(fixed, two-sample null at n = the
  band size), against the first n shadows. **(Open for C+D:** condition 2 says only that bands "keep
  the count rule". This draft also moves the band reference to shadows, so that one reference serves
  every cell. The alternative keeps gate 2's born-reference band null unchanged.) **Answered 07:31Z
(C+D): bands move to the shadow reference too.** C's line: the two-sample band null is wider than
gate 2's because it is the honest null (both sides are samples of the same law), not a relaxed one.
- **Quantiles:** numpy.quantile, method "linear", as gate 2's 2d.
- **Order guard (gate 2's two phases).**
  - Phase 1 does the following, then writes null-summary.json with each file's sha256:
    - builds every arm's structure;
    - runs BASE's born raster and the shadow raster;
    - computes every overall and band bar and M_m / c(M_m);
    - writes null-<seed>.json with the shadow-rate sha256 and its sha256.
  - Phase 2 refuses to start without the summary. It checks the structure and shadow-rate digests
    against phase 1 before it runs any candidate raster. Shadows are reference, not candidate, so
    they belong to phase 1.

## 4. Controls (C+D condition 3)

- **BASE must FAIL vs the shadow** at one mark or more on rank1 gain 1.0 (as gate 2's instrument
  rule), else VOID. Multi's BASE result is reported beside. **Answered 07:31Z (C+D): rank1 at gain
  1.0 only.** The multi cell keeps the rule gate 2 ran under (D's r1 fold, signed by both): gated for
  every candidate wherever born p90 < 0.95 on every seed, whatever BASE does. An older wording that
  gates multi only where BASE fails it is not adopted.
- **x3 plant:** each candidate's joiner rows x3, on the plant seed, must FAIL at 1,024 under the same
  rule, against the plant seed's own shadows, on both streams. Otherwise that candidate is VOID.
- **48487 anchor:** BASE reproduces the signed drift file's gain 1.0 born-reference gaps within 1e-9,
  else VOID. Its shadow-reference gaps are reported beside.
- **Fresh seeds:** 8 gated + 1 plant, claimed by the coordinator.
- **Kept reds:** Dale, law, MAG_RMS bound (refusal), born rows byte-equal, coin-off top eigenvalue =
  born (block lower triangular; PRES diagonal = autapse weights). Shadows touch none of these: they
  sit in a separate reference pool.
- **Laws named:** this line amends no growth law. It changes the gate's reference only.

## 5. Everything else as gate 2

Marks (1,024 / 2,048 / 4,096), gains, merged bands (20+ joiners, fixed merge), multi gated wherever
born p90 < 0.95 on every seed, lift_to, and the choice rule all stay as gate 2.

## 6. Report-only

- **Born-reference gaps beside every shadow gap.** These are gate 2's measure, kept so the change of
  reference is visible per cell.
- **Shadow p90 - born p90** per seed, stream and n. This is the born sample's own error, the quantity
  the change rests on.
- **Encoder row-sum mean** for born, joiners and shadows, per seed.
- Depth-0 anchor vs its null; overshoot side; PRES/BASE max-I ratio; autapses per arm; the overall
  drift cut.

## 7. Recorded with this line (C+D)

- **Depth is a scale fact a later row must own.** The longest chain grows about +14 per doubling:
  29 / 43 / 59 at 1,024 / 2,048 / 4,096. Carried on, that is about 170 at 10^6 and about 310 at
  10^9.
- **A lift is bound to the largest passing mark.** Past 4,096 needs its own rung, and the "older
  generation" question that a joiner-to-joiner cap would raise at 10^6+ is answered there.
- **D3 adaptive threshold:** a report-only cell in the owed ≥2,560-unit D3/D2 campaign. No new line.

## 8. Build (after freeze)

- Add shadow_rows(seed, n) and shadow_pool(snap, seed) to feed_readout, plus reds (i)-(v).
- Point the two-sample bars and the gate-2 reading at the shadow reference.
- Driver: gate3_read.py, on the gate-2 two-phase layout, with its sha recorded in the result.
- Fallback: if red (iii) cannot be met, because born's draw is not reproducible as a row function,
  stop and report. The fallback line (item 5) then goes to C+D as its own line.
