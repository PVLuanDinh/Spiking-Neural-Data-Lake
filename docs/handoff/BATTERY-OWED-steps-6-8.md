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
| lake-unique unit ids; candidate streams keyed by the problem's ordinal | 9416996a | 115 tests in the growth, adapter and g9live files; its red fails on base | full battery; the journaled draw counter for refused batches is owed, not built |
| posed-carrier binding design note and reviewers' fold (docs only) | 0894a340, a814a817 | doc gates | none; its build items 3, 1, 2, 4 each owe their own rows |
| wake tick stores all three assemblies in rotation | 469c7678 | tests/test_wake_store_rotation.py (fails on base); 288 passed over the nine sleep and attractor test files; before/after on dev seeds 9060-9066 | full battery; run_selfchecks; **test_grower::test_brain_five_arm_matches_t0 is PREDICTED RED** (the T0 capture pins consolidation_acc 0.333333 on 21 of 21 arms) until the one integrator re-capture at the final battery (reviewers A and B, 2026-12-05 10:37Z; the six conditions and the dated list of keys expected to change are in WAKE-STORE-ROTATION-READERS-1205.md section 7a; carried here as an owed row, not silenced); G6 C4 floor control expected False (G6 thread's amendment) |
| wake-store before/after script retired (P4c ratchet) | baaa95d3 | p4c_ratchet --assert | none |
| unit_rows refuses a linked unit | 59c47ca5 | test_g9_posed_actor, test_taught_problems_home, test_g9_growth_adapter (63 passed); its red fails on the parent; posed_problem self-check | full battery; superseded on the grown-cascade branch (PR 45) by the link-key format, reviewed there |
| unlinked unit-row bytes pinned (test only) | 9567d42d | the two unit-row tests; digest equal on the parent of 59c47ca5 | full battery |
| readers-and-dispositions record for the wake-store fix (docs and logs only) | 70eaec5d | p4c_ratchet, citation_guard, doc_command_guard, null_scale_gate --assert | none; the edits it lists as owed are their owners' |
| gate 10 chat-learner certificate labels (A+B 2026-12-06): E2/E2b/E6 records labelled on this branch; pointer `gate10-certificate-chat-learner-POINTER-1206.md` to G3's finding (PR 23 023c532f) | this commit | docs only | OWED before any merge to main, as part of the landing Luan approves: every main-resident record the defect touches is re-labelled or carries a pointer to the finding; `specs/022-unified-brain-arc/evidence/g3-growth-loop.md` named for G3 to disposition |
