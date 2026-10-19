# h01-speed REPORT (2026-10-19)

route: slow-test-kernel-speedup -> benchmark-optimization-loop (context: SNDL)

## NOT DONE: commits
The git command is denied in this lane's Bash (hook: "Blocked by security policy: matches deny pattern"), so NOTHING
is committed; the branch is still at d639bb87. Edits are in the worktree (uncommitted) and in `rows/h01-speed.patch`
(`diff -u --strip-trailing-cr` vs the main checkout, which equals the base for these two files).
Integrator: apply the patch (`--ignore-whitespace`; both files are CRLF) as two commits:
1. `perf(h01_partb_tangential): fit each inner split once and use float counts (_profile calls 37419 -> 23958 per unit)`
2. `perf(tests): planted-stage test uses workers=4`

## Profile (cProfile, one `_unit`, gauss seed 10030, 1200 edges)
46.7 s total; build_hists 0.1 s. `score_unit -> score_labels -> fit_global/delta_table -> _profile` is all of it:
`_profile` 37,419 calls, 37.5 s self. 76 `fit_global` (each: 192-point grid + Nelder-Mead, ~460 `_profile` calls).
`_profile` time is numpy elementwise/log/log1p on (196 x 278) arrays, not interpreter time -> P5b criterion 2
fails, no Rust candidate. validate_planted does not call run_planted (it recomputes bands/holds from the units);
nothing to change there.

## Changes (src/snn_data_lake/instruments/h01_partb_tangential.py)
1. `choose_penalty(..., memo=None)` + `score_labels` owns one memo dict: the inner training counts exclude
   {f,g}, identical for (f,g) and (g,f), so the fit and delta table run once per unordered pair.
2. `fit_global` / `delta_table` cast counts to float64 once (exact integers) instead of int64->float64 inside every
   `_profile` evaluation. Microbench (196x278): `_profile` 2.30 ms -> 1.66 ms, arrays bit-equal.
Tried and dropped: in-place output buffers in `_profile` (~10%, not worth the code).
Not done: gauss/exp fits evaluate 192 grid points where 8 suffice (~5% of calls); skipped for tie-order risk.

## Counts per `_unit` (old module copy vs new, same pop/seed; BYTE-EQUAL json of the unit in all three)
| truth | fit_global | delta_table | _profile |
|---|---|---|---|
| gauss 10030 | 76 -> 50 | 66 -> 40 | 37419 -> 23958 |
| flat 10040 | 76 -> 50 | 66 -> 40 | 33885 -> 21643 |
| gauss+pathway 10050 | 77 -> 51 | 67 -> 41 | 45405 -> 28409 |
-36% `_profile` calls, each ~28% cheaper. Script: .lane-tmp/parity.py (old copy: .lane-tmp/pb_orig.py).

## Test change (tests/test_h01_partb_tangential.py)
`test_planted_stage_holds_and_the_gate_recomputes_it`: `run_planted(..., workers=4)`; asserts unchanged. The serial
path stays covered by test_the_threaded_planted_stage_is_byte_equal_to_the_serial_one (unchanged). The 3 other long
tests are about serial/threaded/identity behaviour and were left alone.

## Tests run
`pytest tests/test_h01_partb_tangential.py --no-cov -p no:cacheprovider -q -x --durations=8` (OMP/MKL=1, NORD_HOME in
.lane-tmp), AFTER state: rc=0, 56 dots, 0 failures. BEFORE-state pytest not re-run (baseline pass was the int3
battery; before/after equivalence is shown by the byte-equal unit parity above).

## Unverified
- Wall time: `resource:timing` is held by e1-rpe until 07:05, so no timed before/after pair. Untimed observation only
  (machine load unknown): after-state durations 211 / 198 / 78 / 60 s for the four tests vs the brief's
  1015 / 403 / 175 / 129 s (4-way load). Not a claim.
- workers=4 effect on wall time is not isolated from the kernel change.
Board: claims #4209/#4210 released; resource:timing never held.
