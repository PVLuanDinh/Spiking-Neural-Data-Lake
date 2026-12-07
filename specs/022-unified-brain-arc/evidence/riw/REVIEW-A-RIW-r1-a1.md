# REVIEW A confirm pass, PREREG-RIW r1 DRAFT a1 (read-only; nothing run)

**FIX FIRST: two blocking items remain.** Both are one-line fixes. A1, A2 and A3 are resolved. A4 and A5 are partly
resolved, and each leaves one blocking gap.

## My blocking items against the changed lines

- **A1 (input map): RESOLVED.** s2 defines one input law for every cell and solves c per seed and per width on the
  learner speakers to the 64-wide mean square. INPUT-ONLY is now the pool's own u. The s4 scale pair is reported
  only, which is adequate.
- **A2 (outcomes): RESOLVED.** The outcome table, the both-pass rule for the engine claim, the pick among several
  passing cells, and the POOL-FF VOID rule are all present. I checked the POOL-FF build in the code: the `front_end`
  form differs from `carried` only by the `lesion()` at the window-0 boundary (`_at_boundary`), so it removes
  recurrence and nothing else.
- **A3 (attribution power): RESOLVED.** DELTA_ATTR, its own power, and INCONCLUSIVE when its mde exceeds DELTA_ATTR
  are all in place.
- **A4 (sample size): PARTLY RESOLVED, one blocking gap left (item 1).** Resolved: freeze before the pilot, the n0
  grid, 20,000 draws, seed 9605, the max-SD rule, the false-positive guard, seed cap 9699, and pilot means not read.
- **A5 (planted reds): PARTLY RESOLVED, one blocking gap left (item 2).** The graded leak and the fan-in check are
  numeric and fit for purpose.

## Items

1. **BLOCKING: there is no efficacy stopping boundary (P1 amendment item 2).** s6 names the looks and a futility
   rule, but never says when the campaign stops for success. Three questions are open. Does it stop when any family
   cell's P_c crosses? When every cell is decided? What if P crosses at a look but A_c is still undecided? As written,
   seeds can be added until A "looks right", which is the unregistered-look failure P1 voids.
   *Fix:* "Stop at the first look where every family cell is decided on BOTH P_c (crossed, or futile) and A_c
   (crossed, or LB <= 0 with mde <= DELTA_ATTR); otherwise continue to 3 n0; whatever is undecided at the cap is
   INCONCLUSIVE." Also state that futility is taken only at a look whose mde is at or below the claimed effect. The
   simulation should report P(INCONCLUSIVE) per contrast.

2. **BLOCKING: the IDENTITY fire condition is set so it can fire for the wrong reason or not fire on a correct
   instrument.** Two problems:
   - **Scale.** The orthonormal re-embedding keeps ||u||, but the probe's L4 is N(0, 1/(4N)). The stub's L4
     pre-activation variance therefore shrinks by N_IN/N (32x at (64, 2048)), so the stub reads worse than
     INPUT-ONLY because of the tanh regime, not because it adds nothing. The red then fires trivially.
   - **Noise.** After rescaling, a true identity has a paired difference near 0, with seed noise around 0.02 (r5's
     PROJ-AA noise floor, SD 0.0196). That makes "point estimate < 0.01 on EVERY one of 5 pilot seeds" fail roughly
     70% of the time on a correct instrument (about 0.3 per seed of exceeding 0.01). The row would stop spuriously,
     or be read after data.
   *Fix:* multiply the re-embedded u by sqrt(N / N_IN) where N >= N_IN. Fire on the pilot MEAN: the mean of the
   stub's P-difference over the 5 pilot seeds is < DELTA_POOL / 2 (or its upper bound at the design alpha is
   < DELTA_POOL).

3. **ADVISORY: seed 9599 is seen before the freeze.** Calibrating the leak amplitude needs RS from the pool and
   input arms on 9599, and s10's timing runs score every arm there. Have the harness write only the stub's gain and
   `seconds` for 9599, never POOL, INPUT-ONLY or POOL-FF RS.

4. **ADVISORY: s10's N 2048 -> 1024 switch.** It is triggered by timing alone, which is acceptable. Write that the
   switch also moves the LIN-EXP cells, the NULL-RECORD's N, and the 10x re-test axis base (10x of 1024 is 10,240).

5. **ADVISORY: the effect DELTA_POOL + 0.02 is still unjustified.** One line suffices, for example "the smallest gain
   at which the pass bar is reached with power .8".

The folds add no other new blocking problem. LIN-EXP is descriptive only. The `drive` change in s7 is stated
bit-identical with a reason, and DEFAULT IDENTITY on the parent's crc32 values covers it.
