VERDICT: FIX FIRST (1 blocking). Reviewer B, harness pass on pilot/riw.py (sha256 24fc4f70f3c6) against a3
sections 2, 3, 5 and 11, 2026-12-03. I read the code only and ran nothing.

## Checked and correct
- Test split: `agn.splits` selects split == 0 only, for learners {0,1,2,3,7,8} and validation speakers {6,9}, and
  refuses any split-1 row.
- Learner-only constants: `norm_agn.npz` is sha-checked against its pin. c is solved on `permutation(learn)[:800]`
  (`s_cfit`). No constant reads a validation row.
- Pairing: M = `proj_matrix("s_P:1", seed)` is one draw per seed, the same in every arm and every 64-wide cell. c
  depends only on (seed, width). POOL and POOL-FF share `pool_seed_of(seed)`, and the probe seed `s_rs` is shared too.
- POOL-FF uses `form="front_end", window=0`, which matches the a2 recipe. `assert_default_identity` compares
  make_pool with make_reservoir byte for byte.
- The tree guard checks that HEAD equals --sha, that src/ is clean, and that snn_data_lake is imported from the
  worktree. Seed 9599 is tied to --dev, and a dev run writes no RS.
- IDENTITY: the orthonormal construction is correct for both N >= N_IN and N < N_IN, scaled by sqrt(N / N_IN).
  LIN-EXP is R ~ N(0, 1/N_IN). Both match section 11.

## Blocking
1. GRADED LEAK measures the pool and the leak together. `LEAK = phi(POOL)` with amp added at coordinate y, and
   `graded_leak_gain = RS(LEAK) - RS(INPUT-ONLY)`. That difference therefore contains RS(POOL) - RS(INPUT-ONLY), which
   is the very quantity under test. Two consequences:
   - If the pool really adds 0.03, the stub "fires" at amp = 0.
   - amp calibrated on 9599 absorbs that seed's pool effect, so the frozen amp is mis-sized by however much the pool
     gain differs between seeds.
   The planted red then no longer shows that the instrument can resolve a DELTA-sized effect, and a red at this
   step stops the row.
   Fix: put the leak on the IDENTITY stub, which is the null. Then LEAK - INPUT-ONLY is the leak alone, and the fire
   rule and the 9599 calibration read the leak's own gain. Section 11's text must say so as well.

## Advisory
2. VOID is computed over fit and score recordings together, because `_run` appends a rate on both assemble passes.
   Section 4 says "over scoring recordings". Fix: either keep separate rates for the score set or amend the text.
   Both remain within the rule's intent.
3. The refusals use `assert`: the norm pin, the default identity and `agn.splits`. Under `python -O` all three are
   skipped silently. Fix: raise explicitly, or refuse to run when `sys.flags.optimize` is set.
4. Several things a reader needs for provenance are missing from the outputs: the sha256 of riw.py and of the
   imported conf_rs5.py and agn.py (which define the probe and the splits), the prereg sha, and crc32(R) for
   LIN-EXP. Fix: add them to `meta`. riw.py lives outside git, so the tree guard does not cover it.
5. Selfcheck on pilot seeds writes `rs_by_arm`, which includes the POOL and INPUT-ONLY means. Section 6 says pilot
   means are not read. Fix: strip `rs_by_arm` outside --dev too, and keep only the stub gains.
6. `C_RECS` is 800 learner recordings. The c that is reached is recorded, which is good. Also report the c from a
   second 800-recording draw on 9599, so the sampling error of c is known before the freeze.
