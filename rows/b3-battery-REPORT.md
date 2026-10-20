# b3-battery report (branch claude/b3-battery-1020, base ab2f68c1)

## Commits
- a1542dd4 fix(gates): --build-map refuses a missing audit dir (item j)
- 9c77f6ad test(timing): two wall-clock tests in test_paired_contrast marked `timing` (item k2, part)
- this report + rows/b3-battery-battery.patch (items i, k2 script part)

## (j) audit dir
- Verified: an EMPTY audit dir already refused (validate_capture: "no pytest root"), rc 2, no map written. A MISSING dir
  refused only by that accident (Path.glob on a missing dir yields nothing). Now explicit: "the audit directory ... does not exist", rc 2.
- Script: `mkdir -p "$B/audit" || { echo ...; echo HALTED > verdict; exit 1; }` (in the patch).
- Red: with the old src, `test_build_map_refuses_a_missing_audit_dir` FAILS (pytest rc 1); with the fix tests/test_docs_only_battery.py
  rc 0 (12 passed). The empty-dir refusal is mutation-checked by `test_build_map_empty_audit_dir_red_when_the_capture_check_is_neutered`
  (validate_capture neutered -> a map IS written).

## (i) pytest coverage bar
- cov_check_pt floor 25 -> 40: measured pt arm 49% (2026-10-19, before the timing append, which only adds); margin 9 points; an
  import-only arm is ~13%, so 40 needs real test execution. The combined 70% is left alone (it cannot bind while sc >= 70%).
- Unverified: the 49% figure is from the brief; no battery was run in this lane.

## (k2) overlap + timing markers
- Marked `pytest.mark.timing` (each asserts a wall-clock budget): test_paired_contrast.py e_n31 (:175 <5 s, :187 same test, in loop),
  g_a band (:259 <30 s). Both files pass in `-m timing` and `-m "not timing"` (rc 0 each).
- BLOCKED: tests/test_inseparable_mapping.py:529 (test_main_is_fast_and_cwd_independent, <20 s). Board claim held by
  claude-cont-1013 (no expiry, 2026-10-13); the commit guard refused. Asked holder and lead on thread B3 (#4287). The one-line edit
  (`@pytest.mark.timing` + a reason comment) is in the worktree, uncommitted; tests pass with it (timing rc 0, not-timing rc 0).
- Script patch rows/b3-battery-battery.patch (applies with `patch` on the original; `sh -n` OK; literal CR kept in both `tr -d`):
  NW computed BEFORE self-checks; NW >= 4 -> sc `--battery --defer-timing` in the background (NW-1 pytest workers), `wait` after pytest,
  then `coverage run --append run_selfchecks.py --timing-only` into sc/, then `-m timing` pytest; NW < 4 -> old serial path, whole
  `--battery`. rc from the command via sc_verdict (numeric case). Floors per arm kept.
- Unverified: not executed end to end (needs the battery); run_selfchecks.py here has no --defer-timing/--timing-only yet
  (b3-selfchecks owns it), so the overlap path depends on that lane landing.

## Checks
- ruff check . rc 0; ruff format --check . rc 0 (whole repo). Python identity: snn_data_lake from this worktree; native .pyd sha256
  f2108fbfba31a55aceac6d605f1da123ed1eaf37186aa99aaae3925dd9927f8b (brief said "expect the int3 build"; I had no int3 hash to compare).
