VERDICT: FIX FIRST (1 blocking). Reviewer B, a5 and riw.py sha256 f6ff84815ea2, 2026-12-04. Read-only, nothing run.

## Blocking
1. The norm match is computed on the wrong quantity. `Ctx.calibrate` matches the mean PER-FRAME row norm of phi
   against the mean per-frame norm of the tiled u. The probe never sees per-frame rows. It sees `seg_mean`: 4 means,
   each over 25 frames. At T_in 1 the pool's per-frame phi is a fired mask (0/1), and averaging a sparse, noisy binary
   signal shrinks its norm far more than averaging the smoother clipped u does.
   - For a unit rate p, the per-frame norm is about sqrt(N p) and the segment-mean norm about
     sqrt(N (p^2 + p(1 - p) / 25)).
   - At p = 0.1 that is a factor of about 2.7.
   So after the probe's own averaging, WIDTH-COPY and the IDENTITY stub would still sit at a norm several times
   POOL's: back on a different point of the width/scale penalty curve, which is the bias the a4 item named, and in
   the direction of a pass.
   Fix: in `calibrate`, take the norms on `seg_mean(phi)` and `seg_mean(tile(u))`, i.e. the 4 x N feature row
   (equivalently, the per-segment means). Do the same for `id_scale`. Record both the per-frame and the feature-row
   ratios on 9599, so the size of the correction is visible.

## Resolved
- LEAK is built on the scaled REF; IDENTITY uses `id_scale`; at N < N_IN the lossy IDENTITY red is skipped (None).
  The calibration recordings are learner-only (`order`, sub-seed s_norm, 100). The throwaway pool is the same draw
  as POOL's (same seed), and its carriers are reset per recording. Everything is recorded in meta.
- The uneven tile is disclosed.
- run_stage1.sh: `mkdir` takes the lock atomically and writes an owner file, the script refuses to run when another
  holder has the lock, and it removes the lock only when the owner is riw-stage1. The concurrency is logged.
- `--probe-sub` is refused outside the dev seed.

## Advisory
2. `probe_calibration_rs` is an RS on seed 9599 that `write` does not strip, but the module docstring says the dev
   seed writes "never an RS". That is harmless by design, since 9599 is outside every block, but the docstring and
   section 11 should say that the probe-draw calibration is the one dev RS that is written, and why.
3. A stale lock left by a crashed riw-stage1 run is silently reused. That is acceptable for a resumable launcher;
   log the reuse in stage1_meta.log.
