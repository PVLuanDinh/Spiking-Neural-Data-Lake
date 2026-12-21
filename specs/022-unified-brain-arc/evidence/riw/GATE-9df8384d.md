# Full gate on 9df8384d (detached worktree lanes\riw-gate-9df8384d, 2026-12-03 17:31-19:4xZ)
- ruff check .: All checks passed (rc 0).
- run_selfchecks.py: every module PASS except gates.policy_manifest ("certification at 3572b8b5 names neither the
  stacked head nor the pushed head" -- the battery-start certify step, not run for a lane commit; same on the parent).
- pytest -n 8: 6042 passed, 11 skipped, 2 xfailed, 8 failed.
  - 4 also fail on the parent a7b52b6e run alone (pre-existing): test_brain_hermeticity::test_every_allowlisted_asset_is_still_read,
    test_binding_instrument::test_a_faulted_binder_is_counted_and_never_a_bound_tick, test_grower::test_brain_five_arm_matches_t0,
    test_growing_learner_restart::test_prototypes_survive_a_new_process_and_an_empty_home_does_not (parent-fails.log).
  - 4 in test_real_percept_stream fail under -n 8 only; run alone on 9df8384d they read 4 passed, 4 skipped (perception packs
    absent), as on the parent (mine-rps.log). Not attributed to this commit; disclosed.
Verdict: no red attributable to 9df8384d. Logs: gate-ruff.log, gate-self.log, gate-pytest.log in this folder.
- Coordinator 20:18Z (from the test-debt thread): a bare pytest -n K without --dist loadgroup / -m 'not timing and not pool' is the known cause of parallel-only failures; battery_mapped.sh is the right invocation. Consistent with the 4 test_real_percept_stream reds above.
