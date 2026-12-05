# Battery owed: engine steps 6-8 / landing branch (claude/project-thread-1sesx2)

Owner 2026-12-05 08:18Z: "Run as much as possible, leave all testing for later". Every part below was
built without its full battery; ONE final battery (run_selfchecks --battery, full pytest with timing
and pool tiers, ruff, policy_manifest --certify) covers them all before anything heads for main.
Targeted tests listed under "ran" were run at build time; "owed" is what the final battery must add.

| part | commit | ran at build | owed |
|---|---|---|---|
| posed reader limited to PRODUCTION_ARMS | 304b40f3 | test_taught_problems_home, test_g9_posed_actor, test_g9live_handle, test_g9_growth_adapter | full battery |
| T0 five-arm test admits post-T0 fault keys (_ADDED_KEYS) | c4e693c0 | test_grower::test_brain_five_arm_matches_t0 (slow), the new fast red | full battery |
| G9 candidate stream key "g9:candidate:<seed>:<unit>" | 2ac796e6 | test_growth_loop red (fails on base, passes) | test_fcc_e2b_pieces (Brain-level _trace_row tests), full battery |
