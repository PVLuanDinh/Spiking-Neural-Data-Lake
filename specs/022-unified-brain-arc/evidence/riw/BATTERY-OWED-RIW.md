# Battery owed: reservoir input widening (Luan 2026-12-05: no batteries now, one final full battery covers all)
| part | commit (branch) | checks run | checks owed |
|---|---|---|---|
| pool size / input width / fan-in parameters, kept-column drive | 9df8384d (claude/project-thread-gbg03i) | ruff; run_selfchecks (all PASS but policy_manifest certification); pytest -n 8 (8 fails: 4 pre-existing on parent, 4 parallel-invocation artefacts passing alone); 5 reservoir test files 145 pass | full battery via battery_mapped.sh on the composed head; policy_manifest --certify |
| brain-side opt-in reservoir_shape + shape-bound reservoir record | 44b463f9 (claude/riw-brain-shape; lands only if a cell passes) | tests/test_pool_width.py 7 pass; ruff | full battery incl. test_grower::test_brain_five_arm_matches_t0, reservoir restart/rebuild gates, lake_rebuild_gate; certify |
| measuring harness riw.py + launchers + picker + simulation | evidence/riw on claude/project-thread-gbg03i (not src) | py_compile; --limit 4 smokes on dev seed 9599 | none for the battery (instrument, not brain code); its outputs are reviewed per the pre-registration |
