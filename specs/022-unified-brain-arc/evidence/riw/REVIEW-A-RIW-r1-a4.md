# REVIEW A, PREREG-RIW r1 DRAFT a4 (design lens; read-only; nothing run)

**FIX FIRST: 1 blocking item, 4 advisory.**

Checked: the a4 text; `readout/laminar_local_readout.py` (the probe's only width-dependent term is L4, with
W4 ~ N(0, 1/in_dim), drawn first from `s_rs`); `pilot/riw.py` (`np.tile` cut at N);
`out_idcal/tile/selfcheck_9599_64_256.json` (limit null, full data); `out_s1` (no arm RS written for 9599, which
matches s10).

## Is REF a valid width-matched null?

Yes. It keeps the primary decision honest, but the draft's reason for it is wrong.

- At this probe, an exact tile (r = N/N_IN an integer) is **equal in law to INPUT-ONLY**. W4's pre-activation for
  each input u_j sums r iid N(0, 1/(4N)) weights, which is N(0, 1/(4 N_IN)): the same as INPUT-ONLY.
- The sqrt(N/N_IN)-scaled rotation is equal in law to INPUT-ONLY too, because W4 Q stays iid Gaussian.
- So the 9599 readings (tile -0.067, scaled rotation -0.112) cannot come from a width penalty in law. They match the
  variance of the probe's draw: a different in_dim redraws W4 and everything after it from the same `s_rs`. r5's
  noise floor of 0.0196 held the probe fixed (AA shared in_dim), so it never measured that variance.

What REF actually buys is **common random numbers**. POOL and WIDTH-COPY share in_dim, so they share the probe
draw. That is the right reason to adopt REF.

The pool's different feature distribution (sparse, non-negative rates) is exactly what the contrast is meant to
measure, so it is not a defect of the null.

## Does anything let PRIMARY pass for a non-reservoir reason?

Nothing new. Because REF equals INPUT-ONLY in law, PRIMARY's expected value is unchanged, so switching references
after the dev seed gains no expected bias. A random nonlinear expansion can still pass PRIMARY; that is ATTRIBUTION's
job, and it is unchanged.

## Is the (700, 256) asymmetry acceptable?

Yes, as stated in s4: it is tilted against the pool, and a fail there says nothing about the reservoir. Its REF is
also unpaired on the probe draw, so its SD will be the largest. Under the max-over-cells rule, that SD inflates n0 for
all three cells.

## Items

1. **BLOCKING: the IDENTITY red is back to a stub that fires by construction.** An unscaled orthonormal copy shrinks
   L4's pre-activation variance by N_IN/N: 4x at (64, 256) and 32x at the 2048 cells. It is the a1 item 2 defect again,
   and 9599 shows it (-0.057). A handicapped stub reads below REF whether or not the instrument is sound, so the red
   tests nothing (P8 item 1). The scaled rotation is the copy that is equal in law to REF.
   *Fix:* restore the sqrt(N/N_IN) factor for N >= N_IN. Keep the fire rule (pilot mean < DELTA_POOL / 2). This is
   correct paired against WIDTH-COPY, which a4 already does.

2. **ADVISORY (fix before freeze): correct the a4 FINDING paragraph in s2.** "The probe penalises feature width" and
   "biased against any pool wider than its input" are not established. Integer tiling is equal in law to INPUT-ONLY at
   this probe, and n = 1. Restate it as: the cross-width contrast is unpaired on the probe draw; REF pairs it; the 9599
   gaps are consistent with probe-draw variance. Name that variance as a disclosed noise source that the
   SECONDARY contrast (POOL - INPUT-ONLY) carries.

3. **ADVISORY: (700, 2048) tiling is uneven.** 2048 = 2 x 700 + 648, so 648 channels appear 3 times and 52 appear
   twice. That WIDTH-COPY weights channels unequally. *Fix:* disclose it, or weight each copy by sqrt(r / count_j) so
   the law matches INPUT-ONLY.

4. **ADVISORY: the (700, 256) IDENTITY is lossy.** The first 256 rotated coordinates drop information, so that red fires
   by construction. Say so in s5 ("not an instrument test at this cell"), or drop it there. Report SD per cell beside
   the max-over-cells n0 rule, so the unpaired cell's inflation is visible.

5. **ADVISORY: stale lines.** The header still reads "DRAFT a1". s6 says "all 12 runs each", but s2 now counts 15.
   s11 still describes the leak as "built on WIDTH-COPY" while the selfcheck note says "LEAK is built on IDENTITY".
   Align these before the sha freeze.
