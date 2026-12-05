# Join-fed unit live caller (T117a): battery-owed log

Branch claude/project-thread-a4e6s9, base main f37dd1bf. UNCERTIFIED, NOT TO MERGE. No battery run (Luan, 2026-12-05).

| part | commit | owed by the final battery |
|---|---|---|
| design note JOIN-CALLER-DESIGN-1205.md (docs only) | 102d098 | doc gates: citation_guard, doc_command_guard --assert, ruff (no src change) |
| design note r2 (answers to debate round 1, docs only) | 3896b53 | doc gates: citation_guard, doc_command_guard --assert |
| design note r3 (DECIDED text, docs only) | aad74c9 | doc gates: citation_guard, doc_command_guard --assert |
| leave infrastructure: join.v2 rows (prior sources, unit_crc, pool tag, feed-column crc), plan_leave/apply_leave, leave_joined_unit, rebuild replays leaves | 8df6b74 | full pytest (ran only tests/test_join_leave.py, tests/test_feed_readout.py and the join tests of tests/test_recurrent_pool.py, all pass in cloud); run_selfchecks (recurrent_pool + feed_readout self-checks); determinism, replay and manifest gates; dormancy gate (feed_readout EXEMPT reason does not yet name leave_joined_unit, left for the owner of dormancy_gate.py); ruff check + format (clean on the four files) |
| contrast pre-registration DRAFT r1 (docs only) | (prereg commit) | doc gates |
