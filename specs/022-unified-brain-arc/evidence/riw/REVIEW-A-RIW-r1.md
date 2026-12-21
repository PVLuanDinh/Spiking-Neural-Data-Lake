# REVIEW A, PREREG-RIW r1 DRAFT (lens: design validity, P8 burden). Read-only; nothing run.

**VERDICT: FIX FIRST (5 blocking, 6 advisory).**

Read: the draft; POLICIES P1 amendment, P4d, P8 + amendment, cross-cutting invariants; RESULT-CI-IN-PROJ-1202;
PREREG-CI-IN-AGN.r1-DRAFT; pilot/conf_rs5.py, pilot/agn.py; res-widen-1203 `recurrent_pool.py` (diff on a7b52b6e),
`engine/brain.py::make_reservoir`, `readout/laminar_local_readout.py`.

## Blocking

1. **BLOCKING: the 700-wide input map g is undefined, and the likely reading breaks "same drive in every cell".**
   At N_IN 64, u = clip(c * relu(Px), 0, 1), so u lies in [0, 1] with mean norm 1.73 (conf_rs5 `solve_c`): per-element
   second moment about 3/64. s2 says INPUT-ONLY at 700 is "r5's RAW", which is `xn`, the signed z-scored frame with
   per-element second moment about 1. Fed through a 64-of-700 fan-in with entries N(0,1)/8 and g = 4, per-unit drive SD
   is about 4 against about 0.9 in the 64 cells. That is roughly 4.6x the drive, with signed input against threshold
   1.0. So width IS confounded with drive gain, which is exactly what fixed fan-in was meant to prevent, and the VOID
   rule (s4) will likely fire or push the operating point. Any reading after that invites a gain retune after data.
   *Fix:* define g exactly: u700 = clip(c700 * relu(xn), 0, 1), with c700 solved on the learner speakers so the mean
   per-element second moment equals the 64-cell value (target norm 1.73 * sqrt(700/64)). INPUT-ONLY at 700 is that same
   u700, the pool's own input as R4 defines it. r5's RAW is reported descriptively only. Add r5's R0 pair (SCALE-0.1 /
   SCALE-10 on c700) at the 700 cells on pilot seeds as the operating-range check.

2. **BLOCKING: the decision does not say what each outcome licenses, and the pick among passing cells is open.**
   s4 builds the brain-side widening for any cell that passes PRIMARY, even when ATTRIBUTION credits the gain to
   expansion. Every pool cell has 4N features against 4*N_IN for INPUT-ONLY. The units are random 64-channel subspace
   detectors with a leaky spiking nonlinearity (lambda carries the membrane across frames). So PRIMARY can pass with zero
   contribution from recurrence. A widened pool whose recurrence charges nothing is P3 shape "live but inert" for the
   engine claim. *Fix:* write a 2x2 outcome table: PRIMARY by ATTRIBUTION decides what is built, what is claimed, and
   what is NULL-RECORDed. Tie the engine-claim unblock to both passing (an intersection-union test). Fix now the
   selection rule when several cells pass (for example, the smallest N, then the smallest N_IN, with lower bound >
   DELTA_POOL). State what happens when POOL-FF alone is VOID.

3. **BLOCKING: ATTRIBUTION is unpowered but still decides.** The sample-size plan (s6) targets only the primary
   differences. Yet "lower bound <= 0 -> credited to a random expansion" is a decision on POOL - POOL-FF, so under P8
   amendment item 4 it is INCONCLUSIVE when its mde exceeds the effect. *Fix:* name the attribution effect (for example,
   0.02 RS) and take its SD from the same pilot. Choose n0 so that both contrasts reach power .8 at their alpha. Write
   "mde > effect -> INCONCLUSIVE, not credited to expansion".

