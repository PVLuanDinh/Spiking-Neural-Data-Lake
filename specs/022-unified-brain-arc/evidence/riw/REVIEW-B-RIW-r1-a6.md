VERDICT: CONFIRM (0 blocking). Reviewer B, a6, riw.py sha256 32b3d3df448a, 2026-12-04. Read-only. The arithmetic
below was re-derived from the out_s1 JSONs.

## Arithmetic (section 10): checks
- The 15 timing JSONs in out_s1/9599_*.json sum to 111,029.2 CPU-s, matching the text's 111,030.
- The red costs match the selfcheck JSONs: (64, 256) about 5,450, (64, 2048) about 27,000, (700, 256) about 10,800.
- Per pilot seed: 111,030 + 70,250 = 181,280 CPU-s. Five seeds over 12 workers: 75,533 s = 21.0 h, under 24 h. The
  longest single job (about 27,000 s) is far below 21 h, so packing does not stretch the wall time.
- Cap: 3 n0 x 111,030 / 12 = 7.71 n0 h. That is 3.2 d at n0 = 10 and 9.6 d at n0 = 30. Because section 6 caps n0 at
  30 (3 x 30 = 90 seeds, which is exactly 9610-9699), the 10-day rule holds for every reachable n0 before the pilot
  is run.
- POOL and POOL-FF do not calibrate (`calib` is set only for WIDTH-COPY and the WIDTH-COPY selfcheck). So the earlier
  harness's (30852e1aac03) pool timings are still valid for the current code. The mixed harness versions are
  disclosed.
- One sensitivity check. The (700, 2048) red is extrapolated. If it costs 1.5 x the (64, 2048) red, as POOL does
  (18,026 s against 11,661 s), the pilot comes to about 22.6 h, still under 24 h.

## Launcher (run_leak_ext.sh): correct
`mkdir` takes the lock atomically. The script reuses only its own lock (owner riw-leak-ext) and logs the reuse. It
refuses any other holder, so it serializes against riw-stage1 too, and it removes the lock only when it is the
owner. It is resumable on the per-cell output file, which riw writes only at the end, so a crashed job reruns. The
CELL:AMP split is correct, and riw refuses a bad cell.

## Advisory
1. Section 5's grid is {0.01, 0.02, 0.05, 0.1, 0.2, 0.4, 0.8}, and 0.03 was already run. "Kept, not rerun" leaves
   open whether 0.03 is eligible. Fix: state that only grid amps are candidates and that 0.03 is reported only.
   Otherwise the qualifying pair can depend on an off-grid point.
2. The floor control (amp 1e-6) runs only at (64, 256). Stub noise differs by cell; for example, (64, 256)'s gain
   moves 0.031 -> 0.019 -> 0.035 across 0.01-0.03. Fix: run the floor at every cell, which costs about 70,000 CPU-s
   in total, or say plainly that the (64, 256) floor is used as a proxy.
3. When the (700, 2048) sweep lands, replace the extrapolated 27,000 with the measured cost and re-run the 24 h check
   in the freeze record.
