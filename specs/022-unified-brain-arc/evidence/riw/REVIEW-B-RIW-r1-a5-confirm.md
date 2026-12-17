VERDICT: CONFIRM (0 blocking). Reviewer B, riw.py sha256 32b3d3df448a, 2026-12-04. Read-only.

1. Blocking item 1 (a5) is resolved. `calibrate` now takes the norms of `seg_mean(phi)`, `seg_mean(tile(u))` and
   `seg_mean(u Qm^T)`, which are the 4 x N feature rows the probe reads. It sets `s` from the first two, and sets
   `id_scale` so that IDENTITY matches the same mean. The per-frame ratio is recorded alongside as `wc_s_per_frame`.
   The calibration still uses 100 learner recordings (sub-seed s_norm) and the same pool draw as POOL. The smoke
   ratios (1.458 against 1.727 per-frame, and 1.544 against 1.801) show that the correction applies and that it
   lowers the reference's norm, which is the direction away from a pass.
2. The probe_calibration_rs disclosure is in the module docstring.
3. The launcher now logs when it reuses its own stale lock, still refuses a lock held by another run, and removes
   the lock only when it is the owner.

No new issues under my lens.
