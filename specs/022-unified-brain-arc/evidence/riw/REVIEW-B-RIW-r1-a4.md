VERDICT: FIX FIRST (1 blocking). Reviewer B, a4 and riw.py sha256 2882f20523e9, 2026-12-04. Read-only, nothing run.

## Checked and correct
- WIDTH-COPY uses the same u as every other arm of the seed (same M, same c), so pairing holds. It runs no pool:
  rate is None, VOID is false, w_in_crc is None. It is refused at N < N_IN in `cmd_run`.
- REF per cell matches section 4: WIDTH-COPY when N >= N_IN, INPUT-ONLY at (700, 256). Selfcheck records `ref`.
  LEAK = REF + amp at y, IDENTITY is the unscaled Qm, and both gains are scored against REF.
- The guards are unchanged from the confirmed a3 harness (sha / dirty src / import path, the dev seed, explicit
  refusals).

## Blocking
1. The a4 primary still carries a scale and form bias, and it runs toward a PASS. Section 2's own finding, on one
   seed and one cell, shows that the probe's penalty for a lossless widened copy depends on its form and norm:
   - tiled: -0.067
   - unscaled rotation: -0.057
   - rotation x sqrt(N/N_IN): -0.112
   That spread of 0.055 is about 2.7 x DELTA_POOL.
   The tiled REF has row norm sqrt(N/N_IN) ||u||, so per cell it sits at a norm fixed by N/N_IN. POOL's phi (spike
   rates) sits at an unrelated norm. "Same feature width, so the probe's width penalty cancels" is therefore not
   shown. If REF happens to sit on a worse point of the penalty curve than POOL, P_c passes without the pool adding
   anything. The IDENTITY red would not catch this either: it compares two lossless forms and fires below 0.01,
   while the one-seed gap between those same forms is already +0.010.
   Fix, either (a) or (b), before the freeze:
   (a) Rescale REF, and the IDENTITY and LEAK stubs built on it, by one scalar per (seed, cell). Solve the scalar on
       learner recordings only, so that the mean segment-feature row norm equals POOL's on those recordings. Record
       the scalar.
   (b) Set REF_c to the larger RS of two pre-registered lossless forms, tiled and unscaled-orthonormal. This choice
       is conservative toward the pool.
   Then show on 9599 that the a4 finding's spread shrinks under the chosen REF.

## Advisory
2. At (700, 2048), `np.tile` gives 3 copies of inputs 0-647 and 2 copies of the rest, so the copy is not
   equal-weight. Fix: disclose this in section 11, or use rows of the orthonormal Qm.
3. The out_s1 timing files were written by riw sha 30852e1aac03 (a3). The launcher skips files that already exist,
   so they stay. They are timing only and the pool code is the same. Record the mix in the stage-1 note.
4. run_stage1.sh runs 12 processes at 2 BLAS threads each on a shared box. Its seconds (POOL 64_2048 at 11,661 s) are
   contended timings, so they overstate the cost. Section 10's 24 h and 10 d triggers could then switch N to 1024
   when it is not needed. Fix: record the concurrency in each JSON, and project the cost from a solo run of the
   slowest cell.
5. The launcher ends with `rm -rf .../engine-1024/HEAVY-RUN.lock` even though it never takes the lock itself. Fix:
   remove the lock only if this run's own token is in it.