4. **BLOCKING: the sample-size procedure can still be shaped after the pilot.** The order in s6 is review -> pilot ->
   freeze, so the pilot's means are visible while the text is still editable. "Simulation picks n0" names no candidate
   grid, draw count, simulation seed, or rule for combining four cells' SDs (max? per cell?). "Futility at the per-look
   efficacy alpha" names no bound; it must be upper bound < DELTA_POOL, per AGN. P1's honesty guard is missing: a
   planted null that keeps FPR, a planted effect that crosses at the stated power, and the probability of INCONCLUSIVE.
   The effect is DELTA_POOL + 0.02 with no stated reason. *Fix:* freeze the full text by sha BEFORE the pilot, with n0
   as a mechanical function of pilot SDs. Name: the grid; the SD rule (the max over cells, or each cell's own);
   100,000 draws and the seed; futility = upper bound < 0.02 at a look whose mde <= effect; and the simulation outputs.
   The pilot harness writes SDs and planted-red outcomes only; means are not printed. Justify 0.04, or power at the
   effect the claim needs.

5. **BLOCKING: the planted reds have no numeric fire condition, and one cannot be built.** The identity stub "padded"
   is impossible at (700, 256), where 700 > 256. "Within the noise floor" and "a wide margin" are not numbers, so
   neither red can be shown to fire (P8 item 1). Padding also changes the probe's L4 pre-activation scale: W4 is
   N(0, 1/in_dim), so zeros shrink it by N_IN/N. A padded stub then tests tanh regime, not "no gain". *Fix:* define one
   stub per cell. Use identity padded and rescaled by sqrt(N/N_IN) where N >= N_IN; at (700, 256) use a fixed random
   orthonormal 256-row projection of u (it must still fail). Fire condition: lower bound of the stub's difference <=
   DELTA_POOL on every pilot seed, at the design alpha. Replace the all-label leak with a GRADED leak: label written
   into a fraction p of recordings, p set so the expected gain is the claimed effect. It must cross at the stated
   power. That checks resolution, not only sensitivity at ceiling.

## Advisory

6. **ADVISORY: a dimension-matched input-only control, and probe capacity.** POOL-FF is dimension-matched and
   nonlinear, so it covers the expansion confound for ATTRIBUTION. The probe also has a FIXED L4 of 2800 random tanh
   units and n23 64 (conf_rs5 `N4`), so INPUT-ONLY already gets a 2800-wide expansion. The 2048 cells' 8192 features are
   compressed to 2800 before learning, which could make a null at N 2048 the probe's, not the pool's. *Fix:* add a
   descriptive LIN-EXP arm (phi = A u, A an N x N_IN Gaussian, same width as the pool). Disclose N4/n23 as fixed. Name
   "probe L4 fixed at 2800" in the NULL-RECORD so the 10x re-test on N does not rerun a probe bottleneck.

7. **ADVISORY: build POOL-FF through the existing neuter, and name what it removes.** `KernelLsmPool.lesion()` already
   zeros the recurrent weights and recompiles the table (the front-end form). Reuse it (P2), not a new zeroing path.
   POOL-FF keeps the membrane leak, so it isolates RECURRENCE, not "dynamics"; reword s1/s2. Report POOL-FF's rate shift
   against POOL, because a rate drop alone would inflate attribution.

8. **ADVISORY: the cell family.** (64, 256) re-measures R4, already decided RED at n 15. Keeping it in the Bonferroni
   family spends alpha on a known outcome. Make it the descriptive anchor and Bonferroni over 3. Is (700, 256) fair?
   As a "width alone" cell it is valid, but it is tilted against the pool: 1024 pool features against 2800 for
   INPUT-ONLY, and s0 predicts it cannot add. A pass there is strong evidence; a fail says nothing about the reservoir.
   Write that before data, so its null is never read as a reservoir null.

9. **ADVISORY: scope leakage guards on the instrument constants.** conf_rs5 `fit_c` solved c on train minus 10/11,
   which includes speakers 6/9; AGN moved it to the learner speakers. State that every c (c64 per seed, c700) is
   solved on learner speakers only, with AGN's planted-inclusion check. Name the RIW harness's pool call:
   `make_pool("lsm", PD_POOL_CONFIG, reservoir_recording_seed(s_pool), "carried", window=0, n=, n_in=, k_in=)`. Assert
   that the (64, 256) pool is byte-equal to `make_reservoir`'s.

10. **ADVISORY: seeds and spent data.** The seed blocks are disjoint (AGN pilot 9395-9399, cap 9429; RIW 9600-9604 and
    9610+), but no upper bound is named: at 3n0 with n0 > 30 the block runs past 9700. Name it. Speakers 6/9 are being
    scored right now by AGN (out_agn holds 9400 PROJ/RAW-type results), so their RAW/PROJ RS values are visible to this
    row's author. Disclose that. Also state that a RIW pass is a choice-level result: the engine claim is credited only
    at CI1's own scoring, because the test split is spent and dev 10/11 are reserved.

11. **ADVISORY: the P8 axis and the SD source.** The 10x axis N (to 20,480) is right for a capacity mechanism. The
    NULL-RECORD should also carry k_in 64, the g/c rule and probe N4, so the re-test holds them fixed (same endpoint,
    bar and control). Pilot SDs come from 5 seeds (df 4). Cross-check the (64, 256) SD against r5's per-seed
    PROJ - PROJ-ONLY values (n 15), and power on the larger of the two, or on the pilot SD's upper 80% limit.

Scope check: s7's code diff (w_in fan-in mask, prefix-stable per-row stream, width-aware `_encoder_shaped`, make_pool
n/n_in/k_in) matches s2 and the default-identity red; at N_IN 64 with k_in 64 it returns the unmasked draw. No
brainstem file is touched.
